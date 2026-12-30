# Claude Skills

Agent Skills for [Claude Code](https://code.claude.com), published as a plugin
marketplace. Skills ship as small plugins, alone or grouped with close
relatives, so you install only the ones you want and only pay context for
those.

## Installation

Add the marketplace once:

```bash
/plugin marketplace add lordjabez/claude-skills
```

Then install whichever skills you want:

```bash
/plugin install code-health@claude-skills
/plugin install create-skill@claude-skills
/plugin install draw-architecture-diagram@claude-skills
/plugin install frontend@claude-skills
/plugin install style-of-the-faith@claude-skills
/plugin install write-as-jud@claude-skills
/plugin install write-readme@claude-skills
```

## Available Skills

### create-skill

Builds a new skill, or restructures an existing one, using progressive
disclosure so `SKILL.md` stays small and detail loads only when needed.

Covers naming (verb-first for skills that act, noun phrases for skills that are
reference), writing a description that actually triggers, the four disclosure
levels and what belongs at each (including per-form files behind a routing
table, and bundled scripts and starter assets), the full frontmatter field
reference, and verification by trigger test, near-miss test, and baseline
comparison. Bundles a copyable template and checklist.

### draw-architecture-diagram

Draws cloud architecture and data-flow diagrams as draw.io XML, laid out the
way I draw them: one account or project boundary, layers running from users to
business logic to data to background jobs, and external systems as clouds
around the edge. Covers four archetypes (application, data platform, pipeline,
multi-tenant concept), edge and label conventions, porting between clouds, and
the exact draw.io style strings for the recurring elements. Ships a sanitized
`template.drawio` as the starting point for application diagrams, and a
vendor-neutral icon set in four styles and seven colors for generic diagrams.

### style-of-the-faith

The visual identity of the Church of the Incandescent Filaments: a named
palette of 43 swatches, Libre Franklin and EB Garamond typography, semantic
color roles, and contrast guidance. Holds no workflow of its own. Skills that
build decks, documents, and artifacts load it so colors and fonts live in one
place. Ships a `tokens.css` for HTML and WeasyPrint output, and a
`tokens.py` reader for Python scripts that build Office files, plus a set of
Slack- and Discord-ready custom emoji drawn from the palette.

### code-health

Skills that keep any codebase in good shape, and the home for more of the
kind. Two so far:

- `improve-logging`: evaluates a codebase's logging and improves it in ordered
  passes: one native logger configured at the entry point, a consistent
  parseable format with timestamps, levels, and correlation IDs, levels that
  mean the same thing everywhere, noise removed, lines added where a failure
  would otherwise leave nothing to go on, lazy formatting and no blocking I/O
  on hot paths, and no secrets or personal data in the output. Before changing
  a format or message it looks for alarms, metric filters, and tests that parse
  the current output. Includes search patterns and idioms for Python, Node,
  Java, Go, C#, and shell.
- `update-documentation`: reviews `README.md`, `CLAUDE.md`, and other
  documentation across a repo for stale, missing, or contradictory content.
  Runs in a subagent so the review does not consume the main session's context.

Replaces the earlier `improve-logging` and `update-documentation` plugins.
Uninstall those and install this one.

### frontend

Builds, reviews, and tests web front-ends. Seven skills:

- `choose-frontend-complexity`: decides how much client-side complexity a
  page or feature gets, following Loren Stewart's
  [Progressive Complexity Manifesto](https://www.lorenstew.art/blog/progressive-complexity-manifesto).
  Five levels run from static HTML through htmx, vanilla JS, and web
  components to a full framework; work starts at htmx and climbs only when a
  named problem demands it, with the reason recorded. Also reviews an
  existing front-end for features built above the level they need.
- `simplify-ui`: keeps interface text and visuals sparse while building any
  UI. Every word on screen must be a label, a value, or a live status;
  eyebrows, stacked subheadings, intro paragraphs, and help text get cut,
  with room for a single hint line at the field on forms people use rarely.
  Every border, color, icon, badge, and animation must show state, grouping,
  priority, or what's interactive. A project's design system or brand wins.
  A bundled linter (`scripts/ui_lint.py`) flags likely clutter on the
  rendered page and lists its visible text, and a one-pass fresh reviewer is
  available for decluttering existing screens.
  Leaves accessibility to `check-accessibility` instead of adding text in
  anticipation of it.
- `build-uswds-ui`: builds government UIs with the
  [U.S. Web Design System](https://designsystem.digital.gov/) (USWDS 3.x):
  project setup and Sass theming, design tokens, components and patterns,
  mobile-first layout, and WCAG 2.1 AA practice built in. Maps each
  complexity level to a USWDS stack, from USWDS's own JavaScript and htmx to
  light-DOM web components and `react-uswds`. Ships a page shell rendered
  from the package's own template, starter Sass, and a JS entry that
  re-initializes components after htmx swaps without double-binding them.
- `audit-uswds-ui`: a WCAG 2.1 AA and Section 508 review of a USWDS site
  that combines a static scan of templates and Sass
  (`scripts/static_scan.py`), the automated checks below, and manual
  keyboard, reflow, and screen reader checks, and writes findings by
  severity with the criterion and a USWDS fix.
- `check-accessibility`: runs automated WCAG 2.1 AA tools (axe-core and
  pa11y) against rendered pages of any site and collapses their output into
  one deduplicated findings table, stating what automation can't cover.
- `check-responsiveness`: loads pages at common device widths, weighted toward
  low-cost Android phones, and reports horizontal overflow, the elements
  causing it, zoom-blocking viewports, and undersized text, with
  screenshots for a visual pass.
- `check-performance`: measures loading and rendering with Lighthouse
  (default mobile and a harsher low-end profile) and PageSpeed Insights for
  public URLs, and compares the medians against Core Web Vitals and
  page-weight budgets.

USWDS version-specific details were verified against `@uswds/uswds` 3.14.0.

### write-as-jud

Writes prose in my voice: emails, blog posts, social posts, and anything else
going out under my name. Built from an analysis of about 350 long-form pieces
and 850 sent emails, with a shared core voice plus modes for email and blog.

Four companion skills build on the core voice for other genres, each derived
from its own set of samples:

- `write-estimate`: level-of-effort estimates, pricing rationale, work orders,
  and hours tracking, with the math always visible
- `write-feedback`: feedback letters, recommendations, reviews,
  self-assessments, resumes, bios, and talk tracks for hard conversations
- `write-agenda`: interview guides, screening agendas, 1-on-1 agendas, and
  question banks
- `write-application`: cover letters, application essays and short answers,
  and prep for interviews I'm taking, drawing on a private story catalog
  (`stories.md`, gitignored) that isn't published

They ship in one plugin because they share the core voice and its linter.
`scripts/voice_lint.py` is a small, dependency-free, warnings-only check for
mechanical tells (em dashes, filler and hype phrases, "not X but Y" framing,
spelled-out contractions, length), with the phrase list in `scripts/tells.txt`.
It's a floor, not a judge of voice.

Nobody else needs to sound like me, so this one is mostly a worked example. Fork
it, run the same kind of analysis on your own writing, and swap in the results.
Quotes in the blog mode come from my public blog. Every other example is
invented, written to match the observed patterns.

### write-readme

Writes READMEs for my own repositories in my house style: short, with
Prerequisites, Usage, To-Do, and References sections, every tool linked, every
literal backticked, and no marketing. Derived from a dozen of my public
READMEs. Like `write-as-jud`, it's a worked example to fork.

## How skills are grouped into plugins

Every installed skill's description sits in Claude's context in every session,
whether or not the skill fires. Bundling unrelated skills charges that cost to
people who wanted one of them. A skill ships as its own plugin unless it
belongs to a family that the same repos want together (`code-health`,
`frontend`) or to a system whose parts depend on each other (`write-as-jud`).

## Contributing

Issues and pull requests are welcome. New skills should follow the structure
that `create-skill` describes, and `claude plugin validate .` should pass before
opening a PR.

## License

MIT
