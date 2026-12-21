---
name: simplify-ui
description: >-
  Keeps interfaces sparse in both text and visuals. Every word on screen must
  be a label, a value, or a live status, with no eyebrows, intro paragraphs,
  or help text people stop reading after their first visit. Every border,
  color, shadow, icon, badge, and animation must show state, grouping,
  priority, or what's interactive. Use whenever Claude builds or changes a
  page, screen, form, dashboard, admin tool, component, or HTML artifact in
  any framework, and when a developer says a UI is cluttered, wordy, busy,
  noisy, over-decorated, or looks AI-generated, or asks to tighten,
  declutter, or review its copy or styling, even if "simplify" is never said.
allowed-tools: Bash(${CLAUDE_SKILL_DIR}/scripts/ui_lint.py *)
---

# Simplify UI

Interfaces are for doing things. Text that explains the interface gets read
once, if at all, and then sits in the way for every visit after. Decoration
competes with the content on every visit. Build sparse from the start, and
cut on review.

## The text test

Every piece of text on screen has to be one of these:

| Kind | Examples |
| --- | --- |
| **Label** | Page title, field label, column header, button text, nav item, a section heading that helps someone find their place |
| **Value** | The data itself: names, amounts, dates, counts |
| **Status** | Live state that changes: "Saved", "3 errors", "Last synced 2 min ago", "Overdue", an empty state saying what's missing |

Anything else is explanation: a sentence describing what a section shows,
an intro under a page title, a tooltip restating its label, a tagline,
reassurance ("Don't worry, you can change this later"), or a description
of how to use a control whose label already says it. Cut it.

## Structure rules

- **One heading per region.** A region gets a heading or nothing. Never
  stack an eyebrow, a heading, and a subheading, and don't add a subheading
  that restates the heading in more words.
- **No intro paragraphs.** The page title is followed by the content or the
  first control.
- **Fewer, flatter sections.** If a heading sits over a single card or
  control, drop the heading. If two adjacent sections each hold a few
  items, merge them.
- **Labels are short nouns; buttons are verbs.** "Export CSV" says it all.
  Nothing next to a button restates what it does. A disabled button keeps
  its action label, and what it's waiting for goes beside it as a status.
- **Use the person's words.** Name things as the people using the screen
  would. Database fields, queue states, architecture, the tech stack, and
  wording from the build request stay out of the interface.
- **Empty states say what's missing and offer the action.** "No reports
  yet" and a "New report" button. No tutorial.
- **Numbers carry their own meaning.** Label the metric and show the value.
  A caption explaining what the metric means belongs in documentation.
- **Status by exception.** A badge or pill marks something that differs from
  normal or needs action. A state that is always true gets no badge.

## The visual test

Every border, background, color, shadow, icon, and animation has to show one
of these: **state**, **grouping**, **priority**, or **what's interactive**.
Anything else is decoration. Cut it.

- **Separate with space first,** then a divider, then a card. A card holds an
  item that stands on its own, and cards don't nest.
- **Size follows priority.** The main task gets the most room and secondary
  details stay compact. Equal tiles are for items of equal weight.
- **Motion means work in progress or a change** the person needs to notice.
  Anything at rest stays still.
- **Icons aid recognition.** Use one consistent set, and only where the icon
  is faster to find than the word. No emoji in headings, navigation, or
  controls.
- **Palette and type come from the project's design system or brand,** and
  its rules win over these. Without one, use neutrals, one accent color
  reserved for actions and selection, flat fills, and a plain sans-serif.

## Text that stays

Some text looks like explanation but works as a label at the point of use.
Keep it, placed at the field or control it applies to, never gathered in
an intro block:

- Format hints where input needs a format ("MM/DD/YYYY", "Digits only").
- Error messages, which say what's wrong and how to fix it.
- Consequences of irreversible or costly actions, in the confirmation
  itself ("Deletes 14 invoices. This can't be undone.").
- Units and time zones next to values that would be ambiguous without them.
- Facts that change whether someone proceeds, such as who will see what they
  submit, at the point where they decide.

## Interfaces people use rarely

The premise behind cutting help text is that people learn an interface and
stop needing it. That holds for tools people use daily or weekly. It holds
less for a form someone fills out once a year or once in their life, such
as a benefits claim, a license renewal, or a voter registration lookup.

Use judgment there, biased toward less:

- Start sparse anyway, and add help only where someone would otherwise
  stall or get it wrong, such as a field asking for a number they have to
  go find, or a question with legal consequences.
- Put each piece of help at the field it helps with, as a single hint line.
  Never as an intro block at the top of the page.
- One sentence, plain words. If a field needs a paragraph, the question
  itself probably needs rewording.
- Clear labels beat added hints. Fix the label first.

## Accessibility

Don't add text up front in anticipation of accessibility requirements.
Build sparse, then run `check-accessibility`
(`${CLAUDE_SKILL_DIR}/../check-accessibility/SKILL.md`) and fix what it
finds. Its findings, such as a missing label, a region without an
accessible name, or a skipped heading level, take precedence over
anything here. When a visible heading is cut, keep the heading outline
intact for screen readers: don't skip levels among the headings that
remain.

## Workflow

1. **Building:** write labels, values, and statuses only. Reach for any
   other text only when the rarely-used-interface section calls for it. Lay
   out with spacing and type before adding any container or color.
2. **Lint,** before finishing and when asked to declutter an existing UI:
   `"${CLAUDE_SKILL_DIR}/scripts/ui_lint.py" URL_OR_FILE... --out DIR`, with
   DIR outside the repo. It flags likely clutter, lists all visible text, and
   saves a screenshot. Findings are advisory, so keep what passes the tests.
   First run: `uv run --with playwright playwright install chromium`.
3. **Review pass:** mark each line of the text list as label, value, status,
   or explanation, and delete explanations not covered by "Text that stays".
   Then open the screenshot, name what each container, color, icon, and pill
   shows, and remove those that show nothing.
4. **Fresh reviewer,** only when decluttering a UI built without this skill
   or when a developer asks for one: follow [review.md](review.md), once.
5. **Check:** run `check-accessibility` on the result and fix what it
   reports.

[examples.md](examples.md) has before-and-after rewrites of common screens.
Open it when the review pass leaves doubt about what to cut.
