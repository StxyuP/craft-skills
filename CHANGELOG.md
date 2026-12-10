# Changelog

All notable changes to craft-skills. Versions follow semantic versioning: a skill's procedure can
change without notice in a minor version, but a reference file is never removed without a major one.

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
