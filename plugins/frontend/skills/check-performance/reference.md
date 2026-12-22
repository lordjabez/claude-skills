# Performance reference

Open this when a budget number needs its source, when choosing throttling
values, or when reading PSI field data. Workflow is in [SKILL.md](SKILL.md).
Sources were read on 2026-11-30; the Lighthouse values were read from the
installed Lighthouse 13.6.0 (`lighthouse/core/config/constants.js` and the
Lantern constants in `@paulirish/trace_engine`).

## What Lighthouse simulates by default

A plain `npx lighthouse <url>` run uses the mobile preset:

| Setting | Value |
| --- | --- |
| Form factor and screen | mobile, 412x823 CSS px, device scale factor 1.75 |
| User agent | Moto G Power (2022), Android 11, Chrome UA string |
| Network (`mobileSlow4G`) | RTT 150 ms, throughput 1,638.4 kbps (about 1.6 Mbps) |
| CPU | `cpuSlowdownMultiplier` 4 |
| Method | `simulate` (Lantern) |

Lantern loads the page once without throttling, then models the network and
CPU slowdown mathematically. Lighthouse's `docs/throttling.md` describes the
network preset as "roughly the bottom 25% of 4G connections and top 25% of 3G
connections" and the 4x CPU multiplier as emulating "a mid-tier mobile
device". Under `simulate`, only `rttMs`, `throughputKbps`, and
`cpuSlowdownMultiplier` matter. The `requestLatencyMs` and `*ThroughputKbps`
settings apply to `devtools` throttling.

The 4x multiplier is calibrated against a reference host speed. Every report
records `environment.benchmarkIndex`, a rough measure of the host CPU. A fast
laptop scores far above a CI runner, so the same page gives different numbers
on different hosts. Compare runs only from the same machine.

## Low-end profile

```bash
--throttling.rttMs=300 --throttling.throughputKbps=700 --throttling.cpuSlowdownMultiplier=6
```

- **Network, 300 ms RTT and 700 kbps.** These are Lighthouse's own
  `mobileRegular3G` values. A comment beside them in the Lantern constants
  says they are "meant to roughly align with Chrome UX report's 3G definition
  which are based on HTTP RTT of 300-1400ms and downlink throughput of
  <700kbps". They are a weak-connection case, harsher than the default.
- **CPU, 6x.** This number is a judgment call, not a published constant. The
  default 4x stands for a mid-tier phone. Alex Russell writes that "budget
  device CPUs have not meaningfully improved since 2022" and that low-end
  single-core performance "is still 9x slower than contemporary iPhones", so
  a low-end Android sits below the mid-tier Lighthouse models. 6x is one and a
  half times the default. If a calibrated number for the target device exists
  (Lighthouse's calculator takes the `benchmarkIndex`), use that instead.

The low-end profile is a stress test. A page that passes the budgets under it
has headroom everywhere else. Failing it while passing the default profile
points at a page that works for a typical phone and struggles on the weakest
ones, which is a prompt to decide how many of those users matter, not an
automatic failure.

## Budgets

| Metric | Budget | Source |
| --- | --- | --- |
| LCP | 2,500 ms or less | web.dev/articles/vitals: "LCP should occur within 2.5 seconds of when the page first starts loading." |
| INP | 200 ms or less | web.dev/articles/vitals: "pages should have a INP of 200 milliseconds or less." Field only. |
| CLS | 0.1 or less | web.dev/articles/vitals: "pages should maintain a CLS of 0.1. or less." |
| TBT | under 200 ms | web.dev/articles/tbt: "sites should strive to have a Total Blocking Time of less than 200 milliseconds when tested on average mobile hardware." Also: "TBT may be a reasonable proxy metric for INP for the lab but it's not a substitute for INP in and of itself." |
| FCP | 1,800 ms or less | web.dev/articles/fcp: "sites should strive to have a First Contentful Paint of 1.8 seconds or less." |
| Speed Index | 3,400 ms or less | Lighthouse docs, developer.chrome.com/docs/lighthouse/performance/speed-index: mobile 0 to 3.4 s is green. |
| Total transfer | 2.0 MiB | Russell, "The Performance Inequality Gap, 2026" (infrequently.org/2025/11/performance-inequality-gap-2026/), 3-second target, JS-light page. |
| JS transfer | 0.3 MiB | Same table, same row. |

The web.dev thresholds apply at the 75th percentile of page loads, split by
mobile and desktop. A page passes when it meets all three Core Web Vitals
targets at that percentile.

Russell's critical-path budgets, for two TLS connections, as MiB:

| Target | Page style | Total | JS | Other |
| --- | --- | --- | --- | --- |
| 3 s | JS-light | 2.0 | 0.3 | 1.7 |
| 3 s | JS-heavy | 1.2 | 0.62 | 0.62 |
| 5 s | JS-light | 3.7 | 0.57 | 3.2 |
| 5 s | JS-heavy | 2.3 | 1.15 | 1.15 |

He defines JS-light as 15% of critical-path bytes being JavaScript and
JS-heavy as 50%. The goal is "to emulate a 75th percentile user experience",
which he puts at 9 Mbps down, 3 Mbps up, and 100 ms RTT, and he recommends the
Samsung Galaxy A24 4G or equivalent as a test phone, and tracking "the
low-end cohort" for teams serious about performance. His figures are for the
critical path (what the first view needs), not everything the page ever
loads. The script flags JS-light numbers (2.0 MiB total, 0.3 MiB JS) because
server-rendered pages should land there. A JavaScript-heavy single-page app
that targets 3 seconds uses 1.2 MiB total and 0.62 MiB JS.

The script prints request counts with no budget. No source sets a number for
them. Use the count to spot a page that fans out to many hosts.

## Lab data and field data

- **Lab data** is a synthetic load: one device profile, one network profile, a
  cold cache. It is repeatable and works before release, but it measures only
  the scenario you configured. Lighthouse, and the Lighthouse half of PSI,
  produce it.
- **Field data** comes from real Chrome users on their own devices and
  networks, via the Chrome UX Report (CrUX). It is the only source for INP,
  and it reflects the actual audience. A site needs enough traffic to appear
  in it, and it covers a trailing 28-day window.

Treat field data as the verdict and lab data as the way to find and fix the
cause. When they disagree, field data wins.

## PageSpeed Insights API v5

Endpoint: `https://www.googleapis.com/pagespeedonline/v5/runPagespeed` with
`url`, `strategy=mobile`, and `category=performance`. An API key goes in the
`X-Goog-Api-Key` header, which keeps it out of the URL, shell history, and
process list.

Response parts the script reads:

- `lighthouseResult`: the same structure as a Lighthouse JSON report, run on
  Google's servers (`environment.benchmarkIndex` is included).
- `loadingExperience.metrics`: field data for the exact URL. Keys include
  `LARGEST_CONTENTFUL_PAINT_MS`, `INTERACTION_TO_NEXT_PAINT`,
  `CUMULATIVE_LAYOUT_SHIFT_SCORE` (the percentile is the score times 100), and
  `FIRST_CONTENTFUL_PAINT_MS`, each with `percentile` and `category`.
- `originLoadingExperience`: the same for the whole origin, used when the URL
  has too little traffic of its own.

Google's docs note a plan to discontinue CrUX data in this API in favor of the
CrUX API and CrUX History API. If the field blocks come back empty for a busy
site, query the CrUX API directly.

Without a key the API shares a small anonymous quota and often answers 429
"Quota exceeded". That happened while this skill was written, so the field
parsing was checked against Google's documented response shape and not a live
response.

### Using an API key

The developer does the setup, so the key never passes through Claude:

1. Create a key in Google Cloud with the PageSpeed Insights API enabled, and
   restrict the key to that one API. A leaked key can then only spend its
   PageSpeed quota.
2. Store it in the macOS keychain from their own terminal. This prompts for
   the value, which keeps it out of shell history:

```bash
security add-generic-password -a "$USER" -s psi-api-key -w
```

Then run the request with the key piped in:

```bash
security find-generic-password -s psi-api-key -w | sed 's/^/X-Goog-Api-Key: /' |
  curl -sG -H @- https://www.googleapis.com/pagespeedonline/v5/runPagespeed \
    --data-urlencode "url=$URL" -d strategy=mobile -d category=performance -o "$OUT/psi.json"
```

Off macOS or in CI, have the secret store set `PSI_API_KEY` and replace the
first line with `printf 'X-Goog-Api-Key: %s\n' "$PSI_API_KEY" |`.

- Don't run the keychain lookup without the pipe, echo the variable, or add
  `-v` or `--trace` to curl. Each one prints the key.
- Don't add `-L`. curl would resend the header to wherever a redirect points.
- If the key shows up in output, a file, or a commit, tell the developer to
  delete it in Google Cloud and create a new one.

A URL sent to PSI is fetched by Google and may be logged, so only send public
URLs the developer has approved.

## Real-device check

Emulation shares the host CPU, memory bandwidth, and thermal headroom, so it
cannot match a real low-end phone.

1. On the phone enable Developer options and USB debugging, connect over USB,
   and accept the debugging prompt.
2. On the computer open `chrome://inspect/#devices` in Chrome. The phone and
   its open tabs appear.
3. Open the page on the phone, click **inspect**, and use the Performance
   panel: record a reload, and read the main-thread flame chart for long
   tasks. The Lighthouse panel in that window runs against the real device.
4. For the CLI, forward the debugging port and run with throttling off, since
   the device is the throttle:
   `adb forward tcp:9222 localabstract:chrome_devtools_remote` then
   `npx lighthouse <url> --port=9222 --throttling-method=provided --screenEmulation.disabled --no-emulated-user-agent`.
   The URL must be reachable from the phone (a LAN address or a public host,
   not `localhost`, unless forwarded with `adb reverse`).

Put the phone on a real or shaped weak connection for the run. Record the
model, Android and Chrome versions, and the network with the numbers.
