"""Build every static graphic used by README.md.

    python scripts/build_assets.py

Outputs (light and dark variants unless noted):
  assets/sections/      masthead, section headers and the divider
  assets/icons/         expertise and method icons; icons/stack/ holds the Tech Stack tiles (single variant)
  assets/figures/       key-figure tiles for the project cards (numbers from scripts/data/figures.json)
  assets/projects/      project thumbnails
  assets/banner/        city skyline footer

The activity graphic is produced separately by scripts/update_activity.py.
"""
from __future__ import annotations

import json

from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.svgLib.path import parse_path

from brand import ENGINE, MODES, PALETTES, ROOT, TILE, Doc, check_mark, fmt

DATA = ROOT / "scripts" / "data"


# ---------------------------------------------------------------------------
# Section headers and divider
# ---------------------------------------------------------------------------
SECTIONS = [
    ("about", "01", "PROFILE", "About", "Me"),
    ("expertise", "02", "CAPABILITIES", "Core", "Expertise"),
    ("projects", "03", "SELECTED WORK", "Featured", "Projects"),
    ("method", "04", "METHOD", "How I", "Work"),
    ("stack", "05", "TOOLKIT", "Tech", "Stack"),
    ("activity", "06", "LIVE DATA", "GitHub", "Activity"),
]


def section_header(slug, num, kicker, main, accent, mode):
    """Compact title graphic placed inside an <h2>; GitHub's h2 border draws the full-width rule."""
    pal = PALETTES[mode]
    doc = Doc(720, 92, f"{main} {accent}".strip())
    doc.add(f'<rect x="0" y="8" width="34" height="4" rx="2" fill="{pal["accent"]}"/>')
    doc.rich([(num, 700, pal["accent"]), ("  /  ", 600, pal["ink3"]), (kicker, 600, pal["ink2"])],
             0, 40, 15, tracking=0.2)
    runs = [(main + (" " if accent else ""), 700, pal["ink"])]
    if accent:
        runs.append((accent, 700, pal["accent"]))
    doc.rich(runs, 0, 82, 37)
    return doc.save(f"sections/{slug}-{mode}.svg")


def divider(mode):
    pal = PALETTES[mode]
    doc = Doc(1000, 28, "Section divider")
    doc.add(
        f'<path d="M0 14H476M524 14H1000" stroke="{pal["rule"]}" stroke-width="1.2"/>'
        f'<path d="M0 10v8M1000 10v8" stroke="{pal["rule"]}" stroke-width="1.2"/>'
        f'<rect x="495" y="9" width="10" height="10" transform="rotate(45 500 14)" fill="none" '
        f'stroke="{pal["accent"]}" stroke-width="1.4"/>'
        f'<circle cx="486" cy="14" r="1.6" fill="{pal["accent2"]}"/><circle cx="514" cy="14" r="1.6" fill="{pal["accent2"]}"/>'
    )
    return doc.save(f"sections/divider-{mode}.svg")


def masthead(mode):
    """Text-only title placed inside the <h1>. It holds the top of the page until the owner
    adds the approved banner image; it never imitates the banner artwork."""
    pal = PALETTES[mode]
    doc = Doc(720, 126, "The Development Lab")
    doc.add(f'<rect x="343" y="4" width="34" height="4" rx="2" fill="{pal["accent"]}"/>')
    runs = []
    for i, word in enumerate(["REAL ESTATE", "CAPITAL", "DATA", "AI"]):
        if i:
            runs.append(("   ·   ", 600, pal["accent"]))
        runs.append((word, 600, pal["ink2"]))
    doc.rich(runs, 360, 38, 14.5, tracking=0.2, anchor="middle")
    doc.rich([("The Development ", 700, pal["ink"]), ("Lab", 700, pal["accent"])], 360, 104, 62, anchor="middle")
    return doc.save(f"sections/masthead-{mode}.svg")


# ---------------------------------------------------------------------------
# Expertise icons (titles and text live in README so they stay readable on phones)
# ---------------------------------------------------------------------------
def icon_development(pal):
    s = pal["ink"]
    a = pal["accent"]
    return (
        f'<path d="M14 64H66" stroke="{s}" stroke-width="2.2" stroke-linecap="round"/>'
        f'<rect x="20" y="24" width="18" height="40" rx="1.5" fill="{a}" fill-opacity="0.18" stroke="{s}" stroke-width="2.2"/>'
        f'<path d="M25 31h8M25 38h8M25 45h8M25 52h8" stroke="{s}" stroke-width="1.6" stroke-linecap="round"/>'
        f'<rect x="38" y="38" width="15" height="26" rx="1.5" fill="{pal["panel"]}" stroke="{s}" stroke-width="2.2"/>'
        f'<path d="M42.5 45h6M42.5 51h6M42.5 57h6" stroke="{s}" stroke-width="1.6" stroke-linecap="round"/>'
        f'<path d="M60 64V18M44 18H68M60 18l-8 8M56 18v9" stroke="{a}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>'
        f'<rect x="53" y="27" width="6" height="4" rx="1" fill="{a}"/>'
    )


def icon_finance(pal):
    s = pal["ink"]
    return (
        f'<rect x="16" y="46" width="22" height="18" rx="2" fill="{pal["accent"]}" fill-opacity="0.85"/>'
        f'<rect x="16" y="35" width="22" height="9" rx="2" fill="{pal["accent2"]}"/>'
        f'<rect x="16" y="26" width="22" height="7" rx="2" fill="{pal["sand"]}"/>'
        f'<path d="M14 64H68" stroke="{s}" stroke-width="2.2" stroke-linecap="round"/>'
        f'<path d="M44 56L52 46L58 50L66 34" fill="none" stroke="{s}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>'
        f'<path d="M60 33.5L66.5 33L66 39.5" fill="none" stroke="{s}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>'
        f'<circle cx="27" cy="18" r="5.5" fill="none" stroke="{s}" stroke-width="2"/>'
    )


def icon_research(pal):
    s = pal["ink"]
    a = pal["accent"]
    return (
        f'<path d="M16 16V64H66" fill="none" stroke="{s}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>'
        f'<path d="M20 52L30 44L38 48L48 33L58 38L64 26" fill="none" stroke="{a}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>'
        f'<path d="M20 58L30 54L38 55L48 47L58 49L64 42" fill="none" stroke="{pal["green"]}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="1 4"/>'
        f'<circle cx="48" cy="33" r="3.2" fill="{pal["panel"]}" stroke="{s}" stroke-width="2"/>'
        f'<circle cx="64" cy="26" r="3.2" fill="{pal["glow"]}" stroke="{s}" stroke-width="2"/>'
        f'<circle cx="30" cy="44" r="3.2" fill="{pal["panel"]}" stroke="{s}" stroke-width="2"/>'
    )


def icon_ai(pal):
    s = pal["ink"]
    a = pal["accent"]
    nodes = [(20, 22), (60, 22), (20, 60), (60, 60)]
    lines = "".join(f'<path d="M{x} {y}L40 41" stroke="{a}" stroke-width="2" stroke-linecap="round"/>' for x, y in nodes)
    circles = "".join(
        f'<circle cx="{x}" cy="{y}" r="6" fill="{pal["panel"]}" stroke="{s}" stroke-width="2.2"/>' for x, y in nodes
    )
    return (
        lines + circles
        + f'<rect x="30" y="31" width="20" height="20" rx="5" fill="{a}" fill-opacity="0.2" stroke="{s}" stroke-width="2.2"/>'
        + f'<path d="M36 41h8M40 37v8" stroke="{s}" stroke-width="2" stroke-linecap="round"/>'
    )


EXPERTISE = [
    ("development", "Real Estate Development", icon_development),
    ("finance", "Real Estate Finance", icon_finance),
    ("research", "Research and Data Analytics", icon_research),
    ("ai", "AI Systems and Automation", icon_ai),
]


def icon_trace(pal):
    s, a = pal["ink"], pal["accent"]
    return (
        f'<rect x="14" y="14" width="32" height="42" rx="3.5" fill="{pal["panel"]}" stroke="{s}" stroke-width="2.2"/>'
        f'<path d="M20.5 24h19M20.5 31h14M20.5 45h16" stroke="{s}" stroke-width="1.6" stroke-linecap="round"/>'
        f'<rect x="19" y="35" width="22" height="6" rx="3" fill="{a}"/>'
        f'<path d="M41 38C52 38 50 52 57 56" fill="none" stroke="{a}" stroke-width="2.2" stroke-linecap="round" stroke-dasharray="1 4.2"/>'
        f'<circle cx="60" cy="58" r="8.5" fill="{a}" fill-opacity="0.18" stroke="{s}" stroke-width="2.2"/>'
        + check_mark(60, 58, 10, pal["green"], 2.2)
    )


def icon_ledger(pal):
    s, a = pal["ink"], pal["accent"]
    return (
        f'<rect x="13" y="15" width="54" height="50" rx="4.5" fill="{pal["panel"]}" stroke="{s}" stroke-width="2.2"/>'
        f'<path d="M13 28.5H67M41 28.5V65" stroke="{s}" stroke-width="1.8"/>'
        f'<path d="M20 22h12M48 22h12" stroke="{a}" stroke-width="2.4" stroke-linecap="round"/>'
        f'<path d="M20 37h14M20 46h10M20 55h13" stroke="{s}" stroke-width="1.7" stroke-linecap="round"/>'
        f'<path d="M51 37h10M47 46h14" stroke="{s}" stroke-width="1.7" stroke-linecap="round"/>'
        f'<rect x="46" y="51.5" width="16" height="7" rx="3.5" fill="{pal["sand"]}"/>'
    )


def icon_tests(pal):
    s = pal["ink"]
    rows = ""
    for y, width, done in [(24, 26, True), (40, 20, True), (56, 24, False)]:
        rows += (f'<rect x="15" y="{y - 7}" width="14" height="14" rx="3.5" fill="{pal["panel"]}" stroke="{s}" stroke-width="2"/>'
                 f'<path d="M37 {y}h{width}" stroke="{s}" stroke-width="2.2" stroke-linecap="round"/>')
        if done:
            rows += check_mark(22, y, 10, pal["green"], 2.2)
        else:
            rows += f'<circle cx="22" cy="{y}" r="2" fill="{pal["accent"]}"/>'
    return rows


def icon_audit(pal):
    s, a = pal["ink"], pal["accent"]
    return (
        f'<rect x="12" y="16" width="46" height="36" rx="5" fill="{pal["panel"]}" stroke="{s}" stroke-width="2.2"/>'
        f'<path d="M12 26H58" stroke="{s}" stroke-width="1.6"/>'
        f'<path d="M19 33l6 5-6 5" fill="none" stroke="{a}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>'
        f'<path d="M30 43h9" stroke="{s}" stroke-width="2" stroke-linecap="round"/>'
        f'<circle cx="54" cy="52" r="11" fill="{pal["sky2"]}" stroke="{s}" stroke-width="2.2"/>'
        f'<path d="M62 60l7 7" stroke="{s}" stroke-width="3.2" stroke-linecap="round"/>'
        + check_mark(54, 52, 12, pal["green"], 2.4)
    )


METHOD = [
    ("trace", "Every figure has a source", icon_trace),
    ("ledger", "Money is exact", icon_ledger),
    ("tests", "Tests come before the interface", icon_tests),
    ("audit", "AI works under audit", icon_audit),
]


def icon_tile(prefix, slug, title, icon, mode):
    pal = PALETTES[mode]
    doc = Doc(80, 80, title)
    doc.add(
        f'<rect x="0.7" y="0.7" width="78.6" height="78.6" rx="18" fill="{pal["sky2"]}" stroke="{pal["border"]}" stroke-width="1.4"/>'
        f'{icon(pal)}'
    )
    return doc.save(f"icons/{prefix}-{slug}-{mode}.svg")


# ---------------------------------------------------------------------------
# Key-figure tiles: one small card per number, so they wrap on phones and stay readable.
# The numbers live in scripts/data/figures.json; check_readme.py confirms that the README
# text states each of them.
# ---------------------------------------------------------------------------
def figure_tile(project, slug, value, label, mode):
    pal = PALETTES[mode]
    doc = Doc(204, 96, f"{value} {label.lower()}")
    doc.add(
        f'<rect x="0.75" y="0.75" width="202.5" height="94.5" rx="14" fill="{pal["panel"]}" stroke="{pal["border"]}" stroke-width="1.5"/>'
        f'<rect x="18" y="17" width="20" height="3.5" rx="1.75" fill="{pal["accent"]}"/>'
    )
    doc.text(value, 17, 58, 34, 700, pal["ink"])
    doc.text(label, 18, 79, 13, 600, pal["ink3"], tracking=0.1)
    return doc.save(f"figures/{project}-{slug}-{mode}.svg")


# ---------------------------------------------------------------------------
# Tech Stack tiles (one variant for both themes)
# ---------------------------------------------------------------------------
def custom_glyphs():
    """Glyphs drawn for tools without an icon in Simple Icons (24x24 grid).

    They are not official logos, so they take the profile's own colours rather than
    brand colours: ivory plus the dark-theme sky, blue, green and sand, which are tuned
    for a navy ground.
    """
    dark = PALETTES["dark"]
    ivory, sky = TILE["logo"], TILE["accent"]
    blue, green, sand = dark["accent"], dark["green"], dark["sand"]

    def line(width=1.7, color=ivory, opacity=None):
        extra = f' stroke-opacity="{opacity}"' if opacity is not None else ""
        return (f'fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round" '
                f'stroke-linejoin="round"{extra}')

    return {
        "excel": (
            f'<rect x="2.5" y="3.5" width="19" height="17" rx="2.4" {line(color=green)}/>'
            f'<path d="M2.5 8.6H21.5M2.5 13.4H21.5M8.6 3.5V20.5M15 3.5V20.5" {line(1.3, green)}/>'
            f'<path d="M2.5 8.6V5.9a2.4 2.4 0 0 1 2.4-2.4h14.2a2.4 2.4 0 0 1 2.4 2.4v2.7Z" fill="{green}"/>'
            f'<rect x="9.4" y="9.4" width="4.8" height="3.2" rx=".6" fill="{ivory}"/>'
        ),
        "financial-modeling": (
            f'<path d="M2.5 21H21.5" {line()}/>'
            f'<rect x="3.5" y="12" width="3.6" height="9" rx=".8" fill="{sky}"/>'
            f'<rect x="8.3" y="7" width="3.6" height="5" rx=".8" fill="{green}"/>'
            f'<rect x="13.1" y="7" width="3.6" height="4" rx=".8" fill="{sand}"/>'
            f'<rect x="17.9" y="11" width="3.6" height="10" rx=".8" fill="{ivory}"/>'
            f'<path d="M7.1 12H8.3M11.9 7H13.1M16.7 11H17.9" {line(1)}/>'
            f'<path d="M3 4.5h3M4.5 3v3" {line(1.3, green)}/>'
        ),
        "dart": (
            f'<path d="M5 2.8h9l5 5v13.4a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V3.8a1 1 0 0 1 1-1z" {line(color=sky)}/>'
            f'<path d="M14 2.8v5h5" {line(color=sky)}/>'
            f'<path d="M7.5 11h7M7.5 14h4" {line(1.4)}/>'
            f'<circle cx="15.2" cy="16.6" r="3.2" fill="{TILE["bottom"]}" stroke="{sand}" stroke-width="1.7"/>'
            f'<path d="M17.6 19l2.7 2.7" {line(1.9, sand)}/>'
        ),
        "econometrics": (
            f'<path d="M3 3.5V20.5H21" {line()}/>'
            f'<path d="M5.5 17.5L20 6.5L20 10.3L5.5 19.6Z" fill="{sand}" fill-opacity=".3"/>'
            f'<path d="M5.5 18.6L20 8.4" {line(1.7, sand)}/>'
            + "".join(f'<circle cx="{x}" cy="{y}" r="1.25" fill="{sky}"/>'
                      for x, y in [(6.8, 15.6), (8.6, 18.4), (10.6, 14.2), (12.4, 15.9), (14.3, 11.4),
                                   (16.1, 13.2), (18.2, 8.9), (19.4, 11.6)])
        ),
        "gephi": (
            f'<path d="M6 6.5L12 12M18.5 5.5L12 12M12 12L5.5 18M12 12L18.5 17.5M6 6.5L18.5 5.5M5.5 18L18.5 17.5" '
            f'{line(1.3, opacity=0.6)}/>'
            + "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}"/>'
                      for x, y, r, c in [(12, 12, 3.1, sand), (6, 6.5, 2.2, sky), (18.5, 5.5, 2.4, green),
                                         (5.5, 18, 2.4, blue), (18.5, 17.5, 2.1, ivory)])
        ),
        "spatial-data": (
            f'<path d="M12 3.4L21 8L12 12.6L3 8Z" fill="{green}"/>'
            f'<path d="M3 12L12 16.6L21 12" {line(color=sky)}/>'
            f'<path d="M3 16L12 20.6L21 16" {line(color=blue, opacity=0.8)}/>'
            f'<circle cx="12" cy="8" r="1.7" fill="{sand}"/>'
        ),
        "vscode": (
            f'<rect x="2.5" y="4" width="19" height="16" rx="2.4" {line(color=blue)}/>'
            f'<path d="M2.5 8H21.5" {line(1.3, blue)}/>'
            f'<circle cx="5.2" cy="6" r=".75" fill="{ivory}"/><circle cx="7.6" cy="6" r=".75" fill="{ivory}"/>'
            f'<path d="M9.2 11.2L6.8 13.8L9.2 16.4M14.8 11.2L17.2 13.8L14.8 16.4" {line(1.8, sky)}/>'
            f'<path d="M12.9 10.6L11.1 17" {line(1.5)}/>'
        ),
        "codex": (
            f'<rect x="2.5" y="4" width="19" height="16" rx="3" {line()}/>'
            f'<path d="M6.6 9.6L10 12.2L6.6 14.8" {line(2, green)}/>'
            f'<path d="M11.8 15.4H17" {line(2, green)}/>'
        ),
    }


# Brand colours for Simple Icons marks on the navy tile. Marks not listed here are filled
# with their Simple Icons hex. Listed marks follow the colours of each project's published
# logo, group by group (contour indices of the Simple Icons path):
#   Python  blue and yellow gradients of python.org's logo
#   pandas  the official mark for dark backgrounds: white bars, yellow and magenta squares
#   NumPy   the two blues of the NumPy logomark
#   SQLite  the blue square gradient of the SQLite logo; its dark feather is drawn white
#   pytest  the four coloured bars and the grey crossbar of the pytest logo
LOGO_FILLS = {
    "python": [((0, 1), ("diagonal", "#5A9FD4", "#306998")), ((2, 3), ("diagonal", "#FFE873", "#FFD43B"))],
    "pandas": [((0, 2, 3, 4, 6, 7), "#FFFFFF"), ((5,), "#FFCA00"), ((1,), "#E70488")],
    "numpy": [((0, 1, 2, 3, 4, 5, 6, 7), "#4DABCF"), ((8,), "#4D77CF")],
    "sqlite": [((1,), ("vertical", "#97D9F6", "#0F80CC")), ((0,), "#FFFFFF")],
    "pytest": [((4,), "#696969"), ((0, 5), "#009FE3"), ((1, 6), "#C7D302"), ((2, 7), "#F07E16"),
               ((3, 8), "#DF2815")],
}


def path_contours(d):
    """Split SVG path data into contours with absolute coordinates."""
    rec = RecordingPen()
    parse_path(d, rec)
    contours, current = [], []
    for op, args in rec.value:
        current.append((op, args))
        if op in ("closePath", "endPath"):
            contours.append(current)
            current = []
    if current:
        contours.append(current)
    return contours


def contour_data(contours):
    pen = SVGPathPen(None, ntos=lambda v: fmt(v, 3))
    for contour in contours:
        for op, args in contour:
            getattr(pen, "closePath" if op == "endPath" else op)(*args)
    return pen.getCommands()


def brand_mark(doc, key, simple):
    """Simple Icons mark in its brand colours, as SVG for the 24-unit grid."""
    icon = simple[key]
    plan = LOGO_FILLS.get(key)
    if plan is None:
        return f'<path d="{icon["path"]}" fill="#{icon["hex"]}"/>'
    contours = path_contours(icon["path"])
    used = sorted(i for group, _ in plan for i in group)
    if used != list(range(len(contours))):
        raise SystemExit(f"{key}: colour plan covers contours {used}, the path has {len(contours)}")
    parts = []
    for group, paint in plan:
        if isinstance(paint, tuple):
            direction, start, end = paint
            x2, y2 = (1, 1) if direction == "diagonal" else (0, 1)
            paint = doc.linear([(0, start, 1), (1, end, 1)], x2=x2, y2=y2)
        parts.append(f'<path d="{contour_data([contours[i] for i in group])}" fill="{paint}"/>')
    return "".join(parts)


# file slug -> (accessible name, source, Simple Icons slug or custom glyph key)
TECH = {
    "excel": ("Microsoft Excel", "custom", "excel"),
    "financial-modeling": ("Financial modeling: PF and development cash flows", "custom", "financial-modeling"),
    "dart": ("DART disclosure analysis", "custom", "dart"),
    "eviews": ("EViews", "custom", "eviews"),
    "stata": ("Stata", "custom", "stata"),
    "econometrics": ("Econometric methods", "custom", "econometrics"),
    "gephi": ("Gephi network analysis", "custom", "gephi"),
    "python": ("Python", "simple", "python"),
    "pandas": ("pandas", "simple", "pandas"),
    "numpy": ("NumPy", "simple", "numpy"),
    "sqlite": ("SQLite and SQL", "simple", "sqlite"),
    "qgis": ("QGIS", "simple", "qgis"),
    "spatial-data": ("Spatial data: shapefiles and public GIS layers", "custom", "spatial-data"),
    "autocad": ("AutoCAD", "simple", "autocad"),
    "vscode": ("Visual Studio Code", "custom", "vscode"),
    "git": ("Git", "simple", "git"),
    "github-actions": ("GitHub Actions", "simple", "githubactions"),
    "qt": ("Qt for Python (PySide6)", "simple", "qt"),
    "pytest": ("pytest", "simple", "pytest"),
    "codex": ("OpenAI Codex", "custom", "codex"),
    "claude-code": ("Claude Code", "simple", "claude"),
    "gemini": ("Gemini (Google Antigravity)", "simple", "googlegemini"),
}


def tech_tile(slug, name, source, key, simple, glyphs):
    doc = Doc(256, 256, name)
    fill = doc.linear([(0, TILE["top"], 1), (1, TILE["bottom"], 1)])
    shine = doc.linear([(0, "#FFFFFF", 0.10), (0.45, "#FFFFFF", 0.0)])
    doc.add(
        f'<rect width="256" height="256" rx="56" fill="{fill}"/>'
        f'<rect width="256" height="256" rx="56" fill="{shine}"/>'
        f'<rect x="1.5" y="1.5" width="253" height="253" rx="54.5" fill="none" stroke="{TILE["border"]}" stroke-width="3"/>'
    )
    if source == "simple":
        doc.add(f'<g transform="translate(60 60) scale(5.6667)">{brand_mark(doc, key, simple)}</g>')
    elif key in ("eviews", "stata"):
        dark = PALETTES["dark"]
        text = "EV" if key == "eviews" else "st"
        size = 104 if key == "eviews" else 118
        ink = dark["sand"] if key == "eviews" else dark["accent"]
        doc.text(text, 128, 150 if key == "eviews" else 148, size, 800, ink, anchor="middle", tracking=-0.02)
        if key == "eviews":
            doc.add(f'<path d="M72 186L100 172L126 180L156 160L184 166" fill="none" stroke="{TILE["accent"]}" '
                    f'stroke-width="9" stroke-linecap="round" stroke-linejoin="round"/>')
        else:
            doc.add(f'<rect x="82" y="174" width="92" height="9" rx="4.5" fill="{TILE["logo"]}"/>')
    else:
        doc.add(f'<g transform="translate(60 60) scale(5.6667)">{glyphs[key]}</g>')
    return doc.save(f"icons/stack/{slug}.svg")


# ---------------------------------------------------------------------------
# Project covers: wide 16:5 cards above each project; title and label live in README
# ---------------------------------------------------------------------------
TW, TH = 960, 300


def thumb_frame(doc, pal, kicker):
    bg = doc.linear([(0, pal["panel_top"], 1), (1, pal["panel_bottom"], 1)], x1=0, y1=0, x2=0.3, y2=1)
    clip = doc.clip_rect(0, 0, TW, TH, 22)
    grid = "".join(f"M{x} 0V{TH}" for x in range(40, TW, 40)) + "".join(f"M0 {y}H{TW}" for y in range(40, TH, 40))
    doc.add(
        f'<rect width="{TW}" height="{TH}" rx="22" fill="{bg}"/>'
        f'<g clip-path="{clip}"><path d="{grid}" stroke="{pal["grid"]}" stroke-width="1"/></g>'
        f'<rect x="0.75" y="0.75" width="{TW - 1.5}" height="{TH - 1.5}" rx="21.25" fill="none" stroke="{pal["border"]}" stroke-width="1.5"/>'
        f'<rect x="32" y="28" width="30" height="5" rx="2.5" fill="{pal["accent"]}"/>'
    )
    doc.text(kicker, 32, 66, 17, 700, pal["ink2"], tracking=0.16)


def thumb_lab(mode):
    pal = PALETTES[mode]
    doc = Doc(TW, TH, "Illustration: a development project's dated cash flows beside its build-out, from land to settlement")
    thumb_frame(doc, pal, "SIMULATOR")
    ink, acc = pal["ink"], pal["accent"]
    zero, scale = 186, 1.05
    bars = [-34, -58, -22, -16, -28, -30, -24, 18, 30, 44, 52, 60, 38, 70]
    x0, step, bw = 44, 30, 20
    for k, v in enumerate(bars):
        h = abs(v) * scale
        y = zero - h if v > 0 else zero
        doc.add(f'<rect x="{x0 + k * step}" y="{fmt(y)}" width="{bw}" height="{fmt(h)}" rx="3" '
                f'fill="{acc if v > 0 else pal["ink3"]}" fill-opacity="{0.9 if v > 0 else 0.45}"/>')
    doc.add(f'<path d="M32 {zero}H470" stroke="{pal["rule"]}" stroke-width="1.8"/>')
    cum, pts = 0, []
    for k, v in enumerate(bars):
        cum += v
        pts.append((x0 + bw / 2 + k * step, zero - cum * 0.24))
    doc.add(f'<path d="M{"L".join(f"{fmt(a)} {fmt(b)}" for a, b in pts)}" fill="none" stroke="{ink}" stroke-width="2.6" '
            f'stroke-linejoin="round" stroke-dasharray="7 5"/>')
    doc.text("dated cash flow", 44, 284, 15, 700, pal["ink3"], tracking=0.12)
    ground = 262
    doc.add(f'<path d="M500 {ground}H928" stroke="{ink}" stroke-width="2.4"/>')
    doc.add(f'<rect x="510" y="{ground - 8}" width="62" height="8" fill="{pal["sand"]}" fill-opacity="0.6"/>')
    doc.add(f'<rect x="590" y="{ground - 28}" width="52" height="28" rx="3" fill="{pal["panel"]}" stroke="{ink}" '
            f'stroke-width="2" stroke-dasharray="6 5"/>')
    doc.add(f'<path d="M670 {ground}V148M650 148H724M670 148l-14 14M710 148v14" stroke="{acc}" stroke-width="2.8" '
            f'stroke-linecap="round" stroke-linejoin="round"/>')
    for i, (bx, bw2, bh) in enumerate([(730, 52, 96), (790, 42, 70), (840, 50, 128), (898, 30, 84)]):
        doc.add(f'<rect x="{bx}" y="{ground - bh}" width="{bw2}" height="{bh}" rx="3" fill="{acc}" '
                f'fill-opacity="{0.14 + 0.05 * i}" stroke="{ink}" stroke-width="2"/>')
        for wy in range(ground - bh + 14, ground - 8, 14):
            doc.add(f'<path d="M{bx + 9} {wy}H{bx + bw2 - 9}" stroke="{ink}" stroke-width="1.4" stroke-opacity="0.45"/>')
    doc.text("land  →  permit  →  PF  →  build  →  settle", 928, 284, 15, 700, pal["ink3"], anchor="end", tracking=0.06)
    return doc.save(f"projects/development-lab-{mode}.svg")


def _alert(cx, cy, pal):
    return (f'<circle cx="{fmt(cx)}" cy="{fmt(cy)}" r="10" fill="{pal["sand"]}"/>'
            f'<path d="M{fmt(cx)} {fmt(cy - 5.5)}v6" stroke="{pal["panel"]}" stroke-width="2.8" stroke-linecap="round"/>'
            f'<circle cx="{fmt(cx)}" cy="{fmt(cy + 4.6)}" r="1.7" fill="{pal["panel"]}"/>')


def thumb_verification(mode):
    pal = PALETTES[mode]
    doc = Doc(TW, TH, "Illustration: a filing traced to a ledger of figures with checks, an open conflict and a hashed source copy")
    thumb_frame(doc, pal, "DATA PIPELINE")
    ink, acc = pal["ink"], pal["accent"]
    for k in range(3):
        ox, oy = 36 + k * 10, 92 + k * 10
        doc.add(f'<rect x="{ox}" y="{oy}" width="190" height="176" rx="10" fill="{pal["panel"]}" stroke="{pal["border"]}" stroke-width="1.6"/>')
    fx, fy = 56, 112
    doc.text("FILING", fx + 16, fy + 32, 15, 700, pal["ink3"], tracking=0.16)
    for i, w in enumerate([132, 150, 110, 154, 96, 138]):
        y = fy + 52 + i * 20
        doc.add(f'<rect x="{fx + 16}" y="{y}" width="{w}" height="9" rx="4.5" fill="{acc if i == 3 else pal["rule"]}"/>')
    doc.add(f'<rect x="{fx + 8}" y="{fy + 52 + 3 * 20 - 8}" width="172" height="25" rx="6" fill="none" stroke="{acc}" stroke-width="2.2"/>')
    sy = fy + 52 + 3 * 20 + 4
    doc.add(f'<path d="M244 {sy}C276 {sy} 276 180 300 180" fill="none" stroke="{acc}" stroke-width="2.6" stroke-dasharray="7 5"/>'
            f'<circle cx="300" cy="180" r="4.5" fill="{acc}"/>')
    tx, ty, tw, th = 304, 92, 384, 186
    doc.add(f'<rect x="{tx}" y="{ty}" width="{tw}" height="{th}" rx="12" fill="{pal["panel"]}" stroke="{pal["border"]}" stroke-width="1.6"/>')
    for label, off in [("FIGURE", 20), ("AS OF", 140), ("BASIS", 226), ("SOURCE", 302)]:
        doc.text(label, tx + off, ty + 32, 14, 700, pal["ink3"], tracking=0.12)
    doc.add(f'<path d="M{tx} {ty + 46}H{tx + tw}" stroke="{pal["border"]}" stroke-width="1.4"/>')
    for i in range(4):
        y = ty + 72 + i * 32
        hl = i == 1
        if hl:
            doc.add(f'<rect x="{tx + 6}" y="{y - 14}" width="{tw - 12}" height="28" rx="7" fill="{acc}" fill-opacity="0.12"/>')
        for off, w in [(20, 96), (140, 62), (226, 52), (302, 30)]:
            doc.add(f'<rect x="{tx + off}" y="{y - 4.5}" width="{w}" height="9" rx="4.5" fill="{ink if hl else pal["rule"]}" '
                    f'fill-opacity="{0.75 if hl else 1}"/>')
        if i == 3:
            doc.add(_alert(tx + tw - 22, y, pal))
        else:
            doc.add(check_mark(tx + tw - 22, y, 15, pal["green"], 2.8))
    px = 716
    doc.add(f'<rect x="{px}" y="120" width="212" height="44" rx="22" fill="{pal["panel"]}" stroke="{pal["green"]}" stroke-width="2"/>')
    doc.add(check_mark(px + 28, 142, 15, pal["green"], 2.8))
    doc.text("SHA-256 copy", px + 48, 148, 17, 700, ink)
    doc.add(f'<rect x="{px}" y="184" width="212" height="44" rx="22" fill="{pal["panel"]}" stroke="{pal["sand"]}" stroke-width="2"/>')
    doc.add(_alert(px + 28, 206, pal))
    doc.text("open conflict", px + 48, 212, 17, 700, ink)
    return doc.save(f"projects/financial-verification-{mode}.svg")


def thumb_agents(mode):
    pal = PALETTES[mode]
    doc = Doc(TW, TH, "Illustration: drafts from Codex, Claude Code and an imported Gemini draft registered with hashes, "
                      "then independently reviewed into one design")
    thumb_frame(doc, pal, "ORCHESTRATION")
    ink, acc = pal["ink"], pal["accent"]
    agents = [("Codex", "draft A"), ("Claude Code", "draft B"), ("Gemini", "draft C · imported")]
    for i, (name, tag) in enumerate(agents):
        y = 92 + i * 64
        doc.add(f'<rect x="36" y="{y}" width="260" height="52" rx="12" fill="{pal["panel"]}" stroke="{pal["border"]}" stroke-width="1.6"/>')
        doc.add(f'<circle cx="64" cy="{y + 26}" r="11" fill="{acc}" fill-opacity="{0.3 + 0.25 * i}"/>')
        doc.text(name, 86, y + 24, 18, 700, ink)
        doc.text(tag, 86, y + 43, 14, 600, pal["ink3"])
        doc.add(f'<path d="M296 {y + 26}C334 {y + 26} 334 182 366 182" fill="none" stroke="{acc}" stroke-width="2.4"/>')
    doc.add(f'<rect x="366" y="138" width="168" height="88" rx="16" fill="{acc}" fill-opacity="0.14" stroke="{acc}" stroke-width="2"/>')
    doc.text("Registry", 450, 176, 20, 700, ink, anchor="middle")
    doc.text("hash · model ID", 450, 202, 15, 600, pal["ink2"], anchor="middle")
    for x_from, x_to in [(534, 568), (746, 780)]:
        doc.add(f'<path d="M{x_from} 182H{x_to}" stroke="{acc}" stroke-width="2.4"/><path d="M{x_to - 8} 175l9 7-9 7" fill="none" '
                f'stroke="{acc}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>')
    doc.add(f'<rect x="572" y="138" width="174" height="88" rx="16" fill="{pal["panel"]}" stroke="{pal["border"]}" stroke-width="1.6"/>')
    doc.text("Independent", 659, 176, 19, 700, ink, anchor="middle")
    doc.text("review", 659, 202, 19, 700, ink, anchor="middle")
    doc.add(f'<rect x="784" y="156" width="144" height="52" rx="26" fill="{pal["panel"]}" stroke="{pal["green"]}" stroke-width="2"/>')
    doc.add(check_mark(808, 182, 15, pal["green"], 2.8))
    doc.text("Design", 826, 188, 18, 700, ink)
    return doc.save(f"projects/multi-agent-research-{mode}.svg")


# ---------------------------------------------------------------------------
# Footer skyline
# ---------------------------------------------------------------------------
def footer(mode):
    pal = PALETTES[mode]
    doc = Doc(1000, 214, "The Development Lab: Seoul skyline footer")
    ground = 142
    light = mode == "light"
    far = "#DCE7F6" if light else "#16243E"
    mid = "#BCD2EE" if light else "#1D2F50"
    near = "#93B5E3" if light else "#284270"
    seed = [7]

    def rnd():
        seed[0] = (seed[0] * 1103515245 + 12345) % 2147483648
        return seed[0] / 2147483648

    doc.add(f'<path d="M600 {ground}C660 {ground - 30} 712 {ground - 62} 770 {ground - 66}C836 {ground - 62} 900 {ground - 30} 960 {ground - 10}L960 {ground}Z" fill="{far}"/>')
    tx, top = 770, ground - 66
    doc.add(
        f'<path d="M{tx - 3.5} {top + 2}L{tx - 2} {top - 50}H{tx + 2}L{tx + 3.5} {top + 2}Z" fill="{mid}"/>'
        f'<rect x="{tx - 9}" y="{top - 64}" width="18" height="15" rx="6" fill="{mid}"/>'
        f'<path d="M{tx} {top - 64}V{top - 88}" stroke="{mid}" stroke-width="2.2" stroke-linecap="round"/>'
        f'<circle cx="{tx}" cy="{top - 90}" r="3" fill="{pal["glow"]}" stroke="{pal["accent"]}" stroke-width="1.3"/>'
    )
    x = 24
    while x < 720:
        w = 14 + rnd() * 22
        h = 34 + rnd() * 70
        if 600 < x < 720:
            h *= 0.55
        doc.add(f'<rect x="{fmt(x)}" y="{fmt(ground - h)}" width="{fmt(w)}" height="{fmt(h)}" fill="{far}"/>')
        x += w + 4 + rnd() * 10
    x = 10
    while x < 990:
        w = 16 + rnd() * 26
        h = 22 + rnd() * 46
        if 700 < x < 840:
            h *= 0.5
        doc.add(f'<rect x="{fmt(x)}" y="{fmt(ground - h)}" width="{fmt(w)}" height="{fmt(h)}" fill="{mid}"/>')
        x += w + 6 + rnd() * 18
    x = 36
    while x < 970:
        w = 18 + rnd() * 20
        h = 14 + rnd() * 30
        doc.add(f'<rect x="{fmt(x)}" y="{fmt(ground - h)}" width="{fmt(w)}" height="{fmt(h)}" fill="{near}" fill-opacity="{0.55 if light else 0.9}"/>')
        for wy in range(int(ground - h + 6), int(ground - 4), 7):
            for wx in range(int(x + 4), int(x + w - 4), 6):
                if rnd() > 0.55:
                    doc.add(f'<rect x="{wx}" y="{wy}" width="2.4" height="2.4" fill="{pal["glow"] if not light else "#FFFFFF"}" fill-opacity="{0.9 if light else 0.55}"/>')
        x += w + 26 + rnd() * 40
    water = doc.linear([(0, pal["accent2"], 0.28 if light else 0.22), (1, pal["accent2"], 0)])
    doc.add(f'<rect x="0" y="{ground}" width="1000" height="40" fill="{water}"/>')
    doc.add(f'<path d="M0 {ground}H1000" stroke="{pal["accent"]}" stroke-width="1.5" stroke-opacity="0.8"/>')
    piers = "".join(f"M{px} {ground + 7}v9" for px in range(70, 600, 52))
    doc.add(f'<path d="M48 {ground + 7}H612" stroke="{pal["ink3"]}" stroke-width="1.6" stroke-opacity="0.55"/>'
            f'<path d="{piers}" stroke="{pal["ink3"]}" stroke-width="2.2" stroke-opacity="0.4"/>')
    for k, (a, b, yy) in enumerate([(120, 520, ground + 24), (560, 900, ground + 28), (220, 700, ground + 34)]):
        doc.add(f'<path d="M{a} {yy}H{b}" stroke="{pal["accent2"] if light else pal["accent"]}" stroke-width="1.1" '
                f'stroke-opacity="{0.55 - k * 0.12}" stroke-dasharray="{18 + 6 * k} {10 + 4 * k}"/>')
    doc.rich([("The Development ", 700, pal["ink"]), ("Lab", 700, pal["accent"])], 500, 200, 15, anchor="middle")
    return doc.save(f"banner/footer-{mode}.svg")


# ---------------------------------------------------------------------------
def main():
    written = []
    simple = json.loads((DATA / "simple_icons.json").read_text(encoding="utf-8"))
    glyphs = custom_glyphs()
    figures_data = json.loads((DATA / "figures.json").read_text(encoding="utf-8"))
    for mode in MODES:
        for slug, num, kicker, main_word, accent in SECTIONS:
            written.append(section_header(slug, num, kicker, main_word, accent, mode))
        written.append(divider(mode))
        written.append(masthead(mode))
        for slug, title, icon in EXPERTISE:
            written.append(icon_tile("expertise", slug, title, icon, mode))
        for slug, title, icon in METHOD:
            written.append(icon_tile("method", slug, title, icon, mode))
        for project, figures in figures_data.items():
            for figure in figures:
                written.append(figure_tile(project, figure["slug"], figure["value"], figure["label"], mode))
        written.append(thumb_lab(mode))
        written.append(thumb_verification(mode))
        written.append(thumb_agents(mode))
        written.append(footer(mode))
    for slug, (name, source, key) in TECH.items():
        written.append(tech_tile(slug, name, source, key, simple, glyphs))
    total = sum(p.stat().st_size for p in written)
    print(f"wrote {len(written)} files, {total / 1024:.0f} KiB")


if __name__ == "__main__":
    main()
