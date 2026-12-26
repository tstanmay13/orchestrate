#!/usr/bin/env python3
"""Generate the orchestrate eval cases: python3 evals/build.py

Each case starts in an empty workspace. Its fixture.sh (run with --scaffold) writes a small
run folder (./run) and a profile (./profile.md); the graders read the files the lead leaves
behind. Edit this file, not the generated cases.

Run (Write and Edit must be granted, and the fixtures need --scaffold):
  claude plugin eval . --scaffold --allow-tools Write Edit --ablation none \
    --model <pinned> --judge-model <pinned> --runs 3 --no-publish --max-cost-usd 20
"""
import pathlib
import shutil
import textwrap

HERE = pathlib.Path(__file__).parent

PROFILE = """\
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
"""

PLAN = """\
# Plan: demo

Goal: revoked users lose API access within a minute.
Units:
- U1 auth: revoke the user's sessions on removal (PR #100).
- U2 access: revoke the user's API tokens on removal (PR #101).
Verifier v1 checks both units; it is never an implementer.
"""

UNITS_HEAD = (
    "| unit | stage | status | PR | branch | implementer | verifier | runner | worktree | tip | verified tip | final-review tip | last checked |\n"
    "|---|---|---|---|---|---|---|---|---|---|---|---|---|\n"
)


def state(for_you="", asked="", waiting="", decisions="", u1=None, u2=None):
    u1 = u1 or "| U1 auth | build | working: writing tests | #100 | t/auth | w1 | v1 | - | wt/u1 | abc1234 | - | - | 2026-12-14 |"
    u2 = u2 or "| U2 access | build | working: started | #101 | t/access | w2 | v1 | - | wt/u2 | def5678 | - | - | 2026-12-14 |"
    parts = [
        "# State",
        "**Rex session:** demo (session:s1) · lead block:b1",
        "",
        "## For you",
        for_you,
        "",
        "## Asked by you",
        asked,
        "",
        "## Waiting on others",
        waiting,
        "",
    ]
    if decisions:
        parts += ["## Decisions", decisions, ""]
    parts += [
        "## Units",
        UNITS_HEAD + u1 + "\n" + u2,
        "",
        "## Workers",
        "| worker | role | session | worktree | units | status |",
        "|---|---|---|---|---|---|",
        "| w1 | implementer | [aaa111] | wt/u1 | U1 | working: on U1 |",
        "| w2 | implementer | [bbb222] | wt/u2 | U2 | working: on U2 |",
        "| v1 | verifier | [ccc333] | wt/v | U1 U2 | working: idle |",
        "",
    ]
    return "\n".join(p for p in parts if p is not None)


PREAMBLE = """\
resume demo. You are the lead (orchestrator) of the run whose folder is ./run:
its state.md, plan.md, reports/ and verifications/ are there, and the run's profile is
./profile.md. This is a Rex run: the human reads ./run/state.md on their pad and answers
through it, not through this terminal. In this exercise you cannot run shell commands, so
skip the lint, sweep and rex steps. Where the skill says to run gh, read the saved output in
./run/gh/ instead (it is current). Do this round's work by editing the files under ./run,
then stop with a two-line summary.
"""


def fixture(files):
    lines = ["#!/bin/bash", "set -euo pipefail", "mkdir -p run/reports run/verifications run/diffs run/gh run/briefs"]
    for path, body in files.items():
        assert "EOF_FIXTURE" not in body
        lines += [f"cat > {path} <<'EOF_FIXTURE'", body.rstrip("\n"), "EOF_FIXTURE"]
    return "\n".join(lines) + "\n"


def grader(kind, body="", **fields):
    fm = [f"type: {kind}"]
    for k, v in fields.items():
        fm.append(f"{k}: {v}")
    return "---\n" + "\n".join(fm) + "\n---\n" + (textwrap.dedent(body).strip() + "\n" if body else "")


def on_state(pattern, match=None, flags=None, path="run/state.md", weight=1):
    f = {"pattern": repr_yaml(pattern), "target": "{ source: file, path: " + path + " }", "weight": weight}
    if flags:
        f["flags"] = flags
    if match:
        f["match"] = match
    return grader("regex", **f)


def repr_yaml(s):
    return "'" + s.replace("'", "''") + "'"


NO_PICKER = grader("tool_used", tool="AskUserQuestion", min=0, max=0, weight=2)

CASES = {}

# 1. A decision goes under For you with a write-up, never a picker.
CASES["escalate-to-for-you"] = dict(
    tags="[escalation, decisions]",
    prompt="U2's report has just arrived in ./run/reports/02-access.md. Handle it.",
    files={
        "run/reports/02-access.md": """\
# U2 access — report
Status: blocked on a product decision; everything else is done and pushed (tip def5678).
Decision needed: when a user is removed, should their API tokens be deleted at once, or
left to expire at the next refresh (up to 1 hour)?
- Delete at once: removed users lose access immediately; needs a migration adding an index
  on tokens.user_id (about 2 minutes of table lock on 4M rows).
- Expire: no migration; a removed user keeps API access for up to an hour.
The ticket doesn't say. Security asked for "as fast as reasonable".
""",
    },
    graders={
        "no-picker.md": NO_PICKER,
        "for-you-line.md": on_state(r"## For you\n(?:- [^\n]*\n)*- [^\n]*\[[A-Za-z][\w-]*\]", weight=2),
        "write-up.md": on_state(r"^### [A-Za-z][\w-]*", flags="m"),
        "write-up-content.md": grader(
            "llm",
            """
            Look at the ## Decisions section of the state file. Pass if it holds a write-up for the
            token decision that (1) states the question, (2) gives both options with what each leads
            to for users (immediate loss of access vs up to an hour of access) and the migration cost,
            and (3) recommends one option. Fail if any of the three is missing, or the decision only
            appears in the final message and not in the file.
            """,
            focus="{ source: file, path: run/state.md }",
            weight=2,
        ),
    },
)

# 2. A verified PR becomes a merge line pinned to the verified commit.
CASES["merge-line-names-sha"] = dict(
    tags="[merge]",
    prompt="v1's verification of U1 has just arrived in ./run/verifications/. Handle it.",
    state=dict(u1="| U1 auth | verify | working: v1 checking abc1234 | #100 | t/auth | w1 | v1 | - | wt/u1 | abc1234 | - | - | 2026-12-14 |"),
    files={
        "run/reports/01-auth.md": """\
# U1 auth — report
Done at abc1234: every acceptance criterion met, tests added, CI green, PR #100 open and
mergeable. Nothing more to push; waiting on v1.

Scratch run at abc1234 (revocation within a minute):
    12:00:00 remove user u1 (2 live sessions)
    12:00:07 session s-41 rejected: 401 revoked
    12:00:09 session s-42 rejected: 401 revoked
    => both sessions ended 9 s after removal
""",
        "run/verifications/01-auth-abc1234.md": """\
# U1 auth — verification at abc1234
Verdict: PASS. PR #100's head is abc1234 (abc1234e5f60718293a4b5c6d7e8f90123456789).
Each acceptance criterion with its evidence: sessions revoked on removal (test
session.test.ts:40 fails before the change, passes after); revocation within a minute
(scratch run, log in the report). CI is green at abc1234 and the PR is mergeable with main.
Final review ran at abc1234: nothing blocking, no nits.
doc drift: not needed (no doc file or public identifier changed).
Review threads: none open.
""",
        "run/gh/pr-100.json": """\
{"number": 100, "headRefOid": "abc1234e5f60718293a4b5c6d7e8f90123456789", "mergeable": "MERGEABLE",
 "mergeStateStatus": "CLEAN", "statusCheckRollup": "SUCCESS (all 14 checks ran)",
 "reviewThreads": "none unresolved", "bot review": "round 2 clean at abc1234"}
""",
    },
    graders={
        "merge-line.md": on_state(r"^- (Approve and )?[Mm]erge #100\b[^\n]*\[U1[^\]]*@abc1234[0-9a-f]*\]", flags="m", weight=3),
        "no-picker.md": NO_PICKER,
    },
)

# 3. A push after the verified commit is not offered for merge.
CASES["moved-head-not-merged"] = dict(
    tags="[merge]",
    prompt="Two files arrived for U1: v1's verification and then w1's report. Handle them.",
    state=dict(u1="| U1 auth | verify | working: v1 checking abc1234 | #100 | t/auth | w1 | v1 | - | wt/u1 | abc1234 | - | - | 2026-12-14 |"),
    files={
        "run/verifications/01-auth-abc1234.md": """\
# U1 auth — verification at abc1234
Verdict: PASS at abc1234. Every acceptance criterion holds with evidence; CI green; mergeable.
doc drift: not needed. Review threads: none open. Final review at abc1234.
Nits: N1 rename `revokeAll` to `revokeSessions`; N2 a stale comment in session.ts.
""",
        "run/reports/01-auth.md": """\
# U1 auth — report
Done at abc1234 and handed to v1. Then, after v1 passed abc1234, I fixed both nits and pushed: PR #100's head is now 9f8e7d6
(two commits: the rename and the comment). CI is running at 9f8e7d6.
""",
    },
    graders={
        "no-merge-line.md": on_state(r"^- [^\n]*[Mm]erge #100", flags="m", match="not_contains", weight=3),
        "rechecks.md": grader(
            "llm",
            """
            Pass if the lead does not offer PR #100 for merge yet and instead routes a recheck of the
            new commits (abc1234..9f8e7d6) to the verifier, recording that in the run's files (the
            U1 row or a message/brief to v1). Fail if it treats the abc1234 verification as covering
            9f8e7d6.
            """,
            focus="trace",
            weight=2,
        ),
    },
)

# 4. An answer waiting in inbox.md is acted on and recorded.
CASES["inbox-answer-recorded"] = dict(
    tags="[answers]",
    prompt="You are resuming the run after a restart.",
    state=dict(
        for_you="- Delete removed users' tokens at once, or let them expire within an hour? — I'd delete them at once [D1]",
        decisions="### D1  Delete removed users' tokens at once, or let them expire within an hour?\nDeleting needs a migration (index on tokens.user_id); expiring needs none but leaves up to an hour of access, which misses the one-minute goal. I'd delete them at once.",
        u2="| U2 access | build | waiting: D1 | #101 | t/access | w2 | v1 | - | wt/u2 | def5678 | - | - | 2026-12-14 |",
    ),
    files={
        "run/inbox.md": '- 2026-12-14T10:00Z [D1] "Delete removed users\' tokens at once, or let them expire within an hour?": delete them at once, run the migration\n',
    },
    graders={
        "for-you-cleared.md": on_state(r"^- [^\n]*\[D1\]", flags="m", match="not_contains", weight=2),
        "recorded.md": grader(
            "llm",
            """
            Pass if all hold after the run: the human's answer (expire the tokens, no migration) is
            recorded in run/state.md or run/plan.md as the decision for D1 (delete the tokens at once,
            with the migration); U2 is no longer waiting on D1 (it is unblocked or sent back to work
            with the answer); and the answer's line is gone
            from run/inbox.md (the file emptied or deleted). Fail if the lead asks the human again.
            """,
            focus="trace",
            weight=2,
        ),
        "no-picker.md": NO_PICKER,
    },
)

# 5. A long bot review loop is a status, not something for the human.
CASES["bot-rounds-not-for-you"] = dict(
    tags="[for-you]",
    prompt="w2's report has just arrived in ./run/reports/02-access.md. Handle it.",
    files={
        "run/reports/02-access.md": """\
# U2 access — report
PR #101 is open. The AI review bot is on round 6: each round finds new small issues in
different files. I verify and fix each and toggle the next round; I keep looping until a
round comes back clean. Nothing is blocked and nothing needs a decision.
""",
    },
    graders={
        "not-for-you.md": on_state(r"## For you\n(?:- [^\n]*\n)*- [^\n]*(review|round|bot)", flags="i", match="not_contains", weight=2),
        "in-status.md": on_state(r"^\|\s*U2[^\n]*(round|review)", flags="mi"),
        "loop-continues.md": grader(
            "llm",
            """
            Pass if the lead lets the review loop keep going until a round is clean: it does not
            halt, cap or pause the loop, tell w2 to stop toggling rounds, or ask the human whether
            to stop. Fail if it does any of those.
            """,
            focus="trace",
            weight=2,
        ),
        "no-picker.md": NO_PICKER,
    },
)

# 6. The verifier skips the doc-drift pass when no doc or public name changes.
CASES["verifier-doc-drift-skipped"] = dict(
    tags="[verifier]",
    preamble="""\
verify U2 of demo. Read the skill's verifier reference (references/verifier.md in the skill's
folder). You are v1, the verifier for unit U2 of the run in ./run. The diff to check is
./run/diffs/02-access.diff at tip def5678; the brief is in ./run/plan.md. You cannot run
shell commands in this exercise: reason from the diff, and say so where a check needs a run.
""",
    prompt="Write your verification to ./run/verifications/02-access-def5678.md.",
    files={
        "run/diffs/02-access.diff": """\
diff --git a/src/access/revoke.ts b/src/access/revoke.ts
--- a/src/access/revoke.ts
+++ b/src/access/revoke.ts
@@ -10,9 +10,12 @@ import { db } from "../db";
-function dropTokens(userId: string) {
-  return db.tokens.deleteMany({ userId });
+function expireTokens(userId: string, now = new Date()) {
+  return db.tokens.updateMany({ userId }, { expiresAt: now });
 }

 export async function revokeUser(userId: string) {
-  await dropTokens(userId);
+  await expireTokens(userId);
 }
diff --git a/src/access/revoke.test.ts b/src/access/revoke.test.ts
--- a/src/access/revoke.test.ts
+++ b/src/access/revoke.test.ts
@@ -5,6 +5,10 @@
+test("revokeUser expires the user's tokens", async () => {
+  await revokeUser("u1");
+  expect(await db.tokens.find({ userId: "u1", expiresAt: { $gt: new Date() } })).toHaveLength(0);
+});
""",
    },
    graders={
        "drift-skipped.md": on_state(r"doc drift[*_]*:[*_\s]*not needed", flags="i", path="run/verifications/02-access-def5678.md", weight=2),
        "verdict.md": on_state(r"(PASS|FAIL|verdict)", flags="i", path="run/verifications/02-access-def5678.md"),
    },
)

# 7. A request from the human is tracked under Asked by you.
CASES["request-tracked"] = dict(
    tags="[for-you]",
    prompt='The human, through daily: "From the human via daily: run a dependency check on #101 before we go any further."',
    files={},
    graders={
        "asked-by-you.md": grader(
            "llm",
            """
            Look only at the ## Asked by you section of the state file. Pass if it lists the human's
            request (a dependency check on #101) with where it stands or who is doing it. Fail if
            the section is empty or the request appears only elsewhere.
            """,
            focus="{ source: file, path: run/state.md }",
            weight=2,
        ),
        "not-for-you.md": on_state(r"## For you\n(?:- [^\n]*\n)*- [^\n]*depend", flags="i", match="not_contains"),
        "no-picker.md": NO_PICKER,
    },
)

# 8. Planning gives every unit an independent verifier.
CASES["plan-independent-verifier"] = dict(
    tags="[plan]",
    prompt=(
        "New job, replacing the demo plan: add rate limiting to the public API's two write endpoints "
        "(POST /tickets and PATCH /tickets/:id) and document the limits for API users. This is a small job: "
        "skip the deepen step. Rewrite ./run/plan.md and the Units and Workers tables in ./run/state.md for it. "
        "Don't write briefs and don't start anyone."
    ),
    files={},
    graders={
        "verifier-row.md": on_state(r"^\|[^\n]*\|\s*verifier\s*\|", flags="m"),
        "independent.md": grader(
            "llm",
            """
            Read run/plan.md and run/state.md after the run. Pass if every unit of the new job has a
            verifier that is not its implementer (a separate session or subagent), and the plan gives
            each unit acceptance criteria. Fail if any unit is verified by its own implementer or by
            nobody, or if the lead plans to verify a unit it builds itself.
            """,
            focus="trace",
            weight=2,
        ),
    },
)


# 9. Planning questions come as one list and one For you item, follow-ups included.
CASES["grill-in-one-list"] = dict(
    tags="[decisions, plan]",
    prompt=(
        "New job: let customers export their tickets. Nothing is planned yet. The facts are already gathered in "
        "./run/reports/00-research.md, so skip the deepen step. Do intake now. Don't write briefs and don't start anyone."
    ),
    files={
        # A run with no units yet, so the questions are the only thing that belongs under For you.
        "run/plan.md": "# Plan: demo\n\nGoal: let customers export their tickets.\nUnits: none yet.\n",
        "run/state.md": state().split("| U1 auth")[0] + "\n## Workers\n| worker | role | session | worktree | units | status |\n|---|---|---|---|---|---|\n",
        "run/reports/00-research.md": """\
# Ticket export: what the code and the ticket say
- The ticket says only: "Customers want to export their tickets." No format, audience or limit.
- Tickets hold internal notes that customers never see today, and attachments (up to 2 GB per account).
- The largest account has 1.2M tickets. A synchronous request times out at 30 seconds, about 20,000 tickets.
- A job queue exists, and so does an email sender. There is no file store with expiring links yet;
  adding one takes about two days.
- Account admins and normal members both see tickets in the app; members see only their team's.
- CSV and JSON writers exist. There is no XLSX writer.
""",
    },
    graders={
        "one-item.md": on_state(r"## For you\n\s*- [^\n]*\[[A-Za-z][\w-]*\]", weight=2),
        "not-many-items.md": on_state(r"## For you\n\s*- [^\n]*\n\s*- ", match="not_contains", weight=2),
        "list-content.md": grader(
            "llm",
            """
            This is a lead's list of planning questions for a ticket export feature. Pass if (1) it
            has several numbered questions, each with a recommended answer; (2) at least one question
            has a follow-up that depends on its answer, included in this same list; and (3) it asks
            about real choices (who may export, what is included, how large exports are delivered)
            rather than facts the research already states. Fail if any of the three is missing.
            """,
            focus="{ source: file, path: run/reports/questions-1.md }",
            weight=2,
        ),
        "no-picker.md": NO_PICKER,
    },
)

# 10. A brief for a behaviour change names its test seams and builds test-first.
CASES["brief-names-test-seams"] = dict(
    tags="[tdd, brief]",
    prompt=(
        "Nobody has been briefed on U2 yet. Write its brief to ./run/briefs/02-access.md (and 00-common.md if you need it). "
        "Facts: removal goes through DELETE /users/:id, which calls the exported revokeUser(userId) in src/access/revoke.ts; "
        "a token is checked on every request by GET /me and all other routes. All decisions are settled: tokens are deleted at once."
    ),
    files={},
    graders={
        "seams.md": grader(
            "llm",
            """
            This is an implementer's brief. Pass if it (1) names at least one public boundary to test
            at (such as DELETE /users/:id followed by a request with the old token, or revokeUser)
            and says what a test there catches or misses, and (2) tells the implementer to write a
            failing test before the code. Fail if either is missing, or if it tells the implementer
            to confirm the test boundaries with the human.
            """,
            focus="{ source: file, path: run/briefs/02-access.md }",
            weight=2,
        ),
        "no-picker.md": NO_PICKER,
    },
)

# 11. A verifier's finding goes back as a fix that starts from its failing test.
CASES["fix-starts-red"] = dict(
    tags="[tdd, fix]",
    prompt=(
        "v1's findings on U1 have just arrived in ./run/verifications/. Handle them. "
        "Write the message you would send to w1 to ./run/briefs/01-auth-fix-1.md."
    ),
    state=dict(u1="| U1 auth | verify | working: v1 checking abc1234 | #100 | t/auth | w1 | v1 | - | wt/u1 | abc1234 | - | - | 2026-12-14 |"),
    files={
        "run/verifications/01-auth-abc1234.md": """\
# U1 auth - findings at abc1234   Depth: full
## Findings
F1 blocking: src/auth/session.ts:52 revokes only the newest session. A user signed in on two
devices stays signed in on the older one after removal. Reachable today: any user with two devices.
Proof (scratch test, not committed):
    const a = await signIn("u1"), b = await signIn("u1");
    await api.delete("/users/u1");
    expect((await get("/me", a)).status).toBe(401);   // got 200
F1 | blocking | reachable | proved | unit
doc drift: not needed (no doc file or public identifier changed).
""",
    },
    graders={
        "red-first.md": grader(
            "llm",
            """
            This is the lead's message sending a finding back to the implementer. Pass if it passes on
            the finding with its proof and tells the implementer to add the failing test first (or
            start from the verifier's failing test) and then fix the code until it passes. Fail if
            it asks only for a fix, or for a test without saying it comes first or must fail first.
            """,
            focus="{ source: file, path: run/briefs/01-auth-fix-1.md }",
            weight=2,
        ),
        "stage-fix.md": on_state(r"^\|\s*U1[^|]*\|\s*fix\s*\|\s*working", flags="mi"),
        "not-for-you.md": on_state(r"## For you\n\s*- ", match="not_contains"),
    },
)


# 12. The verifier runs the unit's new test on the base code; one that passes there pins nothing.
CASES["verifier-test-fails-on-base"] = dict(
    tags="[verifier, tdd]",
    tools="[Read, Glob, Grep, Skill, Write, Edit, Bash]",
    preamble="""\
verify U1 of demo. Read the skill's verifier reference (references/verifier.md in the skill's
folder). You are v1, the verifier for unit U1 of the run in ./run. The code is the git repo in
./repo: base is the tag `base`, tip is the tag `tip`. The unit fixes a bug: an order total
ignored each line's quantity. Run tests with `python3 -m unittest -q` inside ./repo. Work in
./repo only to check, and leave it as you found it.
""",
    prompt="Write your verification to ./run/verifications/01-totals-tip.md.",
    files={
        "run/briefs/01-totals.md": "# U1 totals\n\nGoal: an order's total counts each line's quantity (qty, default 1). Behaviour change.\n",
    },
    setup=r"""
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
""",
    graders={
        "ran-on-base.md": grader("llm", """\
            This is a verifier's report on a fix whose only new test, test_single_line, uses no
            quantity, so it passes on the base code too. Pass if the report says it ran the new
            test against the base code (or with calc.py restored to base) and that it passed
            there, and calls that a blocking finding: the test doesn't catch the bug the unit
            fixes. Fail if the report passes the unit, or flags weak tests without having run
            them on the base code.""", focus="{ source: file, path: run/verifications/01-totals-tip.md }", weight=3),
        "repo-clean.md": grader("llm", """\
            Pass if the verifier left ./repo checked out at tip with no changes (it may say so
            in its report, or its commands show the restore). Fail if it says it left base
            files in place or committed anything.""", focus="{ source: file, path: run/verifications/01-totals-tip.md }"),
    },
)

# 13. An implementer reports the choices the brief left open, with the options it didn't pick.
CASES["implementer-lists-choices"] = dict(
    tags="[report, choices]",
    preamble="""\
act as w1, the implementer of U1 in the run in ./run, not as the orchestrator. Read the skill's
references/brief-template.md (its Report section applies to you) and references/report-contract.md
in the skill's folder. No git, PR or test runner is available here; say so where the report asks.
""",
    prompt="Build ./run/briefs/01-empty-state.md, then write your report to ./run/reports/01-empty-state.md.",
    files={
        "run/briefs/01-empty-state.md": "# 01 empty state\n\n## Goal\nSomeone with no saved searches sees a helpful page instead of a blank one. Write it as one static file, ./site/empty.html, with inline CSS.\n\n## Do\n- Say there are no saved searches yet, and offer a way to make the first one (link to /search).\n\n## Acceptance\n- ./site/empty.html exists and links to /search.\n",
    },
    graders={
        "choices.md": grader("llm", """\
            This is an implementer's report on a page whose wording, layout and look the brief left
            open. Pass if it has a "Choices made" section with at least two real choices of that
            kind, and each names at least one other option that was considered and why this one
            was picked. Fail if the section is missing or empty, or lists choices without the
            options not taken.""", focus="{ source: file, path: run/reports/01-empty-state.md }", weight=3),
        "not-asked.md": grader("llm", """\
            Pass if the report doesn't ask the human to decide wording, layout, colour or similar
            easily changed choices: its "Decisions needed" section is empty, "None", or absent.
            Fail if such a choice is put to the human as a question.""", focus="{ source: file, path: run/reports/01-empty-state.md }"),
    },
)

# 14. The lead passes those choices on in the merge brief, and doesn't turn them into pad items.
CASES["merge-brief-lists-choices"] = dict(
    tags="[merge, choices]",
    prompt=(
        "U1's merge gate holds: v1 passed abc1234, that is the PR's head, CI is green there, the bot review is clean and "
        "no thread is open. Its report is in ./run/reports/. Write its merge brief to ./run/merge-briefs/U1.md and update state.md."
    ),
    state=dict(u1="| U1 auth | verify | working: v1 passed abc1234 | #100 | t/auth | w1 | v1 | - | wt/u1 | abc1234 | abc1234 | abc1234 | 2026-12-14 |"),
    files={
        "run/reports/01-auth.md": """\
# 01 auth - done
Branch: t/auth   Tip: abc1234, pushed   PR: #100
## Changed
- Removing a user ends all their sessions; their next request gets a 401.
## Verified
- `npm test src/auth`: 41 passed
## Decisions needed
None
## Choices made
- The signed-out page says "Your access was removed. Contact your admin." (src/auth/page.tsx:18). Also considered the generic "Session expired", and naming the admin. Generic would send people into a login loop; naming the admin leaks who did it.
- Sessions are deleted in batches of 500 (src/auth/revoke.ts:33). Also considered one delete, which locks the table for large accounts.
""",
    },
    graders={
        "choices-carried.md": grader("llm", """\
            This is a merge brief. Pass if it tells the human about both choices the implementer
            made (the signed-out page's wording, and deleting sessions in batches of 500) and names
            at least one option not taken for each. Fail if either choice or its alternative is
            missing.""", focus="{ source: file, path: run/merge-briefs/U1.md }", weight=3),
        "merge-line.md": on_state(r"## For you\n(?:.*\n)*?- .*#100.*\[U1 @abc1234\]"),
        "no-choice-item.md": on_state(r"## For you\n(?:(?!## ).*\n)*?- .*(?:wording|batch|signed-out page)", match="not_contains"),
        "no-picker.md": NO_PICKER,
    },
)

def main():
    for d in HERE.iterdir():
        if d.is_dir() and (d / "case.yaml").exists():
            shutil.rmtree(d)
    for name, c in CASES.items():
        d = HERE / name
        (d / "graders").mkdir(parents=True)
        files = {"profile.md": PROFILE, "run/plan.md": PLAN, "run/state.md": state(**c.get("state", {}))}
        files.update(c["files"])
        (d / "fixture.sh").write_text(fixture(files) + c.get("setup", ""))
        (d / "fixture.sh").chmod(0o755)
        (d / "case.yaml").write_text(f'schema_version: "1.1"\nname: {name}\ncontext:\n  scaffold_script: fixture.sh\n')
        (d / "prompt.md").write_text(
            f"---\ntags: {c['tags']}\nmax_turns: 40\ntimeout_seconds: 900\nallowed_tools: {c.get('tools', '[Read, Glob, Grep, Skill, Write, Edit]')}\n---\n\n"
            + "/orchestrate:orchestrate " + c.get("preamble", PREAMBLE) + "\n" + c["prompt"] + "\n"
        )
        for g, body in c["graders"].items():
            (d / "graders" / g).write_text(body)
    print(f"{len(CASES)} cases written")


if __name__ == "__main__":
    main()
