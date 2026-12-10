---
name: visual-craft
description: "Design with one direction, then verify rendered pixels."
license: MIT
metadata:
  author: stx
  version: "0.4.0"
  family: craft-skills
---

# visual-craft

Use when designing, building, redesigning, auditing, or unslopping a web interface.

## Operating contract

1. **Direction before pixels.** Write a compact plan first: 4–6 named hex values, type roles, layout
   concept with ASCII wireframes, and the principles that make this page specific. Review the plan
   against the brief for genericness before writing code.
2. **Structure before surface.** Fix information hierarchy, flow, and layout. Polish shadows,
   micro-copy, and animation only after the structure survives a squint test.
3. **Spend boldness in one place, and richness across the page.** One memorable element per screen;
   everything around it quiet. A page that is only quiet is plain: vary density, use one warm signal
   against a cool field, and give the eye a focal point at three times body size. Plain is measured,
   not argued: `scripts/visual_check.py` prints `PLAIN` or `RICH`, and a `PLAIN` page is unfinished.
4. **Tokens, not magic numbers.** Spacing on a 4px scale, type on a named scale, color through
   semantic variables. Two values that express the same rhythm get the same token.
5. **Verify computed and rendered.** Confirm the served file contains the change, read resolved
   values with `getComputedStyle`, and measure layout at `1440×900` and `390×844`.
6. **Copy is design content.** Every label, heading, and error message does one job in plain
   language. Placeholder copy that sounds templated makes the design feel templated.
7. **One signature, tied to the subject.** A page is remembered for one technique that expresses the
   product, not for five effects borrowed from a trend reel. Name it in one sentence and give it a
   static fallback.

## Tools

| Tool | Use |
|---|---|
| `scripts/visual_check.py <page.html>` | Prints `PLAIN` or `RICH` with the numbers behind the verdict. Exit `1` on `PLAIN`, so CI can fail on it. |
| `scripts/test_visual_check.py` | The checker's own tests. Run after changing a floor. |
| `docs/examples/plain.html` | What this skill produces when the color section is read as advice. |
| `docs/examples/rich.html` | The same copy, same content, with a temperature and three hues. |

## Phase router

| Phase | Read |
|---|---|
| Find and pressure-test the visual direction | `references/direction.md` |
| Add color, hierarchy, and focal interest to a flat page | `references/richness.md` |
| Add scroll, reveal, transition, or 3D motion | `references/motion.md` |
| Give the site one memorable technique tied to its subject | `references/signature.md` |
| Execute layout, type, color, spacing, motion | `references/build.md` |
| Remove an AI-looking surface from existing UI | `references/unslop.md` |
| Critique UX, accessibility, performance | `references/audit.md` |
| Author or validate design tokens / `DESIGN.md` | `references/tokens.md` |
| Write interface copy | `references/copy.md` |

## Shared vocabulary

- Review severity: `BLOCKER` unusable or inaccessible · `CONFLICT` brief and build disagree ·
  `DRIFT` inconsistent with the system · `NOTE` polish.
- Verdict: `GO` ship · `ITERATE` named fixes · `RETHINK` direction or structure · `KILL` start over.

## Handoffs

- Palettes, font pairings, chart selection data: a UI data pack when the host ships one.
- Real-world design-system references (Stripe, Linear, Vercel): a design-system reference library when available.
- Hero imagery: an image-generation tool, art-directed to the plan, never stock filler.

## Verification

- `python scripts/visual_check.py <page>` printed `VERDICT: RICH`, quoted in the report. A page that
  is `PLAIN` is not shipped, whatever it looks like to the person who built it.
- A rendered screenshot at both breakpoints, inspected, with the computed spacing token quoted.
- No horizontal overflow at `390px`; keyboard focus visible on every interactive element.
- The plan file exists and matches the shipped palette, type, and layout.
- The judged half of the richness checklist passes at least 8 of 8, and the focal element is real
  content, not a placeholder.
