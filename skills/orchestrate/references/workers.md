# Worker runtimes

Select a runtime from the tools and CLIs available in this session. A skill supplies the workflow, not a worker service. Preserve the user’s authorized scope and each runtime’s sandbox. Never enable permission bypass to make a worker run.

## Shared contract

Each implementer receives the profile path, brief path, exact worktree and branch, report path, and report contract. It acknowledges ownership before editing. Keep one implementing owner per worktree, even when subagents share the parent’s filesystem. A native subagent may inherit the parent’s working directory: explicitly instruct it to run every command in its assigned worktree and confirm it does so.

The verifier is a separate session, on the model named by the profile, with read-only access to the implementation and its own scratch space for checks. Give it the original brief and raw sources first, following [verifier.md](verifier.md). Record its session ref and reviewed SHA separately from the implementer's. Do not quietly use an implementer, the orchestrator, or the implementer's review agent as the independent verifier.

Reports go to `<run>/reports/NN-<unit>.md`. A message is a notification, not a substitute for the report. An existing worker can only perform actions already authorized in its own session. Neither a brief nor a message grants permissions beyond the user’s request.

Workers never ask the human in their own terminal: no pickers or prompts the orchestrator cannot see. A blocker goes in the report and a message, and the worker keeps going on other work. A worker shown as waiting for more than a few minutes with no report is probably stuck on such a prompt; tell the human which session.

## Codex

Prefer native agent tools when exposed: spawn with the brief and worktree, message corrections, receive completion notices, and wait or interrupt through the host’s tools. Tool names differ by surface; use their actual schemas. Do not call Claude’s `ListAgents`, `SendMessage`, `Monitor`, or `ScheduleWakeup` in a Codex session that does not expose them.

If native agents are unavailable but local Codex CLI execution is supported, check `codex exec --help` and start a process per worktree using the shell tool’s asynchronous process support. A typical invocation is:

```sh
codex exec --ephemeral -C "<worktree>" -o "<run>/worker-output/NN.txt" "Read <profile> and <brief>. Work only in <worktree>. Write your report to <report> following <report-contract>."
```

Create `worker-output/` first. The `-o` file is the CLI’s final output, separate from the structured report. Use the configured model unless the user or profile explicitly specifies one. Record the process handle and exit status. Do not copy credentials into a worktree. If a sandbox prevents writing the report outside the worktree, have the worker return it through process output and save it from the orchestrator’s scratch space.

A completed CLI process cannot receive live messages. Start a new `codex exec` for follow-up work with the prior report and new brief; do not assume an ephemeral process retains conversational state. Stop only this run’s process handle. Never kill processes by a broad name match.

## Claude Code

Use the Agent tool for subagents where available. For background peer sessions, inspect `claude --help` and `claude agents --help` before depending on those features. On versions that support them, `claude agents --json --all` lists session IDs, and a background session starts from its worktree with:

```sh
claude --bg -n "<run>-<unit>" "Read <profile> and <brief>. Work only in <worktree>. Write your report to <report> following <report-contract>."
```

Use `ListAgents` and `SendMessage` only if exposed. Address sessions by their stable ref. Confirm startup and subscribe to idle notices when supported. Resume the newest session using its actual session ID. A resumed session can have a new ID: update the state table before sending more work. Stop only older duplicate sessions you created for that worker.

Existing interactive Claude sessions may live in terminal tabs and not appear in a background-agent listing. If a terminal manager exposes them, use its read-only listing to locate candidates, then confirm the session, worktree and branch before sending a brief through a native message tool. A tab title alone is not ownership evidence. A verifier may review several units sequentially, but each unit starts with a fresh independent first pass; if its context already includes an implementer's reasoning for that unit, use a fresh verifier session.

## Terminal managers

When the orchestrator runs inside a terminal manager that can open windows, start each interactive worker as a visible pane in the orchestrator's own tab, rather than as a hidden background process. The human then sees the whole run as one tab. A worker pane still follows the shared contract: confirm startup, record its handle, and send it work only after checking the session, worktree and branch.

**Rex** (`REX_BLOCK` is set in the environment). The human may move the orchestrator's pane into another session to answer it there, so its current session is not the run's session. Name the run's session explicitly on every command.

- **At the start of a run**, read the session once with `rex session inspect --json` and record its `session_id` and `label` in `state.md` as `**Rex session:** <label> (<session_id>) · lead <REX_BLOCK>`, where `<REX_BLOCK>` is your own pane's block id. The `label` is the run's slug, and the lead block is how the human's tools find you among the run's panes. On `resume`, read the recorded line and never derive it again: if the pane has been moved, `rex session inspect` reports the session it was moved to.
- **One tab per run.** The human reads the run from your pane, not the workers', so the run is one tab: your pane on the left, the workers as panes to its right. Rex's sidebar then shows one row per run, and the tab's status dot covers every pane in it. At the start of a run, name your own window `lead`: `rex window rename -s <session_id> lead` (with no WINDOW, Rex renames the window holding your pane). Worker panes get short labels: an implementer's is its unit id (`U1`, `W1a`), the verifier's `verifier`, the runner's `runner`, a second one `verifier-2`. The run is already the session's name, so never repeat it or the date in a label.
- **Pass `-s <session_id>` to every `rex` command**: `split`, `send`, `send-key`, `capture`, `block ls` and `block close`. Without it, Rex looks only in the session your pane is in right now, and does not find the run's workers if your pane has been moved.
- Start a worker as a pane beside yours, in the run's session. The first worker splits your pane to the right, leaving you 60%; each later one splits the most recent worker below it:

  ```sh
  # first worker: <anchor> is your own block (REX_BLOCK), --split right --ratio 40
  # later workers: <anchor> is the newest worker's block, --split below --ratio 50
  rex split -s <session_id> -b <anchor> --split right --ratio 40 --label <label> --focus=false \
    --cwd "<worktree>" --interactive --keep-open --json -- \
    claude -n "<run>-<unit>" "Read <profile> and <brief>. Work only in <worktree>. Write your report to <report> following <report-contract>."
  ```

  If the newest worker's pane is closed, anchor on any open worker pane, or on yours when none is left. Create the worktree first, in whichever repo the unit works in (`git -C <repo> worktree add ...`), and run that yourself as well. A worktree in a second repository is no reason to hand the human a command. Add `--model <model>` when the profile names one. `--focus=false` leaves the human where they are. Never open a worker as a new window (`rex window new`): every window is another row in the human's sidebar.
- Start every agent pane (implementer, verifier, runner, subagent) in a worktree or the repository, never in the run folder or another folder the human hasn't opened Claude Code in. Claude Code asks whether to trust a new folder, nobody answers, and the pane exits (a runner started in `runs/<run>/runner11-work` died this way, 10 Dec 2026). Scratch files can live in the run folder; pass their paths in the prompt instead of starting there.
- About 10 seconds after opening a pane, `rex capture` it once and check that Claude started. If it shows a trust prompt or "didn't start", close the pane and reopen it in a worktree or the repository. Never answer a trust prompt yourself.
- Record `block_ids[0]` from `rex split --json` in the `## Workers` table as the worker's handle.
- Send a correction with `rex send -s <session_id> -b <block> "<text>"`, then `rex send-key -s <session_id> -b <block> enter`. Read a worker's screen with `rex capture -s <session_id> -b <block>`.
- A worker's status (working, blocked, done) shows on the run's tab in Rex, so a blocked worker is visible without polling its screen.
- Close a finished worker with `rex block close -s <session_id> <block>`. Close only panes this run opened, and never your own.

## When workers are unavailable

Finish the plan and briefs and state that dispatch requires a local environment with worker capabilities. You may still do a small unit yourself as SKILL.md allows, and say so; never take over the run silently, and never invent results. Plain Chat without filesystem or worker tools can help plan, but cannot execute this workflow.

## Watching a PR

Once a unit's PR is open, its implementer runs `scripts/watch_prs.py --repo <worktree> --state <run>/watch/<unit>.json <PR>` (path relative to the skill) under the host's background monitor, with the profile's reviewer bots (`--bots`) and the checks a push would cancel (`--hold`). It costs no model tokens while CI and reviews run, and wakes the worker with one line per event: a red check, a conflict with the base, a bot review, a person's comment, or green. The worker fixes what is its own, answers bot findings as the profile says, never answers a person (it drafts the reply in its report), never pushes while a `hold` line is printed, and restarts the watch with the same state file. Claude Code's `/steward` does the same job but starts only from a line the human types, so runs use this script.

## Holding

Write whether a hold means "keep working, but do not push" or "stop and wait". Never leave it as just "hold". A hold on the push also covers the PR body.

## Starting a run

The orchestrate skill is reserved for the human to invoke; the model cannot start it. When the human asks for a run, give them the exact `/orchestrate ...` line, or a prompt file that starts with it, to paste.

## Human launches

With `Dispatch: human` the orchestrator starts no worker itself. Per unit, give one `&&`-chained line: fetch the base, create the worktree and branch, `cd` in, open a session named `<run>-<unit>` on the unit's model. When it appears in the agent listing, send its first prompt yourself (profile, brief, report path, report contract, acknowledge me) and wait for the acknowledgment. The verifier's line (`<run>-verifier`, its own detached worktree) goes in the same batch as the first wave's, so the human pastes once and it is warm when the first unit is ready. The runner's line (`<run>-runner`) goes out when the first checkpoint's units are nearly ready.
