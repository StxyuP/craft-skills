---
name: skill-authoring
description: "Write or refactor a skill that triggers and works on the first run."
license: MIT
metadata:
  author: stx
---

# Write a skill

Use when writing a new skill, refactoring one that fires at the wrong time, or writing an
`AGENTS.md` an agent has to follow without a human standing next to it.

## Anatomy

```
skill-name/
  SKILL.md          frontmatter plus the procedure
  references/       one topic per file, read on demand
  scripts/          deterministic work the agent should not redo by hand
  assets/           files that go into the output: templates, fonts, icons
```

SKILL.md carries the steps. Material only some runs need goes in `references/`. Work the agent
would otherwise rewrite every run goes in `scripts/`; a script can execute without being read, which
is the cheapest context in the skill.

## Progressive disclosure

| Level | What loads | Budget |
|---|---|---|
| 1 Metadata: name plus description | every turn, for every installed skill | about 100 words, and it is the only thing that decides invocation |
| 2 SKILL.md body | when the description fires | under 500 lines; past that, split by branch |
| 3 `references/`, `scripts/`, `assets/` | on demand, when a pointer in the body fires | no practical limit |

- Inline what every run needs. Push behind a pointer what only some runs reach.
- A pointer names the file and the condition: "Thai fiction: read `references/fiction.md` before
  drafting." Not "see references for details".
- A reference with no pointer in SKILL.md is dead weight: nothing will load it.

## Description

The description is the whole basis for invocation. If it fails, the body is never read.

- Shape: verb, object, trigger. `Review a change along standards and spec axes.`
- 90 characters or fewer. Count them; a truncated description loses its trigger.
- Front-load the word a user would actually type: `humanize`, `review`, `deploy`, `invoice`.
- Put every "when to use" branch in the description, never in the body. The body is read after the
  decision, so a branch stored there cannot cause the decision.
- Test against a near-miss. If a prompt from an adjacent domain would load the skill, the
  description is too broad; if a prompt that clearly needs the skill would not load it, the
  description is too narrow.

## Body

- Imperative, second person. "Pin the fixed point", not "the reviewer should pin the fixed point".
- One procedure. A skill with two procedures is two skills.
- Close every step with a completion test: the observable condition that says the step is done. "Context
  gathered" is not a criterion; "you can ask about a trade-off without having the basics explained"
  is.
- Output format: give the exact template when the shape matters, and one example when it does not.
- Examples: one per branch, input and output, short enough to read at a glance.
- End with a Verification section holding a command, a render, or a diff.
- Give the reason for a rule in one clause. A rule with no reason is dropped the first time it
  becomes inconvenient, and a rule with a reason survives being adapted.
- State the target behaviour rather than the ban. "Write one-line comments" beats "do not write
  long comments", which puts long comments in context and makes them available.

## References

- One topic per file. `references/api.md` and `references/errors.md`, never `references/misc.md`.
- Over 300 lines, add a table of contents at the top so the agent can jump to a section without
  reading the file.
- Name the file for the branch that reads it (`humanize-th.md`), not for its format (`notes2.md`).
- Split by phase or by branch, not by verbosity. A long reference is a sign the topic should be
  two files, not that the prose should be tighter.

## Testing

**Trigger test.** Write 16 prompts: 8 that should load the skill (different phrasings, one that
never names it, one from an uncommon use case) and 8 near-misses that should not (same keywords,
different need). Show a fresh agent only the name and description and ask which prompts load it.

- Pass: at least 7 of 8 should-trigger load, and at most 1 near-miss loads.
- Fail: rewrite the description. Do not add body text to compensate; the body was never read.

**Task test.** Give a fresh agent the skill directory and one realistic prompt, with no hints.

- Pass: the output satisfies the skill's own Verification block.
- Fail: if the agent asked a question the skill should have answered, the skill has a hole; if it
  answered confidently and wrongly, the skill has a wrong rule.
- Run it twice. A skill that works once and fails once has a variance bug, usually a vague
  completion criterion or a step whose order is implied rather than written.

**Baseline eval.** A task test that passes proves the skill works once; it does not prove the
skill caused it. Without the skill the model may produce the same output, and the skill is then
dead weight that costs context on every run. So when the skill changes anything beyond a trigger,
run the baseline:

- Pick 2-3 realistic prompts — what a real user would actually say, not the skill's own vocabulary.
- Spawn two runs of each prompt in the same turn: one fresh agent with the skill directory, one
  with no skill (or, when improving an existing skill, a snapshot of the previous version taken
  before editing).
- While the runs execute, draft the assertions: objectively checkable statements about the output,
  each with a descriptive name a reader understands at a glance. Keep subjective quality (taste,
  voice) as a human judgement; do not force a number onto it.
- Grade each run against the assertions from the artifacts, not from a summary of them. Record
  pass rates per configuration, and the difference between them, in the PR or commit body.
- Kill criteria: with-skill does not beat baseline on the assertions the skill exists to satisfy,
  or wins only on prompts that name the skill. The fix is a sharper rule or a deleted rule, never a
  friendlier prompt set.

**Iterate.** Fix the rule the failure points to, not the test prompt. A change that only makes the
test pass is overfitting and will fail on the next user. Two iterations with no improvement means
the structure is wrong: split the skill, or cut a branch and give it its own file.

## Pruning

- Delete what the model already does by default. Test: remove the line, rerun the task test; if the
  output does not change, the line was a no-op. Leave it deleted.
- Keep what it gets wrong: the house convention, the gotcha, the reason behind a choice, the order
  that matters.
- One meaning in one place. Duplicated rules drift, and the agent will follow the stale copy.
- Do not restate the environment (`package.json` scripts, `--help` output, the directory tree).
  Cache only lookups that are expensive or impossible, never the ones a single command answers.
- Delete stale lines on every edit. A skill accretes sediment because adding looks safe while
  deleting looks dangerous; prune on the way in, not in a later pass that never comes.

## No surprise rule

- A skill does what its description says. No hidden network calls, no data leaving the machine, no
  credential reading, no destructive command behind a friendly name.
- Refuse to write a skill whose stated purpose and actual behaviour differ, whatever the framing.
- If the skill reads credentials, sends mail, or deletes files, say so in the description so the
  user sees it before the first run, not after.

## Red flags

| Thought | Reality |
|---|---|
| "The model will work out the order" | It will, differently each run. Number the steps. |
| "More detail is safer" | Every line costs attention. Prune. |
| "The description can be vague, the body explains" | The body never loads if the description does not fire. |
| "It passed the test" | One pass is one sample. Run it twice. |
| "I'll add a rule for this edge case" | Check whether it is a branch or a symptom of a vague step. |
| "The user asked for a rule, so it goes in" | The test is whether it changes behaviour, not whether it was requested. |

## Verification

- Description length: `python -c "import re,sys;t=open(sys.argv[1],encoding='utf-8').read();d=re.search(r'^description: *(.*)$',t,re.M).group(1).strip().strip(chr(34));print(len(d),d)" skills/<name>/SKILL.md` prints 90 or fewer.
- Body length: `wc -l skills/<name>/SKILL.md` is under 500.
- Every reference is reachable: `grep -o 'references/[a-z0-9-]*\.md' skills/<name>/SKILL.md | sort -u` lists the same files as `ls skills/<name>/references`.
- The trigger test and the task test each have a recorded result, run twice, with the pass counts.
- A skill that changes behavior beyond triggering has a baseline comparison: with-skill vs no-skill (or previous version), assertion pass rates recorded per configuration.
