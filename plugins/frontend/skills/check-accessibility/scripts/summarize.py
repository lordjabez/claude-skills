#!/usr/bin/env python3
"""Collapse pa11y and axe-core JSON output into one findings table grouped by rule.

Advisory: prints Markdown and always exits 0. Stdlib only.

Each argument is a JSON file, optionally prefixed with a label: `LABEL=FILE`.
A label has the form `<page>@<viewport>` (for example `/pricing@320=out.json`).
Accepted file formats:
  - pa11y --reporter json output (a list of issues; runner axe and/or htmlcs). Needs a label.
  - axe-states.cjs output (a list of {page, viewport, violations, incomplete}). Labels are optional.

Usage: summarize.py [LABEL=]FILE...
"""

from __future__ import annotations

import json
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

IMPACT_ORDER = ["critical", "serious", "moderate", "minor", "unrated"]

# pa11y's axe output carries no WCAG tags, so map the common rule ids to a success criterion.
# Rules missing here are reported as "best practice / unmapped".
AXE_SC: dict[str, str] = {
    "image-alt": "1.1.1",
    "input-image-alt": "1.1.1",
    "role-img-alt": "1.1.1",
    "svg-img-alt": "1.1.1",
    "object-alt": "1.1.1",
    "area-alt": "1.1.1",
    "video-caption": "1.2.2",
    "audio-caption": "1.2.1",
    "definition-list": "1.3.1",
    "dlitem": "1.3.1",
    "list": "1.3.1",
    "listitem": "1.3.1",
    "th-has-data-cells": "1.3.1",
    "td-headers-attr": "1.3.1",
    "scope-attr-valid": "1.3.1",
    "table-duplicate-name": "1.3.1",
    "autocomplete-valid": "1.3.5",
    "avoid-inline-spacing": "1.4.12",
    "meta-viewport": "1.4.4",
    "color-contrast": "1.4.3",
    "link-in-text-block": "1.4.1",
    "scrollable-region-focusable": "2.1.1",
    "frame-focusable-content": "2.1.1",
    "bypass": "2.4.1",
    "skip-link": "2.4.1",
    "frame-title": "4.1.2",
    "document-title": "2.4.2",
    "link-name": "2.4.4",
    "tabindex": "2.4.3",
    "focus-order-semantics": "2.4.3",
    "heading-order": "best practice",
    "page-has-heading-one": "best practice",
    "region": "best practice",
    "landmark-one-main": "best practice",
    "html-has-lang": "3.1.1",
    "html-lang-valid": "3.1.1",
    "valid-lang": "3.1.2",
    "form-field-multiple-labels": "3.3.2",
    "label": "4.1.2",
    "select-name": "4.1.2",
    "button-name": "4.1.2",
    "input-button-name": "4.1.2",
    "aria-allowed-attr": "4.1.2",
    "aria-hidden-focus": "4.1.2",
    "aria-input-field-name": "4.1.2",
    "aria-required-attr": "4.1.2",
    "aria-required-children": "1.3.1",
    "aria-required-parent": "1.3.1",
    "aria-roles": "4.1.2",
    "aria-toggle-field-name": "4.1.2",
    "aria-valid-attr": "4.1.2",
    "aria-valid-attr-value": "4.1.2",
    "aria-dialog-name": "4.1.2",
    "duplicate-id": "4.1.1",
    "duplicate-id-aria": "4.1.2",
    "target-size": "2.5.8 (WCAG 2.2, outside 2.1 AA)",
}


@dataclass
class Finding:
    tool: str
    rule: str
    sc: str
    impact: str
    message: str
    places: set[tuple[str, int]] = field(default_factory=set)
    count: int = 0
    example: str = ""
    review: bool = False


def sc_from_tags(tags: list[str]) -> str:
    """axe tags such as 'wcag143' or 'wcag2411' become '1.4.3' or '2.4.11'."""
    found = [
        f"{m.group(1)}.{m.group(2)}.{m.group(3)}"
        for t in tags
        if (m := re.fullmatch(r"wcag(\d)(\d)(\d+)", t))
    ]
    return ", ".join(found) or "best practice / unmapped"


def sc_from_htmlcs(code: str) -> str:
    m = re.search(r"Guideline\d_\d\.(\d)_(\d)_(\d+)", code)
    return f"{m.group(1)}.{m.group(2)}.{m.group(3)}" if m else "unmapped"


def split_label(arg: str) -> tuple[str | None, str]:
    if "=" in arg:
        label, _, path = arg.rpartition("=")
        return label, path
    return None, arg


def parse_label(label: str | None, path: str) -> tuple[str, int]:
    if label and "@" in label:
        page, _, vp = label.rpartition("@")
        if vp.isdigit():
            return page, int(vp)
    return (label or Path(path).stem), 0


def add(
    findings: dict[tuple[str, str], Finding],
    key: tuple[str, str],
    make: Finding,
    place: tuple[str, int],
    example: str,
) -> None:
    f = findings.setdefault(key, make)
    f.places.add(place)
    f.count += 1
    f.example = f.example or example


def ingest_pa11y(
    issues: list[dict[str, Any]],
    place: tuple[str, int],
    findings: dict[tuple[str, str], Finding],
    versions: set[str],
) -> None:
    for i in issues:
        runner = i.get("runner", "htmlcs")
        extras = i.get("runnerExtras") or {}
        code = i.get("code", "?")
        if runner == "axe":
            if m := re.search(r"/axe/(\d+\.\d+)", extras.get("helpUrl", "")):
                versions.add(f"axe-core {m.group(1)}")
            make = Finding(
                "axe",
                code,
                AXE_SC.get(code, "best practice / unmapped"),
                extras.get("impact") or "unrated",
                extras.get("help", i.get("message", "")),
                review=bool(extras.get("needsFurtherReview")),
            )
            key = ("axe", code)
        else:
            versions.add("pa11y/HTML_CodeSniffer")
            kind = i.get("type", "error")
            make = Finding(
                "htmlcs",
                code,
                sc_from_htmlcs(code),
                "unrated",
                i.get("message", ""),
                review=(kind != "error"),
            )
            key = ("htmlcs", code)
        add(findings, key, make, place, str(i.get("context", ""))[:100])


def ingest_axe(
    entry: dict[str, Any],
    findings: dict[tuple[str, str], Finding],
    versions: set[str],
    place: tuple[str, int],
) -> None:
    if entry.get("axeVersion"):
        versions.add(f"axe-core {entry['axeVersion']}")
    for bucket, review in (("violations", False), ("incomplete", True)):
        for v in entry.get(bucket, []):
            make = Finding(
                "axe",
                v["id"],
                sc_from_tags(v.get("tags", [])),
                v.get("impact") or "unrated",
                v.get("help", ""),
                review=review,
            )
            nodes = v.get("nodes") or [{}]
            for n in nodes:
                add(
                    findings,
                    ("axe", v["id"]) if not review else ("axe-review", v["id"]),
                    make,
                    place,
                    str(n.get("html", ""))[:100],
                )


def render(
    findings: dict[tuple[str, str], Finding],
    places: set[tuple[str, int]],
    versions: set[str],
    skipped: list[str],
) -> str:
    rows = sorted(
        findings.values(),
        key=lambda f: (f.review, IMPACT_ORDER.index(f.impact) if f.impact in IMPACT_ORDER else 9, f.sc, f.rule),
    )
    out = ["## Automated findings", ""]
    pages = sorted({p for p, _ in places})
    vps = sorted({v for _, v in places if v})
    out.append(f"Tools: {', '.join(sorted(versions)) or 'unknown'}.")
    out.append(f"Pages tested ({len(pages)}): {', '.join(pages)}.")
    out.append(f"Viewports: {', '.join(f'{v}px' for v in vps) or 'not recorded'}.")
    for s in skipped:
        out.append(f"Skipped: {s}")
    out.append("")
    confirmed = [f for f in rows if not f.review]
    review = [f for f in rows if f.review]
    for title, group in (("Rule violations", confirmed), ("Needs manual review (tool could not decide)", review)):
        out.append(f"### {title}")
        out.append("")
        if not group:
            out.append("None reported by the tools run. This does not mean the pages conform.")
            out.append("")
            continue
        out.append("| Impact | WCAG 2.1 SC | Tool | Rule | Count | Where (page @ viewport) | Example |")
        out.append("| --- | --- | --- | --- | --- | --- | --- |")
        for f in group:
            where_pages: dict[str, list[int]] = {}
            for p, v in sorted(f.places):
                where_pages.setdefault(p, []).append(v)
            where = "; ".join(
                f"{p} @ {'/'.join(str(v) for v in vs if v) or '?'}" for p, vs in where_pages.items()
            )
            ex = f.example.replace("|", "\\|").replace("\n", " ")
            out.append(f"| {f.impact} | {f.sc} | {f.tool} | `{f.rule}` | {f.count} | {where} | `{ex}` |")
        out.append("")
    out.append(
        "Automated tools detect only a minority of WCAG failures. This list is evidence for "
        "review and never a statement of conformance. Keyboard, focus, zoom, text spacing, "
        "reading order, error handling, and screen reader behavior still need manual checks."
    )
    return "\n".join(out)


def main() -> None:
    findings: dict[tuple[str, str], Finding] = {}
    places: set[tuple[str, int]] = set()
    versions: set[str] = set()
    skipped: list[str] = []
    for arg in sys.argv[1:]:
        label, path = split_label(arg)
        try:
            data = json.loads(Path(path).read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as e:
            skipped.append(f"{path} ({type(e).__name__}); rerun that page, the tool may have failed to load it.")
            continue
        page, vp = parse_label(label, path)
        if isinstance(data, list) and data and "violations" in data[0]:
            for entry in data:
                place = (entry.get("page", page), int(entry.get("viewport", vp)))
                places.add(place)
                ingest_axe(entry, findings, versions, place)
        elif isinstance(data, list):
            places.add((page, vp))
            ingest_pa11y(data, (page, vp), findings, versions)
        else:
            skipped.append(f"{path} (unrecognized format)")
    if not (findings or places):
        print("No usable input. Usage: summarize.py [LABEL=]FILE...")
        return
    print(render(findings, places, versions, skipped))


if __name__ == "__main__":
    main()
