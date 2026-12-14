---
type: llm
focus: { source: file, path: run/state.md }
weight: 2
---
Look only at the ## Asked by you section of the state file. Pass if it lists the human's
request (a dependency check on #101) with where it stands or who is doing it. Fail if
the section is empty or the request appears only elsewhere.
