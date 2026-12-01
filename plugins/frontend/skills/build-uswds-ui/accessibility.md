# Accessibility

The target is WCAG 2.1 AA. Section 508 incorporates WCAG 2.0 AA, which 2.1
AA contains, and USWDS designs and tests its components to 2.1 AA. The few
WCAG 2.2 AA additions noted below cost little at build time and are worth
meeting now.

USWDS components are only as accessible as the way they're used: unchanged
markup, real content in labels and headings, and contrast that holds after
theming. Each component page on designsystem.digital.gov has an
"Accessibility tests" section; read it for any component used in a new way.

Numbers in parentheses are WCAG success criteria. The audit skill cites
them in findings.

## Page structure

- `<html lang="en">` (or the page language), and `lang` on any passage in
  another language (3.1.1, 3.1.2).
- A unique, descriptive `<title>`, page-specific part first (2.4.2).
- `usa-skipnav` as the first focusable element, targeting `<main id="main-content">` (2.4.1).
- Landmarks: one `<header>`, `<nav>` elements with distinct `aria-label`s,
  one `<main>`, one `<footer>` (1.3.1).
- One `<h1>`, then headings in order without skipped levels. Choose the
  level for structure and the look with a utility class (1.3.1, 2.4.6).

## Forms

- Every input has a visible `<label class="usa-label" for>`. Placeholder
  text isn't a label (1.3.1, 3.3.2, 2.5.3).
- Hint text in `<span class="usa-hint" id>` referenced from the input's
  `aria-describedby` (1.3.1).
- Group radios and checkboxes, and multi-part inputs such as memorable date,
  in `<fieldset class="usa-fieldset">` with a `<legend>` (1.3.1).
- Mark required fields in the label text, and state the convention once at
  the top of the form. Add `required` on the input (3.3.2).
- Set `autocomplete` on fields that collect the person's own data: name,
  email, tel, street-address, postal-code, bday (1.3.5).
- Errors, on submit and server-side:
  - wrap the field in `usa-form-group usa-form-group--error`,
  - add `usa-label--error` to the label and `usa-input--error` to the input,
  - put the message in `<span class="usa-error-message" id>` and add that
    id to the input's `aria-describedby`,
  - set `aria-invalid="true"` on the input (3.3.1, 4.1.2),
  - put an error summary in a `usa-alert--error` at the top that links to
    each field, and move focus to it (3.3.1, 3.3.3).
- Prefer memorable date (three text inputs) for dates people know, such as
  birth dates, and the date picker for dates chosen near today.
- Don't put time limits on forms without a way to extend them (2.2.1).
- From WCAG 2.2: don't ask for the same information twice in one flow
  (3.3.7). Allow paste and password managers in login fields (3.3.8).

## Color and contrast

- Text: grade difference of 50 or more between text and background tokens
  (4.5:1, 1.4.3). Large text (24px, or 19px bold) needs 40 or more (3:1).
- Non-text: control borders, focus rings, icons that carry meaning, and
  chart marks need 40 or more against adjacent colors (3:1, 1.4.11).
- The magic number only holds between USWDS tokens. Check any custom color
  with a contrast checker.
- Color is never the only signal. Errors carry text and an icon, links in
  body text stay underlined, and charts use labels or patterns too (1.4.1).
- After changing theme colors, recheck primary buttons, links on
  `bg-base-lightest`, and alerts. These are the usual breakages.

## Keyboard and focus

- Everything works with the keyboard alone, in a logical order, with no
  traps (2.1.1, 2.1.2, 2.4.3). Use `<button>` for actions and `<a href>` for
  navigation, never a `div` with a click handler.
- Keep the USWDS focus outline. If restyling it, use `$theme-focus-*`
  settings, not `outline: none` (2.4.7).
- Avoid positive `tabindex`. Use `tabindex="-1"` only on elements that
  receive focus from script.
- From WCAG 2.2: sticky headers and footers must not cover the focused
  element (2.4.11). Add `scroll-padding-top` when the header is sticky.

## Dynamic content

- After an htmx swap or client render that replaces the main content, move
  focus to the new heading (`tabindex="-1"`) and update `<title>`.
- For status messages that don't move focus, such as "Saved" or a result
  count, use an `aria-live="polite"` region (or `role="status"`) that is in
  the page before the update (4.1.3). Use `role="alert"` only for errors
  that need immediate attention.
- Loading states need text, not only a spinner (`usa-sr-only` text works).
- A modal must trap focus while open and return it to the trigger on close.
  The USWDS modal does both when its markup is intact.

## Images, icons, and media

- Informative images: `alt` that conveys their purpose. Decorative images:
  `alt=""` (1.1.1).
- `usa-icon` SVG next to visible text: `aria-hidden="true"`. Standing alone,
  `role="img"` and an `aria-label`, or visually hidden text in the control.
- Video gets captions, and audio a transcript (1.2.x).
- No content flashes more than three times a second (2.3.1). Respect
  `prefers-reduced-motion` for any animation the project adds.

## Links and language

- Link text makes sense out of context; avoid "click here" (2.4.4).
- External links: `usa-link--external`. If a link opens a new tab, say so
  in the link text.
- Plain language is a USWDS principle and a federal requirement (Plain
  Writing Act). Keep instructions short and specific.
