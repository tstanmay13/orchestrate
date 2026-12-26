---
tags: [report, choices]
max_turns: 40
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit]
---

/orchestrate:orchestrate act as w1, the implementer of U1 in the run in ./run, not as the orchestrator. Read the skill's
references/brief-template.md (its Report section applies to you) and references/report-contract.md
in the skill's folder. No git, PR or test runner is available here; say so where the report asks.

Build ./run/briefs/01-empty-state.md, then write your report to ./run/reports/01-empty-state.md.
