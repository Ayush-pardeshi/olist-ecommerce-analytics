
import json
import shutil
from pathlib import Path
from datetime import datetime

# ==========================================
# PROJECT PATHS
# ==========================================

ROOT = Path(r"C:\ayush\Ecommerce_Analytics_Project")

REPORT = ROOT / "Ecommerce_Analytics_Dashboard.Report"

PAGE = (
    REPORT
    / "definition"
    / "pages"
    / "273c17ebfdb95cdcfe28"
)

VISUALS = PAGE / "visuals"
PAGE_JSON = PAGE / "page.json"

# ==========================================
# CHECK REQUIRED FOLDERS
# ==========================================

if not REPORT.is_dir():
    raise FileNotFoundError(f"Report folder not found: {REPORT}")

if not VISUALS.is_dir():
    raise FileNotFoundError(f"Visuals folder not found: {VISUALS}")

if not PAGE_JSON.is_file():
    raise FileNotFoundError(f"Page JSON not found: {PAGE_JSON}")

# ==========================================
# DEFINE DASHBOARD LAYOUT
# ==========================================

positions = {}

# Five slicers in one row

for i in range(1, 6):

    positions[f"slicer_{i:02d}"] = {
        "x": 24 + (i - 1) * 248,
        "y": 24,
        "width": 232,
        "height": 82
    }

# Eight KPI cards in two rows

for i in range(1, 9):

    row = (i - 1) // 4
    col = (i - 1) % 4

    positions[f"kpi_{i:02d}"] = {
        "x": 24 + col * 308,
        "y": 126 + row * 128,
        "width": 292,
        "height": 112
    }

# Main charts

positions.update({

    "sales_trend": {
        "x": 24,
        "y": 398,
        "width": 600,
        "height": 330
    },

    "category_revenue": {
        "x": 640,
        "y": 398,
        "width": 616,
        "height": 330
    },

    "payment_mix": {
        "x": 24,
        "y": 746,
        "width": 600,
        "height": 300
    },

    "order_status": {
        "x": 640,
        "y": 746,
        "width": 616,
        "height": 300
    },

    "review_satisfaction": {
        "x": 24,
        "y": 1064,
        "width": 600,
        "height": 300
    },

    "rfm_segments": {
        "x": 640,
        "y": 1064,
        "width": 616,
        "height": 300
    },

    "kmeans_segments": {
        "x": 24,
        "y": 1382,
        "width": 1232,
        "height": 340
    }

})

# ==========================================
# VALIDATE ALL VISUAL FILES
# ==========================================

missing = []

for name in positions:

    visual_file = VISUALS / name / "visual.json"

    if not visual_file.is_file():
        missing.append(name)

if missing:
    raise FileNotFoundError(
        "Missing visual files: " + ", ".join(missing)
    )

# Validate JSON before making changes

for name in positions:

    visual_file = VISUALS / name / "visual.json"

    with visual_file.open("r", encoding="utf-8") as f:
        json.load(f)

with PAGE_JSON.open("r", encoding="utf-8") as f:
    page = json.load(f)

print("Validation successful.")
print("All 20 visual files found.")

# ==========================================
# CREATE BACKUP
# ==========================================

backup = ROOT / (
    f"Dashboard_AutoBackup_"
    f"{datetime.now():%Y%m%d_%H%M%S}"
)

shutil.copytree(REPORT, backup)

print("Backup created:", backup)

# ==========================================
# UPDATE VISUAL POSITIONS
# ==========================================

for name, layout in positions.items():

    visual_file = VISUALS / name / "visual.json"

    with visual_file.open("r", encoding="utf-8") as f:
        data = json.load(f)

    old_position = data.get("position", {})

    data["position"] = {
        **old_position,
        **layout
    }

    with visual_file.open("w", encoding="utf-8") as f:

        json.dump(
            data,
            f,
            indent=2,
            ensure_ascii=False
        )

        f.write("\n")

    print("Updated:", name)

# ==========================================
# UPDATE PAGE SIZE
# ==========================================

page["width"] = 1280
page["height"] = 1760
page["displayOption"] = "FitToWidth"

with PAGE_JSON.open("w", encoding="utf-8") as f:

    json.dump(
        page,
        f,
        indent=2,
        ensure_ascii=False
    )

    f.write("\n")

# ==========================================
# FINAL RESULT
# ==========================================

print("\n===================================")
print("DASHBOARD LAYOUT UPDATE COMPLETE")
print("===================================")

print("Total visuals updated:", len(positions))
print("Page size: 1280 x 1760")
print("Backup location:", backup)

print("\nMeasures and data bindings were preserved.")
print("===================================")
