# orchestrate

A skill for Claude Code and Codex that runs a big job across several agent sessions. One session, the lead, plans the job and briefs a worker for each part. A separate verifier checks each finished part from the original goal. You make the decisions and merge.

## Install

In a shell, for Claude Code:

```sh
claude plugin marketplace add tstanmay13/claude-skills
claude plugin install orchestrate@tstanmay13-skills
```

For Codex:

```sh
codex plugin marketplace add tstanmay13/claude-skills
codex plugin add orchestrate@tstanmay13-skills
```

Restart the agent after installing or updating. In Codex, write `$orchestrate` where this page says `/orchestrate`.

## Use

```
/orchestrate fix the follow-ups in TICKET-123, split into PRs
/orchestrate mini add an export button to the reports page
/orchestrate resume 2026-10-04-ticket-123
```

`mini` runs the same workflow in one session, with subagents as workers. Use it for one to three small units.

## What a run looks like

1. **Questions first.** The lead reads the code and the ticket, then asks every open decision as one list, each with its recommendation. You answer once: "yes to all, except Q3: keep the old name".
2. **Plan and briefs.** It splits the job into units, usually one PR each. Every unit gets a brief with the goal, its own worktree and branch, and acceptance criteria a command can check.
3. **Build.** Workers run in parallel. Units that change behaviour start with a failing test, and the verifier proves each new test fails on the old code.
4. **Verify.** A separate verifier reads the goal and the final diff before it sees the worker's report, then checks the report's claims. Findings go back to the worker who owns the unit.
5. **Merge.** When the checked commit is the PR's latest and CI is green, the lead sends you a short merge brief. You merge.

## Where things live

Each run has a folder, `~/.config/agent-orchestrate/runs/<run>/` (or under `ORCHESTRATE_HOME`), outside every worktree. Every session can read it, and it survives compaction.

| File | Holds |
| --- | --- |
| `plan.md` | The goal, the units and the decisions made |
| `state.md` | Where every unit stands, and what the lead needs from you |
| `briefs/`, `reports/`, `verifications/` | What each worker was asked, what it says it did, and what the verifier found |
| `lessons.md` | What went wrong, so the next run avoids it |

**Seeing many runs at once.** `state.md` has a fixed format, so a script can read it. [rex-config](https://github.com/tstanmay13/rex-config) does that in the Rex terminal: it builds one pad from every run's `state.md` and from GitHub, showing only what needs you. orchestrate works without it.

**Your project's rules** go in a profile, `~/.config/agent-orchestrate/profiles/<name>.md`: what workers may do without asking, what always needs you, and what "ready" means. Keep it private if it names internal systems. Without one, the lead asks you a few questions first. Start from the [profile template](skills/orchestrate/references/profile-template.md).

## Also included: /deepen

`/deepen` turns a request into its deeper version before doing it: what an expert would add, the best sources, and the evidence that the result is right. `/orchestrate` runs it while planning, except for small jobs.

```
/deepen suggest how we should rate limit the public API
/deepen --rewrite-only write the migration plan
```

## Requirements and limits

It needs a local Claude Code or Codex with subagents or a CLI that can start sessions. Plain chat can help plan but can't run workers. Runs and profiles under the older `~/.claude/orchestrate` still work.

## Developing

Change the skill here, never in an installed plugin's cache. `evals/` holds the cases that check its rules, and [CHANGELOG.md](CHANGELOG.md) lists each release. `plugin.json`, `.claude-plugin/plugin.json` and `.codex-plugin/plugin.json` share one version. Releases follow the [catalog guide](https://github.com/tstanmay13/claude-skills/blob/main/PUBLISHING.md).

## License

MIT
