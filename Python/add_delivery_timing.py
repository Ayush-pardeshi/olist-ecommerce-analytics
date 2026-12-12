
from pathlib import Path
import shutil

project = Path(r"C:\ayush\Ecommerce_Analytics_Project")

table = (
    project
    / "Ecommerce_Analytics_Dashboard.SemanticModel"
    / "definition"
    / "tables"
    / "clean_orders.tmdl"
)

backup = project / "clean_orders_before_delivery_timing.tmdl"

text = table.read_text(encoding="utf-8")

if "column Delivery_Timing" in text:
    print("Delivery_Timing already exists. No changes made.")
    raise SystemExit

partition_marker = "\tpartition clean_orders = m"

if partition_marker not in text:
    raise ValueError("Partition declaration not found. No changes made.")

if not backup.exists():
    shutil.copy2(table, backup)

new_column = '''\tcolumn Delivery_Timing = IF ( clean_orders[order_status] <> "delivered" || ISBLANK(clean_orders[order_delivered_customer_date]) || ISBLANK(clean_orders[order_estimated_delivery_date]), BLANK(), IF ( clean_orders[order_delivered_customer_date] <= clean_orders[order_estimated_delivery_date], "On-time", "Late" ) )
\t\tdataType: string
\t\tlineageTag: 7f1b9e63-4c28-4b4e-9d62-1a6f8c3e5b20
\t\tsummarizeBy: none

'''

text = text.replace(
    partition_marker,
    new_column + partition_marker,
    1
)

table.write_text(text, encoding="utf-8")

print("SUCCESS: Delivery_Timing column added.")
print("Backup:", backup)
