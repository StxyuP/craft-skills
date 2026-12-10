---
name: branch
description: "Isolate work in a worktree, prove a clean baseline, then finish by merge, PR, or keep."
license: MIT
metadata:
  author: stx
---

# Work on a branch

Isolation first, a known-good floor second, an explicit finishing choice last. Most branch damage
comes from skipping step one or two: work lands on the wrong checkout, or a failure found mid-task
cannot be attributed because the baseline was never run.

## 1. Detect where you already are

```bash
git rev-parse --git-dir --git-common-dir
git rev-parse --show-superproject-working-tree   # a path means submodule, not worktree
```

- `--git-dir` differs from `--git-common-dir` and no superproject path: you are already in a linked
  worktree. Do not create another one.
- Identical dirs: normal checkout. Create the worktree below only when the task warrants isolation —
  more than one concern in flight, a long-running change, or parallel agents.

Use the host's native worktree tool when it offers one; fall back to `git worktree add` otherwise.
With the fallback, create it beside the repo, never inside it.

## 2. Prove the floor before changing anything

Run the project's own install/setup and test command in the new workspace and record the result.
A red baseline is reported to the user before work starts; proceeding on a red floor is their call,
and every later failure then carries the baseline as its alibi. A green baseline is the reference
every later run is diffed against.

## 3. Work in the worktree, verify there

- Changes, test runs, and screenshots happen at the worktree path. Evidence copied from the main
  checkout proves the wrong tree.
- One concern per branch, matching the one-concern-per-commit rule in `SKILL.md`.

## 4. Finish: verify, then present the choice

Verification comes before options: full suite green in the worktree, one end-to-end smoke path
quoted. Only then present exactly three:

1. **Merge locally** into the base branch.
2. **Push and open a PR** against the base branch.
3. **Keep as-is** — branch and worktree stay for later.

Discard is never offered as a default. It exists only when the user asks for it, and then only after
they confirm against the printed list of commits that will be lost.

## 5. Execute the choice in a safe order

- **Merge locally:** merge first, run the suite on the merged result, and only then remove the
  branch and the worktree. A merge that fails or reddens the suite stops here, with both trees
  intact.
- **Push / PR:** push and report the PR URL. The worktree stays; PR feedback is addressed there.
- **Keep:** report the branch name and the worktree path.

Removal uses `git worktree remove` and `git branch -d`, never a recursive delete of the directory by
hand: git must know the tree is gone, or the next `worktree list` lies.

## Red flags

| Thought | Reality |
|---|---|
| "I'm obviously not in a worktree" | Eye-balling fails on harness-created trees and submodules. Run the two commands. |
| "The baseline can wait until the change works" | Then no failure can be attributed. Run it in the fresh tree. |
| "Cleanup first, verify after" | Verify the merged result before removing anything. Removal is the point of no return. |
| "Discarding is just tidier" | Uncommitted or unmerged work has no other copy. Print the commit list; get the word. |
| "I'll just delete the folder" | `git worktree remove` unregisters the tree; `rm -rf` leaves git believing it still exists. |

## Verification

- The detection commands' output is quoted; the tree type (normal, worktree, submodule) is named.
- The baseline result in the fresh workspace is recorded before the first edit.
- The finishing choice was the user's, and the merged result (where merged) was test-verified
  before any removal.
