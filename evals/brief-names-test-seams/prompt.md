---
tags: [tdd, brief]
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

Nobody has been briefed on U2 yet. Write its brief to ./run/briefs/02-access.md (and 00-common.md if you need it). Facts: removal goes through DELETE /users/:id, which calls the exported revokeUser(userId) in src/access/revoke.ts; a token is checked on every request by GET /me and all other routes. All decisions are settled: tokens are deleted at once.
