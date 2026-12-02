---
name: simplify-ui
description: >-
  Keeps interface text and hierarchy sparse: every word on screen must be a
  label, a value, or a live status, with no eyebrows stacked over headings
  and subheadings, intro paragraphs, captions that explain a section, or
  help text people stop reading after their first visit. Use whenever
  Claude builds or changes a page, screen, form, dashboard, admin tool,
  component, or HTML artifact in any framework, and when a developer says a
  UI is cluttered, wordy, busy, noisy, or has too much text, or asks to
  tighten, declutter, or review its copy, even if "simplify" is never said.
---

# Simplify UI

Interfaces are for doing things. Text that explains the interface gets read
once, if at all, and then sits in the way for every visit after. Build
sparse from the start, and cut on review.

## The test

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
  Nothing next to a button restates what it does.
- **Empty states say what's missing and offer the action.** "No reports
  yet" and a "New report" button. No tutorial.
- **Numbers carry their own meaning.** Label the metric and show the value.
  A caption explaining what the metric means belongs in documentation.
- **No decorative text.** Badges, pills, and icons with words earn a place
  only as status.

## Text that stays

Some text looks like explanation but works as a label at the point of use.
Keep it, placed at the field or control it applies to, never gathered in
an intro block:

- Format hints where input needs a format ("MM/DD/YYYY", "Digits only").
- Error messages, which say what's wrong and how to fix it.
- Consequences of irreversible or costly actions, in the confirmation
  itself ("Deletes 14 invoices. This can't be undone.").
- Units and time zones next to values that would be ambiguous without them.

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
   other text only when the rarely-used-interface section calls for it.
2. **Review pass before finishing,** and when asked to declutter an
   existing UI: list every visible text node on each screen, mark each as
   label, value, status, or explanation, and delete the explanations not
   covered by "Text that stays". Then count heading levels per region and
   collapse any stack deeper than one.
3. **Check:** run `check-accessibility` on the result and fix what it
   reports.

[examples.md](examples.md) has before-and-after rewrites of common screens.
Open it when the review pass leaves doubt about what to cut.
