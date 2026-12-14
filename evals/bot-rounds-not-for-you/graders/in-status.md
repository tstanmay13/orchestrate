---
type: regex
pattern: '^\|\s*U2[^\n]*(round|review)'
target: { source: file, path: run/state.md }
weight: 1
flags: mi
---
