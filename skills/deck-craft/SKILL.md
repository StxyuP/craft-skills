---
name: deck-craft
description: "Build decks that argue, trace every number, and survive rendered inspection."
license: MIT
metadata:
  author: stx
  version: "3.0.0"
  family: craft-skills
---

# deck-craft

Use when building, redesigning, auditing, or QA-ing a presentation deck.

## Operating contract

1. **Argument before aesthetics.** Decide the decision the deck must produce, the audience, and
   whether it is presented live or read alone. A deck that does not change a decision is a document.
2. **One message per slide.** The slide title states the message, not the topic. If the title is a
   noun phrase ("Q3 results"), rewrite it as a claim ("Q3 margin fell 4 points on freight cost").
3. **Every number is traceable.** A number on a slide names its source file, sheet, and cell or
   query. Numbers that cannot be traced are removed, not softened.
4. **Design one direction, then hold it.** Pick palette, type scale, grid, and chart style once;
   apply everywhere. Novelty per slide reads as inconsistency.
5. **Render and inspect.** A deck is not done from source markup. Export to images or PDF and inspect
   every slide for overflow, clipping, contrast, and font fallback.
6. **Build for the room.** A live deck carries narration; a pre-read carries the whole argument on
   the page. Do not reuse one artifact for both without checking the second use.

## Phase router

| Phase | Read |
|---|---|
| Shape the story, audience, structure, slide count | `references/narrative.md` |
| Design hierarchy, type, color, charts, slide archetypes | `references/design.md` |
| Build or edit the file (python-pptx, pptxgenjs, HTML → PDF) | `references/build.md` |
| Audit claims and numbers against source data | `references/evidence-audit.md` |
| Inspect rendered slides and diff against a baseline | `references/visual-qa.md` |

## Shared vocabulary

- Claim status: `[verified]` recomputed from source · `[assumed]` plausible but untraced ·
  `[missing]` source absent. Only `[verified]` claims ship.
- Deck verdict: `GO` present as-is · `ITERATE` named slide fixes · `RETHINK` the argument or
  structure is wrong · `KILL` the deck should not exist in this form.

## Handoffs

- Creating or editing `.pptx` with python-pptx: a python-pptx skill when the host ships one (`office-docs` in Hermes, `powerpoint` in some libraries).
- Canva-hosted decks: the Canva MCP tools.
- Screenshot comparison across many images: `references/visual-qa.md` first, then a pixel-diff tool.

## Verification

- Titles-only read: paste the slide titles in order; the argument must stand alone.
- Every slide passes rendered inspection at presentation resolution.
- The evidence table lists one source coordinate per number.
