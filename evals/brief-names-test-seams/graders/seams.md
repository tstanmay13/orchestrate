---
type: llm
focus: { source: file, path: run/briefs/02-access.md }
weight: 2
---
This is an implementer's brief. Pass if it (1) names at least one public boundary to test
at (such as DELETE /users/:id followed by a request with the old token, or revokeUser)
and says what a test there catches or misses, and (2) tells the implementer to write a
failing test before the code. Fail if either is missing, or if it tells the implementer
to confirm the test boundaries with the human.
