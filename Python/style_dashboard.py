
import json
import shutil
from pathlib import Path
from datetime import datetime

ROOT = Path(
    r"C:\ayush\Ecommerce_Analytics_Project"
    r"\Ecommerce_Analytics_Dashboard.Report\definition"
)
PAGE_ID = "99683e593f526a5971b2"
PAGE = ROOT / "pages" / PAGE_ID
VISUALS = PAGE / "visuals"

NAVY = "#14243A"
WHITE = "#FFFFFF"
BORDER = "#DCE5EF"
SLATE = "#64748B"

def expr(value):
    return {"expr": {"Literal": {"Value": value}}}

def color(value):
    return {"solid": {"color": expr("'" + value + "'")}}

def entry(properties):
    return [{"properties": properties}]

def set_object(container, name, properties):
    container[name] = entry(properties)

def main():
    if not PAGE.joinpath("page.json").exists():
        raise FileNotFoundError("Target page.json not found.")

    files = sorted(VISUALS.glob("*/visual.json"))
    if len(files) != 24:
        raise RuntimeError(
            f"Expected 24 visuals; found {len(files)}. No changes made."
        )

    page_data = json.loads(
        (PAGE / "page.json").read_text(encoding="utf-8")
    )

    visual_data = [
        (f, json.loads(f.read_text(encoding="utf-8")))
        for f in files
    ]

    # Validate all files before creating or changing anything.
    for path, data in visual_data:
        if "visual" not in data or "position" not in data:
            raise ValueError(f"Unexpected visual structure: {path}")

    backup = ROOT.parent / (
        "Ecommerce_Analytics_Dashboard_backup_"
        + datetime.now().strftime("%Y%m%d_%H%M%S")
    )
    shutil.copytree(ROOT.parent, backup)

    # Page background.
    page_objects = page_data.setdefault("objects", {})
    set_object(
        page_objects,
        "background",
        {
            "color": color(NAVY),
            "transparency": expr("0D")
        }
    )

    # Consistent formatting for all visual containers.
    for path, data in visual_data:
        visual = data["visual"]
        vco = visual.setdefault("visualContainerObjects", {})

        set_object(
            vco,
            "background",
            {
                "show": expr("true"),
                "color": color(WHITE),
                "transparency": expr("0D")
            }
        )

        set_object(
            vco,
            "border",
            {
                "show": expr("true"),
                "color": color(BORDER),
                "radius": expr("8D"),
                "width": expr("1D")
            }
        )

        set_object(
            vco,
            "padding",
            {
                "top": expr("8D"),
                "bottom": expr("8D"),
                "left": expr("12D"),
                "right": expr("12D")
            }
        )

        # Preserve each visual's existing title text.
        title_items = vco.get("title", [])
        if title_items:
            props = title_items[0].setdefault("properties", {})
            props["fontColor"] = color(NAVY)
            props["fontSize"] = expr("12D")
            props["fontFamily"] = expr("'Segoe UI'")
            props["bold"] = expr("true")

        path.write_text(
            json.dumps(data, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8"
        )

    (PAGE / "page.json").write_text(
        json.dumps(page_data, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8"
    )

    # Validate saved JSON and ensure visual count is unchanged.
    for path in files:
        json.loads(path.read_text(encoding="utf-8"))

    print("STYLING APPLIED")
    print("Page background:", NAVY)
    print("Visual surfaces:", WHITE)
    print("Border:", BORDER)
    print("Visuals styled:", len(files))
    print("Backup:", backup)

if __name__ == "__main__":
    main()
