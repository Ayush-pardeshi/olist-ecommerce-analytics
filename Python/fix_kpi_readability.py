import json
import shutil
from pathlib import Path
from datetime import datetime

root = Path(r"C:\ayush\Ecommerce_Analytics_Project")
visuals = root / "Ecommerce_Analytics_Dashboard.Report" / "definition" / "pages" / "99683e593f526a5971b2" / "visuals"

backup = root / "backups" / f"kpi_readability_{datetime.now():%Y%m%d_%H%M%S}"
backup.mkdir(parents=True, exist_ok=True)

def color(value):
    return {
        "solid": {
            "color": {
                "expr": {
                    "Literal": {
                        "Value": f"'{value}'"
                    }
                }
            }
        }
    }

updated = 0

for i in range(1, 9):
    folder = visuals / f"kpi_{i:02d}"
    file = folder / "visual.json"

    shutil.copy2(file, backup / f"kpi_{i:02d}.json")

    data = json.loads(file.read_text(encoding="utf-8"))
    objects = data["visual"]["objects"]

    objects["labels"][0]["properties"]["color"] = color("#1F2937")
    objects["labels"][0]["properties"]["fontSize"] = {
        "expr": {"Literal": {"Value": "26D"}}
    }

    objects["categoryLabels"][0]["properties"]["color"] = color("#475569")
    objects["categoryLabels"][0]["properties"]["fontSize"] = {
        "expr": {"Literal": {"Value": "11D"}}
    }

    file.write_text(
        json.dumps(data, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8"
    )

    updated += 1

print("KPI READABILITY FIX SUCCESSFUL")
print("Cards updated:", updated)
print("Number color: #1F2937")
print("Label color: #475569")
print("Backup:", backup)