#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.12"
# dependencies = ["cairosvg>=2.7", "pillow>=11"]
# ///
"""Render the Style of the Faith custom emoji as 128x128 PNGs and GIFs.

Every color comes from ../tokens.css by name, so a palette change only needs a
re-run. Output lands next to this script, one file per emoji, named as the
emoji should be named on upload.

    ./build_emoji.py            # writes *.png and *.gif beside this file

Needs the cairo library (macOS: `brew install cairo`). If cairosvg can't find
it, run with DYLD_FALLBACK_LIBRARY_PATH=/opt/homebrew/lib.
"""

import io
import sys
from pathlib import Path

import cairosvg
from PIL import Image, ImageFilter

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent))
from tokens import load

_tok = load(HERE.parent / "tokens.css", "build_emoji")
SIZE = 128
INK = "mr-tux-black"


def c(name: str) -> str:
    return "#" + _tok(name)


def svg(body: str, defs: str = "") -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{SIZE}" height="{SIZE}" '
        f'viewBox="0 0 128 128"><defs>{defs}</defs>{body}</svg>'
    )


def render(doc: str) -> Image.Image:
    """Rasterize, then add a thin light sticker border so dark outlines still
    read on a dark-theme chat background."""
    png = cairosvg.svg2png(
        bytestring=doc.encode(), output_width=SIZE, output_height=SIZE
    )
    art = Image.open(io.BytesIO(png)).convert("RGBA")
    solid = art.getchannel("A").point(lambda a: 255 if a >= 128 else 0)
    edge = solid.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(0.6))
    out = Image.new("RGBA", art.size, c("antiquities-alabaster") + "00")
    out.paste(Image.new("RGBA", art.size, c("antiquities-alabaster")), mask=edge)
    return Image.alpha_composite(out, art)


# Hearts ---------------------------------------------------------------------

HEART = (
    "M64 114 C22 86 8 62 8 42 C8 22 22 12 37 12 C49 12 58 19 64 30 "
    "C70 19 79 12 91 12 C106 12 120 22 120 42 C120 62 106 86 64 114 Z"
)


def heart(fill: str) -> str:
    return svg(
        f'<path d="{HEART}" fill="{c(fill)}" stroke="{c(INK)}" stroke-width="5" '
        'stroke-linejoin="round"/>'
        f'<path d="M24 40 C24 30 30 24 38 24" fill="none" stroke="{c("pure-white")}" '
        'stroke-width="7" stroke-linecap="round" opacity="0.45"/>'
    )


HEARTS = {
    "heart-amber": "filament-amber",
    "heart-crimson": "speakeasy-crimson",
    "heart-hearthstone": "hearthstone",
    "heart-rust": "radiator-rust",
    "heart-fern": "rosemary-garnish",
    "heart-patina": "patinaed-filament",
    "heart-navy": "longest-night",
    "heart-violet": "dusk-violet",
    "heart-oak": "library-oak",
}


# Cats -----------------------------------------------------------------------

HEAD = "M64 30 C100 30 116 52 116 76 C116 100 94 114 64 114 C34 114 12 100 12 76 C12 52 28 30 64 30 Z"
EARS = "M18 64 L22 10 L58 34 Z M110 64 L106 10 L70 34 Z"
INNER_EARS = "M28 48 L30 22 L48 36 Z M100 48 L98 22 L80 36 Z"


def cat(
    fur: str,
    eyes: str,
    *,
    outline: str = INK,
    ears: str = "plaster-cast-rose",
    whiskers: str = "lamplighters-charcoal",
    markings: str = "",
) -> str:
    """A cat face. `markings` is SVG drawn inside the head, clipped to it."""
    defs = f'<clipPath id="head"><path d="{HEAD}"/><path d="{EARS}"/></clipPath>'
    eye = (
        f'<ellipse cx="{{x}}" cy="72" rx="10" ry="12" fill="{c(eyes)}" '
        f'stroke="{c(INK)}" stroke-width="2.5"/>'
        f'<ellipse cx="{{x}}" cy="72" rx="3" ry="9" fill="{c(INK)}"/>'
        f'<circle cx="{{hx}}" cy="67" r="2.5" fill="{c("pure-white")}"/>'
    )
    body = (
        f'<path d="{EARS}" fill="{c(fur)}" stroke="{c(outline)}" stroke-width="5" '
        'stroke-linejoin="round"/>'
        f'<path d="{HEAD}" fill="{c(fur)}"/>'
        f'<g clip-path="url(#head)">{markings}</g>'
        f'<path d="{INNER_EARS}" fill="{c(ears)}"/>'
        f'<path d="{HEAD}" fill="none" stroke="{c(outline)}" stroke-width="5"/>'
        + eye.format(x=44, hx=47)
        + eye.format(x=84, hx=87)
        + f'<path d="M58 88 L70 88 L64 95 Z" fill="{c("plaster-cast-rose")}" '
        f'stroke="{c(INK)}" stroke-width="2" stroke-linejoin="round"/>'
        f'<path d="M64 95 Q60 103 52 100 M64 95 Q68 103 76 100" fill="none" '
        f'stroke="{c(INK)}" stroke-width="2.5" stroke-linecap="round"/>'
        f'<g stroke="{c(whiskers)}" stroke-width="2.5" stroke-linecap="round">'
        '<path d="M40 92 L6 86 M40 97 L8 100 M88 92 L122 86 M88 97 L120 100"/></g>'
    )
    return svg(body, defs)


def stripes(color: str) -> str:
    return (
        f'<g fill="none" stroke="{c(color)}" stroke-width="5" stroke-linecap="round">'
        '<path d="M64 32 L64 52 M52 34 L55 50 M76 34 L73 50"/>'
        '<path d="M12 70 L28 74 M14 84 L28 84 M116 70 L100 74 M114 84 L100 84"/></g>'
    )


CATS = {
    "cat-black": cat(
        INK,
        "filament-amber",
        outline="threshold-cobblestone",
        ears="lamplighters-charcoal",
        whiskers="millennial-grey",
    ),
    "cat-tuxedo": cat(
        INK,
        "rosemary-garnish",
        outline="threshold-cobblestone",
        ears="lamplighters-charcoal",
        whiskers="millennial-grey",
        markings=(
            f'<path d="M64 64 C80 76 92 86 92 104 L92 120 L36 120 L36 104 '
            f'C36 86 48 76 64 64 Z" fill="{c("antiquities-alabaster")}"/>'
        ),
    ),
    "cat-ginger": cat(
        "soul-ginger", "rosemary-garnish", markings=stripes("radiator-rust")
    ),
    "cat-grey": cat(
        "threshold-cobblestone",
        "filament-amber",
        whiskers="flake-salt-white",
        markings=stripes("lamplighters-charcoal"),
    ),
    "cat-siamese": cat(
        "candlelight",
        "museum-porcelain",
        ears="second-cup-crema",
        markings=(
            f'<ellipse cx="64" cy="90" rx="30" ry="26" fill="{c("camel-cashmere-coat")}"/>'
            f'<path d="M0 0 L128 0 L128 40 L100 40 L80 0 L48 0 L28 40 L0 40 Z" '
            f'fill="{c("library-oak")}"/>'
        ),
    ),
    "cat-calico": cat(
        "antiquities-alabaster",
        "illuminated-brass",
        markings=(
            f'<path d="M0 0 L60 0 C56 30 40 50 0 64 Z" fill="{c("soul-ginger")}"/>'
            f'<path d="M128 0 L72 0 C70 30 90 56 128 60 Z" fill="{c(INK)}"/>'
            f'<ellipse cx="108" cy="104" rx="20" ry="14" fill="{c("soul-ginger")}"/>'
        ),
    ),
}


# Edison bulbs ---------------------------------------------------------------

GLASS = (
    "M64 6 C96 6 110 32 106 56 C103 72 86 80 84 92 L44 92 "
    "C42 80 25 72 22 56 C18 32 32 6 64 6 Z"
)
FILAMENT = "M46 50 Q50 38 55 50 Q59 62 64 50 Q68 38 73 50 Q77 62 82 50"


def bulb(glow: float) -> str:
    """An Edison bulb. glow=0 is off; 1 is a full 2700K burn."""
    lit = glow > 0
    defs = (
        '<radialGradient id="halo" cx="64" cy="52" r="50" gradientUnits="userSpaceOnUse">'
        f'<stop offset="0" stop-color="{c("filament-amber")}" stop-opacity="{0.9 * glow:.2f}"/>'
        f'<stop offset="0.55" stop-color="{c("filament-amber")}" stop-opacity="{0.35 * glow:.2f}"/>'
        f'<stop offset="1" stop-color="{c("filament-amber")}" stop-opacity="0"/></radialGradient>'
        '<radialGradient id="core" cx="64" cy="50" r="40" gradientUnits="userSpaceOnUse">'
        f'<stop offset="0" stop-color="{c("pure-white")}"/>'
        f'<stop offset="0.45" stop-color="{c("warm-white-light")}"/>'
        f'<stop offset="1" stop-color="{c("cremant-gold")}"/></radialGradient>'
    )
    glass_fill = "url(#core)" if lit else c("flake-salt-white")
    glass_opacity = 0.55 + 0.45 * glow if lit else 0.6
    filament = (
        f'<path d="{FILAMENT}" fill="none" stroke="{c("filament-amber")}" stroke-width="9" '
        f'stroke-linecap="round" stroke-linejoin="round" opacity="{0.6 * glow:.2f}"/>'
        f'<path d="{FILAMENT}" fill="none" stroke="{c("pure-white")}" stroke-width="3" '
        'stroke-linecap="round" stroke-linejoin="round"/>'
        if lit
        else f'<path d="{FILAMENT}" fill="none" stroke="{c("library-oak")}" stroke-width="3" '
        'stroke-linecap="round" stroke-linejoin="round"/>'
    )
    halo = '<circle cx="64" cy="52" r="50" fill="url(#halo)"/>' if lit else ""
    wire = c("illuminated-brass") if lit else c("lamplighters-charcoal")
    body = (
        halo + f'<path d="{GLASS}" fill="{glass_fill}" opacity="{glass_opacity:.2f}"/>'
        f'<g stroke="{wire}" stroke-width="2.5" fill="none" stroke-linecap="round">'
        '<path d="M46 50 L56 92 M82 50 L72 92 M64 50 L64 92"/></g>'
        + filament
        + f'<path d="{GLASS}" fill="none" stroke="{c(INK)}" stroke-width="4" stroke-linejoin="round"/>'
        f'<path d="M36 34 C38 24 46 16 56 14" fill="none" stroke="{c("pure-white")}" '
        'stroke-width="5" stroke-linecap="round" opacity="0.7"/>'
        f'<rect x="43" y="92" width="42" height="24" rx="4" fill="{c("illuminated-brass")}" '
        f'stroke="{c(INK)}" stroke-width="4"/>'
        f'<g stroke="{c("library-oak")}" stroke-width="3" stroke-linecap="round">'
        '<path d="M46 100 L82 98 M46 108 L82 106"/></g>'
        f'<path d="M54 116 L74 116 L70 124 L58 124 Z" fill="{c(INK)}" '
        f'stroke="{c(INK)}" stroke-width="2" stroke-linejoin="round"/>'
    )
    return svg(body, defs)


# Everything else ------------------------------------------------------------


def badge(fill: str, mark: str) -> str:
    return svg(
        f'<circle cx="64" cy="64" r="56" fill="{c(fill)}" stroke="{c(INK)}" stroke-width="5"/>'
        f'<path d="{mark}" fill="none" stroke="{c("warm-white-light")}" stroke-width="14" '
        'stroke-linecap="round" stroke-linejoin="round"/>'
    )


SPARKLE = "M64 6 C68 46 82 60 122 64 C82 68 68 82 64 122 C60 82 46 68 6 64 C46 60 60 46 64 6 Z"
SMALL_SPARKLE = "M104 8 C105 18 110 23 120 24 C110 25 105 30 104 40 C103 30 98 25 88 24 C98 23 103 18 104 8 Z"

OTHERS = {
    "faith-yes": badge("well-watered-plant", "M36 66 L56 86 L94 44"),
    "faith-no": badge("speakeasy-crimson", "M42 42 L86 86 M86 42 L42 86"),
    "amber-sparkle": svg(
        f'<path d="{SPARKLE}" fill="{c("filament-amber")}" stroke="{c(INK)}" '
        'stroke-width="4.5" stroke-linejoin="round"/>'
        f'<path d="{SMALL_SPARKLE}" fill="{c("warm-white-light")}" stroke="{c(INK)}" '
        'stroke-width="3" stroke-linejoin="round"/>'
    ),
    "candlelight": svg(
        '<radialGradient id="g" cx="64" cy="32" r="30" gradientUnits="userSpaceOnUse">'
        f'<stop offset="0" stop-color="{c("filament-amber")}" stop-opacity="0.7"/>'
        f'<stop offset="1" stop-color="{c("filament-amber")}" stop-opacity="0"/></radialGradient>'
        '<circle cx="64" cy="32" r="30" fill="url(#g)"/>'
        f'<rect x="42" y="54" width="44" height="64" rx="5" fill="{c("candlelight")}" '
        f'stroke="{c(INK)}" stroke-width="5"/>'
        f'<path d="M42 64 C52 70 56 62 64 66 C72 70 78 62 86 66" fill="none" '
        f'stroke="{c("cremant-gold")}" stroke-width="4"/>'
        f'<path d="M64 54 L64 44" stroke="{c(INK)}" stroke-width="4" stroke-linecap="round"/>'
        f'<path d="M64 8 C76 24 78 34 72 42 C68 47 60 47 56 42 C50 34 54 22 64 8 Z" '
        f'fill="{c("filament-amber")}" stroke="{c("radiator-rust")}" stroke-width="3.5" '
        'stroke-linejoin="round"/>'
        f'<path d="M64 26 C68 32 68 38 64 41 C60 38 60 32 64 26 Z" fill="{c("warm-white-light")}"/>'
    ),
    "second-cup": svg(
        f'<g fill="none" stroke="{c("threshold-cobblestone")}" stroke-width="5" stroke-linecap="round">'
        '<path d="M44 34 C38 26 50 20 44 10 M64 34 C58 26 70 20 64 10 M84 34 C78 26 90 20 84 10"/></g>'
        f'<path d="M98 60 C120 60 120 96 96 96" fill="none" stroke="{c(INK)}" stroke-width="13"/>'
        f'<path d="M98 60 C120 60 120 96 96 96" fill="none" stroke="{c("longest-night")}" stroke-width="5"/>'
        f'<path d="M22 44 L106 44 L100 106 C99 114 94 118 86 118 L42 118 C34 118 29 114 28 106 Z" '
        f'fill="{c("longest-night")}" stroke="{c(INK)}" stroke-width="5" stroke-linejoin="round"/>'
        f'<ellipse cx="64" cy="46" rx="40" ry="6" fill="{c("second-cup-crema")}" '
        f'stroke="{c(INK)}" stroke-width="3"/>'
        f'<path d="M44 70 L44 96" stroke="{c("vestment-navy")}" stroke-width="6" stroke-linecap="round"/>'
    ),
    "well-watered-plant": svg(
        f'<g stroke="{c(INK)}" stroke-width="3.5" stroke-linejoin="round">'
        f'<path d="M64 74 C40 70 18 52 16 28 C40 30 60 46 64 74 Z" fill="{c("rosemary-garnish")}"/>'
        f'<path d="M64 74 C88 70 110 52 112 28 C88 30 68 46 64 74 Z" fill="{c("rosemary-garnish")}"/>'
        f'<path d="M64 74 C50 54 50 26 64 6 C78 26 78 54 64 74 Z" fill="{c("well-watered-plant")}"/></g>'
        f'<path d="M30 72 L98 72 L90 120 L38 120 Z" fill="{c("radiator-rust")}" '
        f'stroke="{c(INK)}" stroke-width="5" stroke-linejoin="round"/>'
        f'<rect x="24" y="66" width="80" height="16" rx="3" fill="{c("soul-ginger")}" '
        f'stroke="{c(INK)}" stroke-width="5"/>'
    ),
}


def flicker_gif(path: Path) -> None:
    """A gently flickering bulb. GIF has 1-bit alpha, so the halo is left out
    and the glow lives inside the glass."""
    levels = [1.0, 0.92, 1.0, 0.8, 0.97, 1.0, 0.6, 0.95, 1.0, 1.0, 0.88, 1.0]
    frames = []
    for g in levels:
        doc = bulb(g).replace('<circle cx="64" cy="52" r="50" fill="url(#halo)"/>', "")
        rgba = render(doc)
        alpha = rgba.getchannel("A").point(lambda a: 255 if a >= 128 else 0)
        pal = rgba.convert("RGB").quantize(colors=63, method=Image.Quantize.MEDIANCUT)
        pal.paste(63, mask=Image.eval(alpha, lambda a: 255 - a))
        frames.append(pal)
    frames[0].save(
        path,
        save_all=True,
        append_images=frames[1:],
        duration=90,
        loop=0,
        transparency=63,
        disposal=2,
    )


def main() -> None:
    emoji = (
        {name: heart(color) for name, color in HEARTS.items()}
        | CATS
        | {"edison-lit": bulb(1.0), "edison-off": bulb(0.0)}
        | OTHERS
    )
    for name, doc in emoji.items():
        render(doc).save(HERE / f"{name}.png", optimize=True)
    flicker_gif(HERE / "edison-flicker.gif")
    print(f"wrote {len(emoji) + 1} emoji to {HERE}")


if __name__ == "__main__":
    main()
