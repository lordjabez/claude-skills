---
name: check-responsiveness
description: >-
  Checks any web front-end, in any framework, for mobile responsiveness at
  common device widths with emphasis on small, low-cost Android phones. A
  bundled Playwright script loads each URL at 320 to 1536px, saves
  screenshots, and reports horizontal overflow, the elements that cause it,
  missing or zoom-blocking viewport meta, and text under 12px. Claude then
  inspects the screenshots for clipped text, overlap, unusable navigation,
  crowded tap targets, and tables. Use when a developer asks to test, check,
  review, or debug responsive layout, mobile layout, breakpoints, "does it
  work on a phone", horizontal scrolling on mobile, 320px reflow, or
  viewport problems, or reports that a page looks broken on a small or
  Android device, even if "responsive" is never said. For WCAG checks use
  check-accessibility, and audit-uswds-ui on a USWDS site.
allowed-tools: Bash(${CLAUDE_SKILL_DIR}/scripts/check_responsiveness.py *)
---

# Check Responsiveness

Emulation finds most layout bugs cheaply, and the script does the
measuring so Claude can spend its attention on what only eyes can judge.
The primary target is a 360px-wide, low-cost Android phone with a slow
CPU, the kind many visitors to a public site actually hold.

Widths, device settings, and sources for them: open
[reference.md](reference.md) when choosing or defending a width list.
If the project uses USWDS, its breakpoints are in
`${CLAUDE_SKILL_DIR}/../build-uswds-ui/responsive.md`; test just below and
at each one, in addition to the defaults.

## 1. Set up (once per machine)

```bash
uv run --with playwright playwright install chromium
```

The script itself needs only `uv`; it declares its own dependencies.

## 2. Pick pages

Test one representative page per template (home, content, each form type,
a form with errors, a data table, anything with a modal or menu), not every
route. Use a running instance, local or deployed. Start the dev server if
needed and note the port it actually serves; a stale server from earlier
work can answer on the same port with different content.

## 3. Run the script

Write screenshots outside the repo, in the scratchpad or a gitignored
directory, so they never get committed:

```bash
"${CLAUDE_SKILL_DIR}/scripts/check_responsiveness.py" http://localhost:3000/ \
  http://localhost:3000/apply --out "$TMPDIR/responsive-shots"
```

Flags: `--widths 320,360,412` replaces the default list, `--min-font 12`
sets the text-size floor, `--out DIR` sets the screenshot directory (a new
temp directory by default).

Per width it reports `OVERFLOW` (document wider than the viewport), `WIDE`
(the outermost elements past the edge, with a selector path and pixel
extents), `VIEWPORT` (meta missing or blocking zoom), and `SMALLTEXT`.
Elements inside a scrolling container that is itself within the viewport,
such as a wrapped data table, are not reported.

Read the output by cause, not by count. One fixed-width element usually
produces findings at every narrow width; fix it once and rerun.

## 4. Look at the screenshots

The script cannot see these, so open the PNGs with the Read tool, at least
320, 360, one iPhone width, 768, and 1280, for each sampled page. Full-page
shots are cropped to the viewport width, so content past the edge is
invisible in them and shows up only as `WIDE` lines.

- Text clipped, cut off by a container, or overlapping other text
- Images, video, maps, or embeds overflowing or distorted
- Navigation: a usable menu control at phone widths, not a desktop bar
  squeezed or wrapped into several rows
- Tap targets: buttons and links at least 24px square (44px preferred)
  with space between them, especially inline link lists and icon buttons
- Tables and wide data: scroll inside their own container or restack, and
  the page itself does not scroll sideways
- Forms: labels beside inputs that squeeze the field, fixed-width inputs,
  sticky footers or banners covering a third of a short screen
- Long unbroken strings (URLs, emails, IDs) that push past the column
- Body text that looks small, or lines far too long on desktop widths
- Layout jumps between adjacent widths, such as 767 versus 768, that show
  a breakpoint gap

Also check the in-between widths the list skips if a problem sits near a
breakpoint: rerun with `--widths` set one pixel either side.

## 5. Report and fix

For each finding give the page, width, selector, evidence (output line or
screenshot name), and a fix at the cause: `max-width: 100%` or `min-width: 0`
on flex and grid children, `overflow-wrap: anywhere` on long strings, a
scroll container for tables, relative units in place of fixed pixels.
After fixing, rerun the same command and confirm a clean result.

## 6. Final check on a real phone

When a low-end Android phone is available, finish there: enable USB
debugging, connect it, and open `chrome://inspect#devices` in desktop
Chrome to load the page (or a tunnel to the dev server) with devtools
attached. Emulation does not reproduce the phone's real fonts, on-screen
keyboard covering inputs, browser toolbars that change viewport height,
or slow rendering. Say in the report when this step was skipped.

## 7. Clean up

Delete the screenshot directory when done. Screenshots can contain real
data from the pages they captured.

## Pages behind a login

Credentials come from environment variables or the keychain and are never
written to a file, a command line, or a screenshot's URL. For a token or
header scheme, put the full `Authorization` value in an env var and pass
`--auth-header-env VAR`. The header goes only to the exact origin of each
URL tested, so give the final URL if the site redirects to another host or
scheme, and expect an API on a separate host to go without it. For form logins, write a throwaway
Playwright script in the scratchpad that reads the username and password
from the environment, then reuse the browser context to take the shots.
Do not save Playwright storage-state files into the repo.

## Failure modes

- **`Cannot launch Chromium`**: the one-time install in step 1 has not run,
  or Playwright was upgraded and needs the matching browser. Rerun it.
- **Every width reports the same content or the wrong site**: another
  process holds the port. Check with `lsof -i :<port>`.
- **`networkidle` timeout**: the page polls or streams. Test a static
  state, or pass a URL for a view without the long-lived connection.
- **No `OVERFLOW` yet the page scrolls sideways on a phone**: `overflow-x:
  hidden` on `body` hides it from the script and desktop browsers but some
  mobile browsers still pan. Find the `WIDE` elements and fix the source.
- **`browser widened the layout` note**: a phone browser zoomed out to fit
  something too wide, so the page shows tiny on a real phone. The `WIDE`
  lines name the cause. At 980px with a `VIEWPORT` finding, the meta is
  missing; add it before judging anything else.
- **Findings only at 1536**: fixed-width containers on large screens are
  rarely a bug; weigh them against the pages' real audience.
- **Clean run reported as "works on mobile"**: the script checks geometry
  only. Say what was viewed and what was not.
