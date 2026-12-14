---
name: feature-build
description: Multi-model feature workflow for Claude Code. Opus plans in plan mode and sizes every task; subagent builders run on Haiku, Sonnet or Opus by task size, in parallel where the plan allows; a Haiku subagent tests; the main session verifies. Use whenever the user says "build this feature", "build the feature we discussed", "feature-build", "plan and build", "multi-model build", "run the feature workflow", or "resume feature-build", or asks to plan a feature and then build it with subagents. Do not use for one-line fixes, quick edits, or questions about code.
metadata:
  author: "Abheshekh Akula"
  created_at: "2026-11-03"
  updated_at: "2026-11-14"
---

# Feature Build

Plan with Opus. Size every task. Build each task on the cheapest model that can
do it. Run independent tasks in parallel. Test with Haiku. Verify in the main session.
The plan files are the only handoff. Subagents never see this chat, so anything
not written in PLAN.md does not exist for them.

## Roles

| Role | Model | Effort | Does | Never does |
|---|---|---|---|---|
| Main session | opusplan (Opus in plan mode, Sonnet after) | session | plans, sizes, orchestrates, verifies | edits app code or tests |
| Plan critic | sonnet · opus for a Large feature | high | cold-reads the plan, lists guesses | edits anything |
| Builder | by task size (below) | by task size | implements tasks, fixes failures | touches files outside its task |
| Tester | haiku | low | runs TEST_PLAN.md, records results | fixes anything |
| Reviewer (Large only) | opus | high | reads the diff against the plan | edits anything |
| Summarizer | haiku | low | writes SUMMARY.md | edits code |

- Main edits only files in `docs/done_development/<feature>/plans/`.
- PLAN.md is the single source of truth. To change anything, update PLAN.md
  first and log it under "Changelog". Then hand off. The builder only follows
  what is written.
- Subagent role prompts live in `references/`. To spawn one: read its file,
  pass its full text plus the plan folder path and the inputs it lists as the
  prompt. Set `model` on the Agent call from the tables here (alias: haiku,
  sonnet, opus). Set `effort` too when the Agent tool has that parameter; if
  it does not, skip it and say so once in the final report.
- Subagents reply to main in ≤10 lines. Details go in files. This keeps main's
  context free for verification.

## Sizing

Sizes are decided in Phase A, by Opus, and written in PLAN.md. The user can
override any of them.

### Task size → builder

| Size | The task is | Model | Effort | Tries |
|---|---|---|---|---|
| S | mechanical: one file, a pattern already in the repo, config, rename, boilerplate, docs | haiku | medium | 2 |
| M | normal feature work: clear scope, 1–3 files, some logic, its tests | sonnet | medium | 3 |
| L | hard: a design choice inside the task, concurrency, security, data migration, cross-module change, tricky algorithm | opus | high | 3 |

- Unsure between two sizes → the larger one.
- Fix mode runs one size above the task that failed: S→M, M→L, L→L with
  effort xhigh. A second fix round always runs as L.

### Feature size → how the run goes

| Feature | Is | Critic | Reviewer |
|---|---|---|---|
| Small | ≤3 tasks, none L | skip | no |
| Medium | 4–10 tasks, or any L | sonnet | no |
| Large | >10 tasks, or ≥3 L, or it touches auth, payments, a data migration or a public API | opus | yes |

State the feature size and the reason in one line when you present the plan.

## Waves (parallel work)

PLAN.md §8 gives every task a wave number. Waves run in order. Tasks in the
same wave are independent and run at the same time.

Two tasks share a wave only if all of these hold:
- No file in common.
- Neither needs the other's output.
- Their verify commands cannot collide: ports, database, build output,
  lockfile, generated code, migrations.

Unsure → next wave. A plan where every wave has one task is a correct plan.

## The feature

The feature is what this chat discussed, or what the triggering message
describes. If there is nothing concrete to plan from, ask what to build and stop.

## Phase 0: Preflight

If a check fails, tell the user the fix and stop.

1. Feature name: use the one given, else pick a kebab-case name.
   If `docs/done_development/<feature>/plans/` exists, ask: resume or start fresh?
   Resume → go to "Resume".
2. Plan mode is on. Else: "Press Shift+Tab until plan mode shows, then say go."
3. You should be Opus now. If not: "Run /model opusplan, then say go."
   (opusplan switches to Sonnet after approval; plain Opus does not.)
4. `CLAUDE_CODE_SUBAGENT_MODEL` is unset. It can override every subagent's model.
   If you can't check it in plan mode, ask the user.
5. Git tree is clean. If dirty, ask how to proceed.

## Phase A: Plan (plan mode, read-only)

1. Read README, CONTRIBUTING, CLAUDE.md, existing `docs/done_development/`, and all code
   the feature touches. Find the lint and test commands.
2. Inspect what you need to see for real: API responses, DB schema, UI
   structure. Read-only commands only. Note outputs worth saving.
3. Collect every decision, rule and constraint from this chat.
4. Ask ALL questions in one message. Number them. Give each a proposed default,
   so the user can reply inline ("3: no, use X"). If none, say so.
5. Ask now about any new dependency. Default: none.
6. If the work exceeds ~15 tasks, propose milestones. Plan milestone 1 only.
7. Give every task a size (S / M / L) and a wave. Work out the feature size.
8. Read `references/plan-format.md`. Present the plan. It IS the full PLAN.md
   and TEST_PLAN.md content, not a summary. "Open questions" must be empty.
   Under it, one line: feature size, reason, how many builders per model.

## Phase A2: Record (after approval, now on Sonnet)

Note the time (`date '+%H:%M'`) at the start of each phase from here on.

1. Create branch `feat/<feature>`. Do not commit.
2. Save PLAN.md and TEST_PLAN.md exactly as approved. Don't rewrite them.
3. Save the noted raw outputs under `docs/done_development/<feature>/plans/raw/`.
4. Cold-read check, unless the feature is Small: spawn the plan critic
   (`references/plan-critic.md`) now, so it reads while you do step 5.
5. Run lint + full tests. Write BASELINE.md (format in plan-format.md).
6. When the critic returns: patch the plan files for each real gap and log it
   in the Changelog. If a patch needs the user's decision, stop and ask.
   Max 2 rounds.
7. Run the usage check (see Rules).
8. Don't create TEST_RESULTS.md. Go to Phase B without waiting for an OK.

## Phase B: Build (orchestrate only)

Work through the waves in order. For each wave:

1. One task in the wave → spawn one builder (`references/builder.md`, mode:
   build) with that task ID, on the model and effort for its size. It ticks
   its own task. Consecutive one-task waves of the same size → one builder,
   all those task IDs, in order.
2. Several tasks in the wave → spawn one builder per task in a single message,
   so they run in parallel. At most 3 at once; more → batches of 3. Pass
   `parallel: yes`: these builders do not tick. Wait for all of them. Tick each
   task whose builder reports it verified.
3. After a parallel wave: run lint and re-run that wave's verify commands
   once, together. A failure here means the tasks interacted → send the
   failing task to a builder in fix mode before the next wave.
4. A builder reports a blocker → let the rest of the wave finish, then stop
   and show the blocker to the user.
5. Tasks still unticked and no blocker → spawn again for those tasks.

When all tasks are ticked:

6. Spawn the tester (`references/tester.md`).
7. FAIL rows → builder in fix mode with the failing test IDs, one size up (see
   Sizing) → tester again. Failures in files that don't overlap can go to
   separate fix builders in parallel, same limits as a wave.
8. Run the usage check.

Implement nothing yourself, not even small fixes. The run tests whether the
plan alone is enough; main-session fixes hide plan gaps.

## Phase C: Verify (no fixing)

1. Large feature: spawn the reviewer (`references/reviewer.md`) now, so it
   reads the diff while you do steps 2–4.
2. Check `git status` and `git diff` against PLAN.md:
   - Changed files match PLAN.md §3. Flag extras.
   - No new dependencies in manifests or lockfiles, unless listed in §7.
   - No secrets, keys or .env values.
   - No tests weakened (asserts removed, tests skipped or deleted).
3. Run lint + full tests. Compare with BASELINE.md. No new failures allowed.
4. Do the manual checks you can. List the rest for the user, with steps.
5. Any failure, including each real finding from the reviewer: add a FAIL row
   to TEST_RESULTS.md, then run the Phase B fix loop.
6. Spawn the summarizer (`references/summarizer.md`).
7. Don't commit or push unless the user asks.

## Resume

Resume runs in normal mode, because plan mode blocks edits.

1. Skip Phase A. Read PLAN.md, BASELINE.md and TEST_RESULTS.md (if present).
2. If "Open questions" is not empty, ask them first.
3. A plan with no sizes or waves (written before this version): treat every
   task as M and every task as its own wave.
4. Continue Phase B at the first wave with an unticked task. If all are
   ticked, continue at the tester or the fix loop.

## Rules

- No new dependencies unless approved in Phase A.
- Never write or commit secrets. Follow the repo's env/config pattern.
- Fix loop: max 2 rounds per failing test. Then stop and report.
- Never raise a model or an effort level above the tables to get past a
  failure. Stop and report instead.
- Usage check: run `~/.claude/usage.sh` after A2 and after B. If ≥80% used, or
  a usage-limit warning shows, stop at the next clean point and ask.
  Clean point = current wave ticked, no new failures vs baseline.
  If ≥60% is used before Phase B and L tasks remain, ask first: run them on
  opus as planned, or on sonnet with effort high.
  If the script is missing, say so once and continue.
- If anything conflicts with PLAN.md, stop and ask. Don't improvise.

## Final report

1. Summarizer's summary (≤10 lines)
2. Table: task | size | model · effort | wave | done / skipped | why
3. Tests: baseline vs now (pass / fail)
4. Minutes per phase (A2, B, C), and which waves ran in parallel
5. Manual checks left for the user
6. Output of `~/.claude/usage.sh`
