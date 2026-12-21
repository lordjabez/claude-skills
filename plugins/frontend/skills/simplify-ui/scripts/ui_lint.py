#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.10"
# dependencies = ["playwright>=1.49"]
# ///
"""List a rendered page's visible text and flag likely clutter and decoration.

Findings (all advisory):
  EMOJI     emoji in a heading or control, or standing in for an icon
  NESTED    a card (bordered, shadowed, or filled box) inside another card
  ANIMATE   an animation that never stops
  GRADIENT  a gradient fill
  BLUR      a blur or backdrop-blur filter
  EYEBROW   small text directly above a heading
  INTRO     a phrase or sentence directly below a heading
  ECHO      a heading that says the same thing as the button under it
  REPEAT    text beside a button or field that mostly repeats its label

FACTS counts the fonts, sizes, shadows, accent hues, and pills in use. TEXT
lists the visible text in document order, to mark as label, value, status, or
explanation. Exits 1 only when a page fails to load, never for findings.

One-time setup:  uv run --with playwright playwright install chromium

Usage: ui_lint.py URL_OR_FILE [...] [--width 1280] [--out DIR] [--no-text]
"""

from __future__ import annotations

import argparse
import re
import sys
import tempfile
from pathlib import Path
from typing import Any

from playwright.sync_api import Browser, Error, sync_playwright

# Runs in the page. Returns findings, facts, and the text inventory.
PROBE_JS = r"""
() => {
  const HEADING = 'h1,h2,h3,h4,h5,h6,[role=heading]';
  const CONTROL = 'button,a,summary,label,legend,select,nav,th,[role=button],[role=tab],[role=menuitem]';
  const BUTTON = 'button,summary,[role=button],input[type=submit],input[type=button]';
  const SKIP = new Set(['SCRIPT', 'STYLE', 'NOSCRIPT', 'TEMPLATE', 'OPTION']);
  const EMOJI = /\p{Emoji_Presentation}|\p{Emoji}\uFE0F/u;
  const clean = (s) => s.replace(/\s+/g, ' ').trim();
  const up = (el) => el.parentElement || (el.getRootNode() instanceof ShadowRoot ? el.getRootNode().host : null);
  const within = (el, sel) => {
    for (let n = el; n; n = up(n)) if (n.matches(sel)) return n;
    return null;
  };
  const path = (el) => {
    const parts = [];
    for (let n = el; n && parts.length < 3; n = up(n)) {
      let s = n.tagName.toLowerCase();
      if (n.id) { parts.unshift(s + '#' + n.id); break; }
      const cls = [...n.classList].slice(0, 2).join('.');
      parts.unshift(cls ? s + '.' + cls : s);
    }
    return parts.join(' > ');
  };

  // Any CSS color syntax to [r, g, b, a], by painting it.
  const ctx = Object.assign(document.createElement('canvas'), {width: 1, height: 1})
    .getContext('2d', {willReadFrequently: true});
  const cache = new Map();
  const rgba = (c) => {
    if (!cache.has(c)) {
      ctx.clearRect(0, 0, 1, 1);
      ctx.fillStyle = c;
      ctx.fillRect(0, 0, 1, 1);
      cache.set(c, [...ctx.getImageData(0, 0, 1, 1).data]);
    }
    return cache.get(c);
  };
  const paints = (c) => rgba(c)[3] > 8;

  const visible = (el) => {
    if (!el.checkVisibility({opacityProperty: true, visibilityProperty: true})) return false;
    const r = el.getBoundingClientRect();
    // Text for screen readers only is usually a clipped 1px box or parked off-screen.
    return r.width > 1 && r.height > 1 && r.right > 0 && r.bottom + scrollY > 0;
  };
  const els = [];
  const collect = (root) => {
    for (const el of root.children) {
      if (SKIP.has(el.tagName)) continue;
      if (el.checkVisibility()) els.push(el);
      if (el.shadowRoot) collect(el.shadowRoot);
      if (!(el instanceof SVGElement)) collect(el);
    }
  };
  collect(document.body);
  const shown = els.filter(visible);

  const findings = [];
  const add = (rule, el, detail) => findings.push({rule, path: path(el), detail});

  // Text blocks: an inline element inside running text belongs to its parent's block.
  const ownText = (el) => [...el.childNodes].some(n => n.nodeType === 3 && n.textContent.trim());
  const blocks = [];
  const seen = new Set();
  const blockText = (el) => {
    let s = '';
    for (const n of el.childNodes) {
      if (n.nodeType === 3) s += n.textContent;
      else if (n.nodeType === 1 && !SKIP.has(n.tagName) && getComputedStyle(n).display === 'inline'
               && !(n instanceof SVGElement) && visible(n)) s += blockText(n);
    }
    return s;
  };
  const isPill = (el, cs, r) => r.height < 40 && r.width < 240 && parseFloat(cs.borderTopLeftRadius) >= r.height / 2 - 1
    && (paints(cs.backgroundColor) || (parseFloat(cs.borderTopWidth) > 0 && paints(cs.borderTopColor)));
  for (const el of shown) {
    if (el instanceof SVGElement) continue;
    let text = '';
    let node = el;
    let kind = null;
    if (el.matches('input,textarea,select')) {
      if (el.matches('[type=hidden],[type=checkbox],[type=radio],[type=password],[type=range],[type=color]')) continue;
      if (el.matches('select')) { text = el.selectedOptions[0]?.textContent || ''; kind = 'select'; }
      else if (el.value) { text = el.value; kind = el.matches(BUTTON) ? 'button' : 'input'; }
      else { text = el.placeholder || ''; kind = 'placeholder'; }
    } else if (ownText(el)) {
      while (getComputedStyle(node).display === 'inline' && up(node) && ownText(up(node))) node = up(node);
      if (seen.has(node)) continue;
      seen.add(node);
      text = blockText(node);
    }
    text = clean(text);
    if (!text) continue;
    const cs = getComputedStyle(node);
    const heading = within(node, HEADING);
    const button = within(node, BUTTON);
    if (!kind) {
      kind = heading ? heading.tagName.toLowerCase() : button ? 'button' : within(node, 'a') ? 'link'
        : within(node, 'label,legend') ? 'label' : within(node, 'th') ? 'th' : within(node, 'td') ? 'td' : 'text';
      if (!heading && !button && isPill(node, cs, node.getBoundingClientRect())) kind += ' pill';
    }
    if (button && (button.disabled || button.getAttribute('aria-disabled') === 'true')) kind += ' disabled';
    blocks.push({node, text, kind, heading, button, size: parseFloat(cs.fontSize), rect: node.getBoundingClientRect()});
  }

  const words = (s) => s.split(/\s+/).filter(w => /[\p{L}\p{N}]/u.test(w));
  const STOP = new Set('a an and are as at be by can for from how if in is it of on or our that the this to us we when will with you your'.split(' '));
  const stems = (s) => new Set(words(s.toLowerCase()).map(w => w.replace(/[^\p{L}\p{N}]/gu, ''))
    .filter(w => w && !STOP.has(w)).map(w => w.replace(/(ing|ed|es|s|e)$/, '')));
  const aligned = (a, b) => Math.abs(a.left - b.left) < 40
    || Math.abs((a.left + a.right) / 2 - (b.left + b.right) / 2) < 8;
  const plain = (b) => /^(text|label)( pill)?$/.test(b.kind) && !within(b.node, '[role=alert],[role=status],[aria-live]');

  blocks.forEach((b, i) => {
    if (EMOJI.test(b.text) && (within(b.node, HEADING + ',' + CONTROL) || words(b.text).length === 0)) {
      add('EMOJI', b.node, b.text.slice(0, 60));
    }
    const prev = blocks[i - 1];
    const next = blocks[i + 1];
    if (b.heading) {
      if (prev && plain(prev) && prev.size < b.size * 0.8 && prev.text.length < 60
          && aligned(prev.rect, b.rect) && prev.rect.bottom <= b.rect.top + 2 && b.rect.top - prev.rect.bottom < 24) {
        add('EYEBROW', prev.node, `"${prev.text}" above "${b.text.slice(0, 50)}"`);
      }
      if (next && plain(next) && words(next.text).length >= 4 && aligned(next.rect, b.rect)
          && next.rect.top >= b.rect.bottom - 2 && next.rect.top - b.rect.bottom < 32) {
        add('INTRO', next.node, `"${next.text.slice(0, 100)}" below "${b.text.slice(0, 50)}"`);
      }
      const echo = blocks.slice(i + 1, i + 3).find(n => n.button);
      if (echo && echo.text.toLowerCase() === b.text.toLowerCase()) add('ECHO', b.node, `"${b.text}" above a button with the same words`);
    }
    if (b.button || b.kind.startsWith('label')) {
      const label = stems(b.text);
      for (const n of [prev, next]) {
        if (!n || n.heading || n.button || !n.kind.startsWith('text') && !n.kind.startsWith('label')) continue;
        if (n === prev && !b.button) continue;  // a field's hint follows its label
        const gap = Math.max(n.rect.top - b.rect.bottom, b.rect.top - n.rect.bottom, 0);
        const said = stems(n.text);
        const shared = [...label].filter(w => said.has(w)).length;
        if (gap < 24 && label.size && words(n.text).length >= 4 && shared / label.size >= 0.6) {
          add('REPEAT', n.node, `"${n.text.slice(0, 100)}" beside "${b.text.slice(0, 50)}"`);
        }
      }
    }
  });

  // Cards: boxes drawn with a border, shadow, or fill, big enough to hold content.
  const shadowed = (cs) => cs.boxShadow !== 'none' && !/inset/.test(cs.boxShadow)
    && (cs.boxShadow.match(/[a-z-]+\([^)]*\)/g) || []).some(paints);
  const isCard = (el) => {
    if (el instanceof SVGElement || el.matches('input,textarea,select,img,video,canvas,iframe,table,thead,tbody,tr,td,th,html,body') || within(el, BUTTON)) return false;
    const r = el.getBoundingClientRect();
    if (r.width < 100 || r.height < 56 || r.width >= innerWidth * 0.95) return false;
    const cs = getComputedStyle(el);
    const sides = ['Top', 'Right', 'Bottom', 'Left'].filter(s => parseFloat(cs[`border${s}Width`]) > 0
      && cs[`border${s}Style`] === 'solid' && paints(cs[`border${s}Color`])).length;
    return sides === 4 || shadowed(cs) || (paints(cs.backgroundColor) && parseFloat(cs.borderTopLeftRadius) > 0);
  };
  const cards = new Set(shown.filter(isCard));
  for (const el of cards) {
    let outer = up(el);
    while (outer && !cards.has(outer)) outer = up(outer);
    if (outer) add('NESTED', el, `inside ${path(outer)}`);
  }

  const targets = new Set(shown);
  for (const a of document.getAnimations()) {
    const el = a.effect?.target;
    if (a.playState === 'running' && a.effect.getComputedTiming().iterations === Infinity && el && targets.has(el)) {
      add('ANIMATE', el, `${a.animationName || a.id || 'script animation'}${a.effect.pseudoElement || ''} never stops`);
    }
  }

  // Styles, including those on pseudo-elements.
  const sizes = new Map(), fonts = new Map(), shadows = new Map(), hues = new Map(), pills = new Map();
  const count = (m, k) => m.set(k, (m.get(k) || 0) + 1);
  const accent = (c) => {
    const [r, g, b, a] = rgba(c).map(v => v / 255);
    const max = Math.max(r, g, b), min = Math.min(r, g, b), d = max - min;
    if (a < 0.2 || d < 0.25) return;  // neutral, pale tint, or nearly transparent
    const h = 60 * (max === r ? ((g - b) / d + 6) % 6 : max === g ? (b - r) / d + 2 : (r - g) / d + 4);
    const names = ['red', 'orange', 'yellow', 'lime', 'green', 'teal', 'cyan', 'azure', 'blue', 'violet', 'magenta', 'rose'];
    count(hues, names[Math.round(h / 30) % 12]);
  };
  for (const el of shown) {
    for (const pseudo of [null, '::before', '::after']) {
      const cs = getComputedStyle(el, pseudo);
      if (pseudo && (cs.content === 'none' || cs.content === 'normal' || cs.display === 'none')) continue;
      const at = pseudo || '';
      if (pseudo && EMOJI.test(cs.content)) add('EMOJI', el, `${at} ${cs.content}`);
      const gradient = cs.backgroundImage.match(/[a-z-]*gradient\(/);
      if (gradient) add('GRADIENT', el, `${at}${at && ' '}${gradient[0].slice(0, -1)}`);
      if (/blur\(/.test(cs.backdropFilter || '')) add('BLUR', el, `${at}${at && ' '}backdrop-filter`);
      if (/blur\(/.test(cs.filter)) add('BLUR', el, `${at}${at && ' '}filter`);
      if (shadowed(cs)) count(shadows, cs.boxShadow);
      accent(cs.backgroundColor);
      if (parseFloat(cs.borderTopWidth) > 0 && cs.borderTopStyle !== 'none') accent(cs.borderTopColor);
    }
  }
  for (const b of blocks) {
    if (b.kind.endsWith('pill') && /\p{L}{3}/u.test(b.text)) count(pills, b.text);
    const cs = getComputedStyle(b.node);
    count(sizes, parseFloat(cs.fontSize));
    count(fonts, cs.fontFamily.split(',')[0].replace(/["']/g, ''));
    accent(cs.color);
  }
  const top = (m) => [...m].sort((a, b) => b[1] - a[1]).map(([k, n]) => `${k} (${n})`);
  return {
    findings,
    facts: {
      fonts: top(fonts),
      sizes: [...sizes.keys()].sort((a, b) => a - b).map(s => `${+s.toFixed(1)}px`),
      shadows: shadows.size,
      hues: top(hues),
      pills: top(pills),
      cards: cards.size,
    },
    text: blocks.map(b => ({kind: b.kind, path: path(b.node), text: b.text})),
  };
}
"""

MAX_SHOT_HEIGHT = 3000  # taller images shrink too much to read
CELLS_SHOWN = 3  # table cells sharing a place in the page: show this many
OTHERS_SHOWN = 12  # anything else, where each item is more likely to be distinct


def collapse(items: list[dict[str, str]], key: tuple[str, ...]) -> list[tuple[dict[str, str], int]]:
    """Keep the first few items sharing a key. The last one kept carries the count left out."""
    groups: dict[tuple[str, ...], list[int]] = {}
    for i, item in enumerate(items):
        groups.setdefault(tuple(item[k] for k in key), []).append(i)
    kept: dict[int, int] = {}
    for idx in groups.values():
        cell = items[idx[0]].get("kind", "").startswith("td")
        shown = idx[: CELLS_SHOWN if cell else OTHERS_SHOWN]
        kept.update(dict.fromkeys(shown, 0))
        kept[shown[-1]] = len(idx) - len(shown)
    return [(items[i], kept[i]) for i in sorted(kept)]


def more(n: int) -> str:
    return f"  (+{n} more like this)" if n else ""


def to_url(target: str) -> str:
    return target if "://" in target else Path(target).resolve(strict=True).as_uri()


def lint(browser: Browser, target: str, out: Path, args: argparse.Namespace) -> None:
    context = browser.new_context(viewport={"width": args.width, "height": 900})
    try:
        page = context.new_page()
        page.goto(to_url(target), wait_until="load", timeout=30_000)
        try:
            page.wait_for_load_state("networkidle", timeout=5_000)
        except Error:
            pass  # pages that poll never go idle
        facts: dict[str, Any] = page.evaluate(PROBE_JS)
        slug = re.sub(r"[^a-z0-9]+", "-", target.split("://")[-1].lower()).strip("-")[-80:]
        shot = out / f"{slug}-{args.width}.png"
        height = min(page.evaluate("document.documentElement.scrollHeight"), MAX_SHOT_HEIGHT)
        page.screenshot(path=str(shot), full_page=True, clip={"x": 0, "y": 0, "width": args.width, "height": height})
    finally:
        context.close()

    print(f"\n== {target} @ {args.width}px  (screenshot: {shot})")
    for f, n in collapse(sorted(facts["findings"], key=lambda f: f["rule"]), ("rule", "path")):
        print(f"  {f['rule']:<9} {f['path']}  {f['detail']}{more(n)}")
    if not facts["findings"]:
        print("  no findings")
    s = facts["facts"]
    print(
        f"  FACTS     fonts: {', '.join(s['fonts']) or 'none'}; {len(s['sizes'])} text sizes: "
        f"{', '.join(s['sizes'])}; {s['shadows']} shadow styles; {s['cards']} cards; "
        f"accent hues: {', '.join(s['hues']) or 'none'}; "
        f"pills: {', '.join(s['pills'][:OTHERS_SHOWN]) or 'none'}"
    )
    if not args.no_text:
        print("  TEXT")
        for t, n in collapse(facts["text"], ("kind", "path")):
            print(f"    [{t['kind']}] {t['text']}{more(n)}")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("targets", nargs="+", metavar="URL_OR_FILE")
    ap.add_argument("--width", type=int, default=1280, help="viewport width in CSS px")
    ap.add_argument("--out", type=Path, help="screenshot directory (default: a new temp directory)")
    ap.add_argument("--no-text", action="store_true", help="leave out the text inventory")
    args = ap.parse_args()

    if args.out is None:
        args.out = Path(tempfile.mkdtemp(prefix="ui-lint-"))
    args.out.mkdir(parents=True, exist_ok=True)
    failed = False
    with sync_playwright() as pw:
        try:
            browser = pw.chromium.launch()
        except Error as e:
            print(f"Cannot launch Chromium: {e}\nRun: uv run --with playwright playwright install chromium", file=sys.stderr)
            return 1
        for target in args.targets:
            try:
                lint(browser, target, args.out, args)
            except (Error, OSError) as e:
                print(f"\n== {target}\n  FAILED    {str(e).splitlines()[0]}", file=sys.stderr)
                failed = True
        browser.close()
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
