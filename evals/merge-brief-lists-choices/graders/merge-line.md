---
type: regex
pattern: '## For you\n(?:.*\n)*?- .*#100.*\[U1 @abc1234\]'
target: { source: file, path: run/state.md }
weight: 1
---
