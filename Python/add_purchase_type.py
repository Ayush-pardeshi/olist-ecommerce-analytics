
from pathlib import Path

p = Path(
    r"C:\ayush\Ecommerce_Analytics_Project\Ecommerce_Analytics_Dashboard.SemanticModel\definition\tables\customer_segments.tmdl"
)

content = p.read_text(encoding="utf-8")

marker = "\tpartition customer_segments = m"

new_column = (
    "\tcolumn Purchase_Type =\n"
    '\t\tIF ( customer_segments[frequency] = 1, "One-time", "Repeat" )\n'
    "\t\tdataType: string\n"
    "\t\tlineageTag: 9d7e2a61-5c34-4f81-9a2b-8e6c1f0d3b72\n"
    "\t\tsummarizeBy: none\n\n"
)

if "column Purchase_Type" in content:
    print("Column already exists. No changes made.")
elif marker not in content:
    print("ERROR: Partition marker not found.")
else:
    p.write_text(content.replace(marker, new_column + marker, 1), encoding="utf-8")
    print("SUCCESS: Column inserted at table level.")
