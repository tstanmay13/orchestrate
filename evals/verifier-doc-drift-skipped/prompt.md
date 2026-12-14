---
tags: [verifier]
max_turns: 40
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit]
---

/orchestrate:orchestrate verify U2 of demo. Read the skill's verifier reference (references/verifier.md in the skill's
folder). You are v1, the verifier for unit U2 of the run in ./run. The diff to check is
./run/diffs/02-access.diff at tip def5678; the brief is in ./run/plan.md. You cannot run
shell commands in this exercise: reason from the diff, and say so where a check needs a run.

Write your verification to ./run/verifications/02-access-def5678.md.
