---
name: write-application
description: >-
  Writes job and program applications in Jud's voice: cover letters, "why
  us" and motivation essays, application short answers, achievement prompts
  ("tell us one to three things you caused to happen"), fellowship, course,
  and leadership-program applications, and his side of a job interview:
  prepared answers, behavioral stories, and leadership-principle prep. Use
  whenever he asks to apply for, write a cover letter for, answer the
  questions on, or prep for an interview at a company, role, or program,
  or to tailor an earlier application to a new role, even if the word
  "application" never appears. Draws on his private story catalog. Not for
  interview guides he gives as the interviewer (write-agenda), resumes or
  bios (write-feedback), or proposals.
allowed-tools: Bash(${CLAUDE_SKILL_DIR}/../write-as-jud/scripts/voice_lint.py *)
---

# Write Application

This builds on the core voice in the `write-as-jud` skill
([../write-as-jud/SKILL.md](../write-as-jud/SKILL.md)). Read that first if it
isn't already loaded. This file covers only what changes, and wins where the
two differ.

Derived from cover letters, "why us" essays tailored to several roles,
fellowship and course applications, achievement prompts, and interview prep
notes. Every example in this skill is invented.

An application is the one place he argues his own case, so the voice runs a
notch more earnest than the blog, but it still sounds like a person who'd be
fun to work with. He's specific, he names his weak spot before the reader
finds it, and he closes by asking for the conversation.

## Start from the story catalog

His real stories, prepared answers, quotes, and career facts live in a
private file next to this one, [stories.md](stories.md). It is never
published. Read it before drafting anything, and pick stories and facts from
it rather than from memory.

- Use only what the catalog, the posting, or he supplies. Never invent a
  number, a quote, a timeline, or an outcome. Where the catalog records two
  versions of a fact, use the one he confirms, or ask.
- If the file is missing (an installed copy of the plugin won't have it), ask
  him where it is before drafting. Don't fall back to invented stories.
- When he tells a new story or adds detail to an old one in the course of the
  work, offer to add it to the catalog in the same format.

## Pick the form

| Writing | Open |
| --- | --- |
| Cover letter, or a "why this company" note to a recruiter | [cover-letters.md](cover-letters.md) |
| Essay or short-answer questions on an application form, motivation statements, achievement prompts | [essays.md](essays.md) |
| Prep for an interview he's taking: prepared answers, behavioral stories, leadership-principle notes | [interview-answers.md](interview-answers.md) |

Invented examples of each: [examples.md](examples.md). Open it before
drafting a full letter or answer set.

## What every form shares

- **Read the posting or prompt first** and answer what it asks, in its order.
  Mirror its key terms where they're true of him.
- **Tailor the middle, reuse the frame.** He keeps a stable opening paragraph
  about who he is and a stable closing one about why he cares, and rewrites
  the middle for each role. When tailoring an earlier answer, change the
  paragraph that argues fit and leave the rest.
- **Lead with the public-sector throughline**: years building for
  government, the domains, and promoting human flourishing. Pull the exact
  figures from the catalog, since they change over time.
- **One story per point**, told before-action-outcome, with a quote from a
  customer or colleague when the catalog has one. A link to the blog or a
  public write-up beats a paragraph of claims.
- **Name the gap and answer it.** A missing language, a lapsed credential, no
  formal training: say it plainly, then give the evidence he learns fast or
  the plan to close it.
- **Personal use counts.** If he uses the company's product, say how,
  specifically, with one detail only a real user would know.
- Keep one aside per answer. It shows a person wrote it. More than that reads
  as glib in a document whose reader is deciding whether to hire him.

## Check the draft

Run the linter on the draft first, and fix the findings that are real
tells:

```bash
${CLAUDE_SKILL_DIR}/../write-as-jud/scripts/voice_lint.py --mode application FILE
```

Then:

1. Does every claim trace to the catalog, the posting, or something he said?
2. Does it answer the exact question asked, in the order asked?
3. Is there a specific story or number where a generic claim sits?
4. Is any weak spot named and answered, rather than hidden?
5. Does a cover letter end by asking for the conversation?
6. Could it lose a third of its words?
