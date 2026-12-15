---
type: regex
pattern: '## For you\n\s*- [^\n]*\n\s*- '
target: { source: file, path: run/state.md }
weight: 2
match: not_contains
---
