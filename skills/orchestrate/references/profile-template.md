# Project profile

A profile lives at `<state-root>/profiles/<name>.md`. Keep it in a private repo and symlink it there if it names people, internal systems or company rules. It overrides the skill's defaults.

If there is no profile, ask the human these four questions. Save their answers in the format below.

1. Which models and effort should the orchestrator, implementers, independent verifier and runner use?
2. What may workers do without asking? Push to their own branch? Open draft PRs? Reply to bot review comments? Update tickets?
3. What must always be asked first? The default is comments: review replies, PR comments, tracker comments and ticket edits, plus merges, sign-off labels and anything public. Opening PRs and writing their bodies is not on this list by default.
4. What does "ready" mean in this repo? Which checks, which review steps, which PR body rules?

```markdown
# <name> profile

## Repo
Path: <main checkout>   Worktrees: <dir>   Base branch: <main>
Repo rules: <pointer to CLAUDE.md/AGENTS.md; list only what agents tend to miss>

## Models
Orchestrator: <model, effort>   Implementers: <model, effort>   Verifier: <model, effort>   Runner: <model, effort>

## Dispatch
<orchestrator (it starts workers itself) or human (it hands the human a launch block per unit)>
<`/orchestrate mini` overrides this for that run only: the human asked for subagents, see references/mini.md>

## Standing permissions (workers may, without asking)
- ...

## Always ask
- ...

## Ready means
- ...

## Review
<The project's own review steps and loops (a self-check, an automated PR review, a final review), when each runs and who runs it. The skill adds only the independent verifier; list nothing here that duplicates it.>

## Required review
<Which PRs need an approval from a particular person or team before they can merge (paths, areas, labels), and who; every other PR the human merges without one. Where it is silent, the orchestrator decides per PR and reports its decision.>

## Tickets
<Tracker, when to comment, status rules, where to file out-of-scope findings>

## Branching and stacks
<Merge forward vs rebase, force-push policy, who owns stack operations. Whether dependent PRs use the `gh-stack` skill, and which of its commands workers may run. `push`, `submit` and `sync` push with `--force-with-lease`, and `rebase` rewrites history.>

## Voice
<Skill or style guide for text the human will post under their own name, if any>

## Reporting to the human
<Style, naming conventions, what counts as worth an interruption>

## Lessons
<Durable corrections promoted from runs, each with its trigger, when it applies and a status, in the format of the skill's references/lessons.md. Note the models they were written against.>
```
