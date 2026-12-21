---
name: build-uswds-ui
description: >-
  Builds and themes web UIs with the U.S. Web Design System (USWDS 3.x):
  project setup and Sass theming, design tokens, components such as the
  banner, header, forms, combo box, date picker, modal, and identifier, page
  patterns, mobile-first layout on the USWDS grid, and WCAG 2.1 AA and Section
  508 conformance built in from the start. Defaults to server-rendered HTML
  with USWDS's own JavaScript plus htmx where needed, and React with
  react-uswds only when a single-page app is warranted. Use whenever a
  developer asks to build, scaffold, style, theme, lay out, or add a page,
  form, or component on a federal, state, or local government site, mentions
  USWDS, designsystem.digital.gov, usa- classes, uswds-core, @uswds/uswds, or
  the 21st Century IDEA, or asks for an accessible, 508-compliant,
  mobile-friendly public-sector web UI, even if USWDS is never named. To
  review existing UI for compliance, use audit-uswds-ui instead.
---

# Build USWDS UI

Targets USWDS 3.x (3.14.0 at the time of writing). Check the installed
version before relying on a detail here; anything version-specific in these
files was verified against 3.14.0.

Open only the files the task needs:

| Need | Open |
| --- | --- |
| New project, build pipeline, theming, trimming CSS, upgrading from USWDS 2 | [setup.md](setup.md) |
| Choosing between plain HTML, htmx, React, and others; re-initializing JS | [frameworks.md](frameworks.md) |
| Component markup, Sass module and JS names, federal-site requirements, patterns | [components.md](components.md) |
| Color grades and contrast, spacing, type, breakpoints, Sass functions and mixins | [tokens.md](tokens.md) |
| Layout, breakpoints in practice, tables and nav on small screens | [responsive.md](responsive.md) |
| WCAG 2.1 AA requirements mapped to USWDS practice | [accessibility.md](accessibility.md) |

Starting files live in `starter/`: a page shell rendered from the package's
own base template (`base.html`), the Sass entry and settings files, and an
htmx-aware JS entry (`js/app.js`). Copy them into the project and edit; don't
regenerate them from memory.

## 1. Read the project before changing it

- `package.json`: `@uswds/uswds` and its version. The unscoped `uswds`
  package is USWDS 2, frozen at 2.14; treat it as a migration (setup.md).
- How Sass is built today, if at all, and where compiled CSS, fonts, and
  images are served from.
- The rendering model: server templates, htmx, or a SPA framework. Follow
  what exists unless the developer asks to change it.
- Whether the site is federal. The banner and identifier are required on
  federal sites and must not appear on sites that aren't, since both assert
  "an official website of the United States government". State and local
  sites use USWDS without them. Ask when it isn't clear.

## 2. Pick the stack

For a new project, the default is server-rendered HTML with USWDS's own JS,
and htmx when parts of a page need to update without a full reload. It is
the lightest option and matches how USWDS is built: semantic HTML first, with
JS adding behavior on top. Move to a SPA only when the app needs it, and say
why. When the choice isn't obvious, `choose-frontend-complexity` in this
plugin decides the level and when to climb. frameworks.md maps each level to
its USWDS stack and has the integration code.

## 3. Compose the UI from USWDS parts, in this order

1. **Components** with their markup taken from the component page or
   components.md. Keep the `usa-` class names, ARIA attributes, and element
   choices intact; USWDS's accessibility testing covers that markup, and a
   change to it isn't covered.
2. **Patterns** for multi-step flows and common questions such as names,
   addresses, and dates.
3. **Layout grid and utility classes** for placement and spacing.
4. **Project Sass**, only for what the first three can't do. Reach every
   value through a token (`color("primary-dark")`, `units(2)`,
   `@include at-media("tablet")`), never a raw hex or pixel value. Prefix
   custom classes with a project namespace, not `usa-`.

Keep the text on each page to labels, values, and status, and the visuals
free of decoration, following `simplify-ui`
(`${CLAUDE_SKILL_DIR}/../simplify-ui/SKILL.md`). Government
forms are often used rarely, so read its section on those before adding
help text.

Change the look through theme settings in `_uswds-theme.scss` before writing
overrides. An override against component selectors breaks on upgrade; a
setting doesn't.

## 4. Build mobile first and accessible from the start

Write the smallest layout first and add `tablet:` and `desktop:` variations,
following responsive.md. Apply accessibility.md while writing markup.
Labels, error association, focus handling for swapped content, and contrast
grades are cheap at creation time and expensive to retrofit.

## 5. Verify before calling it done

- Compile Sass with no errors and no warnings from project files. USWDS
  compile warnings usually flag a bad setting or token.
- Run `check-responsiveness` with the USWDS widths in responsive.md. Nothing
  scrolls sideways at 320 except data tables in their scroll container.
- Run `check-accessibility` against the rendered page. Automated tools
  test only part of WCAG, so also tab through every control and confirm a
  visible focus ring and a logical order.
- For a new page template or a new level of JS, run `check-performance` on
  its low-end profile.
- For a full conformance review, hand off to `audit-uswds-ui`.

## Failure modes

- **Theme color didn't change.** Setting `$theme-color-primary-family`
  doesn't cascade to `$theme-color-primary`, `-dark`, `-light`, and the
  other grades; each has its own default. Set every grade in use.
- **Fonts or icons 404.** `$theme-font-path` and `$theme-image-path` resolve
  relative to the compiled CSS file, not the Sass file. Match them to where
  the assets are actually served.
- **Component renders but doesn't respond** after an htmx swap or client
  render. USWDS initializes once at page load; see frameworks.md for the
  re-init pattern, and don't call `on()` twice on the same subtree.
- **Combo box, date picker, or similar throws in the console.** These
  enhance existing markup and validate it first, for example the combo box
  throws without a `<label for>`. Fix the markup; don't catch the error.
- **Content flashes or hides for 8 seconds.** `uswds-init.min.js` hides
  enhanced components until `window.uswdsPresent` is set. Load it with
  `uswds.min.js`, or with a custom bundle that sets the flag.
