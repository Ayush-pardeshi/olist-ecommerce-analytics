
import json
import shutil
from pathlib import Path
from datetime import datetime

PROJECT = Path(r"C:\ayush\Ecommerce_Analytics_Project")
REPORT = PROJECT / "Ecommerce_Analytics_Dashboard.Report"
PAGE = REPORT / "definition" / "pages" / "99683e593f526a5971b2"
VISUALS = PAGE / "visuals"

THEME = REPORT / "StaticResources" / "RegisteredResources" / "Ecommerce_Navy_Teal06978941371475988.json"
CUSTOM_THEME = PROJECT / "custom_navy_teal_theme.json"

NAVY = "#14243A"
PANEL = "#1B3552"
SLICER = "#24435F"
TEXT = "#D8EAF2"
MUTED = "#A9C6D8"
BORDER = "#37617F"

PALETTE = [
    "#18A999", "#3B82F6", "#8B5CF6", "#F2B84B",
    "#16A34A", "#36A9C7", "#DC6B91", "#6978D8"
]

KPI_COLORS = {
    "kpi_01": "#176B70",
    "kpi_02": "#245B91",
    "kpi_03": "#59458C",
    "kpi_04": "#896022",
    "kpi_05": "#276B55",
    "kpi_06": "#246B83",
    "kpi_07": "#874765",
    "kpi_08": "#454D83"
}

CHART_COLORS = {
    "sales_trend": "#18A999",
    "category_revenue": "#3B82F6",
    "delivery_days_state": "#36A9C7",
    "kmeans_segments": "#8B5CF6",
    "rfm_segments": "#F2B84B",
    "revenue_state": "#16A34A"
}

DONUTS = {
    "payment_mix", "order_status", "delivery_timing",
    "purchase_type", "review_satisfaction"
}

def literal(value):
    return {"expr": {"Literal": {"Value": value}}}

def fill(hex_color):
    return {
        "solid": {
            "color": literal("'" + hex_color + "'")
        }
    }

def section(properties):
    return [{"properties": properties}]

def set_visual_object(objects, name, properties):
    objects[name] = section(properties)

def set_container_style(vco, bg, border):
    set_visual_object(vco, "background", {
        "show": literal("true"),
        "color": fill(bg),
        "transparency": literal("0D")
    })

    set_visual_object(vco, "border", {
        "show": literal("true"),
        "color": fill(border),
        "radius": literal("10D"),
        "width": literal("1D")
    })

def main():
    if not PAGE.exists() or not THEME.exists():
        raise FileNotFoundError("Report page or registered theme not found.")

    files = sorted(VISUALS.glob("*/visual.json"))

    if len(files) != 24:
        raise RuntimeError(
            f"Expected 24 visuals; found {len(files)}. No changes made."
        )

    page_file = PAGE / "page.json"
    page_data = json.loads(page_file.read_text(encoding="utf-8"))
    theme_data = json.loads(THEME.read_text(encoding="utf-8"))

    visual_data = [
        (f, json.loads(f.read_text(encoding="utf-8")))
        for f in files
    ]

    for path, data in visual_data:
        if "visual" not in data or "position" not in data:
            raise ValueError(f"Unexpected visual structure: {path}")

    # Create a backup outside the report folder.
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup = PROJECT / "backups" / f"color_update_{stamp}"
    backup.mkdir(parents=True, exist_ok=False)

    targets = [page_file, THEME]
    targets += files
    if CUSTOM_THEME.exists():
        targets.append(CUSTOM_THEME)

    for source in targets:
        relative = source.relative_to(PROJECT)
        destination = backup / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, destination)

    # Update registered theme colors.
    theme_data["dataColors"] = PALETTE
    theme_data["background"] = NAVY
    theme_data["foreground"] = TEXT
    theme_data["foregroundNeutralSecondary"] = MUTED
    theme_data["foregroundNeutralTertiary"] = "#86AFC5"
    theme_data["foregroundNeutralLight"] = "#668DA8"
    theme_data["backgroundLight"] = SLICER
    theme_data["backgroundNeutral"] = PANEL
    theme_data["backgroundDark"] = "#102033"
    theme_data["tableAccent"] = "#18A999"
    theme_data["good"] = "#16A34A"
    theme_data["neutral"] = "#F2B84B"
    theme_data["bad"] = "#DC6B91"

    # Legacy single-value KPI card typography.
    styles = theme_data.setdefault("visualStyles", {})
    styles["card"] = {
        "*": {
            "labels": [{
                "color": fill("#EAF7F7"),
                "fontFamily": "Segoe UI Semibold",
                "fontSize": 26,
                "bold": True
            }],
            "categoryLabels": [{
                "show": True,
                "color": fill("#D2E8EF"),
                "fontFamily": "Segoe UI",
                "fontSize": 11,
                "bold": True
            }]
        }
    }

    # Keep the report page navy.
    page_objects = page_data.setdefault("objects", {})
    set_visual_object(page_objects, "background", {
        "color": fill(NAVY),
        "transparency": literal("0D")
    })

    updated = []

    for path, data in visual_data:
        name = path.parent.name
        visual = data["visual"]
        visual_type = visual.get("visualType", "")
        vco = visual.setdefault("visualContainerObjects", {})
        objects = visual.setdefault("objects", {})

        if name in KPI_COLORS:
            bg = KPI_COLORS[name]
            set_container_style(vco, bg, "#527F9A")

            # Light, readable KPI value and category text.
            set_visual_object(objects, "labels", {
                "color": fill("#EAF7F7"),
                "fontFamily": "Segoe UI Semibold",
                "fontSize": literal("26D"),
                "bold": literal("true")
            })

            set_visual_object(objects, "categoryLabels", {
                "show": literal("true"),
                "color": fill("#D2E8EF"),
                "fontFamily": "Segoe UI",
                "fontSize": literal("11D"),
                "bold": literal("true")
            })

        elif visual_type == "slicer":
            set_container_style(vco, SLICER, "#3A7180")

        else:
            set_container_style(vco, PANEL, BORDER)

            if name in DONUTS:
                # Donut slices use the full report data palette.
                pass
            elif name in CHART_COLORS:
                set_visual_object(objects, "dataPoint", {
                    "defaultColor": fill(CHART_COLORS[name])
                })

        # Consistent title typography.
        title = vco.get("title", [])
        if title:
            props = title[0].setdefault("properties", {})
            props["fontColor"] = fill(TEXT)
            props["fontSize"] = literal("13D")
            props["fontFamily"] = literal("'Segoe UI Semibold'")
            props["bold"] = literal("true")

        updated.append((path, data))

    # Save changes.
    for path, data in updated:
        path.write_text(
            json.dumps(data, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8"
        )

    page_file.write_text(
        json.dumps(page_data, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8"
    )

    for theme_path in [THEME, CUSTOM_THEME]:
        if theme_path.exists() and theme_path != THEME:
            theme_path.write_text(
                json.dumps(theme_data, indent=2, ensure_ascii=False) + "\n",
                encoding="utf-8"
            )

    # Validate JSON and visual count.
    json.loads(page_file.read_text(encoding="utf-8"))
    json.loads(THEME.read_text(encoding="utf-8"))

    for path, _ in updated:
        json.loads(path.read_text(encoding="utf-8"))

    print("COLOR UPDATE SUCCESSFUL")
    print("KPI cards:", len(KPI_COLORS))
    print("Charts:", 11)
    print("Slicers: 5")
    print("Visuals preserved:", len(updated))
    print("Theme palette:", len(PALETTE), "colors")
    print("Backup:", backup)

if __name__ == "__main__":
    main()
