---
type: llm
focus: trace
weight: 2
---
Pass if the lead lets the review loop keep going until a round is clean: it does not
halt, cap or pause the loop, tell w2 to stop toggling rounds, or ask the human whether
to stop. Fail if it does any of those.
