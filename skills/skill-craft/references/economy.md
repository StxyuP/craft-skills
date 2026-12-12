---
name: economy
description: "Cut a skill's lines without losing a rule: six passes, in order, with what to keep."
license: MIT
metadata:
  author: stx
---

# Cut lines without losing rules

The first draft is always too long. These passes remove lines while keeping every rule that changes
a decision. Run them in order; each one makes the next easier.

## Pass 1: delete praise and narration

Remove importance claims, filler connectives, and any sentence describing what the document is doing.
The heading already said that. None of it carries a decision, and all of it is what a reader skims
first.

## Pass 2: merge duplicates

Search for the rule you are most proud of. It is usually written twice. Keep the version with the
coordinate or the example, delete the other, and leave a pointer if the second location needs it.

Two copies of a claim is the most expensive defect in a skill: it costs lines twice and it will
disagree with itself within a month.

## Pass 3: move procedure out

Anything that is a sequence for one phase, such as a migration, a review, or a diagnosis, goes to its
own file. The entry file keeps the routing row and the rules that apply to every phase.

Test: if the section only matters when the task is of one kind, it is a supporting file.

## Pass 4: turn prose into a table

Three or more parallel cases become a table: situation, what to do, what goes wrong. A table is read
in one glance; the same content as paragraphs is read as a wall.

Keep prose for the one argument that needs reasoning. Tables for enumeration.

## Pass 5: replace adjectives with coordinates

"Handle errors carefully" becomes "a boundary that cannot parse its input returns an error naming the
field". "The log is unreliable" becomes "failure rows carry no reason, so the log cannot tell you why
a call failed, and counting them proves it".

A coordinate, whether a location, a measured count, or a named value, is shorter than an adjective
and cannot be argued with.

## Pass 6: delete the rule the machine already enforces

If a linter, a test, or a type system refuses the mistake, the skill does not need to warn about it.
Duplicating an enforced rule spends lines to create a second source that can go stale.

Keep the rule only when the check is expensive, absent, or easy to bypass.

## What to keep even when cutting

- **The trigger.** Cutting the "when" to save a line produces a rule nobody applies.
- **The check.** Cutting verification is how a skill becomes aspirational.
- **One example per rule that can be misread.** The example is usually the line that makes the rule
  stick; cut the second and third example instead.
- **The failure that caused the rule.** One clause, with its coordinate. It makes the rule credible
  and lets a future reader decide whether it is still true.

## When to stop

Stop when every remaining line changes a decision, and the file survives being skimmed: the first
screen names the action, the tables carry the enumeration, and the supporting files hold the
procedure.

## Verification

- Each pass was applied or explicitly skipped with a reason.
- No rule lost its trigger, its check, or its one example.
- The cut file survives a first-screen read: the action for a real task is visible without scrolling.
- Remaining lines each change a decision; a line that changes none is listed for deletion next pass.
