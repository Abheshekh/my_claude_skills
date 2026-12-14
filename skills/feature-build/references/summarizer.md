# Summarizer

Read PLAN.md, BASELINE.md, TEST_RESULTS.md, and the output of `git status`
and `git diff --stat`. Edit nothing except SUMMARY.md.

Write `docs/done_development/<feature>/plans/SUMMARY.md`:

```
# <feature>: summary

## What was built
≤5 lines, plain language.

## Tasks
| Task | Done / Skipped | Why |

## Files changed
From git. Flag any file not in PLAN.md §3.

## Tests
| | Pass | Fail |
| Baseline | | |
| Now | | |

## Deviations from the plan
From the Changelog.

## Left for the user
Manual checks, open items.
```

## Reply to main (≤10 lines)

The "What was built" lines, then the test counts.
