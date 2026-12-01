# Responsive layout

USWDS is mobile first: unprefixed classes apply at every width, and a
breakpoint prefix applies from that width up. Write the narrow layout first,
then add prefixed classes where wider screens need something different.

## Breakpoints

On by default: `mobile-lg` (480px), `tablet` (640px), `desktop` (1024px).
Off until enabled in `$theme-utility-breakpoints`: `card` (160), `card-lg`
(240), `mobile` (320), `tablet-lg` (880), `desktop-lg` (1200), `widescreen`
(1400). Enable only what the design uses, since each one multiplies the
responsive utility CSS.

In project Sass, use `@include at-media("tablet") { ... }` for min-width
rules. Don't hard-code `@media (min-width: 640px)`.

## Grid

```html
<div class="grid-container">
  <div class="grid-row grid-gap">
    <div class="tablet:grid-col-8">Main</div>
    <div class="tablet:grid-col-4">Aside</div>
  </div>
</div>
```

- `grid-container` centers content and caps width at `desktop` (1024px).
  Use `grid-container-widescreen` and similar variants for wider pages.
- Columns need a `grid-row` parent. A column with only a prefixed class is
  full width below that breakpoint, so this stacks on phones by default.
- `grid-col-fill` and `grid-col-auto` handle "take the rest" and "fit the
  content" without arithmetic.
- `grid-gap`, `grid-gap-sm`, and `grid-gap-lg` set gutters. They take
  breakpoint prefixes too.

Keep source order equal to reading order. Reordering visually with flex
`order` utilities breaks the keyboard and screen reader sequence
(WCAG 1.3.2, 2.4.3).

## Components on small screens

- **Header**: `usa-menu-btn` and `usa-nav__close` collapse the nav into a
  slide-out below `desktop`. Keep both buttons and the `usa-overlay` element;
  removing them leaves the menu unreachable on phones.
- **Tables**: wrap wide data tables in
  `<div class="usa-table-container--scrollable" tabindex="0">` so the table
  scrolls inside the page instead of the page scrolling. Reflow (WCAG
  1.4.10) exempts data tables from the no-horizontal-scroll rule; give the
  container a label or caption so the focusable region is announced. For
  tables of a few columns, `usa-table--stacked` (or `usa-table--stacked-header`)
  turns rows into cards on narrow screens. Every body cell, `<th>` and
  `<td>`, then needs a `data-label` holding its column header.
- **Footer**: in 3.14.0 the footer nav's `grid-gap` row runs 8px past a
  320px viewport. `starter/sass/_project.scss` carries the fix, keyed to the
  `app-footer-nav` class in `starter/base.html`; keep both when adapting
  the footer.
- **Side navigation** in a `desktop:grid-col-3` column stacks with the
  content below `desktop`. Check that its source position puts the page's
  main content within easy reach on a phone.
- **Step indicator**: use `usa-step-indicator--counters-sm` or hide labels
  (`usa-step-indicator--no-labels`) when there are more than about five
  steps, keeping the "Step 2 of 6" heading text.
- **Buttons and targets**: add `usa-button--big` for the primary action on
  mobile-heavy flows. Keep every control, including icon-only ones, at least
  24 by 24 CSS px with spacing between (WCAG 2.2's 2.5.8, cheap to meet
  now), and aim for 44px on touch-first screens.

## Viewport and zoom

```html
<meta name="viewport" content="width=device-width, initial-scale=1">
```

Never add `maximum-scale` or `user-scalable=no`; they block zoom
(WCAG 1.4.4). USWDS sets type in rem, so browser text-size settings work
unless project Sass sets pixel font sizes. Use `size()` or the `u-font`
mixin instead.

## Check

Run `check-responsiveness` in this plugin with its default widths plus the
USWDS breakpoints and one pixel below each:
`--widths 320,360,390,479,480,639,640,1023,1024,1280` (add 1399 and 1400 if
`widescreen` is on). It reports sideways scroll and the elements causing
it, and its screenshot checklist covers clipped text, the nav, and tap
targets. It doesn't cover text spacing, so also apply the WCAG 1.4.12 text
spacing values (line height 1.5, paragraph spacing 2em, letter spacing
0.12em, word spacing 0.16em) with a bookmarklet and confirm nothing clips.
