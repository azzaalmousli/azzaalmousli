#!/usr/bin/env python3
"""Build the GitHub profile activity cards and auditable source-language report.

Language percentages are based on nonblank source lines from eligible files in
all public, non-fork repositories owned by USER. Jupyter notebooks remain a
separate category and contribute only nonblank source lines from code cells.
See LANGUAGE_COUNTING_RULES below for the reproducible file filters.
"""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import date, datetime, timedelta, timezone
from fnmatch import fnmatchcase
from pathlib import Path, PurePosixPath
from urllib.error import HTTPError, URLError
from urllib.parse import quote
from urllib.request import Request, urlopen
import html
import json
import os
import re
import sys

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets"
USER = "Azzaalmousli"
BG, PANEL, EDGE = "#231952", "#2a2470", "#b99ae0"
PINK, PALE, MUTED = "#ffb3e6", "#fff4ff", "#d9c2f3"
REPORT_PATH = OUT / "github-language-breakdown.json"

# Files are counted as nonblank source lines. The filters deliberately favor
# transparent, conservative rules over trying to infer whether each line is
# executable. Notebook outputs, metadata, markdown cells and attachments are
# never examined as source.
LANGUAGE_COUNTING_RULES = {
    "repositories": "All public repositories owned by the account, across every API page; forks excluded.",
    "source_unit": "Nonblank physical source lines. Blank-only lines are ignored; comments remain source lines.",
    "notebooks": "Only nonblank code-cell source lines are counted; notebooks remain a separate Jupyter Notebook category. Kernel language is recorded for transparency, not merged into the matching language total.",
    "excluded_path_segments": [
        ".git", ".venv", "venv", "env", "__pycache__", ".pytest_cache", ".mypy_cache",
        ".ruff_cache", ".gradle", "node_modules", "bower_components", "vendor", "vendors",
        "dependencies", "dist", "build", "out", "target", "coverage", "generated", "backups",
        "data", "dataset", "datasets", "screenshots", "images", "img", "uploads", "media",
        "checkpoints", "logs", "tmp", "temp", ".next", ".nuxt",
    ],
    "excluded_file_patterns": [
        "*.min.js", "*.min.css", "*.bundle.js", "*.bundle.css", "*.lock", "package-lock.json",
        "yarn.lock", "pnpm-lock.yaml", "poetry.lock", "Pipfile.lock", "*_pb2.py",
        "*.generated.*", "*.g.cs", "*.designer.*", "*.map",
    ],
    "supported_extensions": {
        ".py": "Python", ".pyw": "Python", ".java": "Java", ".js": "JavaScript",
        ".jsx": "JavaScript", ".mjs": "JavaScript", ".cjs": "JavaScript",
        ".ts": "TypeScript", ".tsx": "TypeScript", ".html": "HTML", ".htm": "HTML",
        ".css": "CSS", ".scss": "CSS", ".sql": "SQL", ".sh": "Shell", ".bash": "Shell",
        ".ps1": "PowerShell", ".bat": "Batchfile", ".cmd": "Batchfile", ".c": "C",
        ".h": "C", ".cc": "C++", ".cpp": "C++", ".cxx": "C++", ".hpp": "C++",
        ".cs": "C#", ".go": "Go", ".rs": "Rust", ".rb": "Ruby", ".php": "PHP",
        ".swift": "Swift", ".kt": "Kotlin", ".kts": "Kotlin", ".r": "R", ".scala": "Scala",
        ".lua": "Lua", ".pl": "Perl", ".ex": "Elixir", ".exs": "Elixir", ".dart": "Dart",
        ".vue": "Vue", ".svelte": "Svelte", ".xml": "XML", ".gradle": "Gradle",
    },
}
EXCLUDED_DIRS = {part.casefold() for part in LANGUAGE_COUNTING_RULES["excluded_path_segments"]}
EXCLUDED_PATTERNS = tuple(x.casefold() for x in LANGUAGE_COUNTING_RULES["excluded_file_patterns"])
EXTENSIONS = LANGUAGE_COUNTING_RULES["supported_extensions"]
LANGUAGE_ALIASES = {
    "python": "Python", "python3": "Python", "java": "Java", "javascript": "JavaScript",
    "js": "JavaScript", "typescript": "TypeScript", "ts": "TypeScript", "html": "HTML",
    "css": "CSS", "scss": "CSS", "sql": "SQL", "bash": "Shell", "shell": "Shell",
    "sh": "Shell", "powershell": "PowerShell", "c#": "C#", "csharp": "C#",
    "c++": "C++", "cpp": "C++", "c": "C", "go": "Go", "r": "R", "ruby": "Ruby",
    "rust": "Rust", "kotlin": "Kotlin", "scala": "Scala", "julia": "Julia",
    "swift": "Swift", "php": "PHP", "jupyter notebook": "Jupyter Notebook",
}
LANG_COLORS = {
    "Python": "#4b8bbe", "Java": "#e8963a", "JavaScript": "#f1e05a", "TypeScript": "#3b8eea",
    "HTML": "#e34c26", "CSS": "#a371f7", "SQL": "#e38c00", "Shell": "#89e051",
    "PowerShell": "#5391fe", "Batchfile": "#c1f12e", "C++": "#f34b7d", "C": "#8a94a6",
    "C#": "#178600", "Go": "#00add8", "Rust": "#dea584", "Ruby": "#701516",
    "PHP": "#4f5d95", "Swift": "#f05138", "Kotlin": "#a97bff", "R": "#198ce7",
    "Scala": "#c22d40", "Lua": "#000080", "Perl": "#0298c3", "Elixir": "#6e4a7e",
    "Dart": "#00b4ab", "Vue": "#41b883", "Svelte": "#ff3e00", "XML": "#0060ac",
    "Gradle": "#02303a", "Jupyter Notebook code": "#f37726", "Other": "#b99ae0",
}
FALLBACK = ["#ff8fd8", "#4cc9f0", "#f2c94c", "#8fffc0", "#c9a7ff"]
GRAD = ('<defs><linearGradient id="ar" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ff8fd8" stop-opacity=".55"/><stop offset="1" stop-color="#4cc9f0" stop-opacity=".04"/></linearGradient>'
        '<linearGradient id="ln" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#4cc9f0"/><stop offset=".5" stop-color="#ff8fd8"/><stop offset="1" stop-color="#f2c94c"/></linearGradient></defs>')


def api(url_or_path, *, with_headers=False):
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "Azzaalmousli-profile"}
    token = os.getenv("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    url = url_or_path if url_or_path.startswith("https://") else f"https://api.github.com{url_or_path}"
    req = Request(url, headers=headers)
    with urlopen(req, timeout=30) as response:
        payload = json.load(response)
        return (payload, response.headers) if with_headers else payload


def api_pages(path):
    """Follow GitHub's Link pagination rather than assuming one repo page."""
    url = f"https://api.github.com{path}"
    results = []
    while url:
        batch, headers = api(url, with_headers=True)
        if not isinstance(batch, list):
            raise ValueError(f"Expected a paginated list from {url}")
        results.extend(batch)
        match = re.search(r'<([^>]+)>;\s*rel="next"', headers.get("Link", ""))
        url = match.group(1) if match else None
    return results


def raw_text(url):
    req = Request(url, headers={"User-Agent": "Azzaalmousli-profile"})
    with urlopen(req, timeout=45) as response:
        data = response.read()
    if b"\x00" in data:
        raise ValueError("binary content")
    return data.decode("utf-8-sig")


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


def display_distribution(counts, rows=5):
    """Return up to five rows, keeping Jupyter visible and aggregating the rest."""
    total = sum(counts.values())
    if total <= 0:
        return []
    ranked = counts.most_common()
    if len(ranked) > rows and "Jupyter Notebook" in counts and rows >= 2:
        pinned = "Jupyter Notebook"
        visible = []
        for name, amount in ranked:
            if name == pinned:
                continue
            if len(visible) == rows - 2:
                break
            visible.append((name, amount))
        shown = {name for name, _ in visible} | {pinned}
        visible.append((pinned, counts[pinned]))
        visible.append(("Other", sum(amount for name, amount in ranked if name not in shown)))
    elif len(ranked) > rows:
        visible = ranked[:rows - 1]
        visible.append(("Other", sum(amount for _, amount in ranked[rows - 1:])))
    else:
        visible = ranked
    shares = [(name, amount / total) for name, amount in visible]
    # Correct only floating point drift, so the SVG's displayed percentages total 100.
    if shares:
        n, r = shares[-1]
        shares[-1] = (n, r + 1 - sum(value for _, value in shares))
    return shares


def render_languages(ranked):
    """ranked: [(name, share 0..1)] largest first; card geometry stays unchanged."""
    svg = start(495, 178, "Code Distribution Across Public Repositories") + GRAD
    cols = [LANG_COLORS.get(n, FALLBACK[i % len(FALLBACK)]) for i, (n, _) in enumerate(ranked)]
    # Largest-remainder rounding keeps the whole-number labels at exactly 100%.
    shown = [int(share * 100) for _, share in ranked]
    remainder = 100 - sum(shown)
    order = sorted(range(len(ranked)), key=lambda i: (ranked[i][1] * 100 - shown[i], -i), reverse=True)
    for i in order[:max(0, remainder)]:
        shown[i] += 1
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
        svg += text(424, y, f"{shown[i]}%", 12, c, 700)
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


def is_excluded_path(path):
    p = PurePosixPath(path)
    lowered = path.casefold()
    if any(part.casefold() in EXCLUDED_DIRS for part in p.parts[:-1]):
        return "excluded directory"
    if any(fnmatchcase(lowered, pattern) for pattern in EXCLUDED_PATTERNS):
        return "generated/dependency/lock file pattern"
    return None


def notebook_kernel_language(notebook):
    metadata = notebook.get("metadata", {})
    kernel = metadata.get("kernelspec", {}).get("language")
    language = kernel or metadata.get("language_info", {}).get("name")
    return LANGUAGE_ALIASES.get(str(language or "").strip().casefold(), "Other")


def nonblank_lines(source):
    if isinstance(source, list):
        source = "".join(source)
    if not isinstance(source, str):
        return 0
    return sum(1 for line in source.splitlines() if line.strip())


def fetch_tree(repo):
    endpoint = f"/repos/{repo['full_name']}/git/trees/{quote(repo['default_branch'], safe='')}?recursive=1"
    tree = api(endpoint)
    if tree.get("truncated"):
        raise RuntimeError(f"Git tree response was truncated for {repo['full_name']}; source totals would be incomplete")
    return tree


def file_language(path):
    name = PurePosixPath(path).name
    if name.casefold() == "dockerfile" or name.casefold().startswith("dockerfile."):
        return "Dockerfile"
    return EXTENSIONS.get(PurePosixPath(path).suffix.casefold())


def source_targets(repo, tree):
    targets, skipped = [], Counter()
    paths_seen = set()
    for entry in tree.get("tree", []):
        if entry.get("type") != "blob":
            continue
        path = entry["path"]
        if path in paths_seen:
            continue
        paths_seen.add(path)
        reason = is_excluded_path(path)
        if reason:
            skipped[reason] += 1
            continue
        language = "Notebook" if path.casefold().endswith(".ipynb") else file_language(path)
        if not language:
            skipped["unsupported/non-source file type"] += 1
            continue
        targets.append({
            "repository": repo["name"], "path": path, "language": language,
            "sha": entry.get("sha"), "size_bytes": entry.get("size", 0),
            "url": f"https://raw.githubusercontent.com/{repo['full_name']}/{quote(repo['default_branch'], safe='')}/{quote(path, safe='/')}",
        })
    return targets, skipped


def count_file(target):
    source = raw_text(target["url"])
    if target["language"] == "Notebook":
        notebook = json.loads(source)
        kernel_language = notebook_kernel_language(notebook)
        cells = [c for c in notebook.get("cells", []) if c.get("cell_type") == "code"]
        lines = sum(nonblank_lines(c.get("source", "")) for c in cells)
        return {
            "repository": target["repository"], "path": target["path"], "sha": target["sha"],
            "language": "Jupyter Notebook", "kernel_language": kernel_language,
            "source_lines": lines, "size_bytes": target["size_bytes"],
            "code_cells": sum(1 for c in cells if nonblank_lines(c.get("source", ""))),
            "notebook": True,
        }
    return {
        "repository": target["repository"], "path": target["path"], "sha": target["sha"],
        "language": target["language"], "source_lines": nonblank_lines(source),
        "size_bytes": target["size_bytes"], "notebook": False,
    }


def calculate_source_distribution(repos):
    eligible = [r for r in repos if not r.get("private", False) and not r.get("fork", False)]
    targets, skipped, snapshots = [], Counter(), {}
    for repo in eligible:
        tree = fetch_tree(repo)
        snapshots[repo["name"]] = {"branch": repo["default_branch"], "tree_sha": tree.get("sha")}
        repo_targets, repo_skipped = source_targets(repo, tree)
        targets.extend(repo_targets)
        skipped.update(repo_skipped)

    results = []
    # Raw file downloads do not consume the GitHub REST API quota. Bounded
    # parallelism keeps the nightly workflow fast without flooding raw hosts.
    with ThreadPoolExecutor(max_workers=8) as pool:
        futures = {pool.submit(count_file, target): target for target in targets}
        try:
            for future in as_completed(futures):
                try:
                    results.append(future.result())
                except Exception as err:
                    target = futures[future]
                    raise RuntimeError(f"Could not count {target['repository']}/{target['path']}: {err}") from err
        finally:
            for future in futures:
                future.cancel()

    # Sort and deduplicate on repository/path. The tree already supplies one
    # entry per path; this guard prevents pagination/tree anomalies from
    # counting a file twice.
    unique = {}
    for item in results:
        unique[(item["repository"], item["path"])] = item
    results = sorted(unique.values(), key=lambda item: (item["repository"].casefold(), item["path"].casefold()))
    counts = Counter()
    for item in results:
        counts[item["language"]] += item["source_lines"]
    return eligible, results, counts, skipped, snapshots


def get_legacy_language_bytes(repos):
    """Fetch the current GitHub/Linguist byte distribution for an honest comparison."""
    counts = Counter()
    for repo in repos:
        path = repo["languages_url"].replace("https://api.github.com", "")
        counts.update(api(path))
    return counts


def write_report(path, report):
    path.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def main():
    OUT.mkdir(exist_ok=True, parents=True)
    try:
        user = api(f"/users/{USER}")
        repos = api_pages(f"/users/{USER}/repos?type=owner&per_page=100&sort=full_name")
        events = api_pages(f"/users/{USER}/events/public?per_page=100")
    except Exception as err:
        print(f"GitHub API unavailable ({err}); keeping the existing cards")
        return 0

    owned = [r for r in repos if not r.get("private", False) and not r.get("fork", False)]
    forks = sum(r.get("forks_count", 0) for r in owned)
    write("github-stats.svg", render_stats(user.get("public_repos", 0), user.get("followers", 0), forks, len(owned)))

    try:
        eligible, files, counts, skipped, snapshots = calculate_source_distribution(repos)
        if not counts or sum(counts.values()) == 0:
            print("No countable source lines found; keeping the existing language card and report")
        else:
            try:
                legacy = get_legacy_language_bytes(eligible)
            except Exception as err:
                legacy = Counter()
                print(f"Could not refresh the byte-based comparison ({err}); source-code calculation is still available")
            total_lines = sum(counts.values())
            report = {
                "account": USER,
                "generated_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                "method": LANGUAGE_COUNTING_RULES,
                "repositories": [
                    {"name": r["name"], "full_name": r["full_name"], "default_branch": r["default_branch"],
                     "tree_sha": snapshots[r["name"]]["tree_sha"], "fork": False, "private": False}
                    for r in eligible
                ],
                "source_line_totals": dict(counts.most_common()),
                "source_line_percentages": {name: round(lines / total_lines * 100, 4) for name, lines in counts.most_common()},
                "total_source_lines": total_lines,
                "counted_files": files,
                "counted_file_count": len(files),
                "notebook_code_cells": sum(f.get("code_cells", 0) for f in files),
                "notebook_code_lines": sum(f["source_lines"] for f in files if f["notebook"]),
                "skipped_tree_entries_by_reason": dict(skipped),
                "github_linguist_bytes": dict(legacy.most_common()),
                "github_linguist_byte_percentages": ({name: round(value / sum(legacy.values()) * 100, 4)
                                                       for name, value in legacy.most_common()} if legacy else {}),
            }
            ranked = display_distribution(counts)
            write("github-languages.svg", render_languages(ranked))
            write_report(REPORT_PATH, report)
            print(f"Source distribution: {json.dumps({k: round(v / total_lines * 100, 2) for k, v in counts.most_common()}, ensure_ascii=False)}")
            print(f"Counted {len(files)} files and {total_lines} nonblank source lines across {len(eligible)} public non-fork repositories")
            print(f"Notebook code: {report['notebook_code_lines']} lines in {report['notebook_code_cells']} non-empty code cells")
    except Exception as err:
        # Incomplete downloads must never replace a valid card with misleading totals.
        print(f"Could not complete source-language calculation ({err}); keeping the existing language card and report")

    today = date.today()
    start_day = today - timedelta(days=29)
    counts_by_day = Counter()
    for event in events:
        try:
            day = datetime.fromisoformat(event.get("created_at", "").replace("Z", "+00:00")).date()
            if day >= start_day:
                counts_by_day[day] += 1
        except ValueError:
            pass
    write("github-activity.svg", render_activity([counts_by_day[start_day + timedelta(days=i)] for i in range(30)], start_day, today))
    print("Updated GitHub stats, source-language card (when complete), and public activity SVG")
    return 0


if __name__ == "__main__":
    sys.exit(main())
