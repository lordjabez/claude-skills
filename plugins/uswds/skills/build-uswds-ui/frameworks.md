# Frameworks and JavaScript

USWDS has no framework. It ships semantic HTML, Sass, and vanilla JS that
adds behavior to that markup. Its docs show React and Angular examples, but
those only call each component's `on()` and `off()` from lifecycle hooks.
Framework ports are community projects that USWDS lists without endorsing.

Pick the lightest row that meets the need, and state the reason when
choosing a heavier one.

| Need | Stack | JS shipped |
| --- | --- | --- |
| Content site, forms, CRUD, multi-step flows | Server-rendered HTML, `uswds.min.js` | ~79 KB min |
| Parts of a page update without reload | Server-rendered HTML, htmx, bundled `starter/js/app.js` | ~72 KB min plus htmx |
| Rich client state, offline, or an existing SPA | React with `@trussworks/react-uswds` | React plus library |
| Existing Angular or Vue app | That framework, calling USWDS `on`/`off` in lifecycle hooks | framework plus USWDS |
| Clickable prototype, no build | Package `dist/` files linked directly | ~79 KB min |

Server rendering works with any template engine (Jinja2, ERB, Thymeleaf,
Go templates, and so on). Copy USWDS markup into partials or macros, one per
component, so markup stays in one place.

## How USWDS JS initializes

Each component is a behavior with `on(root)`, `off(root)`, and usually
`init(root)`:

- `on(root)` runs `init(root)`, which enhances markup (the combo box builds
  its input, the date picker builds its calendar), then attaches **delegated**
  event listeners to `root`.
- `uswds.min.js` calls `on(document.body)` for every component once, at
  DOMContentLoaded, and exposes nothing to call later.

Two consequences, both verified in testing against 3.14.0:

- Markup inserted later is already covered by body's delegated listeners,
  but anything that needs `init` (combo box, date picker, file input,
  character count, table sorting, tooltip, modal, and others) stays
  unenhanced.
- Calling `on()` again on a subtree inside body doubles the listeners. On
  an accordion, one click then opens and closes it, so it seems dead.

## htmx

Bundle `starter/js/app.js` instead of loading `uswds.min.js`:

```bash
npm install --save-dev --save-exact esbuild
npx esbuild js/app.js --bundle --minify --format=iife --outfile=static/js/app.min.js
```

It calls `on(document.body)` once and then `init()` only on each swapped-in
element from `htmx:load`. Keep `uswds-init.min.js` in the head; the bundle
sets `window.uswdsPresent` so the loading class clears.

Also for htmx swaps:

- Move focus or announce the change. A swap that replaces the content
  someone is reading needs focus on its new heading (with `tabindex="-1"`);
  a status change needs an `aria-live="polite"` region that exists before
  the swap. See accessibility.md.
- Return server-side validation errors as a re-rendered form fragment using
  the USWDS error markup, so behavior matches a full-page submit.
- Keep forms working without JS. htmx attributes on a normal `<form action>`
  keep the full-page fallback.

Alpine adds little next to USWDS JS, which already handles disclosure,
menus, and modals. Write a few lines of vanilla JS instead.

## React

Use `@trussworks/react-uswds` (v13 tracks USWDS 3.14, React 16 to 19, and
is actively maintained). It renders USWDS markup as components and runs its
own behavior.

- Don't also load `uswds.min.js`. Components such as the combo box would
  initialize twice.
- Still compile the theme with Sass as in setup.md; the library expects
  USWDS CSS on the page.
- For a component the library lacks, render USWDS markup and call the
  behavior from the package in an effect:
  `useEffect(() => { comboBox.on(ref.current); return () => comboBox.off(ref.current); }, [])`,
  importing `comboBox` from `@uswds/uswds/js/usa-combo-box`.
- Prefer server rendering (Next.js or Remix style) so the first paint is
  usable before JS loads.

## Angular and Vue

The community ports (`ngx-uswds`, `vue-uswds`) lag USWDS releases or
publish unevenly. Render USWDS markup in templates and call the behavior's
`on(el)` after the view renders (`ngAfterViewInit`, Vue's `onMounted`) and
`off(el)` on destroy, with `el` the component's own root, not body.

## Not yet

- **USWDS Elements** (`@uswds/elements`, Lit web components) is
  `1.0.0-alpha.6`, and its README calls it "extremely pre-alpha". Revisit
  when it reaches a stable release.
- VA's component library and the CMS Design System are separate design
  systems built with their own markup. Don't mix them into a USWDS build.
