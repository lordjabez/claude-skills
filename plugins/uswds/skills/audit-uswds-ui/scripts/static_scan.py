#!/usr/bin/env python3
"""Static scan of a project's source for USWDS and WCAG problems that show up in code.

Advisory: prints file:line [rule] message for each hit and always exits 0.
It finds candidates for review, not confirmed failures. Stdlib only.

Usage: static_scan.py [root]   (default: current directory)
"""

from __future__ import annotations

import re
import sys
from collections.abc import Iterator
from pathlib import Path

SKIP_DIRS = {
    "node_modules",
    ".git",
    "dist",
    "build",
    ".venv",
    "venv",
    "__pycache__",
    "vendor",
    "static",
}
MARKUP_EXT = {
    ".html",
    ".htm",
    ".jinja",
    ".jinja2",
    ".j2",
    ".njk",
    ".erb",
    ".hbs",
    ".twig",
    ".jsx",
    ".tsx",
    ".vue",
    ".svelte",
    ".liquid",
}
STYLE_EXT = {".scss", ".sass", ".css"}

Rule = tuple[str, re.Pattern[str], str, "re.Pattern[str] | None"]


def tag(name: str) -> re.Pattern[str]:
    """Match a whole start tag, skipping '>' inside quoted attribute values."""
    return re.compile(
        rf"<{name}\b(?:[^>\"']|\"[^\"]*\"|'[^']*')*>", re.IGNORECASE | re.DOTALL
    )


def attr(*names: str) -> re.Pattern[str]:
    return re.compile(rf"\s(?:{'|'.join(names)})\s*=", re.IGNORECASE)


# (rule, pattern, message, exempt): a match is reported unless `exempt` also matches it.
MARKUP_RULES: list[Rule] = [
    (
        "zoom-blocked",
        re.compile(
            r"maximum-scale\s*=\s*1(\.0)?\b|user-scalable\s*=\s*(no|0)", re.IGNORECASE
        ),
        "viewport blocks zoom (WCAG 1.4.4)",
        None,
    ),
    (
        "positive-tabindex",
        re.compile(r"tabindex\s*=\s*[\"'{]?\s*[1-9]", re.IGNORECASE),
        "positive tabindex reorders focus (WCAG 2.4.3)",
        None,
    ),
    (
        "click-on-noninteractive",
        re.compile(
            r"<(div|span|li|td|img)\b[^>]*\s(onclick|@click|v-on:click|onClick|hx-(get|post))\s*=",
            re.IGNORECASE,
        ),
        "click handler on a non-interactive element; use <button> or <a href> (WCAG 2.1.1, 4.1.2)",
        None,
    ),
    ("img-no-alt", tag("img"), "<img> without alt (WCAG 1.1.1)", attr("alt")),
    (
        "html-no-lang",
        tag("html"),
        "<html> without lang (WCAG 3.1.1)",
        attr("lang", "xml:lang"),
    ),
    (
        "outline-removed",
        re.compile(r"outline\s*:\s*(none|0)\b", re.IGNORECASE),
        "inline style removes the focus outline (WCAG 2.4.7)",
        None,
    ),
    (
        "new-window",
        re.compile(r"target\s*=\s*[\"']_blank", re.IGNORECASE),
        "opens a new window; say so in the link text",
        None,
    ),
    (
        "placeholder-only",
        tag("input"),
        "input with placeholder but no id or aria-label, so likely unlabeled (WCAG 3.3.2)",
        re.compile(
            r"^(?!.*\splaceholder\s*=)|\s(id|aria-label|aria-labelledby)\s*=",
            re.IGNORECASE | re.DOTALL,
        ),
    ),
]

STYLE_RULES: list[Rule] = [
    (
        "raw-color",
        re.compile(r"(?<![\w&-])#[0-9a-f]{3,8}\b|\brgba?\(\s*\d", re.IGNORECASE),
        'raw color value; use color("<token>") so contrast grades hold',
        None,
    ),
    (
        "raw-size",
        re.compile(
            r"\b(font-size|margin[\w-]*|padding[\w-]*|gap|top|left|right|bottom)\s*:\s*[^;{]*\b([3-9]|\d{2,})px",
            re.IGNORECASE,
        ),
        "pixel spacing or type; use units() or size() tokens",
        None,
    ),
    (
        "raw-media",
        re.compile(r"@media[^{]*\b\d+px", re.IGNORECASE),
        'hard-coded breakpoint; use @include at-media("<breakpoint>")',
        None,
    ),
    (
        "outline-removed",
        re.compile(r"outline\s*:\s*(none|0)\b", re.IGNORECASE),
        "removes the focus outline (WCAG 2.4.7); use $theme-focus-* settings",
        None,
    ),
    (
        "usa-override",
        re.compile(r"^\s*\.usa-[\w-]+[^{]*\{", re.MULTILINE),
        "project styles override a USWDS selector; prefer a theme setting or a namespaced class",
        None,
    ),
    (
        "sass-import",
        re.compile(r"@import\s+[\"'][^\"']*uswds", re.IGNORECASE),
        "@import of USWDS is the v2 pattern; v3 uses @use/@forward",
        None,
    ),
]


def iter_files(root: Path) -> Iterator[Path]:
    for path in root.rglob("*"):
        if path.is_file() and not SKIP_DIRS.intersection(
            path.relative_to(root).parts[:-1]
        ):
            yield path


def strip_comments(text: str, ext: str) -> str:
    """Blank out comments while keeping offsets, so line numbers stay right."""
    patterns = (
        [r"<!--.*?-->"] if ext not in STYLE_EXT else [r"/\*.*?\*/", r"(?<!:)//[^\n]*"]
    )
    for pattern in patterns:
        text = re.sub(
            pattern, lambda m: re.sub(r"[^\n]", " ", m.group(0)), text, flags=re.DOTALL
        )
    return text


def scan_text(path: Path, text: str, rules: list[Rule], root: Path) -> Iterator[str]:
    for name, pattern, message, exempt in rules:
        for match in pattern.finditer(text):
            if exempt and exempt.search(match.group(0)):
                continue
            line = text.count("\n", 0, match.start()) + 1
            yield f"{path.relative_to(root)}:{line} [{name}] {message}"


def scan_package_json(path: Path, root: Path) -> Iterator[str]:
    text = path.read_text(encoding="utf-8", errors="replace")
    if re.search(r"\"uswds\"\s*:", text):
        yield f'{path.relative_to(root)} [uswds-v2] unscoped "uswds" is USWDS 2; v3 is @uswds/uswds'
    if "@trussworks/react-uswds" in text:
        yield f"{path.relative_to(root)} [react-uswds] check that uswds.min.js isn't also loaded (double init)"


def main() -> None:
    root = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
    hits: list[str] = []
    for path in iter_files(root):
        ext = path.suffix.lower()
        if path.name == "package.json":
            hits.extend(scan_package_json(path, root))
            continue
        rules = (
            MARKUP_RULES
            if ext in MARKUP_EXT
            else STYLE_RULES
            if ext in STYLE_EXT
            else None
        )
        if rules is None or path.name.endswith(".min.css"):
            continue
        text = strip_comments(path.read_text(encoding="utf-8", errors="replace"), ext)
        hits.extend(scan_text(path, text, rules, root))
    print("\n".join(hits) if hits else "No static findings.")
    print(
        f"\n{len(hits)} candidate(s). Static checks are a starting point; confirm each in the rendered page."
    )


if __name__ == "__main__":
    main()
