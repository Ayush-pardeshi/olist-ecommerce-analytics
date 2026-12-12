
from pathlib import Path

p = Path(r"C:\ayush\Ecommerce_Analytics_Project\Ecommerce_Analytics_Dashboard.SemanticModel\definition\tables\customer_segments.tmdl")

content = p.read_text(encoding="utf-8")

old = (
    "\tcolumn Purchase_Type =\n"
    '        IF ( customer_segments[frequency] = 1, "One-time", "Repeat" )\n'
    "        dataType: string\n"
    "        lineageTag: 9d7e2a61-5c34-4f81-9a2b-8e6c1f0d3b72\n"
    "        summarizeBy: none"
)

new = (
    "\tcolumn Purchase_Type =\n"
    '\t\tIF ( customer_segments[frequency] = 1, "One-time", "Repeat" )\n'
    "\t\tdataType: string\n"
    "\t\tlineageTag: 9d7e2a61-5c34-4f81-9a2b-8e6c1f0d3b72\n"
    "\t\tsummarizeBy: none"
)

if old not in content:
    print("ERROR: Exact declaration not found. No changes made.")
else:
    backup = p.with_name("customer_segments_before_indent_fix.tmdl")
    backup.write_text(content, encoding="utf-8")
    p.write_text(content.replace(old, new, 1), encoding="utf-8")
    print("SUCCESS: Indentation corrected.")
    print("Backup created:", backup)
