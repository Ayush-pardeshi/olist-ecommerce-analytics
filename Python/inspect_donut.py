import json
from pathlib import Path

p = Path(
    r"C:\ayush\Ecommerce_Analytics_Project\Ecommerce_Analytics_Dashboard.Report\definition\pages\273c17ebfdb95cdcfe28\visuals\payment_mix\visual.json"
)

data = json.loads(p.read_text(encoding="utf-8"))

print(json.dumps(data, indent=2))