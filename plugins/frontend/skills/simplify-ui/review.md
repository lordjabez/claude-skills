# Simplify UI: Fresh Reviewer

A subagent that didn't build the screen catches what the linter can't judge:
pills on normal states, the same count shown twice, a label in the system's
words, or a side detail given the most room. Screens built with this skill
rarely need it.

Start one subagent on a mid-size model such as Sonnet. Give it the paths
below and none of the reasoning behind the design:

```text
Review these screens for things to simplify. Don't edit any files.

Rules: <path to simplify-ui/SKILL.md> (its rules only; don't run its workflow)
Who uses each screen, how often, and for what: <one line per screen>
Lint output, including the screenshot paths to open: <paths>

For each screen, reply with only removals, merges, and rewordings. Give each
as the element, the change, and the rule it breaks. Don't suggest additions,
and don't restyle for taste. Leave out anything you'd defend only weakly.
"Nothing to cut" is a good answer.
```

Weigh each item against the rules, apply the ones that hold, and tell the
developer which were rejected and why. Then rerun the linter. Don't start
another review: a reviewer asked again keeps finding cuts, and they start to
reach content people need.
