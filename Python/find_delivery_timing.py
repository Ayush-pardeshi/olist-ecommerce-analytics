from pathlib import Path

root = Path(r"C:\ayush\Ecommerce_Analytics_Project\Ecommerce_Analytics_Dashboard.SemanticModel\definition")

for f in root.rglob("*.tmdl"):
    lines = f.read_text(encoding="utf-8").splitlines()
    for i, line in enumerate(lines):
        if any(x in line.lower() for x in ["delivery_timing", "on-time", "on time", "late"]):
            print(f"\nFILE: {f.name} | LINE: {i+1}")
            for row in lines[max(0, i-2):min(len(lines), i+5)]:
                print(row)