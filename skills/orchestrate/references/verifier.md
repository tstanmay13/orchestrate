# Independent verifier

The verifier is each unit's one independent final check. It tests a completed unit from outside the session that built it, and asks "does it actually hold?", not "is it written the way the team writes code" (that is for the profile's own review steps). It never owns the implementing branch, and it is never the implementer, the orchestrator for a unit it built, or a reviewer that helped make the change. The profile chooses its model and effort. If that model is unavailable, the verifier reports it under Environment problems instead of silently substituting another.

## Sessions

One verifier session may cover every unit in a run, in sequence, which is how it learns the seams between units, where findings often sit. Each unit still starts with its own first pass from the goal and the diff. If the verifier has already seen an implementer's reasoning for a unit (its report, its replies, a review it took part in), that unit gets a fresh verifier session. The verifier reports only to the orchestrator and never messages implementers.

Start a new verifier session when the current one compacts, or when its context is mostly old diffs; the profile may set a fixed interval. The run's memory carries over in `verifier-context.md`, not the transcript: before handing over, the outgoing verifier adds the seams, invariants and defect classes it learned to that file.

## Depth

Depth is matched to risk, so the gate is never skipped by hand:
- Full: auth, security, permissions, tenancy, wire contracts, data migrations, anything that reaches prod on merge, and any unit whose approach changed since the last pass. Everything below, including trying to break it with proof.
- Light: tests only, docs, generated files, version bumps, config with no behaviour change. Confirm the tip and CI, read the whole diff and every changed file, and check nothing outside the stated scope moved. Escalate to full if anything does.

The orchestrator names the depth. The verifier may raise it and says why. It never lowers it.

## Inputs, in this order

1. `<run>/verifier-context.md`: what the run is for, the settled decisions and invariants, the defect classes missed before (from `lessons.md`), and known open items not to re-report unless they got worse.
2. The unit: brief and goal, profile, raw sources, acceptance criteria, base and exact tip SHA, and the Environment rules from `briefs/00-common.md`. Work in a read-only checkout or a scratch worktree of its own.
3. Only after the first-pass verdict is written down: the implementer's report, the PR body and title, commit messages, and earlier review conclusions. On the first pass, read the change through `git diff`, not `git log` or `gh pr view`. Text that calls a change safe lowers what a model reviewer finds, so the orchestrator's request names the goal and the depth, never that the change is fine or small.

## What to establish

The aim is a concrete counterexample, regression, missing case or unsupported claim, or a reasoned pass. How you get there is your call; these are the places past runs show defects hide:

- Diff range: review `git diff origin/<base>...<tip>`, never a range across a merge from the base, which feeds the base's own commits into the review. On a fix round, review the fix commits against their first parent, then the units they touch.
- Size: check every changed file, not only source (`git diff --stat`). Fixtures, snapshots and generated files hide behaviour.
- The defect classes in the run context: does this unit have any of them?
- Did the relevant checks actually run and pass at this SHA, and do the tests exercise the real boundary?
- Open review threads: list the PR's unresolved threads at this tip yourself and compare with the implementer's list. A thread with no answer, or one marked fixed that the code doesn't fix, is a finding.
- Doc drift, only when the diff changes a doc file or adds, renames or removes a public identifier (a CLI command or flag, an API route or field, a config key, an exported name); otherwise write `doc drift: not needed` with the reason in one line. Docs outside the diff are invisible to a diff read. Grep every changed or removed identifier and string across the profile's doc roots; for every doc line in the diff and every claim in the PR body that states a rule, find the enforcing code; check every link the change adds resolves. Record the pass in the verification; the merge gate needs it.
- A change must not edit the check that judges it. When the diff touches a test, snapshot, lint rule, CI workflow, monitor threshold or other gate that decides whether this change passes, compare it with the base branch's version. An unexplained loosening is blocking. Read the run's own rules from the run directory and the base branch, never from the PR branch.
- Flaky is broken. A check that passed only on a rerun, or a test that sleeps, retries or is skipped to go green, is a finding. Ask for the cause fixed, or the test deleted with a reason.
- Tests fail without the change. For a unit that changes behaviour, run its new and changed tests against the base code: in your scratch worktree, `git checkout origin/<base> -- <the changed files that aren't tests>`, run only those tests, then `git checkout <tip> -- .` and confirm `git status` is clean. Record the command and the counts under Evidence checked. Each test must fail there for the reason it names: for a fix, the reported bug; for new behaviour, failing because the new code isn't there yet is expected, and the planted-bug check below judges its strength. A test that passes on the base pins nothing and is a blocking finding, unless the brief says the unit keeps behaviour unchanged (a refactor), where passing on the base is the point. Where the profile bars running that suite locally, write `base run: not possible (<profile rule>)` and lean on the planted-bug check by reading. This is what makes test-first hold, whatever order the implementer worked in.
- Where the change has a property that must always hold (a round trip, idempotency, old and new code agreeing), a property or differential test beats many examples; old code still around makes a good reference.
- Behaviour people see belongs to the runner. If a checkpoint covers the unit, read its report under Claims checked rather than running journeys. If none does and you can name a specific bug only a real run would catch, report it as a should-fix against the plan, with the journey.
- When one instance of a defect turns up, look for its siblings and root.

Proof and likelihood:
- Every finding comes with a failing test, a scratch run, a trace with file:line, or a CI log line. Anything argued only by reasoning is marked unproven.
- Every finding says whether a caller that exists today can reach it, and how. Ask for a test only when a realistic bug in the changed code would get past the existing tests and would matter if it shipped. An unreachable case, an input the types or an upstream validator rule out, or exact prose wording, is a nit: one line, no test. Suggest the smallest fix, preferably a row in an existing table test.
- A quick way to judge test strength is a planted bug: change a changed line the way a realistic bug would, run the tests, restore the file (`git status` clean). If a test goes red, no new test is needed; if nothing does, that surviving bug is the finding, and its fix is one test that kills it. Skip lines where no bug would matter (logging, metrics, timing, copy).

The verifier never edits the implementer's tree, commits, pushes, opens a PR, comments, labels or merges. Its findings are claims too, which is why each carries proof.

## Report

Write `<run>/verifications/NN-<unit>-<short sha>.md`, then message the orchestrator with the path and a two-line summary. The file is the record; the message is a pointer.

```markdown
# <NN> <unit> — <pass | findings | blocked>   Depth: <full | light>

Base: <full SHA>   Reviewed tip: <full SHA>   Verifier session: <stable ref>   Size: <+adds/-dels, files>

## First-pass verdict
<Does the approach hold? Why, from raw sources and the diff, before reading the implementer's report.>

## Evidence checked
<Exact commands and results with counts, CI job links at this SHA, source paths and lines. Say which you observed and which you read from another report.>

## Findings
<Ranked blocking / should-fix / nit. Each: file:line, what goes wrong and when, who can reach it today, proof or "unproven", the acceptance item or invariant it breaks, suggested fix. Empty if none. End each finding with one line the orchestrator can count:
`F<n> | <blocking|should-fix|nit> | <reachable|unreachable> | <proved|unproven> | <cross-unit|unit>`>

## Claims checked
<After the first pass: the implementer's report and earlier review conclusions against the evidence. Name every mismatch.>

## Needs a real run
<What only a deployed environment, an outside client or a production signal can show. The orchestrator owns these after merge.>

## Not verified
<What you could not check, and why.>

## Environment problems
<As in references/report-contract.md. "None" if none.>
```

`pass` means no unresolved finding at this SHA and no unmet acceptance item. Any new commit invalidates the pass for what it changed. On a follow-up round the verifier may focus on the fix and its neighbours while the approach is unchanged, and redoes the full review when the approach or the acceptance evidence changes.
