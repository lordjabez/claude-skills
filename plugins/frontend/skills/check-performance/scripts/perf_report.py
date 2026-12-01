#!/usr/bin/env python3
"""Summarize Lighthouse JSON reports (and PageSpeed Insights responses) against budgets.

Advisory: prints one table per page and profile using the median of the runs
given, flags values over budget with "OVER", and always exits 0. Stdlib only.
Budget numbers and their sources are in ../reference.md.

Usage: perf_report.py report.json [report.json ...]
Each file is a Lighthouse report (--output=json) or a PSI v5 API response.
Runs are grouped by final URL and by throttling settings.
"""

from __future__ import annotations

import json
import statistics
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

KIB = 1024

# metric audit id: (label, unit, budget). Sources in reference.md.
METRICS: dict[str, tuple[str, str, float]] = {
    "largest-contentful-paint": ("LCP", "ms", 2500),
    "first-contentful-paint": ("FCP", "ms", 1800),
    "total-blocking-time": ("TBT", "ms", 200),
    "cumulative-layout-shift": ("CLS", "", 0.1),
    "speed-index": ("Speed Index", "ms", 3400),
}
# resource-summary type: (label, budget in bytes or None when no sourced budget)
TRANSFER: dict[str, tuple[str, float | None]] = {
    "total": ("Total transfer", 2.0 * KIB * KIB),
    "script": ("JS transfer", 0.3 * KIB * KIB),
}
# CrUX field metric: (label, unit, good threshold, scale divisor for the percentile)
FIELD: dict[str, tuple[str, str, float, float]] = {
    "LARGEST_CONTENTFUL_PAINT_MS": ("LCP", "ms", 2500, 1),
    "INTERACTION_TO_NEXT_PAINT": ("INP", "ms", 200, 1),
    "CUMULATIVE_LAYOUT_SHIFT_SCORE": ("CLS", "", 0.1, 100),
    "FIRST_CONTENTFUL_PAINT_MS": ("FCP", "ms", 1800, 1),
}
SKIP_FINDINGS = {*METRICS, "interactive", "max-potential-fid", "network-requests"}
TOP_N = 5

Run = dict[str, Any]


def load_runs(paths: list[str]) -> list[Run]:
    """Return one normalized dict per readable report; warn about the rest."""
    runs: list[Run] = []
    for p in paths:
        try:
            raw = json.loads(Path(p).read_text())
        except (OSError, ValueError) as exc:
            print(f"warning: skipping {p}: {exc}", file=sys.stderr)
            continue
        if "error" in raw and "lighthouseResult" not in raw:
            msg = raw["error"].get("message", "unknown error")
            print(f"warning: {p} is an API error: {msg}", file=sys.stderr)
            continue
        psi = "lighthouseResult" in raw
        lh = raw["lighthouseResult"] if psi else raw
        if "audits" not in lh:
            print(f"warning: skipping {p}: no audits", file=sys.stderr)
            continue
        runs.append(
            {
                "file": p,
                "psi": psi,
                "url": lh.get("finalDisplayedUrl")
                or lh.get("finalUrl")
                or lh.get("requestedUrl", "?"),
                "version": lh.get("lighthouseVersion", "?"),
                "throttling": lh.get("configSettings", {}).get("throttling"),
                "audits": lh["audits"],
                "field": raw.get("loadingExperience", {}).get("metrics", {}),
                "origin_field": raw.get("originLoadingExperience", {}).get(
                    "metrics", {}
                ),
            }
        )
    return runs


def profile_name(run: Run) -> str:
    """Name the throttling profile so runs with the same settings group together."""
    if run["psi"]:
        return "PSI mobile (Google's servers)"
    t = run["throttling"]
    if not t:
        return "unknown throttling"
    rtt, kbps, cpu = (
        t.get("rttMs"),
        t.get("throughputKbps"),
        t.get("cpuSlowdownMultiplier"),
    )
    label = f"rtt {rtt:g} ms, {kbps:g} kbps, cpu {cpu:g}x"
    if (rtt, cpu) == (150, 4):
        return f"default mobile ({label})"
    return f"custom ({label})"


def metric_value(run: Run, audit_id: str) -> float | None:
    value = run["audits"].get(audit_id, {}).get("numericValue")
    return float(value) if isinstance(value, (int, float)) else None


def transfer_value(run: Run, kind: str) -> tuple[float | None, int | None]:
    items = (
        run["audits"].get("resource-summary", {}).get("details", {}).get("items", [])
    )
    for item in items:
        if item.get("resourceType") == kind:
            return float(item.get("transferSize", 0)), int(item.get("requestCount", 0))
    return None, None


def median(values: list[float]) -> float | None:
    return statistics.median(values) if values else None


def fmt(value: float | None, unit: str) -> str:
    if value is None:
        return "n/a"
    if unit == "ms":
        return f"{value:,.0f} ms"
    return f"{value:.3f}"


def fmt_bytes(value: float | None) -> str:
    return "n/a" if value is None else f"{value / KIB:,.0f} KiB"


def flag(value: float | None, budget: float | None) -> str:
    if value is None or budget is None:
        return ""
    return "OVER" if value > budget else "ok"


def findings(group: list[Run]) -> list[tuple[float, str, str]]:
    """Failing non-metric audits ranked by the largest estimated saving (ms)."""
    best: dict[str, tuple[float, str, str]] = {}
    for run in group:
        for audit_id, audit in run["audits"].items():
            score = audit.get("score")
            if audit_id in SKIP_FINDINGS or score is None or score >= 0.9:
                continue
            if audit.get("scoreDisplayMode") not in (
                "metricSavings",
                "binary",
                "numeric",
            ):
                continue
            ms = audit.get("details", {}).get("overallSavingsMs") or 0
            ms = max([ms, *(audit.get("metricSavings") or {}).values()])
            detail = audit.get("displayValue") or ""
            best[audit_id] = max(
                best.get(audit_id, (0, "", "")),
                (float(ms), audit.get("title", audit_id), detail),
            )
    return sorted(best.values(), key=lambda f: f[0], reverse=True)[:TOP_N]


def print_group(url: str, profile: str, group: list[Run]) -> None:
    print(
        f"\n{url}\n  profile: {profile}\n  runs: {len(group)} (Lighthouse {group[0]['version']}), medians below"
    )
    if len(group) < 3 and not group[0]["psi"]:
        print(
            "  note: fewer than 3 runs; single runs vary, take the median of at least 3"
        )
    rows: list[tuple[str, str, str, str]] = []
    for audit_id, (label, unit, budget) in METRICS.items():
        med = median([v for r in group if (v := metric_value(r, audit_id)) is not None])
        rows.append((label, fmt(med, unit), fmt(budget, unit), flag(med, budget)))
    for kind, (label, byte_budget) in TRANSFER.items():
        size = median(
            [v for r in group if (v := transfer_value(r, kind)[0]) is not None]
        )
        rows.append(
            (label, fmt_bytes(size), fmt_bytes(byte_budget), flag(size, byte_budget))
        )
    reqs = median(
        [float(v) for r in group if (v := transfer_value(r, "total")[1]) is not None]
    )
    rows.append(("Requests", "n/a" if reqs is None else f"{reqs:.0f}", "no budget", ""))
    width = max(len(r[0]) for r in rows)
    print(f"  {'metric'.ljust(width)}  {'median':>12}  {'budget':>10}")
    for label, med_s, budget_s, status in rows:
        print(f"  {label.ljust(width)}  {med_s:>12}  {budget_s:>10}  {status}")
    top = findings(group)
    if top:
        print("  top findings by estimated savings:")
        for ms, title, detail in top:
            est = f"~{ms:,.0f} ms" if ms else "no timing estimate"
            print(f"    {est:>18}  {title}" + (f" ({detail})" if detail else ""))


def print_field(url: str, run: Run) -> None:
    for scope, metrics in (("page", run["field"]), ("origin", run["origin_field"])):
        if not metrics:
            continue
        print(
            f"\n{url}\n  field data (Chrome UX Report, {scope}, 75th percentile, last 28 days)"
        )
        for key, (label, unit, good, divisor) in FIELD.items():
            m = metrics.get(key)
            if not m or "percentile" not in m:
                continue
            p75 = m["percentile"] / divisor
            print(
                f"    {label:<4} {fmt(p75, unit):>10}  good <= {fmt(good, unit)}  {flag(p75, good)}  [{m.get('category', '?')}]"
            )
    if not run["field"] and not run["origin_field"]:
        print(
            f"\n{url}\n  field data: none (not enough traffic for the Chrome UX Report)"
        )


def main(argv: list[str]) -> int:
    if not argv:
        print(__doc__)
        return 0
    runs = load_runs(argv)
    if not runs:
        print("no usable reports")
        return 0
    groups: dict[tuple[str, str], list[Run]] = defaultdict(list)
    for run in runs:
        groups[(run["url"], profile_name(run))].append(run)
    for (url, profile), group in groups.items():
        print_group(url, profile, group)
    for (url, _), group in groups.items():
        if group[0]["psi"]:
            print_field(url, group[-1])
    print("\nbudgets: see reference.md; lab numbers only approximate real devices")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
