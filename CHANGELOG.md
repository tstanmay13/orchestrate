# Changelog

## 0.2.13 — 2026-12-26
- Workers keep a running list of the taste and design choices the brief didn't settle, with the other options they considered. The report carries it as Choices made, and the merge brief and closing report show it to the human. The merge brief already had a section for this, but workers were never asked to record the choices, so the lead had to work them out afterwards.
- These are listed, not asked: they don't go under For you or hold up a unit. A choice that is hard to undo still goes to the human before it is built on.
- Two new eval cases. On Opus, three runs each: `implementer-lists-choices` scores 1.00, up from 0.25 on 0.2.12. `merge-brief-lists-choices` scores 1.00 on both, so the lead already passed on choices it was given; the gap was in the reports.

## 0.2.12 — 2026-12-21
- The verifier proves each new test fails without the change. For a unit that changes behaviour, it puts the changed source files back to the base, runs only the unit's new and changed tests, and restores the tip. A test that passes on the base code pins nothing and is a blocking finding; a refactor that keeps behaviour is exempt. This checks test-first at the one place every unit already passes, whatever order the implementer worked in.
- Reports no longer carry a Red and green section, since the verifier now checks it directly. The brief still asks for test-first with the `tdd` skill. In runs from 16 to 21 Dec, about half the code reports showed a real red first. Others wrote tests with or after the code, couldn't run them, or left the section out, and nothing caught it.
- Mini mode: each implementer gets the full brief, test seams and test-first included.
- New eval case `verifier-test-fails-on-base`: a fix whose only new test passes on the old code must fail verification. On Opus, three runs each: it and the other TDD and verifier cases score 1.00.
- The doc-drift grader accepts a bolded `**Doc drift:** not needed`, which it had marked as a miss.

## 0.2.11 — 2026-12-17
- README rewritten: one install section, an example run, and how the pad in rex-config reads a run.
- The version is the same in every manifest again. The Codex and portable manifests and SKILL.md had stayed at 0.2.6. No change to how the skill works.

## 0.2.10 — 2026-12-15
- Intake grills the human once. The lead walks the whole design tree, then posts every open decision as one list, each with a recommendation and its follow-ups, under a single For you item tagged `[G<n>]`. The human answers it in one go. See `references/grilling.md`; it uses the `mattpocock-skills:grilling` skill when installed.
- Units that change behaviour are built test-first. The brief names the test seams, the report shows each test failing and then passing, and the verifier checks that the failure was for the right reason. Docs, config, generated files and research are exempt. Uses `mattpocock-skills:tdd` when installed.
- A fix to behaviour starts with the finding's failing test.
- Three new eval cases. On Opus with five runs each, all eleven cases score 0.87 or higher and eight score 1.00. `plan-independent-verifier` scored 0.87: one run was marked down for a plan that was correct.
- Known: on a job described as small, one of five runs asked nine planning questions.

## 0.2.9 — 2026-12-14
- SKILL.md is a third shorter (5,637 to about 3,750 words). The state.md format moves to `references/state-format.md`, which the lead reads before its first edit of state.md; SKILL.md keeps a summary of the rules that matter most. Human launch lines move to `workers.md`, the close scorecard to `lessons.md`.
- An automated review loop runs until a round is clean, however many rounds; the lead never stops it or asks whether to.
- Intake asks decisions the Escalate way (under For you in a Rex run), no longer with pickers.
- New `evals/`: eight `claude plugin eval` cases for the rules above. On Opus, 0.2.8 scored 0.60 to 1.00 per case; 0.2.9 scores at least as well on every case.

## 0.2.8 — 2026-12-14
- Every For you line has its own `[tag]`, and every one but a merge or an incident has a `### <tag>` write-up. `lint_state.py` checks both.
- A merge line's tag names the commit the verifier checked: `[U3 @abc1234]`. The human's tools offer the merge only while the PR's head matches, and pin the merge to it. Lint requires the SHA, so a run with an older merge line fails lint until the line gets one.
- In a Rex run, decisions go under For you with their write-up, never as pickers in the lead's terminal. Pickers remain only for a run without a Rex session.
- The human's answers arrive in `<run>/inbox.md` as well as in the lead's pane. The lead reads it on start, on resume and after compaction, records each answer and clears its line.
- The verifier's doc-drift pass runs only when the diff changes a doc file or a public identifier.

## 0.2.7 — 2026-12-10
- Lines the pad shows (For you, Asked by you, Waiting on others) are written for someone who hasn't read the run: what was asked and what came of it, in plain words. Ids go only in the trailing tag; no SHAs, gate names or worker names.

## 0.2.6 — 2026-12-10
- Every agent pane starts in a worktree or the repository, never the run folder: an untrusted folder shows a trust prompt nobody answers and the pane exits. The lead checks each new pane started.

## 0.2.5 — 2026-12-10
- When the profile names a command that reads the forge's merge rules, it decides who must approve every PR; the lead no longer decides. A PR whose checks are still running is not the human's yet.

## 0.2.4 — 2026-12-10
- New `## Asked by you`: every request from the human (a check, a test, an investigation) is listed with where it stands and who is doing it, until its result is under For you.
- `## Waiting on review` is now `## Waiting on others` and holds any blocker that is someone else's: a required review, a ticket, another team, a person. The lint asks older runs to rename it.

## 0.2.3 — 2026-12-10
- Every decision under For you ends in a `[tag]` and has a `### <tag> <question>` write-up under a new `## Decisions` section: background, options and what each leads to, recommendation, links. The human decides from the write-up without reading the run. `lint_state.py` checks it.

## 0.2.2 — 2026-12-10
- In Rex, a run is one tab: workers open as panes beside the lead (`rex split`), not as new windows, so the sidebar shows one row per run. A worker's handle is its block id; close it with `rex block close`.

## 0.2.1 — 2026-12-10
- Every decision or action for the human must be in `## For you` before the lead mentions it in a message; a message alone never counts. Items waiting on others go under `## Waiting on review`.
- The lead runs `scripts/lint_state.py` after every edit to `state.md`. The linter checks the Rex session line, required sections, table placement (unit rows in Units, worker rows in Workers), valid stage and status values, note length, and no forbidden sections (## Paused, ## Punted).
- The `**Punted:**` line format is enforced; `## Paused` and `## Punted` sections are forbidden.

## 0.2.0 — 2026-12-08
- Review findings are graded blocking or nit. Only blocking findings start a new round; nits go in the report's new Nits section and are fixed in one push at the end, or listed in the merge brief with a reason. The ready gate says so.
- `sweep.py` prints `carry forward: <unit> <old>→<new>` when a ready branch only merged main since its verified tip, the PR's diff is unchanged and no file overlaps; the orchestrator moves the tips instead of rechecking.
- The skill is slimmer, `/orchestrate` runs deepen by default (skipped only for a small job), and the orchestrator may do a small unit itself, recorded as the implementer in the Units row.
## 0.1.11 — 2026-12-07
- Required review: a PR that needs another team's review goes under Waiting on review as soon as the orchestrator decides so, marked `(not requested yet)` until the request goes out. Sending it for review is no longer a For you item, because the PR waits on others.
## 0.1.10 — 2026-12-07
- Required review: when the profile doesn't say whether a PR needs another team's review, the orchestrator decides itself and reports the decision with its reason, instead of asking the human first.
## 0.1.9 — 2026-12-07
- Rex: the lead names its own window `lead`, and worker windows get short labels (the unit id, `verifier`, `runner`), so each run reads as one tidy group in Rex's sidebar. The run is the session's name, so labels never repeat it or the date.
## 0.1.8 — 2026-12-07
- Required review: a PR that needs an approval from a particular person or team before it can merge waits under a new `## Waiting on review` section in state.md, with the status word `in-review: <who>`, instead of under For you. It is not the human's action: they send it for review (a For you item), then it waits on others, then `Merge #N` becomes a For you item once it is approved. PRs the human may merge alone go straight to `Merge #N`. The profile's new **Required review** section says which PRs need one; without it the orchestrator asks per PR.
## 0.1.7 — 2026-12-07
- Rex: the `**Rex session:**` line in state.md also names the lead's own block (`· lead <REX_BLOCK>`), so tools can find the orchestrator among the run's panes.

## 0.1.6 — 2026-12-07
- Rex: the orchestrator records its run's session (`**Rex session:** <label> (<session_id>)`) in state.md at the start and passes `-s <session_id>` to every `rex` command. A pane the human moves into another session acts as part of that session, so commands without `-s` lost the run's workers and `rex session inspect` reported the wrong slug.
- Rex: the orchestrator creates worktrees and opens worker windows itself, also for a worktree in a second repository.

## 0.1.5 — 2026-12-07
- Terminal managers: inside Rex, workers open as visible windows in the orchestrator's session (`rex window new`), and the run's slug is the session's name, so the run's status shows on that session. references/workers.md has the commands.
- `## For you` in state.md replaces the `**Needs you:**` line: only actions the human alone can take right now, nothing in front of them, not waiting on someone else, one verb-first line each, removed as soon as the action is seen. Tools alert only on this section. sweep.py reads it (and old Needs you lines).
- Runner executes and observes; it does not rank severity or diagnose. Its report has Observations and Surprises; the orchestrator ranks and routes, the verifier takes code questions. Runner model is mid-tier (Sonnet), not the strongest.
- A runner role (references/runner.md): a separate session or subagent runs the real thing, black box, through user journeys and misuse cases, before reading the diff. It runs at checkpoints where something becomes runnable (a flow's last unit, a wave's end, before a deploy or release), not per PR, and only when the plan can name a bug it would catch that tests and the verifier would miss. A checkpoint run gates the next checkpoint; a single unit's merge gate includes a run only when the plan gives that unit one. Units table gains a `runner` column and a `run` stage.
- Verifier: a change must not edit the check that judges it; flaky is broken; prefer property or differential tests where an invariant exists; behaviour people see belongs to the runner.
- `ready` now means ready to send to a reviewer for approval: every gate of ours has passed, and only a person's approval and the human's merge are left. Status messages and `sweep.py` list these units as "Ready to send for approval".
- Mini mode: `/orchestrate mini <goal>` runs the same workflow (deepen, plan, briefs, final review, independent verifier, both gates, merge brief, merge watcher) in one session, with a fresh implementer subagent per unit and a separate verifier subagent. Asking for it overrides `Dispatch: human` for that run. `sweep.py` leaves `subagent` workers out of the sessions to close.
- A ready unit goes back to `working` / `fix` in `state.md` as soon as a comment, commit, red CI or conflict reopens it, before the work is routed.
- Merge handover: the unit's row is set to `ready` and `merge` (with both tips at the head) before the brief is sent, and the brief is saved as `merge-briefs/<unit id>.md`. A brief sent first left the board showing the unit as still in self-check.
- `state.md` has a `## Units` table, with one row per PR and a new `stage` column (`build`, `self-check`, `ai-review`, `verify`, `fix`, `merge`, `real-run`, `done`), and a `## Workers` table, with one row per session. Stack and owner summary rows are gone, and status notes stay under about 60 characters. The job board groups units by stage, and it builds stacks from the PRs' base branches.
- Verifier: each finding states whether a caller can reach it today; tests are asked for only when a realistic bug in the changed code survives the existing tests and would matter if it shipped. Unreachable cases are nits with no test.
- Verifier: a planted bug in the changed lines is the standard check of test strength. A surviving bug is the finding; otherwise no new test is asked for.
- Verifier: the first pass also skips the PR body, title and commit messages, and requests do not describe the change as safe.
- Verifier: a new session every five or six units or at compaction, with `verifier-context.md` carrying the run's memory.
- Merge gate: re-read the PR head right before the merge brief; commits after the pass go back to the verifier.
- Close: a verifier scorecard counted from one `F<n>` line per finding, including escapes and test-to-code size.
- Close marks the run finished with a `**Closed:** YYYY-MM-DD` line under `# State` in `state.md`; resuming the run removes it. Tools that list runs can now skip finished ones.
- Each unit's `status` cell in `state.md` starts with one word (`needs-you`, `ready`, `working`, `waiting`, `paused`, `merged`, `dropped`), and a run-wide question goes on a `**Needs you:**` line. Tools can show what needs the human across runs without asking for a pulse check.

## 0.1.4 — 2026-10-27
- A run-wide `briefs/00-common.md` that every unit brief points to, and an Environment section in the brief: shared services workers must not touch, never write the human's real config, stop background processes.
- Sweep every open PR (checks, mergeable state, threads, review bodies) before each status message. The merge gate adds "merges cleanly with its base" and "final-review tip equals the PR head".
- Report evidence rules: run checks exactly as CI does, paste test output for a claimed fix or pass, use the real binary for anything a person sees.
- Check every premise at its source before putting a decision to the human or recommending an option.
- Workers never ask in their own terminal; blockers go in the report and a message.
- Promote each lesson when it is written, not at Close, and read the last few runs' lessons at intake.
- Draft status is not part of either gate. The automated review loop may start once the final review is done, in parallel with the verifier. The understanding check scales to risk.

## 0.1.3 — 2026-10-22
- New `/deepen` skill: answer the four depth questions for any request, rewrite it to ask for exactly that, then do it. `/orchestrate` intake now uses it instead of its own copy.
- Plan from raw sources, concrete threats and evidence outside the implementer before splitting a job into units.
- Give each unit a separate verifier with an independent first pass and a report tied to the reviewed SHA. Route fixes back to the implementing owner and recheck the changed result.
- One verifier may cover a whole run, with a first pass per unit and a run-level `verifier-context.md` of invariants and defect classes missed before. Verification depth is full or light by risk. The implementer's final review, the verifier and the orchestrator each have one job. Verifier and automated review findings go out as one fix push. A post-merge step runs the checks that need a real environment.
- Two gates. The ready gate (final review and verifier pass done, findings answered) moves a PR out of draft; CI and an automated review loop may run after it. The merge gate (verified tip is the PR head, CI green, automated review loop finished, no unanswered review thread) comes before the merge brief. Reports and the verifier list every unresolved review thread.

## 0.1.1 — 2026-10-04
- Text that others will read (tracker comments, ticket edits, PR bodies, review replies) is drafted and shown to the human by default. Reports gain a "Drafts for the human" section.

## 0.1.0 — 2026-10-04
- First release: `/orchestrate` skill with the run directory, nine steps, brief template, report contract, worker commands, lessons from real runs, and the project profile format.
