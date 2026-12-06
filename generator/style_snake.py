"""Give the generated contribution snakes the profile's look: dark violet panel with gradient, rounded purple frame, a small title and a Less/More legend.

Usage (done by .github/workflows/snake.yml):  python generator/style_snake.py dist/a.svg dist/b.svg
Only adds elements right after the opening <svg> tag; the snake animation itself is untouched.
"""

from pathlib import Path
import re
import sys

DOTS = ["#2d1b4e", "#5b2a6e", "#7d3770", "#a23e6c", "#f2c94c"]     # same five colours as color_dots in snake.yml


def frame_art(x, y, width, height):
    """Panel, frame, title and legend as SVG markup for a viewBox starting at x, y."""
    art = (
        '<defs><linearGradient id="pbg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#1d0f38"/><stop offset=".55" stop-color="#140a26"/><stop offset="1" stop-color="#1a0c2e"/></linearGradient>'
        '<linearGradient id="pfr" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#4cc9f0"/><stop offset=".5" stop-color="#a23e6c"/><stop offset="1" stop-color="#f2c94c"/></linearGradient></defs>'
        f'<rect x="{x:g}" y="{y:g}" width="{width:g}" height="{height:g}" rx="16" fill="url(#pbg)"/>'
        f'<rect x="{x + 2:g}" y="{y + 2:g}" width="{width - 4:g}" height="{height - 4:g}" rx="14" fill="none" stroke="#4f2462" stroke-width="3"/>'
        f'<rect x="{x + 18:g}" y="{y + 2:g}" width="{width - 36:g}" height="3" rx="1.5" fill="url(#pfr)" opacity=".9"/>'
    )
    if y <= -24:      # there is free room above the grid (snk's default layout): add the title and legend there
        ty = y + 21
        legend = "".join(f'<rect x="{x + width - 128 + i * 14:g}" y="{ty - 10:g}" width="10" height="10" rx="2" fill="{c}"/>' for i, c in enumerate(DOTS))
        art += (f'<text x="{x + 22:g}" y="{ty:g}" fill="#ffb3e6" font-family="Segoe UI,Arial,sans-serif" font-size="12" font-weight="700" letter-spacing="1.2">CONTRIBUTION SNAKE</text>'
                f'<text x="{x + width - 160:g}" y="{ty:g}" fill="#b99ae0" font-family="Segoe UI,Arial,sans-serif" font-size="10" text-anchor="end">Less</text>{legend}'
                f'<text x="{x + width - 54:g}" y="{ty:g}" fill="#b99ae0" font-family="Segoe UI,Arial,sans-serif" font-size="10">More</text>')
    return art


def style(path: Path) -> None:
    source = path.read_text(encoding="utf-8")
    match = re.search(r'<svg\b[^>]*\bviewBox="([^"]+)"', source)
    if not match:
        raise ValueError(f"Missing SVG viewBox: {path}")
    bounds = [float(value) for value in match.group(1).split()]
    if len(bounds) != 4:
        raise ValueError(f"Invalid SVG viewBox: {path}")
    x, y, width, height = bounds
    art = frame_art(x, y, width, height)
    source, replaced = re.subn(r'(<svg\b[^>]*>)', lambda m: m.group(1) + art, source, count=1)
    if replaced != 1:
        raise ValueError(f"Could not add profile background: {path}")
    path.write_text(source, encoding="utf-8", newline="")


if __name__ == "__main__":
    for filename in sys.argv[1:]:
        style(Path(filename))
