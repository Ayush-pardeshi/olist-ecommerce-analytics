from pathlib import Path
import pandas as pd
import json

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "cleaned_data"

def load_csv(filename):
    path = DATA / filename
    if not path.exists():
        raise FileNotFoundError(f"Missing dataset: {path}")
    return pd.read_csv(path)

def main():
    orders = load_csv("clean_orders.csv")
    payments = load_csv("clean_payments.csv")
    reviews = load_csv("clean_reviews.csv")
    rfm = load_csv("customer_rfm.csv")

    payments["payment_value"] = pd.to_numeric(payments["payment_value"], errors="coerce")
    reviews["review_score"] = pd.to_numeric(reviews["review_score"], errors="coerce")

    total_orders = int(orders["order_id"].nunique())
    status_counts = {str(k): int(v) for k, v in orders["order_status"].value_counts().items()}

    revenue = float(payments["payment_value"].sum())
    paid_orders = int(payments.loc[payments["payment_value"].notna(), "order_id"].nunique())
    aov = revenue / paid_orders if paid_orders else 0

    delivered = orders.loc[orders["order_status"].eq("delivered")].copy()
    actual = pd.to_datetime(delivered["order_delivered_customer_date"], errors="coerce")
    estimate = pd.to_datetime(delivered["order_estimated_delivery_date"], errors="coerce")
    valid = actual.notna() & estimate.notna()
    on_time = int((actual[valid] <= estimate[valid]).sum())
    late = int((actual[valid] > estimate[valid]).sum())
    valid_deliveries = on_time + late

    segments = {str(k): int(v) for k, v in rfm["customer_segment"].value_counts(dropna=False).items()}
    review_counts = {str(int(k)): int(v) for k, v in reviews["review_score"].value_counts().sort_index().items()}

    result = {
        "orders": {"total_orders": total_orders, "status_breakdown": status_counts},
        "sales": {"payment_revenue": round(revenue, 2), "paid_orders": paid_orders, "average_order_value": round(aov, 2)},
        "delivery": {
            "valid_delivered_orders": valid_deliveries,
            "on_time_orders": on_time,
            "late_orders": late,
            "on_time_rate_percent": round(on_time / valid_deliveries * 100, 2) if valid_deliveries else 0
        },
        "reviews": {
            "average_review_score": round(float(reviews["review_score"].mean()), 2),
            "score_breakdown": review_counts
        },
        "customer_segments": segments
    }
    output = Path(__file__).resolve().parent / "analytics_results.json"
    output.write_text(json.dumps(result, indent=4, ensure_ascii=False), encoding="utf-8")
    print("Analytics results saved:", output)

if __name__ == "__main__":
    main()
