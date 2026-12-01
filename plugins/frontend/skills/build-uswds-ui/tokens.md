# USWDS 3.14 design tokens

Tokens are referenced by name through functions and mixins (`color("primary")`, `units(2)`), never as raw hex or px values. All values below come from the installed package source (`@uswds/uswds` 3.14.0, `packages/uswds-core/src/styles`).

## Color

System token: `family-grade`, with a `v` suffix for the vivid variant. Examples: `blue-60v`, `gray-cool-50`, `red-warm-10`.

Families (25 chromatic and gray): `red`, `red-warm`, `red-cool`, `orange`, `orange-warm`, `gold`, `yellow`, `green`, `green-warm`, `green-cool`, `mint`, `mint-cool`, `cyan`, `blue`, `blue-warm`, `blue-cool`, `indigo`, `indigo-warm`, `indigo-cool`, `violet`, `violet-warm`, `magenta`, `gray`, `gray-warm`, `gray-cool`. Also `black-transparent` and `white-transparent` (grades 5-90, alpha 0.01, 0.1 ... 0.9). Globals: `black`, `white`, `transparent`.

| Family group | Grades |
| --- | --- |
| Chromatic | 5, 10, 20, 30, 40, 50, 60, 70, 80, 90 |
| Vivid (`v`), all chromatic families except gray | 5-80 (grade 90 is `false` where checked, e.g. blue, magenta) |
| `gray` | 1, 2, 3, 4, 5, 10, 20 ... 90, 100 |
| `gray-cool`, `gray-warm` | 1, 2, 3, 4, 5, 10, 20 ... 90 (no 100, no vivid) |

Magic number (grade difference between foreground and background): 40+ = 3:1 (AA large text, UI components); 50+ = 4.5:1 (AA normal text); 70+ = 7:1 (AAA). `$system-wcag-magic-numbers`: AA 50, AAA 70, AA-large 40. Vivid and non-vivid of the same grade share the number.

### Theme tokens and defaults (`settings/_settings-color.scss`)

Grades: `lightest`, `lighter`, `light`, (none), `dark`, `darker`, `darkest`. `false` means unset (calling `color("primary-lightest")` errors).

| Token | Default |
| --- | --- |
| base-lightest / lighter / light | gray-5 / gray-cool-10 / gray-cool-30 |
| base | gray-cool-50 |
| base-dark / darker / darkest | gray-cool-60 / gray-cool-70 / gray-90 |
| ink (`$theme-color-base-ink`) | gray-90 |
| primary-lightest | false |
| primary-lighter / light | blue-10 / blue-30 |
| primary | blue-60v |
| primary-vivid | blue-warm-60v |
| primary-dark / darker | blue-warm-70v / blue-warm-80v |
| primary-darkest | false |
| secondary-lighter / light | red-cool-10 / red-30 |
| secondary | red-50 |
| secondary-vivid | red-cool-50v |
| secondary-dark / darker | red-60v / red-70v |
| accent-warm-lighter / light | orange-10 / orange-20v |
| accent-warm | orange-30v |
| accent-warm-dark / darker | orange-50v / orange-60 |
| accent-cool-lighter / light | blue-cool-5v / blue-cool-20v |
| accent-cool | cyan-30v |
| accent-cool-dark / darker | blue-cool-40v / blue-cool-60v |
| error lighter / light / base / dark / darker | red-warm-10 / red-warm-30v / red-warm-50v / red-60v / red-70 |
| warning lighter / light / base / dark / darker | yellow-5 / yellow-10v / gold-20v / gold-30v / gold-50v |
| success lighter / light / base / dark / darker | green-cool-5 / green-cool-20v / green-cool-40v / green-cool-50v / green-cool-60v |
| info lighter / light / base / dark / darker | cyan-5 / cyan-20 / cyan-30v / cyan-40v / blue-cool-60 |
| disabled lighter / light / base / dark / darker | gray-20 / gray-40 / gray-50 / gray-70 / gray-90 |
| emergency / emergency-dark | red-warm-60v / red-warm-80 |

Secondary, accent-warm and accent-cool have `-lightest` and `-darkest` set to `false`. State tokens are named `error-lighter`, `warning-dark`, `success`, and so on.

General color settings: `$theme-body-background-color: "white"`, `$theme-text-color: "ink"`, `$theme-text-reverse-color: "white"`, `$theme-link-color: "primary"`, `$theme-link-visited-color: "violet-70v"`, `$theme-link-hover-color: "primary-dark"`, `$theme-link-active-color: "primary-darker"`, `$theme-link-reverse-color: "base-lighter"`, `$theme-link-reverse-hover-color: "base-lightest"`, `$theme-link-reverse-active-color: "white"`.

Gotcha (verified): `$theme-color-*-family` variables (`$theme-color-primary-family`, `$theme-color-base-family`, and so on) are not read by any code outside the settings file. Changing a family does not change `$theme-color-primary-lighter`, `-light`, `-dark`, and the rest. Each grade setting is an explicit default and must be set individually:

```scss
@use "uswds-core" with (
  $theme-color-primary: "green-cool-50v",
  $theme-color-primary-light: "green-cool-30",
  $theme-color-primary-dark: "green-cool-60v",
  $theme-color-primary-darker: "green-cool-70v"
);
```

## Spacing units

`units(token)` returns rem (1 unit = 8px; rem math assumes 16px root when `$theme-respect-user-font-size` is true). Quote string tokens or pass numbers; `units(0.5)` and `units("05")` both work.

| Token | px | Token | px |
| --- | --- | --- | --- |
| 0 | 0 | 6 | 48 |
| 1px | 1 | 7 | 56 |
| 2px | 2 | 8 | 64 |
| 05 (0.5) | 4 | 9 | 72 |
| 1 | 8 | 10 | 80 |
| 105 (1.5) | 12 | 15 | 120 |
| 2 | 16 | auto | auto |
| 205 (2.5) | 20 | none | none |
| 3 | 24 | | |
| 4 | 32 | | |
| 5 | 40 | | |

Negative (margin/offset utilities): `neg-1px`, `neg-2px`, `neg-05`, `neg-1`, `neg-105`, `neg-2`, `neg-205`, `neg-3`, `neg-4` ... `neg-10`, `neg-15` (same magnitudes, negated). In utility classes: `margin-top-neg-2`.

Named (width/size tokens, also the breakpoints): `card` 160, `card-lg` 240, `mobile` 320, `mobile-lg` 480, `tablet` 640, `tablet-lg` 880, `desktop` 1024, `desktop-lg` 1200, `widescreen` 1400. `units()` accepts these too.

Input widths (`width` utilities on inputs, `$system-input-widths`): `2xs` 5ex, `xs` 9ex, `sm`/`small` 13ex, `md`/`medium` 20ex, `lg` 30ex, `xl` 40ex, `2xl` 50ex.

## Typography

Font family tokens (type-based, `$theme-font-type-*`):

| Token | Default typeface | Stack |
| --- | --- | --- |
| sans | source-sans-pro | "Source Sans Pro Web", "Helvetica Neue", Helvetica, Roboto, Arial, sans-serif |
| serif | merriweather | "Merriweather Web", Georgia, Cambria, "Times New Roman", Times, serif |
| mono | roboto-mono | "Roboto Mono Web", "Bitstream Vera Sans Mono", Consolas, Courier, monospace |
| cond, icon, lang | false (unset) | n/a |

Role tokens (`$theme-font-role-*`): `ui` = sans, `heading` = serif, `body` = sans, `code` = mono, `alt` = serif. Built-in typeface tokens: `georgia`, `helvetica`, `merriweather`, `open-sans`, `public-sans`, `roboto-mono`, `source-sans-pro`, `system`, `tahoma`, `verdana`. Bundled @font-face files exist for merriweather, public-sans, roboto-mono, source-sans-pro only.

Size scale. System tokens (px at the base cap height): micro 10, 1 12, 2 13, 3 14, 4 15, 5 16, 6 17, 7 18, 8 20, 9 22, 10 24, 11 28, 12 32, 13 36, 14 40, 15 48, 16 56, 17 64, 18 80, 19 120, 20 140. Project tokens (`$theme-type-scale-*`) map names to system numbers:

| Token | System | px | Used by |
| --- | --- | --- | --- |
| 3xs | 2 | 13 | h6 |
| 2xs | 3 | 14 | small |
| xs | 4 | 15 | h5 |
| sm | 5 | 16 | body, h4 |
| md | 6 | 17 | |
| lg | 9 | 22 | h3, lead |
| xl | 12 | 32 | h2 |
| 2xl | 14 | 40 | h1 |
| 3xl | 15 | 48 | display |

Actual rem output is normalized per typeface by cap height, so `size("serif", "sm")` differs slightly from `size("sans", "sm")`. Both numeric and named tokens work in `size()` and `u-font()`.

Weights (`font-weight()`): thin, light (300), normal (400), medium, semibold, bold (700), heavy. Defaults set only light, normal, bold; the others are `false` and error if used. Set `$theme-font-weight-medium: 500` etc. to enable. Numeric 100-900 also work in utilities. `$theme-generate-all-weights: false`.

Line height (`line-height(family, token)`, normalized by typeface): 1 = 1, 2 = 1.2, 3 = 1.35, 4 = 1.5, 5 = 1.62, 6 = 1.75. (A settings comment says 1.15 for token 2; the token source says 1.2.)

Measure (max-width): 1 = 44ex, 2 = 60ex, 3 = 64ex, 4 = 68ex, 5 = 72ex, 6 = 88ex, none. (Settings comment says 74ex for 5; the token source says 72ex.) Defaults: `$theme-text-measure-narrow: 1`, `$theme-text-measure: 4`, `$theme-text-measure-wide: 6`.

Element defaults: `$theme-body-font-family: "body"`, `$theme-body-font-size: "sm"`, `$theme-body-line-height: 5`, `$theme-heading-line-height: 2`, `$theme-lead-font-family: "heading"`, `$theme-lead-font-size: "lg"`, `$theme-lead-line-height: 6`, `$theme-lead-measure: 6`, `$theme-prose-font-family: "body"`, `$theme-heading-margin-top: 1.5em`, `$theme-paragraph-margin-top: 1em`, `$theme-style-body-element: false`.

## Breakpoints

Min-width, mobile-first. Enable with `$theme-utility-breakpoints` (merged over defaults); add px-only custom ones via `$theme-utility-breakpoints-custom`. Only enabled breakpoints produce responsive utility and grid classes (`tablet:grid-col-6`); `at-media()` accepts any listed token.

| Token | px | Default |
| --- | --- | --- |
| card | 160 | off |
| card-lg | 240 | off |
| mobile | 320 | off |
| mobile-lg | 480 | on |
| tablet | 640 | on |
| tablet-lg | 880 | off |
| desktop | 1024 | on |
| desktop-lg | 1200 | off |
| widescreen | 1400 | off |

```scss
@use "uswds-core" with (
  $theme-utility-breakpoints: ("tablet-lg": true, "desktop-lg": true)
);
```

## Radius, shadow, z-index, opacity, easing

- Radius tokens (`radius()`, `u-radius`, class `radius-md`): `0`, `sm` (2px), `md` (4px), `lg` (8px), `pill` (99rem), plus spacing tokens `1px`, `2px`, `05`, `1` ... `3`. Settings: `$theme-border-radius-sm: 2px`, `-md: 0.5`, `-lg: 1`.
- Shadow (`u-shadow`, class `shadow-2`; `hover:shadow-2` is on): `none`, 1 `0 1px 4px rgba(0,0,0,.1)`, 2 `0 4px 8px`, 3 `0 8px 16px`, 4 `0 12px 24px`, 5 `0 16px 32px` (offsets via units(); no shadow function exists).
- z-index (`z()`): auto, bottom (-100), top (99999), 0, 100, 200, 300, 400, 500.
- Opacity (`opacity()`): 0, 10 ... 100 (0 to 1 in tenths).
- Easing: `$project-easing: 0.15s ease-in-out`, used by `u-transition`.
- Column gap (`$theme-column-gap-*`): sm 2px, md 2, lg 3, mobile 2, desktop 4. `$theme-grid-container-max-width: "desktop"`. Site margins: `$theme-site-margins-width: 4`, `-mobile-width: 2`, `-breakpoint: "desktop"`.

## Focus

`$theme-focus-color: "blue-40v"`, `$theme-focus-offset: 0`, `$theme-focus-style: solid`, `$theme-focus-width: 0.5` (units, so 4px). Mixin `focus-outline($width, $style, $color, $offset)` writes `outline: units(width) style color(color); outline-offset: units(offset)`; null args fall back to the theme values.

## Functions

All return values from tokens and error on unknown tokens (`$theme-show-compile-warnings` controls warnings).

| Function | Signature | Returns |
| --- | --- | --- |
| `color` | `color($value, $flags...)` | hex from a system or theme token; flags `override`, `no-warn`, `set-theme` |
| `advanced-color` | `advanced-color($family, $grade, $variant)` | color from a triplet |
| `units` | `units($value)` | rem from a spacing token |
| `family` / `font-family` / `ff` | `family($value)` | font stack for a type or role token |
| `font-size` / `size` / `fs` | `size($family, $scale)` | normalized rem |
| `font-weight` / `fw` | `font-weight($value)` | weight number |
| `line-height` / `lh` | `line-height($family, $token)` | normalized unitless value |
| `letter-spacing` / `ls` | `letter-spacing($value)` | em value |
| `measure` | `measure($value)` | ex value |
| `radius` / `border-radius` | `radius($value)` | rem |
| `opacity` | `opacity($value)` | number |
| `z-index` / `z` | `z($value)` | number |
| `order`, `flex`, `feature` | token lookups | |
| `px-to-rem`, `rem-to-px`, `px-to-user-em`, `rem-to-user-em` | unit conversion | |
| `calculate-grade`, `next-token`, `magic-number`, `is-accessible-magic-number`, `get-color-token-from-bg`, `get-link-tokens-from-bg` | color helpers | |

## Mixins

- `at-media($bp)`: `min-width` query for any listed breakpoint (em-based when `$theme-respect-user-font-size` is true). `at-media-max($bp)`: `max-width` one step below the breakpoint. Both accept all nine tokens regardless of `$theme-utility-breakpoints`.
- `u-*` utility mixins, one per CSS property, take tokens: `u-bg`, `u-color`, `u-border`, `u-border-x/y/top/right/bottom/left`, `u-border-color`, `u-border-width`, `u-radius` (+ `-top/-right/-bottom/-left`), `u-shadow`, `u-margin` (+ `-x/-y/-top/-right/-bottom/-left`), `u-padding` (same variants), `u-width`, `u-height`, `u-maxw`, `u-maxh`, `u-minw`, `u-minh`, `u-display`, `u-position`, `u-pin` (`-top/-right/-bottom/-left/-x/-y/-all/-none`), `u-top/right/bottom/left`, `u-z`, `u-flex`, `u-flex-direction`, `u-align-items`, `u-align-self`, `u-justify-content`, `u-order`, `u-float`, `u-overflow` (`-x/-y`), `u-text` (decoration, transform, and so on), `u-text-align`, `u-text-indent`, `u-underline`, `u-text-decoration`, `u-font-family($family)`, `u-font-size($family, $scale)`, `u-font($family, $scale)`, `u-font-weight`, `u-line-height($family, $token)`, `u-measure`, `u-outline`, `u-outline-color`, `u-circle`, `u-square`, `u-cursor`, `u-vertical-align`, `u-white-space`, `u-transition($prop, $easing, $essential)`, `u-disabled($bg-color, $text-color)`. Append `!important` as the last arg when needed: `u-margin-top(2, !important)`.
- `typeset($family: $theme-body-font-family, $scale: $theme-body-font-size, $line-height: $theme-body-line-height)`: sets family, size and line height; also accepts one list `typeset(("sans", "lg", 3))`. Element mixins: `typeset-h1` ... `typeset-h6`, `typeset-display`, `typeset-p`, `typeset-link`, `typeset-heading`.
- `focus-outline(...)`, `add-aspect($ratio)`, `add-bar`, `add-kerning`, `add-sr-only` / `sr-only`, `not-sr-only`, `button-unstyled`, `button-disabled`, `unstyled-list`, `add-list-reset`, `clearfix`, `external-link`, `add-link-styles($color, $hover, $active)`, `set-text-from-bg`, `set-link-from-bg`, `set-text-and-bg`, `add-responsive-site-margins`, `grid-col`, `grid-gap`, `grid-offset`, `usa-table`, `usa-list`, `usa-content-styles`.

## Global settings (`settings/_settings-general.scss`, `_settings-typography.scss`)

| Setting | Default |
| --- | --- |
| `$theme-image-path` | `"../img"` |
| `$theme-font-path` | `"../fonts"` |
| `$theme-show-notifications` | `true` |
| `$theme-show-compile-warnings` | `true` |
| `$theme-utility-breakpoints` | `()` (merged over the table above) |
| `$theme-respect-user-font-size` | `true` (root 100%, em media queries) |
| `$theme-root-font-size` | `10px` (only when respect-user-font-size is false) |
| `$theme-global-paragraph-styles` / `-link-styles` / `-content-styles` | `false` |
| `$theme-global-border-box-sizing` | `true` |
| `$theme-font-browser-compatibility` | `false` (true also emits woff and ttf) |
| `$theme-font-type-sans / serif / mono / cond / icon / lang` | `"source-sans-pro"` / `"merriweather"` / `"roboto-mono"` / `false` ... |
| `$theme-font-role-ui / heading / body / code / alt` | `"sans"` / `"serif"` / `"sans"` / `"mono"` / `"serif"` |
| `$theme-font-{type}-custom-stack`, `-custom-src` | `false` |
| `$theme-typeface-tokens` | map for adding custom typefaces (`display-name`, `cap-height`) |
| `$theme-prefix-separator` | `"\\:"` (as in `tablet:grid-col-6`) |
| `$theme-layout-grid-use-important` | `false` |
| `$theme-icon-image-size` | `2` |
| `$theme-namespace` | `()` (grid output true, `u-` utility namespace output false) |
| `$utilities-use-important`, `$output-these-utilities` | `false`, `default` |
