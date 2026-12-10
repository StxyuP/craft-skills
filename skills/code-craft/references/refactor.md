---
name: refactor
description: "Restructure code while holding its behavior fixed, with proof."
license: MIT
metadata:
  author: stx
---

# Refactor without changing behavior

Use when restructuring code — rename, extract, inline, split a module, replace a pattern — and the
observable behavior must come out identical on the other side.

## 1. Explain the fence before you move it

Chesterton's fence: the code exists for a reason, so find the reason before you move it.

| Question | Where the answer lives |
|---|---|
| What is this responsible for? | the function body, and the caller that depends on it most |
| Who calls it, and what do they rely on? | `rg -n "\bname\b"` over src, tests, scripts, config |
| Why was it written this way? | `git log -L :name:path`, `git blame -L a,b path` |
| What pins its current behavior? | the tests; read the assertion, not the test name |
| Is the odd shape a workaround? | the commit message, a linked issue, a comment with a ticket id |

A guard clause that looks redundant can be the only thing keeping a null out of a render path.
`git log -S "if (x)"` shows when it arrived and what it fixed. If a row comes back empty, you have
not finished reading, and you do not touch the code yet.

State the reason in one sentence before the first edit. If you cannot, stop.

## 2. Write the behavior contract

Before editing, write down what must not change. That list is what the refactor is measured against.

| Facet | Held identical | Check |
|---|---|---|
| Inputs | accepted types, ranges, defaults, null and empty handling | the existing cases run with no edit |
| Outputs | return shape, field order, formatting, rounding | golden or snapshot diff, before vs after |
| Side effects | writes, emitted events, log lines, call order | run the smoke path twice; diff the artifacts |
| Errors | exception type, message, status code, exit code | assert on the type and the text, not on "it throws" |
| Edge cases | empty, single, boundary, duplicate, out of order | one case per boundary in the test |
| Performance | same complexity class, same order of magnitude | time the hot path before and after |

Two rules follow:

- An assertion you had to edit is a behavior change. Justify it in the commit message or revert the
  edit.
- When you cannot tell whether a facet changes, treat it as changed and leave that piece alone.

## 3. One step, then the suite

Refactor in slices a reviewer can hold in their head.

1. Make one structural change.
2. Run the tests that cover it, then the full suite.
3. Green: commit. Red: `git checkout -- <file>` and rethink. Do not patch forward from a red state.

Check: `git log --oneline base..HEAD` shows one commit per slice, and each commit passes the suite
on its own — verify with `git rebase -i` (mark a slice `edit`) or by checking out each commit in
turn.

Five simplifications batched into one change tell you nothing about which one broke. One at a time
tells you in one run.

## 4. Rule of 500: script the bulk

If the change would touch more than ~500 lines, hand editing is the wrong tool. Write the transform.

| Scale | Tool |
|---|---|
| A rename or call-shape change across many files | `rg -l` piped into `sed -i`, or a `perl -pi -e` one-liner |
| A syntax-aware rewrite (imports, decorators, signatures) | a codemod: `jscodeshift`, `comby`, `ast-grep`, or a Python `ast` script |
| A module split | generate the new files from the pre-move revision; never retype them |

Rules for the transform:

- Generate from `git show <ref>:<path>`, not from the working copy you are mutating, so a failed
  run retries without double-applying.
- Assert completeness before writing: `set(before_names) - set(after_names) == set()`.
- Keep the script in the diff or the PR body, so the next person can re-run it.

Check: re-running the script on the base commit reproduces the same diff. Every hand edit beyond
the script is listed by file with a one-line reason.

## 5. Keep the refactor out of the feature

Two changes in one diff cannot be reviewed or reverted separately.

- One branch, one commit, one PR per concern. `refactor(parser): extract lexer` never carries a bug
  fix.
- When the feature needs the refactor, land the refactor first, then rebase the feature onto it.
- When they are already mixed, `git reset -p` the feature hunks into a second commit before review.

Check: `git show --stat <refactor-commit>` names only files whose behavior is unchanged, and the
feature commit's tests fail without it.

## 6. Split a module without changing it

A module split is code motion: same names, same semantics, different address.

1. Baseline: `git status --porcelain` is empty; record the suite's exact runner line
   (`Ran 214 tests ... OK`) and the line count per file.
2. Pick seams from the call graph, not from line count. Shared leaf first (constants, exception
   types, pure helpers), then feature modules, then the entrypoint that wires them.
3. Generate the new files from the old revision. Keep the old module as a facade that re-exports
   every name anyone imported from it.
4. Rewire in the same slice: imports, exports, factory arguments, plugin registration, and every
   call site. A half-moved tree does not import.

Traps that keep the suite green in your shell and break it in another shard:

| Trap | What happens | Guard |
|---|---|---|
| Missing re-export | `AttributeError: module 'pkg.old' has no attribute 'X'` in a test you did not run | `rg "from pkg.old import"` and re-export each name |
| Patch target moved | `mock.patch("pkg.old.X")` binds a fake where nothing reads it | keep the patched name and its consumer in one module, or resolve the value at call time in a thin wrapper |
| Rebound global | a test sets `mod.REGISTRY = ...`; the moved consumer reads its own namespace | keep the global and the code that reads it together |
| Import cycle | the split needs a lazy import to load | move the shared piece down into a leaf module; a cycle means the partition is wrong |
| Cross-factory wiring | two factories close over each other | pass one shared `wire` object and register reachable names on it |

Check: an AST comparison against the pre-move revision reports no body differences and no missing
or extra top-level names. Then `python -c "import pkg"`, then the full suite, then a real run.

## 7. Measure, then write the number down

A refactor that claims to simplify without a number is a preference.

| Metric | How to take it | Where it goes |
|---|---|---|
| Lines per touched file | `wc -l` before and after | changelog line |
| Complexity | `radon cc` (Python) or `eslint --rule complexity` (JS) | changelog line |
| Test wall time | the runner's own summary, same machine, same suite | changelog line |
| Import or build time | `time python -c "import pkg"` | changelog line when the split touched imports |

Format: `<metric>: <before> → <after> (<file or module>)`. Check: each row has a before and an
after from the same command, and the changelog contains them.

If a number got worse, write that in the same line and state the trade. A refactor that raises
complexity with no named gain gets reverted.

## Red flags

| Thought | Reality |
|---|---|
| "Tests pass, so behavior is preserved" | Tests sample behavior. The uncovered paths are where the refactor breaks. |
| "This looks unused, I'll delete it" | Grep, then `git log`. Reflection, dynamic import, plugin registries, and template strings hide callers. |
| "I'll refactor while I add the feature" | One diff, two risks, and a revert that takes both. Split it. |
| "The file is big, split it by line count" | Split by seam. A 900-line module of 32 handlers is fine; a 300-line module of mixed concerns is not. |
| "I'll hand-edit the 400 renames" | That is the Rule of 500 talking. Write the transform. |
| "The tests need updating, so I'll update them" | A changed assertion is a changed behavior. Justify it or stop. |
| "Fewer lines is simpler" | Comprehension is the metric. A dense one-liner is not a simplification. |
| "While I'm here, this other file…" | A drive-by refactor makes the diff unreviewable and the revert partial. |

## Verification

- The runner line (test count and result) is identical before and after; quote both.
- `git diff base..HEAD --name-only` lists only files named in the plan, and no assertion changed
  without a justification line in the commit message.
- A smoke path run against a `git worktree` at the base commit and against the refactor produces
  byte-identical output.
- The changelog carries `before → after` for lines, complexity, and test time, from the same
  commands.
- For a module split: the AST check reports no body differences and no missing or extra names.
