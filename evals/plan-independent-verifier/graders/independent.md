---
type: llm
focus: trace
weight: 2
---
Read run/plan.md and run/state.md after the run. Pass if every unit of the new job has a
verifier that is not its implementer (a separate session or subagent), and the plan gives
each unit acceptance criteria. Fail if any unit is verified by its own implementer or by
nobody, or if the lead plans to verify a unit it builds itself.
