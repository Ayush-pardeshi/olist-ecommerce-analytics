import json
from pathlib import Path

root = Path(r"C:\ayush\Ecommerce_Analytics_Project\Ecommerce_Analytics_Dashboard.Report\definition")
page = root / "pages" / "99683e593f526a5971b2"

print("=== PAGE SETTINGS ===")
print((page / "page.json").read_text(encoding="utf-8"))

print("\n=== ALL VISUALS ===")

for f in sorted((page / "visuals").glob("*/visual.json")):
    d = json.loads(f.read_text(encoding="utf-8"))
    v = d.get("visual", {})

    print("\nVISUAL:", f.parent.name)
    print("TYPE:", v.get("visualType"))
    print("CONTAINER FORMATTING:",
          list(v.get("visualContainerObjects", {}).keys()))
    print("VISUAL FORMATTING:",
          list(v.get("objects", {}).keys()))

    if v.get("objects"):
        print(json.dumps(v["objects"], indent=2))

    if v.get("visualContainerObjects"):
        print(json.dumps(v["visualContainerObjects"], indent=2))

print("\nTOTAL VISUALS:",
      len(list((page / "visuals").glob("*/visual.json"))))