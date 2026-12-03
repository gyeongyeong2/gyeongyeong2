"""Vendor the Simple Icons path data used by the Tech Stack tiles.

Run only when the icon selection changes:

    python scripts/vendor_icons.py

The result (scripts/data/simple_icons.json) is committed so that building the
profile never depends on a third-party service at render time.
"""
from __future__ import annotations

import json
import re
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "scripts" / "data" / "simple_icons.json"
BASE = "https://raw.githubusercontent.com/simple-icons/simple-icons/develop"

# slug -> display title (titles are checked against the upstream data file)
SLUGS = [
    "python", "pandas", "numpy", "sqlite",
    "qgis", "autocad",
    "git", "githubactions", "qt", "pytest",
    "claude", "googlegemini",
]


def fetch(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "profile-asset-vendor"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return resp.read()


def main() -> None:
    meta = json.loads(fetch(f"{BASE}/data/simple-icons.json"))
    icons = meta if isinstance(meta, list) else meta.get("icons", [])
    by_slug = {}
    for icon in icons:
        slug = icon.get("slug") or re.sub(r"[^a-z0-9]", "", icon["title"].lower())
        by_slug[slug] = icon
    out = {}
    for slug in SLUGS:
        info = by_slug[slug]
        svg = fetch(f"{BASE}/icons/{slug}.svg").decode("utf-8")
        path = re.search(r'<path d="([^"]+)"', svg).group(1)
        license_info = info.get("license") or {}
        out[slug] = {
            "title": info["title"],
            "hex": info["hex"],
            "source": info.get("source"),
            "license": license_info.get("type", "CC0-1.0 (Simple Icons)"),
            "path": path,
        }
    OUT.write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"wrote {OUT.relative_to(ROOT)} with {len(out)} icons")


if __name__ == "__main__":
    main()
