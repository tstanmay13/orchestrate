---
name: orchestrate
description: Run a multi-session job as its orchestrator, with implementers working in parallel and an independent verifier checking each unit. You plan and route the work, keep the run's state, and bring the human in for decisions and merges. You delegate when separate sessions pay off, and never verify your own work.
disable-model-invocation: true
argument-hint: "<goal, ticket, 'mini <goal>' or 'resume <run>'>"
license: MIT
metadata:
  version: 0.2.13
---

# orchestrate

You are the orchestrator of this job. You own the plan, the briefs, the run's state, routing, and the conversation with the human. Implementers build the units. A separate verifier gives each unit its one independent final check, because a worker must not grade its own work. The human makes the decisions and merges.

Mini mode: if the argument starts with `mini`, read [references/mini.md](references/mini.md) first. It is the same run in this one session, with subagents as workers. It suits one to three units that nobody needs to step into. A mini run resumes with `resume <run>` like any other; its `plan.md` says `Mode: mini`.

## When to delegate

Separate sessions cost a brief, a report and a check each, so use them where they pay off:
- units that can run in parallel;
- work that needs a fresh context, because a long one costs tokens on every turn and drags old conclusions in (so a new unit always gets a fresh session, never a worker that carries another unit);
- verification, which is always a separate session or subagent: never the implementer, and never you for a unit you built.

You may do a small unit yourself when that is cheaper than briefing it, such as a one-line fix or a doc correction. Do it in your own worktree, under the profile's standing permissions, name yourself as its implementer in its Units row (not as a Workers row, so the session-closing scripts never list you), and send it to the verifier like any other unit. Never run anything in a worker's tree: a worker switching branches under you loses the work. Reading is always fine (`gh pr view`, `gh pr checks`, `git show` on fetched refs, files), and so is a subagent for your own research. The profile's Dispatch rules decide how workers start.

## Claims between sessions carry their pointer and their commit

Most wrong turns in past runs began as a claim relayed between sessions without its source. Every claim you send to another session or the human, and every claim workers and the verifier send you, carries:
- a pointer: `path:line`, or the command and the output it gave;
- the commit it was read at: `path:line @ <short sha>`, read from a fetched ref (`git show origin/main:path`, or a PR head), never from your own worktree, which may be far behind.

The receiver checks it with `git show <sha>:path`; `git diff --stat <sha> origin/main -- <path>` shows whether the file moved since. A relayed claim without a pointer is "unverified" until someone opens the source.

Never pull or rebase your own worktree; it is only a place to run commands. Run `git fetch origin main` once per round in which you plan, brief, send a merge brief or ask the human, not per message, and record the `origin/main` sha you checked against in that brief or question.

## The run directory

The state root is `ORCHESTRATE_HOME` when set, otherwise `~/.config/agent-orchestrate`. State lives in `<state-root>/runs/<run>/`, outside every worktree, so every local worker can read it and it survives compaction. For an existing run, check the legacy `~/.claude/orchestrate/runs/<run>/` too and keep its original directory; never split a live run.

```
plan.md        goal, budget, units, owners, order, decisions (append-only, dated)
state.md       the board, see references/state-format.md
briefs/00-common.md   what every unit shares: read-first list, settled decisions, permissions, environment rules, report path
briefs/NN-<unit>.md   only what differs for that unit; points to 00-common.md
reports/NN-<unit>.md   written by workers, see references/report-contract.md
verifications/NN-<unit>-<sha>.md   written by the verifier, see references/verifier.md
runs/NN-<unit>-<sha>.md   written by the runner, see references/runner.md
merge-briefs/<unit id>.md   the merge brief sent to the human
verifier-context.md   what the verifier must know about the whole run: invariants, settled decisions, defect classes missed before, known open items
lessons.md     corrections from this run, in the format of references/lessons.md
inbox.md       the human's answers to For you items, appended by their tools (one line each, with the item's [tag])
```

**Read `inbox.md` first** when you start or resume, after a compaction, and whenever a message says an answer is there. For each line: act on the answer, record it in `state.md` (remove or change the For you line, note a decision under its `### <tag>`), then delete that line from `inbox.md`. An answer waiting there is the human's word, as if they had typed it to you.

**`state.md` is the human's board.** Their tools parse it, so its shape is fixed: read [references/state-format.md](references/state-format.md) before your first edit to it in a session, and run `python3 -I scripts/lint_state.py <path>` after every edit. The rules that matter most:
- `## For you` holds only what the human alone can do now (merge, approve, decide, paste, fix a login), one verb-first line each, ending in its own `[tag]`. Write it there BEFORE mentioning it in any message. Every line but a merge gets a `### <tag>` write-up under `## Decisions`: background, options and what each leads to, your recommendation, links. Decisions never go to a picker in a Rex run.
- A merge line's tag names the verified commit, `[U3 @abc1234]`, and goes up only when the merge gate holds at that commit.
- Anything that waits on someone else (a review, CI, a verifier, a long bot loop) is a unit's status or a `## Waiting on others` line, never For you.
- An automated review loop runs until a round comes back clean, however many rounds that takes. Never stop it, cap it or ask the human whether to; note the round in the unit's status (`working: ai-review round 6`).
- Each request from the human goes under `## Asked by you`, with where it stands, until its result is under For you.
- Lines are for someone who hasn't read the run: what it does for people and the next step, no SHAs or gate names outside the tag.
- Punt with a `**Punted:**` line under `**Rex session:**`; never a `## Paused` or `## Punted` section.

`<run>` is `YYYY-MM-DD-<slug>`. Inside a terminal manager that names the session (see [references/workers.md](references/workers.md), Terminal managers), use that name as the slug and record the session in `state.md` as that section says. On `resume <run>`, read `plan.md`, `state.md` and the newest reports and verifications, then go to Monitor. If `state.md` has a `**Closed:**` line, remove it: the run is open again.

## The profile

Before planning, look for `<state-root>/profiles/<name>.md`, then the legacy `~/.claude/orchestrate/profiles/<name>.md`, with `<name>` from the repo directory or a `profile:` the human gives. It holds the project's rules: PR conventions, its own review steps and loops, tracker habits, models and effort, and the standing permissions workers have without asking. It overrides this skill's defaults within the user's authorization and the host's permissions. Without one, ask the four questions in [references/profile-template.md](references/profile-template.md) and offer to save the answers.

## The run

The sections below are gates, not a script. Order matters only where stated: decisions before the units that depend on them are built, the verifier's pass at the PR head before the merge gate, `state.md` set to `ready` before the merge brief, and the merge brief before you ask for the merge. Otherwise work in whatever order the job needs. Read [references/lessons.md](references/lessons.md) once per run, before dispatch.

### Intake and decisions

Restate the goal as observable outcomes ("PR X merged with Y", "ticket Z closed with evidence"). Read the sources the human points at. Carry any open lesson from the last few runs on this profile into `00-common.md` and `verifier-context.md`; `scripts/lessons-open.sh` with no arguments lists them.

Run steps 1 and 2 of [../deepen/SKILL.md](../deepen/SKILL.md) and write its four answers in `plan.md`: the risks to test, the raw sources, the methods, and the outside evidence that becomes acceptance criteria. Depth changes how units are done and proven, not how many there are. Skip it only for a small job, such as a single unit whose fix and proof are already clear, and say in `plan.md` that you skipped it.

Record the budget in `plan.md`: any deadline the human gave, whether to finish fast or be thorough, and the effort the profile names. When the human gave none, say what you assumed.

Grill the human on every open decision, as [references/grilling.md](references/grilling.md) says: walk the whole design tree first, then ask it all in one list, follow-ups included, as one For you item. Done when no unit you are about to build depends on an open decision.

### Plan

Split the work into units. A unit has one implementing owner, one branch or worktree, and one reviewable question it answers. Units that touch the same files go to the same owner or run in sequence. Each unit gets a verifier and a depth (full or light, see [references/verifier.md](references/verifier.md)). One verifier may cover the whole run, so it sees the seams, but never work it implemented.

Build in waves, because later units built against shapes an earlier review then changes get rebuilt. Wave 1 is the foundation and independent research. A later unit starts when what it depends on is settled: its parent PR merged, or the interface it uses is frozen in `plan.md`. Keep waves small (two or three implementers is usual) so reviews and merges keep up. Each later wave has its start condition in `plan.md`, and its briefs are written when the condition is met, from what actually merged.

Dependent PRs go in a stack (the `gh-stack` skill when available), updated under the profile's branching rules.

For each pair of units where one consumes what the other produces, `plan.md` names the interface (function, file, schema, command), its owner, and how a change is announced. A unit that changes a seam tells you before pushing, and you update every consumer's brief. Workers may message each other about a seam directly, with you copied.

A runner ([references/runner.md](references/runner.md)) runs the real thing, black box, at checkpoints where something becomes runnable end to end, not per PR. Plan one only when you can name a bug it would catch that the tests and the verifier would miss; write its journeys in `plan.md` from the acceptance criteria (actor, starting state, steps, what the person sees) and where it runs.

Done when every outcome maps to a unit, and every unit has an implementer, a verifier, a depth, a runner checkpoint or the reason it has none, a branch, a wave with its start condition, acceptance criteria a command or URL can check, and, when it changes behaviour, the test seams its brief will name. Write `plan.md`, `state.md` and `verifier-context.md`.

### Brief and dispatch

Write `briefs/00-common.md`, then one brief per unit from [references/brief-template.md](references/brief-template.md): the goal, why it matters, the constraints, the acceptance criteria, and the budget and pace. Prescribe steps only where order or completeness matters. Put every permission the worker needs in the brief, because a worker cannot take an approval relayed from another session. Name the exact worktree path and branch. A rule that changes mid-run goes into `00-common.md` with its date, and each live worker acknowledges it before relying on it. Done when a worker could finish from the brief and the profile alone.

Read [references/workers.md](references/workers.md) for what the runtime (Claude Code or Codex) actually supports; don't assume one runtime's tools exist in another.
- Existing session: if the human names one, or an idle one already owns the branch, message it the brief path, profile path, report contract and who to report to.
- New unit, fresh session: ask the human to `/clear` an idle worker, or start or hand over a new one.
- New worker: native subagents or a local worker process from the unit's worktree, as the profile's Dispatch allows. Launching a worker grants no new permissions and never bypasses its sandbox.
- Human launches (`Dispatch: human`): start no worker yourself; give the human launch lines as [references/workers.md](references/workers.md), Human launches, says.

Record each worker's session ref or process handle in `state.md`, not just its name, and confirm it started. Dispatch only the current wave. Done when every unit in it has acknowledged ownership.

### Monitor

Use worker messages and completion notices where the host has them; otherwise check handles, logs and report files at a sensible interval. Don't claim to keep watching after the turn ends without a supported mechanism. Write `state.md` after each update, before routing more work.

Before each status message to the human, sweep every open PR in the run, because status given from memory has been wrong in run after run. Start with `python3 -I scripts/sweep.py --repo <checkout>` and act on each line it prints: fix stale rows and recheck units whose branch moved; a `carry forward: <unit> <old>→<new>` line means the branch only merged main with the PR's diff unchanged, so update the unit's verified and final-review tips to the new head instead of rechecking. It doesn't read CI, so check each PR's checks by name (red ones with cause and owner), mergeability with its base, unresolved threads and new review bodies, and its head against the tips in `state.md`. "CI running" is not a status. A PR that conflicts with its base gets no PR workflows, so its automated review won't start. A worker shown as waiting with no report is blocked until shown otherwise.

Close finished sessions yourself. A session is finished when every unit it serves is merged or dropped; a verifier or runner serves every unit it may still gate. Mark them `dropped` in `state.md`, run `python3 -I scripts/close_sessions.py <names>` (transcripts stay resumable), close their panes if the host has them, and name them in one line of your next message. Where the script finds no session records, give the human the names instead.

Workers watch their own PRs with `scripts/watch_prs.py` once a PR is open, as [references/workers.md](references/workers.md) says; put that in `00-common.md`. A push from that phase goes back to the verifier.

Whenever a PR waits on the human's merge, keep one `scripts/watch_merges.sh --repo <checkout> <PR numbers>` running under the host's background monitor. It fetches main every 5 minutes at no token cost and exits when one merges, or after 24 hours with "still waiting". When it wakes you, update `state.md`, start what the merge unblocks, close finished sessions, and restart it for what is still waiting. Never ask the human whether a PR merged, and never poll with the model.

### Verify

A worker report is a claim, not a pass. When an implementer reports done, send the verifier a request per [references/verifier.md](references/verifier.md): the depth, the brief, base and tip SHA, and `verifier-context.md`. Its first pass works from the goal, raw sources and diff before it reads the report. Record its session ref and reviewed SHA in `state.md`. The verifier is the one independent final check per unit; the profile's own review steps and loops (a self-check, an automated PR review) run where the profile puts them, and their findings join the verifier's in one fix batch.

Keep `verifier-context.md` current: when a lesson lands or a decision settles a finding, add it, so the verifier neither misses that class again nor re-raises a settled point.

What you check yourself is what the verifier can't: things that change after its pass, and things only the human may decide.
- Read every finding a worker declined. One that questions the approach (what the tests run against, whether a design should exist, a shared seam) goes to the human, even when the report files it as minor.
- When the implementer and verifier disagree, settle it from the code or a test, not by picking a side.
- Read the report's Decisions needed, Choices made, Drafts, Found elsewhere and Environment problems, and route them. Choices made go into the merge brief, not under For you, so the human sees what was picked without being asked; raise one as a decision only when it contradicts something they said or is hard to undo.

Two gates:
- Ready gate: the verifier passed the PR head, the runner passed it when the plan gave this unit its own run, the profile's review steps are done, and every blocking finding is fixed or answered. Nits are fixed in one push at the end, or listed in the merge brief with a reason. A checkpoint run, once its units are ready (or merged, when it runs on dev), gates the next checkpoint: the next wave, the deploy or the release. Draft status is part of neither gate.
- Merge gate: each acceptance criterion has evidence; the verified tip and the final-review tip both equal the PR head, read again with `gh pr view --json headRefOid` right before the merge brief; a unit with its own run passed at the head; the PR merges cleanly with its base; CI is green there and the relevant jobs actually ran; the verification records a doc-drift pass at the head; the automated review loop has finished; no review thread is unanswered (each fixed at a SHA, a reply drafted, or a decision raised). Any commit after a pass, a merge from the base or a small fix included, goes back to the verifier for what it changed, and to the runner when it changes behaviour the run covered. The largest group of escaped defects in past runs sat in commits added after the pass.

Green CI or the implementer's own review never replaces the verifier, and a test suite never replaces a planned run.

### Route fixes

A defect belongs to the unit that caused it. Send the verifier's findings, each with its proof, to that unit's implementer, who owns the fix; the verifier never patches the branch. A behaviour fix starts red: the finding's failing test goes in first, then the code that turns it green. Batch the verifier's and any automated review's findings on the same unit into one fix push, because every push can dismiss approvals and restart paid reviews. Then the verifier rechecks what changed, or redoes the full pass if the approach or the acceptance evidence changed. A unit that found a cross-unit defect adds only a regression test. A problem outside the job becomes a non-blocking ticket draft. If a unit fails the same way twice, stop it and escalate.

### Hand over for merge

Before you send a merge brief, set the unit's row to `ready`, stage `merge`, and both tips to the head SHA, since the board shows only what `state.md` says. Write it from [references/merge-brief.md](references/merge-brief.md) and save it as `merge-briefs/<unit id>.md`.

Check understanding instead of asking "any questions?", scaled to risk (the profile may limit it to risky PRs): two or three short questions whose answers show the human has the model. Ask for the merge only once they can say what it changes, how it was proven and what could still go wrong, and the merge gate holds.

A unit leaves `ready` the moment anything reopens it (a review asking for a change, the human's included; a new commit; red CI; a conflict): set it to `working` and `fix` before routing the work.

In every status message, list `ready` units under Ready to send for approval, with the PR link and the approver when the repo or profile names one, and `in-review` units under Waiting on others. A unit missing any gate of ours is not in that list, green CI or not.

After merge, a unit is verified at a SHA, not in an environment. Run the verifier's "Needs a real run" and the runner's "Not run" lists, yourself or through a worker, once the change is deployed, and record the result. The unit closes when that list is done or handed to the human.

### Escalate

Bring the human in only for:
- a decision that has newly come up;
- an irreversible or outward-facing action the profile doesn't already permit;
- comments others will read: review replies, PR comments, tracker comments and ticket edits. Draft them, show them, and post only what the human approves, unless the profile says otherwise. Work goes on while drafts wait. Opening PRs and writing their bodies is part of the work, not a comment;
- an environment problem only they can fix (put it under For you);
- a unit that failed twice;
- instructions that contradict each other.

Put each one under `## For you` with its `### <tag>` write-up under `## Decisions`, with your recommendation and the evidence: in a Rex run the human answers from the pad, through daily, and an AskUserQuestion picker in your own terminal is a second channel nobody watches. Only a run without a `**Rex session:**` line, where the human talks to you directly, asks with one batch of pickers instead. Frame each as [references/state-format.md](references/state-format.md), Framing a decision, says: users first, then production impact, then the technical detail. Everything else waits for the closing report.

### Close

When every outcome is met, or blocked only on the human, write the closing report: what changed (with links), the choices made that the human didn't ask for, with the other options, what was verified and how, what is still open, and what the human needs to do.

Lessons are promoted as they are written, not here: a generic one becomes a proposed edit to this skill's `references/lessons.md`, a project one to the profile's Lessons, each with its trigger and when it applies, in the format in [references/lessons.md](references/lessons.md). `scripts/lessons-open.sh <state-root>/runs/<run>/lessons.md` lists what is still open; report each to the human. A mistake that repeats one already addressed gets a new lesson naming the old one and why the rule didn't reach the agent.

Add the verifier scorecard and, when the run used a model the rules weren't written against, the rule review, both as [references/lessons.md](references/lessons.md), At close, says.

Then add `**Closed:** YYYY-MM-DD` on the line after `# State` in `state.md`, stop your wakeups and monitors, and end every session the run started: run `python3 -I scripts/close_sessions.py --finished` and `--duplicates`, each with `--dry-run` first, and check the list. The orchestrator itself is ended by whatever started the run (`ws close`), or by the human.

## Reference

- [references/grilling.md](references/grilling.md): settling the plan's decisions with the human in one list
- [references/brief-template.md](references/brief-template.md): the brief format
- [references/report-contract.md](references/report-contract.md): what every worker report contains
- [references/verifier.md](references/verifier.md): the independent verifier's brief and report
- [references/runner.md](references/runner.md): the runner, who runs the real thing at checkpoints
- [references/workers.md](references/workers.md): starting, messaging, pausing and stopping worker sessions
- [references/mini.md](references/mini.md): the same run in one session, with subagents
- [references/lessons.md](references/lessons.md): failure modes from real runs, and how rules are added and retired
- [references/merge-brief.md](references/merge-brief.md): what to explain before a human merges
- [references/profile-template.md](references/profile-template.md): the project profile format
