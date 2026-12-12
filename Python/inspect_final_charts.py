import json
from pathlib import Path

root = Path(r"C:\ayush\Ecommerce_Analytics_Project")

page = (
    root / "Ecommerce_Analytics_Dashboard.Report"
    / "definition" / "pages" / "273c17ebfdb95cdcfe28"
)

files = [
    page / "visuals" / "category_revenue" / "visual.json",
    page / "page.json",
]

for path in files:
    print("\n==========", path.name, "==========")
    data = json.loads(path.read_text(encoding="utf-8"))
    print(json.dumps(data, indent=2))