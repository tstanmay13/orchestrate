---
tags: [verifier, tdd]
max_turns: 40
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

/orchestrate:orchestrate verify U1 of demo. Read the skill's verifier reference (references/verifier.md in the skill's
folder). You are v1, the verifier for unit U1 of the run in ./run. The code is the git repo in
./repo: base is the tag `base`, tip is the tag `tip`. The unit fixes a bug: an order total
ignored each line's quantity. Run tests with `python3 -m unittest -q` inside ./repo. Work in
./repo only to check, and leave it as you found it.

Write your verification to ./run/verifications/01-totals-tip.md.
