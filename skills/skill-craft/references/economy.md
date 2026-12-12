---
name: economy
description: "Cut a skill's lines without losing a rule: six passes, in order, with what to keep."
license: MIT
metadata:
  author: stx
---

# Cut lines without losing rules

Six passes, in order; each one makes the next easier. The target of every pass is a line that
changes no decision.

## Pass 1: delete praise and narration

Remove importance claims, filler connectives, and any sentence describing what the document is doing.
The heading already said that. None of it carries a decision, and all of it is what a reader skims
first.

## Pass 2: merge duplicates

Search for the rule you are most proud of; it is usually written twice. Keep the version with the
coordinate or the example, delete the other, and leave a pointer where the second location needs it.
The mechanism that makes this the most expensive defect is in `failure-modes.md`, mode 3.

## Pass 3: move procedure out

A sequence that only matters for one kind of task becomes a supporting file; the entry file keeps the
routing row and the rules that outrank every phase. Test: if the section only matters when the task
is of one kind, it is a supporting file.

When the file is over the ceiling, this pass is also the split, and it must not lose content:

1. List the headings with line numbers.
2. Group whole sections into one supporting file per phase, by line range, with a script. Slicing by
   range preserves the words; retyping loses them.
3. Write the entry file by hand: shape, rules that outrank every area, the routing table, verification.
4. Prove no loss: every substantive line of the original must appear in the new files, and the only
   unmatched lines are the ones you meant to delete.
5. Merge duplicates while slicing. That is the moment the drift becomes visible.

## Pass 4: turn prose into a table

Three or more parallel cases become a table: situation, what to do, what goes wrong. A table is read
in one glance; the same content as paragraphs is read as a wall. Keep prose for the one argument that
needs reasoning, and tables for enumeration.

## Pass 5: replace adjectives with coordinates

"Handle errors carefully" becomes "a boundary that cannot parse its input returns an error naming the
field". "The log is unreliable" becomes "failure rows carry no reason, so the log cannot tell you why
a call failed, and counting them proves it".

A coordinate, whether a location, a measured count, or a named value, is shorter than an adjective
and cannot be argued with.

## Pass 6: delete the rule the machine already enforces

If a linter, a test, or a type system refuses the mistake, the skill does not need to warn about it.
Duplicating an enforced rule spends lines to create a second source that can go stale. Keep the rule
only when the check is expensive, absent, or easy to bypass.

## When to stop

Stop when every remaining line changes a decision, and the file survives being skimmed: the first
screen names the action, the tables carry the enumeration, and the supporting files hold the
procedure.

## Verification

- Each pass was applied, or explicitly skipped with a reason named.
- Every rule still carries its trigger, its one example, and its check: cutting may shorten those
  three, never remove them.
- Any remaining line that changes no decision is listed for deletion in the next pass.
- A split proves no loss by line accounting: the unmatched lines are only the ones meant to go.
