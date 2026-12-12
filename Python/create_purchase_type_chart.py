
import json
import shutil
from pathlib import Path

project = Path(r"C:\ayush\Ecommerce_Analytics_Project")

visuals = (
    project
    / "Ecommerce_Analytics_Dashboard.Report"
    / "definition"
    / "pages"
    / "273c17ebfdb95cdcfe28"
    / "visuals"
)

source = visuals / "payment_mix" / "visual.json"
target_folder = visuals / "purchase_type"
target = target_folder / "visual.json"

if target.exists():
    raise FileExistsError(
        f"Target already exists: {target}"
    )

data = json.loads(source.read_text(encoding="utf-8"))

# Give the new visual its own identity and position.
data["name"] = "purchase_type"
data["position"]["x"] = 640
data["position"]["y"] = 1382
data["position"]["width"] = 616
data["position"]["height"] = 300
data["position"]["z"] = 0
data["position"]["tabOrder"] = 21

query_state = data["visual"]["query"]["queryState"]

# Replace category with Purchase_Type.
query_state["Category"]["projections"][0]["field"]["Column"] = {
    "Expression": {
        "SourceRef": {
            "Entity": "customer_segments"
        }
    },
    "Property": "Purchase_Type"
}

query_state["Category"]["projections"][0]["queryRef"] = (
    "customer_segments.Purchase_Type"
)
query_state["Category"]["projections"][0]["nativeQueryRef"] = (
    "Purchase_Type"
)

# Replace payment value with customer count.
query_state["Y"]["projections"][0]["field"]["Measure"] = {
    "Expression": {
        "SourceRef": {
            "Entity": "customer_segments"
        }
    },
    "Property": "Segment Customers"
}

query_state["Y"]["projections"][0]["queryRef"] = (
    "customer_segments.Segment Customers"
)
query_state["Y"]["projections"][0]["nativeQueryRef"] = (
    "Segment Customers"
)

# Change chart title.
title = data["visual"]["visualContainerObjects"]["title"][0]
title["properties"]["text"]["expr"]["Literal"]["Value"] = (
    "'One-time vs Repeat Customers'"
)

# Create new visual folder and file.
target_folder.mkdir(parents=True)
target.write_text(
    json.dumps(data, indent=2),
    encoding="utf-8"
)

print("SUCCESS: New donut visual created.")
print("Location:", target)
print("Position: Beside K-Means chart")
