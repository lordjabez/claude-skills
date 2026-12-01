---
name: audit-uswds-ui
description: >-
  Audits an existing web UI for U.S. Web Design System (USWDS 3.x)
  conformance, WCAG 2.1 AA, and Section 508. Runs a static scan of templates
  and Sass, then axe-core and pa11y against rendered pages, then manual
  keyboard, focus, zoom and 320px reflow, text spacing, screen reader
  structure, and contrast checks against USWDS color grades. Reports
  findings by severity with the WCAG success criterion and a fix that uses
  USWDS components and tokens. Use when a developer asks to audit, review,
  check, test, or scan a page, site, template, component, or pull request
  for accessibility, 508 compliance, WCAG, USWDS compliance, or input to
  an ACR or VPAT on a government site, or asks
  whether a UI is accessible or "passes" on a government site, even if
  USWDS is never named. For automated tool runs alone on any site, use
  check-accessibility; to build or change UI, use build-uswds-ui.
allowed-tools:
  - Bash(${CLAUDE_SKILL_DIR}/scripts/static_scan.py *)
  - Bash(${CLAUDE_SKILL_DIR}/../check-accessibility/scripts/summarize.py *)
  - Bash(${CLAUDE_SKILL_DIR}/../check-responsiveness/scripts/check_responsiveness.py *)
---

# Audit USWDS UI

An audit produces evidence-backed findings, not a pass or fail stamp. No
automated tool proves conformance, so every report says what was tested,
how, and what wasn't.

This skill shares its reference material with `build-uswds-ui` in the same
plugin. Open these when a check needs the detail:

- WCAG requirements mapped to USWDS practice, with criterion numbers:
  `${CLAUDE_SKILL_DIR}/../build-uswds-ui/accessibility.md`
- Color grades and the magic-number contrast rule:
  `${CLAUDE_SKILL_DIR}/../build-uswds-ui/tokens.md`
- Required markup per component and federal-site requirements:
  `${CLAUDE_SKILL_DIR}/../build-uswds-ui/components.md`
- Breakpoints and small-screen behavior: `${CLAUDE_SKILL_DIR}/../build-uswds-ui/responsive.md`

## 1. Scope

Agree on what's in scope before testing:

- The URLs or routes, or the templates if nothing runs yet. A site is too
  big to test page by page. Pick one representative page per template
  (home, content page, each form type, a form showing errors, a data table,
  any modal or multi-step flow) and say that's the sample.
- Whether the site is federal, which decides if the banner and identifier
  are required.
- A running instance. Start it locally if needed; rendered output is what
  gets audited, since templates alone hide runtime ARIA and focus behavior.

## 2. Static scan

```bash
"${CLAUDE_SKILL_DIR}/scripts/static_scan.py" <project-root>
```

It flags code patterns that usually mean a problem: raw colors and pixel
values in Sass, removed focus outlines, overrides of `usa-` selectors,
zoom-blocking viewports, positive tabindex, click handlers on non-buttons,
images without `alt`, and USWDS 2 leftovers. Each hit is a candidate.
Confirm it in the rendered page before reporting it.

Also check `package.json` for the USWDS version, and whether one page loads
both `uswds.min.js` and a framework port.

## 3. Automated checks on rendered pages

Follow `${CLAUDE_SKILL_DIR}/../check-accessibility/SKILL.md` for the sampled
pages and states. It runs pa11y (axe-core and HTML_CodeSniffer) at 320px and
1280px, reaches modals, error states, and logged-in pages with Playwright,
and summarizes everything into one table by rule with the WCAG criterion.
Rate its rows with the severity scale in section 5, and take "tools and
versions" for the report from its summary header.

Then run `${CLAUDE_SKILL_DIR}/../check-responsiveness/SKILL.md` with the USWDS
widths listed in `${CLAUDE_SKILL_DIR}/../build-uswds-ui/responsive.md`. Its
overflow findings and screenshots are the evidence for 1.4.10 Reflow in
step 4.

## 4. Manual checks

The bulk of WCAG needs a person, or Claude driving a browser. For each
sampled page:

1. **Keyboard**: tab through everything. Every control is reachable,
   operable with Enter or Space, in reading order, with a visible focus ring
   and no traps. Skipnav is the first stop and works. Menus, accordions,
   and modals open and close, and Escape closes modals.
2. **Reflow and zoom**: the check-responsiveness run from step 3 covers 320px
   wide. Also zoom to 200% on desktop and confirm nothing scrolls sideways
   (except data tables in their container), clips, or overlaps, and that
   the mobile menu works.
3. **Text spacing**: apply the WCAG 1.4.12 values and confirm nothing clips.
4. **Structure**: list headings and landmarks (VoiceOver rotor, NVDA
   elements list, or the accessibility tree in browser devtools). One `h1`,
   no skipped levels, labeled `nav`s, one `main`.
5. **Forms**: submit empty and invalid. Errors are announced, tied to
   fields with `aria-describedby`, listed in a summary that receives focus,
   and say how to fix the problem.
6. **Dynamic content**: after each htmx swap or client update, focus lands
   somewhere sensible and status changes are announced.
7. **Contrast**: check custom colors and theme overrides by grade
   difference for tokens and with a checker for anything else, including
   focus rings and borders (3:1).
8. **USWDS conformance**: component markup matches components.md (classes,
   ARIA, element types), project Sass uses tokens, and federal sites have
   an intact banner and identifier with all required links.

A screen reader pass (VoiceOver on macOS or iOS, NVDA on Windows) on at
least the main form flow catches what the rest misses. If one isn't
available, say so in the report rather than implying it was done.

## 5. Report

Write `accessibility-audit.md` (or the name the developer gives) with:

- **Scope and method**: pages sampled, tools and versions, viewports,
  assistive technology used, and what wasn't tested.
- **Summary**: counts by severity and the few issues that matter most.
- **Findings**: one row each, sorted by severity.

| Severity | WCAG | Where | Issue | Evidence | Fix |
| --- | --- | --- | --- | --- | --- |
| Critical | 3.3.1 | `/apply`, step 2 | Errors not tied to fields | axe `aria-describedby` rule; VoiceOver reads no error | Use the USWDS error markup in accessibility.md |

Severity scale: **Critical** blocks a task for some people (keyboard trap,
unlabeled required field, inaccessible submit). **Serious** makes a task
much harder (missing error association, contrast below 4.5:1 on body
text). **Moderate** causes friction (skipped heading level, vague link
text). **Minor** is a best practice or a USWDS deviation with no direct
WCAG failure.

Group repeated issues by template, not once per page, and point to the
shared partial or Sass file where the fix belongs.

## Failure modes

- **Clean automated results reported as "compliant".** Automated tools
  cover a minority of WCAG. Report them as one input and finish the manual
  checks.
- **USWDS deviation reported as a WCAG failure.** Missing a USWDS class
  isn't a WCAG failure by itself. Report it as Minor unless it causes one.
- **Testing only the desktop layout.** The header, tables, and step
  indicator change markup below `desktop`; test both.
