"""Load cleaned Olist CSVs into the MySQL schema created by sql/01_schema.sql.

Set MYSQL_URL, for example:
mysql+pymysql://root:YOUR_PASSWORD@localhost:3306/olist_bi
If your password contains URL-special characters, URL-encode them.
"""
from pathlib import Path
import os
import pandas as pd
from sqlalchemy import create_engine, text

ROOT=Path(__file__).resolve().parents[1]
P=ROOT/"data"/"processed"
URL=os.getenv("MYSQL_URL")
if not URL:
    raise SystemExit("Set MYSQL_URL first, e.g. export MYSQL_URL='mysql+pymysql://root:password@localhost:3306/olist_bi'")
engine=create_engine(URL, pool_pre_ping=True)

TABLES = [
    ("customers", ["customer_id","customer_unique_id","customer_zip_code_prefix","customer_city","customer_state"], []),
    ("sellers", ["seller_id","seller_zip_code_prefix","seller_city","seller_state"], []),
    ("products", ["product_id","product_category_name","product_name_lenght","product_description_lenght",
                  "product_photos_qty","product_weight_g","product_length_cm","product_height_cm","product_width_cm"], []),
    ("category_translation", ["product_category_name","product_category_name_english"], []),
    ("orders", ["order_id","customer_id","order_status","order_purchase_timestamp","order_approved_at",
                "order_delivered_carrier_date","order_delivered_customer_date","order_estimated_delivery_date"],
     ["order_purchase_timestamp","order_approved_at","order_delivered_carrier_date","order_delivered_customer_date","order_estimated_delivery_date"]),
    ("order_items", ["order_id","order_item_id","product_id","seller_id","shipping_limit_date","price","freight_value"],
     ["shipping_limit_date"]),
    ("payments", ["order_id","payment_sequential","payment_type","payment_installments","payment_value"], []),
    ("reviews", ["review_id","order_id","review_score","review_comment_title","review_comment_message","review_creation_date","review_answer_timestamp"],
     ["review_creation_date","review_answer_timestamp"]),
]

def main():
    for table, columns, dates in TABLES:
        path=P/f"{table}.csv"
        if not path.exists():
            raise FileNotFoundError(f"{path} missing. Run python src/clean.py first.")
        df=pd.read_csv(path, usecols=lambda c: c in columns)
        missing=set(columns)-set(df.columns)
        if missing:
            raise ValueError(f"{table}.csv missing expected columns: {sorted(missing)}")
        for col in dates:
            df[col]=pd.to_datetime(df[col],errors="coerce")
        # Keep empty nullable values as SQL NULL; append into the pre-created schema.
        df=df[columns]
        df.to_sql(table, con=engine, if_exists="append", index=False, chunksize=1000, method="multi")
        print(f"Loaded {len(df):,} rows into {table}")
    with engine.connect() as conn:
        for table,_,_ in TABLES:
            count=conn.execute(text(f"SELECT COUNT(*) FROM `{table}`")).scalar_one()
            print(f"Validated {table}: {count:,} rows")
if __name__=="__main__":
    main()
