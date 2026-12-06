"""Add the profile's matching backdrop to generated contribution snakes."""

from pathlib import Path
import re
import sys


def style(path: Path) -> None:
    source = path.read_text(encoding="utf-8")
    match = re.search(r'<svg\b[^>]*\bviewBox="([^"]+)"', source)
    if not match:
        raise ValueError(f"Missing SVG viewBox: {path}")
    bounds = [float(value) for value in match.group(1).split()]
    if len(bounds) != 4:
        raise ValueError(f"Invalid SVG viewBox: {path}")
    x, y, width, height = bounds
    background = (f'<rect x="{x:g}" y="{y:g}" width="{width:g}" '
                  f'height="{height:g}" fill="#231952"/>')
    source, replaced = re.subn(r'(<svg\b[^>]*>)', r'\1' + background, source, count=1)
    if replaced != 1:
        raise ValueError(f"Could not add profile background: {path}")
    path.write_text(source, encoding="utf-8", newline="")


if __name__ == "__main__":
    for filename in sys.argv[1:]:
        style(Path(filename))
