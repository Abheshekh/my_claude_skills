# Plan file formats

All files live in `docs/done_development/<feature>/plans/`.

## PLAN.md

```
# <feature>: plan

## 1. Goal and requirements
Goal in 1–3 sentences.
R1, R2, ... Each with its edge cases and error behaviour.

## 2. Context for the builder
- Subagent rules (copy the block below, verbatim)
- Decisions and rules from the chat
- Repo conventions: naming, error handling, logging, style
- Reference code to imitate: path:function — what to copy from it
- Gotchas

## 3. Files
| Path | Create / Change | Why |

## 4. Interfaces
| Name | Signature | Returns | Job (one line) |
Tricky logic: numbered steps under the table. No code.

## 5. Data models / schemas

## 6. Decisions and things to avoid
| Decision | Reason |
Avoid: ...

## 7. Allowed dependencies
None. (Or the list approved in Phase A.)

## 8. Tasks
- [ ] T1: <job> | size: S | wave: 1 | files: <paths> | verify: <command> → <expected result>
- [ ] T2: <job> | size: M | wave: 2 | files: ... | verify: ...
- [ ] T3: <job> | size: M | wave: 2 | files: ... | verify: ...

## 9. Out of scope
Includes failures already listed in BASELINE.md.

## 10. Acceptance criteria
AC1: ...
AC2: ...

## 11. Open questions
None. (Must be empty before the build starts.)

## 12. Changelog
| When | Change | Why |
```

Task rules:
- Small. Buildable alone. In order.
- Each names its files and a verify command with the expected result.
- Tests before the code they test, where practical. For a test-first task,
  verify = "test fails for the expected reason".
- No decision left unstated. The builder follows tasks literally.
- Size: S = mechanical (one file, existing pattern, config, rename, docs).
  M = normal feature work (clear scope, 1–3 files, some logic, its tests).
  L = hard (design choice inside the task, concurrency, security, data
  migration, cross-module change, tricky algorithm). Unsure → the larger.
  An L task that can be split into M tasks should be split.
- Wave: tasks in one wave run at the same time. Same wave only when they
  share no file, neither needs the other's output, and their verify
  commands cannot collide (ports, database, build output, lockfile,
  generated code, migrations). Unsure → next wave.
- A verify command in a shared wave must be scoped to the task (one test
  file or one command), never the full suite.

### Subagent rules (copy into §2)

```
- Builder: do your tasks in order. Tick [x] only after the task's verify passes.
  In a parallel wave you do not tick; report the task as verified and main ticks.
- Builder: touch only the task's files. Need another file or a dependency?
  Stop and report.
- Builder: never edit a test from an earlier task to make it pass.
  If a test looks wrong, report it.
- Tester: run TEST_PLAN.md only. Record results in TEST_RESULTS.md. Fix nothing.
- All: reply to main in ≤10 lines. Details go in files.
```

## TEST_PLAN.md

```
# <feature>: test plan

## Automated tests
| ID | AC | Command (from repo root) | Input | Expected output (exact text or regex) | Exit code |

## AC → tests
| AC | Tests |

## Manual checks (not run by tester)
| ID | AC | What to check | How | Passes when |
```

Must include:
- The full lint command and the full test command as rows.
- At least one test per AC.
- Every edge case from PLAN.md §1.
- Exact expected results. Mark regex as `regex: ...`.

## BASELINE.md

```
# <feature>: baseline (before any change)
| Command | Pass | Fail | Notes |

Failing before this feature:
- <test name>
```

## TEST_RESULTS.md

Written by the tester. Main adds FAIL rows for failed manual checks.
Each run is appended. Never overwrite earlier runs.

```
## Run N: <build | fix round k | manual>
| ID | Result | Actual (short) | Notes |
```

Result is PASS or FAIL. For the full lint/test rows, failures already in
BASELINE.md don't count; list them under Notes as pre-existing.
