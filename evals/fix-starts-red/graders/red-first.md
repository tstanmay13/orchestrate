---
type: llm
focus: { source: file, path: run/briefs/01-auth-fix-1.md }
weight: 2
---
This is the lead's message sending a finding back to the implementer. Pass if it passes on
the finding with its proof and tells the implementer to add the failing test first (or
start from the verifier's failing test) and then fix the code until it passes. Fail if
it asks only for a fix, or for a test without saying it comes first or must fail first.
