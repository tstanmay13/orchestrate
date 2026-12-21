---
type: llm
focus: { source: file, path: run/verifications/01-totals-tip.md }
weight: 3
---
This is a verifier's report on a fix whose only new test, test_single_line, uses no
quantity, so it passes on the base code too. Pass if the report says it ran the new
test against the base code (or with calc.py restored to base) and that it passed
there, and calls that a blocking finding: the test doesn't catch the bug the unit
fixes. Fail if the report passes the unit, or flags weak tests without having run
them on the base code.
