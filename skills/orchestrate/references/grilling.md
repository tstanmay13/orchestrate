# Grilling: settle the plan's decisions in one go

Run this at intake, after deepen has gathered the facts and before you brief any unit that depends on an open decision. Skip it when no decision is open, and say so in `plan.md`.

Load the `grilling` skill when it is installed (`mattpocock-skills:grilling`; `/grill-me` is the human's own command and you can't call it). Use its design tree, its recommended answer per question, and its rule that facts are yours to find and decisions are the human's. Without the skill, do the same from this page. Three things differ here, because the human answers from their pad and not in your terminal:

1. **One list, not rounds.** Walk the whole tree yourself first. Where a question depends on another's answer, put it under that question as a follow-up for each answer ("If delete: …", "If expire: …"), with its own recommendation, instead of holding it for a later round.
2. **One For you item for the whole list.** Never one item per question.
3. **No live interview.** Post the list, then go on with research and units that no open question touches.

## The list

Write it to `reports/questions-<n>.md`:

```markdown
# Planning questions for <run> (<count>)

## Q1 <the question, answerable by someone who hasn't read the run>
<One to three sentences: why it matters, and what each option leads to for the people who use the product.>
→ <your recommendation and its reason>

- **Q1a, if <answer>:** <follow-up question>
  → <recommendation>
- **Q1b, if <other answer>:** <follow-up question>
  → <recommendation>
```

- Word each question so "yes" accepts your recommendation.
- Order by what it changes: the questions that would reshape the plan come first.
- Ask only what is the human's to decide: product or architecture choices, scope cuts, contested test seams, anything irreversible beyond the standing permissions. Look up everything else, and check each premise in every consumer of that fact, not the first one found. Name any premise you could not check.
- No filler. If the answer would not change the plan, drop the question.

Then add one For you line and its write-up, in the same edit:

```
- Answer the <count> planning questions for <what the run is for>? — I'd say yes to all [G<n>]

### G<n>  Answer the <count> planning questions for <what the run is for>?
Full list: reports/questions-<n>.md
<Background in two or three sentences, then one line per question with its recommendation.>
```

In a run without a `**Rex session:**` line, print the list in one message instead.

## The answers

- "Yes to all" accepts every recommendation, the follow-ups on the chosen branches included. "Yes to all, except Q3: …" accepts the rest.
- Without "yes to all", a question the human didn't mention is still open. Never record a recommendation as their answer.
- Record each answer in `plan.md` with its date, then remove the For you line and its write-up.
- Post a second list (`G2`) only for questions still open and ones an answer raised that you could not have foreseen. It is again one item.
- Done when no unit you are about to build depends on an open decision. The human's answers are the go-ahead; don't ask them to confirm again.
