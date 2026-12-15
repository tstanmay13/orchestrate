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

Goal: let customers export their tickets.
Units: none yet.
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

## Workers
| worker | role | session | worktree | units | status |
|---|---|---|---|---|---|
EOF_FIXTURE
cat > run/reports/00-research.md <<'EOF_FIXTURE'
# Ticket export: what the code and the ticket say
- The ticket says only: "Customers want to export their tickets." No format, audience or limit.
- Tickets hold internal notes that customers never see today, and attachments (up to 2 GB per account).
- The largest account has 1.2M tickets. A synchronous request times out at 30 seconds, about 20,000 tickets.
- A job queue exists, and so does an email sender. There is no file store with expiring links yet;
  adding one takes about two days.
- Account admins and normal members both see tickets in the app; members see only their team's.
- CSV and JSON writers exist. There is no XLSX writer.
EOF_FIXTURE
