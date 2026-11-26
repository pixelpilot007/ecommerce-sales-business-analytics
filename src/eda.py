from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

ROOT = Path(__file__).resolve().parents[1]
P = ROOT/"data"/"processed"
O = ROOT/"outputs"
O.mkdir(exist_ok=True)
sns.set_theme(style="whitegrid")

def load(name):
    path = P/f"{name}.csv"
    if not path.exists():
        raise FileNotFoundError(f"{path} not found. Run: python src/clean.py")
    return pd.read_csv(path, parse_dates=True)

def save_chart(fig, name):
    fig.tight_layout()
    fig.savefig(O/name, dpi=160, bbox_inches="tight")
    plt.close(fig)

def main():
    orders = load("order_fact")
    items = load("category_items")
    sellers = load("seller_performance")
    orders["order_purchase_timestamp"] = pd.to_datetime(orders["order_purchase_timestamp"], errors="coerce")
    orders["order_delivered_customer_date"] = pd.to_datetime(orders["order_delivered_customer_date"], errors="coerce")
    orders["order_estimated_delivery_date"] = pd.to_datetime(orders["order_estimated_delivery_date"], errors="coerce")
    delivered = orders[orders["order_status"].eq("delivered")].copy()
    delivered["month"] = delivered["order_purchase_timestamp"].dt.to_period("M").astype(str)

    revenue = delivered["revenue"].sum(min_count=1)
    n_orders = delivered["order_id"].nunique()
    aov = revenue/n_orders if n_orders else np.nan
    customers = delivered["customer_unique_id"].nunique()
    repeat = delivered.groupby("customer_unique_id")["order_id"].nunique().ge(2).mean()
    ontime_base = delivered["is_on_time"].notna() & delivered["order_delivered_customer_date"].notna() & delivered["order_estimated_delivery_date"].notna()
    ontime = delivered.loc[ontime_base, "is_on_time"].mean() if ontime_base.any() else np.nan
    cancelled = orders["order_status"].eq("canceled").sum()
    cancel_rate = cancelled/orders["order_id"].nunique() if orders["order_id"].nunique() else np.nan

    kpis = pd.DataFrame([
        ["Delivered revenue (item + freight)", revenue],
        ["Delivered orders", n_orders],
        ["Average order value", aov],
        ["Delivered customers", customers],
        ["Repeat purchase rate", repeat],
        ["Cancellation rate", cancel_rate],
        ["On-time delivery rate (valid date base)", ontime],
    ], columns=["kpi","value"])
    kpis.to_csv(O/"kpi_summary.csv", index=False)

    monthly = delivered.groupby("month", as_index=False).agg(
        revenue=("revenue","sum"), orders=("order_id","nunique"))
    monthly["aov"] = monthly["revenue"]/monthly["orders"]
    monthly["mom_revenue_pct"] = monthly["revenue"].pct_change()*100
    monthly.to_csv(O/"monthly_revenue.csv", index=False)

    category = items.groupby("category_name", as_index=False).agg(
        revenue=("line_revenue","sum"), items_sold=("order_item_id","count"))
    category = category.sort_values("revenue", ascending=False)
    category.to_csv(O/"category_performance.csv", index=False)

    state = delivered.groupby("customer_state", as_index=False).agg(
        orders=("order_id","nunique"), customers=("customer_unique_id","nunique"),
        revenue=("revenue","sum")).sort_values("orders", ascending=False)
    state.to_csv(O/"state_performance.csv", index=False)

    seller_top = sellers.sort_values("item_revenue", ascending=False).head(15)
    seller_top.to_csv(O/"top_sellers.csv", index=False)

    # Charts
    fig, ax = plt.subplots(figsize=(12,5))
    ax.plot(monthly["month"], monthly["revenue"], marker="o")
    ax.set(title="Monthly Delivered Revenue", xlabel="Purchase month", ylabel="Revenue (BRL)")
    ax.tick_params(axis="x", rotation=60)
    save_chart(fig,"monthly_revenue.png")

    fig, ax = plt.subplots(figsize=(11,7))
    top = category.head(15).sort_values("revenue")
    sns.barplot(data=top, x="revenue", y="category_name", ax=ax)
    ax.set(title="Top 15 Product Categories by Item + Freight Revenue", xlabel="Revenue (BRL)", ylabel="Category")
    save_chart(fig,"category_revenue.png")

    fig, ax = plt.subplots(figsize=(10,5))
    sns.barplot(data=state.head(10), x="customer_state", y="orders", ax=ax)
    ax.set(title="Top 10 Customer States by Delivered Orders", xlabel="State", ylabel="Orders")
    save_chart(fig,"orders_by_state.png")

    fig, ax = plt.subplots(figsize=(9,5))
    sns.histplot(delivered["review_score"].dropna(), discrete=True, ax=ax)
    ax.set(title="Review Score Distribution", xlabel="Review score", ylabel="Review count")
    save_chart(fig,"review_distribution.png")

    print("\nKPI SUMMARY")
    print(kpis.to_string(index=False))
    print("\nTop categories")
    print(category.head(10).to_string(index=False))
    print("\nTop states")
    print(state.head(10).to_string(index=False))
    print(f"\nCharts and analytical CSVs saved in {O}")

if __name__ == "__main__":
    main()
