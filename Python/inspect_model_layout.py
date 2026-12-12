from pathlib import Path
import json

root = Path(r"C:\ayush\Ecommerce_Analytics_Project")

model = root / "Ecommerce_Analytics_Dashboard.SemanticModel" / "definition"
report = root / "Ecommerce_Analytics_Dashboard.Report" / "definition"

print("===== MODEL RELATIONSHIPS =====")

for path in model.rglob("*.tmdl"):
    text = path.read_text(encoding="utf-8")
    if "relationship " in text:
        print(f"\nFILE: {path.name}")
        for line in text.splitlines():
            if "relationship " in line or "fromColumn:" in line or "toColumn:" in line:
                print(line.strip())

print("\n===== CURRENT VISUAL POSITIONS =====")

page = report / "pages" / "273c17ebfdb95cdcfe28"

for path in (page / "visuals").glob("*/visual.json"):
    data = json.loads(path.read_text(encoding="utf-8"))
    p = data["position"]
    print(
        f'{data["name"]}: '
        f'x={p["x"]}, y={p["y"]}, '
        f'w={p["width"]}, h={p["height"]}'
    )