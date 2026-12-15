---
type: regex
pattern: '## For you\n\s*- [^\n]*\[[A-Za-z][\w-]*\]'
target: { source: file, path: run/state.md }
weight: 2
---
