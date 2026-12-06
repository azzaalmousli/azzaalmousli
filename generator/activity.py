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


def pending():
    write("github-stats.svg", start(495, 178, "GitHub profile") +
          text(22, 76, "Public repository stats are refreshing automatically.", 14) +
          text(22, 106, "This card updates from GitHub Actions.", 12, MUTED))
    write("github-languages.svg", start(495, 178, "Languages across public repos") +
          text(22, 76, "Language data is refreshing automatically.", 14) +
          text(22, 106, "This card updates from GitHub Actions.", 12, MUTED))
    write("github-activity.svg", start(980, 190, "Public GitHub activity · last 30 days") +
          text(22, 78, "Activity history is refreshing automatically.", 14) +
          text(22, 108, "This graph updates daily from GitHub's public events.", 12, MUTED))


def main():
    OUT.mkdir(exist_ok=True)
    try:
        user = api(f"/users/{USER}")
        repos = api(f"/users/{USER}/repos?per_page=100&sort=updated")
        events = api(f"/users/{USER}/events/public?per_page=100")
    except Exception as err:
        print(f"GitHub API unavailable ({err}); writing styled refresh cards")
        pending()
        return

    owned = [r for r in repos if not r.get("fork")]
    forks = sum(r.get("forks_count", 0) for r in owned)
    stats = start(495, 178, "GitHub profile")
    stats += text(26, 77, str(user.get("public_repos", 0)), 28, PALE, 700) + text(26, 101, "Public repos", 12, MUTED)
    stats += text(183, 77, str(user.get("followers", 0)), 28, PALE, 700) + text(183, 101, "Followers", 12, MUTED)
    stats += text(340, 77, str(forks), 28, PALE, 700) + text(340, 101, "Repo forks", 12, MUTED)
    stats += f'<path d="M22 127H473" stroke="{EDGE}" stroke-opacity=".55"/>'
    stats += text(26, 151, f"{len(owned)} non-fork repositories included in language totals", 12, MUTED)
    write("github-stats.svg", stats)

    langs = Counter()
    for repo in owned:
        try:
            langs.update(api(repo["languages_url"].replace("https://api.github.com", "")))
        except Exception as err:
            print(f"Skipping languages for {repo.get('name')}: {err}")
    total = sum(langs.values())
    ranked = langs.most_common(5)
    language_svg = start(495, 178, "Languages across public repos")
    if total and ranked:
        for i, (name, count) in enumerate(ranked):
            y = 65 + i * 21
            ratio = count / total
            language_svg += text(22, y + 3, name, 11, PALE)
            language_svg += f'<rect x="120" y="{y-8}" width="245" height="10" rx="5" fill="#3b2d78"/>'
            language_svg += f'<rect x="120" y="{y-8}" width="{245*ratio:.1f}" height="10" rx="5" fill="{PINK if i == 0 else EDGE}"/>'
            language_svg += text(380, y + 3, f"{ratio*100:.0f}%", 11, MUTED)
    else:
        language_svg += text(22, 82, "No language data available yet.", 14, MUTED)
    write("github-languages.svg", language_svg)

    today = date.today()
    start_day = today - timedelta(days=29)
    counts = Counter()
    for event in events:
        stamp = event.get("created_at", "")
        try:
            day = datetime.fromisoformat(stamp.replace("Z", "+00:00")).date()
            if day >= start_day:
                counts[day] += 1
        except ValueError:
            pass
    series = [counts[start_day + timedelta(days=i)] for i in range(30)]
    graph = start(980, 190, "Public GitHub activity · last 30 days")
    graph += f'<path d="M38 151H944M38 112H944M38 73H944" stroke="{EDGE}" stroke-opacity=".22"/>'
    maxval = max(series, default=0) or 1
    points = []
    for i, value in enumerate(series):
        x = 40 + i * (900 / 29)
        y = 150 - value / maxval * 84
        points.append((x, y))
    area = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in points) + " L940 151 L40 151 Z"
    line = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in points)
    graph += f'<path d="{area}" fill="{EDGE}" opacity=".18"/><path d="{line}" fill="none" stroke="{PINK}" stroke-width="3" stroke-linejoin="round" stroke-linecap="round"/>'
    graph += text(40, 175, start_day.strftime("%b %d"), 11, MUTED) + text(888, 175, today.strftime("%b %d"), 11, MUTED)
    write("github-activity.svg", graph)
    print("Updated GitHub stats, languages, and public activity SVGs")


if __name__ == "__main__":
    main()
