# Step 72 — Load Cleaned Data for RFM Analysis

import pandas as pd
import os

project_path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
cleaned_path = os.path.join(project_path, "cleaned_data")

orders = pd.read_csv(
    os.path.join(cleaned_path, "clean_orders.csv")
)

customers = pd.read_csv(
    os.path.join(cleaned_path, "clean_customers.csv")
)

payments = pd.read_csv(
    os.path.join(cleaned_path, "clean_payments.csv")
)

# Convert purchase timestamp to datetime
orders["order_purchase_timestamp"] = pd.to_datetime(
    orders["order_purchase_timestamp"]
)

print("\nRFM DATASETS LOADED SUCCESSFULLY")

print("Orders:", orders.shape)
print("Customers:", customers.shape)
print("Payments:", payments.shape)
# Step 73 — Filter Delivered Orders

delivered_orders = orders[
    orders["order_status"] == "delivered"
].copy()

print("\nDELIVERED ORDERS")

print("Total delivered orders:", len(delivered_orders))

print("\nOrder status:")
print(delivered_orders["order_status"].value_counts())

print("\nMissing purchase timestamps:")
print(
    delivered_orders["order_purchase_timestamp"].isnull().sum()
)
# Step 74 — Merge Orders with Customer IDs

customer_orders = delivered_orders.merge(
    customers[["customer_id", "customer_unique_id"]],
    on="customer_id",
    how="left"
)

print("\nCUSTOMER ORDERS DATASET")

print("Total records:", len(customer_orders))

print("\nMissing customer unique IDs:")
print(customer_orders["customer_unique_id"].isnull().sum())

print("\nUnique customers:")
print(customer_orders["customer_unique_id"].nunique())

print("\nSample records:")
print(
    customer_orders[
        ["order_id", "customer_id", "customer_unique_id"]
    ].head()
)
# Step 75 — Aggregate Payments by Order

order_payments = payments.groupby("order_id", as_index=False).agg(
    order_payment_value=("payment_value", "sum")
)

print("\nORDER PAYMENT SUMMARY")

print("Total payment records:", len(payments))
print("Unique orders with payments:", len(order_payments))

print("\nDuplicate order IDs after aggregation:")
print(order_payments["order_id"].duplicated().sum())

print("\nSample aggregated payments:")
print(order_payments.head())
# Step 76 — Merge Customer Orders with Payment Totals

customer_orders = customer_orders.merge(
    order_payments,
    on="order_id",
    how="left"
)

print("\nCUSTOMER ORDERS WITH PAYMENT DATA")

print("Total delivered orders:", len(customer_orders))

print("\nMissing payment values:")
print(customer_orders["order_payment_value"].isnull().sum())

print("\nTotal payment value:")
print(customer_orders["order_payment_value"].sum())

print("\nSample records:")
print(
    customer_orders[
        ["order_id", "customer_unique_id", "order_payment_value"]
    ].head()
)
# Step 77 — Investigate Delivered Order with Missing Payment

missing_payment_orders = customer_orders[
    customer_orders["order_payment_value"].isnull()
]

print("\nORDERS WITH MISSING PAYMENT DATA")

print(
    missing_payment_orders[
        ["order_id", "customer_id", "customer_unique_id",
         "order_status", "order_purchase_timestamp"]
    ]
)

print("\nNumber of affected customers:")
print(missing_payment_orders["customer_unique_id"].nunique())
# Step 78 — Calculate Customer-Level RFM Metrics

# Analysis date: one day after the latest delivered purchase
analysis_date = (
    customer_orders["order_purchase_timestamp"].max()
    + pd.Timedelta(days=1)
)

rfm = customer_orders.groupby("customer_unique_id").agg(
    last_purchase_date=("order_purchase_timestamp", "max"),
    frequency=("order_id", "nunique"),
    monetary=(
        "order_payment_value",
        lambda values: values.sum(min_count=1)
    )
).reset_index()

# Calculate recency in days
rfm["recency"] = (
    analysis_date - rfm["last_purchase_date"]
).dt.days

print("\nCUSTOMER RFM SUMMARY")

print("Analysis date:", analysis_date)
print("Total customers:", len(rfm))

print("\nRFM sample:")
print(rfm.head())

print("\nRFM metrics summary:")
print(rfm[["recency", "frequency", "monetary"]].describe())

print("\nMissing RFM values:")
print(rfm[["recency", "frequency", "monetary"]].isnull().sum())
print("\nCustomers with missing monetary values:")
print(rfm["monetary"].isnull().sum())

print("\nCustomers with zero monetary values:")
print((rfm["monetary"] == 0).sum())
# Step 80 — Analyze RFM Frequency Distribution

print("\nCUSTOMER FREQUENCY DISTRIBUTION")

frequency_distribution = (
    rfm["frequency"]
    .value_counts()
    .sort_index()
)

print(frequency_distribution)

print("\nPercentage of customers by frequency:")

frequency_percentage = (
    rfm["frequency"]
    .value_counts(normalize=True)
    .sort_index() * 100
)

print(frequency_percentage.round(2))

print("\nCustomers with more than one delivered order:")
print((rfm["frequency"] > 1).sum())
# Step 81 — Calculate RFM Scores

# Recency: Lower days means a better score
rfm["R_score"] = pd.cut(
    rfm["recency"].rank(method="average", pct=True),
    bins=[0, 0.2, 0.4, 0.6, 0.8, 1],
    labels=[5, 4, 3, 2, 1],
    include_lowest=True
)

# Frequency: Use fixed business rules
rfm["F_score"] = pd.cut(
    rfm["frequency"],
    bins=[0, 1, 2, 3, 5, float("inf")],
    labels=[1, 2, 3, 4, 5]
)

# Monetary: Higher payment value means a better score
rfm["M_score"] = pd.cut(
    rfm["monetary"].rank(method="average", pct=True),
    bins=[0, 0.2, 0.4, 0.6, 0.8, 1],
    labels=[1, 2, 3, 4, 5],
    include_lowest=True
)

print("\nRFM SCORE DISTRIBUTION")

print("\nRecency scores:")
print(rfm["R_score"].value_counts().sort_index())

print("\nFrequency scores:")
print(rfm["F_score"].value_counts().sort_index())

print("\nMonetary scores:")
print(rfm["M_score"].value_counts().sort_index())

print("\nMissing scores:")
print(rfm[["R_score", "F_score", "M_score"]].isnull().sum())
# Step 82 — Create Combined RFM Score

rfm["RFM_Score"] = pd.Series(
    pd.NA,
    index=rfm.index,
    dtype="string"
)

valid = rfm[["R_score", "F_score", "M_score"]].notna().all(axis=1)

rfm.loc[valid, "RFM_Score"] = (
    rfm.loc[valid, "R_score"].astype("int64").astype("string")
    + rfm.loc[valid, "F_score"].astype("int64").astype("string")
    + rfm.loc[valid, "M_score"].astype("int64").astype("string")
)

print("\nCOMBINED RFM SCORES")
print(rfm["RFM_Score"].value_counts().head(15))

print("\nSAMPLE SCORES")
print(rfm[["R_score", "F_score", "M_score", "RFM_Score"]].head(10))

print("\nUnclassified customers:")
print(rfm["RFM_Score"].isnull().sum())
# Step 83 — Create Customer Segments

def assign_segment(row):

    if pd.isnull(row["M_score"]):
        return "Unclassified"

    r = int(row["R_score"])
    f = int(row["F_score"])
    m = int(row["M_score"])

    if r >= 4 and f >= 4 and m >= 4:
        return "Champions"

    elif f >= 4 and r >= 3:
        return "Loyal Customers"

    elif r >= 4 and f >= 2:
        return "Potential Loyalists"

    elif r == 5 and f == 1:
        return "Recent Customers"

    elif m == 5 and f <= 3:
        return "Big Spenders"

    elif r <= 2 and f >= 2:
        return "At Risk"

    elif r <= 2 and f == 1:
        return "Hibernating"

    else:
        return "Need Attention"


rfm["customer_segment"] = rfm.apply(
    assign_segment,
    axis=1
)

print("\nCUSTOMER SEGMENT DISTRIBUTION")

segment_summary = (
    rfm["customer_segment"]
    .value_counts()
    .reset_index()
)

segment_summary.columns = [
    "customer_segment",
    "customer_count"
]

segment_summary["percentage"] = (
    segment_summary["customer_count"]
    / len(rfm) * 100
)

print(segment_summary.to_string(index=False))

print("\nTotal customers:", len(rfm))
print("Total segmented customers:", rfm["customer_segment"].notnull().sum())
# Step 84 — Segment Revenue Analysis

segment_revenue = rfm.groupby(
    "customer_segment",
    observed=True
).agg(
    customer_count=("customer_unique_id", "count"),
    total_monetary=("monetary", "sum"),
    average_monetary=("monetary", "mean")
).reset_index()

total_revenue = rfm["monetary"].sum()

segment_revenue["revenue_percentage"] = (
    segment_revenue["total_monetary"]
    / total_revenue * 100
)

segment_revenue = segment_revenue.sort_values(
    by="total_monetary",
    ascending=False
)

print("\nCUSTOMER SEGMENT REVENUE ANALYSIS")

print(segment_revenue.round(2).to_string(index=False))

print("\nTotal customer payment value:", round(total_revenue, 2))
# Step 85 — Export RFM Analysis Results

import os

output_folder = cleaned_path

# Export customer-level RFM data
rfm.to_csv(
    os.path.join(output_folder, "customer_rfm.csv"),
    index=False
)

# Export segment revenue analysis
segment_revenue.to_csv(
    os.path.join(output_folder, "customer_segment_revenue.csv"),
    index=False
)

# Export segment distribution
segment_summary.to_csv(
    os.path.join(output_folder, "customer_segment_distribution.csv"),
    index=False
)

print("\nRFM FILES EXPORTED SUCCESSFULLY")

print("1. customer_rfm.csv")
print("2. customer_segment_revenue.csv")
print("3. customer_segment_distribution.csv")
# Step 86 — Validate Exported RFM Files

import pandas as pd
import os

output_folder = cleaned_path

files_to_check = {
    "customer_rfm.csv": rfm,
    "customer_segment_revenue.csv": segment_revenue,
    "customer_segment_distribution.csv": segment_summary
}

print("\nEXPORTED FILE VALIDATION")

for filename, original_df in files_to_check.items():

    file_path = os.path.join(output_folder, filename)

    exported_df = pd.read_csv(
        file_path,
        dtype={"RFM_Score": "string"}
    )

    print(f"\nFile: {filename}")
    print("Original shape:", original_df.shape)
    print("Exported shape:", exported_df.shape)

    if (
        original_df.shape == exported_df.shape
        and list(original_df.columns) == list(exported_df.columns)
    ):
        print("STATUS: PASSED")
    else:
        print("STATUS: FAILED")
