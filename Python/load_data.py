
import pandas as pd
import os

project_path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
dataset_path = os.path.join(project_path, "Dataset")

orders = pd.read_csv(os.path.join(dataset_path, "olist_orders_dataset.csv"))
customers = pd.read_csv(os.path.join(dataset_path, "olist_customers_dataset.csv"))
order_items = pd.read_csv(os.path.join(dataset_path, "olist_order_items_dataset.csv"))
payments = pd.read_csv(os.path.join(dataset_path, "olist_order_payments_dataset.csv"))
products = pd.read_csv(os.path.join(dataset_path, "olist_products_dataset.csv"))
reviews = pd.read_csv(os.path.join(dataset_path, "olist_order_reviews_dataset.csv"))

print("DATASETS LOADED SUCCESSFULLY")

print("\nOrders:", orders.shape)
print("Customers:", customers.shape)
print("Order Items:", order_items.shape)
print("Payments:", payments.shape)
print("Products:", products.shape)
print("Reviews:", reviews.shape)


print("\nFIRST 5 ORDER RECORDS:")
print(orders.head())

print("\nORDERS DATASET INFORMATION:")
orders.info()


print("\nMISSING VALUES IN ORDERS:")
print(orders.isnull().sum())

print("\nMISSING VALUE PERCENTAGE:")
print((orders.isnull().sum() / len(orders) * 100).round(2))


date_columns = [
    "order_purchase_timestamp",
    "order_approved_at",
    "order_delivered_carrier_date",
    "order_delivered_customer_date",
    "order_estimated_delivery_date"
]

for column in date_columns:
    orders[column] = pd.to_datetime(orders[column], errors="coerce")

print("\nUPDATED ORDERS DATA TYPES:")
print(orders.dtypes)


orders["delivery_days"] = (
    orders["order_delivered_customer_date"] -
    orders["order_purchase_timestamp"]
).dt.days

print("\nDELIVERY TIME ANALYSIS:")
print("Average delivery days:", round(orders["delivery_days"].mean(), 2))
print("Fastest delivery days:", orders["delivery_days"].min())
print("Longest delivery days:", orders["delivery_days"].max())


delivered_orders = orders[orders["order_status"] == "delivered"].copy()

delivered_orders["delivery_days"] = (
    delivered_orders["order_delivered_customer_date"] -
    delivered_orders["order_purchase_timestamp"]
).dt.days

print("\nDELIVERED ORDERS ONLY:")
print("Total delivered orders:", len(delivered_orders))
print("Average delivery days:", round(delivered_orders["delivery_days"].mean(), 2))
print("Fastest delivery days:", delivered_orders["delivery_days"].min())
print("Longest delivery days:", delivered_orders["delivery_days"].max())


# Convert payment and product columns to numeric

payments["payment_value"] = pd.to_numeric(
    payments["payment_value"], errors="coerce"
)

order_items["price"] = pd.to_numeric(
    order_items["price"], errors="coerce"
)

order_items["freight_value"] = pd.to_numeric(
    order_items["freight_value"], errors="coerce"
)

print("\nUPDATED NUMERIC DATA TYPES:")
print("Payment value:", payments["payment_value"].dtype)
print("Product price:", order_items["price"].dtype)
print("Freight value:", order_items["freight_value"].dtype)


# Calculate sales and payment metrics

total_sales = order_items["price"].sum()
total_payments = payments["payment_value"].sum()
average_payment = payments["payment_value"].mean()

print("\nSALES AND PAYMENT ANALYSIS:")
print("Total Product Sales: R$", round(total_sales, 2))
print("Total Payment Value: R$", round(total_payments, 2))
print("Average Payment Record Value: R$", round(average_payment, 2))


# Calculate Average Order Value (AOV)

order_payment_totals = payments.groupby("order_id")["payment_value"].sum()

aov = order_payment_totals.mean()

print("\nAVERAGE ORDER VALUE:")
print("Unique orders with payments:", order_payment_totals.count())
print("Average Order Value: R$", round(aov, 2))


# Load product category translation dataset

category_translation = pd.read_csv(
    os.path.join(dataset_path, "product_category_name_translation.csv")
)

print("\nCATEGORY TRANSLATION DATA:")
print(category_translation.head())


# Merge products with English category translations

products_english = products.merge(
    category_translation,
    on="product_category_name",
    how="left"
)

print("\nPRODUCTS WITH ENGLISH CATEGORIES:")
print(products_english[[
    "product_id",
    "product_category_name",
    "product_category_name_english"
]].head(10))

print("\nTotal products:", len(products_english))
print(
    "Missing English categories:",
    products_english["product_category_name_english"].isnull().sum()
)


# Inspect products with missing English categories

missing_categories = products_english[
    products_english["product_category_name_english"].isnull()
]

print("\nPRODUCTS WITH MISSING CATEGORIES:")
print(missing_categories[[
    "product_id",
    "product_category_name"
]].head(15))

print("\nMissing Portuguese category names:")
print(missing_categories["product_category_name"].value_counts(dropna=False))


# Handle missing English product categories

products_english["product_category_name_english"] = (
    products_english["product_category_name_english"].fillna(
        products_english["product_category_name"]
    )
)

products_english["product_category_name_english"] = (
    products_english["product_category_name_english"].replace({
        "portateis_cozinha_e_preparadores_de_alimentos":
            "kitchen_portables_food_processors",
        "pc_gamer": "pc_gaming"
    })
)

print("\nCATEGORY CLEANING RESULTS:")
print(
    "Missing categories after cleaning:",
    products_english["product_category_name_english"].isnull().sum()
)

print("\nPreviously missing category examples:")
print(
    products_english.loc[
        products_english["product_category_name"].isnull(),
        ["product_id", "product_category_name_english"]
    ].head(10)
)


# Step 20 — Check duplicate product IDs

duplicate_products = products_english["product_id"].duplicated().sum()

print("\nPRODUCT DUPLICATE CHECK:")
print("Total product records:", len(products_english))
print("Duplicate product IDs:", duplicate_products)

if duplicate_products == 0:
    print("Product IDs are unique. Safe to merge.")
else:
    print("Duplicate product IDs found. Investigate before merging.")


# Step 21 — Merge order items with product categories

order_items_category = order_items.merge(
    products_english[[
        "product_id",
        "product_category_name_english"
    ]],
    on="product_id",
    how="left",
    validate="many_to_one"
)

print("\nORDER ITEMS WITH PRODUCT CATEGORIES:")
print(order_items_category.head())

print("\nMERGE VALIDATION:")
print("Original order item records:", len(order_items))
print("Merged order item records:", len(order_items_category))

print(
    "Missing product categories:",
    order_items_category["product_category_name_english"].isnull().sum()
)


# Step 22 — Revenue analysis by product category

# Label missing categories as unknown for analysis
order_items_category["product_category_name_english"] = (
    order_items_category["product_category_name_english"].fillna("unknown")
)

# Group data by product category
category_revenue = (
    order_items_category.groupby("product_category_name_english")
    .agg(
        total_revenue=("price", "sum"),
        units_sold=("order_item_id", "count"),
        average_price=("price", "mean"),
        total_orders=("order_id", "nunique")
    )
    .reset_index()
)

# Sort categories by revenue
category_revenue = category_revenue.sort_values(
    "total_revenue",
    ascending=False
)

print("\nREVENUE BY PRODUCT CATEGORY:")
print(category_revenue.head(15).to_string(index=False))

print("\nUNKNOWN CATEGORY ANALYSIS:")
print(
    category_revenue[
        category_revenue["product_category_name_english"] == "unknown"
    ].to_string(index=False)
)

# Step 23 — Category Revenue Contribution

total_product_revenue = category_revenue["total_revenue"].sum()

category_revenue["revenue_percentage"] = (
    category_revenue["total_revenue"] / total_product_revenue
) * 100

category_revenue["revenue_percentage"] = (
    category_revenue["revenue_percentage"].round(2)
)

print("\nCATEGORY REVENUE CONTRIBUTION:")
print(
    category_revenue[[
        "product_category_name_english",
        "total_revenue",
        "revenue_percentage"
    ]].head(15).to_string(index=False)
)

print("\nTotal Product Revenue: R$", round(total_product_revenue, 2))

# Step 24 — Monthly Sales Trend

orders_for_sales = orders[[
    "order_id",
    "order_purchase_timestamp",
    "order_status"
]]

monthly_sales_data = order_items.merge(
    orders_for_sales,
    on="order_id",
    how="inner",
    validate="many_to_one"
)

monthly_sales_data = monthly_sales_data[
    monthly_sales_data["order_status"] == "delivered"
].copy()

monthly_sales_data["order_month"] = (
    monthly_sales_data["order_purchase_timestamp"].dt.to_period("M")
)

monthly_sales = (
    monthly_sales_data.groupby("order_month")
    .agg(
        total_revenue=("price", "sum"),
        units_sold=("order_item_id", "count"),
        total_orders=("order_id", "nunique")
    )
    .reset_index()
)

monthly_sales["order_month"] = monthly_sales["order_month"].astype(str)

print("\nMONTHLY SALES TREND — DELIVERED ORDERS:")
print(monthly_sales.to_string(index=False))

print("\nTOTAL DELIVERED PRODUCT REVENUE: R$", round(
    monthly_sales["total_revenue"].sum(), 2
))

# Step 25 — Improved Monthly Sales Visualization

import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

monthly_sales["order_month"] = pd.PeriodIndex(
    monthly_sales["order_month"], freq="M"
)

all_months = pd.period_range(
    start=monthly_sales["order_month"].min(),
    end=monthly_sales["order_month"].max(),
    freq="M"
)

monthly_sales = (
    monthly_sales.set_index("order_month")
    .reindex(all_months, fill_value=0)
    .rename_axis("order_month")
    .reset_index()
)

monthly_sales["order_month"] = monthly_sales["order_month"].astype(str)

plt.figure(figsize=(14, 6))

plt.plot(
    monthly_sales["order_month"],
    monthly_sales["total_revenue"],
    marker="o"
)

plt.title("Monthly Product Revenue — Delivered Orders")
plt.xlabel("Month")
plt.ylabel("Revenue (R$)")

plt.gca().yaxis.set_major_formatter(
    FuncFormatter(lambda value, position: f"R${value:,.0f}")
)

plt.xticks(rotation=45)
plt.grid(True)
plt.tight_layout()

plt.show()

# Step 26 — Top 10 Product Categories by Revenue

top_categories = category_revenue[
    category_revenue["product_category_name_english"] != "unknown"
].head(10)

plt.figure(figsize=(12, 6))

bars = plt.barh(
    top_categories["product_category_name_english"],
    top_categories["total_revenue"]
)

plt.title("Top 10 Product Categories by Revenue")
plt.xlabel("Revenue (R$)")
plt.ylabel("Product Category")

plt.gca().invert_yaxis()

plt.gca().xaxis.set_major_formatter(
    FuncFormatter(lambda value, position: f"R${value:,.0f}")
)

for bar in bars:
    value = bar.get_width()
    plt.text(
        value + 10000,
        bar.get_y() + bar.get_height() / 2,
        f"R${value:,.0f}",
        va="center"
    )

plt.tight_layout()
plt.show()

# Step 27 — Customer Purchase Analysis

customer_orders = orders.merge(
    customers[["customer_id", "customer_unique_id"]],
    on="customer_id",
    how="left",
    validate="one_to_one"
)

customer_orders = customer_orders[
    customer_orders["order_status"] == "delivered"
].copy()

order_payment_totals = (
    payments.groupby("order_id")["payment_value"]
    .sum()
    .reset_index()
)

customer_orders = customer_orders.merge(
    order_payment_totals,
    on="order_id",
    how="left",
    validate="one_to_one"
)

customer_analysis = (
    customer_orders.groupby("customer_unique_id")
    .agg(
        total_orders=("order_id", "nunique"),
        total_spent=("payment_value", "sum"),
        average_order_value=("payment_value", "mean")
    )
    .reset_index()
)

customer_analysis = customer_analysis.sort_values(
    "total_spent",
    ascending=False
)

print("\nCUSTOMER PURCHASE ANALYSIS:")
print("Total unique customers:", len(customer_analysis))
print(
    "Repeat customers:",
    (customer_analysis["total_orders"] > 1).sum()
)
print(
    "One-time customers:",
    (customer_analysis["total_orders"] == 1).sum()
)

print("\nTOP 10 CUSTOMERS BY TOTAL SPENDING:")
print(
    customer_analysis.head(10).to_string(index=False)
)

# Step 28 — Customer Repeat Purchase Rate

repeat_customers = (
    customer_analysis["total_orders"] > 1
).sum()

one_time_customers = (
    customer_analysis["total_orders"] == 1
).sum()

total_customers = len(customer_analysis)

repeat_percentage = (
    repeat_customers / total_customers
) * 100

one_time_percentage = (
    one_time_customers / total_customers
) * 100

print("\nCUSTOMER RETENTION ANALYSIS:")
print("Total Customers:", total_customers)

print(
    "Repeat Customers:",
    repeat_customers,
    f"({repeat_percentage:.2f}%)"
)

print(
    "One-Time Customers:",
    one_time_customers,
    f"({one_time_percentage:.2f}%)"
)

# Step 29 — Customer Retention Visualization

customer_types = ["One-Time Customers", "Repeat Customers"]

customer_counts = [
    one_time_customers,
    repeat_customers
]

plt.figure(figsize=(9, 5))

bars = plt.bar(customer_types, customer_counts)

plt.title("One-Time vs Repeat Customers")
plt.xlabel("Customer Type")
plt.ylabel("Number of Customers")

for bar in bars:
    value = bar.get_height()
    percentage = (value / total_customers) * 100

    plt.text(
        bar.get_x() + bar.get_width() / 2,
        value + 500,
        f"{int(value):,} ({percentage:.2f}%)",
        ha="center"
    )

plt.tight_layout()
plt.show()

# Step 30 — Customer Purchase Frequency Distribution

customer_analysis["purchase_frequency_group"] = customer_analysis[
    "total_orders"
].apply(
    lambda x: "1 Order" if x == 1
    else "2 Orders" if x == 2
    else "3+ Orders"
)

frequency_analysis = (
    customer_analysis.groupby("purchase_frequency_group")
    .agg(
        total_customers=("customer_unique_id", "count"),
        total_revenue=("total_spent", "sum")
    )
    .reset_index()
)

frequency_analysis["customer_percentage"] = (
    frequency_analysis["total_customers"] /
    len(customer_analysis) * 100
).round(2)

print("\nCUSTOMER PURCHASE FREQUENCY:")
print(
    frequency_analysis.to_string(index=False)
)

# Step 31 — Customer Purchase Frequency Chart

plt.figure(figsize=(9, 5))

bars = plt.bar(
    frequency_analysis["purchase_frequency_group"],
    frequency_analysis["total_customers"]
)

plt.title("Customer Purchase Frequency Distribution")
plt.xlabel("Number of Delivered Orders")
plt.ylabel("Number of Customers")

for bar in bars:
    value = bar.get_height()
    plt.text(
        bar.get_x() + bar.get_width() / 2,
        value + 500,
        f"{int(value):,}",
        ha="center"
    )

plt.tight_layout()
plt.show()

# Step 32 — Customer Spending Segmentation

low_limit = customer_analysis["total_spent"].quantile(0.50)
high_limit = customer_analysis["total_spent"].quantile(0.90)

customer_analysis["spending_segment"] = customer_analysis[
    "total_spent"
].apply(
    lambda x: "Low Spender" if x <= low_limit
    else "Medium Spender" if x <= high_limit
    else "High Spender"
)

spending_segments = (
    customer_analysis.groupby("spending_segment")
    .agg(
        total_customers=("customer_unique_id", "count"),
        total_spending=("total_spent", "sum"),
        average_spending=("total_spent", "mean")
    )
    .reset_index()
)

spending_segments["customer_percentage"] = (
    spending_segments["total_customers"] /
    len(customer_analysis) * 100
).round(2)

print("\nCUSTOMER SPENDING SEGMENTATION:")
print("50th percentile threshold: R$", round(low_limit, 2))
print("90th percentile threshold: R$", round(high_limit, 2))
print(spending_segments.to_string(index=False))

# Step 33 — Customer Spending Segment Visualization

segment_order = ["Low Spender", "Medium Spender", "High Spender"]

spending_segments["spending_segment"] = pd.Categorical(
    spending_segments["spending_segment"],
    categories=segment_order,
    ordered=True
)

spending_segments = spending_segments.sort_values("spending_segment")

plt.figure(figsize=(9, 5))

bars = plt.bar(
    spending_segments["spending_segment"].astype(str),
    spending_segments["total_customers"]
)

plt.title("Customer Distribution by Spending Segment")
plt.xlabel("Spending Segment")
plt.ylabel("Number of Customers")

for bar in bars:
    value = bar.get_height()
    plt.text(
        bar.get_x() + bar.get_width() / 2,
        value + 500,
        f"{int(value):,}",
        ha="center"
    )

plt.tight_layout()
plt.show()

# Step 34 — Revenue contribution by spending segment

spending_segments["revenue_percentage"] = (
    spending_segments["total_spending"] /
    spending_segments["total_spending"].sum()
) * 100

spending_segments["revenue_percentage"] = (
    spending_segments["revenue_percentage"].round(2)
)

print("\nREVENUE CONTRIBUTION BY SPENDING SEGMENT:")

print(
    spending_segments[[
        "spending_segment",
        "total_customers",
        "total_spending",
        "revenue_percentage"
    ]].to_string(index=False)
)

# Step 35 — Customer review analysis

reviews["review_score"] = pd.to_numeric(
    reviews["review_score"],
    errors="coerce"
)

review_analysis = (
    reviews.groupby("review_score")
    .agg(
        total_reviews=("review_id", "count")
    )
    .reset_index()
)

review_analysis["review_percentage"] = (
    review_analysis["total_reviews"] /
    review_analysis["total_reviews"].sum()
) * 100

review_analysis["review_percentage"] = (
    review_analysis["review_percentage"].round(2)
)

print("\nCUSTOMER REVIEW SCORE DISTRIBUTION:")

print(
    review_analysis.to_string(index=False)
)

print("\nOVERALL CUSTOMER SATISFACTION:")
print("Total reviews:", reviews["review_score"].count())
print(
    "Average review score:",
    round(reviews["review_score"].mean(), 2)
)

# Step 36 — Customer satisfaction categories

reviews["satisfaction"] = reviews["review_score"].apply(
    lambda x: "Positive" if x >= 4
    else "Neutral" if x == 3
    else "Negative"
)

satisfaction_analysis = (
    reviews.groupby("satisfaction")
    .agg(
        total_reviews=("review_id", "count")
    )
    .reset_index()
)

satisfaction_analysis["percentage"] = (
    satisfaction_analysis["total_reviews"] /
    satisfaction_analysis["total_reviews"].sum()
) * 100

satisfaction_analysis["percentage"] = (
    satisfaction_analysis["percentage"].round(2)
)

print("\nCUSTOMER SATISFACTION ANALYSIS:")

print(
    satisfaction_analysis.to_string(index=False)
)

# Step 37 — Customer satisfaction visualization

satisfaction_order = ["Positive", "Neutral", "Negative"]

satisfaction_analysis["satisfaction"] = pd.Categorical(
    satisfaction_analysis["satisfaction"],
    categories=satisfaction_order,
    ordered=True
)

satisfaction_analysis = satisfaction_analysis.sort_values(
    "satisfaction"
)

plt.figure(figsize=(9, 5))

bars = plt.bar(
    satisfaction_analysis["satisfaction"].astype(str),
    satisfaction_analysis["total_reviews"]
)

plt.title("Customer Satisfaction Distribution")
plt.xlabel("Satisfaction Category")
plt.ylabel("Number of Reviews")

for bar in bars:
    value = bar.get_height()
    percentage = (value / reviews["review_score"].count()) * 100

    plt.text(
        bar.get_x() + bar.get_width() / 2,
        value + 500,
        f"{int(value):,} ({percentage:.2f}%)",
        ha="center"
    )

plt.tight_layout()
plt.show()

# Step 38 — Delivery performance analysis

delivered_orders = orders[
    orders["order_status"] == "delivered"
].copy()

delivered_orders["delivery_status"] = delivered_orders.apply(
    lambda row: "On Time"
    if row["order_delivered_customer_date"] <=
       row["order_estimated_delivery_date"]
    else "Late",
    axis=1
)

delivery_analysis = (
    delivered_orders.groupby("delivery_status")
    .agg(
        total_orders=("order_id", "count")
    )
    .reset_index()
)

delivery_analysis["percentage"] = (
    delivery_analysis["total_orders"] /
    delivery_analysis["total_orders"].sum()
) * 100

delivery_analysis["percentage"] = (
    delivery_analysis["percentage"].round(2)
)

print("\nDELIVERY PERFORMANCE ANALYSIS:")

print(
    delivery_analysis.to_string(index=False)
)
# Step 38 — Improved delivery performance analysis

delivered_orders = orders[
    orders["order_status"] == "delivered"
].copy()

# Separate orders with missing delivery dates
missing_delivery_dates = delivered_orders[
    delivered_orders["order_delivered_customer_date"].isnull() |
    delivered_orders["order_estimated_delivery_date"].isnull()
]

# Keep only orders with both delivery dates available
valid_delivery_orders = delivered_orders.dropna(
    subset=[
        "order_delivered_customer_date",
        "order_estimated_delivery_date"
    ]
).copy()

# Classify delivery performance
valid_delivery_orders["delivery_status"] = (
    valid_delivery_orders["order_delivered_customer_date"] <=
    valid_delivery_orders["order_estimated_delivery_date"]
).map({
    True: "On Time",
    False: "Late"
})

delivery_analysis = (
    valid_delivery_orders.groupby("delivery_status")
    .agg(total_orders=("order_id", "count"))
    .reset_index()
)

delivery_analysis["percentage"] = (
    delivery_analysis["total_orders"] /
    delivery_analysis["total_orders"].sum()
) * 100

delivery_analysis["percentage"] = (
    delivery_analysis["percentage"].round(2)
)

print("\nIMPROVED DELIVERY PERFORMANCE ANALYSIS:")
print(delivery_analysis.to_string(index=False))

print("\nMISSING DELIVERY DATE ANALYSIS:")
print("Total delivered orders:", len(delivered_orders))
print("Orders with missing delivery dates:", len(missing_delivery_dates))
print("Orders with valid delivery dates:", len(valid_delivery_orders))

# Step 39 — Delivery performance visualization

plt.figure(figsize=(9, 5))

bars = plt.bar(
    delivery_analysis["delivery_status"],
    delivery_analysis["total_orders"]
)

plt.title("On-Time vs Late Delivery Performance")
plt.xlabel("Delivery Status")
plt.ylabel("Number of Orders")

for bar in bars:
    value = bar.get_height()
    percentage = (
        value / len(valid_delivery_orders)
    ) * 100

    plt.text(
        bar.get_x() + bar.get_width() / 2,
        value + 500,
        f"{int(value):,} ({percentage:.2f}%)",
        ha="center"
    )

plt.tight_layout()
plt.show()
# Step 40 — Delivery time analysis

valid_delivery_orders["delivery_days"] = (
    valid_delivery_orders["order_delivered_customer_date"] -
    valid_delivery_orders["order_purchase_timestamp"]
).dt.total_seconds() / 86400

print("\nDELIVERY TIME ANALYSIS:")

print(
    "Average delivery days:",
    round(valid_delivery_orders["delivery_days"].mean(), 2)
)

print(
    "Fastest delivery days:",
    round(valid_delivery_orders["delivery_days"].min(), 2)
)

print(
    "Slowest delivery days:",
    round(valid_delivery_orders["delivery_days"].max(), 2)
)
# Step 41 — Delivery time distribution

plt.figure(figsize=(10, 5))

plt.hist(
    valid_delivery_orders["delivery_days"],
    bins=30,
    edgecolor="black"
)

plt.title("Distribution of Order Delivery Time")
plt.xlabel("Delivery Time (Days)")
plt.ylabel("Number of Orders")

plt.axvline(
    valid_delivery_orders["delivery_days"].mean(),
    linestyle="--",
    label="Average Delivery Time"
)

plt.legend()
plt.tight_layout()
plt.show()

# Step 42 — Delivery delay analysis

valid_delivery_orders["delay_days"] = (
    valid_delivery_orders["order_delivered_customer_date"] -
    valid_delivery_orders["order_estimated_delivery_date"]
).dt.total_seconds() / 86400

print("\nDELIVERY DELAY ANALYSIS:")

print(
    "Average delay (days):",
    round(valid_delivery_orders["delay_days"].mean(), 2)
)

print(
    "Maximum delay (days):",
    round(valid_delivery_orders["delay_days"].max(), 2)
)

print(
    "Maximum early delivery (days):",
    round(valid_delivery_orders["delay_days"].min(), 2)
)

print(
    "Orders delivered early:",
    (valid_delivery_orders["delay_days"] < 0).sum()
)

print(
    "Orders delivered exactly on estimated date:",
    (valid_delivery_orders["delay_days"] == 0).sum()
)

print(
    "Orders delivered late:",
    (valid_delivery_orders["delay_days"] > 0).sum()
)
# Step 43 — Early vs Late delivery visualization

delivery_delay_summary = {
    "Delivery Timing": [
        "Early",
        "Late"
    ],
    "Total Orders": [
        (valid_delivery_orders["delay_days"] < 0).sum(),
        (valid_delivery_orders["delay_days"] > 0).sum()
    ]
}

delivery_delay_df = pd.DataFrame(delivery_delay_summary)

plt.figure(figsize=(9, 5))

bars = plt.bar(
    delivery_delay_df["Delivery Timing"],
    delivery_delay_df["Total Orders"]
)

plt.title("Early vs Late Delivery Distribution")
plt.xlabel("Delivery Timing")
plt.ylabel("Number of Orders")

for bar in bars:
    value = bar.get_height()
    percentage = value / len(valid_delivery_orders) * 100

    plt.text(
        bar.get_x() + bar.get_width() / 2,
        value + 500,
        f"{int(value):,} ({percentage:.2f}%)",
        ha="center"
    )

plt.tight_layout()
plt.show()

# Step 44 — Top 10 most delayed orders

top_delayed_orders = valid_delivery_orders.sort_values(
    "delay_days",
    ascending=False
)

print("\nTOP 10 MOST DELAYED ORDERS:")

print(
    top_delayed_orders[[
        "order_id",
        "order_purchase_timestamp",
        "order_estimated_delivery_date",
        "order_delivered_customer_date",
        "delay_days"
    ]].head(10).to_string(index=False)
)

# Step 45 — Investigate extreme delivery delays

extreme_delays = valid_delivery_orders[
    valid_delivery_orders["delay_days"] >= 100
].copy()

extreme_delays["actual_delivery_day"] = (
    extreme_delays["order_delivered_customer_date"].dt.date
)

delivery_date_counts = (
    extreme_delays.groupby("actual_delivery_day")
    .agg(
        total_orders=("order_id", "count"),
        average_delay=("delay_days", "mean"),
        maximum_delay=("delay_days", "max")
    )
    .reset_index()
    .sort_values("total_orders", ascending=False)
)

print("\nEXTREME DELIVERY DELAY ANALYSIS:")

print("Orders delayed by 100+ days:", len(extreme_delays))

print("\nDELIVERY DATES WITH THE MOST EXTREME DELAYS:")

print(
    delivery_date_counts.head(10).to_string(index=False)
)

# Step 45 — Investigate extreme delivery delay cluster

extreme_delays = valid_delivery_orders[
    valid_delivery_orders["delay_days"] >= 100
].copy()

cluster_orders = extreme_delays[
    extreme_delays["order_delivered_customer_date"].dt.date ==
    pd.Timestamp("2017-09-19").date()
].copy()

cluster_analysis = cluster_orders.merge(
    customers[["customer_id", "customer_state"]],
    on="customer_id",
    how="left",
    validate="one_to_one"
)

print("\nSEPTEMBER 19, 2017 — EXTREME DELAY CLUSTER")

print("\nOrders by customer state:")
print(
    cluster_analysis["customer_state"]
    .value_counts()
    .to_string()
)

print("\nCluster summary:")
print("Total orders:", len(cluster_analysis))
print(
    "Average delay:",
    round(cluster_analysis["delay_days"].mean(), 2),
    "days"
)
print(
    "Maximum delay:",
    round(cluster_analysis["delay_days"].max(), 2),
    "days"
)


# Step 46 — Investigate sellers involved in extreme delays

sellers = pd.read_csv(
    os.path.join(dataset_path, "olist_sellers_dataset.csv")
)

cluster_items = cluster_orders[
    ["order_id", "delay_days"]
].merge(
    order_items[["order_id", "seller_id"]],
    on="order_id",
    how="left"
)

cluster_items = cluster_items.merge(
    sellers[["seller_id", "seller_state"]],
    on="seller_id",
    how="left",
    validate="many_to_one"
)

print("\nSELLER STATE DISTRIBUTION — EXTREME DELAY CLUSTER")

print(
    cluster_items["seller_state"]
    .value_counts(dropna=False)
    .to_string()
)

print("\nTOP SELLERS INVOLVED IN THE CLUSTER")

seller_cluster_analysis = (
    cluster_items.groupby("seller_id")
    .agg(
        total_order_items=("order_id", "count"),
        unique_orders=("order_id", "nunique"),
        average_delay=("delay_days", "mean")
    )
    .reset_index()
    .sort_values("unique_orders", ascending=False)
)

print(
    seller_cluster_analysis.head(10).to_string(index=False)
)

print("\nTotal unique sellers:", cluster_items["seller_id"].nunique())
print("Total unique orders:", cluster_items["order_id"].nunique())


# Step 47 — Compare customer and seller states

customer_seller_analysis = cluster_orders[
    ["order_id", "delay_days", "customer_id"]
].merge(
    customers[["customer_id", "customer_state"]],
    on="customer_id",
    how="left",
    validate="many_to_one"
).merge(
    order_items[["order_id", "seller_id"]],
    on="order_id",
    how="left"
).merge(
    sellers[["seller_id", "seller_state"]],
    on="seller_id",
    how="left",
    validate="many_to_one"
)

customer_seller_analysis["route_type"] = (
    customer_seller_analysis["customer_state"] ==
    customer_seller_analysis["seller_state"]
).map({
    True: "Same State",
    False: "Different State"
})

route_analysis = (
    customer_seller_analysis.groupby("route_type")
    .agg(
        total_order_items=("order_id", "count"),
        unique_orders=("order_id", "nunique"),
        average_delay=("delay_days", "mean")
    )
    .reset_index()
)

print("\nCUSTOMER-SELLER STATE COMPARISON")
print(route_analysis.to_string(index=False))


# Step 48 — Compare same-state and cross-state delivery performance

all_order_routes = valid_delivery_orders[
    ["order_id", "customer_id", "delay_days"]
].merge(
    customers[["customer_id", "customer_state"]],
    on="customer_id",
    how="left",
    validate="many_to_one"
).merge(
    order_items[["order_id", "seller_id"]],
    on="order_id",
    how="left"
).merge(
    sellers[["seller_id", "seller_state"]],
    on="seller_id",
    how="left",
    validate="many_to_one"
)

all_order_routes["is_cross_state"] = (
    all_order_routes["customer_state"] !=
    all_order_routes["seller_state"]
)

# Classify each order once, even if it contains multiple items
order_route_summary = (
    all_order_routes.groupby("order_id")
    .agg(
        delay_days=("delay_days", "first"),
        has_cross_state=("is_cross_state", "any")
    )
    .reset_index()
)

order_route_summary["route_type"] = (
    order_route_summary["has_cross_state"]
).map({
    True: "Has Cross-State Seller",
    False: "Same-State Sellers Only"
})

route_performance = (
    order_route_summary.groupby("route_type")
    .agg(
        total_orders=("order_id", "count"),
        average_delay_days=("delay_days", "mean"),
        late_orders=("delay_days", lambda x: (x > 0).sum())
    )
    .reset_index()
)

route_performance["late_percentage"] = (
    route_performance["late_orders"] /
    route_performance["total_orders"] * 100
).round(2)

route_performance["average_delay_days"] = (
    route_performance["average_delay_days"].round(2)
)

print("\nDELIVERY PERFORMANCE BY SHIPPING ROUTE")
print(route_performance.to_string(index=False))


# Step 49 — Final data quality audit

datasets = {
    "Orders": orders,
    "Customers": customers,
    "Order Items": order_items,
    "Payments": payments,
    "Products": products,
    "Reviews": reviews,
    "Sellers": sellers
}

print("\nFINAL DATA QUALITY AUDIT")

for name, df in datasets.items():
    print(f"\n{name}")
    print("Total rows:", len(df))
    print("Duplicate rows:", df.duplicated().sum())
    print("Total missing values:", df.isnull().sum().sum())

    print("\nMissing values by column:")
    print(df.isnull().sum()[df.isnull().sum() > 0])


# Step 50 — Primary and composite key validation

key_checks = {
    "Orders": (orders, ["order_id"]),
    "Customers": (customers, ["customer_id"]),
    "Order Items": (order_items, ["order_id", "order_item_id"]),
    "Payments": (payments, ["order_id", "payment_sequential"]),
    "Products": (products, ["product_id"]),
    "Sellers": (sellers, ["seller_id"]),
    "Reviews": (reviews, ["review_id"])
}

print("\nPRIMARY AND COMPOSITE KEY VALIDATION")

for name, (df, key_columns) in key_checks.items():

    duplicate_count = df.duplicated(
        subset=key_columns
    ).sum()

    print(f"\n{name}")
    print("Key columns:", key_columns)
    print("Duplicate key combinations:", duplicate_count)

# Step 51 — Investigate duplicate review IDs

print("\nREVIEW ID DUPLICATE INVESTIGATION")

print(
    "Total review records:",
    len(reviews)
)

print(
    "Unique review IDs:",
    reviews["review_id"].nunique()
)

print(
    "Duplicate review ID records:",
    reviews["review_id"].duplicated().sum()
)

# Check whether review_id and order_id together are unique
print(
    "Duplicate review_id + order_id combinations:",
    reviews.duplicated(
        subset=["review_id", "order_id"]
    ).sum()
)

# Find review IDs linked to multiple orders
review_order_counts = (
    reviews.groupby("review_id")["order_id"]
    .nunique()
)

print(
    "\nReview IDs linked to multiple orders:",
    (review_order_counts > 1).sum()
)

# Display examples of repeated review IDs
duplicate_review_ids = reviews[
    reviews["review_id"].duplicated(keep=False)
].sort_values("review_id")

print("\nSAMPLE REPEATED REVIEW IDs:")

print(
    duplicate_review_ids[[
        "review_id",
        "order_id",
        "review_score",
        "review_creation_date"
    ]].head(20).to_string(index=False)
)

# Step 52 — Check review records per order

reviews_per_order = reviews.groupby("order_id").size()

print("\nREVIEW-TO-ORDER RELATIONSHIP")

print("Total orders with reviews:", reviews["order_id"].nunique())

print(
    "Orders with multiple review records:",
    (reviews_per_order > 1).sum()
)

print(
    "Maximum reviews for one order:",
    reviews_per_order.max()
)

print("\nOrders with multiple reviews:")

print(
    reviews_per_order[reviews_per_order > 1]
    .head(10)
    .to_string()
)


# Step 53 — Inspect orders with multiple review records

multiple_review_orders = reviews_per_order[
    reviews_per_order > 1
].index

sample_multiple_reviews = reviews[
    reviews["order_id"].isin(multiple_review_orders)
].sort_values(
    ["order_id", "review_creation_date"]
)

print("\nSAMPLE ORDERS WITH MULTIPLE REVIEWS")

print(
    sample_multiple_reviews[[
        "order_id",
        "review_id",
        "review_score",
        "review_creation_date",
        "review_answer_timestamp",
        "review_comment_title",
        "review_comment_message"
    ]].head(15).to_string(index=False)
)

# Step 54 — Review score quality check

print("\nREVIEW SCORE QUALITY CHECK")

print(
    "Missing review scores:",
    reviews["review_score"].isnull().sum()
)

print(
    "Invalid review scores:",
    (~reviews["review_score"].between(1, 5)).sum()
)

print("\nReview score distribution:")

print(
    reviews["review_score"]
    .value_counts()
    .sort_index()
    .to_string()
)

# Step 55 — Check exact duplicate review records

print("\nEXACT DUPLICATE REVIEW CHECK")

print(
    "Exact duplicate review rows:",
    reviews.duplicated().sum()
)

print(
    "Duplicate rows excluding review_id:",
    reviews.drop(columns=["review_id"]).duplicated().sum()
)

# Step 56 — Review to Orders referential integrity

review_order_check = reviews.merge(
    orders[["order_id"]],
    on="order_id",
    how="left",
    indicator=True
)

orphan_reviews = review_order_check[
    review_order_check["_merge"] == "left_only"
]

print("\nREVIEW-ORDER REFERENTIAL INTEGRITY")

print("Total review records:", len(reviews))

print(
    "Reviews linked to existing orders:",
    (review_order_check["_merge"] == "both").sum()
)

print(
    "Reviews without matching orders:",
    len(orphan_reviews)
)

# Step 57 — Order Items Referential Integrity Check

# Check whether every order item references an existing product
product_check = order_items.merge(
    products[["product_id"]],
    on="product_id",
    how="left",
    indicator=True
)

# Check whether every order item references an existing seller
seller_check = order_items.merge(
    sellers[["seller_id"]],
    on="seller_id",
    how="left",
    indicator=True
)

print("\nORDER ITEMS — REFERENTIAL INTEGRITY")

print("Total order item records:", len(order_items))

print(
    "Items linked to existing products:",
    (product_check["_merge"] == "both").sum()
)

print(
    "Items without matching products:",
    (product_check["_merge"] == "left_only").sum()
)

print(
    "Items linked to existing sellers:",
    (seller_check["_merge"] == "both").sum()
)

print(
    "Items without matching sellers:",
    (seller_check["_merge"] == "left_only").sum()
)

# Step 58 — Payment to Orders Referential Integrity

payment_order_check = payments.merge(
    orders[["order_id"]],
    on="order_id",
    how="left",
    indicator=True
)

orphan_payments = payment_order_check[
    payment_order_check["_merge"] == "left_only"
]

print("\nPAYMENT-ORDER REFERENTIAL INTEGRITY")

print("Total payment records:", len(payments))

print(
    "Payments linked to existing orders:",
    (payment_order_check["_merge"] == "both").sum()
)

print(
    "Payments without matching orders:",
    len(orphan_payments)
)

# Step 59 — Final Referential Integrity Summary

integrity_results = {
    "Reviews to Orders": [
        len(reviews),
        (review_order_check["_merge"] == "both").sum(),
        len(orphan_reviews)
    ],
    "Order Items to Products": [
        len(order_items),
        (product_check["_merge"] == "both").sum(),
        (product_check["_merge"] == "left_only").sum()
    ],
    "Order Items to Sellers": [
        len(order_items),
        (seller_check["_merge"] == "both").sum(),
        (seller_check["_merge"] == "left_only").sum()
    ],
    "Payments to Orders": [
        len(payments),
        (payment_order_check["_merge"] == "both").sum(),
        len(orphan_payments)
    ]
}

integrity_report = pd.DataFrame(
    integrity_results,
    index=[
        "Total Records",
        "Successfully Matched",
        "Unmatched Records"
    ]
)

print("\nFINAL REFERENTIAL INTEGRITY REPORT")
print(integrity_report.to_string())

# Step 61 — Inspect columns of all main datasets

datasets = {
    "Orders": orders,
    "Customers": customers,
    "Order Items": order_items,
    "Products": products,
    "Payments": payments,
    "Reviews": reviews,
    "Sellers": sellers
}

print("\nDATASET COLUMN INSPECTION")

for name, df in datasets.items():
    print(f"\n{name}")
    print("Columns:", df.columns.tolist())
    print("Total columns:", len(df.columns))

# Step 63 — Prepare Clean Orders Dataset

clean_orders = orders[[
    "order_id",
    "customer_id",
    "order_status",
    "order_purchase_timestamp",
    "order_approved_at",
    "order_delivered_carrier_date",
    "order_delivered_customer_date",
    "order_estimated_delivery_date",
    "delivery_days"
]].copy()

# Check dataset
print("\nCLEAN ORDERS DATASET")

print("Total records:", len(clean_orders))
print("Total columns:", len(clean_orders.columns))

print("\nMissing values:")
print(clean_orders.isnull().sum())

print("\nData types:")
print(clean_orders.dtypes)

# Step 64 — Prepare Clean Customers Dataset

clean_customers = customers[[
    "customer_id",
    "customer_unique_id",
    "customer_zip_code_prefix",
    "customer_city",
    "customer_state"
]].copy()

print("\nCLEAN CUSTOMERS DATASET")

print("Total records:", len(clean_customers))
print("Total columns:", len(clean_customers.columns))

print("\nMissing values:")
print(clean_customers.isnull().sum())

print("\nDuplicate customer IDs:")
print(clean_customers["customer_id"].duplicated().sum())

print("\nData types:")
print(clean_customers.dtypes)
# Step 65 — Prepare Clean Order Items Dataset

clean_order_items = order_items[[
    "order_id",
    "order_item_id",
    "product_id",
    "seller_id",
    "shipping_limit_date",
    "price",
    "freight_value"
]].copy()

# Convert shipping deadline to datetime
clean_order_items["shipping_limit_date"] = pd.to_datetime(
    clean_order_items["shipping_limit_date"],
    errors="coerce"
)

print("\nCLEAN ORDER ITEMS DATASET")

print("Total records:", len(clean_order_items))
print("Total columns:", len(clean_order_items.columns))

print("\nMissing values:")
print(clean_order_items.isnull().sum())

print("\nData types:")
print(clean_order_items.dtypes)

print("\nDuplicate order and item combinations:")
print(
    clean_order_items.duplicated(
        subset=["order_id", "order_item_id"]
    ).sum()
)
# Step 66 — Prepare Clean Products Dataset

clean_products = products_english[[
    "product_id",
    "product_category_name_english",
    "product_weight_g",
    "product_length_cm",
    "product_height_cm",
    "product_width_cm"
]].copy()

# Replace missing category names with unknown
clean_products["product_category_name_english"] = (
    clean_products["product_category_name_english"].fillna("unknown")
)

print("\nCLEAN PRODUCTS DATASET")
print("Total records:", len(clean_products))
print("Total columns:", len(clean_products.columns))

print("\nMissing values:")
print(clean_products.isnull().sum())

print("\nDuplicate product IDs:")
print(clean_products["product_id"].duplicated().sum())

print("\nTop 10 product categories:")
print(clean_products["product_category_name_english"].value_counts().head(10))

print("\nData types:")
print(clean_products.dtypes)
# Step 67 — Prepare Clean Payments Dataset

clean_payments = payments[[
    "order_id",
    "payment_sequential",
    "payment_type",
    "payment_installments",
    "payment_value"
]].copy()

print("\nCLEAN PAYMENTS DATASET")

print("Total records:", len(clean_payments))
print("Total columns:", len(clean_payments.columns))

print("\nMissing values:")
print(clean_payments.isnull().sum())

print("\nDuplicate order and payment combinations:")
print(
    clean_payments.duplicated(
        subset=["order_id", "payment_sequential"]
    ).sum()
)

print("\nData types:")
print(clean_payments.dtypes)

print("\nPayment types:")
print(clean_payments["payment_type"].value_counts())
# Step 68 — Prepare Clean Reviews Dataset

clean_reviews = reviews[[
    "review_id",
    "order_id",
    "review_score",
    "review_comment_title",
    "review_comment_message",
    "review_creation_date",
    "review_answer_timestamp",
    "satisfaction"
]].copy()

# Convert review dates to datetime
clean_reviews["review_creation_date"] = pd.to_datetime(
    clean_reviews["review_creation_date"],
    errors="coerce"
)

clean_reviews["review_answer_timestamp"] = pd.to_datetime(
    clean_reviews["review_answer_timestamp"],
    errors="coerce"
)

print("\nCLEAN REVIEWS DATASET")

print("Total records:", len(clean_reviews))
print("Total columns:", len(clean_reviews.columns))

print("\nMissing values:")
print(clean_reviews.isnull().sum())

print("\nReview score distribution:")
print(clean_reviews["review_score"].value_counts().sort_index())

print("\nDuplicate review and order combinations:")
print(
    clean_reviews.duplicated(
        subset=["review_id", "order_id"]
    ).sum()
)

print("\nData types:")
print(clean_reviews.dtypes)
# Step 69 — Prepare Clean Sellers Dataset

clean_sellers = sellers[[
    "seller_id",
    "seller_zip_code_prefix",
    "seller_city",
    "seller_state"
]].copy()

print("\nCLEAN SELLERS DATASET")

print("Total records:", len(clean_sellers))
print("Total columns:", len(clean_sellers.columns))

print("\nMissing values:")
print(clean_sellers.isnull().sum())

print("\nDuplicate seller IDs:")
print(clean_sellers["seller_id"].duplicated().sum())

print("\nTop 10 seller states:")
print(clean_sellers["seller_state"].value_counts().head(10))

print("\nData types:")
print(clean_sellers.dtypes)
# Step 70 — Export Cleaned Datasets

output_path = os.path.join(project_path, "cleaned_data")
os.makedirs(output_path, exist_ok=True)

clean_orders.to_csv(os.path.join(output_path, "clean_orders.csv"), index=False)
clean_customers.to_csv(os.path.join(output_path, "clean_customers.csv"), index=False)
clean_order_items.to_csv(os.path.join(output_path, "clean_order_items.csv"), index=False)
clean_products.to_csv(os.path.join(output_path, "clean_products.csv"), index=False)
clean_payments.to_csv(os.path.join(output_path, "clean_payments.csv"), index=False)
clean_reviews.to_csv(os.path.join(output_path, "clean_reviews.csv"), index=False)
clean_sellers.to_csv(os.path.join(output_path, "clean_sellers.csv"), index=False)

print("\nALL CLEANED DATASETS EXPORTED SUCCESSFULLY")

print("\nExported files:")
for file in os.listdir(output_path):
    if file.endswith(".csv"):
        print(file)
        # Step 71 — Validate Exported CSV Files

print("\nEXPORTED DATASET VALIDATION")

exported_datasets = {
    "clean_orders.csv": clean_orders,
    "clean_customers.csv": clean_customers,
    "clean_order_items.csv": clean_order_items,
    "clean_products.csv": clean_products,
    "clean_payments.csv": clean_payments,
    "clean_reviews.csv": clean_reviews,
    "clean_sellers.csv": clean_sellers
}

for filename, original_df in exported_datasets.items():

    file_path = os.path.join(output_path, filename)

    exported_df = pd.read_csv(file_path)

    print("\nFile:", filename)
    print("Original records:", len(original_df))
    print("Exported records:", len(exported_df))
    print("Original columns:", len(original_df.columns))
    print("Exported columns:", len(exported_df.columns))

    if (
        len(original_df) == len(exported_df)
        and list(original_df.columns) == list(exported_df.columns)
    ):
        print("Validation: PASSED")
    else:
        print("Validation: FAILED")
