from pathlib import Path

root = Path(
    r"C:\ayush\Ecommerce_Analytics_Project"
    r"\Ecommerce_Analytics_Dashboard.SemanticModel\definition"
)

targets = [
    "Total Orders",
    "Total Payment Value",
    "Unique Customers",
    "Average Order Value",
    "Delivered Orders",
    "On-Time Delivery Rate",
    "Average Delivery Days",
    "Average Review Score"
]

found = set()

for file in root.rglob("*.tmdl"):
    lines = file.read_text(encoding="utf-8").splitlines()

    for i, line in enumerate(lines):
        stripped = line.strip()

        for name in targets:
            if stripped.startswith("measure '" + name + "'") or stripped.startswith("measure " + name + " ="):
                if name in found:
                    continue

                found.add(name)
                print(f"\n--- {name} ---")
                print(f"File: {file.name}")

                for item in lines[i:i+8]:
                    if item.strip().startswith(("measure ", "column ", "partition ", "relationship ")):
                        if item != line:
                            break
                    print(item)

print(f"\nMeasures found: {len(found)} of {len(targets)}")
print("Missing:", [name for name in targets if name not in found])