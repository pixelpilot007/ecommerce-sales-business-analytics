from pathlib import Path
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
P=ROOT/"data"/"processed"; O=ROOT/"outputs"
O.mkdir(exist_ok=True)
for name in ["order_fact","category_items","seller_performance"]:
    df=pd.read_csv(P/f"{name}.csv")
    df.to_csv(O/f"tableau_{name}.csv",index=False)
print("Tableau-ready extracts exported to outputs/. Use order_fact for executive/customer/delivery views, category_items for category analysis, and seller_performance for seller views.")
