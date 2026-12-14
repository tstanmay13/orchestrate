---
type: regex
pattern: '## For you\n(?:- [^\n]*\n)*- [^\n]*\[[A-Za-z][\w-]*\]'
target: { source: file, path: run/state.md }
weight: 2
---
