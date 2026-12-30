---
name: improve-logging
description: >-
  Evaluates a codebase's logging and improves it: moves stray prints and mixed
  libraries onto the language or framework's native logger with one central
  configuration, makes output consistent and parseable with timestamps,
  severity, and correlation IDs, corrects misused log levels, removes noise,
  adds logging where a future failure would otherwise be undiagnosable, fixes
  logging that costs performance, and keeps secrets and personal data out of
  the output. Use when a developer asks to review, audit, clean up,
  standardize, fix, or add logging, to replace print or console.log with a
  logger, to switch to structured or JSON logs, to quiet noisy logs or cut log
  volume or cost, or says the logs were no help during a bug or an incident,
  in any language, even if the word "logging" never appears. Not for adding
  metrics, tracing, or an observability vendor's SDK.
---

# Improve Logging

Logs are read by two audiences: a person debugging at a bad moment, and the
machine that stores, searches, and alerts on them. Judge every line by whether
it helps one of them, and every change by whether it breaks the other.

Open [reference.md](reference.md) in step 1 for the search patterns, and again
in step 3 for the native logger, lazy-evaluation idiom, context mechanism, and
linter rules of each language being changed.

If the developer asked only for an evaluation or audit, stop after step 2.

## 1. Inventory

Read before judging. Collect:

- **Languages, frameworks, and runtime.** A Lambda, a container, a CLI, and a
  library each want different output, and the framework often ships logging
  that the code is bypassing.
- **Every logging call and print.** Use the search patterns in
  [reference.md](reference.md). Count by mechanism and by level; the counts go
  in the report.
- **Configuration.** Where handlers, formats, and levels are set, how many
  places do it, and whether the level can change without a code change.
- **Destination.** Where the output lands (stdout, a file, CloudWatch, an
  aggregator), since that decides the format.
- **Real output.** Run the app or its tests and read actual lines. Duplicated
  lines, missing timestamps, and unreadable noise show up here and nowhere in
  the source.
- **Consumers.** Search the repo, including infrastructure code, for anything
  that parses the current output: metric filters, alarms, saved queries, log
  shippers, and tests that assert on log text. Dashboards and alerts kept
  outside the repo can't be seen, so ask the developer whether any exist
  before changing a format or a message they might match.

## 2. Evaluate and report

Check the inventory against each area below and report findings grouped by
area, with `file:line` for each, ordered by how much the fix helps.

| Area | What good looks like |
| --- | --- |
| Mechanism | One logger, the language or framework's own, obtained the same way everywhere and configured once at the entry point. Libraries never configure handlers. |
| Format | One event per line in one format. Timestamp in ISO 8601 UTC, level, logger name, and message on every line. |
| Context | A request, job, or correlation ID on every line of a unit of work, attached once and carried automatically. |
| Messages | Constant text with the variable parts as fields or arguments, so lines group and search. One name per field everywhere, units in the name (`duration_ms`). |
| Levels | Each level means the same thing across the codebase (table below). |
| Signal | Every line answers a question someone will ask. |
| Coverage | A failure at any boundary or decision point leaves enough to diagnose it without a redeploy. |
| Errors | Each failure logged once, where it is handled, with the stack trace and the identifiers needed to reproduce it. |
| Cost | Logging does no work when its level is off, and no blocking I/O on a hot path. |
| Safety | No secrets, credentials, or personal data. Values from outside can't forge a log line. |

### Levels

| Level | Meaning | Production |
| --- | --- | --- |
| CRITICAL / FATAL | The process can't continue | On, pages someone |
| ERROR | An operation failed and a person should look | On, counted or alerted |
| WARNING | Unexpected but handled, or heading toward failure: a fallback used, a retry needed, a limit close | On |
| INFO | Lifecycle and business events an operator wants: startup, a request or job finished with its outcome | On |
| DEBUG | Detail for a developer diagnosing one problem | Off |

The usual mistakes run in both directions: a caller's bad input or a routine
miss (validation failure, 404, cache miss) logged as ERROR or WARNING, and a
real failure logged at INFO with "error" in the text. An ERROR nobody would act
on belongs at a lower level, because it teaches people to ignore the level.

### Decisions for the developer

Recommend, then ask, before either of these. Everything else proceeds.

- **A new dependency.** Prefer what the language or framework already has.
  Propose a library only when the native option can't do structured output or
  context, and say what it buys.
- **A format change that a consumer parses**, including text to JSON. JSON
  lines suit output that an aggregator ingests; readable text suits a CLI or a
  local tool. Pick by destination.

## 3. Improve

Work in this order, so each pass builds on the one before, and commit or at
least checkpoint between passes so a reviewer can read them separately.

1. **Foundation.** One configuration at the entry point: handler, format,
   timestamp, level read from the environment. Add the context mechanism so
   IDs attach automatically.
2. **Convert.** Move prints and stray libraries onto the logger, with
   arguments passed for lazy formatting. A CLI's results on stdout are program
   output and stay as they are; its diagnostics go to stderr through the
   logger.
3. **Relevel.** Apply the table. Fix errors logged at several layers so each
   is logged once, with its stack trace, where it is finally handled.
   Exceptions caught and dropped silently get a log line or a comment saying
   why silence is right.
4. **Remove.** Function entry and exit lines, "here" and "got to step 2"
   leftovers, commented-out log calls, lines that repeat what the framework
   already logs, and success messages for operations that can't fail
   interestingly.
5. **Add.** Where a future failure would otherwise leave nothing:
   - startup, with version and effective non-secret configuration
   - one line per finished request or job, with outcome, duration, and counts
   - outbound calls: target, duration, outcome, retries
   - decisions that aren't obvious from the inputs: a fallback taken, a record
     skipped, a feature flag consulted
   - security events: failed sign-ins, denied access, privilege changes
6. **Cost.** Replace eager string building with the logger's lazy form. Guard
   arguments that are expensive to compute. Turn per-item lines in hot loops
   into a summary line or a DEBUG line. Stop logging whole payloads. Move
   blocking handlers off the request path.
7. **Safety.** Remove secrets and personal data at the call site, and log an
   identifier in place of the content. Add a redaction filter only as a
   backstop. If a secret was reaching the logs, tell the developer: it may
   sit in log storage already and need rotating.

In a large codebase, settle the conventions and finish pass 1 in the main
session, then hand passes 2 through 7 to subagents one directory or service at
a time, giving each the conventions and the relevant language section of the
reference.

## 4. Verify

- Run the tests. Fix tests that asserted on the old log text only where the
  change was intended.
- Run the app and read the new output. For JSON, pipe it through `jq` to prove
  every line parses, including one with a stack trace.
- Trigger a failure path and confirm the lines alone say what failed, for
  which request, and why.
- Set the level to DEBUG and to WARNING through the environment and confirm
  the output follows.
- Read the diff for behavior changes. Logging edits shouldn't alter control
  flow, swallow an exception that used to propagate, or evaluate something
  with side effects.

## 5. Record

Write the conventions (logger acquisition, format, field names, level
meanings) into the project's contributor documentation or CLAUDE.md, in a few
lines, so new code follows them. Where the project already runs a linter, turn
on its logging rules from [reference.md](reference.md).

Close with a report: counts before and after by mechanism and level, what
changed in each pass, consumers that need updating, and anything left alone
with the reason.

## Failure modes

- **Every print converted.** Program output, CLI results, and test fixtures
  aren't logging. Convert diagnostics only.
- **Lines doubled after the change.** A handler was added at two levels of
  the logger hierarchy, or the framework's handler is still attached. Read the
  real output.
- **An alarm goes quiet.** A message or field it matched was renamed. Step 1's
  consumer search exists for this; list every renamed message in the report.
- **More logging, less signal.** Added lines default to DEBUG unless an
  operator needs them in production.
- **A rewrite of working logging.** A codebase already consistent on a
  reasonable library keeps it. Fix what is inconsistent within it.
