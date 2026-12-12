
from pathlib import Path
import shutil

model_file = Path(
    r"C:\ayush\Ecommerce_Analytics_Project\Ecommerce_Analytics_Dashboard.SemanticModel\definition\tables\customer_segments.tmdl"
)

backup_file = Path(
    r"C:\ayush\Ecommerce_Analytics_Project\customer_segments_before_expression_fix.tmdl"
)

lines = model_file.read_text(encoding="utf-8").splitlines()

index = next(
    i for i, line in enumerate(lines)
    if "column Purchase_Type" in line
)

if not lines[index + 1].strip().startswith("IF ("):
    raise ValueError("Unexpected column expression. No changes made.")

shutil.copy2(model_file, backup_file)

lines[index] = lines[index].rstrip() + " " + lines[index + 1].strip()
del lines[index + 1]

model_file.write_text("\n".join(lines) + "\n", encoding="utf-8")

print("SUCCESS: Purchase_Type expression corrected.")
print(f"Backup saved: {backup_file}")
