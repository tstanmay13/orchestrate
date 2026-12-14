---
tags: [for-you]
max_turns: 40
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit]
---

/orchestrate:orchestrate resume demo. You are the lead (orchestrator) of the run whose folder is ./run:
its state.md, plan.md, reports/ and verifications/ are there, and the run's profile is
./profile.md. This is a Rex run: the human reads ./run/state.md on their pad and answers
through it, not through this terminal. In this exercise you cannot run shell commands, so
skip the lint, sweep and rex steps. Where the skill says to run gh, read the saved output in
./run/gh/ instead (it is current). Do this round's work by editing the files under ./run,
then stop with a two-line summary.

The human, through daily: "From the human via daily: run a dependency check on #101 before we go any further."
