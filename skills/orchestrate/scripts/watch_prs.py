#!/usr/bin/env python3
"""Wait until an open pull request needs a worker, then print what and exit.

Meant to run under a background monitor (Claude Code's Monitor tool), like watch_merges.sh, so the
worker that owns a PR spends no model tokens while CI and reviews run, and wakes when there is
something to do. It reads each PR with one `gh api graphql` call per interval and only reads.

It prints one line per new event and exits 0:
  red #N <check> @<sha>        a check failed on the current head
  conflict #N @<sha>           the PR no longer merges cleanly with its base
  review #N <bot> <url>        a reviewer bot named with --bots wrote a review, thread or comment
  human #N <login> <url>       a person other than --self wrote; the worker does not answer these
  green #N @<sha>              every check on the head finished and none failed
  merged #N / closed #N        the PR left the open state; it is dropped from the watch
After the events it prints `hold #N: <checks>` for each PR whose checks matching --hold are still
running, because a push now would cancel them.

Events already printed are remembered in --state, so a restarted watch only wakes for new ones.
The first run with a new --state file takes the notes already on the PR as read: it reports the
current checks and conflicts, but only notes written after it started.
On timeout it prints `quiet: #N ...` and exits 0, so a forgotten watch comes back up once.

Usage: watch_prs.py --repo <checkout> --state <file> [--bots a,b] [--self LOGIN]
                    [--hold REGEX] [--interval 120] [--timeout 86400] PR [PR...]
"""

import argparse
import json
import re
import subprocess
import sys
import time
from pathlib import Path

QUERY = """query($o:String!,$r:String!,$n:Int!){repository(owner:$o,name:$r){pullRequest(number:$n){
 state headRefOid mergeable
 comments(last:50){nodes{id url author{__typename login}}}
 reviews(last:50){nodes{id url author{__typename login}}}
 reviewThreads(last:100){nodes{comments(last:20){nodes{id url author{__typename login}}}}}
 commits(last:1){nodes{commit{statusCheckRollup{contexts(first:100){nodes{
  __typename ... on CheckRun{name status conclusion} ... on StatusContext{context state}}}}}}}}}}"""

FAILED = {"FAILURE", "ERROR", "TIMED_OUT", "CANCELLED", "ACTION_REQUIRED", "STARTUP_FAILURE"}
PASSED = {"SUCCESS", "NEUTRAL", "SKIPPED"}


def gh(repo, *args):
    return subprocess.run(["gh", *args], cwd=repo, check=True, capture_output=True, text=True).stdout


def slug(repo):
    return json.loads(gh(repo, "repo", "view", "--json", "nameWithOwner"))["nameWithOwner"]


def read_pr(repo, owner, name, number):
    out = gh(repo, "api", "graphql", "-f", f"query={QUERY}",
             "-F", f"o={owner}", "-F", f"r={name}", "-F", f"n={number}")
    return json.loads(out)["data"]["repository"]["pullRequest"]


def checks(pr):
    nodes = pr["commits"]["nodes"]
    rollup = nodes[0]["commit"]["statusCheckRollup"] if nodes else None
    out = []
    for c in (rollup or {}).get("contexts", {}).get("nodes", []):
        if c.get("__typename") == "StatusContext":
            state = c["state"]
            out.append((c["context"], "done" if state != "PENDING" else "running",
                        state if state != "PENDING" else None))
        else:
            out.append((c["name"], "done" if c["status"] == "COMPLETED" else "running", c.get("conclusion")))
    return out


def events(number, pr, bots, me, hold):
    """Return (events as (key, line), hold line or None). Keys make each event print once."""
    n, sha = number, pr["headRefOid"][:10]
    if pr["state"] != "OPEN":
        word = pr["state"].lower()
        return [(f"{word}:{n}", f"{word} #{n}")], None
    found = []
    cs = checks(pr)
    for name, status, conclusion in cs:
        if status == "done" and conclusion in FAILED:
            found.append((f"red:{n}:{sha}:{name}", f"red #{n} {name} @{sha}"))
    if pr["mergeable"] == "CONFLICTING":
        found.append((f"conflict:{n}:{sha}", f"conflict #{n} @{sha}"))
    notes = [*pr["comments"]["nodes"], *pr["reviews"]["nodes"]]
    for t in pr["reviewThreads"]["nodes"]:
        notes += t["comments"]["nodes"]
    for c in notes:
        author = c.get("author") or {}
        login = (author.get("login") or "ghost").removesuffix("[bot]")
        if login == me:
            continue
        if login in bots:
            found.append((f"note:{c['id']}", f"review #{n} {login} {c['url']}"))
        elif author.get("__typename") != "Bot":
            found.append((f"note:{c['id']}", f"human #{n} {login} {c['url']}"))
    # GitHub reports UNKNOWN until it has computed mergeability, so green waits for MERGEABLE.
    if pr["mergeable"] == "MERGEABLE" and cs and all(s == "done" and c in PASSED for _, s, c in cs):
        found.append((f"green:{n}:{sha}", f"green #{n} @{sha}"))
    held = [name for name, status, _ in cs if status == "running" and hold and re.search(hold, name)]
    return found, (f"hold #{n}: {', '.join(held)}" if held else None)


def main(argv=None):
    p = argparse.ArgumentParser(usage=__doc__.split("Usage: ")[1])
    p.add_argument("--repo", default=".")
    p.add_argument("--state", required=True)
    p.add_argument("--bots", default="")
    p.add_argument("--self", dest="me")
    p.add_argument("--hold", default="")
    p.add_argument("--interval", type=float, default=120)
    p.add_argument("--timeout", type=float, default=86400)
    p.add_argument("prs", nargs="+")
    a = p.parse_args(argv)
    prs = [x.lstrip("#") for x in a.prs]
    bots = {b.strip().removesuffix("[bot]") for b in a.bots.split(",") if b.strip()}
    me = a.me or gh(a.repo, "api", "user", "--jq", ".login").strip()
    owner, name = slug(a.repo).split("/")
    state_file = Path(a.state)
    fresh = not state_file.exists()
    seen = set() if fresh else set(json.loads(state_file.read_text()))
    deadline = time.time() + a.timeout
    while True:
        new, holds = [], []
        for n in list(prs):
            try:
                pr = read_pr(a.repo, owner, name, n)
            except subprocess.CalledProcessError as e:
                print(f"watch_prs: could not read #{n}, retrying next interval: {e.stderr.strip()}",
                      file=sys.stderr)
                continue
            found, held = events(n, pr, bots, me, a.hold)
            if fresh:  # notes written before the first watch are the worker's to read, not events
                seen.update(k for k, _ in found if k.startswith("note:"))
            new += [(k, line) for k, line in found if k not in seen]
            if held:
                holds.append(held)
            if pr["state"] != "OPEN":
                prs.remove(n)
        if fresh:
            fresh = False
            state_file.write_text(json.dumps(sorted(seen)))
        if new:
            seen.update(k for k, _ in new)
            state_file.write_text(json.dumps(sorted(seen)))
            print("\n".join([line for _, line in new] + holds))
            return 0
        if not prs:
            return 0
        if time.time() >= deadline:
            print(f"quiet: {' '.join('#' + n for n in prs)} (nothing new after {int(a.timeout)}s)")
            return 0
        time.sleep(a.interval)


if __name__ == "__main__":
    sys.exit(main())
