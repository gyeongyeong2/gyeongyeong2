"""Pre-publish checks for the profile README and its assets.

    python scripts/check_readme.py            # local checks only
    python scripts/check_readme.py --online   # also request external links

Fails (exit code 1) on: missing files, images without alt text, <picture>
blocks without both theme variants, key-figure tiles whose number the README
text does not state, malformed SVG, external or scripted content inside SVG,
absolute local paths, and files over the size budget.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
README = ROOT / "README.md"
SVG_BUDGET = 160 * 1024
RASTER_BUDGET = 1024 * 1024
TOTAL_BUDGET = 4 * 1024 * 1024
LOCAL_PATH = re.compile(r"([A-Za-z]:\\|[A-Za-z]:/Users/|/Users/[^/\s]+/|file://)", re.I)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--online", action="store_true")
    args = parser.parse_args()
    errors: list[str] = []
    warnings: list[str] = []
    text = README.read_text(encoding="utf-8")

    refs = set(re.findall(r'(?:src|srcset)="([^"]+)"', text))
    for ref in sorted(refs):
        if ref.startswith(("http://", "https://")):
            warnings.append(f"external image (not stored in the repo): {ref}")
        elif not (ROOT / ref).is_file():
            errors.append(f"missing file: {ref}")

    for tag in re.findall(r"<img\b[^>]*>", text):
        if " alt=" not in tag:
            errors.append(f"<img> without alt: {tag[:90]}")

    for block in re.findall(r"<picture>.*?</picture>", text, flags=re.S):
        dark = re.search(r'media="\(prefers-color-scheme: dark\)" srcset="([^"]+)"', block)
        light = re.search(r'<img [^>]*src="([^"]+)"', block)
        if not (dark and light):
            errors.append(f"<picture> without both theme variants: {block[:90]}")
        elif dark.group(1).replace("-dark", "-light") != light.group(1):
            warnings.append(f"theme pair names differ: {dark.group(1)} / {light.group(1)}")

    for href in re.findall(r'href="([^"]+)"', text) + re.findall(r"\]\(([^)]+)\)", text):
        if href.startswith("#") or href.startswith(("http://", "https://", "mailto:")):
            continue
        if not (ROOT / href).exists():
            errors.append(f"broken relative link: {href}")

    if LOCAL_PATH.search(text):
        errors.append("README contains an absolute local path")

    # A key-figure tile may only show a number that the README text also states.
    figures = ROOT / "scripts" / "data" / "figures.json"
    if figures.is_file():
        for project, items in json.loads(figures.read_text(encoding="utf-8")).items():
            for item in items:
                if item["text"] not in text:
                    errors.append(f"figure tile {project}/{item['slug']} shows {item['value']} "
                                  f"but README does not say {item['text']!r}")

    total = 0
    for path in sorted((ROOT / "assets").rglob("*")):
        if not path.is_file():
            continue
        size = path.stat().st_size
        total += size
        rel = path.relative_to(ROOT).as_posix()
        if path.suffix == ".svg":
            raw = path.read_text(encoding="utf-8")
            try:
                root = ET.fromstring(raw)
            except ET.ParseError as exc:
                errors.append(f"malformed SVG {rel}: {exc}")
                continue
            if "viewBox" not in root.attrib:
                errors.append(f"SVG without viewBox: {rel}")
            if root.find("{http://www.w3.org/2000/svg}title") is None:
                warnings.append(f"SVG without <title>: {rel}")
            if re.search(r"<script|<foreignObject|@import|href=\"https?:", raw):
                errors.append(f"SVG loads external or scripted content: {rel}")
            if LOCAL_PATH.search(raw):
                errors.append(f"SVG contains an absolute local path: {rel}")
            if size > SVG_BUDGET:
                errors.append(f"SVG over {SVG_BUDGET // 1024} KiB: {rel} ({size // 1024} KiB)")
        elif path.suffix in (".png", ".jpg", ".jpeg", ".webp", ".gif") and size > RASTER_BUDGET:
            if rel == "assets/banner/banner.png" and size <= 5 * RASTER_BUDGET:
                # The approved banner is never re-encoded lossily; flag it for lossless optimisation only.
                warnings.append(f"banner is {size // 1024} KiB; consider lossless PNG optimisation")
            else:
                errors.append(f"image over {RASTER_BUDGET // 1024} KiB: {rel} ({size // 1024} KiB)")
    if total > TOTAL_BUDGET:
        errors.append(f"assets total {total // 1024} KiB exceeds {TOTAL_BUDGET // 1024} KiB")

    if args.online:
        for url in sorted(set(re.findall(r'https?://[^\s"<>)]+', text))):
            try:
                req = urllib.request.Request(url, method="HEAD", headers={"User-Agent": "profile-link-check"})
                with urllib.request.urlopen(req, timeout=20) as resp:
                    if resp.status >= 400:
                        errors.append(f"link {url} -> {resp.status}")
            except Exception as exc:  # noqa: BLE001 - report every failure
                errors.append(f"link {url} -> {exc}")

    for w in warnings:
        print(f"warning: {w}")
    for e in errors:
        print(f"ERROR: {e}")
    print(f"checked {len(refs)} image references, assets {total / 1024:.0f} KiB: "
          f"{len(errors)} error(s), {len(warnings)} warning(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
