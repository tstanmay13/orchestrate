"""Lint a state.md against the schema the orchestrate skill defines.

Checks:
- **Rex session:** line present
- Required sections: For you, Asked by you, Waiting on others (or the older Waiting on review), Units, Workers
- Unit rows only under ## Units, worker rows only under ## Workers
- Stage values from the documented list
- Status words from the documented list
- Status note ≤ 60 characters
- No ## Paused or ## Punted sections
- Every For you line ends in a [tag] no other For you line uses
- Every For you line but a merge or an incident has a ### <tag> write-up under ## Decisions
- A merge line's tag names the verified commit: [U3 @abc1234]

Usage: python3 -I lint_state.py <state.md> [<state.md> ...]
Exit 1 if any problem found, 0 otherwise.
"""

from __future__ import annotations

import re
import sys

VALID_STAGES = {
    "build", "self-check", "ai-review", "verify", "run",
    "fix", "merge", "real-run", "done",
}

VALID_STATUS_WORDS = {
    "needs-you", "ready", "in-review", "working",
    "waiting", "paused", "merged", "dropped",
}

STATUS_NOTE_MAX = 60

# A separator row is all pipes, dashes, and spaces (the |---|---| row).
_SEP_RE = re.compile(r"^\|[\s|:-]+\|$")


def _is_separator(line: str) -> bool:
    return bool(_SEP_RE.match(line.strip()))


def _split_cells(line: str) -> list[str]:
    """Split a markdown table row into its cell texts."""
    stripped = line.strip()
    if stripped.startswith("|"):
        stripped = stripped[1:]
    if stripped.endswith("|"):
        stripped = stripped[:-1]
    return [c.strip() for c in stripped.split("|")]


def _find_col(headers: list[str], name: str) -> int | None:
    """Find a column by exact header name (case-insensitive)."""
    target = name.lower()
    for i, h in enumerate(headers):
        if h.strip().lower() == target:
            return i
    return None


def _is_table_row(line: str) -> bool:
    s = line.strip()
    return s.startswith("|") and s.endswith("|") and s.count("|") >= 3


def _is_unit_row(cells: list[str], headers: list[str]) -> bool:
    """A unit row has a 'unit' column header; distinguish from worker rows
    by the presence of stage/PR/branch columns in the header."""
    return _find_col(headers, "unit") is not None


def _is_worker_row(cells: list[str], headers: list[str]) -> bool:
    return _find_col(headers, "worker") is not None


def lint_string(text: str) -> list[str]:
    """Lint state.md content given as a string."""
    return _lint_lines(text.splitlines(keepends=True))


def lint(path: str) -> list[str]:
    """Return a list of 'line N: message' strings."""
    with open(path) as f:
        lines = f.readlines()
    return _lint_lines(lines)


def _lint_lines(lines: list[str]) -> list[str]:
    problems: list[str] = []
    has_rex_session = False
    sections_found: set[str] = set()
    current_section: str | None = None
    # Track table context: header cells of the most recent table in the
    # current section.
    table_headers: list[str] | None = None
    in_table = False  # True after a header + separator pair

    required_sections = {"For you", "Asked by you", "Waiting on others", "Units", "Workers"}

    for lineno_0, raw in enumerate(lines):
        lineno = lineno_0 + 1
        line = raw.rstrip("\n")

        # Rex session line
        if line.startswith("**Rex session:**"):
            has_rex_session = True

        # Forbidden sections
        if re.match(r"^##\s+Paused\b", line):
            problems.append(f"line {lineno}: forbidden section '## Paused' (use **Punted:** line or paused status)")
        if re.match(r"^##\s+Punted\b", line):
            problems.append(f"line {lineno}: forbidden section '## Punted' (use **Punted:** line)")

        # Track sections
        m = re.match(r"^##\s+(.+)$", line)
        if m:
            current_section = m.group(1).strip()
            sections_found.add(current_section)
            table_headers = None
            in_table = False
            continue

        # Table parsing
        if _is_table_row(line):
            if not in_table:
                # This could be a header row; next line should be separator.
                candidate_headers = _split_cells(line)
                # Peek ahead for separator
                if lineno_0 + 1 < len(lines) and _is_separator(lines[lineno_0 + 1]):
                    table_headers = candidate_headers
                    in_table = True
                    continue
                elif _is_separator(line):
                    # This is the separator itself right after a header we
                    # already captured.
                    continue
                else:
                    # Data row without a recognized header; skip.
                    continue
            elif _is_separator(line):
                continue
            else:
                # Data row inside a table
                cells = _split_cells(line)
                if table_headers is None:
                    continue

                # Determine if this is a unit table or worker table
                is_unit_table = _find_col(table_headers, "unit") is not None and _find_col(table_headers, "stage") is not None
                is_worker_table = _find_col(table_headers, "worker") is not None and _find_col(table_headers, "role") is not None

                # Check unit rows are only under ## Units
                if is_unit_table and current_section != "Units":
                    problems.append(f"line {lineno}: unit table row outside ## Units section (found in {current_section!r})")

                # Check worker rows are only under ## Workers
                if is_worker_table and current_section != "Workers":
                    problems.append(f"line {lineno}: worker table row outside ## Workers section (found in {current_section!r})")

                # Validate stage (unit tables only)
                if is_unit_table:
                    stage_col = _find_col(table_headers, "stage")
                    if stage_col is not None and stage_col < len(cells):
                        stage_val = cells[stage_col].strip()
                        if stage_val and stage_val != "-" and stage_val.lower() not in VALID_STAGES:
                            problems.append(
                                f"line {lineno}: invalid stage {stage_val!r}; "
                                f"must be one of {sorted(VALID_STAGES)}"
                            )

                # Validate status word and note length (both tables)
                status_col = _find_col(table_headers, "status")
                if status_col is not None and status_col < len(cells):
                    status_val = cells[status_col].strip()
                    if status_val and status_val != "-":
                        # Status is "word: note" or just "word"
                        sm = re.match(r"([a-z-]+)(?::\s*(.*))?$", status_val, re.IGNORECASE)
                        if sm:
                            word = sm.group(1).lower()
                            note = sm.group(2) or ""
                            if word not in VALID_STATUS_WORDS:
                                problems.append(
                                    f"line {lineno}: invalid status word {word!r}; "
                                    f"must be one of {sorted(VALID_STATUS_WORDS)}"
                                )
                            if len(note) > STATUS_NOTE_MAX:
                                problems.append(
                                    f"line {lineno}: status note is {len(note)} chars "
                                    f"(max {STATUS_NOTE_MAX}): {note[:70]}..."
                                )
                        # else: not a recognized status format, could be a
                        # free-form entry; skip rather than false-positive
        else:
            # Non-table line (including blank) resets table tracking
            if in_table:
                in_table = False
                table_headers = None

    if not has_rex_session:
        problems.append("line 1: missing **Rex session:** line")

    if "Waiting on review" in sections_found:
        sections_found.add("Waiting on others")
        problems.append("line 1: rename '## Waiting on review' to '## Waiting on others'")
    for sect in sorted(required_sections - sections_found):
        problems.append(f"line 1: missing required section '## {sect}'")

    problems.extend(_lint_decisions(lines))
    return problems


def _section(lines: list[str], name: str) -> list[tuple[int, str]]:
    out, inside = [], False
    for i, raw in enumerate(lines):
        line = raw.rstrip("\n")
        if re.match(r"^##\s+", line) and not line.startswith("###"):
            inside = re.match(rf"^##\s+{re.escape(name)}\s*$", line) is not None
            continue
        if inside:
            out.append((i + 1, line))
    return out


MERGE_LINE = re.compile(r"^- (merge|approve(\s+and\s+merge)?)\s+(pr\s+)?#\d+", re.I)


def _lint_decisions(lines: list[str]) -> list[str]:
    """Every For you line ends in its own [tag]; every one but a merge or an incident has a write-up.

    The pad keys each item by its tag (so rewording a line keeps its number) and shows the
    matching ### entry as the item's detail.
    """
    problems: list[str] = []
    written = {m.group(1).rstrip(":.,") for _, l in _section(lines, "Decisions") if (m := re.match(r"^###\s+\[?([^\]\s]+)\]?", l))}
    seen: dict[str, int] = {}
    for lineno, line in _section(lines, "For you"):
        if not line.startswith("- "):
            continue
        is_decision = "?" in line.split(" — ")[0]
        kind = "decision" if is_decision else "item"
        tag = re.search(r"\[([^\]]+)\]\s*$", line)
        if not tag:
            problems.append(f"line {lineno}: {kind} has no [tag] at the end (the pad keys items by it)")
            continue
        t = tag.group(1).split()[0]
        if t in seen:
            problems.append(f"line {lineno}: [{t}] is also on line {seen[t]}; give each For you line its own tag")
        seen.setdefault(t, lineno)
        if MERGE_LINE.match(line):
            if not re.search(r"@[0-9a-fA-F]{7,40}\b", tag.group(1)):
                problems.append(f"line {lineno}: merge line's tag needs the verified commit, as [{t} @<verified tip>]")
            continue
        if re.match(r"^- incident:", line, re.I):
            continue
        if t not in written:
            problems.append(f"line {lineno}: {kind} [{t}] has no '### {t}' write-up under ## Decisions (the pad shows it as the item's detail)")
    return problems


def main() -> int:
    if len(sys.argv) < 2:
        print(f"Usage: {sys.argv[0]} <state.md> [<state.md> ...]", file=sys.stderr)
        return 2

    total = 0
    for path in sys.argv[1:]:
        problems = lint(path)
        if problems:
            print(f"\n{path}:")
            for p in problems:
                print(f"  {p}")
            total += len(problems)

    if total:
        print(f"\n{total} problem(s) found.")
        return 1
    else:
        print("No problems found.")
        return 0


if __name__ == "__main__":
    sys.exit(main())
