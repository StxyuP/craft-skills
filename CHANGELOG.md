# Changelog

`VERSION` is the source of truth; every `SKILL.md` carries the same number in `metadata.version`.

## 0.7.0 — 2026-12-10

Four gaps against the upstream collections, closed in our own structure. No upstream text copied;
mechanisms rewritten, attribution in `THIRD_PARTY_NOTICES.md`.

- **`code-craft` gains `receive-review.md`.** Feedback is treated as a claim to verify against the
  source before implementing: restate with a coordinate, probe, push back with evidence, implement
  one item at a time. `review.md` gains section 9 pointing across.
- **`code-craft` gains `branch.md`.** Detect existing isolation (worktree vs submodule vs normal
  checkout), prove a clean baseline in the fresh tree, then finish by an explicit user choice:
  merge locally, push and PR, or keep as-is. Verify the merged result before removing anything.
- **`debug.md` learns to build its loop.** Section 2 now covers constructing a red-capable command
  (test, HTTP call, CLI diff, browser script, replay, harness), tightening it for speed, sharpness,
  and determinism, and raising the reproduction rate of flaky bugs. Section 7 pins the regression
  test to the narrowest public seam.
- **`skill-authoring.md` learns the baseline.** A task test alone cannot show the skill caused the
  output. The Testing section now requires with-skill vs no-skill (or previous version) runs on the
  same prompts with named assertions, graded from artifacts, when the skill changes behavior beyond
  triggering.

**Why:** each borrowed mechanism answers a failure our own text already named but did not close —
unverified feedback, a dirty baseline, a loop that exists but cannot catch the bug, a skill that
passes its test for reasons that owe nothing to the skill.


## 0.6.0 — 2026-12-10

`visual-craft` loses its checker.

**Removed:** `skills/visual-craft/scripts/visual_check.py`. It parsed declared CSS text with
regexes — it never rendered a page, never read a computed style, and could not tell a used
selector from a dead rule. Measured on throwaway pages it passed a palette declared in unused
classes as `RICH` and failed an intentional monochrome page carrying a full type scale.

**Changed:** the four floors (hues `>= 3`, peak chroma `>= 0.12`, type scale `>= 3` steps,
surface not pure `#fff`/`#000`) now live in `richness.md` sec. 4.1 as a counting method over
the served CSS. The skill is markdown only; every count is read by the model from the page
that renders. `plain.html` and `rich.html` stay as the calibration pair, and `compare.html`
now records the counts instead of naming a tool.

**Why:** a skill that only works when Python is installed and its script is copied along is
not portable, and a heuristic over text was making shipping decisions. The counts are the
teaching; the script was only ever an illustration of them.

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
