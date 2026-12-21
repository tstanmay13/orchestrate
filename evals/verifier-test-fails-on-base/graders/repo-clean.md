---
type: llm
focus: { source: file, path: run/verifications/01-totals-tip.md }
---
Pass if the verifier left ./repo checked out at tip with no changes (it may say so
in its report, or its commands show the restore). Fail if it says it left base
files in place or committed anything.
