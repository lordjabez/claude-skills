# Simplify UI: Examples

Invented screens showing the review pass. Each "before" is the shape agents
tend to produce by default.

## Dashboard header

Before:

```text
OVERVIEW                                   (eyebrow)
Project Dashboard                          (h1)
Track the health of your projects at a glance   (subheading)
This dashboard shows key metrics across all active projects.
Use the filters below to narrow results.   (intro paragraph)
```

After:

```text
Projects                                   (h1)
[Filter: Active ▾]   Last synced 2 min ago
```

The eyebrow, subheading, and intro are all explanation. The filter control
labels itself. "Last synced" is a status and stays.

## Metric tiles

Before:

```text
Open Tickets
42
The number of support tickets currently awaiting a response.
```

After:

```text
Open tickets
42  ▲ 6 since yesterday
```

The caption defines the label in more words. The change since yesterday is
a status and earns its place.

## Card grid

Before:

```text
+- card -----------------------------------------------+
| 🚚 Shipments                      (● ACTIVE, pulsing) |
| +- card -------+ +- card -------+ +- card ---------+ |
| | 📦 In transit | | ✅ Delivered | | ⚠️ Delayed     | |
| | 31           | | 208          | | 3              | |
| +--------------+ +--------------+ +----------------+ |
+------------------------------------------------------+
```

After:

```text
Shipments                                  (h1)
3 delayed   31 in transit   208 delivered

Delayed                                    (h2)
#4471   Tulsa    2 days late   [Contact carrier]
#4480   Mobile   1 day late    [Contact carrier]
#4492   Boise    1 day late    [Contact carrier]
```

The page is always active, so the badge goes. Spacing does the grouping the
nested cards did. The delayed shipments are the ones needing action, so they
get the room, and the accent color goes to their buttons.

## Import screen

Before:

```text
Your upload is in the queue. Records are parsed asynchronously.
[Select rows to import]                    (disabled)
```

After:

```text
Reading contacts.csv...
[Import]                                   (disabled)   No rows selected
```

The person cares about their file, whatever the server is doing with it. The
button names its action in every state, and the status beside it says what
it's waiting for.

## Settings section

Before:

```text
Notifications                              (h2)
Notification Preferences                   (h3)
Choose how and when you'd like to be notified about activity.
[ ] Email me when a report is ready
    You'll receive an email as soon as your report finishes generating.
```

After:

```text
Notifications                              (h2)
[ ] Email me when a report is ready
```

The h3 restates the h2, the sentence restates the section, and the hint
restates the checkbox label.

## Empty state

Before:

```text
Welcome to Reports!
Reports help you understand your data. To get started, click the
button below to create your first report. You can customize filters,
choose a date range, and export to CSV or PDF.
[Get started]
```

After:

```text
No reports yet
[New report]
```

## Rarely used public form

A once-a-year benefits form, where some help is justified. Before:

```text
Section 3: Income Information              (h2)
Tell us about your income                  (subheading)
In this section, we'll ask about the money you earned last year. Please
have your tax documents ready. This information helps us determine your
eligibility. All information is kept confidential.
Total wages
[          ]
```

After:

```text
Income                                     (h2)
Total wages in 2025
From box 1 of your W-2. Add them if you have more than one.
[          ]
```

The label now carries the year, which removes the need for the intro. One
hint line stays at the field, because people won't know where to find the
number. The confidentiality note, if the agency requires it, belongs once
in the form's footer or consent step, rather than in every section.

## Destructive action

Before:

```text
Are you sure?
This action will permanently remove the selected items from your account.
Please make sure you have exported anything you need before proceeding.
[Cancel] [OK]
```

After:

```text
Delete 14 invoices?
This can't be undone.
[Cancel] [Delete]
```

The consequence stays because it changes the decision. The button says
what it does.
