"""Design tokens and SVG primitives for The Development Lab profile.

Every graphic in ``assets/`` is generated from this module so that colour,
type and spacing stay consistent. Text is shaped with HarfBuzz and written as
outlined glyphs (``<defs>`` + ``<use>``), because SVG files shown through an
``<img>`` tag cannot load web fonts. The result looks the same on Windows,
macOS, Linux, iOS and Android.
"""
from __future__ import annotations

import html
from pathlib import Path

import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
FONT_PATH = ROOT / "scripts" / "fonts" / "PlusJakartaSans[wght].ttf"

# ---------------------------------------------------------------------------
# Colour tokens. Light values are sampled from the approved hero banner
# (navy title, "Lab" blue, sky gradient, ivory horizon, park greens).
# ---------------------------------------------------------------------------
PALETTES = {
    "light": {
        "ink": "#1B2A4B",        # banner title navy
        "ink2": "#43557A",
        "ink3": "#5A6984",        # 5.5:1 on white
        "accent": "#4F80C2",     # banner "Lab" blue
        "accent2": "#8DB4E6",    # upper sky
        "sky": "#DCE8F8",        # pale sky
        "sky2": "#EEF4FC",
        "ivory": "#F7F1E7",      # horizon ivory
        "green": "#5B8A6B",      # park green
        "sand": "#A67A3D",       # warm stone, 3.8:1 on white
        "panel": "#FFFFFF",
        "panel_top": "#EEF4FC",
        "panel_bottom": "#F9F5EE",
        "border": "#D7E2F0",
        "grid": "#E3EBF6",
        "rule": "#C9D7EA",
        "glow": "#FFF6DC",
        "chip": "#3A69A8",       # filled status chip, 5.6:1 with white text
        "on_accent": "#FFFFFF",
    },
    "dark": {
        "ink": "#E6EDF7",
        "ink2": "#B2C0D5",
        "ink3": "#8392AA",
        "accent": "#7FAAE3",
        "accent2": "#4F80C2",
        "sky": "#1B2B48",
        "sky2": "#132036",
        "ivory": "#EFE7D8",
        "green": "#86B596",
        "sand": "#D8AE6C",
        "panel": "#0F1A2D",
        "panel_top": "#15233D",
        "panel_bottom": "#0E1728",
        "border": "#25365A",
        "grid": "#1A2945",
        "rule": "#34496F",
        "glow": "#FFF1C9",
        "chip": "#7FAAE3",
        "on_accent": "#0E1728",
    },
}

# Tech Stack tiles use one variant that reads on both GitHub themes.
TILE = {
    "top": "#22385F",
    "bottom": "#172744",
    "border": "#34507F",
    "logo": "#F3EEE4",           # ivory
    "accent": "#9CC0EC",         # sky
}

MODES = ("light", "dark")


def fmt(value: float, digits: int = 2) -> str:
    """Compact number formatting for SVG attributes."""
    text = f"{value:.{digits}f}".rstrip("0").rstrip(".")
    return "0" if text in ("-0", "") else text


def esc(text: str) -> str:
    return html.escape(text, quote=True)


class TypeEngine:
    """Shapes text with HarfBuzz and returns outlined glyph paths."""

    def __init__(self, path: Path = FONT_PATH) -> None:
        self.face = hb.Face(hb.Blob.from_file_path(str(path)))
        self.upem = self.face.upem
        self._fonts: dict[int, hb.Font] = {}
        self._outlines: dict[tuple[int, int], str] = {}

    def font(self, weight: int) -> hb.Font:
        font = self._fonts.get(weight)
        if font is None:
            font = hb.Font(self.face)
            font.set_variations({"wght": float(weight)})
            self._fonts[weight] = font
        return font

    def shape(self, text: str, weight: int, features: dict | None = None):
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        feats = {"kern": True, "liga": True}
        if features:
            feats.update(features)
        hb.shape(self.font(weight), buf, feats)
        return [
            (info.codepoint, pos.x_advance, pos.x_offset, pos.y_offset)
            for info, pos in zip(buf.glyph_infos, buf.glyph_positions)
        ]

    def outline(self, weight: int, gid: int) -> str:
        key = (weight, gid)
        if key not in self._outlines:
            pen = SVGPathPen(None, ntos=lambda v: str(round(v)))
            self.font(weight).draw_glyph_with_pen(gid, pen)
            self._outlines[key] = pen.getCommands()
        return self._outlines[key]

    def measure(self, text: str, size: float, weight: int = 400,
                tracking: float = 0.0, features: dict | None = None) -> float:
        glyphs = self.shape(text, weight, features)
        advance = sum(g[1] for g in glyphs)
        advance += tracking * self.upem * max(len(glyphs) - 1, 0)
        return advance * size / self.upem

    def wrap(self, text: str, size: float, weight: int, width: float) -> list[str]:
        lines: list[str] = []
        current = ""
        for word in text.split():
            trial = f"{current} {word}".strip()
            if current and self.measure(trial, size, weight) > width:
                lines.append(current)
                current = word
            else:
                current = trial
        if current:
            lines.append(current)
        return lines


ENGINE = TypeEngine()


class Doc:
    """Minimal SVG document builder with outlined text."""

    def __init__(self, width: float, height: float, title: str, desc: str = "") -> None:
        self.width = width
        self.height = height
        self.title = title
        self.desc = desc
        self.defs: list[str] = []
        self.body: list[str] = []
        self.styles: list[str] = []
        self._glyphs: dict[tuple[int, int], str] = {}
        self._ids = 0

    # -- bookkeeping -------------------------------------------------------
    def uid(self, prefix: str) -> str:
        self._ids += 1
        return f"{prefix}{self._ids}"

    def add(self, *parts: str) -> None:
        self.body.extend(parts)

    def linear(self, stops: list[tuple[float, str, float]], x1=0, y1=0, x2=0, y2=1) -> str:
        gid = self.uid("lg")
        stop_xml = "".join(
            f'<stop offset="{fmt(o, 3)}" stop-color="{c}"'
            + (f' stop-opacity="{fmt(a, 3)}"' if a != 1 else "")
            + "/>"
            for o, c, a in stops
        )
        self.defs.append(
            f'<linearGradient id="{gid}" x1="{fmt(x1)}" y1="{fmt(y1)}" x2="{fmt(x2)}" y2="{fmt(y2)}">{stop_xml}</linearGradient>'
        )
        return f"url(#{gid})"

    def radial(self, stops: list[tuple[float, str, float]], cx=0.5, cy=0.5, r=0.5) -> str:
        gid = self.uid("rg")
        stop_xml = "".join(
            f'<stop offset="{fmt(o, 3)}" stop-color="{c}" stop-opacity="{fmt(a, 3)}"/>'
            for o, c, a in stops
        )
        self.defs.append(
            f'<radialGradient id="{gid}" cx="{fmt(cx)}" cy="{fmt(cy)}" r="{fmt(r)}">{stop_xml}</radialGradient>'
        )
        return f"url(#{gid})"

    def clip_rect(self, x, y, w, h, rx=0) -> str:
        cid = self.uid("cp")
        self.defs.append(
            f'<clipPath id="{cid}"><rect x="{fmt(x)}" y="{fmt(y)}" width="{fmt(w)}" height="{fmt(h)}" rx="{fmt(rx)}"/></clipPath>'
        )
        return f"url(#{cid})"

    def _glyph(self, weight: int, gid: int) -> str | None:
        key = (weight, gid)
        if key not in self._glyphs:
            outline = ENGINE.outline(weight, gid)
            if not outline:
                self._glyphs[key] = ""
            else:
                ref = f"g{weight}-{gid}"
                self._glyphs[key] = ref
                self.defs.append(f'<path id="{ref}" d="{outline}"/>')
        return self._glyphs[key] or None

    # -- text --------------------------------------------------------------
    def text(self, text: str, x: float, y: float, size: float, weight: int = 400,
             fill: str = "#000", anchor: str = "start", tracking: float = 0.0,
             opacity: float | None = None, features: dict | None = None) -> float:
        """Place outlined text with its baseline at ``y``. Returns the width."""
        if not text:
            return 0.0
        feats = dict(features or {})
        if tracking:
            feats.setdefault("liga", False)
        glyphs = ENGINE.shape(text, weight, feats)
        upem = ENGINE.upem
        track = tracking * upem
        total = sum(g[1] for g in glyphs) + track * max(len(glyphs) - 1, 0)
        scale = size / upem
        width = total * scale
        if anchor == "middle":
            x -= width / 2
        elif anchor == "end":
            x -= width
        uses = []
        pen = 0.0
        for gid, adv, x_off, y_off in glyphs:
            ref = self._glyph(weight, gid)
            if ref:
                y_attr = f' y="{fmt(y_off, 1)}"' if y_off else ""
                uses.append(f'<use href="#{ref}" x="{fmt(pen + x_off, 1)}"{y_attr}/>')
            pen += adv + track
        attrs = f'transform="translate({fmt(x)} {fmt(y)}) scale({fmt(scale, 5)} {fmt(-scale, 5)})" fill="{fill}"'
        if opacity is not None:
            attrs += f' fill-opacity="{fmt(opacity)}"'
        self.body.append(f"<g {attrs}>{''.join(uses)}</g>")
        return width

    def rich(self, runs: list[tuple[str, int, str]], x: float, y: float, size: float,
             tracking: float = 0.0, anchor: str = "start") -> float:
        """Place several styled runs on one baseline: [(text, weight, fill), ...]."""
        widths = [ENGINE.measure(t, size, w, tracking) for t, w, _ in runs]
        total = sum(widths)
        if anchor == "middle":
            x -= total / 2
        elif anchor == "end":
            x -= total
        cursor = x
        for (text, weight, fill), width in zip(runs, widths):
            self.text(text, cursor, y, size, weight, fill, tracking=tracking)
            cursor += width
        return total

    def paragraph(self, text: str, x: float, y: float, size: float, weight: int,
                  fill: str, width: float, leading: float = 1.45, max_lines: int = 0) -> float:
        lines = ENGINE.wrap(text, size, weight, width)
        if max_lines:
            lines = lines[:max_lines]
        for i, line in enumerate(lines):
            self.text(line, x, y + i * size * leading, size, weight, fill)
        return len(lines) * size * leading

    # -- output ------------------------------------------------------------
    def render(self) -> str:
        head = (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{fmt(self.width)}" height="{fmt(self.height)}" '
            f'viewBox="0 0 {fmt(self.width)} {fmt(self.height)}" role="img" aria-labelledby="title">'
            f'<title id="title">{esc(self.title)}</title>'
        )
        if self.desc:
            head += f"<desc>{esc(self.desc)}</desc>"
        style = f"<style>{''.join(self.styles)}</style>" if self.styles else ""
        defs = f"<defs>{''.join(self.defs)}</defs>" if self.defs else ""
        return head + style + defs + "".join(self.body) + "</svg>\n"

    def save(self, relative: str) -> Path:
        path = ASSETS / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(self.render(), encoding="utf-8", newline="\n")
        return path


# ---------------------------------------------------------------------------
# Shared drawing helpers
# ---------------------------------------------------------------------------
def check_mark(cx: float, cy: float, size: float, color: str, stroke: float = 2.0) -> str:
    s = size / 2
    return (
        f'<path d="M{fmt(cx - s * 0.62)} {fmt(cy + s * 0.02)}L{fmt(cx - s * 0.16)} {fmt(cy + s * 0.48)}'
        f'L{fmt(cx + s * 0.66)} {fmt(cy - s * 0.46)}" fill="none" stroke="{color}" '
        f'stroke-width="{fmt(stroke)}" stroke-linecap="round" stroke-linejoin="round"/>'
    )


def chip(doc: Doc, x: float, y: float, label: str, pal: dict, filled: bool, anchor: str = "start",
         size: float = 11.0) -> float:
    """Status pill. Filled = actual data/output, outlined = illustration."""
    tracking = 0.16
    text_w = ENGINE.measure(label, size, 700, tracking)
    pad = size * 0.95
    w = text_w + pad * 2
    h = size * 2.2
    if anchor == "end":
        x -= w
    if filled:
        doc.add(f'<rect x="{fmt(x)}" y="{fmt(y)}" width="{fmt(w)}" height="{fmt(h)}" rx="{fmt(h / 2)}" fill="{pal["chip"]}"/>')
        color = pal["on_accent"]
    else:
        doc.add(
            f'<rect x="{fmt(x + 0.6)}" y="{fmt(y + 0.6)}" width="{fmt(w - 1.2)}" height="{fmt(h - 1.2)}" rx="{fmt(h / 2)}" '
            f'fill="none" stroke="{pal["ink3"]}" stroke-width="1.2"/>'
        )
        color = pal["ink2"]
    doc.text(label, x + pad, y + h / 2 + size * 0.36, size, 700, color, tracking=tracking)
    return w
