from pathlib import Path

root = Path(r"C:\ayush\Ecommerce_Analytics_Project")

tables = [
    "clean_orders.tmdl",
    "clean_customers.tmdl",
]

folder = (
    root
    / "Ecommerce_Analytics_Dashboard.SemanticModel"
    / "definition"
    / "tables"
)

for filename in tables:
    path = folder / filename
    print(f"\n{'='*50}")
    print(filename)

    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip().startswith(("column ", "measure ")):
            print(line.strip())