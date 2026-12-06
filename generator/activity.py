#!/usr/bin/env python3
"""Build self-hosted GitHub profile activity cards from GitHub's public API."""
from collections import Counter
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from urllib.request import Request, urlopen
import html
import json
import os

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets"
USER = "Azzaalmousli"
BG, PANEL, EDGE = "#231952", "#2a2470", "#b99ae0"
PINK, PALE, MUTED = "#ffb3e6", "#fff4ff", "#d9c2f3"


def api(path):
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "Azzaalmousli-profile"}
    token = os.getenv("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = Request(f"https://api.github.com{path}", headers=headers)
    with urlopen(req, timeout=20) as response:
        return json.load(response)


def esc(value):
    return html.escape(str(value), quote=True)


def start(width, height, title):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" '
            'font-family="Segoe UI,Arial,sans-serif">'
            f'<rect width="{width}" height="{height}" rx="14" fill="{BG}"/>'
            f'<rect x="2" y="2" width="{width-4}" height="{height-4}" rx="12" fill="none" stroke="{EDGE}" stroke-width="3"/>'
            f'<text x="22" y="32" fill="{PINK}" font-size="17" font-weight="700">{esc(title)}</text>')


def text(x, y, value, size=13, color=PALE, weight=400):
    return f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" font-weight="{weight}">{esc(value)}</text>'


def write(name, svg):
    (OUT / name).write_text(svg + "</svg>\n", encoding="utf-8")


LANG_COLORS = {"Jupyter Notebook": "#f37726", "Python": "#4b8bbe", "Java": "#e8963a", "HTML": "#e34c26", "JavaScript": "#f1e05a", "TypeScript": "#3b8eea",
               "CSS": "#a371f7", "C++": "#f34b7d", "C": "#8a94a6", "Shell": "#89e051", "SQL": "#e38c00", "PLpgSQL": "#336790"}
FALLBACK = ["#ff8fd8", "#4cc9f0", "#f2c94c", "#8fffc0", "#c9a7ff"]
GRAD = ('<defs><linearGradient id="ar" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ff8fd8" stop-opacity=".55"/><stop offset="1" stop-color="#4cc9f0" stop-opacity=".04"/></linearGradient>'
        '<linearGradient id="ln" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#4cc9f0"/><stop offset=".5" stop-color="#ff8fd8"/><stop offset="1" stop-color="#f2c94c"/></linearGradient></defs>')


def render_stats(repos, followers, forks, owned):
    svg = start(495, 178, "GitHub profile") + GRAD
    tiles = ((repos, "Public repos", "#ff8fd8"), (followers, "Followers", "#4cc9f0"), (forks, "Repo forks", "#f2c94c"))
    for i, (value, label, col) in enumerate(tiles):
        x = 22 + i * 152
        svg += f'<rect x="{x}" y="50" width="140" height="72" rx="12" fill="{PANEL}" stroke="{col}" stroke-width="2"/><rect x="{x}" y="50" width="7" height="72" rx="3" fill="{col}"/>'
        svg += text(x + 22, 92, value, 30, col, 700) + text(x + 22, 111, label, 12, MUTED)
    svg += f'<path d="M22 138H473" stroke="{EDGE}" stroke-opacity=".45"/>'
    svg += text(26, 160, f"{owned} original repositories counted · live from GitHub", 12, MUTED)
    return svg


def render_languages(ranked):
    """ranked: [(name, share 0..1)] largest first."""
    svg = start(495, 178, "Languages across public repos") + GRAD
    cols = [LANG_COLORS.get(n, FALLBACK[i % len(FALLBACK)]) for i, (n, _) in enumerate(ranked)]
    x = 22.0
    svg += '<clipPath id="lb"><rect x="22" y="46" width="451" height="10" rx="5"/></clipPath><g clip-path="url(#lb)">'
    for (n, r), c in zip(ranked, cols):
        w = 451 * r
        svg += f'<rect x="{x:.1f}" y="46" width="{max(w, 2):.1f}" height="10" fill="{c}"/>'; x += w
    svg += '</g>'
    for i, ((n, r), c) in enumerate(zip(ranked, cols)):
        y = 78 + i * 20
        svg += f'<circle cx="30" cy="{y-4}" r="5" fill="{c}"/>' + text(44, y, n, 12, PALE, 600)
        svg += f'<rect x="170" y="{y-9}" width="240" height="9" rx="4.5" fill="#3b2d78"/><rect x="170" y="{y-9}" width="{max(240*r, 4):.1f}" height="9" rx="4.5" fill="{c}"/>'
        svg += text(424, y, f"{r*100:.0f}%", 12, c, 700)
    return svg


def render_activity(series, start_day, today):
    svg = start(980, 190, "Public GitHub activity · last 30 days") + GRAD
    for gy in (151, 112, 73):
        svg += f'<path d="M38 {gy}H944" stroke="{EDGE}" stroke-opacity=".2"/>'
    maxval = max(series, default=0) or 1
    pts = [(40 + i * (900 / 29), 150 - v / maxval * 84, v) for i, v in enumerate(series)]
    area = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y, _ in pts) + " L940 151 L40 151 Z"
    line = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y, _ in pts)
    svg += f'<path d="{area}" fill="url(#ar)"/><path d="{line}" fill="none" stroke="url(#ln)" stroke-width="3.5" stroke-linejoin="round" stroke-linecap="round"/>'
    top = max(range(len(pts)), key=lambda i: pts[i][2]) if maxval > 0 and any(series) else None
    for i, (x, y, v) in enumerate(pts):
        if v:
            c = "#f2c94c" if i == top else "#ff8fd8"
            svg += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{6 if i == top else 4.5}" fill="{c}" stroke="#231952" stroke-width="2"/>'
    if top is not None:
        x, y, v = pts[top]
        svg += text(min(max(x - 20, 40), 880), max(y - 12, 46), f"{v} events", 12, "#f2c94c", 700)
    svg += text(40, 177, start_day.strftime("%b %d"), 11, MUTED) + text(888, 177, today.strftime("%b %d"), 11, MUTED)
    svg += text(500, 177, f"{sum(series)} public events in 30 days", 11, "#4cc9f0", 600)
    return svg


def main():
    OUT.mkdir(exist_ok=True)
    try:
        user = api(f"/users/{USER}")
        repos = api(f"/users/{USER}/repos?per_page=100&sort=updated")
        events = api(f"/users/{USER}/events/public?per_page=100")
    except Exception as err:
        # never overwrite good cards with placeholders: keep whatever is already published
        print(f"GitHub API unavailable ({err}); keeping the existing cards")
        return

    owned = [r for r in repos if not r.get("fork")]
    forks = sum(r.get("forks_count", 0) for r in owned)
    write("github-stats.svg", render_stats(user.get("public_repos", 0), user.get("followers", 0), forks, len(owned)))

    langs = Counter()
    for repo in owned:
        try:
            langs.update(api(repo["languages_url"].replace("https://api.github.com", "")))
        except Exception as err:
            print(f"Skipping languages for {repo.get('name')}: {err}")
    total = sum(langs.values())
    ranked = [(n, c / total) for n, c in langs.most_common(5)] if total else []
    if ranked:
        write("github-languages.svg", render_languages(ranked))
    else:
        print("No language data returned; keeping the existing languages card")

    today = date.today()
    start_day = today - timedelta(days=29)
    counts = Counter()
    for event in events:
        try:
            day = datetime.fromisoformat(event.get("created_at", "").replace("Z", "+00:00")).date()
            if day >= start_day: counts[day] += 1
        except ValueError:
            pass
    write("github-activity.svg", render_activity([counts[start_day + timedelta(days=i)] for i in range(30)], start_day, today))
    print("Updated GitHub stats, languages, and public activity SVGs")


if __name__ == "__main__":
    main()
