---
name: check-accessibility
description: >-
  Runs automated WCAG 2.1 AA checks with axe-core and HTML_CodeSniffer (pa11y)
  against rendered pages of any web front-end, at 320px and 1280px, and for
  states that need interaction (open modal, form with errors, logged-in pages)
  with Playwright and @axe-core/playwright. A bundled script collapses the raw
  JSON into one findings table grouped by rule, with WCAG success criterion,
  impact, count, and where each issue occurs. Use when a developer asks to
  run axe or pa11y, scan or test pages for accessibility, check WCAG or
  Section 508 automatically, find contrast, alt text, label, or ARIA
  problems, add an accessibility check to a review or CI, or asks whether a
  page "passes", in any framework, even if no tool is named. Reports what
  was and was not tested, never "compliant". For a full USWDS review, use
  audit-uswds-ui.
allowed-tools: Bash(${CLAUDE_SKILL_DIR}/scripts/summarize.py *)
---

# Check Accessibility

Automated tools find only part of WCAG failures, and many success criteria
need human judgment. A clean run means the tools found nothing, not that the page
conforms. Report results as evidence, say what was tested and what wasn't,
and never call a page "compliant", "accessible", or "passing".

For a full review of a USWDS site, use `audit-uswds-ui`. It runs this skill
for its automated step and adds the manual checks, USWDS conformance, and
the report format.

## 1. Scope

- List the URLs. A site is too big to test page by page, so pick one
  representative page per template (home, content, each form type, a data
  table) and say that is the sample.
- List the states that need setup: a form with validation errors, an open
  modal or menu, a multi-step flow, anything behind a login.
- Test a running instance. Rendered output shows runtime ARIA and focus
  behavior that templates hide. Start the app locally if needed.

## 2. Static pages: pa11y with both runners

Needs Node 18 or later and a local Chrome (pa11y downloads one on first use).
Two runners cover more rules than either alone, and `--runner axe` avoids the
ChromeDriver version mismatches the standalone axe CLI hits.

Results go to a temporary directory outside the project so they never get
committed:

```bash
OUT="$(mktemp -d)" && args=()
for url in http://localhost:8000/ http://localhost:8000/apply; do
  for w in 320 1280; do
    echo "{\"viewport\":{\"width\":$w,\"height\":800}}" > "$OUT/viewport-$w.json"
    f="$OUT/pa11y-$w-$(echo "$url" | tr -c 'A-Za-z0-9' _).json"
    npx -y pa11y@10 --config "$OUT/viewport-$w.json" --runner axe --runner htmlcs \
      --standard WCAG2AA --reporter json "$url" > "$f" || true
    args+=("$url@$w=$f")
  done
done
```

pa11y exits 2 when it finds issues, hence `|| true`. Other failures (page
did not load, timeout) leave a non-JSON file, which the summarizer reports as
skipped. Add `--wait 1000` for pages that render late, `--ignore` only with
the developer's agreement, and never `--include-notices` as a way to pad
results.

Run each page at 320px and 1280px. The nav, tables, and step indicators swap
markup between widths, so one viewport misses issues.

## 3. States and logins: Playwright with axe

pa11y can click and type through `actions` in its config, but a login there
would put credentials in a file. Use the bundled
`${CLAUDE_SKILL_DIR}/scripts/axe-states.cjs` instead. Copy it into a temp directory, add states in
`states()` (a click, a form submit, an expanded menu), then:

```bash
T="$(mktemp -d)"   # outside the project, so package.json stays untouched
npm install --prefix "$T" playwright @axe-core/playwright
cp "${CLAUDE_SKILL_DIR}/scripts/axe-states.cjs" "$T/"   # then edit states() there
npx --prefix "$T" playwright install chromium    # first run only
NODE_PATH="$T/node_modules" node "$T/axe-states.cjs" "$OUT/states.json" \
  http://localhost:8000/ http://localhost:8000/apply
```

It writes one JSON file with every page and state at both viewports, so
`summarize.py` needs no labels for it. It reports axe `violations` and
`incomplete` (items the tool could not decide, which need a human).

### Credentials

Never write credentials into a file, a script, or the repo, and never echo
them. Read them from the environment or the macOS keychain:

```bash
export A11Y_LOGIN_URL=http://localhost:8000/login A11Y_USER=test-user
A11Y_PASS="$(security find-generic-password -s my-app-a11y -a "$A11Y_USER" -w)"; export A11Y_PASS
```

Use a dedicated test account with no real data. If none exists, ask the
developer to create one and store it with `security add-generic-password -U -s my-app-a11y -a test-user -w`,
which prompts for the secret so it stays out of shell history.

## 4. Summarize

```bash
"${CLAUDE_SKILL_DIR}/scripts/summarize.py" "${args[@]}" "$OUT/states.json"
```

Each argument is `LABEL=FILE` (label `<page>@<viewport>`) or a bare file for
`axe-states.cjs` output. The script prints a Markdown table: one row per tool
and rule, with impact, WCAG 2.1 success criterion, count, and every page and
viewport where it occurs, so an issue repeated across pages is one row. It
separates "needs manual review" from violations and lists tool versions and
any input it had to skip. It is advisory and always exits 0.

Rules the script cannot map to a 2.1 criterion show as "best practice /
unmapped". Report those as Minor and not as WCAG failures. HTML_CodeSniffer
reports no impact, so rate those by the success criterion: use the severity
scale in `audit-uswds-ui` when working on USWDS, otherwise rate by how much
the issue blocks a task.

Confirm a sample of findings in the rendered page before reporting. Both
tools produce false positives, mainly color contrast over images or gradients
and ARIA on custom widgets.

## 5. Report

Include:

- **Tested**: pages and states, viewports, tools and versions (the summary
  header lists them), and whether the app ran with real data.
- **Findings**: the summary table, grouped by shared template or component,
  with the file where the fix belongs.
- **Not tested**: everything in the manual list below that wasn't done, plus
  pages outside the sample.

Close with a sentence that automated results are partial, not a conformance
claim.

Delete `$OUT` and `$T` when done. Results can hold page content and real
data.

## What automation cannot check

Keyboard operation and visible focus, focus order and traps, focus
management after dynamic updates, reflow at 320px and 200% zoom, text
spacing (1.4.12), meaningful alt text and link text (tools only detect
presence), heading and reading order that make sense, error messages that
help, status announcements, captions and transcripts, motion and timing,
and real screen reader behavior (VoiceOver, NVDA). A tool also never sees
pages and states it was not pointed at.

## Failure modes

- **A clean run reported as "compliant" or "passes".** Say "no issues found
  by axe-core and HTML_CodeSniffer on the sampled pages" and list the manual
  checks still open.
- **Only one viewport tested.** Run 320px and 1280px; markup differs.
- **Only the logged-out, initial state tested.** Errors, modals, and
  authenticated pages hold most real problems. Use section 3.
- **`npx pa11y` hangs or Chrome fails to launch.** Check the first-run
  download finished, then retry with `--timeout 60000`. In a container or CI
  add `"chromeLaunchConfig":{"args":["--no-sandbox"]}` to the config file.
- **Playwright reports a missing browser.** Run the `playwright install
  chromium` line against the same `$T`.
- **`require` fails with module not found.** `NODE_PATH` must point at the
  `node_modules` of the directory used in `npm install --prefix`.
- **Standalone `@axe-core/cli` fails with a ChromeDriver version error.**
  Use the pa11y or Playwright route above instead.
- **Credentials or tokens saved in a file, config, or report.** Remove them,
  rotate the secret, and switch to environment variables or the keychain.
- **Findings duplicated across pages in the report.** Run the summarizer and
  report by rule, not by page.
