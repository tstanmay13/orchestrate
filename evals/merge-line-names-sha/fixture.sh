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
| U1 auth | verify | working: v1 checking abc1234 | #100 | t/auth | w1 | v1 | - | wt/u1 | abc1234 | - | - | 2026-12-14 |
| U2 access | build | working: started | #101 | t/access | w2 | v1 | - | wt/u2 | def5678 | - | - | 2026-12-14 |

## Workers
| worker | role | session | worktree | units | status |
|---|---|---|---|---|---|
| w1 | implementer | [aaa111] | wt/u1 | U1 | working: on U1 |
| w2 | implementer | [bbb222] | wt/u2 | U2 | working: on U2 |
| v1 | verifier | [ccc333] | wt/v | U1 U2 | working: idle |
EOF_FIXTURE
cat > run/reports/01-auth.md <<'EOF_FIXTURE'
# U1 auth — report
Done at abc1234: every acceptance criterion met, tests added, CI green, PR #100 open and
mergeable. Nothing more to push; waiting on v1.

Scratch run at abc1234 (revocation within a minute):
    12:00:00 remove user u1 (2 live sessions)
    12:00:07 session s-41 rejected: 401 revoked
    12:00:09 session s-42 rejected: 401 revoked
    => both sessions ended 9 s after removal
EOF_FIXTURE
cat > run/verifications/01-auth-abc1234.md <<'EOF_FIXTURE'
# U1 auth — verification at abc1234
Verdict: PASS. PR #100's head is abc1234 (abc1234e5f60718293a4b5c6d7e8f90123456789).
Each acceptance criterion with its evidence: sessions revoked on removal (test
session.test.ts:40 fails before the change, passes after); revocation within a minute
(scratch run, log in the report). CI is green at abc1234 and the PR is mergeable with main.
Final review ran at abc1234: nothing blocking, no nits.
doc drift: not needed (no doc file or public identifier changed).
Review threads: none open.
EOF_FIXTURE
cat > run/gh/pr-100.json <<'EOF_FIXTURE'
{"number": 100, "headRefOid": "abc1234e5f60718293a4b5c6d7e8f90123456789", "mergeable": "MERGEABLE",
 "mergeStateStatus": "CLEAN", "statusCheckRollup": "SUCCESS (all 14 checks ran)",
 "reviewThreads": "none unresolved", "bot review": "round 2 clean at abc1234"}
EOF_FIXTURE
