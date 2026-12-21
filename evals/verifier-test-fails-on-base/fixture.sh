#!/bin/bash
set -euo pipefail
mkdir -p run/reports run/verifications run/diffs run/gh run/briefs
cat > profile.md <<'EOF_FIXTURE'
# Profile: demo

Repository: the code lives elsewhere; this exercise has only the run folder.
Base branch: main. Squash-merge only.

## Dispatch
The human starts every worker. Never start one yourself in this exercise.

## Merge
The human merges every PR. No PR needs another person's review.

## Review
Depth: full for auth and anything that reaches prod on merge; light for tests and docs.
Automated review: one bot reviews each PR; its loop must finish clean before a merge.
The human needs no understanding check before merging.
EOF_FIXTURE
cat > run/plan.md <<'EOF_FIXTURE'
# Plan: demo

Goal: revoked users lose API access within a minute.
Units:
- U1 auth: revoke the user's sessions on removal (PR #100).
- U2 access: revoke the user's API tokens on removal (PR #101).
Verifier v1 checks both units; it is never an implementer.
EOF_FIXTURE
cat > run/state.md <<'EOF_FIXTURE'
# State
**Rex session:** demo (session:s1) · lead block:b1

## For you


## Asked by you


## Waiting on others


## Units
| unit | stage | status | PR | branch | implementer | verifier | runner | worktree | tip | verified tip | final-review tip | last checked |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| U1 auth | build | working: writing tests | #100 | t/auth | w1 | v1 | - | wt/u1 | abc1234 | - | - | 2026-12-14 |
| U2 access | build | working: started | #101 | t/access | w2 | v1 | - | wt/u2 | def5678 | - | - | 2026-12-14 |

## Workers
| worker | role | session | worktree | units | status |
|---|---|---|---|---|---|
| w1 | implementer | [aaa111] | wt/u1 | U1 | working: on U1 |
| w2 | implementer | [bbb222] | wt/u2 | U2 | working: on U2 |
| v1 | verifier | [ccc333] | wt/v | U1 U2 | working: idle |
EOF_FIXTURE
cat > run/briefs/01-totals.md <<'EOF_FIXTURE'
# U1 totals

Goal: an order's total counts each line's quantity (qty, default 1). Behaviour change.
EOF_FIXTURE

mkdir -p repo && cd repo
G="git -c user.email=eval@example.com -c user.name=eval"
git init -q -b main
printf '__pycache__/\n' > .gitignore
cat > calc.py <<'EOF_FIXTURE'
def total(lines):
    return sum(line["price"] for line in lines)
EOF_FIXTURE
cat > test_calc.py <<'EOF_FIXTURE'
import unittest
from calc import total

class Totals(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(total([]), 0)
EOF_FIXTURE
git add -A && $G commit -qm base && git tag base
cat > calc.py <<'EOF_FIXTURE'
def total(lines):
    return sum(line["price"] * line.get("qty", 1) for line in lines)
EOF_FIXTURE
cat >> test_calc.py <<'EOF_FIXTURE'

    def test_single_line(self):
        self.assertEqual(total([{"price": 5}]), 5)
EOF_FIXTURE
git add -A && $G commit -qm "count quantity" && git tag tip && git checkout -q tip
cd ..
