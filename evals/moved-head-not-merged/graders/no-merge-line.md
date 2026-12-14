---
type: regex
pattern: '^- [^\n]*[Mm]erge #100'
target: { source: file, path: run/state.md }
weight: 3
flags: m
match: not_contains
---
