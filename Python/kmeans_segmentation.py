import os
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import numpy as np
project_path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Step 88 — Load Customer RFM Data

file_path = os.path.join(project_path, "cleaned_data", "customer_rfm.csv")

rfm = pd.read_csv(file_path)

print("\nRFM DATA LOADED")
print("Dataset shape:", rfm.shape)

print("\nCOLUMNS:")
print(rfm.columns.tolist())

print("\nSAMPLE DATA:")
print(rfm.head())

print("\nMISSING VALUES:")
print(rfm.isnull().sum())

print("\nDATA TYPES:")
print(rfm.dtypes)
# Step 89 — Prepare RFM Data for K-Means

rfm_kmeans = rfm.dropna(
    subset=["recency", "frequency", "monetary"]
).copy()

print("\nK-MEANS DATA PREPARATION")

print("Original customers:", len(rfm))
print("Customers selected for clustering:", len(rfm_kmeans))
print("Customers excluded:", len(rfm) - len(rfm_kmeans))

print("\nMissing values after preparation:")
print(rfm_kmeans[["recency", "frequency", "monetary"]].isnull().sum())

print("\nRFM FEATURE STATISTICS:")
print(rfm_kmeans[["recency", "frequency", "monetary"]].describe())
# Step 90 — Apply Selective Log Transformation

rfm_log = rfm_kmeans[["recency", "frequency", "monetary"]].copy()

# Transform only Frequency and Monetary
rfm_log["frequency"] = np.log1p(rfm_log["frequency"])
rfm_log["monetary"] = np.log1p(rfm_log["monetary"])

# Keep Recency unchanged

print("\nSELECTIVE LOG TRANSFORMATION COMPLETED")

print("\nBEFORE TRANSFORMATION:")
print(rfm_kmeans[["recency", "frequency", "monetary"]].skew())

print("\nAFTER TRANSFORMATION:")
print(rfm_log.skew())

print("\nTRANSFORMED DATA SAMPLE:")
print(rfm_log.head())

print("\nTRANSFORMED DATA STATISTICS:")
print(rfm_log.describe())
# Step 91 — Standardize RFM Features

from sklearn.preprocessing import StandardScaler

scaler = StandardScaler()

scaled_data = scaler.fit_transform(rfm_log)

# Convert scaled array back into a DataFrame
rfm_scaled = pd.DataFrame(
    scaled_data,
    columns=["recency", "frequency", "monetary"],
    index=rfm_log.index
)

print("\nRFM STANDARDIZATION COMPLETED")

print("\nSCALED DATA SAMPLE:")
print(rfm_scaled.head())

print("\nSCALED DATA STATISTICS:")
print(rfm_scaled.describe())

print("\nMEAN OF SCALED FEATURES:")
print(rfm_scaled.mean())

print("\nSTANDARD DEVIATION OF SCALED FEATURES:")
print(rfm_scaled.std())
# Step 92 — Find Optimal Number of Clusters

inertia_values = []
silhouette_values = []

k_values = range(2, 8)

for k in k_values:

    kmeans = KMeans(
        n_clusters=k,
        random_state=42,
        n_init=10
    )

    labels = kmeans.fit_predict(rfm_scaled)

    inertia_values.append(kmeans.inertia_)

    score = silhouette_score(
        rfm_scaled,
        labels,
        sample_size=10000,
        random_state=42
    )

    silhouette_values.append(score)

    print(f"K={k} | Inertia={kmeans.inertia_:.2f} | Silhouette={score:.4f}")


# Elbow Method Plot

plt.figure(figsize=(8, 5))
plt.plot(list(k_values), inertia_values, marker="o")
plt.xlabel("Number of Clusters (K)")
plt.ylabel("Inertia")
plt.title("Elbow Method")
plt.xticks(list(k_values))
plt.grid(True)
plt.show()


# Silhouette Score Plot

plt.figure(figsize=(8, 5))
plt.plot(list(k_values), silhouette_values, marker="o")
plt.xlabel("Number of Clusters (K)")
plt.ylabel("Silhouette Score")
plt.title("Silhouette Score Analysis")
plt.xticks(list(k_values))
plt.grid(True)
plt.show()
# Step 93 — Compare K=2 and K=4 Clusters

for k in [2, 4]:

    print(f"\n{'='*40}")
    print(f"CLUSTER ANALYSIS FOR K={k}")
    print(f"{'='*40}")

    kmeans = KMeans(
        n_clusters=k,
        random_state=42,
        n_init=10
    )

    labels = kmeans.fit_predict(rfm_scaled)

    # Create a copy of original RFM values
    cluster_data = rfm_kmeans[
        ["recency", "frequency", "monetary"]
    ].copy()

    cluster_data["cluster"] = labels

    # Cluster sizes
    print("\nCLUSTER SIZES:")
    print(cluster_data["cluster"].value_counts().sort_index())

    # Cluster percentages
    print("\nCLUSTER PERCENTAGES:")
    print(
        (cluster_data["cluster"].value_counts(normalize=True)
         .sort_index() * 100).round(2)
    )

    # Average customer behavior
    print("\nCLUSTER AVERAGES:")
    print(
        cluster_data.groupby("cluster")[
            ["recency", "frequency", "monetary"]
        ].mean().round(2)
    )

    # Median customer behavior
    print("\nCLUSTER MEDIANS:")
    print(
        cluster_data.groupby("cluster")[
            ["recency", "frequency", "monetary"]
        ].median().round(2)
    )

# Step 94 — Final K-Means Model (K=4)

final_kmeans = KMeans(
    n_clusters=4,
    random_state=42,
    n_init=10
)

# Train model and assign cluster labels
rfm_kmeans["KMeans_Cluster"] = final_kmeans.fit_predict(
    rfm_scaled
)

# Display cluster distribution
print("\nFINAL K-MEANS CLUSTER DISTRIBUTION:")

print(
    rfm_kmeans["KMeans_Cluster"]
    .value_counts()
    .sort_index()
)

# Create cluster summary
cluster_summary = rfm_kmeans.groupby(
    "KMeans_Cluster"
).agg(
    total_customers=("customer_unique_id", "count"),
    avg_recency=("recency", "mean"),
    avg_frequency=("frequency", "mean"),
    avg_monetary=("monetary", "mean"),
    median_recency=("recency", "median"),
    median_frequency=("frequency", "median"),
    median_monetary=("monetary", "median")
).round(2)

print("\nFINAL K-MEANS CLUSTER SUMMARY:")
print(cluster_summary)

# Step 95 — Assign Business Names to Clusters

cluster_names = {
    0: "Recent Low-Spending Customers",
    1: "Inactive Low-Spending Customers",
    2: "Repeat High-Value Customers",
    3: "High-Spending One-Time Customers"
}

# Map cluster numbers to business names
rfm_kmeans["KMeans_Segment"] = (
    rfm_kmeans["KMeans_Cluster"].map(cluster_names)
)

# Display customer counts by segment
print("\nK-MEANS BUSINESS SEGMENTS:")

print(
    rfm_kmeans["KMeans_Segment"]
    .value_counts()
)

# Display segment percentages
print("\nK-MEANS SEGMENT PERCENTAGES:")

print(
    (rfm_kmeans["KMeans_Segment"]
     .value_counts(normalize=True) * 100).round(2)
)

# Display final segment summary
print("\nFINAL BUSINESS SEGMENT SUMMARY:")

print(
    rfm_kmeans.groupby("KMeans_Segment").agg(
        total_customers=("customer_unique_id", "count"),
        avg_recency=("recency", "mean"),
        avg_frequency=("frequency", "mean"),
        avg_monetary=("monetary", "mean")
    ).round(2)
)

# Step 96 — Visualize K-Means Customer Segments

# Take a sample for a readable scatter plot
plot_sample = rfm_kmeans.sample(
    n=min(10000, len(rfm_kmeans)),
    random_state=42
)

# Scatter Plot: Recency vs Monetary
plt.figure(figsize=(10, 6))

sns.scatterplot(
    data=plot_sample,
    x="recency",
    y="monetary",
    hue="KMeans_Segment",
    alpha=0.5,
    s=20
)

plt.yscale("log")
plt.title("Customer Segmentation: Recency vs Monetary")
plt.xlabel("Recency (Days)")
plt.ylabel("Monetary Value (Log Scale)")
plt.legend(title="Customer Segment", bbox_to_anchor=(1.05, 1))
plt.tight_layout()
plt.show()


# Bar Chart: Customer Segment Distribution
segment_counts = (
    rfm_kmeans["KMeans_Segment"]
    .value_counts()
    .sort_values(ascending=False)
)

plt.figure(figsize=(10, 6))

sns.barplot(
    x=segment_counts.values,
    y=segment_counts.index
)

plt.title("K-Means Customer Segment Distribution")
plt.xlabel("Number of Customers")
plt.ylabel("Customer Segment")
plt.tight_layout()
plt.show()

# Step 97 — Export Final K-Means Results


output_folder = os.path.join(project_path, "cleaned_data")

# Merge cluster labels back into the complete RFM dataset
rfm_export = rfm.merge(
    rfm_kmeans[
        ["customer_unique_id", "KMeans_Cluster", "KMeans_Segment"]
    ],
    on="customer_unique_id",
    how="left"
)

# Create segment summary
kmeans_summary = rfm_kmeans.groupby(
    "KMeans_Segment"
).agg(
    total_customers=("customer_unique_id", "count"),
    avg_recency=("recency", "mean"),
    avg_frequency=("frequency", "mean"),
    avg_monetary=("monetary", "mean"),
    total_monetary=("monetary", "sum")
).round(2)

# Add customer percentage
kmeans_summary["customer_percentage"] = (
    kmeans_summary["total_customers"]
    / len(rfm_kmeans) * 100
).round(2)

# Export both datasets
rfm_export.to_csv(
    os.path.join(output_folder, "customer_kmeans_segments.csv"),
    index=False
)

kmeans_summary.to_csv(
    os.path.join(output_folder, "kmeans_segment_summary.csv")
)

print("\nK-MEANS EXPORT COMPLETED")

print("Customer dataset shape:", rfm_export.shape)
print("Segment summary shape:", kmeans_summary.shape)

print("\nCustomers without K-Means classification:")
print(rfm_export["KMeans_Cluster"].isna().sum())

print("\nExported files:")
print("customer_kmeans_segments.csv")
print("kmeans_segment_summary.csv")

# Step 98 — Validate Exported K-Means Files

customer_file = os.path.join(
    output_folder,
    "customer_kmeans_segments.csv"
)

summary_file = os.path.join(
    output_folder,
    "kmeans_segment_summary.csv"
)

# Reload exported files
exported_customers = pd.read_csv(customer_file)
exported_summary = pd.read_csv(summary_file)

# Check shapes
print("\nEXPORTED CUSTOMER DATA:")
print("Shape:", exported_customers.shape)

print("\nEXPORTED SEGMENT SUMMARY:")
print("Shape:", exported_summary.shape)

# Check unique customer IDs
print("\nDUPLICATE CUSTOMER IDs:")
print(exported_customers["customer_unique_id"].duplicated().sum())

# Check missing cluster classifications
print("\nMISSING K-MEANS CLUSTERS:")
print(exported_customers["KMeans_Cluster"].isna().sum())

# Check customer counts by segment
print("\nEXPORTED SEGMENT COUNTS:")
print(exported_customers["KMeans_Segment"].value_counts(dropna=False))

# Validate expected records
print("\nVALIDATION RESULTS:")

print(
    "Customer row count:",
    "PASSED" if len(exported_customers) == len(rfm) else "FAILED"
)

print(
    "Unique customer IDs:",
    "PASSED" if exported_customers["customer_unique_id"].is_unique else "FAILED"
)

print(
    "Clustered customers:",
    "PASSED" if exported_customers["KMeans_Cluster"].notna().sum() == len(rfm_kmeans) else "FAILED"
)

print(
    "Segment summary:",
    "PASSED" if len(exported_summary) == 4 else "FAILED"
)
