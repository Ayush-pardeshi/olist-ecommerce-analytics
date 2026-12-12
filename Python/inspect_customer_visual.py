from pathlib import Path

project = Path(r"C:\ayush\Ecommerce_Analytics_Project")

visual_folder = (
    project
    / "Ecommerce_Analytics_Dashboard.Report"
    / "definition"
    / "pages"
    / "273c17ebfdb95cdcfe28"
    / "visuals"
    / "payment_mix"
)

table_file = (
    project
    / "Ecommerce_Analytics_Dashboard.SemanticModel"
    / "definition"
    / "tables"
    / "customer_segments.tmdl"
)

print("VISUAL FOLDER EXISTS:", visual_folder.exists())

if visual_folder.exists():
    print("\nVISUAL FOLDER CONTENTS:")
    for item in visual_folder.iterdir():
        print(item.name)

print("\nCUSTOMER SEGMENTS MEASURE:")
for line in table_file.read_text(encoding="utf-8").splitlines():
    if "Segment Customers" in line:
        print(line)