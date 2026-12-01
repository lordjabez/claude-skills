# Setup

Verified against `@uswds/uswds` 3.14.0 and Dart Sass 1.108.

## Install

```bash
npm install --save-exact @uswds/uswds
npm install --save-dev --save-exact sass
```

Pin exact versions. USWDS minor releases change markup and settings, and an
unpinned upgrade can break components silently.

The unscoped `uswds` package is USWDS 2 (frozen at 2.14). Version 3 is
only `@uswds/uswds`.

## Layout

Serve compiled output from one static root so the default asset paths work:

```text
sass/
  styles.scss          # entry: settings, USWDS, project (starter/sass/)
  _uswds-theme.scss    # @use "uswds-core" with (...)
  _project.scss        # project styles
js/app.js              # only when using a custom bundle (frameworks.md)
static/
  css/styles.css       # compiled
  fonts/               # copied from node_modules/@uswds/uswds/dist/fonts
  img/                 # copied from node_modules/@uswds/uswds/dist/img
  js/                  # uswds-init.min.js plus uswds.min.js or app.min.js
```

`$theme-font-path` and `$theme-image-path` default to `../fonts` and
`../img`, relative to the compiled CSS, which is what this layout expects.

## Build with Dart Sass directly

The lightest pipeline: Sass, a copy step, and nothing else.

```json
"scripts": {
  "css": "sass --load-path=node_modules/@uswds/uswds/packages --style=compressed --quiet-deps sass/styles.scss static/css/styles.css",
  "css:watch": "npm run css -- --watch",
  "assets": "mkdir -p static/js && cp -R node_modules/@uswds/uswds/dist/fonts node_modules/@uswds/uswds/dist/img static/ && cp node_modules/@uswds/uswds/dist/js/uswds-init.min.js node_modules/@uswds/uswds/dist/js/uswds.min.js static/js/",
  "build": "npm run assets && npm run css"
}
```

`--load-path` is what makes `@use "uswds-core"` and `@forward "usa-button"`
resolve. `--quiet-deps` hides deprecation warnings from inside the USWDS
package, which the project can't fix.

Treat `static/fonts`, `static/img`, and `static/js` as build output. Add them
to `.gitignore`, or commit them deliberately when the deploy has no Node step.

Add `--no-source-map` for production if source maps shouldn't ship.

## Theming

Put every changed setting in the single `@use "uswds-core" with (...)` in
`_uswds-theme.scss`, which must load before anything else uses
`uswds-core`. Sass allows configuring a module only once, so a second
`with` anywhere in the build is an error.

Common settings: theme colors (one setting per grade, see tokens.md), font
families (`$theme-font-type-sans`, `$theme-font-role-heading`),
`$theme-utility-breakpoints`, and `$theme-show-notifications: false` once the
build is quiet.

## Trimming the CSS

The full build is about 550 KB minified, 63 KB gzipped. Forwarding only the
foundation and the components in use cut a test build with banner, button,
form, identifier, and utilities to 37 KB gzipped. Replace `@forward "uswds"`
in `styles.scss` with the foundation modules and the components in use. The
module names are in components.md. Do this once the component set settles,
since a missing module fails silently as unstyled markup.

## JavaScript

- `uswds-init.min.js` in `<head>`. It adds a loading class that hides
  enhanced components until the main script runs, which prevents a flash of
  unenhanced content.
- `uswds.min.js` at the end of `<body>` initializes every component once,
  on DOMContentLoaded. It exposes no global API.
- When markup arrives after load, replace it with a bundle of
  `starter/js/app.js` (frameworks.md).

## Alternatives

- **`@uswds/compile`** (gulp-based) is the documented pipeline. Use it when
  the project needs a custom icon sprite (`compileIcons`) or a team already
  uses it. Run `npx gulp init` exactly once, since it overwrites theme files.
  After that, run `compile`, `watch`, or `updateUswds` after upgrades.
- **No build at all**, for prototypes: link `dist/css/uswds.min.css` and
  `dist/js/` from the package. These files ship in the package but the docs
  don't describe this path, and the CSS can't be themed.

## Upgrading from USWDS 2

The package name changes to `@uswds/uswds`, Sass moves from `@import` to
`@use`/`@forward` with settings passed through `with (...)`, and the
package's folder layout changes. Plan it as a migration, check each
component's markup against its current page, and follow the official
migration guide at
<https://designsystem.digital.gov/documentation/migration/>.
