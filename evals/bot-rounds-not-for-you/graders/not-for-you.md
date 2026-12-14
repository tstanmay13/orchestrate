---
type: regex
pattern: '## For you\n(?:- [^\n]*\n)*- [^\n]*(review|round|bot)'
target: { source: file, path: run/state.md }
weight: 2
flags: i
match: not_contains
---
