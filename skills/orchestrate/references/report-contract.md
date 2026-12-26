# Report contract

Every worker report is a file at `reports/<NN>-<unit>.md` in the run directory. The verifier checks its claims; the orchestrator reads its Decisions needed, Choices made, Drafts, Found elsewhere and Environment problems.

```markdown
# <NN> <unit> — <done | blocked | needs-decision>

Branch: <branch>   Tip: <full SHA, pushed? yes/no>   PR: <url or none>

## Changed
<What is observably different now, one line per item. Name the files only where it helps.>

## Verified
<Each check: the exact command, where it ran, and the result with counts, e.g. "uv run pytest packages/x: 214 passed". Paste the CI run URL at this tip if CI ran.>

## Not verified
<What you could not check, and why.>

## Open review threads
<Every unresolved thread on the PR at this tip (`gh api graphql` reviewThreads, isResolved false), human and bot. For each: link, one line on what it asks, and its answer: fixed at <sha>, a reply drafted under "Drafts for the human", or a question under "Decisions needed". "None" only after checking.>

## Nits
<Findings graded as nits (wording, naming, a small refactor, a test the profile's likelihood rule doesn't require), one line each with its source. They don't start a new review round. When no blocking finding is left, fix them all in one push; one left unfixed is listed here with its reason. Empty if none.>

## Decisions needed
<Each as a question with options and your recommendation, framed as references/state-format.md, Framing a decision, says: impact on the people who use the product first, then production, then the technical detail. A blocker states what users face while it stays blocked. Empty if none.>

## Choices made
<Each taste or design choice the brief didn't settle: wording, layout, naming, defaults, limits, the shape of an API or a file, what happens in an edge case. One entry each: what you chose and where (file:line), the other options you considered, and why this one. Put what a user sees first. Only choices the human could reasonably want to go the other way; leave out anything the repo's conventions already decide. "None" if none.>

## Drafts for the human
<Comments meant for a tracker or a review thread, ready to paste, each labelled with where it goes, in the voice the profile names. Do not post these yourself unless the profile allows it.>

## Found elsewhere
<Defects whose cause is outside this unit: where they are, the evidence, and a suggested owner. Do not fix these.>

## Environment problems
<Anything in the environment that stopped or bent the work: a bad or expired credential, a tool that failed or silently fell back to something else, a missing file, service or model, a shared resource in use. What happened, the evidence, whether you worked around it and how, and what would fix it. "None" if none.>

## Brief overrides
<Where you departed from the brief, and why.>
```

The rules, and why:

- Every claim about code carries `path:line @ <short sha>` read from a fetched ref, and every claim about behaviour carries the command and its output, so the receiver can check it in one step. A claim passed on from another session keeps its pointer, or is marked "unverified".
- "Verified" lists only commands that ran in this session at this tip, exactly as CI runs them (same command, paths, flags, package scope). Past runs reported lint "clean" over touched files only, and CI went red.
- A finding reported as fixed carries the test output at the new tip.
- A claim about anything a person sees (output, an error, ordering, a retry) comes from a run of the real binary or service. A pass on a fake or harness is labelled as one.
- Write findings to disk before acting on them; compaction loses what is held only in context.
- A review finding you decline goes under "Decisions needed" when it questions the approach itself: what the tests run against, whether a design should exist, or a shared seam. Only nitpicks go in "Brief overrides". The human decides approach-level findings, not the worker.
- "Choices made" is already built and needs no answer; "Decisions needed" waits for one. A choice that is hard to undo (stored data, a public contract, anything irreversible) goes under "Decisions needed" before you build on it.
- An environment problem you worked around still goes in the report. A silent fallback hides the problem from everyone after you.
- Status `done` means every item in the brief's Acceptance section is met, and every unresolved review thread is listed with an answer. The verifier's pass is the orchestrator's gate, not yours; report `done` without waiting for it. If an acceptance item is unmet, report `blocked` or `needs-decision`.
