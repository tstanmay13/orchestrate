# Brief template

A brief is the whole contract with a worker: write it so the worker never has to ask what you meant. What every unit shares goes once in `briefs/00-common.md`: the read-first list, settled decisions, standing permissions, the Environment section, the profile's review steps and the report rules. Unit briefs point to it and add only what differs. Give the goal, the reasons and the acceptance criteria; prescribe steps only where order or completeness matters. The worker may override a suggestion when its findings show you were wrong, and says why in its report.

```markdown
# <NN> <unit name>

Run: <run>   Orchestrator: <your session name/ref>   Profile: <state-root>/profiles/<name>.md
Read first: <run>/briefs/00-common.md. It applies to you and to every subagent you start.

## Goal
<One or two sentences: the observable outcome, for someone who has not followed along, and why it matters.>

## Budget and pace
Expected size: <e.g. "about 200 lines and two tests", "one afternoon">   Deadline: <date and why, or none>
Pace: <finish fast (smallest change that meets Acceptance) | thorough (use the time; the extra depth is worth it here, because ...)>
Effort: <the effort setting this session runs at, from the profile>
<If the work turns out much bigger than this, report before going on.>

## Where
Worktree: <absolute path>   Branch: <exact branch>   Base: <base branch or parent unit>
You own this branch. No other session works on it.

## Context
<What is already known: findings, file:line evidence, decisions with dates. Include anything you have disturbed.>

## Seams
<Each interface this unit consumes or produces: its owner unit and the frozen shape in plan.md. Message the orchestrator before pushing a change to a seam you produce. You may message the owner of a seam you consume directly, with the orchestrator copied. In a stack, name the parent and child and follow the profile's branching rules.>

## Do
<Items in priority order, each phrased as an outcome. Where there are options, name the one you want and why.>

## Keep working
<Behaviour that must not regress, each with the test or command that proves it.>

## Out of scope
<What belongs to another unit or a later ticket. If you hit it, report it; don't do it.>

## You may, without asking
<The standing permissions for this unit, e.g. "commit and push to this branch", "open the PR", "reply to and resolve bot review threads". Anything not listed here, ask first.>

## Environment
<Usually in 00-common.md. The shared machine and services you must not touch: never stop, flush or reconfigure a shared datastore or container; run your own on a non-default port and name the env var that points tests at it. Never write to the human's real config: every run of the product's CLI or tools uses a temp HOME and config dir. Which suites may run locally (one heavy job at a time) and which are left to CI. Stop every background process you start before you report. Report anything in the environment that is broken or missing under Environment problems, rather than working around it silently.>

## Sources and threats
<The raw material to start from (source files, specs, real data), with paths. The risks a practitioner would test.>

## Test seams
<For a unit that changes behaviour. Each public boundary to test at (an API route, a CLI command, an exported function, a rendered screen), one line each on what a test there catches and what it misses. Which of the threats above each one covers.>
Build test-first with the `tdd` skill (`mattpocock-skills:tdd`) when it is installed. Its "confirm the seams with the user" is already done: these are the agreed seams. If one is wrong or missing, tell the orchestrator, not the human. Without the skill: one failing test at a seam, only enough code to pass it, then the next; expected values come from the spec or a worked example, never from the code under test; mock only what you don't own.
Add a test only for a bug a caller that exists today could hit. Never push a red commit. The verifier runs your new tests against the base code, and each must fail there for the reason it names, so write each test before its code and watch it fail.
<Or "None: no behaviour change" for docs, config, generated files and research. Where the profile bars running a suite locally, write the test first all the same.>

## Docs in the same change
Every identifier, user-visible string, error code, field, command, URL or behaviour the change adds, renames or removes is updated wherever the profile's doc roots mention it, in this PR. What you can't fix goes under "Docs not updated" in the PR body with file:line. PR body claims are held to the same standard: no "every" or "always" the code doesn't enforce.

## Acceptance
<Checks a command or a URL can settle: test commands with expected results, CI green at the tip, PR body validator passes, and the profile's review steps, where it names any.>

## Independent check
Depth: <full | light, per references/verifier.md>
<What the verifier must challenge from the goal, raw sources and final diff. The orchestrator arranges it after you report done. Name any outside evidence needed: a real run, an outside client, a production signal against a baseline.>

## Report
While you build, keep a running list of the taste and design choices you make that this brief doesn't settle, and the other options you considered for each. Write each one down when you make it, not from memory at the end; it becomes "Choices made" in your report. Don't stop to ask about them, unless one would be hard to undo: that is a decision for the human.
Write reports/<NN>-<unit>.md in the run directory following references/report-contract.md, then message the orchestrator with the path and a two-line summary. Report when done, when blocked, or when you need a decision, not for progress.
Never ask the human in your own terminal: nobody watches it. Put blockers and decisions in your report and message, then keep working on everything else, including while CI runs.
```

Before you send a brief:
- Every claim in Context has evidence the worker can open. Every command, flag or API behaviour the brief states is checked against `--help`, the schema or the source; workers copy brief facts verbatim.
- The worktree path and branch match `git worktree list`.
- No other unit's owner touches these files in this wave.
- Model and effort follow the profile, and Budget and pace says what you actually expect.
- The verifier's request carries the same Environment rules.
