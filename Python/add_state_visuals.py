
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

source = visuals / "category_revenue" / "visual.json"

if not source.exists():
    raise FileNotFoundError(f"Source visual not found: {source}")

template = json.loads(source.read_text(encoding="utf-8"))

def create_bar_visual(
    name,
    title,
    measure,
    x,
    y,
    width,
    tab_order
):
    folder = visuals / name
    target = folder / "visual.json"

    if target.exists():
        print(f"{name} already exists. Skipping.")
        return

    data = copy.deepcopy(template)

    data["name"] = name
    data["position"] = {
        "x": x,
        "y": y,
        "z": 0,
        "height": 300,
        "width": width,
        "tabOrder": tab_order
    }

    query_state = data["visual"]["query"]["queryState"]

    category = query_state["Category"]["projections"][0]
    category["field"]["Column"]["Expression"]["SourceRef"]["Entity"] = "clean_customers"
    category["field"]["Column"]["Property"] = "customer_state"
    category["queryRef"] = "clean_customers.customer_state"
    category["nativeQueryRef"] = "customer_state"

    value = query_state["Y"]["projections"][0]
    value["field"]["Measure"]["Expression"]["SourceRef"]["Entity"] = "clean_orders"
    value["field"]["Measure"]["Property"] = measure
    value["queryRef"] = f"clean_orders.{measure}"
    value["nativeQueryRef"] = measure

    title_properties = data["visual"]["visualContainerObjects"]["title"][0]["properties"]
    title_properties["text"]["expr"]["Literal"]["Value"] = f"'{title}'"

    folder.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(data, indent=2), encoding="utf-8")

    print(f"Created: {name}")

create_bar_visual(
    name="delivery_days_state",
    title="Average Delivery Days by State",
    measure="Average Delivery Days",
    x=640,
    y=1698,
    width=616,
    tab_order=23
)

create_bar_visual(
    name="revenue_state",
    title="Revenue by State",
    measure="Product Sales Revenue",
    x=24,
    y=2016,
    width=1232,
    tab_order=24
)

print("Finished creating state visuals.")
