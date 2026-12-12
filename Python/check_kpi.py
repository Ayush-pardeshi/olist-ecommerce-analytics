import json
from pathlib import Path

p = Path(r"C:\ayush\Ecommerce_Analytics_Project\Ecommerce_Analytics_Dashboard.Report\definition\pages\99683e593f526a5971b2\visuals\kpi_01\visual.json")
d = json.loads(p.read_text(encoding="utf-8"))
v = d["visual"]

for name in ["labels", "categoryLabels"]:
    print("\n", name)
    print(json.dumps(v.get("objects", {}).get(name), indent=2))