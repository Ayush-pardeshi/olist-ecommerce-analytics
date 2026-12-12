
import json
import shutil
from pathlib import Path
from datetime import datetime

ROOT = Path(r"C:\ayush\Ecommerce_Analytics_Project")
REPORT = ROOT / "Ecommerce_Analytics_Dashboard.Report"
PAGE = REPORT / "definition" / "pages" / "99683e593f526a5971b2"
THEME_DIR = REPORT / "StaticResources" / "RegisteredResources"
CUSTOM_THEME = ROOT / "custom_navy_teal_theme.json"

# Final light professional palette
COLORS = {
    "page": "#F3F6FA",
    "panel": "#FFFFFF",
    "slicer": "#EAF0F6",
    "text": "#243447",
    "muted": "#526579",
    "border": "#D7E0EA",
    "teal": "#D9F0EC",
    "blue": "#DCEBFA",
    "purple": "#EAE2F7",
    "amber": "#F9EED5",
    "green": "#DDEFE3",
    "cyan": "#DCEFF5",
    "rose": "#F6E1E8",
    "indigo": "#E2E6F8",
}

KPI_COLORS = {
    "kpi_01": COLORS["teal"],
    "kpi_02": COLORS["blue"],
    "kpi_03": COLORS["purple"],
    "kpi_04": COLORS["amber"],
    "kpi_05": COLORS["green"],
    "kpi_06": COLORS["cyan"],
    "kpi_07": COLORS["rose"],
    "kpi_08": COLORS["indigo"],
}

DATA_COLORS = [
    "#168C83",
    "#3979C6",
    "#8662B5",
    "#D39A32",
    "#36966B",
    "#319BB5",
    "#C56B86",
    "#6879C5",
]

def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))

def write_json(path, data):
    path.write_text(
        json.dumps(data, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8"
    )

def literal(value):
    return {"expr": {"Literal": {"Value": value}}}

def fill(color):
    return {"solid": {"color": literal("'" + color + "'")}}

def set_object(objects, name, properties):
    objects[name] = [{"properties": properties}]

def set_container_background(visual, color):
    container = visual.setdefault("visual", {})
    objects = container.setdefault("visualContainerObjects", {})
    set_object(objects, "background", {
        "show": literal("true"),
        "color": fill(color),
        "transparency": literal("0L")
    })

def set_title_color(visual):
    container = visual.setdefault("visual", {})
    objects = container.setdefault("visualContainerObjects", {})
    title = objects.get("title", [])
    if not title:
        title = [{"properties": {}}]
        objects["title"] = title

    props = title[0].setdefault("properties", {})
    props["show"] = literal("true")
    props["fontColor"] = fill(COLORS["text"])

def main():
    if not PAGE.exists():
        raise FileNotFoundError(f"Page folder not found: {PAGE}")

    visuals_dir = PAGE / "visuals"
    if not visuals_dir.exists():
        raise FileNotFoundError(f"Visuals folder not found: {visuals_dir}")

    # Create timestamped backup before changing anything
    backup = ROOT / "backups" / (
        "final_light_theme_" + datetime.now().strftime("%Y%m%d_%H%M%S")
    )
    backup.mkdir(parents=True, exist_ok=True)

    shutil.copy2(PAGE / "page.json", backup / "page.json")

    for folder in visuals_dir.iterdir():
        visual_file = folder / "visual.json"
        if visual_file.exists():
            shutil.copy2(
                visual_file,
                backup / (folder.name + "_visual.json")
            )

    # Correct Power BI theme JSON: theme colors are plain hex strings
    theme = {
        "$schema": "https://raw.githubusercontent.com/microsoft/powerbi-desktop-samples/main/Report%20Theme%20JSON%20Schema/reportThemeSchema-2.159.json",
        "name": "Professional Light Analytics",
        "dataColors": DATA_COLORS,
        "background": "#FFFFFF",
        "foreground": COLORS["text"],
        "foregroundNeutralSecondary": COLORS["muted"],
        "foregroundNeutralTertiary": "#718096",
        "foregroundNeutralLight": "#AAB7C5",
        "backgroundLight": "#F3F6FA",
        "backgroundNeutral": "#EAF0F6",
        "backgroundDark": "#D7E0EA",
        "tableAccent": "#168C83",
        "good": "#36966B",
        "neutral": "#D39A32",
        "bad": "#C56B6B",
        "maximum": "#3979C6",
        "center": "#D39A32",
        "minimum": "#168C83",
        "null": "#AAB7C5"
    }

    # Update registered theme resource files without changing report registration
    theme_files = list(THEME_DIR.glob("*.json")) if THEME_DIR.exists() else []

    if not theme_files:
        raise FileNotFoundError(
            "No registered theme JSON found. No theme file was changed."
        )

    for theme_file in theme_files:
        write_json(theme_file, theme)

    write_json(CUSTOM_THEME, theme)

    # Set page background to light grey
    page_file = PAGE / "page.json"
    page_data = read_json(page_file)

    page_objects = page_data.setdefault("objects", {})
    set_object(page_objects, "background", {
        "show": literal("true"),
        "color": fill(COLORS["page"]),
        "transparency": literal("0L")
    })

    write_json(page_file, page_data)

    # Update all 24 existing visual containers; preserve queries and positions
    updated = 0
    counts = {"card": 0, "slicer": 0, "chart": 0}

    for folder in visuals_dir.iterdir():
        visual_file = folder / "visual.json"
        if not visual_file.exists():
            continue

        data = read_json(visual_file)
        visual = data.get("visual", {})
        visual_type = visual.get("visualType", "")
        name = folder.name

        if name in KPI_COLORS:
            background = KPI_COLORS[name]
            counts["card"] += 1
        elif visual_type == "slicer":
            background = COLORS["slicer"]
            counts["slicer"] += 1
        else:
            background = COLORS["panel"]
            counts["chart"] += 1

        set_container_background(data, background)
        set_title_color(data)

        write_json(visual_file, data)
        updated += 1

    # Verify the files are valid JSON and the visuals remain present
    json.loads(page_file.read_text(encoding="utf-8"))

    for folder in visuals_dir.iterdir():
        visual_file = folder / "visual.json"
        if visual_file.exists():
            json.loads(visual_file.read_text(encoding="utf-8"))

    print("\nFINAL LIGHT THEME APPLIED")
    print("Visuals updated:", updated)
    print("KPI cards:", counts["card"])
    print("Slicers:", counts["slicer"])
    print("Charts:", counts["chart"])
    print("Theme:", "Professional Light Analytics")
    print("Backup:", backup)
    print("\nNo visual queries, measures, positions or data were changed.")

if __name__ == "__main__":
    main()
