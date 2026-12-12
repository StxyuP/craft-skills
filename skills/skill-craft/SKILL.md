---
name: skill-craft
description: "Use when writing a skill: make it load and be used."
license: MIT
metadata:
  author: stx
  version: 0.7.0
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
   rule. Tell the failure as a mechanism, never as a report: counts, file names and case numbers from
   one project are data, and they expire with that project.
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

## Shape

Each part answers one question, and its absence has one failure. A part that answers nothing is cut.

| Part | The question it answers | Failure when it is wrong or missing |
|---|---|---|
| Trigger line | Does it load at all? The user's words first, then the behavior. | Never fires, or fires on everything. |
| When to Use | Is this task in scope? | Loaded for adjacent work, diluting the rules that mattered. |
| Operating contract | What outranks every phase? | Rules scattered through the body; nothing to hang them on. |
| Routing table | What gets read, and when? One row per situation. | The whole file must be read for every task, so none of it is. |
| Supporting files | Where does a procedure live? | The entry file grows until the rules drown. |
| Red flags | Why would a reader skip a rule? | The rule is read, agreed with, and bypassed. |
| Verification | What observable result proves it worked? | "Done" means the file was written, not that behavior changed. |

What gets read is the entry file, top to bottom: anything below the first screen competes with the
task that caused the load.

## Ceiling

The entry file holds around 200 lines, a supporting file around 260. Past that the file is read as
prose and its rules stop landing. Splitting is a procedure, not a judgment call, and it lives in
`references/economy.md`.

## Load one file

| Situation | Read |
|---|---|
| The skill exists, and the behavior it describes keeps happening anyway | `references/failure-modes.md` |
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
| "It is long, but every line matters" | Length is not importance. They load it, skim the first screen, and act on that. The rest is paid for and not read. |
| "The skill exists, so the behavior changed" | A skill that was never loaded, or never followed, changed nothing. Count the failure it prevents. |
| "Naming the exact tool makes it actionable" | It makes it expire, and unportable. Name the capability; let the host pick the tool. |

## Verification

Each line is a check someone can run, not a restatement of the contract.

- The trigger line alone tells a stranger whether the skill applies to the task in their hands.
- Searching a distinctive phrase from each claim returns exactly one file.
- The first-screen read in `references/failure-modes.md` mode 2 passes: the action for a real task
  is visible without scrolling.
- Every supporting file is reached by exactly one routing row, and every row has a file.
- Each red-flag row answers a rationalization that a real use produced, in the reader's own voice.
- The error the skill prevents either stops appearing in later sessions, or it does not.
