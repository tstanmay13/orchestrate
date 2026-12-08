"""End Claude Code sessions that have nothing left to do.

  close_sessions.py NAME...       end every process of the named sessions (a trailing "[ref]" is ignored)
  close_sessions.py --finished    end the worker sessions sweep.py lists as free, in every run, closed runs included
  close_sessions.py --duplicates  end all but the newest process of any session that runs more than once
  --dry-run prints what would end and ends nothing.

A process gets SIGTERM; its transcript stays and `claude --resume <session id>` reopens it. Sessions are found
through Claude Code's per-process records, <config>/sessions/<pid>.json (CLAUDE_CONFIG_DIR, else ~/.claude). A
record counts only while its pid is alive and was started at the time the record gives, so a reused pid is never
hit. This script's own process and its ancestors are never ended. --finished leaves a busy session running.
On a host without these records nothing is found: give the human the names to close instead.
State root for --finished: ORCHESTRATE_HOME, else ~/.config/agent-orchestrate.
"""

from __future__ import annotations

import argparse
import json
import os
import pathlib
import signal
import subprocess
import sys
from collections.abc import Callable, Iterable
from dataclasses import dataclass

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import sweep  # noqa: E402


@dataclass(frozen=True)
class Proc:
    pid: int
    session: str
    name: str
    started: int
    busy: bool


def started_at(pid: int) -> set[str]:
    """The process's start time as ps prints it, in UTC and in local time (records have used both)."""
    times = set()
    for tz in ({**os.environ, "TZ": "UTC"}, dict(os.environ)):
        out = subprocess.run(["ps", "-o", "lstart=", "-p", str(pid)], capture_output=True, text=True, env=tz)
        if out.stdout.split():
            times.add(" ".join(out.stdout.split()))
    return times


def load(sessions_dir: pathlib.Path, started: Callable[[int], set[str]] | None = None) -> list[Proc]:
    started = started or started_at
    procs = []
    for path in sorted(sessions_dir.glob("*.json")):
        try:
            record = json.loads(path.read_text())
            pid, when = int(record["pid"]), record.get("procStart")
        except (OSError, ValueError, KeyError, TypeError):
            continue
        if not when or " ".join(when.split()) not in started(pid):
            continue
        procs.append(
            Proc(pid, record.get("sessionId", ""), record.get("name") or "", int(record.get("startedAt") or 0),
                 record.get("status") == "busy")
        )
    return procs


def ancestors(pid: int) -> set[int]:
    seen = set()
    while pid > 1 and pid not in seen:
        seen.add(pid)
        out = subprocess.run(["ps", "-o", "ppid=", "-p", str(pid)], capture_output=True, text=True).stdout.strip()
        pid = int(out) if out.isdigit() else 0
    return seen


def by_name(procs: Iterable[Proc], names: Iterable[str]) -> list[Proc]:
    wanted = {n.split()[0] for n in names if n.split()}
    return [p for p in procs if p.name in wanted]


def duplicates(procs: Iterable[Proc]) -> list[Proc]:
    groups: dict[str, list[Proc]] = {}
    for p in procs:
        if p.session:
            groups.setdefault(p.session, []).append(p)
    return [old for group in groups.values() for old in sorted(group, key=lambda p: (p.started, p.pid))[:-1]]


def finished_names(root: pathlib.Path) -> list[str]:
    names = []
    for state in sorted(root.glob("runs/*/state.md")):
        text = state.read_text()
        closed, _, units = sweep.parse_state(state.parent.name, text)
        names += sweep.closeable_sessions(state.parent.name, text, units, closed)
    return names


def main(argv: list[str] | None = None, *, kill: Callable[[int, int], None] = os.kill) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("names", nargs="*")
    parser.add_argument("--finished", action="store_true")
    parser.add_argument("--duplicates", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--sessions-dir", type=pathlib.Path)
    parser.add_argument("--state-root", type=pathlib.Path)
    args = parser.parse_args(argv)
    if not (args.names or args.finished or args.duplicates):
        parser.error("give session names, --finished or --duplicates")

    config = pathlib.Path(os.environ.get("CLAUDE_CONFIG_DIR", "~/.claude")).expanduser()
    procs = load(args.sessions_dir or config / "sessions")
    root = args.state_root or pathlib.Path(os.environ.get("ORCHESTRATE_HOME", "~/.config/agent-orchestrate")).expanduser()

    targets: dict[int, tuple[Proc, str]] = {}
    for p in by_name(procs, args.names):
        targets[p.pid] = (p, "named")
    if args.finished:
        for p in by_name(procs, finished_names(root)):
            if p.busy:
                print(f"left running (busy): {p.name} pid {p.pid}")
            else:
                targets.setdefault(p.pid, (p, "finished"))
    if args.duplicates:
        for p in duplicates(procs):
            targets.setdefault(p.pid, (p, "older duplicate"))

    own = ancestors(os.getpid())
    for pid, (p, why) in sorted(targets.items()):
        if pid in own:
            print(f"skipped (this process): {p.name or p.session} pid {pid}")
            continue
        print(f"{'would end' if args.dry_run else 'ended'} ({why}): {p.name or p.session} pid {pid}")
        if not args.dry_run:
            try:
                kill(pid, signal.SIGTERM)
            except ProcessLookupError:
                pass
    if not targets:
        print("nothing to end")
    return 0


if __name__ == "__main__":
    sys.exit(main())
