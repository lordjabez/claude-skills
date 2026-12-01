---
name: choose-frontend-complexity
description: >-
  Chooses how much client-side complexity a web front-end gets, following
  Loren Stewart's Progressive Complexity Manifesto: five levels from static
  HTML, through htmx, vanilla JS, and web components such as Lit, to a full
  framework such as React, Next.js, or SolidStart, starting low and climbing
  only when a named problem demands it. Use whenever a developer starts a new
  web app or page, picks a front-end stack, asks whether they need React, a
  SPA, htmx, Alpine, Lit, web components, islands, or client-side state
  management, adds interactivity, a widget, or a component library to an
  existing page, or asks to review whether a front-end is over-engineered or
  why it ships so much JavaScript, even if the word "complexity" never
  appears. Decides the level and records why; building with USWDS is
  build-uswds-ui, and measuring the cost is check-performance.
---

# Choose Front-end Complexity

Source: Loren Stewart,
[The Progressive Complexity Manifesto](https://www.lorenstew.art/blog/progressive-complexity-manifesto)
(August 2025). The levels, triggers, and state rules here come from it. The
rule on focus after swaps is this skill's own addition.

Complexity gets chosen deliberately, per feature, and the burden of proof sits
on the step up. "Climb with intention, not habit."

## The levels

| Level | Stack | Climb to the next level only when |
| --- | --- | --- |
| 1 | Static, server-rendered HTML, no client JS | A part of the page must update without a full reload |
| 2 | Level 1 plus htmx for partial updates | A specific interaction needs client-side polish htmx can't provide, such as instant validation feedback |
| 3 | Level 2 plus small vanilla JS modules | A complex, stateful, reusable interactive element is needed |
| 4 | Level 3 plus web components (Lit or plain custom elements) | Isolated components must coordinate and share state across the page, or the code is recreating framework patterns by hand |
| 5 | A full client framework (React, SolidStart, Next.js, and similar) | (top) |

Level 2 is the default starting point for new work. Per the manifesto, most
applications settle at level 3 and never leave, few need level 4, and fewer
still justify level 5. [levels.md](levels.md) has what each level permits,
how it's built, and the mistakes particular to it. Open it once the level is
chosen.

## Start at level 5 only for these

Begin with a framework from day one when the product needs one of:

- Real-time collaboration, such as shared document editing
- App-wide reactivity with a complex client state graph, such as a trading
  screen
- Offline-first operation
- Heavy code sharing with a native mobile app

Content sites, forms, CRUD, admin panels, dashboards, CMS work, and basic
SaaS workflows start at level 2.

## Workflow

1. **Read what exists.** Find the current rendering model, template engine,
   and any JS already shipped. A project already at a level stays there
   unless the developer asks to change it; adding a feature is a decision
   about that feature alone.
2. **Name the feature's need** in one sentence, in terms of what someone
   using the page does: "the subtotal updates when a quantity changes".
3. **Try the current level first.** Sketch how the need is met with what's
   already in place. Climb only if that sketch hits a wall, and name the wall.
4. **Record the decision.** Put the level and the trigger in a code comment,
   the README, or an ADR, wherever the project keeps decisions: "Level 4 for
   the schedule grid: drag-to-reorder with keyboard support is a stateful,
   reusable widget. Rest of the app stays at level 2." The record lets the
   next person check the reason still holds.
5. **Climb locally.** A level-4 widget on one page doesn't move the app to
   level 4. Mount heavier pieces where they're needed and leave the rest of
   the page server-rendered. Islands (Astro's term) are a ramp for doing this
   with framework components.
6. **Keep state on the server** at every level below 5, following
   [state.md](state.md).
7. **Handle focus after every swap.** When htmx or client code replaces
   content someone is reading, move focus to the new content's heading
   (`tabindex="-1"`) or announce the change through an `aria-live="polite"`
   region that existed before the swap. Otherwise a screen reader user never
   learns the page changed.
8. **Keep the baseline working without JS.** Navigation, links, pagination,
   and form submits work as plain HTML; htmx attributes go on a normal
   `<form action>` or `<a href>` so the full-page path stays.

## Reviewing an existing front-end

When asked whether a front-end is over-engineered, or why it ships so much
JavaScript:

1. Classify each page or feature by the level it uses and the level its need
   calls for, using the climb triggers above.
2. List the features sitting above their level, with the simpler build for
   each, such as "the settings form is a React component; a server-rendered
   form with htmx validation does the same job".
3. Check for the anti-patterns below.
4. Measure before and after with `check-performance` so the case rests on
   numbers.

Recommend changes; don't rewrite a working app unprompted. The manifesto's
migration path is one feature as a proof of concept, then a few CRUD screens,
then a comparison of code size, bundle size, and delivery time.

## Anti-patterns

- A framework by default for a product page, a form, or a CRUD screen.
- Staying at level 4 when coordinating components has become the main
  problem. The manifesto calls this the most common mistake; at that point
  level 5 is the simpler choice.
- Hand-rolled state synchronization between isolated components.
- Client-side copies of server state (stores, contexts, `useEffect` syncing)
  for data the server already owns.
- An abstraction that doesn't make anything simpler.
- Treating a first success with a complex tool as proof it belongs
  everywhere.

## With USWDS

On a USWDS project, `build-uswds-ui` in this plugin implements each level.
Its `${CLAUDE_SKILL_DIR}/../build-uswds-ui/frameworks.md` maps the levels to
USWDS's own JavaScript, htmx re-initialization, light-DOM web components,
and `react-uswds`. Two adjustments apply there: `uswds.min.js` is part of the
level-1 baseline, since components such as the banner and accordion need it,
and level 3 is smaller because USWDS's JS already covers disclosure, menus,
modals, the combo box, and the date picker.
