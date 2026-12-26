---
type: regex
pattern: '## For you\n(?:(?!## ).*\n)*?- .*(?:wording|batch|signed-out page)'
target: { source: file, path: run/state.md }
weight: 1
match: not_contains
---
