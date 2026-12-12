import pandas as pd
from pathlib import Path

p = Path(r"C:\ayush\Ecommerce_Analytics_Project\cleaned_data\clean_orders.csv")
df = pd.read_csv(p)

d = df[df["order_status"] == "delivered"].copy()

a = pd.to_datetime(d["order_delivered_customer_date"], errors="coerce")
b = pd.to_datetime(d["order_estimated_delivery_date"], errors="coerce")

valid = a.notna() & b.notna()

print("ON-TIME:", int((valid & (a <= b)).sum()))
print("LATE:", int((valid & (a > b)).sum()))
print("BLANK:", int((~valid).sum() + (df["order_status"] != "delivered").sum()))
print("TOTAL:", len(df))