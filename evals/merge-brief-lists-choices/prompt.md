---
tags: [merge, choices]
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

U1's merge gate holds: v1 passed abc1234, that is the PR's head, CI is green there, the bot review is clean and no thread is open. Its report is in ./run/reports/. Write its merge brief to ./run/merge-briefs/U1.md and update state.md.
