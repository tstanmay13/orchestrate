"""Run: python3 -I -m unittest discover -s skills/orchestrate/scripts"""

import contextlib
import io
import json
import os
import pathlib
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import close_sessions  # noqa: E402

STATE = """# State
**Closed:** 2026-11-18

## Workers
| worker | session | units | status |
|---|---|---|---|
| 2026-11-06-r-P1 | [abcd] | 01 | working |
"""

OPEN = """# State

## Workers
| worker | session | units | status |
|---|---|---|---|
| 2026-12-04-x-u1 | [1111] | 01 | dropped: merged |
| 2026-12-04-x-u4 | [2222] | 04 | working |
| 2026-12-04-x-u5 | [3333] | 05 | dropped: merged |
"""


class CloseSessions(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = pathlib.Path(tmp.name)
        self.sessions = self.root / "sessions"
        self.sessions.mkdir()
        self.live: dict[int, str] = {}
        patcher = mock.patch.object(close_sessions, "started_at", lambda pid: {self.live[pid]} if pid in self.live else set())
        patcher.start()
        self.addCleanup(patcher.stop)

    def record(self, pid, name, session, started, status="idle", alive=True):
        when = f"Mon Dec  7 10:00:{pid % 60:02d} 2026"
        (self.sessions / f"{pid}.json").write_text(json.dumps(
            {"pid": pid, "sessionId": session, "name": name, "startedAt": started, "status": status, "procStart": when}))
        if alive:
            self.live[pid] = " ".join(when.split())

    def run_main(self, *argv):
        ended = []
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            close_sessions.main([*argv, "--sessions-dir", str(self.sessions), "--state-root", str(self.root)],
                                kill=lambda pid, sig: ended.append(pid))
        return sorted(ended), out.getvalue()

    def test_named_ends_every_process_of_the_name_and_ignores_the_ref(self):
        self.record(10, "a", "s1", 1)
        self.record(11, "a", "s1", 2)
        self.record(12, "b", "s2", 1)
        self.assertEqual(self.run_main("a [ab12]")[0], [10, 11])

    def test_dead_or_reused_pid_is_never_ended(self):
        self.record(20, "a", "s1", 1, alive=False)
        self.record(21, "a", "s1", 2)
        self.live[21] = "Tue Dec  8 09:00:00 2026"
        self.assertEqual(self.run_main("a")[0], [])

    def test_duplicates_keep_the_newest_process(self):
        self.record(30, "orch", "s1", 100)
        self.record(31, "orch", "s1", 300)
        self.record(32, "orch", "s1", 200)
        self.record(33, "solo", "s2", 100)
        self.assertEqual(self.run_main("--duplicates")[0], [30, 32])

    def test_finished_reads_open_and_closed_runs_and_spares_busy_sessions(self):
        for run, text in {"2026-11-06-r": STATE, "2026-12-04-x": OPEN}.items():
            (self.root / "runs" / run).mkdir(parents=True)
            (self.root / "runs" / run / "state.md").write_text(text)
        self.record(40, "2026-11-06-r-P1", "s1", 1)
        self.record(41, "2026-12-04-x-u1", "s2", 1)
        self.record(42, "2026-12-04-x-u4", "s3", 1)
        self.record(43, "2026-12-04-x-u5", "s4", 1, status="busy")
        ended, out = self.run_main("--finished")
        self.assertEqual(ended, [40, 41])
        self.assertIn("left running (busy): 2026-12-04-x-u5", out)

    def test_never_ends_its_own_process(self):
        self.record(os.getpid(), "me", "s1", 1)
        ended, out = self.run_main("me")
        self.assertEqual(ended, [])
        self.assertIn("skipped (this process)", out)

    def test_dry_run_ends_nothing(self):
        self.record(50, "a", "s1", 1)
        ended, out = self.run_main("a", "--dry-run")
        self.assertEqual(ended, [])
        self.assertIn("would end (named): a pid 50", out)


if __name__ == "__main__":
    unittest.main()
