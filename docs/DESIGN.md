# craft-skills — Design

## Intent

Four craft skills that a coding agent can load and follow: code, deck, visual, writing. Each one is a
methodology with checkable gates, not a link list and not a prompt pack. Published as an original
family so a user can replace a dozen generic downloaded skills with four that actually decide things.

## Why now

The local Hermes library had four craft hubs (`code-craft`, `deck-craft`, `visual-craft`,
`writing-craft`) that were mostly routers over copied upstream skills: `code-review` and
`writing-for-agents` were verbatim Matt Pocock, `gemini-frontend-design` was Google's Apache-2.0
text, and several strong local references sat next to them without being welded into one method.
That is fine for private use and wrong for publishing: a reader gets a table of contents, not a
craft.

## Goals

- Each family works standalone at ~80% capability with no companion data packs.
- Every rule is falsifiable: it names the observation or command that proves it.
- The four families share one operating vocabulary (severity, verdict, evidence labels) so they
  compose when a task spans code + UI + docs.
- Original prose. Mechanisms are absorbed from the best public skills; text is rewritten in our own
  structure and voice, with lineage credited.
- Ships as a repo a stranger can install with one `cp`. No installer, no release pipeline, no
  measurement scripts kept alive after their one use — every file in the repo either teaches a
  procedure or fails a build.

## Non-goals

- Not a replacement for domain tool skills: `powerpoint` (python-pptx), Canva MCP, `humanizer`
  Thai corpus, `ui-ux-pro-max` data, `popular-web-designs` references stay separate and are routed
  to, not bundled.
- Not a prompt library. No persona role-play, no "you are a world-class…" framing.
- Not exhaustive. Each reference targets 120–220 lines; depth lives in the procedure, not volume.

## Constraints

- Agent Skills format: `SKILL.md` + `references/`, YAML frontmatter, progressive disclosure.
- SKILL.md under 500 lines; references under ~300 lines.
- License: MIT for our text. Upstream mechanisms credited; any adapted text carries an Apache-2.0 or
  MIT notice in `THIRD_PARTY_NOTICES.md`.
- No network at skill runtime. Commands named in references must exist on a normal dev machine or be
  optional.

## Approaches considered

- **A. Hybrid** — keep the four hubs, rewrite them, replace the three verbatim cores, keep vendored
  references with notices. Cheaper, but leaves the family half-owned.
- **B. Full original rewrite (chosen)** — every file in the four families is written by us. Existing
  local references are mined for hard-won detail, then archived. The repo is self-contained and the
  IP story is clean.
- **C. Thin patch** — add only the missing mechanisms. Fast, but does not produce a publishable
  family.

B costs more and wins the actual goal: a family we can defend as ours.

## Architecture

```
craft-skills/
├── README.md                     # what it is, install, lineage
├── LICENSE                       # MIT
├── THIRD_PARTY_NOTICES.md        # Apache-2.0 / MIT credits
├── docs/
│   ├── DESIGN.md                 # this file
│   ├── HOUSE-STYLE.md            # writing contract for every skill file
│   └── LINEAGE.md                # which mechanism came from where
├── skills/
│   ├── code-craft/
│   │   ├── SKILL.md              # operating contract + phase router
│   │   └── references/
│   │       ├── review.md         # two axes × five quality dimensions, severity, verdict
│   │       ├── smallest-change.md# the YAGNI ladder, never-cut list, test rule
│   │       ├── refactor.md       # Chesterton's fence, behavior preservation, rule of 500
│   │       ├── debug.md          # reproduce → localize → falsify → root cause → regression
│   │       ├── browser-qa.md     # Playwright recon-then-action, server lifecycle, evidence
│   │       ├── source-truth.md   # implement from versioned official docs, cite
│   │       └── red-team.md       # boundary matrix, scout/critic, exception hunting
│   ├── deck-craft/
│   │   ├── SKILL.md
│   │   └── references/
│   │       ├── narrative.md      # audience, one message/slide, pyramid, sizing
│   │       ├── design.md         # hierarchy, type, color, charts, slide archetypes
│   │       ├── build.md          # python-pptx / pptxgenjs / HTML pipelines + gotchas
│   │       ├── evidence-audit.md # every number traced and recomputed
│   │       └── visual-qa.md      # render, inspect, diff against approved baseline
│   ├── visual-craft/
│   │   ├── SKILL.md
│   │   └── references/
│   │       ├── direction.md      # two-pass plan, AI fingerprints, boldness budget
│   │       ├── build.md          # layout, type, color, spacing, motion, computed checks
│   │       ├── unslop.md         # ordered cleanup passes for AI-looking UI
│   │       ├── audit.md          # UX, accessibility, performance critique
│   │       ├── tokens.md         # DESIGN.md token taxonomy and export
│   │       └── copy.md           # UI copy as design content
│   └── writing-craft/
│       ├── SKILL.md
│       └── references/
│           ├── humanize-th.md    # Thai structure → rhythm → diction
│           ├── humanize-en.md    # English rhythm, concreteness, tells
│           ├── doc-coauthoring.md# staged long-document workflow
│           ├── skill-authoring.md# anatomy, progressive disclosure, eval loop
│           └── voice-capture.md  # capture and validate a personal voice
└── .github/workflows/lint.yml    # optional: markdown + banned-phrase check
```

## Shared operating vocabulary

- Evidence labels: `[verified]`, `[hypothesis]`, `[not found]`.
- Severity: `BLOCKER`, `CONFLICT`, `DRIFT`, `NOTE`.
- Verdict: `GO`, `ITERATE`, `RETHINK`, `KILL`.
- Every reference ends with **Verification**: the command, render, or observation that proves the
  work is done.

## Quality gates

1. **No verbatim**: 8-gram overlap against every upstream source stays under 5% per file.
2. **No slop**: banned-phrase scan (elevate, delve, seamless, robust, "not just X but Y", etc.).
3. **Loadable**: `skill_view` resolves each of the four names and each reference path exists.
4. **Actionable**: every reference has at least five imperative rules and one verification block.
5. **Bounded**: SKILL.md ≤ 200 lines, references ≤ 260 lines.

## Risks

- Rewriting 31 files in one pass can flatten the hard-won local detail. Mitigation: mine the existing
  references explicitly, and keep a `docs/LINEAGE.md` note for anything dropped.
- The family names all end in `-craft`; the two renamed hubs are installed fresh, and the previous hub directories are archived with a backup.
- Tooling that serves one question (an originality report, an install transaction) is deleted once the
  answer is recorded. Keeping it costs more attention than it saves.
- Publishing personal voice DNA is out of scope; the repo teaches voice capture, not one person's voice.

## Rollout

1. Build the repo, run gates.
2. Back up the four live hub directories, then junction each to the repo skill dir.
3. Verify `skill_view` for all four; run one live task per family as a smoke test.
4. `gh repo create craft-skills --public --source . --push`.
