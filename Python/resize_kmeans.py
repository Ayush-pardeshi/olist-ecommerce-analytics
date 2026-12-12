
import json
import shutil
from pathlib import Path
from datetime import datetime

root = Path(r"C:\ayush\Ecommerce_Analytics_Project")

report = root / "Ecommerce_Analytics_Dashboard.Report"

visual_file = (
    report
    / "definition"
    / "pages"
    / "273c17ebfdb95cdcfe28"
    / "visuals"
    / "kmeans_segments"
    / "visual.json"
)

if not visual_file.exists():
    raise FileNotFoundError(visual_file)

# Backup current report
backup = root / (
    f"Before_KMeans_Resize_{datetime.now():%Y%m%d_%H%M%S}"
)

shutil.copytree(report, backup)

# Update only K-Means visual
with visual_file.open("r", encoding="utf-8") as f:
    data = json.load(f)

data["position"].update({
    "x": 24,
    "y": 1382,
    "width": 600,
    "height": 300
})

with visual_file.open("w", encoding="utf-8") as f:
    json.dump(data, f, indent=2, ensure_ascii=False)
    f.write("\n")

print("K-Means visual resized successfully.")
print("New dimensions: 600 x 300")
print("Backup:", backup)
