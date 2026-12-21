#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.10"
# dependencies = ["playwright>=1.49"]
# ///
"""Load URLs at common viewport widths and report mobile layout problems.

Per width it saves a full-page screenshot and reports horizontal overflow of
the document, elements extending past the viewport, a missing or
zoom-blocking viewport meta tag, and text rendered below the minimum size.
Advisory: exits 1 only when a page fails to load, never for layout findings.

One-time setup:  uv run --with playwright playwright install chromium

Usage: check_responsiveness.py URL [URL ...] [--widths 320,360] [--out DIR]
                           [--min-font 12] [--auth-header-env VAR]
"""

from __future__ import annotations

import argparse
import os
import re
import sys
import tempfile
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

from playwright.sync_api import Browser, Error, Page, sync_playwright

DEFAULT_WIDTHS = [320, 360, 375, 390, 414, 430, 768, 1024, 1280, 1536]
PHONE_MAX = 500
TABLET_MAX = 1100  # up to here, emulate a touch device

# Runs in the page. Returns layout facts for one rendered state.
PROBE_JS = r"""
([minFont, deviceWidth]) => {
  const root = document.documentElement;
  const meta = document.querySelector('meta[name="viewport"]');
  // With width=device-width, a phone browser still widens the layout viewport to
  // fit overflowing content (zooming out), which would hide the overflow. Measure
  // against the device width the page asked for, not the widened innerWidth.
  const deviceSized = !!meta && /width\s*=\s*device-width/i.test(meta.getAttribute('content') || '');
  const vw = deviceSized ? deviceWidth : window.innerWidth;
  const path = (el) => {
    const parts = [];
    for (let n = el; n && n.nodeType === 1 && parts.length < 4; n = n.parentElement) {
      let s = n.tagName.toLowerCase();
      if (n.id) { parts.unshift(s + '#' + n.id); break; }
      const cls = [...n.classList].slice(0, 2).join('.');
      if (cls) s += '.' + cls;
      parts.unshift(s);
    }
    return parts.join(' > ');
  };
  const clipped = (el) => {
    for (let p = el.parentElement; p && p !== document.body && p !== root; p = p.parentElement) {
      const ox = getComputedStyle(p).overflowX;
      if (ox !== 'visible') {
        const r = p.getBoundingClientRect();
        if (r.right <= vw + 1 && r.left >= -1) return true;
      }
    }
    return false;
  };
  const over = [];
  for (const el of document.body.querySelectorAll('*')) {
    const cs = getComputedStyle(el);
    if (cs.display === 'none' || cs.visibility === 'hidden') continue;
    const r = el.getBoundingClientRect();
    if (r.width === 0 || r.height === 0) continue;
    if ((r.right > vw + 1 || r.left < -1) && !clipped(el)) {
      over.push({el, left: Math.round(r.left), right: Math.round(r.right), width: Math.round(r.width)});
    }
  }
  const set = new Set(over.map(o => o.el));
  const offenders = over.filter(o => !set.has(o.el.parentElement))
    .sort((a, b) => b.right - a.right).slice(0, 12)
    .map(o => ({path: path(o.el), left: o.left, right: o.right, width: o.width}));
  const small = new Map();
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  for (let t = walker.nextNode(); t; t = walker.nextNode()) {
    const el = t.parentElement;
    if (!el || !t.textContent.trim() || ['SCRIPT', 'STYLE', 'NOSCRIPT'].includes(el.tagName)) continue;
    const cs = getComputedStyle(el);
    if (cs.display === 'none' || cs.visibility === 'hidden') continue;
    const size = parseFloat(cs.fontSize);
    if (size < minFont && el.getBoundingClientRect().width > 0) {
      const key = path(el);
      if (!small.has(key)) small.set(key, size);
    }
  }
  return {
    layoutWidth: vw,
    innerWidth: window.innerWidth,
    scrollWidth: Math.max(root.scrollWidth, window.innerWidth),
    viewportMeta: meta ? meta.getAttribute('content') : null,
    offenders,
    smallText: [...small].slice(0, 12).map(([path, size]) => ({path, size})),
  };
}
"""


def parse_viewport_meta(content: str | None) -> list[str]:
    """Return problems with a viewport meta content string."""
    if content is None:
        return ["no viewport meta: phones render at a 980px layout width"]
    props = {
        k.strip().lower(): v.strip().lower()
        for k, _, v in (p.partition("=") for p in content.split(",") if p.strip())
    }
    problems: list[str] = []
    if props.get("user-scalable") in {"no", "0"}:
        problems.append(f"zoom blocked: user-scalable={props['user-scalable']}")
    try:
        if float(props.get("maximum-scale", "10")) < 2:
            problems.append(f"zoom limited: maximum-scale={props['maximum-scale']}")
    except ValueError:
        problems.append(f"unparseable maximum-scale={props['maximum-scale']}")
    if "width" not in props:
        problems.append("viewport meta has no width=device-width")
    return problems


def origin(url: str) -> tuple[str, str | None, int | None]:
    parts = urlsplit(url)
    return parts.scheme, parts.hostname, parts.port or {"http": 80, "https": 443}.get(parts.scheme)


def authorize(page: Page, url: str, value: str) -> None:
    """Send an Authorization header to the origin of url and nowhere else.

    Playwright's own header options and routes carry the header through redirects
    to other origins. The browser's Fetch events pause every hop, so each is checked.
    """
    cdp = page.context.new_cdp_session(page)

    def handle(event: dict[str, Any]) -> None:
        request = event["request"]
        headers = {k: v for k, v in request["headers"].items() if k.lower() != "authorization"}
        if origin(request["url"]) == origin(url):
            headers["Authorization"] = value
        cdp.send(
            "Fetch.continueRequest",
            {"requestId": event["requestId"], "headers": [{"name": k, "value": v} for k, v in headers.items()]},
        )

    cdp.on("Fetch.requestPaused", handle)
    cdp.send("Fetch.enable", {"patterns": [{"urlPattern": "*"}]})


def check(browser: Browser, url: str, width: int, out: Path, args: argparse.Namespace) -> int:
    """Check one URL at one width. Returns the number of findings."""
    touch = width <= TABLET_MAX
    context = browser.new_context(
        viewport={"width": width, "height": 800 if width > PHONE_MAX else 740},
        device_scale_factor=2 if touch else 1,
        is_mobile=touch,
        has_touch=touch,
    )
    try:
        page = context.new_page()
        if args.auth_header_env:
            authorize(page, url, os.environ[args.auth_header_env])
        page.goto(url, wait_until="networkidle", timeout=30_000)
        facts: dict[str, Any] = page.evaluate(PROBE_JS, [args.min_font, width])
        slug = re.sub(r"[^a-z0-9]+", "-", (urlsplit(url).netloc + urlsplit(url).path).lower()).strip("-")
        shot = out / f"{slug}-{width}.png"
        page.screenshot(path=str(shot), full_page=True)
    finally:
        context.close()

    findings = 0
    print(f"\n== {url} @ {width}px  (screenshot: {shot})")
    if touch:
        for p in parse_viewport_meta(facts["viewportMeta"]):
            print(f"  VIEWPORT  {p}")
            findings += 1
        if facts["innerWidth"] != width:
            print(f"  NOTE      browser widened the layout to {facts['innerWidth']}px to fit content (zooms out)")
    if facts["scrollWidth"] > facts["layoutWidth"]:
        print(f"  OVERFLOW  document is {facts['scrollWidth']}px wide in a {facts['layoutWidth']}px viewport")
        findings += 1
    for o in facts["offenders"]:
        print(f"  WIDE      {o['path']}  left={o['left']} right={o['right']} width={o['width']}")
        findings += 1
    for s in facts["smallText"]:
        print(f"  SMALLTEXT {s['path']}  {s['size']:g}px")
        findings += 1
    if findings == 0:
        print("  no findings")
    return findings


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("urls", nargs="+")
    ap.add_argument("--widths", default=",".join(map(str, DEFAULT_WIDTHS)), help="comma-separated CSS px widths")
    ap.add_argument("--out", type=Path, help="screenshot directory (default: a new temp directory)")
    ap.add_argument("--min-font", type=float, default=12, help="flag rendered text below this px size")
    ap.add_argument("--auth-header-env", help="name of an env var holding an Authorization header value, sent only to each URL's own origin")
    args = ap.parse_args()

    widths = [int(w) for w in args.widths.split(",")]
    if args.out is None:
        args.out = Path(tempfile.mkdtemp(prefix="responsive-shots-"))
    args.out.mkdir(parents=True, exist_ok=True)
    failed = False
    with sync_playwright() as pw:
        try:
            browser = pw.chromium.launch()
        except Error as e:
            print(f"Cannot launch Chromium: {e}\nRun: uv run --with playwright playwright install chromium", file=sys.stderr)
            return 1
        for url in args.urls:
            for width in widths:
                try:
                    check(browser, url, width, args.out, args)
                except Error as e:
                    print(f"\n== {url} @ {width}px\n  FAILED    {str(e).splitlines()[0]}", file=sys.stderr)
                    failed = True
        browser.close()
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
