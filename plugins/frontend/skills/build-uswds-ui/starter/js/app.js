// Bundle with: npx esbuild js/app.js --bundle --minify --format=iife --outfile=static/js/app.min.js
// Use this in place of uswds.min.js when markup arrives after page load
// (htmx swaps, fetch-and-insert). The prebuilt bundle exposes no global to re-init with.
import components from "@uswds/uswds/js";

window.uswdsPresent = true; // lets uswds-init.min.js remove its loading class

const all = Object.values(components);

document.addEventListener("DOMContentLoaded", () => {
  all.forEach((c) => c.on(document.body));
});

// on(body) attached delegated listeners that already cover swapped-in markup.
// New content only needs init(); calling on() again doubles the handlers,
// which makes toggles like the accordion open and close on one click.
document.addEventListener("htmx:load", (e) => {
  if (e.detail.elt !== document.body) all.forEach((c) => c.init?.(e.detail.elt));
});
