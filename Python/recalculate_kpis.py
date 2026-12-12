import pandas as pd
from pathlib import Path

root = Path(r"C:\ayush\Ecommerce_Analytics_Project")

def get_file(name):
    matches = [
        p for p in root.rglob(name)
        if "backups" not in p.parts
    ]
    if not matches:
        raise FileNotFoundError(f"{name} not found")

    matches.sort(key=lambda p: (
        "cleaned_data" not in str(p).lower(),
        len(str(p))
    ))
    print(f"{name}: {matches[0]}")
    return pd.read_csv(matches[0])

orders = get_file("clean_orders.csv")
customers = get_file("clean_customers.csv")
payments = get_file("clean_payments.csv")
reviews = get_file("clean_reviews.csv")

total_orders = orders["order_id"].nunique()
total_payment = payments["payment_value"].sum()
unique_customers = customers["customer_unique_id"].nunique()
aov = total_payment / total_orders

delivered = orders[orders["order_status"] == "delivered"]
delivered_orders = delivered["order_id"].nunique()

on_time = delivered.copy()
on_time["delivered_date"] = pd.to_datetime(
    on_time["order_delivered_customer_date"], errors="coerce"
)
on_time["estimated_date"] = pd.to_datetime(
    on_time["order_estimated_delivery_date"], errors="coerce"
)

valid = on_time.dropna(
    subset=["delivered_date", "estimated_date"]
)
on_time_rate = (
    (valid["delivered_date"] <= valid["estimated_date"]).sum()
    / len(valid)
) if len(valid) else 0

avg_delivery_days = delivered["delivery_days"].mean()
avg_review = reviews["review_score"].mean()

print("\n========== INDEPENDENT KPI RESULTS ==========")
print(f"Total Orders:             {total_orders:,}")
print(f"Total Payment Value:      R$ {total_payment:,.2f}")
print(f"Unique Customers:         {unique_customers:,}")
print(f"Average Order Value:      R$ {aov:,.2f}")
print(f"Delivered Orders:         {delivered_orders:,}")
print(f"On-Time Delivery Rate:    {on_time_rate:.4%}")
print(f"Average Delivery Days:    {avg_delivery_days:.2f}")
print(f"Average Review Score:     {avg_review:.2f}")
print("=============================================")