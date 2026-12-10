"""Version README image URLs when their generated SVG bytes change."""

from functools import cache
from hashlib import sha256
from pathlib import Path
import re


ROOT = Path(__file__).resolve().parents[1]
IMAGE = re.compile(r'(\bsrc(?:set)?=")(assets/[a-z0-9-]+\.svg)(?:\?v=[a-f0-9]+)?(")')


@cache
def fingerprint(path):
    return sha256((ROOT / path).read_bytes()).hexdigest()[:12]


readme = ROOT / "README.md"
original = readme.read_text(encoding="utf-8")
updated = IMAGE.sub(lambda m: f"{m[1]}{m[2]}?v={fingerprint(m[2])}{m[3]}", original)
if updated != original:
    readme.write_text(updated, encoding="utf-8", newline="\n")
print(f"Versioned {fingerprint.cache_info().currsize} README assets.")
