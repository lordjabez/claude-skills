// Runs axe-core through Playwright at 320px and 1280px and writes one JSON file.
// Copy and edit the STATES section to reach pages and states that need interaction.
//
// Setup (outside the project, so nothing is added to its package.json):
//   T="$(mktemp -d)"; npm install --prefix "$T" playwright @axe-core/playwright
//   npx --prefix "$T" playwright install chromium     # first run only
// Run:
//   NODE_PATH="$T/node_modules" node axe-states.cjs out.json http://localhost:8000/ http://localhost:8000/apply
//
// Login: set A11Y_LOGIN_URL, A11Y_USER and A11Y_PASS in the environment (from the keychain or
// a secret manager, never a file in the repo). Edit the selectors in login() to match the form.
const { chromium } = require("playwright");
const { AxeBuilder } = require("@axe-core/playwright");
const fs = require("fs");

const VIEWPORTS = [320, 1280];
const TAGS = ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa"];

async function login(page) {
  if (!process.env.A11Y_USER) return;
  await page.goto(process.env.A11Y_LOGIN_URL);
  await page.fill('input[name="username"]', process.env.A11Y_USER);
  await page.fill('input[name="password"]', process.env.A11Y_PASS);
  await page.click('button[type="submit"]');
  await page.waitForLoadState("networkidle");
}

// STATES: each entry is a name plus an optional setup(page) that reaches the state after load.
function states(urls) {
  const out = urls.map((url) => ({ name: url }));
  // Example: a state that needs a click before testing.
  // out.push({ name: `${urls[0]} (modal open)`, url: urls[0], setup: (p) => p.click("#open-modal") });
  return out;
}

(async () => {
  const [outFile, ...urls] = process.argv.slice(2);
  if (!outFile || urls.length === 0) {
    console.error("usage: axe-states.cjs <out.json> <url>...");
    process.exit(1);
  }
  const browser = await chromium.launch();
  const results = [];
  for (const width of VIEWPORTS) {
    const context = await browser.newContext({ viewport: { width, height: 800 } });
    const page = await context.newPage();
    await login(page);
    for (const state of states(urls)) {
      await page.goto(state.url || state.name, { waitUntil: "networkidle" });
      if (state.setup) await state.setup(page);
      const axe = await new AxeBuilder({ page }).withTags(TAGS).analyze();
      results.push({
        page: state.name,
        viewport: width,
        axeVersion: axe.testEngine.version,
        violations: axe.violations,
        incomplete: axe.incomplete,
      });
    }
    await context.close();
  }
  await browser.close();
  fs.writeFileSync(outFile, JSON.stringify(results, null, 2));
})();
