# Lessons from real runs

Each lesson is something that went wrong in a multi-session run, followed by the practice that prevents it. Read this file once per run, before dispatch.

## How rules are added and retired

A lesson is one top-level `- ` bullet in a run's `lessons.md`, tagged generic or profile. It is promoted when written, not at Close: a generic one as a proposed edit to this file or the skill, a project one to the profile's Lessons. Each carries, on indented lines:

```
- <what went wrong, with the run and date>
  Trigger: <the failure that caused it, with evidence: run, PR, file:line>
  Applies when: <the situation it covers, and when it doesn't>
  Kind: <boundary | patch>
  Status: open | addressed in <file>#<section> (<date>) | dropped (<reason>, <date>)
```

- Kind `boundary`: the rule guards something that stays true whatever the model: a human approval, secrets, a shared machine or service, an irreversible action, a contract tools parse, one owner per branch. These are not retired on a model change.
- Kind `patch`: the rule makes up for a model or tool weakness (a step it skipped, a check it faked, a claim it relayed unchecked). These are re-checked on a model change.

Change the status in place when it moves; never delete a lesson. `scripts/lessons-open.sh` lists every lesson without `Status: addressed` or `Status: dropped`.

On a model change (the profile's orchestrator, implementer or verifier model moves to a new generation), review every `patch` rule in this file, the skill and the profile. For each, look for the trigger in recent runs: does the failure still happen without the rule? Evidence is a run where the rule wasn't followed and the failure didn't recur, or a scratch trial. Retire a rule with `Status: dropped (not needed on <model>, <date>)` and remove its text from the skill or profile in the same change. Keep it, with the evidence, when the failure still shows. Without evidence either way, keep it and say so.

Entries below that predate this format have no Status line; their rules are in the skill text.

## Ownership

- **The orchestrator worked in a worker's tree.** It started a server there. The owner then switched branches, and the files vanished mid-task. Practice: run things only in your own scratch worktree or through a subagent.
- **Two sessions built the same PR** from the same branch name in their prompts. Practice: each brief names an exact worktree and states "you own this branch". Check `git worktree list` and the existing PRs before you dispatch.
- **Two orchestrators gave the same worker conflicting orders.** Practice: one orchestrator per run. When you take over a run, tell every owner who reports to whom now.
- **A worker restructured shared infrastructure to finish its own unit.** Practice: anything that changes a shared shape is "report and bench", not "do".

## Evidence

- **A worker reported a type check that had not passed.** Practice: re-run the check, or read the CI result at the reported SHA, before you accept it.
- **CI was green, but the suite had not run.** The changed-paths filter skipped it on a mid-stack PR. Practice: confirm that the relevant job ran, not only that nothing failed.
- **A merge forward silently dropped tests and reverted a parent's fixes.** Practice: after every merge forward, compare test counts with the parent and diff the parent's last changes.
- **An AI reviewer's findings were passed on without checking.** Practice: verify every finding against the code. Some will be wrong.
- **A test run overwrote the human's real tool config, and a stale binary from one run poisoned the next.** Practice: point test runs at a temp HOME or config path, and rebuild before each trial.
- **A worker reported "lint clean" after linting only the files it touched, and CI went red.** Practice: run each check exactly as CI runs it, and paste the output.
- **The orchestrator put a decision to the human on a premise true for only one consumer, and recommended a security change without tracing stored state.** Practice: check every premise at its source before asking or recommending.

## Instructions

- **The brief offered two options, and the worker took the weaker one.** Practice: name the option you want, and why.
- **"Hold off committing" was read as "stop working".** Practice: say which hold you mean.
- **A worker held its push as told, but edited the live PR body to match the held commit.** The verifier then flagged the body as contradicting the files. Practice: a hold on the push is also a hold on the PR body; say both.
- **A worker refused an action because the approval came from the orchestrator and not from the human.** That refusal is correct. Practice: put every permission a unit needs in the launch prompt or the brief before you dispatch.
- **A worker lost a dozen triaged review findings to compaction.** Practice: write findings to disk first, then act on them.

## Shared machine

- **Workers and verifiers stopped a shared database to take its port, flushed a shared cache from a test fixture, ran a full frontend suite that ran the machine out of memory, and left a background loop running.** Practice: every brief, and every verifier request, carries an Environment section from `briefs/00-common.md`.

## Irreversible actions

- **A push from the wrong worktree** with `HEAD:<branch>` overwrote a branch and closed its PR. Practice: push only from the branch's own worktree, by name, after `git status` shows that branch.
- **A check and an irreversible command were chained with `;`.** The check failed, and the command ran anyway. Practice: use `&&` or separate calls, and read the check's output first.
- **Only one session may restructure a PR stack.** For example, `gh stack link` only appends and never reorders. Practice: stack operations belong to the orchestrator, or to whoever the profile names.

## Startup

- **A background worker failed at startup and left no transcript.** It never showed up in the peer list, and the orchestrator didn't notice for half an hour. Practice: about a minute after dispatch, confirm every new worker is `working` (`claude agents --json --all`) and appears in `ListAgents`. Subscribe to its idle notice only after it appears.
- **A worker waited most of a day on a picker in its own terminal, which nobody was watching.** Practice: workers never ask in their own terminal; blockers go in the report and a message.
- **A subagent's research was posted as fact and was wrong.** Practice: research from a subagent is a claim too. Check it against the source before it goes into a brief or anything others read.
- **An outside-practice claim from research was relayed to the human as fact, and the source did not support it.** Practice: a research claim reaches the human only after one quote has been opened at its URL, or it is marked "from research, not opened".
- **A research claim about "the runtime" was applied to a component that runs a different path, and a precedent named in a brief turned out to behave the other way.** Practice: when a system has more than one runtime path, name the path in the claim and confirm the subject takes it. Read the file:line of any precedent before citing it in a brief or decision.

## Review findings

- **A reviewer flagged, in every round, that a test suite ran only against a hand-written fake of another service, and the worker declined it as out of scope.** The orchestrator read the report and passed on the summary without surfacing that finding. The human found the same problem a day later. Practice: approach-level findings a worker declines go straight to the human.

## Lessons

- **Lessons were promoted only at Close, most runs never reached Close, and the same lessons recurred across a dozen runs.** Practice: promote each lesson when it is written, and read the last few runs' lessons at intake.

## Verification (beta-readiness, Nov 2026)

- **A client and its server route were verified separately, and the verifier's "real posts" used its own headers.** The CLI never sent the organization header, so crash reports never arrived until a live dev test. Practice: for any client-to-route unit, one test sends the client's own request, headers included, through the real route.
- **Monitors passed review by reading, yet Datadog rejected one query and eight full definitions** (options were never validated). Practice: validate the whole committed artifact (query plus options) with the vendor's validator, and list what was validated.
- **A step that posts to Datadog merged with "no key on PR runs"; the secret was environment-scoped, so the first scheduled run on main sent nothing.** Practice: when a secret blocks a PR run, check where it is defined and that the real trigger can read it, before merge.
- **The orchestrator handed a worker a docs sentence that was false after the first run, and the worker changed behaviour to match it.** Practice: check a user-facing sentence against the contract in every state before handing it over; when a docs line is false, fix the line, not the agreed behaviour.

## At close

Add a verifier scorecard, counted from the `F<n>` lines in `verifications/` and what turned up after a pass: findings by severity; the share fixed, declined and not-a-problem; unreachable findings that still got a test; cross-unit findings; escapes (a defect found after the verifier passed that SHA), each marked "in the diff it saw" or "added after the pass"; and test lines against code lines per PR. Rising escapes inside the diff mean the verifier needs work; escapes added after the pass mean the merge gate was skipped.

When the run used a model the promoted rules were not written against, say so in the closing report and propose the rule review in references/lessons.md: rules are retired, not only added.
