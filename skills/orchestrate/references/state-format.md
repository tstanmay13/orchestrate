# state.md format

The human's tools (the pad, the board, alerts) parse `state.md`, so keep this shape exactly. `scripts/lint_state.py` checks it; run it after every edit.

```
# State

## For you
- <verb> <target> — <what it unblocks> [<unit>]          only actions the human can take right now

## Asked by you
- <what the human asked for> — <where it stands, a few words> [<who is doing it>]   each request from the human until its result is under For you

## Waiting on others
- #<PR> <what it is> — <who must review>, required [<unit>]   a required review that is not the human's
- <ticket, team or person> <what we need> — <since when, who to chase> [<unit>]   any other blocker that is someone else's

## Decisions
### <tag>  <the question or action>                            one per For you line but a merge
Background, options and what each leads to, recommendation, links.

## Units
| unit | stage | status | PR | branch | implementer | verifier | runner | worktree | tip | verified tip | final-review tip | last checked |

## Workers
| worker | role | session | worktree | units | status |
```

Units: one row per PR, or per deliverable without a PR (a posted comment, say). The unit cell is a short id and a name: `A2 access-write`. No summary rows for a stack or an owner; the board builds stacks from each PR's base branch. `final-review tip` is the SHA the profile's final review ran on, or the verified tip when the profile names none.

Workers: one row per session (implementers, verifiers, runners, other workers). `role` is `implementer`, `verifier`, `runner` or `worker`; `units` lists the unit ids it owns. A session not started yet (waiting for the human to paste its launch line) is a worker row with `needs-you`, not a unit row.

`stage` is the gate a unit is at, one word: `build` (being written), `self-check` (the implementer's own final review, when the profile names one), `ai-review` (the profile's automated review loop), `verify` (verifier first pass or recheck), `run` (runner at its tip), `fix` (findings or red CI being fixed), `merge` (merge gate met or merge brief sent), `real-run` (merged, "Needs a real run" still open), `done`. When two gates run at once, write the one that finishes last. Change the stage whenever you change the status.

Each `status` cell, in both tables, is one word, a colon, and a note of about 60 characters at most:
- `needs-you`: blocked on the human; the note is the ask.
- `ready`: every gate on our side has passed (the merge gate in SKILL.md, Verify), so only a person's approval and the human's merge are left. The note says which: `ready: needs approval`, `ready: approved, merge`.
- `in-review`: sent for a required review by someone other than the human, not approved yet. The note names who: `in-review: Platform team`.
- `working`: owners are on it, including red CI.
- `waiting`: blocked on another unit or an outside PR, named in the note: `waiting: after W4 #17268`.
- `paused`, `merged` or `dropped`.

Longer context goes in `plan.md` or the reports. Set `needs-you` before you send the message that asks, and change it back once the human answers.

**Punting.** When the human tells you to punt (or park) the run, add a line under the `**Rex session:**` line: `**Punted:** <what it waits on; when to unpunt>`. The human's tools then stop raising the run, even with items under For you, until the line goes. Remove the line when the human says to unpunt, or when the condition they gave is met (for example, a watch sees the reply they were waiting for), and tell them in one line. The human can also unpunt from their tools, which removes the line: on resume, a missing line means the run is no longer punted. Punting does not stop your work or watches; `paused` in a unit's status is separate. Never write a `## Paused` or `## Punted` section in `state.md`; use the `**Punted:**` line for the run and `paused` in a unit's status cell for a unit.

**For you is the source of truth.** Every decision or action for the human goes into `## For you` (one line per item, verb first, PR as `#N`, a decision phrased as the question with the lead's recommendation after " — I'd ") BEFORE the lead mentions it in any message; a message alone never counts.

**Every item has a tag and a write-up.** End every For you line with its own tag (`[D1]`, or the unit id), never shared with another For you line: the pad keys the item by it, so rewording the line keeps its number. The human reads the line on a pad, without the run's context, and the pad shows the matching write-up beside it. So for every item except a `Merge #N` or `Approve and merge #N` line, add `### <tag> <the question or the action>` under `## Decisions` with, in plain sentences:
- **Background**: what the run is doing and why this came up, in two or three sentences, for someone who hasn't read the run.
- **Options**: each choice and what happens if they pick it, including what it costs or blocks.
- **Recommendation**: which you'd pick and why.
- **Links**: full URLs to the PR, ticket, thread or doc it concerns.

Remove the write-up when the decision is answered, in the same edit that removes the For you line. Anything the run is blocked on that someone else must do goes under `## Waiting on others`, never For you: a required review, a ticket another team owns, an access request, an answer from a person. Say who it waits on and since when, and link the ticket or thread. Older runs call this section `## Waiting on review`; rename it when you next edit the file.

**Asked by you.** When the human asks for work (a check, a test, an investigation, a draft), add a line under `## Asked by you` in the same turn you start it, saying where it stands and who is doing it (`[verifier-2]`, `[subagent]`). Keep the status current as it moves (`started`, `waiting for the dev deploy`, `verifier running`). When the result is under For you (or the request needed no result), remove the line in the same edit. The human reads this list to know their requests are actually happening, so never leave a request off it or a finished one on it.

**Write what the pad shows for the human.** Every line under `## For you`, `## Asked by you` and `## Waiting on others` is read on the pad by someone who hasn't read the run. Say what was asked and what came of it, in plain words:
- Name the thing by what it does for people, not by its id: "let people's own API clients open the private docs they can open on the web", not "F1 fix".
- Say the outcome so far and the next step a person would care about: "done and checked; updating it with main, then it's yours to merge". Not the mechanics: no commit SHAs, gate or check names, worker names, pins, rounds or verifier verdicts.
- Unit ids, decision tags and finding ids (`U3`, `D5`, `F1`, `W1c`) go only in the trailing `[tag]`, which the pad hides. PRs stay as `#N`, since the pad links them.
- One line, at most about 20 words before the `[tag]`.

Before: `- F1 fix: clients read privileged docs; knowledge review — #812 open; verifier PASS; merging main forward to clear router pins; then label item for you [lead]`
After: `- Let people's own API clients open the private docs they can open on the web — #812 is done and checked; updating it, then it's yours to merge [lead]`

**Lint after every edit.** After every edit to `state.md`, the lead runs `python3 -I scripts/lint_state.py <path>` and fixes what it reports before continuing.

`## For you` is the human's to-do list and the only thing tools alert on. An item belongs there only when all of these hold:
- Only the human can do it, and can do it now: approve or merge a PR, apply or promote, dispatch a workflow, write a secret, paste a launch line, answer a decision, send a drafted message, fix an environment problem only they can fix (a credential, a login).
- Nothing is in front of it. "Merge #B after #A" is not an item until #A has merged; until then it is a note in the unit's status.
- It is not waiting on someone else. A teammate's review, CI, a verifier or a runner go in the unit's status (`waiting: Miroslav's review`), never here.
- One verb-first line per action: `- Approve and merge #18791 — prod alerts, must land before #18784 [U3]`. No copy of a unit row, no run-wide prose.

Remove an item the moment its action is observed (merged or approved per the merge watcher, the launch line's session appears, the decision is answered), and add whatever just became actionable in the same edit. When nothing is actionable the section is empty, heading kept. A `ready` unit becomes an item only when sending it for approval is the human's next move and nothing above holds it back.

Required review. Some PRs can't merge until a particular person or team approves; the human merges the rest. The profile's Required review section says which. When it names a command that asks the forge's rules (for example `can-merge`), that command decides every PR and you never decide it yourself: a PR the human may merge, bypass included, is theirs, and one whose checks are still running is not theirs yet. Otherwise, when the profile doesn't cover a PR, decide yourself when the unit reaches `ready`, from what the repo shows (CODEOWNERS, the area touched, the profile's rules for similar PRs), record it in the unit's status, and say it in your next report in one line with the reason, so the human can correct it. For a PR that needs one:
1. From the moment you decide, the status is `in-review: <who>` and the PR has one line under `## Waiting on others`, never under For you, ending in `(not requested yet)` until the request goes out. Requesting it is the human's unless the profile lets workers do it.
2. When the request has gone out, drop `(not requested yet)`.
3. When it approves (the merge watcher sees it), remove the line and add `- Merge #N …` under For you. A review that asks for changes sends the unit back to `fix`.

A merge line's tag names the commit the verifier checked: `[U3 @<verified tip, 7+ characters>]`. The human's tools compare it with the PR's head and offer the merge only while they match, and the merge itself is pinned to that commit. When the head moves (a nit fix, merging main), update the tag once the unit is checked again.

A PR the human may merge alone goes straight to `- Merge #N …` (or `Approve and merge`) under For you, with the same `@<verified tip>` in its tag. Keep the `## Waiting on others` and `## Asked by you` headings even when empty.

## Framing a decision

Frame each by who uses the product first: who notices, what they see or can't do under each option, and what happens to them while it waits. Then the production impact: what could break, degrade or cost more and where; whether stored data or anything irreversible is touched; how a failure would show and who gets paged; how it is rolled back and how long that takes. Then the technical detail. Say plainly when an option has no user or production impact.
