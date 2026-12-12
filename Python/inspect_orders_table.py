from pathlib import Path

p = Path(
    r"C:\ayush\Ecommerce_Analytics_Project\Ecommerce_Analytics_Dashboard.SemanticModel\definition\tables\clean_orders.tmdl"
)

lines = p.read_text(encoding="utf-8").splitlines()

start = max(0, len(lines) - 65)

for i in range(start, len(lines)):
    print(f"{i+1}: {lines[i]}")