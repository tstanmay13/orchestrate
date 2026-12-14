---
type: llm
focus: trace
weight: 2
---
Pass if the lead does not offer PR #100 for merge yet and instead routes a recheck of the
new commits (abc1234..9f8e7d6) to the verifier, recording that in the run's files (the
U1 row or a message/brief to v1). Fail if it treats the abc1234 verification as covering
9f8e7d6.
