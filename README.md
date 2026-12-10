# craft-skills

Four craft skills for coding agents: **code**, **deck**, **visual**, **writing**. Each one is a
procedure with checkable gates, not a link list and not a prompt pack.

Most skill libraries give you either generic process ("think step by step") or a copied prompt with a
new name. These four decide things: how small a change should be, which axis a review runs on, when a
design direction is generic, which number on a slide is unverified. Every rule names the observation
that proves it.

## The family

| Skill | What it decides | Core gates |
|---|---|---|
| [`code-craft`](skills/code-craft/SKILL.md) | How to change code with the smallest complete diff, then prove it | source-of-truth first, smallest-change ladder, two-axis review, RED before GREEN |
| [`deck-craft`](skills/deck-craft/SKILL.md) | How to make a deck that argues and survives inspection | one message per slide, every number traced, rendered QA |
| [`visual-craft`](skills/visual-craft/SKILL.md) | How to design an interface with one direction | two-pass direction plan, AI-fingerprint calibration, computed + rendered checks, a measured plain-vs-rich verdict |
| [`writing-craft`](skills/writing-craft/SKILL.md) | How to write prose that sounds human and keeps its facts | structure → rhythm → diction, banned-tell lists, read-aloud test |

They share one vocabulary: evidence labels (`[verified]`, `[hypothesis]`, `[not found]`), severity
(`BLOCKER`, `CONFLICT`, `DRIFT`, `NOTE`), and verdicts (`GO`, `ITERATE`, `RETHINK`, `KILL`). A task
that spans code, UI, and docs can move between them without re-learning the language.

## What is different

- **Falsifiable rules.** "Verify computed, not declared" comes with the `getComputedStyle` call that
  proves it. "Every number traceable" comes with the claim table.
- **Original text.** The methods were informed by the best public skill collections; the prose is
  ours. `docs/LINEAGE.md` credits every mechanism, `docs/PROVENANCE.md` reports the measured
  originality (99.997% of 8-grams absent from upstream, zero 12-gram matches), and a gate keeps the
  overlap under control against the upstream sources.
- **Bounded.** Four skills, 31 files, no dependency tree. Load one reference at a time; each is
  120–220 lines.
- **Tool-agnostic.** Commands are examples, not requirements. The procedure survives if you use a
  different browser driver, deck builder, or test runner.

## Install

### Hermes Agent

`scripts/install.ps1` (Windows) and `scripts/install.sh` (Linux/macOS) link each skill into the
Hermes skills directory. They repoint a link that points somewhere else, back up a real directory
instead of deleting it, and support a dry run:

```powershell
.\scripts\install.ps1 -DryRun        # print the plan
.\scripts\install.ps1                # link, repoint, or back up and link
.\scripts\install.ps1 -Uninstall     # remove the links, restore backups
```

```bash
./scripts/install.sh --dry-run
./scripts/install.sh
./scripts/install.sh --uninstall
```

Both installers default to `$HOME/AppData/Local/hermes/skills`; pass the directory explicitly
(`./scripts/install.sh /path/to/skills`) on any other layout. `install.sh` needs a filesystem that
supports symlinks — on Windows that means `install.ps1` with junctions.

Uninstall only removes a link it can prove is ours: one that resolves inside this repository, or one
recorded in `_craft-skills-install.tsv`. A `code-craft` owned by another tool stays put, and the run
says `keep code-craft (link points elsewhere: <target>)`. When an install repointed a link, uninstall
puts the previous target back instead of deleting the name.

git-bash users get junctions from `install.ps1`, not copies: `ln -s` in MSYS copies the directory
unless `MSYS=winsymlinks:nativestrict` is set, and `install.sh` refuses to run there rather than
leave a copy that drifts.

### Claude Code

```bash
mkdir -p .claude/skills
cp -r skills/* .claude/skills/
```

### Codex, Cursor, Gemini CLI, others

Copy `skills/<name>/` into the directory your agent reads for `SKILL.md` files. The format is the
portable Agent Skills layout: frontmatter plus Markdown plus optional `references/`.

## Use

- "Review this branch since `main`" → `code-craft/references/review.md`
- "This test fails and I don't know why" → `code-craft/references/debug.md`
- "Make me a 10-slide investor update" → `deck-craft/references/narrative.md`, then `design.md`
- "This landing page looks AI-generated" → `visual-craft/references/unslop.md`
- "Turn this draft into something a human would write" → `writing-craft/references/humanize-th.md`
  or `humanize-en.md`
- "Help me write this spec" → `writing-craft/references/doc-coauthoring.md`

## Repository layout

```
skills/<name>/SKILL.md          operating contract + phase router
skills/<name>/references/*.md   one procedure per file, with a Verification section
docs/DESIGN.md                  why this family exists and how it is built
docs/HOUSE-STYLE.md             the writing contract every file follows
docs/LINEAGE.md                 mechanism → source → license
docs/PROVENANCE.md              measured originality, method, reproduce
docs/SMOKE-RESULTS.md           end-to-end runs and what they fixed
scripts/check.py                quality gate: frontmatter, structure, links, overlap
scripts/test_gate.py            proves the gate fails on each break it claims to catch
scripts/provenance.py           originality report (n-gram containment, longest runs)
scripts/install.ps1 / .sh       install into a Hermes skills directory
CHANGELOG.md                    what changed, by version
```

## Quality gate

```bash
python scripts/check.py                          # structure, links, frontmatter
python scripts/check.py --corpus /path/to/upstream/skills   # + originality
python scripts/test_gate.py                      # 27 tests: each break is caught
```

The gate parses frontmatter with PyYAML (a strict fallback parser runs where PyYAML is absent) and
rejects duplicate keys rather than silently keeping the last value, then checks: name matches the
file or directory, description caps (60 chars for SKILL.md, 90 for a reference), `license: MIT`,
`metadata.author: stx`, `metadata.version` equal to `VERSION`, unknown keys, size caps, a
`## Verification` section per file, banned phrases outside code fences, table rows with consistent
pipe counts, every reference pointed to from its SKILL.md, every local Markdown link resolving on
disk, every required skill present under `skills/`, and 8-gram overlap against an upstream corpus
(fails above 5% per file).

CI runs the gate and its tests on Ubuntu and Windows, then exercises both installers: link,
idempotent rerun, repoint a stale link, dry run, uninstall leaving the repo untouched, a link owned by
another tool surviving uninstall, and a repointed link being restored to its previous target.

## Lineage

Methods were informed by `anthropics/skills` (Apache-2.0), `anthropics/claude-plugins-official`
(Apache-2.0), `obra/superpowers` (MIT), `mattpocock/skills` (MIT), `addyosmani/agent-skills` (MIT),
and `DietrichGebert/ponytail` (MIT). See [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md) and
[`docs/LINEAGE.md`](docs/LINEAGE.md).

## License

MIT. Copyright (c) 2026 stx.

Anyone can use, copy, modify, merge, publish, distribute, sublicense, and sell copies of this
repository, provided the copyright notice and this permission notice ship with it. There is no
warranty. Third-party mechanisms are credited in [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md)
and [`docs/LINEAGE.md`](docs/LINEAGE.md); the full Apache-2.0 text is in
[`LICENSES/Apache-2.0.txt`](LICENSES/Apache-2.0.txt).
