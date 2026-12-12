---
name: code-craft
description: "Ship the smallest correct change, then prove it runs."
license: MIT
metadata:
  author: stx
  version: "0.7.0"
  family: craft-skills
---

# code-craft

Use when writing, reviewing, refactoring, debugging, or red-teaming code.

## Operating contract

1. **Read the source of truth before the derived artifact.** Open `src/**` and the tests that
   exercise them. Never reason from a bundle, build output, generated file, or a docstring that
   claims behavior.
2. **Write the smallest complete change.** `references/smallest-change.md` decides scope: skip,
   reuse, stdlib, installed dependency, one line, minimum code. Complete means every caller,
   fixture, and test the change reaches is updated in the same pass.
3. **Never cut the four load-bearing concerns:** input validation where data crosses a boundary,
   failure handling that cannot lose data, security, accessibility. A "smaller" change that drops one is not smaller.
   A boundary that cannot parse its input returns an error naming the field and the shape it wants;
   substituting a default is the failure the default will hide.
4. **Verify by execution, not by claim.** Run the suite and one end-to-end smoke path. Quote the
   command and its output. If you did not run it, write "not run".
5. **One concern per commit.** A refactor never rides with a feature. Every slice reverts alone.
6. **Report with coordinates.** Every finding names file and line, the observed value, and one or two
   fixes. Three lines per finding, no essays.

## Phase router

| Situation | Read |
|---|---|
| Review a branch, a PR, or "review since X" | `references/review.md` |
| Feedback arrived on your change: verify it, push back where wrong | `references/receive-review.md` |
| Isolate work: worktree, baseline, merge/PR/keep | `references/branch.md` |
| Security review: auth, input, secrets, endpoints, uploads, payments | `references/security.md` |
| Decide how big a change should be | `references/smallest-change.md` |
| Restructure code without changing behavior | `references/refactor.md` |
| A test fails, a bug reproduces, behavior is wrong | `references/debug.md` |
| Verify a web UI or web app for real | `references/browser-qa.md` |
| Implement against a library or API in a version you have not used | `references/source-truth.md` |
| Attack a change, hunt edge cases, red-team a rule or SOP | `references/red-team.md` |
| Write an installer or CI job that must behave on Linux, macOS and Windows | `references/portable-shell.md` |

Load one reference. Loading four at once dilutes the procedure.

## Shared vocabulary

- Evidence: `[verified]` ran it and saw the result · `[hypothesis]` reasoned, untested ·
  `[not found]` looked and it is absent.
- Severity: `BLOCKER` breaks correctness or data · `CONFLICT` two sources disagree · `DRIFT` works
  but diverges from the stated design · `NOTE` worth knowing, not blocking.
- Verdict on a plan or change: `GO` · `ITERATE` (named fixes, then re-review) · `RETHINK` (the
  approach is wrong) · `KILL` (do not build).

## Handoffs

- Repository metrics (LOC, language mix, largest files): a codebase-metrics skill (pygount, cloc) when the host ships one.
- A spike is a throwaway probe to learn something; it is not a deliverable. Keep it labeled, and
  rebuild anything that survives through this contract.
- A multi-file cleanup too large for one pass: split by file, then review each slice here.
- The finishing choice on a branch (merge, PR, keep, discard) is always the user's; this skill verifies and presents, it does not decide.

## Verification

- The command and its real output appear in the report, not a summary of them.
- `git log --oneline` shows one commit per concern; each commit's diff reads alone.
- Every `BLOCKER` and `CONFLICT` carries a `file:line` coordinate.
