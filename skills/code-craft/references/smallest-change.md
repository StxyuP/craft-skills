---
name: smallest-change
description: "Set the scope of a change, then stop at the smallest complete version."
license: MIT
metadata:
  author: stx
---

# Smallest complete change

Use when deciding how much to build before writing code: a feature request, a bug fix, a script, or
a review comment that says the diff is too large.

## 1. Scope is reach, not ambition

Write the inventory before the first edit. Scope is every place the change must land, plus every
user it can hurt. A change that misses one caller is not small; it is broken and short.

| Surface | How to find it |
|---|---|
| Callers | `rg -n "\bname\("` across src and tests; open each hit |
| Tests that pin the behavior | `rg -n "name" tests/`; read the assertion, not the test name |
| Fixtures, seeds, snapshots | `rg -n "<field or shape>" fixtures/ tests/` |
| Config, env vars, defaults | `rg -n "<KEY>" . -g '!node_modules'` |
| Exports and public types | the package entry file; `rg -n "export .*name"` |
| Stored data and migrations | schema files and the migration directory; any persisted shape the change renames |
| Docs that promise behavior | README, API docs, docstrings a user reads |

Then answer two questions, one line each, in the plan or the PR body:

- What can this destroy or expose? Name the rows, files, tokens, or published contract at risk.
- Which caller stops working if I am wrong? Name the file or the client.

Both answers carry a coordinate. "Nothing" is allowed only after the inventory above comes back
empty.

## 2. The ladder

Take the first rung that fully solves the task. Do not climb past a rung that works.

| # | Rung | Take it when | Check that proves the rung fits |
|---|---|---|---|
| 1 | Skip | Nobody asked for it, or the need is met without code | the request names the outcome; your note names what you dropped, in one line |
| 2 | Reuse what is here | A helper, component, service, or pattern already does this | `rg` finds it; the diff imports it instead of re-implementing it |
| 3 | Stdlib or platform feature | The language or platform ships it | the import line names no third-party package; a house component still beats a native widget |
| 4 | Installed dependency | It is already in the manifest and lockfile | `git diff` on the manifest is empty |
| 5 | One line a reader gets | The whole change fits in one statement that needs no comment | a reviewer can say what it does without opening the definition |
| 6 | Minimum working code | Rungs 1–5 are exhausted | delete any line and a test fails or a caller breaks |

Rung 1 is a decision, not a dodge: name what you skipped and why, in one line, so the user can
overrule it. Rung 6 is the fallback. Most tasks stop at 2 or 3, and stopping there is the point.

## 3. Lazy about the solution, never about the change

The ladder governs what you build. It does not govern what you finish.

- Every caller the inventory named is updated in the same pass. Check: each grep hit appears in
  `git diff --name-only`, or a test proves it still resolves.
- Every fixture and snapshot the change invalidates is regenerated, not deleted. Check: the suite
  passes with no new skip and no new `xfail`.
- Every name that moved is re-exported from its old home. Check: `python -c "from pkg import X"`
  (or the language equivalent) still exits 0.
- Deletion beats addition. A diff that removes a wrapper and calls the target directly is smaller
  than one that adds a parameter to keep the wrapper alive.

A half-finished small change costs more than a finished large one: the next person pays for the
caller you did not open.

## 4. The never-cut list

These are not scope. They are the price of shipping at all.

| Concern | What "kept" looks like | Check |
|---|---|---|
| Validation at trust boundaries | every value arriving from a user, network, file, or another process is parsed and range-checked where it enters | the handler rejects a bad payload in a test or a `curl` |
| Error handling that prevents data loss | a failed write leaves the previous value intact; a partial batch rolls back or resumes | kill the process mid-write; the store still opens |
| Security | authz enforced server-side; parameters bound, not interpolated; secrets out of logs | the unauthorized request returns 401 or 403, not data |
| Accessibility | label, role, focus order, and a keyboard path for every new control | tab through the flow; each control is reachable and named |
| What the user asked for | the stated outcome, not a proxy for it | the acceptance sentence in the request is true of the build |

A smaller version that drops one row is a different, worse task. Say so and stop, or keep the row.

## 5. Test rule

New non-trivial logic leaves one check behind. Everything else leaves none.

| The change | What it leaves |
|---|---|
| A branch, a loop, a parser, money arithmetic, a security decision | one test that fails when the logic is wrong |
| A new script or CLI | an assert-based self-check the script can run, such as `--self-check` exiting 0 |
| A rename, a copy edit, a config value, a one-line call swap | nothing |

Check: revert the new logic and run the test. It must go red. A test that stays green with the logic
removed asserts nothing. For a script, run the self-check on a known input and paste the exit code.

## 6. Mark the shortcuts

A deliberate limit gets a comment on the line that carries it:

```python
# shortcut: single writer, add a lock when a second process writes
```

Shape: `shortcut: <the limit>, <the condition that ends it>`. The second half is a trigger someone
can observe in production, not a wish. Check: `rg -n "shortcut:"` lists every deferred limit with
its upgrade condition. A hit without a trigger is a TODO wearing a costume; rewrite it or remove the
shortcut.

## 7. Levels

| Level | Behavior | When it applies |
|---|---|---|
| lite | Deliver the request as stated; name the cheaper option in one sentence and let the user decide. | the user wants the decision, not the argument |
| full | Sections 1–6. Default. | no level was named |
| ultra | Push back before building: name each part of the request the need does not justify, and propose cutting it. | the request is vague or visibly oversized |

The level changes how much you argue, not how much you verify. The Verification block is identical
at all three.

## 8. Spikes

A throwaway probe is allowed when the unknown is real: an API shape, a library's behavior, a
performance guess.

- Label it: a `spike/` directory, a `spike_` filename prefix, or a `SPIKE:` header comment.
- Keep it out of the deliverable: scratch directory, or a branch that never merges.
- Rebuild anything that survives through this contract. The spike proved the unknown, not the
  design.

Check: the branch diff against the base contains no `spike` path, and `git status` is clean of it
when the task closes.

## Red flags

| Thought | Reality |
|---|---|
| "Add the option now, someone may need it" | An unused option is a branch with no test. Ship the default; add the option when a caller asks. |
| "While I'm in here, this other thing…" | That is a second task riding in the first task's diff. Name it, finish the first, then decide. |
| "An abstraction keeps this clean" | One use is not a pattern. Wait for the second real use; by then the shape is known. |
| "This package saves me three lines" | Three lines cost an install, an audit trail, an upgrade path, and a supply-chain surface. |
| "It fits on one line" | A line that needs decoding is longer than the five it replaces. |
| "Tests can catch up later" | The caller you did not open is the bug you ship. |
| "The UI already validates it" | The UI is a hint. The server is the boundary. |
| "Smaller means fewer files touched" | Smaller means fewer new concepts. A rename across 20 files is one concept. |

## Verification

- `git diff --stat` lists only files that appear in the section 1 inventory.
- Every caller found by the `rg` sweep is in the diff or covered by a test that still passes.
- The suite passes, and the new test fails when the new logic is reverted.
- `rg -n "shortcut:"` shows each deferred limit with an observable upgrade trigger.
- No `spike` path remains in `git status` or in the branch diff.
