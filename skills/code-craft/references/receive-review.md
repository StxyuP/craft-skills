---
name: receive-review
description: "Check review feedback against the code before implementing; push back where it is wrong."
license: MIT
metadata:
  author: stx
---

# Receive review feedback

Feedback is a claim about the code. Verify it the way a reviewer verifies a diff: against the
source, with a probe where the claim is about behavior. Implementing unverified feedback is how a
correct codebase gets worse one polite commit at a time.

## 1. Read all of it before answering any of it

- A list hides dependencies: item 4 can contradict item 2, and a fix for 1 can make 3 untouchable.
- Replying item by item as you read commits you to a plan you have not seen whole.

## 2. Restate each item as a testable claim

Turn "this should use a map here" into: at `src/x.ts:42` the loop is O(n^2) when n grows. If an item
cannot be restated with a coordinate, ask what it refers to before touching anything.

## 3. Verify against the code

| Check | Probe |
|---|---|
| Is the coordinate real? | Open the file and line; confirm the code says what the comment says it says |
| Is it true for this repo? | Search for the callers and the reason the current shape exists (`git log`, the spec, a linked ADR) |
| Would the change break behavior? | Run the affected tests before changing anything; note the baseline |
| Does it fit the stated scope? | Quote the spec line it serves; no line, no work (see `references/smallest-change.md`) |

A claim that survives all four is a fix. A claim that fails one is a conversation, not a commit.

## 4. Unclear beats wrong

If any item is unclear, stop and ask before implementing any of the others. Partial implementation
of a misunderstood list costs more than the question. Name the item you cannot restate and say what
the two readings would each change.

## 5. Push back with evidence, then act

- Quote the coordinate, the probe output, or the spec line that contradicts the suggestion. "I
  disagree" is not evidence; "`parse` already returns `{}` (src/parse.py:41), so the guard is dead"
  is.
- One pushback per claim. If the reviewer insists after seeing the evidence, the decision moves to
  the human who owns the codebase; record who decided.
- When the feedback is right, say what changed and where. No praise of the feedback, no apology for
  the exchange; the diff is the reply.

## 6. Implement in order, test each item alone

1. Blocking and correctness items first, then mechanical, then structural.
2. One item per commit where the items touch different files; a bundled commit hides which fix
   broke the suite.
3. Re-run the affected tests after each item, and the full suite at the end. A regression found at
   item 4 that came from item 1 is only findable if item 1 was verified alone.

## Red flags

| Thought | Reality |
|---|---|
| "They reviewed it, so it is probably right" | Review is a claim. Open the code before repeating it. |
| "I'll implement the clear ones now and ask about the rest later" | The unclear ones may invalidate the clear ones. Ask first. |
| "Pushing back looks defensive" | An unevidenced agreement ships a bug with two signatures on it. |
| "It is only a nit, just do it" | A nit with no spec line is scope. The ladder in `smallest-change.md` decides, not politeness. |
| "Fixed, thanks!" closes the thread | State the change and its coordinate. The next reader needs the map, not the manners. |

## Verification

- Every implemented item was restated as a claim and checked against a coordinate before the edit.
- Every rejected item carries the probe, the spec line, or the documented reason that defeats it.
- Each item's tests were run alone; the final full-suite result is quoted, not summarized.
