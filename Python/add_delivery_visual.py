
from pathlib import Path
import json
import copy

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
target_folder = visuals / "delivery_timing"
target = target_folder / "visual.json"

if not source.exists():
    raise FileNotFoundError(f"Source visual not found: {source}")

if target.exists():
    print("delivery_timing visual already exists. No changes made.")
    raise SystemExit

data = json.loads(source.read_text(encoding="utf-8"))
data = copy.deepcopy(data)

data["name"] = "delivery_timing"
data["position"] = {
    "x": 24,
    "y": 1698,
    "z": 0,
    "height": 300,
    "width": 600,
    "tabOrder": 22
}

query_state = data["visual"]["query"]["queryState"]

category = query_state["Category"]["projections"][0]
category["field"]["Column"]["Expression"]["SourceRef"]["Entity"] = "clean_orders"
category["field"]["Column"]["Property"] = "Delivery_Timing"
category["queryRef"] = "clean_orders.Delivery_Timing"
category["nativeQueryRef"] = "Delivery_Timing"

value = query_state["Y"]["projections"][0]
value["field"]["Measure"]["Expression"]["SourceRef"]["Entity"] = "clean_orders"
value["field"]["Measure"]["Property"] = "Total Orders"
value["queryRef"] = "clean_orders.Total Orders"
value["nativeQueryRef"] = "Total Orders"

title = data["visual"]["visualContainerObjects"]["title"][0]["properties"]
title["text"]["expr"]["Literal"]["Value"] = "'On-Time vs Late Delivery'"

target_folder.mkdir(parents=True, exist_ok=True)
target.write_text(
    json.dumps(data, indent=2),
    encoding="utf-8"
)

print("SUCCESS: On-Time vs Late Delivery visual created.")
print("Location:", target)
