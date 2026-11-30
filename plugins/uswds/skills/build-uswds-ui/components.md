# USWDS 3.14 components

Source: `@uswds/uswds` 3.14.0 (`packages/usa-*`, `packages/uswds/_index.scss`, `packages/uswds-core/src/js/index.js`). Sass module = argument to `@forward` / `@use` in a trimmed build. JS key = export of `uswds-core/src/js/index.js`; initialize with `uswds.js` (`uswds-init.js` first in `<head>`) or import the component module and call `.on()`, after reading frameworks.md, since a second `.on()` inside body doubles handlers.

## Foundation modules (forward these in every trimmed build)

| Module | Provides |
| --- | --- |
| `uswds-global` | normalize, `uswds-core` (settings, functions, mixins, tokens), `uswds-fonts`, `uswds-elements` (base element styles), `uswds-helpers` (`.usa-sr-only`, helpers) |
| `uswds-helpers` | included by `uswds-global`; `.usa-sr-only` and similar |
| `uswds-typography` | `usa-content`, `usa-dark-background`, `usa-display`, `usa-intro`, `usa-link`, `usa-list`, `usa-paragraph`, `usa-prose` |
| `uswds-utilities` | utility classes (`margin-2`, `display-flex`, `grid-col-6`, `tablet:grid-col-6`); import as `uswds-utilities/src/styles` per the main index |
| `uswds-form-controls` | character-count, checkbox, combo-box, date-picker, error-message, fieldset, file-input, form-group, form, hint, input-prefix-suffix, input, input-mask, label, legend, memorable-date, radio, range, select, textarea, time-picker |
| `uswds-validation` | form-controls plus checklist, alert, button, form |
| `usa-fonts` / `uswds-fonts` | `@font-face` output; set `$theme-font-path` |

`packages/uswds/_index.scss` order: `uswds-global`, `uswds-helpers`, `uswds-typography`, then each component, `uswds-form-controls`, then utilities. Not in the main index: `usa-add-aspect`, `usa-validation` (use `uswds-validation`), `usa-input-list`, `usa-password` (`_usa-password`, JS only), `usa-site-title`, `usa-type-*` (docs templates).

## Component table

| Component | Root class | Sass module | JS key | Use for |
| --- | --- | --- | --- | --- |
| Accordion | `usa-accordion` | `usa-accordion` | accordion | Collapsible sections of content |
| Alert | `usa-alert` (`--info/warning/error/success/emergency`, `--slim`, `--no-icon`) | `usa-alert` | none | Page-level status message |
| Banner | `usa-banner` | `usa-banner` | banner | Official .gov / .mil site notice |
| Breadcrumb | `usa-breadcrumb` | `usa-breadcrumb` | none | Location in site hierarchy |
| Button | `usa-button` | `usa-button` | button | Actions (`--secondary`, `--accent-cool`, `--base`, `--outline`, `--big`, `--unstyled`) |
| Button group | `usa-button-group` | `usa-button-group` | none | Related buttons, segmented |
| Card | `usa-card` | `usa-card` | none | Content summary tile |
| Character count | `usa-character-count` | `usa-character-count` (form-controls) | characterCount | Live remaining-characters message |
| Checkbox | `usa-checkbox` | `usa-checkbox` (form-controls) | none | Multi-select options (tile variant) |
| Checklist | `usa-checklist` | `usa-checklist` | validator | Live validation requirement list |
| Collection | `usa-collection` | `usa-collection` | none | List of related content items |
| Combo box | `usa-combo-box` | `usa-combo-box` (form-controls) | comboBox | Filterable select, long lists |
| Date picker | `usa-date-picker` | `usa-date-picker` (form-controls) | datePicker | Single date, calendar |
| Date range picker | `usa-date-range-picker` | `usa-date-picker` | dateRangePicker | Start and end dates |
| Embed container | `usa-embed-container` | `usa-embed-container` | none | Responsive video/iframe |
| Error message | `usa-error-message` | `usa-error-message` | none | Field-level error text |
| Fieldset / Legend | `usa-fieldset`, `usa-legend` | `usa-fieldset`, `usa-legend` | none | Group related controls |
| File input | `usa-file-input` | `usa-file-input` (form-controls) | fileInput | Upload with drag and drop |
| Footer | `usa-footer` (`--big`, `--slim`) | `usa-footer` | footer | Site footer, return-to-top |
| Form / Form group | `usa-form`, `usa-form-group` | `usa-form`, `usa-form-group` | none | Form layout, error group |
| Graphic list | `usa-graphic-list` | `usa-graphic-list` | none | Image plus text rows |
| Header | `usa-header` (`--basic`, `--extended`) | `usa-header` | navigation | Site header, nav, mobile menu |
| Hero | `usa-hero` | `usa-hero` | none | Landing page lead banner |
| Hint | `usa-hint` | `usa-hint` | none | Help text for a control |
| Icon | `usa-icon` | `usa-icon` | none | SVG sprite icons, sizes `--size-3` to `--size-9` |
| Icon list | `usa-icon-list` | `usa-icon-list` | none | List with icon bullets |
| Identifier | `usa-identifier` | `usa-identifier` | none | Agency identity and required links |
| In-page navigation | `usa-in-page-nav` | `usa-in-page-navigation` | inPageNavigation | Auto-built "On this page" nav |
| Input | `usa-input` | `usa-input` (form-controls) | none | Text field (widths `--2xs` to `--2xl`) |
| Input mask | `usa-masked` | `usa-input-mask` (form-controls) | inputMask | Formatted entry (SSN, phone) |
| Input prefix/suffix | `usa-input-prefix`, `usa-input-suffix` | `usa-input-prefix-suffix` | none | Unit or symbol beside input |
| Label | `usa-label` | `usa-label` | none | Control label |
| Language selector | `usa-language-container` | `usa-language-selector` | languageSelector | Switch page language |
| Layout grid | `grid-container`, `grid-row`, `grid-col-*` | `usa-layout-grid` | none | 12-column grid |
| Link | `usa-link` (`--external`, `--alt`) | `usa-link` | none | Text links |
| List | `usa-list` | `usa-list` | none | Styled lists |
| Media block | `usa-media-block` | `usa-media-block` | none | Image beside text |
| Memorable date | `usa-memorable-date` | `usa-memorable-date` | none | Month select, day, year inputs |
| Modal | `usa-modal` | `usa-modal` | modal | Dialog; forced-action variant |
| Nav | `usa-nav` | `usa-nav` | navigation | Primary nav inside header |
| Pagination | `usa-pagination` | `usa-pagination` | none | Page links |
| Password | `usa-show-password` | none | password | Show/hide password toggle |
| Process list | `usa-process-list` | `usa-process-list` | none | Ordered steps |
| Prose | `usa-prose` | `usa-prose` | none | Typography for long-form content |
| Radio | `usa-radio` | `usa-radio` (form-controls) | none | Single-select options (tile variant) |
| Range | `usa-range` | `usa-range` (form-controls) | range | Slider |
| Search | `usa-search` (`--big`, `--small`) | `usa-search` | search | Search box |
| Section | `usa-section` | `usa-section` | none | Page band (`--light`, `--dark`) |
| Select | `usa-select` | `usa-select` (form-controls) | none | Native dropdown |
| Sidenav | `usa-sidenav` | `usa-sidenav` | none | Local nav, up to 3 levels |
| Site alert | `usa-site-alert` | `usa-site-alert` | none | Sitewide notice (`--info`, `--emergency`) |
| Skipnav | `usa-skipnav` | `usa-skipnav` | skipnav | Skip to main content link |
| Step indicator | `usa-step-indicator` | `usa-step-indicator` | none | Progress in multi-step flow |
| Summary box | `usa-summary-box` | `usa-summary-box` | none | Key points callout |
| Table | `usa-table` | `usa-table` | table | Data table; sortable, sticky, stacked |
| Tag | `usa-tag` | `usa-tag` | none | Short status label |
| Textarea | `usa-textarea` | `usa-textarea` (form-controls) | none | Multi-line text |
| Time picker | `usa-time-picker` | `usa-time-picker` (form-controls) | timePicker | Time via combo box |
| Tooltip | `usa-tooltip` | `usa-tooltip` | tooltip | Short hover/focus hint |
| Validation | `data-validator` on `usa-checklist__item` | `uswds-validation` | validator | Per-field regex validation |

JS key notes: `navigation` is `usa-header/src/index.js`; `password` is `_usa-password/index.js`; `validator` is `usa-validation/src/index.js`.

## Markup requirements

### Accordion

- Heading element containing `<button type="button" class="usa-accordion__button" aria-expanded="false|true" aria-controls="ID">`; content `<div id="ID" class="usa-accordion__content usa-prose">`. JS only binds buttons that have `aria-controls`, and sets `hidden` on collapsed content. Use the correct heading level.
- `data-allow-multiple` on `usa-accordion` lets several panels stay open. Using a button outside a `.usa-accordion` throws.

### Modal

- Opener: `<a href="#ID" class="usa-button" aria-controls="ID" data-open-modal>`. Closers: `data-close-modal`.
- `<div class="usa-modal" id="ID" aria-labelledby="HEADING_ID" aria-describedby="DESC_ID">`; JS throws if the id, `aria-labelledby` or `aria-describedby` is missing. Heading `usa-modal__heading`, body inside `usa-modal__content > usa-modal__main`.
- `data-force-action` makes it forced-action: omit the close (X) button and supply footer buttons with `data-close-modal`. `[data-focus]` sets initial focus.

### Combo box

- `<label class="usa-label" for="SELECT_ID">` is required and must be a sibling lookup by `for`; JS throws if the label or its `for` is missing. Structure: `div.usa-combo-box > select.usa-select#SELECT_ID` with an empty first `<option value>`.
- Optional `data-default-value`, `data-placeholder`. `required`, `disabled`, `aria-label` are carried to the generated input.

### Character count

- `div.usa-character-count` wraps the form group and a message `span.usa-character-count__message` (with an id). Field needs class `usa-character-count__field` and a `maxlength` attribute; JS moves it to `data-maxlength` so people can exceed the limit and see the overage. Field `aria-describedby` lists the message id (and hint id). Missing outer wrapper or message throws.

### Date picker

- `div.usa-date-picker > input.usa-input type="text"`; hint `mm/dd/yyyy`; label with `id` and input `aria-labelledby` plus `aria-describedby` for the hint. Input format is `MM/DD/YYYY`. Attributes: `data-default-value`, `data-min-date`, `data-max-date` (YYYY-MM-DD), `data-range-date`. Min after max throws. Missing inner input throws.
- Date range: `div.usa-date-range-picker` containing exactly two `.usa-date-picker` blocks (start, end); fewer throws. Use a fieldset/legend if there is no wrapping label.

### Time picker

- `div.usa-time-picker > input.usa-input`; options generated from `data-min-time`, `data-max-time`, `data-step` (minutes; minimum 1, default 30). Missing inner input throws.

### File input

- `input.usa-file-input type="file"` with `<label for>`; wrapper is generated. Optional `accept`, `multiple`, `aria-describedby` hint, `data-errorMessage` for invalid type text. Error state: `usa-form-group--error`, `usa-label--error`, `usa-error-message`.

### Input mask

- `input.usa-input.usa-masked` with `placeholder` (mask shape; `_ # d D m M y Y 9` are digit slots, `A` letter slot), `pattern`, `inputmode`, and a `<label for>` plus hint via `aria-describedby`. `data-charset` overrides the mask charset.

### Range

- `input.usa-range type="range"` with `min`, `max`, `step`, a label, and `aria-describedby`. Optional `data-text-unit` and `data-text-preposition` change the spoken value text.

### Table

- `<table class="usa-table">` with `<caption>`, `<th scope="col">` in `thead`, `<th scope="row">` for row headers. Scrollable: wrap in `div.usa-table-container--scrollable` with `tabindex="0"`.
- Sortable: add `data-sortable` (with `scope="col"`) to each sortable `<th>`, optional `aria-sort="ascending|descending"` for the initial sort, and `data-sort-value` on cells for custom sort keys. The table must be followed by `<div class="usa-sr-only usa-table__announcement-region" aria-live="polite"></div>`; JS throws otherwise. Stacked: `usa-table--stacked` plus `data-label` on each `<th scope="row">` and `<td>`.

### Tooltip

- Add `usa-tooltip` and a `title` attribute to a focusable trigger (JS moves `title` into a generated body and removes it). `data-position` = `top|bottom|left|right`; `data-classes` adds classes. Use on buttons or links, not plain text.

### In-page navigation

- Empty `<aside class="usa-in-page-nav">` beside a `<main id="main-content">` with real `h2`/`h3` headings (default). Options: `data-title-text`, `data-title-heading-level`, `data-heading-elements` (space-separated `h1`-`h6`; invalid values throw), `data-main-content-selector`, `data-scroll-offset`, `data-root-margin`, `data-threshold`, `data-minimum-heading-count`.

### Header and nav

- `<div class="usa-overlay">` before `<header class="usa-header usa-header--basic|--extended">`; `nav.usa-nav` needs `aria-label`. JS hides non-nav content with `aria-hidden` while the mobile menu is open. Needs `uswds.js`.

### Search

- `<form class="usa-search" role="search">` with `<label class="usa-sr-only" for>` and `input type="search"`; wrap in `<section aria-label>` when not inside the header. The submit image needs `alt`.

### Language selector

- `div.usa-language-container > button.usa-button` whose inner `<span lang="xx">` carries the language code and the other language's name (for example "Español").

### Password toggle

- `<button class="usa-show-password" aria-controls="INPUT_ID" title data-show-text data-hide-text>`; toggles the input type.

### Validation

- Inputs carry `data-validation-element="CHECKLIST_ID"` and `data-validate-NAME="REGEX"`; matching `li.usa-checklist__item[data-validator="NAME"]` flips to `usa-checklist__item--checked`.

### Step indicator

- `ol.usa-step-indicator__segments` with `--complete` and `--current` segment classes, `aria-current="true"` on current when labels show, `usa-sr-only` "completed" / "not completed" text. Heading `h4.usa-step-indicator__heading` holds counter ("Step N of M") and text.

### Alerts

- Use `role="alert"` only for urgent, dynamic messages. Heading level should fit the page outline (`h3`/`h4`).

### Icons

- Decorative: `<svg class="usa-icon" aria-hidden="true" focusable="false" role="img"><use href="/static/img/sprite.svg#NAME"></use></svg>`. Meaningful icons need `aria-label` or visible text.

### Forms generally

- Every control has a visible `<label for>` (`usa-label`); group radios and checkboxes in `fieldset`/`legend`; errors use `usa-form-group--error`, `usa-input--error`, and an `aria-describedby` link to `usa-error-message`.

## Federal-site requirements

- Banner: `<section class="usa-banner" aria-label="Official website of the United States government">` at the top of the page, above the header. Default text: "An official website of the United States government", action "Here's how you know". `.gov` panel: heading "Official websites use .gov", "A .gov website belongs to an official government organization in the United States." HTTPS panel: heading "Secure .gov websites use HTTPS", "A lock ( ) or https:// means you've safely connected to the .gov website. Share sensitive information only on official, secure websites." `.mil` variants say ".mil" and "belongs to an official U.S. Department of Defense organization."
- Spanish banner: "Un sitio oficial del Gobierno de Estados Unidos", action "Así es como usted puede verificarlo", "Los sitios web oficiales usan .gov", "Un sitio web .gov pertenece a una organización oficial del Gobierno de Estados Unidos.", "Los sitios web seguros .gov usan HTTPS", "Un candado ( ) o https:// significa que usted se conectó de forma segura a un sitio web .gov. Comparta información sensible sólo en sitios web oficiales y seguros."
- Identifier (`usa-identifier`, at page bottom, after footer): masthead ("An official website of the `<parent agency>`"), required-links nav, USA.gov section. Seven required links, in this order: "About `<agency>`", "Accessibility statement", "FOIA requests", "No FEAR Act data", "Office of the Inspector General", "Performance reports", "Privacy policy". USA.gov section: "Looking for U.S. government information and services?" with link "Visit USA.gov" (`https://www.usa.gov/`). Optional taxpayer disclaimer: "Produced and published at taxpayer expense."
- Skipnav: `<a class="usa-skipnav" href="#main-content">Skip to main content</a>` must be the first focusable element on the page, targeting `<main id="main-content">`. JS keeps the target focusable.

## Patterns

Base URL `https://designsystem.digital.gov/patterns/`.

| Pattern | Path |
| --- | --- |
| Create a user profile: collect identity information | `create-a-user-profile/` |
| Name: any name format | `create-a-user-profile/name/` |
| Address: physical or mailing | `create-a-user-profile/address/` |
| Phone number: one or more numbers | `create-a-user-profile/phone-number/` |
| Email address | `create-a-user-profile/email-address/` |
| Date of birth / memorable date | `create-a-user-profile/date-of-birth/` |
| Sex | `create-a-user-profile/sex/` |
| Race and ethnicity | `create-a-user-profile/race-and-ethnicity/` |
| Social Security Number | `create-a-user-profile/social-security-number/` |
| Contact preferences: channel and language | `create-a-user-profile/contact-preferences/` |
| Complete a complex form: reduce cognitive load | `complete-a-complex-form/` |
| Establish trust: what is needed, data use, privacy | `complete-a-complex-form/establish-trust/` |
| Progress easily: step-by-step, humane flow | `complete-a-complex-form/progress-easily/` |
| Keep a record: review and keep submitted answers | `complete-a-complex-form/keep-a-record/` |
| Select a language: find content in preferred language | `select-a-language/` |

Full guidance for any component: `https://designsystem.digital.gov/components/<name>/` (for example `.../components/accordion/`, `.../components/combo-box/`).
