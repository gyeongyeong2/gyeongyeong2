"""Render the GitHub activity skyline from real contribution data.

    python scripts/update_activity.py                # fetch, save snapshot, render
    python scripts/update_activity.py --offline      # re-render from the saved snapshot

Data source, in order of preference:
  1. GitHub GraphQL API (needs GITHUB_TOKEN or GH_TOKEN; the Actions token works)
  2. The public contribution calendar that the profile page itself renders

Each building is one week. Building height and the number of lit windows follow
that week's contribution count; an empty week is drawn as an unbuilt lot.
Nothing is estimated or filled in: weeks with no public contributions stay empty.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import re
import urllib.request
from collections import OrderedDict
from datetime import date, datetime, timedelta, timezone

from brand import ASSETS, MODES, PALETTES, Doc, chip, fmt

LOGIN = os.environ.get("PROFILE_LOGIN", "gyeongyeong2")
SNAPSHOT = ASSETS / "activity" / "contributions.json"

QUERY = """
query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount } }
      }
    }
  }
}
"""


def _request(url: str, data: bytes | None = None, headers: dict | None = None) -> bytes:
    req = urllib.request.Request(url, data=data, headers={"User-Agent": "profile-activity-skyline", **(headers or {})})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return resp.read()


def fetch_graphql(token: str) -> dict:
    body = json.dumps({"query": QUERY, "variables": {"login": LOGIN}}).encode()
    raw = _request("https://api.github.com/graphql", body,
                   {"Authorization": f"bearer {token}", "Content-Type": "application/json"})
    payload = json.loads(raw)
    if payload.get("errors"):
        raise RuntimeError(payload["errors"])
    cal = payload["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    days = [{"date": d["date"], "count": d["contributionCount"]} for w in cal["weeks"] for d in w["contributionDays"]]
    return {"source": "GitHub GraphQL API (contributionCalendar)", "total": cal["totalContributions"], "days": days}


def fetch_public_calendar() -> dict:
    html = _request(f"https://github.com/users/{LOGIN}/contributions").decode("utf-8")
    cells = re.findall(r'<td[^>]*data-date="(\d{4}-\d{2}-\d{2})"[^>]*id="([^"]+)"', html)
    tips = dict(re.findall(r'<tool-tip[^>]*for="([^"]+)"[^>]*>([^<]+)</tool-tip>', html))
    days = []
    for day, cell_id in cells:
        match = re.match(r"([\d,]+) contributions?", tips.get(cell_id, ""))
        days.append({"date": day, "count": int(match.group(1).replace(",", "")) if match else 0})
    days.sort(key=lambda d: d["date"])
    return {"source": "GitHub public contribution calendar", "total": sum(d["count"] for d in days), "days": days}


def fetch() -> dict:
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    data = None
    if token:
        try:
            data = fetch_graphql(token)
        except Exception as exc:  # noqa: BLE001 - fall back rather than fail the daily job
            print(f"GraphQL request failed ({exc}); using the public calendar instead")
    if data is None:
        data = fetch_public_calendar()
    data["login"] = LOGIN
    data["fetched_at"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    return data


def stats(days: list[dict]) -> dict:
    counts = [d["count"] for d in days]
    longest = run = 0
    for c in counts:
        run = run + 1 if c > 0 else 0
        longest = max(longest, run)
    current = 0
    tail = counts[:-1] if counts and counts[-1] == 0 else counts   # today may still be in progress
    for c in reversed(tail):
        if c == 0:
            break
        current += 1
    weeks = OrderedDict()
    for d in days:
        day = date.fromisoformat(d["date"])
        start = day - timedelta(days=(day.weekday() + 1) % 7)      # weeks start on Sunday, as on GitHub
        weeks.setdefault(start, 0)
        weeks[start] += d["count"]
    busiest = max(weeks.items(), key=lambda kv: kv[1]) if weeks else (None, 0)
    return {
        "total": sum(counts),
        "active": sum(1 for c in counts if c > 0),
        "longest": longest,
        "current": current,
        "weeks": weeks,
        "busiest": busiest,
        "active_weeks": sum(1 for v in weeks.values() if v > 0),
    }


def render(data: dict, mode: str) -> str:
    pal = PALETTES[mode]
    st = stats(data["days"])
    weeks = list(st["weeks"].items())[-53:]
    updated = data["fetched_at"][:10]
    doc = Doc(1000, 380, f"GitHub activity skyline for {data['login']}: {st['total']} public contributions in the last "
                         f"12 months, {st['active']} active days, longest streak {st['longest']} days. Updated {updated}.")
    doc.styles.append(
        "@keyframes beacon{0%,100%{opacity:.25}50%{opacity:1}}"
        ".beacon{animation:beacon 2.6s ease-in-out infinite}"
        "@media (prefers-reduced-motion:reduce){.beacon{animation:none}}"
    )
    doc.add(f'<rect x="0.75" y="0.75" width="998.5" height="378.5" rx="18" fill="{pal["panel"]}" '
            f'stroke="{pal["border"]}" stroke-width="1.5"/>')
    chip(doc, 32, 28, "LIVE DATA · PUBLIC CONTRIBUTIONS", pal, True, size=10.5)
    doc.rich([(f"{st['total']:,}", 700, pal["ink"]), (" contributions in the last year", 600, pal["ink2"])], 32, 92, 24)
    doc.text("Each building is one week. Height and lit windows follow that week's contributions; "
             "empty weeks stay unbuilt lots.", 32, 117, 12.5, 500, pal["ink3"])
    busiest_start, busiest_total = st["busiest"]
    figures = [
        (str(st["active"]), "active days"),
        (f"{st['longest']} d", "longest streak"),
        (str(busiest_total), "busiest week"),
        (str(st["active_weeks"]), "active weeks"),
    ]
    fx = 968
    for value, label in reversed(figures):
        w = max(doc_measure(value, 22, 700), doc_measure(label, 11, 600, 0.1))
        doc.text(value, fx, 60, 22, 700, pal["ink"], anchor="end")
        doc.text(label.upper(), fx, 80, 10, 600, pal["ink3"], anchor="end", tracking=0.12)
        fx -= w + 30

    ground, top_room = 300, 150
    x0, x1 = 32, 930
    slot = (x1 - x0) / max(len(weeks), 1)
    bw = slot * 0.7
    max_week = max((v for _, v in weeks), default=0) or 1
    per_window = max(1, math.ceil(max_week / 24))
    body = doc.linear([(0, pal["accent"], 1), (1, pal["accent2"], 0.85 if mode == "light" else 0.7)])
    body = body.replace("url(#", "").rstrip(")")
    doc.defs[-1] = doc.defs[-1].replace('<linearGradient ', f'<linearGradient gradientUnits="userSpaceOnUse" ', 1)         .replace('x1="0" y1="0" x2="0" y2="1"', f'x1="0" y1="{ground - top_room}" x2="0" y2="{ground}"')
    lots, blocks, roofs, lights, mirror = [], [], [], [], []
    for i, (start, total) in enumerate(weeks):
        bx = x0 + i * slot + (slot - bw) / 2
        if total == 0:
            lots.append(f"M{fmt(bx)} {ground - 5}h{fmt(bw)}v5h{fmt(-bw)}z")
            continue
        h = 14 + (top_room - 14) * (total / max_week)
        blocks.append(f"M{fmt(bx)} {fmt(ground - h)}h{fmt(bw)}v{fmt(h)}h{fmt(-bw)}z")
        roofs.append(f"M{fmt(bx)} {fmt(ground - h)}h{fmt(bw)}")
        mirror.append(f"M{fmt(bx)} {ground + 2}h{fmt(bw)}v{fmt(min(h, 44) * 0.6)}h{fmt(-bw)}z")
        windows = math.ceil(total / per_window)
        rows = math.ceil(windows / 2)
        pitch = min(9.0, (h - 8) / max(rows, 1))
        size = min(3.0, pitch * 0.55)
        for n in range(windows):
            r, c = divmod(n, 2)
            wx = bx + bw * (0.3 if c == 0 else 0.7) - size / 2
            wy = ground - 5 - (r + 1) * pitch
            lights.append(f"M{fmt(wx, 1)} {fmt(wy, 1)}h{fmt(size, 1)}v{fmt(size, 1)}h{fmt(-size, 1)}z")
    if mirror:
        doc.add(f'<path d="{"".join(mirror)}" fill="{pal["accent2"]}" fill-opacity="0.14"/>')
    if lots:
        doc.add(f'<path d="{"".join(lots)}" fill="none" stroke="{pal["rule"]}" stroke-width="1" stroke-dasharray="2 2"/>')
    if blocks:
        doc.add(f'<path d="{"".join(blocks)}" fill="url(#{body})"/>')
        doc.add(f'<path d="{"".join(roofs)}" stroke="{pal["ink"]}" stroke-opacity="0.35" stroke-width="1.6"/>')
        doc.add(f'<path d="{"".join(lights)}" fill="{pal["glow"]}" fill-opacity="0.95"/>')
    doc.add(f'<path d="M{x0 - 8} {ground}H968" stroke="{pal["ink2"]}" stroke-width="1.4" stroke-opacity="0.6"/>')
    # Namsan tower marks "today"
    tx = 952
    doc.add(
        f'<path d="M{tx - 3} {ground}L{tx - 1.6} {ground - 92}H{tx + 1.6}L{tx + 3} {ground}Z" fill="{pal["ink3"]}"/>'
        f'<rect x="{tx - 8}" y="{ground - 106}" width="16" height="14" rx="5" fill="{pal["ink3"]}"/>'
        f'<path d="M{tx} {ground - 106}V{ground - 126}" stroke="{pal["ink3"]}" stroke-width="2" stroke-linecap="round"/>'
        f'<circle class="beacon" cx="{tx}" cy="{ground - 128}" r="3.6" fill="{pal["sand"]}"/>'
    )
    doc.text("today", tx, ground + 18, 10, 600, pal["ink3"], anchor="middle")
    seen = set()
    for i, (start, _) in enumerate(weeks):
        month_day = start + timedelta(days=6)
        key = (month_day.year, month_day.month)
        if key in seen or i == 0:
            seen.add(key)
            continue
        seen.add(key)
        mx = x0 + i * slot + slot / 2
        label = str(month_day.year) if month_day.month == 1 else month_day.strftime("%b")
        doc.text(label, mx, ground + 34, 10.5, 700 if month_day.month == 1 else 500,
                 pal["ink2"] if month_day.month == 1 else pal["ink3"], anchor="middle")
    legend = f"1 window = {per_window} contribution{'s' if per_window > 1 else ''}"
    doc.text(f"{legend} · last 12 months · source: {data['source']} · updated {updated} (UTC) · refreshed daily by GitHub Actions",
             32, 364, 10.5, 500, pal["ink3"])
    return doc.render()


def doc_measure(text, size, weight, tracking=0.0):
    from brand import ENGINE
    return ENGINE.measure(text, size, weight, tracking)


def output(mode: str):
    return ASSETS / "activity" / f"skyline-{mode}.svg"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--offline", action="store_true", help="re-render from the saved snapshot")
    args = parser.parse_args()
    previous = json.loads(SNAPSHOT.read_text(encoding="utf-8")) if SNAPSHOT.exists() else None
    if args.offline:
        data = previous
    else:
        data = fetch()
        if previous and all(output(m).exists() for m in MODES):
            # Render with the previous timestamp first: if nothing but the date would change, keep the files.
            probe = dict(data, fetched_at=previous.get("fetched_at", data["fetched_at"]))
            if all(render(probe, m) == output(m).read_text(encoding="utf-8") for m in MODES):
                print("activity unchanged; files kept")
                return
    for mode in MODES:
        output(mode).parent.mkdir(parents=True, exist_ok=True)
        output(mode).write_text(render(data, mode), encoding="utf-8", newline="\n")
    if not args.offline:
        SNAPSHOT.write_text(json.dumps(data, indent=1) + "\n", encoding="utf-8", newline="\n")
    s = stats(data["days"])
    print(f"{data['source']}: {s['total']} contributions, {s['active']} active days, "
          f"longest streak {s['longest']} ({data['days'][0]['date']} to {data['days'][-1]['date']})")


if __name__ == "__main__":
    main()
