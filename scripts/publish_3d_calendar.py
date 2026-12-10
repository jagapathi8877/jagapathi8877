"""Validate both action outputs before installing the 3D calendars."""

from pathlib import Path
import re
from xml.etree import ElementTree as ET


ROOT = Path(__file__).resolve().parents[1]
NS = "{http://www.w3.org/2000/svg}"
FILES = {"dark": "profile-night-rainbow.svg", "light": "profile-gitblock.svg"}
ANIMATION_TAGS = {"animate", "animateColor", "animateMotion", "animateTransform", "set"}


def read_calendar(path):
    raw = path.read_bytes()
    root = ET.fromstring(raw)
    if root.tag != NS + "svg" or root.get("viewBox") != "0 0 1280 850":
        raise ValueError(f"{path.name} did not return a 1280 × 850 SVG")
    labels = [(node.text or "").strip() for node in root.iter(NS + "text")]
    total = next(
        (labels[i - 1] for i, label in enumerate(labels) if i and label == "contributions"), "",
    )
    if not re.fullmatch(r"[0-9]+(?:,[0-9]{3})*", total):
        raise ValueError(f"{path.name} is missing its GitHub contribution total")
    return raw, root, total


def freeze(root):
    for parent in root.iter():
        for child in list(parent):
            if child.tag.removeprefix(NS) in ANIMATION_TAGS:
                parent.remove(child)
    style = ET.SubElement(root, NS + "style")
    style.text = "* { animation: none !important; transition: none !important; }"
    ET.register_namespace("", NS[1:-1])
    return ET.tostring(root, encoding="utf-8") + b"\n"


def publish(source):
    calendars = {mode: read_calendar(source / filename) for mode, filename in FILES.items()}
    totals = {total for _, _, total in calendars.values()}
    if len(totals) != 1:
        raise ValueError("Light and dark calendars report different totals")
    outputs = {
        filename: content
        for mode, (raw, root, _) in calendars.items()
        for filename, content in ((f"calendar-{mode}.svg", raw), (f"calendar-still-{mode}.svg", freeze(root)))
    }
    for filename, content in outputs.items():
        (ROOT / "assets" / filename).write_bytes(content)
    print(f"Installed the live 3D model for {totals.pop()} GitHub contributions, with a static version for reduced motion.")


if __name__ == "__main__":
    publish(ROOT / "profile-3d-contrib")
