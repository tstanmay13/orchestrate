"""Run: python3 -I -m unittest discover -s skills/orchestrate/scripts"""

import json
import os
import pathlib
import stat
import subprocess
import sys
import tempfile
import threading
import unittest

SCRIPT = pathlib.Path(__file__).parent / "watch_prs.py"

# Stands in for the GitHub CLI: answers the three calls the watcher makes from files in $FAKE_GH.
FAKE_GH = """#!/usr/bin/env python3
import json, os, sys
d = os.environ["FAKE_GH"]
a = sys.argv[1:]
if a[:2] == ["repo", "view"]:
    print(json.dumps({"nameWithOwner": "acme/app"}))
elif a[:2] == ["api", "user"]:
    print("me")
else:
    n = next(x[2:] for x in a if x.startswith("n="))
    pr = json.load(open(os.path.join(d, n + ".json")))
    print(json.dumps({"data": {"repository": {"pullRequest": pr}}}))
"""


def pr(state="OPEN", sha="a" * 40, mergeable="MERGEABLE", checks=(), comments=(), reviews=(), threads=()):
    def note(i, login):
        # GraphQL gives app logins without "[bot]"; the author's type tells them apart.
        kind = "Bot" if login.endswith("-bot") else "User"
        return {"id": i, "url": f"https://x/{i}", "author": {"__typename": kind, "login": login}}
    return {
        "state": state, "headRefOid": sha, "mergeable": mergeable,
        "comments": {"nodes": [note(*c) for c in comments]},
        "reviews": {"nodes": [note(*r) for r in reviews]},
        "reviewThreads": {"nodes": [{"comments": {"nodes": [note(*c) for c in t]}} for t in threads]},
        "commits": {"nodes": [{"commit": {"statusCheckRollup": {"contexts": {"nodes": [
            {"__typename": "CheckRun", "name": n, "status": s, "conclusion": c} for n, s, c in checks
        ]}}}}]},
    }


class WatchPrs(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = pathlib.Path(self.tmp.name)
        gh = self.dir / "gh"
        gh.write_text(FAKE_GH.replace("#!/usr/bin/env python3", f"#!{sys.executable}"))
        gh.chmod(gh.stat().st_mode | stat.S_IEXEC)
        self.state = self.dir / "seen.json"

    def tearDown(self):
        self.tmp.cleanup()

    def put(self, number, data):
        (self.dir / f"{number}.json").write_text(json.dumps(data))

    def watch(self, *prs, extra=(), timeout=30):
        env = {**os.environ, "FAKE_GH": str(self.dir), "PATH": f"{self.dir}{os.pathsep}{os.environ['PATH']}"}
        done = subprocess.run(
            [sys.executable, "-I", str(SCRIPT), "--repo", str(self.dir), "--state", str(self.state),
             "--bots", "review-bot", "--hold", "^review", "--interval", "0.5", *extra, *prs],
            capture_output=True, text=True, timeout=timeout, env=env,
        )
        self.assertEqual(done.returncode, 0, done.stderr)
        return done.stdout.splitlines()

    def test_reports_red_conflict_and_notes_but_not_own_or_other_bots(self):
        self.state.write_text("[]")
        self.put(1, pr(mergeable="CONFLICTING",
                       checks=[("lint", "COMPLETED", "FAILURE"), ("review (bot)", "IN_PROGRESS", None)],
                       comments=[("c1", "me"), ("c2", "ci-bot")],
                       reviews=[("r1", "review-bot")],
                       threads=[[("t1", "review-bot"), ("t2", "me")], [("t3", "alice")]]))
        self.assertEqual(self.watch("1"), [
            "red #1 lint @aaaaaaaaaa",
            "conflict #1 @aaaaaaaaaa",
            "review #1 review-bot https://x/r1",
            "review #1 review-bot https://x/t1",
            "human #1 alice https://x/t3",
            "hold #1: review (bot)",
        ])

    def test_restart_wakes_only_for_new_events(self):
        self.put(2, pr(checks=[("lint", "COMPLETED", "FAILURE")]))
        self.assertEqual(self.watch("2"), ["red #2 lint @aaaaaaaaaa"])
        later = pr(checks=[("lint", "COMPLETED", "FAILURE")], threads=[[("t9", "alice")]])
        threading.Timer(1.5, self.put, args=(2, later)).start()
        self.assertEqual(self.watch("2"), ["human #2 alice https://x/t9"])

    def test_a_fix_push_reports_the_same_failure_again_on_the_new_head(self):
        self.put(3, pr(checks=[("lint", "COMPLETED", "FAILURE")]))
        self.watch("3")
        self.put(3, pr(sha="b" * 40, checks=[("lint", "COMPLETED", "FAILURE")]))
        self.assertEqual(self.watch("3"), ["red #3 lint @bbbbbbbbbb"])

    def test_first_run_takes_existing_notes_as_read(self):
        self.put(7, pr(checks=[("lint", "COMPLETED", "FAILURE")], threads=[[("t1", "alice")]]))
        self.assertEqual(self.watch("7"), ["red #7 lint @aaaaaaaaaa"])

    def test_no_green_while_mergeability_is_unknown_or_conflicting(self):
        self.put(8, pr(mergeable="UNKNOWN", checks=[("lint", "COMPLETED", "SUCCESS")]))
        self.assertEqual(self.watch("8", extra=("--timeout", "1")), ["quiet: #8 (nothing new after 1s)"])

    def test_green_only_once_every_check_finished_without_failure(self):
        self.put(4, pr(checks=[("lint", "COMPLETED", "SUCCESS"), ("e2e", "IN_PROGRESS", None)]))
        threading.Timer(1.5, self.put, args=(4, pr(checks=[
            ("lint", "COMPLETED", "SUCCESS"), ("e2e", "COMPLETED", "SKIPPED")]))).start()
        self.assertEqual(self.watch("4"), ["green #4 @aaaaaaaaaa"])

    def test_merged_pr_is_reported_and_ends_the_watch(self):
        self.put(5, pr(state="MERGED"))
        self.assertEqual(self.watch("5"), ["merged #5"])

    def test_times_out_quietly(self):
        self.put(6, pr(checks=[("lint", "IN_PROGRESS", None)]))
        self.assertEqual(self.watch("6", extra=("--timeout", "1")), ["quiet: #6 (nothing new after 1s)"])


if __name__ == "__main__":
    unittest.main()
