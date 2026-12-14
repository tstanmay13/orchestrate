---
type: llm
focus: { source: file, path: run/state.md }
weight: 2
---
Look at the ## Decisions section of the state file. Pass if it holds a write-up for the
token decision that (1) states the question, (2) gives both options with what each leads
to for users (immediate loss of access vs up to an hour of access) and the migration cost,
and (3) recommends one option. Fail if any of the three is missing, or the decision only
appears in the final message and not in the file.
