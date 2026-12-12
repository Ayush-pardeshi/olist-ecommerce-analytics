
import json
from pathlib import Path

project = Path(r"C:\ayush\Ecommerce_Analytics_Project")

source = (
    project
    / "Ecommerce_Analytics_Dashboard.Report"
    / "StaticResources"
    / "SharedResources"
    / "BaseThemes"
    / "Fluent2-CY26SU10.json"
)

target = project / "custom_navy_teal_theme.json"

theme = json.loads(source.read_text(encoding="utf-8"))

theme["name"] = "Ecommerce Navy Teal"

theme["dataColors"] = [
    "#14243A",  # Navy
    "#18A999",  # Teal
    "#3B82F6",  # Blue
    "#F2B84B",  # Amber
    "#8B5CF6",  # Purple
    "#16A34A",  # Green
    "#DC5252",  # Red
    "#64748B"   # Slate
]

theme["foreground"] = "#1F2937"
theme["foregroundNeutralSecondary"] = "#64748B"
theme["foregroundNeutralTertiary"] = "#94A3B8"
theme["foregroundNeutralLight"] = "#CBD5E1"

theme["background"] = "#FFFFFF"
theme["backgroundLight"] = "#F5F7FA"
theme["backgroundNeutral"] = "#E2E8F0"
theme["backgroundDark"] = "#CBD5E1"

theme["tableAccent"] = "#18A999"
theme["shapeStroke"] = "#E2E8F0"

theme["good"] = "#16A34A"
theme["neutral"] = "#F2B84B"
theme["bad"] = "#DC5252"

theme["hyperlink"] = "#2563EB"
theme["visitedHyperlink"] = "#7C3AED"

theme["textClasses"] = {
    "callout": {
        "fontSize": 21,
        "fontFace": "Segoe UI Semibold",
        "color": "#14243A"
    },
    "title": {
        "fontSize": 14,
        "fontFace": "Segoe UI Semibold",
        "color": "#14243A"
    },
    "header": {
        "fontSize": 12,
        "fontFace": "Segoe UI Semibold",
        "color": "#14243A"
    },
    "label": {
        "fontSize": 10.5,
        "fontFace": "Segoe UI",
        "color": "#475569"
    }
}

# Preserve the existing Fluent visual formatting rules.
# Update its default border color to match the new palette.
default_visual = theme["visualStyles"]["*"]["*"]

if "border" in default_visual:
    default_visual["border"][0]["color"]["solid"]["color"] = "#E2E8F0"

target.write_text(
    json.dumps(theme, indent=2),
    encoding="utf-8"
)

# Verify the generated JSON.
json.loads(target.read_text(encoding="utf-8"))

print("SUCCESS: Custom theme created.")
print("File:", target)
print("Theme:", theme["name"])
print("Colors:", len(theme["dataColors"]))
