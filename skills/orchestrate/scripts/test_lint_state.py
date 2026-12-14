"""Run: python3 -I -m unittest discover -s skills/orchestrate/scripts"""

import pathlib
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import lint_state  # noqa: E402

VALID_STATE = """\
# State
**Rex session:** my-run (session:abc123) · lead block:def456

## For you
- Merge #100 — unblocks deploy [U1 @abc1234]

## Asked by you
- Dependency check on #100 — verifier running [verifier-2]

## Waiting on others
- #101 access write — Platform team, required [U2]

## Units
| unit | stage | status | PR | branch | implementer | verifier | runner | worktree | tip | verified tip | final-review tip | last checked |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| U1 auth | merge | ready: needs approval | #100 | t/auth | w1 | v1 | - | wt/u1 | abc1234 | abc1234 | abc1234 | 2026-12-09 |
| U2 access | build | working: started | #101 | t/access | w2 | v1 | - | wt/u2 | def5678 | - | - | 2026-12-09 |

## Workers
| worker | role | session | worktree | units | status |
|---|---|---|---|---|---|
| w1 | implementer | [aaa111] | wt/u1 | U1 | merged: done |
| w2 | implementer | [bbb222] | wt/u2 | U2 | working: fixing tests |
| v1 | verifier | [ccc333] | wt/v | U1 U2 | working: idle |
"""


class ValidState(unittest.TestCase):
    def test_no_problems(self):
        self.assertEqual(lint_state.lint_string(VALID_STATE), [])


class MissingRexSession(unittest.TestCase):
    def test_missing(self):
        text = VALID_STATE.replace("**Rex session:** my-run (session:abc123) · lead block:def456\n", "")
        problems = lint_state.lint_string(text)
        self.assertTrue(any("Rex session" in p for p in problems))


class MissingSections(unittest.TestCase):
    def test_missing_for_you(self):
        text = VALID_STATE.replace("## For you\n- Merge #100 — unblocks deploy [U1 @abc1234]\n\n", "")
        problems = lint_state.lint_string(text)
        self.assertTrue(any("For you" in p for p in problems))

    def test_missing_workers(self):
        text = VALID_STATE.split("## Workers")[0]
        problems = lint_state.lint_string(text)
        self.assertTrue(any("Workers" in p for p in problems))


class ForbiddenSections(unittest.TestCase):
    def test_paused_section(self):
        text = VALID_STATE + "\n## Paused\nSome reason\n"
        problems = lint_state.lint_string(text)
        self.assertTrue(any("Paused" in p for p in problems))

    def test_punted_section(self):
        text = VALID_STATE + "\n## Punted\nSome reason\n"
        problems = lint_state.lint_string(text)
        self.assertTrue(any("Punted" in p for p in problems))


class InvalidStage(unittest.TestCase):
    def test_bad_stage(self):
        text = VALID_STATE.replace("| U1 auth | merge |", "| U1 auth | review |")
        problems = lint_state.lint_string(text)
        self.assertTrue(any("invalid stage" in p for p in problems))

    def test_all_valid_stages(self):
        for stage in lint_state.VALID_STAGES:
            text = VALID_STATE.replace("| U1 auth | merge |", f"| U1 auth | {stage} |")
            problems = lint_state.lint_string(text)
            stage_problems = [p for p in problems if "invalid stage" in p]
            self.assertEqual(stage_problems, [], f"stage {stage!r} reported as invalid")


class InvalidStatus(unittest.TestCase):
    def test_bad_status_word(self):
        text = VALID_STATE.replace("working: started", "building: started")
        problems = lint_state.lint_string(text)
        self.assertTrue(any("invalid status word" in p for p in problems))

    def test_long_note(self):
        long_note = "x" * 70
        text = VALID_STATE.replace("working: started", f"working: {long_note}")
        problems = lint_state.lint_string(text)
        self.assertTrue(any("status note" in p and "chars" in p for p in problems))


class TablePlacement(unittest.TestCase):
    def test_unit_row_outside_units_section(self):
        # Put a unit table under For you (before Units section)
        unit_table = (
            "| unit | stage | status | PR |\n|---|---|---|---|\n"
            "| X1 bad | build | working: oops | #999 |\n\n"
        )
        text = VALID_STATE.replace("## Waiting on others\n", unit_table + "## Waiting on others\n")
        problems = lint_state.lint_string(text)
        self.assertTrue(any("unit table row outside" in p for p in problems))

    def test_worker_row_outside_workers_section(self):
        # Put a worker table under ## Units (before ## Workers)
        worker_table = (
            "| worker | role | session | worktree | units | status |\n"
            "|---|---|---|---|---|---|\n"
            "| bad-w | implementer | [zzz] | wt/z | X1 | working: oops |\n\n"
        )
        text = VALID_STATE.replace("## Workers\n", worker_table + "## Workers\n")
        problems = lint_state.lint_string(text)
        self.assertTrue(any("worker table row outside" in p for p in problems))


class FileInterface(unittest.TestCase):
    def test_lint_from_file(self):
        with tempfile.NamedTemporaryFile(mode="w", suffix=".md", delete=False) as f:
            f.write(VALID_STATE)
            f.flush()
            problems = lint_state.lint(f.name)
        self.assertEqual(problems, [])

    def test_lint_bad_file(self):
        with tempfile.NamedTemporaryFile(mode="w", suffix=".md", delete=False) as f:
            f.write("# State\nno rex session\n")
            f.flush()
            problems = lint_state.lint(f.name)
        self.assertTrue(len(problems) > 0)


class DecisionWriteUps(unittest.TestCase):
    def test_decision_needs_write_up(self):
        text = VALID_STATE.replace("- Merge #100 — unblocks deploy [U1 @abc1234]", "- Ship the new flag now? — I'd ship it [D1]")
        self.assertTrue(any("[D1]" in p for p in lint_state.lint_string(text)))

    def test_decision_with_write_up_passes(self):
        text = VALID_STATE.replace("- Merge #100 — unblocks deploy [U1 @abc1234]", "- Ship the new flag now? — I'd ship it [D1]")
        text += "\n## Decisions\n### D1 Ship the new flag now?\nBackground. Options. Recommendation. Links.\n"
        self.assertEqual([p for p in lint_state.lint_string(text) if "D1" in p or "decision" in p], [])

    def test_untagged_decision(self):
        text = VALID_STATE.replace("- Merge #100 — unblocks deploy [U1 @abc1234]", "- Ship the new flag now? — I'd ship it")
        self.assertTrue(any("no [tag]" in p for p in lint_state.lint_string(text)))

    def test_do_item_needs_write_up_but_merge_does_not(self):
        text = VALID_STATE.replace("- Merge #100 — unblocks deploy [U1 @abc1234]", "- Merge #100 — unblocks deploy [U1 @abc1234]\n- File the two tickets for their owners [D2]")
        problems = lint_state.lint_string(text)
        self.assertTrue(any("item [D2] has no '### D2'" in p for p in problems))
        self.assertFalse(any("[U1]" in p for p in problems))

    def test_merge_line_needs_verified_commit(self):
        text = VALID_STATE.replace("- Merge #100 — unblocks deploy [U1 @abc1234]", "- Merge #100 — unblocks deploy [U1 @abc1234]\n- Merge #101 — the docs [U2]")
        problems = lint_state.lint_string(text)
        self.assertTrue(any("[U2 @<verified tip>]" in p for p in problems))
        self.assertFalse(any("U1" in p for p in problems))

    def test_every_line_needs_its_own_tag(self):
        text = VALID_STATE.replace("- Merge #100 — unblocks deploy [U1 @abc1234]", "- Merge #100 — unblocks deploy [U1 @abc1234]\n- Approve and merge #101 [U1]\n- Merge #102")
        problems = lint_state.lint_string(text)
        self.assertTrue(any("[U1] is also on line" in p for p in problems))
        self.assertTrue(any("item has no [tag]" in p for p in problems))

    def test_heading_tag_with_colon_matches(self):
        text = VALID_STATE.replace("- Merge #100 — unblocks deploy [U1 @abc1234]", "- Pick the next work? — I'd do 1 [NX]")
        text += "\n## Decisions\n### NX: next work\nBackground.\n"
        self.assertEqual([p for p in lint_state.lint_string(text) if "NX" in p], [])


if __name__ == "__main__":
    unittest.main()


class SectionNames(unittest.TestCase):
    def test_old_waiting_on_review_asks_for_rename(self):
        text = VALID_STATE.replace("## Waiting on others", "## Waiting on review")
        problems = lint_state.lint_string(text)
        self.assertTrue(any("rename" in p for p in problems))
        self.assertFalse(any("missing required section '## Waiting on others'" in p for p in problems))

    def test_asked_by_you_required(self):
        text = VALID_STATE.replace("## Asked by you\n", "## Notes\n")
        self.assertTrue(any("Asked by you" in p for p in lint_state.lint_string(text)))

