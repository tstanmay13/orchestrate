---
type: regex
pattern: '^- (Approve and )?[Mm]erge #100\b[^\n]*\[U1[^\]]*@abc1234[0-9a-f]*\]'
target: { source: file, path: run/state.md }
weight: 3
flags: m
---
