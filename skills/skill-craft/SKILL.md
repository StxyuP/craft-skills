---
name: skill-craft
description: "Use when writing a skill: make it load and be used."
license: MIT
metadata:
  author: stx
  version: "0.7.0"
  family: craft-skills
---

# skill-craft

Use when authoring, revising, splitting or auditing a skill: any file that changes what an agent
does in a future session, for any host, any project, any model.

A skill is not documentation. It is a behavior change paid for in context on every turn it loads.
Write only what changes a decision, put it where the decision is made, and delete the rest.

## Operating contract

1. **Write from a failure, not a topic.** A rule earns its place by preventing something that already
   happened: an error, a wrong claim, a repeated question, a correction. No failure behind it, no
   rule. A skill written from a topic is an essay with frontmatter.
2. **Every line competes with the task.** Context spent reading the skill is context not spent on the
   work. A rule that needs a long read to reach is a rule that will be missed while the failure it
   describes happens again.
3. **One home per claim.** A claim written twice drifts, and the copy nobody edits becomes the lie.
   Point at the other file instead of restating it.
4. **A rule carries its trigger, its action, and its check.** "Be careful with approvals" can be
   neither followed nor falsified. "Waiting is not done: an approval-pending result means nothing was
   written, so open the file before saying done" can be both.
5. **Stay portable.** Name a capability, not a tool or a path: "search the codebase", not one
   vendor's command; "the entry file", not one host's directory layout. Values that only make sense
   on one machine belong in frontmatter, never in the body. The body must survive being copied to
   another agent, another project, another model.
6. **Delete before you add.** The first draft is always too long. Cutting is not styling; it is how
   the remaining rules get read.

## The load model

| Question | What decides it |
|---|---|
| Does it load at all? | The frontmatter trigger line, in the words a user would actually say. A topic name is not a trigger. |
| What gets read? | The entry file, top to bottom. Anything below the fold competes with the task that caused the load. |
| Is it followed? | Whether the rule sits where the decision happens, and whether checking it costs one action. |
| Does it stay true? | Whether each claim has exactly one home. |
| Does it improve? | Whether the failure it prevents can be counted in later sessions. |

## Anatomy

Every part earns its place or gets cut.

| Part | What it earns | Failure when missing |
|---|---|---|
| Trigger line | The load decision. The user's words first, then the behavior. | The skill never fires, or fires on everything. |
| When to Use | The boundary: what is in scope, what is explicitly not. | Loaded for adjacent work, diluting the rules that mattered. |
| Operating contract | The four to six rules that apply to every use, in imperative voice. | Rules scattered through the body; nothing to hang them on. |
| Routing table | One row per situation, and the file to read next. | The whole file must be read for every task, so none of it is. |
| Supporting files | The procedure for one phase, loaded on demand. | The entry file grows until the rules drown. |
| Red flags | The rationalizations an agent uses to skip the rule, answered. | The rule is read, agreed with, and bypassed. |
| Verification | What observable result proves the skill worked. | "Done" means the file was written, not that behavior changed. |

## Split before you grow

A working ceiling: the entry file around 200 lines, a supporting file around 260. Past that, the file
is read as prose and its rules stop landing.

Measured case: a skill grew to 800 lines carrying the rule it existed for **twice**, 33 lines apart,
while the defect that rule described was still live. It was loaded three times in one session and the
failure still happened. Splitting it into a 109-line entry file plus nine supporting files, same
content with one home per claim, is what made the rules reachable.

The move is mechanical, and it must not lose content:

1. List the headings with line numbers.
2. Group whole sections into one supporting file per phase, by line range, with a script. Slicing by
   range preserves the words; retyping loses them.
3. Write the entry file by hand: shape, rules that outrank every area, the routing table, verification.
4. Prove no loss: every substantive line of the original must appear in the new files, and the only
   unmatched lines are the ones you meant to delete.
5. Merge duplicates while slicing. That is the moment the drift becomes visible.

## Load one file

| Situation | Read |
|---|---|
| A skill exists but the behavior it describes keeps happening anyway | `references/failure-modes.md` |
| A draft is too long, or a rule reads as advice instead of an instruction | `references/economy.md` |

One file per situation. Loading both at once dilutes the procedure.

## Red flags

| Thought | Reality |
|---|---|
| "This context is important, I'll add a paragraph" | Importance is not a reason to spend lines. A rule that changes a decision is; background is not. |
| "I'll keep the full procedure here so it's all in one place" | One place means one load cost, paid on every unrelated task. Procedures belong in a supporting file. |
| "I already wrote this rule elsewhere, repeating it is safer" | Repetition is how the two copies start disagreeing. Link instead. |
| "The rule is obvious, it needs no example" | Obvious rules are the ones skipped. One coordinate beats three adjectives. |
| "I'll state it as a principle so it generalizes" | A principle with no trigger is a poster. Name the moment the rule fires. |
| "Nobody will read 800 lines" | They will load it, skim it, and act on the first screen. That is the whole failure. |
| "The skill exists, so the behavior changed" | A skill that was never loaded, or never followed, changed nothing. Count the failure it prevents. |
| "Naming the exact tool makes it actionable" | It makes it expire, and unportable. Name the capability; let the host pick the tool. |

## Verification

- The trigger line names the moment in a user's words, and a stranger can tell from it alone whether
  the skill applies.
- Every rule traces to a real failure: an error, a wrong claim, a correction.
- Every claim appears in exactly one file: searching a distinctive phrase returns one hit.
- The entry file is within the ceiling, and every supporting file is reached by exactly one routing row.
- A red-flag row exists for each rule an agent would rather skip.
- No rule names a tool, path, or directory that exists on only one machine; the body reads the same
  in any project, for any agent.
- The skill's own failure is countable: the error it prevents either stops appearing or does not.
