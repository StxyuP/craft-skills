# Provenance

How much of this repository's text is original, and what remains from upstream skills.

## Headline

| Measure | Result |
|---|---|
| 5-gram containment vs upstream | **0.288%** (99.712% of 5-grams appear in no upstream file) |
| 8-gram containment | **0.0031%** (1 matching 8-gram in 32,283) |
| 12-gram containment | **0.0000%** (zero matching 12-grams) |
| Longest identical token run | **8 tokens**, a credited rule name (`lazy about the solution, never about the change`) |
| Upstream files included verbatim | **0** |

Measured on 2026-12-10 against the 27 upstream files named below, with code fences stripped for the
longest-run check (API import lines are functional, not creative expression).

## Method

- Tokenize to lowercase words (`[a-z0-9']+`).
- Containment = matched n-grams / total n-grams, unioned across every corpus file.
- Longest run = longest common contiguous token sequence against each corpus file.
- Corpus: `anthropics/skills` (frontend-design, pptx, webapp-testing, skill-creator, doc-coauthoring,
  canvas-design, theme-factory, brand-guidelines), `anthropics/claude-plugins-official`
  (frontend-design, skill-creator), `addyosmani/agent-skills` (code-review-and-quality,
  code-simplification, frontend-ui-engineering, source-driven-development, doubt-driven-development,
  debugging-and-error-recovery), `mattpocock/skills` (code-review, codebase-design,
  writing-for-agents, writing-beats), `DietrichGebert/ponytail` (ponytail, ponytail-review),
  `gemini-frontend-design`, and the `powerpoint` skill.

Reproduce with any n-gram containment tool: tokenize to lowercase words, count matched n-grams over
the corpus above, and report the longest common contiguous run per file. The measurement script
(`scripts/provenance.py`) was removed in 0.5.0 as one-shot analysis — the numbers it produced are
recorded below, and the method is four lines, so it does not need a maintained file in the repo.

## What the remaining matches are

- **One 8-token run**: the ponytail rule name, kept because the rule is named in
  `docs/LINEAGE.md` and the phrase is the rule.
- **Seven-token runs**: functional phrasing such as "does the code follow this repo's documented"
  and "push behind a pointer what only some". Short, uncreative, and unavoidable in a sentence about
  the same subject.
- **Six-token runs**: API and attribute names (`font-variant-numeric: tabular-nums`, "the fix and the
  regression test").

No paragraph, section, table, or example list from an upstream skill is reproduced.

## Legal posture

- Copyright protects expression, not methods, facts, or ideas. This repository rewrites the
  expression and credits the mechanisms.
- No upstream file is included. `LICENSES/Apache-2.0.txt` is the license text itself, shipped because
  the Apache-2.0 sources are credited and a copy is cheap insurance.
- Attribution and change statements live in `THIRD_PARTY_NOTICES.md` and `docs/LINEAGE.md`.
- This document is an engineering measurement, not legal advice. For commercial use at scale, have
  counsel review.
