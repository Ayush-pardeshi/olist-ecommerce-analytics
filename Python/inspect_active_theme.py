import json
from pathlib import Path

root = Path(r"C:\ayush\Ecommerce_Analytics_Project\Ecommerce_Analytics_Dashboard.Report")

report = json.loads(
    (root / "definition" / "report.json").read_text(encoding="utf-8")
)

print("=== THEME REFERENCES ===")
for package in report.get("resourcePackages", []):
    print(package.get("name"), package.get("type"))
    for resource in package.get("items", []):
        print(" ", resource.get("name"), resource.get("path"))

print("\n=== REGISTERED THEME FILES ===")
for f in (root / "StaticResources" / "RegisteredResources").glob("*.json"):
    print(f.name)

print("\n=== CURRENT KPI FORMAT OBJECTS ===")
p = root / "definition" / "pages" / "99683e593f526a5971b2" / "visuals"
for name in ["kpi_01", "sales_trend", "payment_mix"]:
    d = json.loads((p / name / "visual.json").read_text(encoding="utf-8"))
    v = d["visual"]
    print(name, v.get("visualType"), list(v.get("objects", {}).keys()))