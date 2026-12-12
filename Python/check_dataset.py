
import os

project_path = r"C:\ayush\Ecommerce_Analytics_Project"
dataset_path = os.path.join(project_path, "Dataset")

print("Project folder:", project_path)
print("\nDataset files:\n")

for file in os.listdir(dataset_path):
    if file.endswith(".csv"):
        print(file)

print("\nTotal CSV files:", len([f for f in os.listdir(dataset_path) if f.endswith(".csv")]))
