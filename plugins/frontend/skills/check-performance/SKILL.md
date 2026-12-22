---
name: check-performance
description: >-
  Measures the loading and rendering performance of a web front-end for
  low-bandwidth connections and low-power devices, such as a cheap Android phone
  on a weak mobile connection. Runs Lighthouse from the command line under the
  default mobile profile and a stricter low-end profile, three runs per page
  with the median reported, then summarizes LCP, FCP, TBT, CLS, Speed Index,
  page weight, JavaScript weight, and the top fixes against budgets. Also uses
  the PageSpeed Insights API for public URLs (adds Chrome UX Report field data)
  and covers testing on a real phone over USB. Use when a developer asks to
  test, audit, profile, benchmark, or speed up a page or site, asks about
  Lighthouse, Core Web Vitals, PageSpeed, slow load, page weight, bundle size,
  jank, or "does it work on slow phones or bad connections", or sets performance
  budgets, even if the word "performance" never appears.
allowed-tools: Bash(${CLAUDE_SKILL_DIR}/scripts/perf_report.py *)
---

# Check Performance

Public-sector audiences include people on old phones and weak connections, so
the target is the slow end of the audience, not a developer laptop. Lab runs
approximate that, field data confirms it, and a real device settles it.
Budget numbers, their sources, and the exact throttling values are in
[reference.md](reference.md). Open it when a number needs justifying, when
choosing throttling, or before using PageSpeed Insights.

## 1. Scope

- Pick one representative page per template: home, a content page, the
  heaviest form, a data table, the page most users land on. Say it's a sample.
- Test a production-like build: minified, compressed (gzip or brotli), with
  cache headers. A dev server shows bundler overhead, not what users get.
- Needs Node and a Chrome install. Lighthouse finds Chrome on its own; if it
  can't, set `CHROME_PATH` to the binary.

## 2. Local runs (pre-production)

Run each page three times per profile, because a single Lighthouse run varies
by tens of percent. The script takes the median.

Reports go to a temporary directory outside the project so they never get
committed:

```bash
OUT="$(mktemp -d)"
URL=http://localhost:8080/
for i in 1 2 3; do
  # default mobile profile
  npx lighthouse@13 "$URL" --only-categories=performance --quiet \
    --chrome-flags="--headless=new" --output=json --output-path="$OUT/default-$i.json"
  # low-end profile
  npx lighthouse@13 "$URL" --only-categories=performance --quiet \
    --chrome-flags="--headless=new" --output=json --output-path="$OUT/lowend-$i.json" \
    --throttling.rttMs=300 --throttling.throughputKbps=700 --throttling.cpuSlowdownMultiplier=6
done
```

Use distinct output names per page (`home-default-1.json`); the script groups
reports by final URL and throttling, so a mixed folder is fine.

- **Default profile** simulates a Moto G Power (2022) at 412x823, 150 ms RTT,
  about 1.6 Mbps, and a 4x CPU slowdown. This is Lighthouse's "mid-tier phone
  on slow 4G" and is what PageSpeed Insights also uses.
- **Low-end profile** keeps the same device and uses 300 ms RTT, 700 kbps, and
  a 6x CPU slowdown: a 3G-class connection and a phone below mid-tier. It is a
  stress test. Why these numbers, and how to calibrate, is in reference.md.

The commands pin Lighthouse 13, which these profiles were verified against;
keep one version when comparing runs over time, and compare only runs from the same machine, since CPU speed of the host
shifts every number.

## 3. Summarize

```bash
"${CLAUDE_SKILL_DIR}/scripts/perf_report.py" "$OUT"/*.json
```

For each page and profile it prints the median of LCP, FCP, TBT, CLS, Speed
Index, total and JavaScript transfer, and request count, marks values over
budget, and lists the top findings by estimated savings. It is advisory and
always exits 0. Read the numbers, then open the HTML report
(`--output=html`) for the finding that matters most.

## 4. Public URLs: PageSpeed Insights

Only for sites already public. PSI makes Google fetch the URL, so do not send
internal, staging, or pre-release URLs without the developer's OK.

```bash
curl -sG https://www.googleapis.com/pagespeedonline/v5/runPagespeed \
  --data-urlencode "url=$URL" -d strategy=mobile -d category=performance -o "$OUT/psi.json"
"${CLAUDE_SKILL_DIR}/scripts/perf_report.py" "$OUT/psi.json"
```

The response has Lighthouse lab data plus Chrome UX Report field data when the
page or origin has enough traffic. Lab data is one synthetic load; field data
is what real users on real devices saw over 28 days, and it is the only source
of INP. When they disagree, trust field data and use the lab to find causes.

An API key is optional but the anonymous quota is often exhausted (HTTP 429).
Read a key from an environment variable (`$PSI_API_KEY`) or the macOS keychain
(`security find-generic-password -s psi-api-key -w`). Never write the key to a
file or the repo, and never echo it or show it in output. Pass it as a
header read from stdin so it stays off the command line; setup and the exact
command are in reference.md.

## 5. Budgets

| Metric | Budget |
| --- | --- |
| LCP | 2.5 s or less |
| INP (field only) | 200 ms or less |
| CLS | 0.1 or less |
| TBT (lab proxy for INP) | under 200 ms |
| FCP | 1.8 s or less |
| Speed Index | 3.4 s or less |
| Total transfer | 2.0 MiB (1.2 MiB for a JS-heavy app) |
| JavaScript transfer | 0.3 MiB (0.62 MiB for a JS-heavy app) |

Core Web Vitals are judged at the 75th percentile of real loads. Judge the
default profile against these numbers as written, and read the low-end profile
as headroom: how far past the budget the page falls for the weakest phones.
Sources and quotes for every number are in reference.md.

## 6. Real device (final check)

Emulation cannot match a real low-end phone's CPU, memory, or thermals. When a
device is available, connect it over USB and use Chrome's remote debugging
(`chrome://inspect`) to run the Performance panel or Lighthouse against it.
Steps and commands are in reference.md. Report the phone model, Android and
Chrome versions, and network alongside the numbers.

## 7. Fixes

Work down the findings in order of estimated savings, and re-measure after each.

| Finding | Action |
| --- | --- |
| Reduce JavaScript execution time, large JS transfer, high TBT | Ship less: drop dependencies, split by route, defer what isn't needed for first view. Often the cheapest fix is a lower complexity level (server-rendered pages with a little progressive enhancement). Use the `choose-frontend-complexity` skill for that decision before optimizing a heavy SPA. |
| Render-blocking requests | Inline critical CSS or keep one small stylesheet; load the rest with `media` attributes or after first paint; add `defer` to scripts. |
| Image delivery, large LCP image | Resize to display size, use AVIF or WebP, add `srcset` and `sizes`, `loading="lazy"` below the fold only, never on the LCP image, and `fetchpriority="high"` on it. |
| Web fonts | Prefer system fonts; otherwise self-host WOFF2, subset, limit weights, use `font-display: swap` and preload the one critical file. |
| Third-party scripts | Remove, replace with a static alternative, or load after first paint. Each adds connections, bytes, and main-thread work. |
| CLS from unsized media or late content | Set `width` and `height` (or `aspect-ratio`) on images, video, and iframes; reserve space for banners and embeds; don't inject content above existing content. |
| Cache lifetimes, no compression | Serve fingerprinted assets with `Cache-Control: max-age=31536000, immutable`, and enable brotli or gzip. |
| Request count and connection setup | Serve assets from the same origin, preconnect only to origins that are needed, use HTTP/2 or HTTP/3. |

## Failure modes

- **Chrome not found.** Set `CHROME_PATH`, or install Chrome. In containers add
  `--chrome-flags="--headless=new --no-sandbox"`.
- **Variance.** One run is not evidence. Use three or more and compare medians;
  close other heavy apps. A spread over about 20% means the host is noisy.
- **Dev server.** Unminified, uncompressed assets with no cache headers inflate
  every number and create findings (caching, minify) that don't exist in
  production. Build first and serve the production output.
- **Localhost without throttling.** Running Lighthouse with
  `--throttling-method=provided` on localhost measures a fast machine on a
  zero-latency network. Keep the simulated throttling flags.
- **Localhost caveats even when throttled.** No TLS, no CDN, and a server that
  may lack compression. Check headers with `curl -sI` before trusting transfer
  sizes.
- **PSI 429 "Quota exceeded".** Use an API key, or run Lighthouse locally.
- **Empty field data.** The URL has too little traffic. PSI falls back to the
  origin; if that is empty too, there is no field data, so rely on lab runs and
  a real device.
- **Pages behind a login.** Lighthouse sees the login page. Ask the developer
  for a local instance that serves the page without one, using invented data.
  Don't use `--extra-headers` for a cookie or token: Lighthouse sends it to
  every host the page loads from, CDNs and analytics included.
- **Leftover reports.** Delete `$OUT` when done; reports embed page content
  and screenshots.
- **Chasing the score.** The 0 to 100 score hides which metric moved. Fix
  against the metric budgets.
