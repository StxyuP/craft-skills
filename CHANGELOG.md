# Changelog

`VERSION` is the source of truth; every `SKILL.md` carries the same number in `metadata.version`.

## 0.5.0 — 2026-12-10

The repo became what it claims to be: four skills, a gate, and one checker that has an opinion about
a rendered page. Everything that existed to maintain the repo rather than teach the work is gone.

**Removed:** `install.sh` and `install.ps1` (561 lines) and the CI job that drove them; `release.yml`;
`provenance.py`; the `--corpus` originality mode inside the gate; `test_gate.py` and
`test_visual_check.py`; `.github/workflows/`; `docs/DESIGN.md`, `docs/HOUSE-STYLE.md`,
`docs/PROVENANCE.md`, `docs/SMOKE.md`, `docs/SMOKE-RESULTS.md`, `docs/release-notes-0.3.0.md`.

**Why:** 956 lines of plumbing against 4,535 lines of procedure, and the plumbing was tested harder
than the prose. A skill repository is markdown an agent reads. `cp -r skills/* <dir>` installs it, the
gate catches a broken table or a banned phrase while you are editing, and the visual checker is the
only thing here that measures a rendered result instead of an intention. Nothing else earned its
maintenance.

## 0.4.0 — 2026-12-10

`visual-craft` can prove a page is not plain.

- **`scripts/visual_check.py`** reads every declared color and font size, converts to OKLCH, and
  prints `PLAIN` or `RICH` against four floors: three distinct 30-degree hue bins, peak chroma
  `>= 0.12`, three type steps above body, and a surface that is not pure `#fff` or `#000`. Exit `1`
  on `PLAIN`.
- **Two example pages that differ only in temperature.** `docs/examples/plain.html` and `rich.html`
  carry identical copy and land on opposite verdicts; `compare.html` shows them side by side.
- **The direction phase demands a temperature and a hue spread** before any markup exists, so a
  monochrome plan is caught while it is still a plan.
- **The richness checklist split** into four measured floors and eight judgement calls; the old
  "7 of 10" let a model pass itself.
- **Both examples hold at 390px** with a viewport meta and a stacking rule, rendered and checked.

`code-craft` gained `references/portable-shell.md`: six shell traps that each cost a red CI run.

## 0.3.0 — 2026-12-10

The gate learned to see a broken anchor and a mislabelled release: `##` anchors pointing at a missing
heading, and `VERSION` disagreeing with the tag on a tagged commit.
