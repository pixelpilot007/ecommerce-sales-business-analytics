from pathlib import Path
import json
import pandas as pd
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
OUT = ROOT / "data" / "processed"
OUT.mkdir(parents=True, exist_ok=True)

FILES = {
    "orders": "olist_orders_dataset.csv",
    "customers": "olist_customers_dataset.csv",
    "order_items": "olist_order_items_dataset.csv",
    "payments": "olist_order_payments_dataset.csv",
    "reviews": "olist_order_reviews_dataset.csv",
    "products": "olist_products_dataset.csv",
    "sellers": "olist_sellers_dataset.csv",
    "geolocation": "olist_geolocation_dataset.csv",
    "category_translation": "product_category_name_translation.csv",
}
DATE_COLUMNS = {
    "orders": ["order_purchase_timestamp", "order_approved_at",
               "order_delivered_carrier_date", "order_delivered_customer_date",
               "order_estimated_delivery_date"],
    "order_items": ["shipping_limit_date"],
    "reviews": ["review_creation_date", "review_answer_timestamp"],
}

def read_source(name, filename):
    path = RAW / filename
    if not path.exists():
        raise FileNotFoundError(f"Missing {path}. Download/extract the Olist CSV files into data/raw/.")
    return pd.read_csv(path)

def clean():
    data = {k: read_source(k, v) for k, v in FILES.items()}
    audit = {}

    # Normalize column names and remove exact duplicate rows only.
    for name, df in data.items():
        df.columns = [c.strip().lower() for c in df.columns]
        before = len(df)
        df = df.drop_duplicates().copy()
        audit[name] = {"rows_before": int(before), "exact_duplicates_removed": int(before-len(df)),
                       "rows_after": int(len(df))}
        data[name] = df

    # Parse dates; invalid strings become NaT and are counted in the audit.
    for name, cols in DATE_COLUMNS.items():
        for col in cols:
            if col in data[name]:
                raw_non_null = data[name][col].notna().sum()
                data[name][col] = pd.to_datetime(data[name][col], errors="coerce")
                audit[name][f"{col}_unparsed"] = int(raw_non_null - data[name][col].notna().sum())

    # Numeric validation. Do not silently delete rows with missing optional values.
    for col in ["price", "freight_value"]:
        data["order_items"][col] = pd.to_numeric(data["order_items"][col], errors="coerce")
    data["payments"]["payment_value"] = pd.to_numeric(data["payments"]["payment_value"], errors="coerce")
    data["payments"]["payment_installments"] = pd.to_numeric(data["payments"]["payment_installments"], errors="coerce")
    data["reviews"]["review_score"] = pd.to_numeric(data["reviews"]["review_score"], errors="coerce")

    # Referential and business-rule audit. Invalid rows are flagged, not discarded.
    items = data["order_items"]
    items["is_valid_amount"] = items["price"].ge(0) & items["freight_value"].ge(0)
    data["payments"]["is_valid_payment"] = data["payments"]["payment_value"].ge(0)
    data["reviews"]["is_valid_score"] = data["reviews"]["review_score"].between(1, 5)

    orders = data["orders"]
    orders["is_delivered"] = orders["order_status"].eq("delivered")
    orders["purchase_month"] = orders["order_purchase_timestamp"].dt.to_period("M").astype("string")
    orders["purchase_year"] = orders["order_purchase_timestamp"].dt.year.astype("Int64")

    # Persist cleaned source-level tables; raw files remain untouched.
    for name, df in data.items():
        df.to_csv(OUT / f"{name}.csv", index=False)

    # Aggregate child tables to order grain BEFORE joining, preventing fan-out.
    item_agg = (items.groupby("order_id", as_index=False)
                .agg(item_revenue=("price", "sum"),
                     freight_revenue=("freight_value", "sum"),
                     item_count=("order_item_id", "count"),
                     valid_item_rows=("is_valid_amount", "sum")))
    item_agg["gross_order_value"] = item_agg["item_revenue"] + item_agg["freight_revenue"]

    payment_agg = (data["payments"].groupby("order_id", as_index=False)
                   .agg(payment_total=("payment_value", "sum"),
                        payment_installments_max=("payment_installments", "max"),
                        payment_methods=("payment_type", lambda s: "|".join(sorted(set(s.dropna().astype(str)))))))

    review_agg = (data["reviews"].groupby("order_id", as_index=False)
                  .agg(review_score=("review_score", "mean"),
                       review_count=("review_id", "nunique")))

    order_fact = (orders.merge(data["customers"][["customer_id","customer_unique_id","customer_state","customer_city"]],
                               on="customer_id", how="left", validate="many_to_one")
                  .merge(item_agg, on="order_id", how="left", validate="one_to_one")
                  .merge(payment_agg, on="order_id", how="left", validate="one_to_one")
                  .merge(review_agg, on="order_id", how="left", validate="one_to_one"))

    order_fact["delivery_days"] = (
        order_fact["order_delivered_customer_date"] - order_fact["order_purchase_timestamp"]
    ).dt.total_seconds() / 86400
    order_fact["is_on_time"] = (
        order_fact["is_delivered"] &
        order_fact["order_delivered_customer_date"].notna() &
        order_fact["order_estimated_delivery_date"].notna() &
        (order_fact["order_delivered_customer_date"] <= order_fact["order_estimated_delivery_date"])
    )
    order_fact["is_late"] = (
        order_fact["is_delivered"] &
        order_fact["order_delivered_customer_date"].notna() &
        order_fact["order_estimated_delivery_date"].notna() &
        (order_fact["order_delivered_customer_date"] > order_fact["order_estimated_delivery_date"])
    )
    order_fact["revenue"] = order_fact["gross_order_value"]
    order_fact.to_csv(OUT / "order_fact.csv", index=False)

    # Category performance at order-item grain; translation is optional for missing category labels.
    category = data["products"].merge(data["category_translation"], on="product_category_name", how="left")
    category["category_name"] = category["product_category_name_english"].fillna(
        category["product_category_name"]).fillna("Unknown")
    cat_items = items.merge(category[["product_id","category_name"]], on="product_id", how="left")
    cat_items["category_name"] = cat_items["category_name"].fillna("Unknown")
    cat_items["line_revenue"] = cat_items["price"] + cat_items["freight_value"]
    cat_items.to_csv(OUT / "category_items.csv", index=False)

    # Seller performance; one item row belongs to one seller.
    seller_items = items.groupby("seller_id", as_index=False).agg(
        item_revenue=("price","sum"), freight_revenue=("freight_value","sum"),
        items_sold=("order_item_id","count"), orders_served=("order_id","nunique"))
    seller_items = seller_items.merge(data["sellers"], on="seller_id", how="left", validate="one_to_one")
    seller_items.to_csv(OUT / "seller_performance.csv", index=False)

    # Data dictionary and audit report.
    dictionary = []
    descriptions = {
        "orders":"One row per customer order; status and lifecycle timestamps.",
        "customers":"Customer order-location record; customer_unique_id identifies a person across orders.",
        "order_items":"One row per item within an order; price and freight are line-level amounts.",
        "payments":"One or more payment records per order.",
        "reviews":"Customer review records; review_score ranges from 1 to 5.",
        "products":"Product attributes and Portuguese category key.",
        "sellers":"Seller location and seller identifier.",
        "geolocation":"Zip-prefix latitude/longitude lookup; multiple rows may exist per prefix.",
        "category_translation":"Maps Portuguese category labels to English labels."
    }
    for name, df in data.items():
        for col, dtype in df.dtypes.items():
            dictionary.append({"table":name,"column":col,"dtype":str(dtype),
                               "missing_count":int(df[col].isna().sum()),
                               "description":descriptions[name] if col == df.columns[0] else ""})
    pd.DataFrame(dictionary).to_csv(OUT/"data_dictionary.csv", index=False)
    (OUT/"quality_audit.json").write_text(json.dumps(audit, indent=2, default=str))

    # Validation summary
    assert order_fact["order_id"].is_unique, "order_fact must contain one row per order"
    assert len(order_fact) == len(orders), "Order-level join unexpectedly changed order row count"
    print(f"Cleaned {len(data)} source tables.")
    print(f"Orders: {len(orders):,}; order_fact rows: {len(order_fact):,}")
    print(f"Processed files: {OUT}")
    print("Validation passed: order_fact has one row per order and preserves all orders.")

if __name__ == "__main__":
    clean()
