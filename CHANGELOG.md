# Changelog

All notable changes to craft-skills. Versions follow semantic versioning: a skill's procedure can
change without notice in a minor version, but a reference file is never removed without a major one.

`VERSION` at the repo root is the single source of truth. Every `SKILL.md` carries the same number
in `metadata.version`, and the gate fails when the two disagree, so a release cannot ship with a
skill claiming a different version than the tag.

## 0.5.0 — 2026-12-10

Deleted 956 lines of machinery that produced nothing a reader of the skills can use. The repo is now
four skill directories, a gate, and the checker that proves a page is not plain.

### Removed

- **`scripts/install.sh` and `scripts/install.ps1`** (561 lines, with the CI job that drove them to
  239 more). They resolved a stale link, parked it, restored a backup, and refused to run under MSYS.
  All of it existed to place four directories where `cp -r skills/* <dir>` places them. The install
  section is now three commands and a note about junctions.
- **`.github/workflows/release.yml`** (70 lines). Tagged releases are `git tag` plus a source archive;
  a pipeline that packages four folders was infrastructure pretending to be a product.
- **`scripts/provenance.py`** (135 lines). It answered one question — how much text overlaps upstream
  — and the answer is recorded in `docs/PROVENANCE.md` with the method in four lines. A measurement
  kept in the repo after its one use is a file that has to keep passing the gate.
- **The `installer` CI job.** `check.yml` went from 239 lines to 39: one matrix, one gate, one
  proof that the two example pages land on opposite verdicts.

### Why

The ratio was wrong. 956 lines of plumbing against 4,535 lines of procedure, and the plumbing was
tested harder than the prose. The gate stays because it caught two real breaks this release; the
installers go because `cp` does not have failure modes worth 800 lines of test.

## 0.4.0 — 2026-12-10

`visual-craft` can now prove a page is not plain, and `code-craft` carries the portable-shell
reference the installer work produced.

### visual-craft

- **"Plain" is a measurement, not an opinion.** `scripts/visual_check.py` reads every declared color
  and font size, converts to OKLCH, and prints `PLAIN` or `RICH` against four floors: three distinct
  30-degree hue bins, peak chroma `>= 0.12`, three type steps above body, and a surface that is not
  pure `#fff` or `#000`. Exit code `1` on `PLAIN`, so CI can refuse a flat page.
- **Two example pages that differ only in temperature.** `docs/examples/plain.html` and `rich.html`
  carry identical copy; the checker separates them, and `docs/examples/compare.html` shows them side
  by side with the numbers. The plain page is what the skill produced when its color section was read
  as advice.
- **The direction phase now demands a palette with a temperature** and a hue spread, checked against
  the tool before any markup exists, so a monochrome plan is caught while it is still a plan.
- **The richness checklist split in two.** Four floors are measured and cannot be self-graded; eight
  remain judgement calls. The old "7 of 10" let a model pass itself.
- **Both examples hold at `390px`** with a real viewport meta and a stacking rule, so the mobile claim
  in the skill is backed by two files that were actually rendered at that width.

### code-craft

- **`references/portable-shell.md`**: six traps that each cost a red CI run — delete-before-restore,
  `ln -s` into an existing directory, `grep -q` closing a pipe under `pipefail`, unresolved path
  prefixes on macOS, testing only the happy path, and a tag check that never fires.

## 0.3.0 — 2026-12-10

Installer transactions that can be rolled back, and a gate that can see a broken anchor or a
mislabelled release.

### Installers

- **A failed swap no longer loses the skill name.** The old link is parked beside the destination
  and renamed back when the replacement fails, instead of being deleted first. Previously a
  `Directory.Move` failure on Windows, or any `mv` failure, left the name empty with nothing to
  return to.
- **A dangling link is restored as a dangling link.** Both installers used to skip the previous
  target when it no longer existed, so uninstall dropped a link the user still had. Windows
  junctions cannot point at a missing target, so `install.ps1` says that outright and removes the
  link rather than silently pretending it restored something.
- **No `mv -T`.** The flag is GNU-only, and macOS fell back to delete-then-rename. Parking the old
  name makes the destination absent, so the swap is a plain rename on every platform, and the
  macOS job in CI now proves it.
- **A backed-up directory comes back when linking fails.** The message used to read "previous
  state kept" while the directory sat under `_backup_*` and the name was empty.
- **A stale staging name that is not a link is refused.** `ln -s` into a leftover real directory
  creates the link inside it, and the following `mv` would move that directory onto the skill name.
- **An interrupted run recovers.** A link parked beside an empty name by a killed process is put
  back before the next run decides anything.

### Quality gate

- **Anchor validation.** A link with a `#fragment` must match a heading in the target file,
  including bare same-file anchors. A renamed heading used to leave every link to it silently
  landing nowhere.
- **Tag validation.** On a tag push, `VERSION` must equal the tag. The value comes from
  `GITHUB_REF`, so it needs no subprocess and behaves the same on every host.
- Gate tests 27 → 32.

### CI

- The bash installer runs on macOS as well, with a portable `resolve()` instead of `readlink -f`.
- Failure injection for a blocked swap and a blocked link creation, dangling-link restore, and
  recovery of an interrupted run, on both installers.

## 0.2.0 — 2026-12-10

Installer safety, gate completeness, and one version number.

### Installers

- **Uninstall checks ownership before removing anything.** A link is ours when it resolves inside
  this repository or when the manifest records this link pointing at that target. A `code-craft`
  junction owned by another tool now survives `--uninstall` with a `keep` line naming its target.
- **Replacing a link is atomic.** The new link is created beside the destination and verified
  before the old name is swapped, so a failure — Windows without developer mode, a read-only mount —
  leaves the previous link in place instead of deleting it. Both scripts report
  `previous state kept` and exit non-zero.
- **An install manifest** (`_craft-skills-install.tsv`) records link, target, the target that was
  there before, and a timestamp. Uninstall restores the pre-install target when one was recorded,
  then falls back to the newest `_backup_*` directory. `--dry-run --uninstall` prints the restore
  it would perform.
- PowerShell writes the manifest as UTF-8 without a BOM; `Set-Content -Encoding UTF8` on 5.1 writes
  one, and bash then reads it as part of the first field.

### Quality gate

- **A deleted skill fails the gate.** `reference_problems()` walked the directories that existed, so
  removing `skills/writing-craft/` made the gate check 25 files and pass. `required_skill_problems()`
  asserts each name in `SKILL_NAMES` exists and that `VERSION` is present.
- **Duplicate YAML keys fail.** `yaml.safe_load` keeps the last value silently, so `author: stx`
  written twice passed every check that reads the parsed dict. A `StrictLoader` raises on the second
  occurrence, and the fallback parser now checks nested keys too.
- **Version drift fails.** `metadata.version` must equal `VERSION`.
- 27 tests, up from 21.

### Writing

- `humanize-th.md` particle invariants are now sentence-level and line-level (`never two in one
  sentence`, `never one on every line`); the per-block budget belongs to the Modes table alone, so a
  one-paragraph caption allowed 1–2 particles no longer contradicts a gate that allowed one.
- Thai sentence length is measured in **characters**, not words: Thai does not delimit words with
  spaces, so a word budget cannot be counted by a writer or a tool. The English file keeps words.

## 0.1.0 — 2026-12-10

First tagged release. Four skills, 31 files, no dependency tree.

### Skills

- **code-craft** — smallest correct change, source truth, review, debug, refactor, security,
  browser QA, red team.
- **deck-craft** — narrative, design, build, evidence audit, visual QA.
- **visual-craft** — direction, tokens, build, audit, unslop, richness, motion, signature, copy.
- **writing-craft** — voice capture, humanize (Thai and English), doc co-authoring, skill authoring.
  `humanize-th.md` keeps every particle count in one table with its unit (`0–1 per paragraph`,
  `2–4 per message`), and its counting command is right-anchored so `หน้าจอ` is not read as `น้า`.

### Quality gate

- Frontmatter parsed with PyYAML; a strict fallback parser runs where PyYAML is absent, so the gate
  works on a bare Python install and still rejects malformed blocks.
- Checks name-to-file match, description caps (60 chars for SKILL.md, 90 for a reference), `license:
  MIT`, `metadata.author: stx`, unknown frontmatter keys, size caps, a `## Verification` section,
  banned phrases outside code fences, table rows with consistent pipe counts, reference pointers and
  orphans, and every local Markdown link resolving on disk.
- `scripts/test_gate.py`: 21 tests, each breaking one thing in a temp copy of the repo and asserting
  the gate reports it. A gate that never fails is not a gate.
- CI runs the gate and its tests on Ubuntu and Windows.

### Installers

- `scripts/install.ps1` and `scripts/install.sh` create junctions or symlinks, repoint a link that
  points somewhere else instead of skipping it, back up a real directory under a timestamped name,
  verify the link target after creating it, and exit non-zero on failure.
- Both support a dry run (`-DryRun` / `--dry-run`) and an undo (`-Uninstall` / `--uninstall`) that
  removes only our links and restores the newest backup.
- `install.sh` refuses to run under MSYS without `MSYS=winsymlinks:nativestrict`, where `ln -s`
  copies the directory and the install silently drifts.
- Removing a directory junction uses `[System.IO.Directory]::Delete`, never `Remove-Item -Recurse`,
  which would delete the target's contents.

### Docs

- `docs/SMOKE-RESULTS.md` records nine end-to-end runs, including the gate-hardening round, the
  particle-rule round, and the false positives each produced.
- `docs/HOUSE-STYLE.md` states the two description caps the gate now enforces.
