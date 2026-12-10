---
name: portable-shell
description: "Write install and CI shell that fails the same way on every OS."
license: MIT
metadata:
  author: stx
---

# Portable shell and CI harness

Use when a script replaces files, links directories, or runs the same steps on Linux, macOS, and
Windows CI. Every pitfall below was found by a real red run, not by reading a man page.

## 1. Never delete before you can restore

Replacing a name in two steps — remove the old, then create the new — leaves a window where the
name is gone and nothing can put it back. A failed second step is then data loss with a cheerful
message.

Park the old name beside the destination and rename it back on failure:

```sh
mv "$link" "$link.old" || return 1
if ! mv "$new" "$link"; then mv "$link.old" "$link"; return 1; fi
rm -f "$link.old"
```

Two consequences worth knowing before you write the code:

- With the destination name absent, `mv` is a plain rename on every platform, so `mv -T` (GNU-only)
  is not needed. macOS `mv` has no `-T`; the flag fails there and a fallback silently degrades to
  delete-then-rename.
- A message that says "previous state kept" must be true for every branch that prints it. If a
  directory was already moved to `_backup_*`, that branch has to move it back before reporting.

## 2. `ln -s` into an existing directory creates the link inside it

`ln -s /target /name` where `/name` is a real directory does not fail: it creates
`/name/target`. The following `mv /name /link` then moves the directory onto the skill name — the
wrong thing, installed silently.

```sh
# Refuse a staging name that is not a link; only a link is yours to clear.
if [ -L "$tmp" ]; then rm -f "$tmp"
elif [ -e "$tmp" ]; then return 1
fi
```

The same shape bites a test harness: `ln -s a b` when `b` is already a link to a directory puts the
new link inside the old target, and `mkdir -p` on a link creates nothing at all. Clear the name
first when the test is about replacing it.

## 3. `grep -q` in a pipeline breaks `pipefail`

`set -o pipefail` plus `producer | grep -q pattern` fails whenever grep exits on its first match:
the producer takes SIGPIPE, and the pipeline reports the producer's death as its own result. It
looks like "the archive is missing a file" when the archive is complete.

```sh
producer > out.txt          # list once
grep -qx "$expected" out.txt
```

Any early-exiting consumer has this problem — `head`, `grep -q`, `awk 'exit'`.

## 4. Resolve paths before comparing them

| Trap | Symptom | Fix |
|---|---|---|
| macOS `mktemp -d` returns `/var/...`, `pwd -P` returns `/private/var/...` | every path equality fails on macOS only | resolve the temp dir once: `dir="$(cd "$(mktemp -d)" && pwd -P)"` |
| BSD `readlink` has no `-f` | `readlink -f` returns empty, comparisons fail silently | `resolve() { (cd "$1" 2>/dev/null && pwd -P) \|\| true; }` |
| `$PWD` keeps a symlinked prefix | a repo path never equals a resolved one | compare resolved against resolved |

## 5. Prove the failure path, not only the happy path

A green install proves nothing about rollback. Inject the failure:

- Block link creation with a leftover file at the staging name.
- Block the swap with a `mv` shim earlier on `PATH` that exits non-zero for one argument shape.
- Delete the previous target, then uninstall, and assert the link is still there.

Then assert the state, not the message: the file is at its original name, the name is a link, the
link resolves where it did before.

## 6. Windows specifics

- A junction cannot point at a missing target, so "restore the dangling link" is impossible there.
  Say that in the output instead of printing a restore that did not happen.
- `[System.IO.Directory]::Delete($path, $false)` deletes a junction without touching its target;
  `Remove-Item -Recurse` on a junction deletes the target's contents.
- `[System.IO.Directory]::Move` renames a junction; `Move-Item` follows it.
- `Set-Content -Encoding UTF8` in Windows PowerShell 5.1 writes a BOM. Write UTF-8 without a BOM
  through `[System.IO.File]::WriteAllLines` when another tool reads the file.
- Python `subprocess` may be denied the `git` on `PATH` (WinError 5) even when the shell runs it
  fine. Prefer an environment variable the CI already sets over spawning git.

## 7. Put the version check where the release happens

Comparing a version file with a package manifest does not catch a tag cut from the wrong commit.
Read the tag from the CI environment (`GITHUB_REF=refs/tags/v1.2.3`) and fail when it disagrees with
the version file. Also make the workflow trigger on tags — a tag rule that only runs on branch
pushes never fires.

## Verification

- The failure injection makes the install fail, and the state assertion after it passes.
- The same job runs on Linux, macOS, and Windows, and each one asserts something only it can prove
  (macOS: no GNU flags; Windows: junction semantics).
- No `grep -q`/`head` consumer sits downstream of a producer under `pipefail`.
- The tag-triggered run exists in CI history and is green.
