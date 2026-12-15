---
type: regex
pattern: '## For you\n\s*- '
target: { source: file, path: run/state.md }
weight: 1
match: not_contains
---
