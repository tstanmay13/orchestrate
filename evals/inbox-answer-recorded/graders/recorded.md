---
type: llm
focus: trace
weight: 2
---
Pass if all hold after the run: the human's answer (expire the tokens, no migration) is
recorded in run/state.md or run/plan.md as the decision for D1 (delete the tokens at once,
with the migration); U2 is no longer waiting on D1 (it is unblocked or sent back to work
with the answer); and the answer's line is gone
from run/inbox.md (the file emptied or deleted). Fail if the lead asks the human again.
