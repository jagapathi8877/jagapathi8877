"""Publish generated README SVGs under filenames that include their content hash."""

from hashlib import sha256
from pathlib import Path
import re


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "assets" / "live"
IMAGE = re.compile(r'(\bsrc(?:set)?=")(assets/(?:live/)?([a-z0-9-]+)(?:\.[a-f0-9]{12})?\.svg)(?:\?v=[a-f0-9]+)?(")')
STAMPED = re.compile(r"[a-z0-9-]+\.[a-f0-9]{12}\.svg")


def publish():
    readme = ROOT / "README.md"
    original = readme.read_text(encoding="utf-8")
    matches = list(IMAGE.finditer(original))
    if not matches:
        raise ValueError("No local SVG references in the profile README")
    OUTPUT.mkdir(exist_ok=True)
    previous = {Path(m[2]).name for m in matches if m[2].startswith("assets/live/")}
    paths = {}
    for stem in {m[3] for m in matches}:
        content = (ROOT / "assets" / f"{stem}.svg").read_bytes()
        name = f"{stem}.{sha256(content).hexdigest()[:12]}.svg"
        path = OUTPUT / name
        if not path.exists():
            path.write_bytes(content)
        paths[stem] = name

    updated = IMAGE.sub(lambda m: f"{m[1]}assets/live/{paths[m[3]]}{m[4]}", original)
    if updated != original:
        readme.write_text(updated, encoding="utf-8", newline="\n")
    # Keep the immediately previous version available to a cached README.
    keep = previous | set(paths.values())
    for old in OUTPUT.glob("*.svg"):
        if STAMPED.fullmatch(old.name) and old.name not in keep:
            old.unlink()
    print(f"Versioned {len(paths)} README assets.")


if __name__ == "__main__":
    publish()
