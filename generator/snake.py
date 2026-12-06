#!/usr/bin/env python3
"""A real-looking contribution snake: rounded body, head with eyes and a flicking tongue, eating the cells of YOUR contribution calendar.

    python generator/snake.py dist                # writes dist/github-contribution-grid-snake.svg and ...-dark.svg
    python generator/snake.py dist --mock         # random demo data (for previews only)

Data: GitHub GraphQL (needs GITHUB_TOKEN, which GitHub Actions provides), otherwise the public contributions page.
If the data cannot be fetched, nothing is written and the exit code is 1 (the workflow then keeps the snk snake).
Plain SMIL animation, no JavaScript.
"""
import json
import os
import random
import re
import sys
from pathlib import Path
from urllib.request import Request, urlopen

sys.path.insert(0, str(Path(__file__).resolve().parent))
from style_snake import DOTS, frame_art

USER = "Azzaalmousli"
PITCH, CELL = 16, 12
STEP = 0.11                  # seconds per cell
BODY_CELLS = 7               # snake length in cells (drawn as two circles per cell)
LEVELS = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2, "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}


def fetch_graphql(user, token):
    q = 'query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{weeks{contributionDays{weekday contributionLevel}}}}}}'
    req = Request("https://api.github.com/graphql", data=json.dumps({"query": q, "variables": {"u": user}}).encode(),
                  headers={"Authorization": f"bearer {token}", "Content-Type": "application/json", "User-Agent": "profile-snake"})
    with urlopen(req, timeout=30) as r:
        weeks = json.load(r)["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    grid = []
    for w in weeks:
        col = [None] * 7
        for d in w["contributionDays"]: col[d["weekday"]] = LEVELS.get(d["contributionLevel"], 0)
        grid.append(col)
    return grid


def fetch_html(user):
    req = Request(f"https://github.com/users/{user}/contributions", headers={"User-Agent": "profile-snake"})
    with urlopen(req, timeout=30) as r: page = r.read().decode("utf-8", "replace")
    cells = re.findall(r'<td[^>]*data-date="(\d{4}-\d\d-\d\d)"[^>]*data-level="(\d)"|<td[^>]*data-level="(\d)"[^>]*data-date="(\d{4}-\d\d-\d\d)"', page)
    from datetime import date
    days = {}
    for a, b, c, d in cells:
        days[a or d] = int(b or c)
    if not days: raise RuntimeError("no contribution cells found")
    first = date.fromisoformat(min(days))
    grid = {}
    for k, lv in days.items():
        dd = date.fromisoformat(k); idx = (dd - first).days + (first.weekday() + 1) % 7
        grid.setdefault(idx // 7, [None] * 7)[idx % 7] = lv
    return [grid[i] for i in sorted(grid)]


def mock():
    rnd = random.Random(7)
    return [[(rnd.choice([1, 1, 2, 3, 4]) if rnd.random() < .22 else 0) if not (w == 52 and d > 3) else None for d in range(7)] for w in range(53)]


def build(grid):
    cols = len(grid)
    # route: column by column, down then up; BODY_CELLS+1 virtual cells before and after so the snake enters and leaves the board
    route = [(c, r) for c in range(cols) for r in (range(7) if c % 2 == 0 else range(6, -1, -1))]
    pre = [(-k, route[0][1]) for k in range(BODY_CELLS + 2, 0, -1)]
    last = route[-1]
    post = [(cols + k - 1 + 0, last[1]) for k in range(1, BODY_CELLS + 3)]
    full = pre + route + post
    xy = lambda c, r: (c * PITCH + CELL / 2, r * PITCH + CELL / 2)
    d = "M" + " L".join("%.1f %.1f" % xy(c, r) for c, r in full)
    n = len(full) - 1
    dur = n * STEP
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="-16 -32 880 192" width="880" height="192">', frame_art(-16, -32, 880, 192)]
    out.append(f'<path id="route" d="{d}" fill="none" stroke="none"/>')
    # cells; a cell turns dark at the moment the head reaches it
    for ti, (c, r) in enumerate(route):
        lv = grid[c][r] if c < len(grid) and grid[c][r] is not None else None
        if lv is None: continue
        x, y = c * PITCH, r * PITCH
        if lv == 0:
            out.append(f'<rect x="{x}" y="{y}" width="{CELL}" height="{CELL}" rx="3" fill="{DOTS[0]}"/>')
        else:
            te = (len(pre) + ti) * STEP / dur
            out.append(f'<rect x="{x}" y="{y}" width="{CELL}" height="{CELL}" rx="3" fill="{DOTS[lv]}"><animate attributeName="fill" values="{DOTS[lv]};{DOTS[0]};{DOTS[lv]}" keyTimes="0;{te:.4f};1" calcMode="discrete" dur="{dur:.2f}s" repeatCount="indefinite"/></rect>')
    # progress bar (like the original snake's bar)
    out.append(f'<rect x="0" y="134" width="{cols * PITCH - 4}" height="8" rx="4" fill="#2d1b4e"/><rect x="0" y="134" width="0" height="8" rx="4" fill="#5b2a6e"><animate attributeName="width" values="0;{cols * PITCH - 4}" dur="{dur:.2f}s" repeatCount="indefinite"/></rect>')
    # body: circles following the same route, 8 px apart, tapering towards the tail (drawn tail first)
    nb = BODY_CELLS * 2
    for i in range(nb, 0, -1):
        rad = 7.4 - i * 0.30
        t = i / nb
        fill = "#%02x%02x%02x" % (int(76 + (44 - 76) * t), int(201 + (130 - 201) * t), int(240 + (190 - 240) * t))
        delay = i * (STEP / 2)
        out.append(f'<circle r="{rad:.2f}" fill="{fill}" stroke="#1b5f86" stroke-width="1.1" visibility="hidden"><set attributeName="visibility" to="visible" begin="{delay:.3f}s" fill="freeze"/><animateMotion dur="{dur:.2f}s" begin="{delay:.3f}s" repeatCount="indefinite" calcMode="linear"><mpath xlink:href="#route"/></animateMotion></circle>')
        if i % 2 == 0:   # lighter scale dot
            out.append(f'<circle r="{rad * .38:.2f}" fill="#9be7ff" opacity=".75" visibility="hidden"><set attributeName="visibility" to="visible" begin="{delay:.3f}s" fill="freeze"/><animateMotion dur="{dur:.2f}s" begin="{delay:.3f}s" repeatCount="indefinite" calcMode="linear"><mpath xlink:href="#route"/></animateMotion></circle>')
    # head: faces along the route (rotate="auto"), eyes, nostrils, forked tongue that flicks
    head = ('<g><ellipse rx="10.5" ry="8.2" fill="#4cc9f0" stroke="#1b5f86" stroke-width="1.3"/><ellipse cx="-1" cy="0" rx="6" ry="4.6" fill="#8fe3ff" opacity=".45"/>'
            '<circle cx="3.2" cy="-4.6" r="2.9" fill="#fff"/><circle cx="3.2" cy="4.6" r="2.9" fill="#fff"/><circle cx="4.1" cy="-4.6" r="1.4" fill="#140a26"/><circle cx="4.1" cy="4.6" r="1.4" fill="#140a26"/>'
            '<circle cx="9" cy="-1.8" r=".8" fill="#1b5f86"/><circle cx="9" cy="1.8" r=".8" fill="#1b5f86"/>'
            '<path d="M10 0H17M17 0L21 -3M17 0L21 3" stroke="#ff5c8a" stroke-width="1.6" stroke-linecap="round" fill="none">'
            '<animate attributeName="opacity" values="1;1;0;0;1" keyTimes="0;.35;.4;.7;1" dur="1.3s" repeatCount="indefinite"/></path></g>')
    out.append(f'<g>{head}<animateMotion dur="{dur:.2f}s" repeatCount="indefinite" rotate="auto" calcMode="linear"><mpath xlink:href="#route"/></animateMotion></g>')
    out.append('</svg>')
    return "".join(out)


def main(argv):
    outdir = Path(argv[1]) if len(argv) > 1 and not argv[1].startswith("--") else Path("dist")
    try:
        if "--mock" in argv: grid = mock()
        else:
            token = os.getenv("GITHUB_TOKEN")
            try:
                if not token: raise RuntimeError("no GITHUB_TOKEN")
                grid = fetch_graphql(USER, token)
            except Exception as err:
                print(f"GraphQL failed ({err}); trying the public contributions page")
                grid = fetch_html(USER)
        svg = build(grid)
    except Exception as err:
        print(f"Could not build the snake ({err}); leaving the existing files untouched")
        return 1
    outdir.mkdir(parents=True, exist_ok=True)
    for name in ("github-contribution-grid-snake.svg", "github-contribution-grid-snake-dark.svg"):
        (outdir / name).write_text(svg, encoding="utf-8", newline="")
    print(f"Wrote the snake ({sum(1 for c in grid for v in c if v)} active days) to {outdir}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
