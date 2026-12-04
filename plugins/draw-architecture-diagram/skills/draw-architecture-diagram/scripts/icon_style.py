#!/usr/bin/env python3
"""Print draw.io cell styles that embed generic architecture icons.

Each icon ships once per style in Longest Night (#003271), the set's only
color, so any of the seven set colors is a single hex swap.
"""

import argparse
import base64
import sys
from pathlib import Path

ICONS = Path(__file__).resolve().parent.parent / "icons"
STYLES = ("plain", "framed", "tiles", "shadow")
BASE = "#003271"
COLORS = {
    "longest-night": BASE,
    "speakeasy-crimson": "#8E0A26",
    "radiator-rust": "#B85C38",
    "well-watered-plant": "#397249",
    "vestment-navy": "#335384",
    "dusk-violet": "#724B75",
    "library-oak": "#644C31",
}
CELL = (
    "shape=image;html=1;verticalLabelPosition=bottom;verticalAlign=top;"
    "labelBackgroundColor=#ffffff;aspect=fixed;imageAspect=0;image=data:image/svg+xml,{};"
)


def style_for(icon: str, style: str, color: str) -> str:
    path = ICONS / style / f"{icon}.svg"
    if not path.is_file():
        names = sorted(p.stem for p in (ICONS / style).glob("*.svg"))
        sys.exit(f"icon_style: no icon {icon!r}; choose from: {', '.join(names)}")
    svg = path.read_text().replace(BASE, COLORS[color])
    return CELL.format(base64.b64encode(svg.encode()).decode())


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("icons", nargs="+", help="icon file names without .svg, e.g. database")
    parser.add_argument("--style", choices=STYLES, default="plain")
    parser.add_argument("--color", choices=COLORS, default="longest-night")
    args = parser.parse_args()
    for icon in args.icons:
        print(style_for(icon, args.style, args.color))


if __name__ == "__main__":
    main()
