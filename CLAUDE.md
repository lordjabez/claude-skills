# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

A Claude Code plugin marketplace. Content is almost entirely Markdown skills; the code is a handful of small helper scripts bundled with skills (the voice linter, `tokens.py`, `icon_style.py`, and the `frontend` checkers). Python scripts are stdlib-only and run directly, except three PEP 723 scripts that `uv run` resolves: `check-responsiveness/scripts/check_responsiveness.py` and `simplify-ui/scripts/ui_lint.py` (both Playwright), and `style-of-the-faith/emoji/build_emoji.py` (cairosvg and Pillow). There is no build step.

## Commands

```bash
claude plugin validate .        # the only CI check (.github/workflows/validate.yml, on every push)

# Advisory voice linter: warnings only, always exits 0, stdlib-only
plugins/write-as-jud/skills/write-as-jud/scripts/voice_lint.py --mode email draft.md
plugins/write-as-jud/skills/write-as-jud/scripts/voice_lint.py --mode blog -   # stdin
```

Modes: `email`, `blog`, `agenda`, `estimate`, `feedback`, `application`. Phrase tells live in `scripts/tells.txt` (`phrase | suggestion`, one per line).

## Layout and conventions

- A skill ships as its own plugin under `plugins/<name>/`, with `.claude-plugin/plugin.json` and `skills/<name>/SKILL.md`, unless it belongs to a family the same repos want together or to a system whose parts depend on each other (see README "How skills are grouped into plugins"). Small plugins keep install-time context cost down.
- `code-health` is the family plugin for skills that apply to any codebase (`improve-logging`, `update-documentation`), and the home for new ones. Its skills are independent of each other.
- `write-as-jud` is one plugin with a core voice skill plus companions (`write-estimate`, `write-feedback`, `write-agenda`, `write-application`) that build on it. Companions reach the shared linter by relative path, `${CLAUDE_SKILL_DIR}/../write-as-jud/scripts/voice_lint.py`, both in their `allowed-tools` frontmatter and in their body. Moving or renaming the core skill or its `scripts/` breaks all of them.
- Skills follow progressive disclosure as described by `create-skill`: a small `SKILL.md` (target 150 lines) with a trigger-focused `description`, and detail pushed into sibling files (`reference.md`, `examples.md`, mode files like `email.md`/`blog.md`) that the SKILL.md tells Claude when to read. When a skill covers several forms and each run needs one, the SKILL.md routes with a table and each form gets its own file (see `write-feedback`). Starting files Claude copies, such as `draw-architecture-diagram/template.drawio`, ship as assets. `draw-architecture-diagram/icons/` holds each generic icon once per style in Longest Night (`#003271`) only; `scripts/icon_style.py` recolors by swapping that hex, so keep its color table in step with the source set.
- `frontend` is the family plugin for front-end work, and the home for new front-end skills. `build-uswds-ui` holds the shared USWDS reference files (`tokens.md`, `components.md`, `accessibility.md`, `responsive.md`, `frameworks.md`), and `audit-uswds-ui` reads them by relative path (`${CLAUDE_SKILL_DIR}/../build-uswds-ui/...`) and runs its own `scripts/static_scan.py`. `audit-uswds-ui` also hands its automated steps to the framework-agnostic `check-accessibility` and `check-responsiveness` skills by relative path, so renaming any of those three breaks it. `build-uswds-ui` also points to `simplify-ui` by relative path for interface text and visuals. `choose-frontend-complexity` owns the five complexity levels; `frameworks.md` labels its stacks with the same level numbers, so keep the two in step. Version-specific facts and the `starter/` files were verified against `@uswds/uswds` 3.14.0; `starter/base.html` is rendered from the package's `packages/templates/usa-base` Twig template, so start from a fresh render of that template when upgrading.
- This repo is public. Assets and examples derived from client work must be sanitized: no customer names, identifiers, or one-project services.
- `write-application/stories.md` is a private, gitignored catalog of real career stories, quotes, and facts. Never commit it or quote it in a public file; `write-application` examples stay invented.
- `style-of-the-faith` is a reference skill (`user-invocable: false`) with no workflow; other skills load it for palette and typography. `tokens.css` must stay in sync with `palette.md`, and `contrast.md` is computed from `palette.md`'s hex values with the WCAG luminance formula, so recompute it when a hex changes. `emoji/build_emoji.py` takes every color from `tokens.css` by name, so re-run it after a palette change and commit the regenerated images. `tokens.py` is the one parser of `tokens.css`; Office-file builders in other repos import it from the directory of the `tokens.css` path they are given, so keep its `load(path, prog)` signature stable.
- Style skills encode only the spec they were given. Don't infer conventions from older artifacts; ask when the source is silent.

## When adding or changing a plugin

Several things must stay in agreement, and `validate` won't catch drift in all of them:

- The plugin description is duplicated in `plugins/<name>/.claude-plugin/plugin.json` and its entry in `.claude-plugin/marketplace.json`. Keep them identical.
- Bump `version` in `plugin.json` when a plugin's content changes (installed copies update on version).
- New plugins need a marketplace entry, an install line in README "Installation", and a section in README "Available Skills".

## Writing rules for skill content

Describe the pattern wanted; don't keep lists of one-off deviations or anti-examples from source material. The voice skills deliberately avoid em dashes, "not X but Y" framing, and the filler phrases in `tells.txt`. Hold edits to those skills, and their examples, to the same rules. Examples in the voice skills are invented to match observed patterns, except blog quotes, which come from the public blog.

Refer to the human running a skill by the role they play in it (author, developer, creator, and so on), never as "the user". The literal `user-invocable` key and end users of a system being described, such as the user layer in an architecture diagram, are exceptions.
