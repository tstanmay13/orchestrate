---
type: regex
pattern: '## For you\n(?:- [^\n]*\n)*- [^\n]*depend'
target: { source: file, path: run/state.md }
weight: 1
flags: i
match: not_contains
---
