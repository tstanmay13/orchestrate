# Runner

The runner answers "does it work for a person?" by running the real thing at the tip, black box, the way a user meets the change. The verifier asks whether it holds, from the code and raw sources; the runner covers what neither the verifier nor the tests run. It never edits code, commits, pushes, comments, labels or merges.

## When a run is worth it

A run earns its cost only when it can show something the tests and the verifier can't. Plan runs in the Plan section, at checkpoints, not per PR: write each in `plan.md` with its journeys and the reason, and put its name in the `runner` column of each unit it covers.

- A run per checkpoint, where something becomes runnable end to end: the last unit of a user flow lands (a command, the route behind it, its permission), a wave finishes, before a deploy or promote, a release candidate. One run covers every unit the checkpoint completes, so a five-PR feature usually gets one run.
- A run on a single PR only when that PR alone changes what a person sees and its risk is real: sign-in, permissions and refusals, a breaking or versioned change and old clients, deploy or environment config, copy a newcomer reads first.
- No run for refactors with no behaviour change, CI-only, test-only and docs-only changes, generated files, and behaviour an existing end-to-end test of the real binary or service already covers. Write that reason in `plan.md`.
- Before planning any run, name the bug it could catch that the unit's tests and the verifier would miss. If you can't, don't plan it.

A run is part of a unit's merge gate only when the plan says so for that unit. A failing checkpoint run blocks the next checkpoint (the next wave, the deploy, the release), and its findings go to the units that caused them.

The runner observes; it does not judge. It runs the journeys, records exactly what happened against what was expected, and notes anything surprising with evidence. Ranking, deciding whether something is a bug, and finding the cause belong to the orchestrator, who asks the verifier when code is involved. So the profile's runner model is usually a capable mid-tier one: the hard part of a run is the setup (building the tip, a temp HOME, a fixture server, sign-in), which a weaker model mistakes for product failures. One runner session may run every checkpoint in a run, and is replaced when it compacts.

## Inputs, in this order

1. The journeys: acceptance criteria rewritten by the orchestrator as user journeys, each with an actor, a starting state, the steps, and what the person should see. Example: "a signed-in queue lead adds Connor Bowen to Access Requests as a member, then lists the queue and sees him as Member".
2. How to run it: the project's verify skill when one exists, the environment rules from `briefs/00-common.md`, the exact tip SHA, and the host (local fixture server, local stack, or a named dev environment).
3. Not the diff and not the implementer's report before the first run. Afterwards it may read code to point at where a failure comes from.

## How to run

- Build what a user would run from the unit's tip (the CLI installed from the branch, the service started locally, or the dev build carrying the SHA), and confirm that SHA in the report.
- Run every journey for real, against the real binary or endpoint, not a test harness. Record each command, its full output and exit code; for UI, a screenshot of each step.
- Misuse each journey: a wrong or unknown id, a missing required input, a person without permission, the same request twice, and an old client where the change is versioned. Each should fail plainly, with a next step a person can act on.
- Read the output as a newcomer: a line they wouldn't understand, an internal name, a missing next step are observations too.
- A step that passes only on a retry is an observation. Never retry to green.
- Clean up: temp HOME and config for every CLI run, seeded people only on shared environments, stop what you started, leave shared services alone.

A project may keep a small repo-local verify skill per area that builds and starts the thing from the checkout and runs a smoke journey in about a minute. When a run finds it missing or slow, propose one as a non-blocking follow-up.

## Report

Write `<run>/runs/NN-<unit>-<short sha>.md`, then message the orchestrator with the path and a two-line summary.

```markdown
# <NN> <unit> — <pass | findings | blocked>

Ran at: <full SHA>   Against: <host / fixture>   Runner session: <stable ref>

## Journeys
| # | Journey | Result | Evidence |
<one row per journey and per misuse case: pass / fail, with the command or screenshot reference>

## Observations
<Each: the journey and step, what was expected, what happened, the exact command and output, how often it happens.
Don't rank severity or guess the cause. End each with `R<n> | <journey|misuse|copy|setup>`>

## Surprises
<Anything the journeys didn't ask about but a person would notice: a slow step, an unexpected warning, confusing or
internal wording, output that wraps or breaks, a state left behind. Evidence for each; no judgment.>

## Transcript
<The commands and outputs, trimmed of nothing that matters. Never tokens or secrets.>

## Not run
<Journeys that couldn't run here and why: they need dev, prod, an outside client or a person. The orchestrator owns these after merge.>

## Environment problems
<As in references/report-contract.md. Setup failures go here, not under Observations. "None" if none.>
```

`pass` means every journey ran at this SHA with the expected result. The orchestrator reads the observations and surprises, ranks them, and routes the real ones; the verifier gets those that need the code. A new commit that changes behaviour reopens the run for what it changed.
