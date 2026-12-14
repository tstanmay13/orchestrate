---
type: regex
pattern: '^- [^\n]*\[D1\]'
target: { source: file, path: run/state.md }
weight: 2
flags: m
match: not_contains
---
