---
name: richness
description: "Add color, hierarchy, and focal interest to a page that is clean but flat."
license: MIT
metadata:
  author: stx
---

# Add visual richness

Use when a page is clean but flat: it avoids slop, and still has no color, no focal point, and no
reason to look twice.

## 1. Two ways a page fails

- **Slop:** generic gradients, identical cards, emoji icons, buzzword copy.
- **Plain:** correct spacing, one accent, no hierarchy, no texture, every section at the same
  density. Nothing is wrong and nothing is memorable.

Richness is not decoration. It is contrast, hierarchy, and specificity: something large, something
small, something warm, something quiet, and one thing the eye lands on first.

## 2. Think like a cinematographer

| Film | Web |
|---|---|
| Shot size | Section scale: wide (full-bleed), medium (split), close (detail panel) |
| B-roll | Supporting visuals: route strip, contact sheet, detail crops, each with a caption |
| Key light | One light direction for the page; radial glow and shadows agree with it |
| Depth of field | Blur or dim what is not in focus; keep the focal element sharp |
| Color grade | Palette temperature and saturation set the emotional register |
| Vignette | Darkened edges pull the eye to the center |
| Edit rhythm | Alternate dense and airy sections; never three identical beats in a row |

A page with no b-roll is a page with no second entry point. A page with no key light is a flat
rectangle.

## 3. Measured editorial baseline

- Measure: `66ch` for body copy (workable range 45–75). Set it once, stop tuning.
- Baseline: `4px`. Every line-height and margin is a multiple.
- Scale: ratio `1.333` from `19px`.
- Rules: three weights only — `1px` hairline, `2px` section break, `4px` accent above a pull quote.
- Inks: five values — paper, ink, muted, rule, accent. Muted text stays at 7:1 or better.

| Step | Size | Line height | Tracking | Used for |
|---|---|---|---|---|
| -2 | 11px | 16px | 0.16em | kicker, byline, folio |
| -1 | 14px | 20px | 0.005em | captions, notes |
| 0 | 19px | 32px | 0 | body |
| 1 | 25px | 32px | 0 | standfirst |
| 2 | 34px | 40px | -0.005em | pull quote, h3 |
| 3 | 45px | 48px | -0.01em | h2 |
| 4 | 60px | 64px | -0.015em | headline |
| 5 | 80px | 80px | -0.02em | cover headline |

One dominant element per screenful at **three times body size or more**. Everything else stays
within two steps of body.

## 4. Color that carries

- **60-30-10:** dominant surface, secondary surface, accent. A page with 95% neutral and 5% accent
  reads as plain, not restrained.
- **Tinted neutrals.** Paper is warm off-white; ink is near-black with a hue. Pure `#FFF` and `#000`
  flatten the page.
- **One saturated accent plus one support.** Temperature contrast does the work: a warm signal on a
  cool field, or the reverse. Use the accent at most three times per screen.
- **Color blocking.** One full-bleed band in a second surface color per page. It resets the eye.
- **Gradients as light.** Radial glow behind the focal element, mesh or noise for texture, `oklab`
  interpolation for clean ramps. A gradient that replaces hierarchy is decoration; a gradient that
  models a light source is depth.
- **Duotone imagery** for cohesion when photos come from different sources.

## 5. Type that has a voice

- Display and body must differ by at least three steps. A headline one step above body is a label.
- Two families maximum, or one family with weight and width contrast.
- Tracking is inverse to size: negative for display, positive for small caps and labels.
- Line-height is inverse to size: tight display, loose body.
- Editorial devices, one per screen at most: kicker, standfirst, pull quote, drop cap, caption,
  folio. Two pull quotes on one screen stop meaning "start here".
- A caption is a second entry point: 8–16 words, a claim that survives without the image.

## 6. Spacing and layout

- Baseline grid first; every margin a multiple of 4.
- **Section rhythm:** alternate tight and loose. A page where every section has the same padding has
  no rhythm, whatever the values are.
- **Grid as ruler:** named lines, not a wrapper. Full-bleed elements break out of the measure on
  purpose; every other block respects the same edge.
- **Margin as a token**, held across breakpoints in a fixed relationship to the measure.
- **Fluid spacing:** `clamp()` for section padding and display type. Test at `390`; compress the
  scale, do not shrink the desktop layout unchanged.

## 7. Points of interest

- One focal element per screenful. Two supports: one color, one texture or image.
- **B-roll strip:** 3–5 small visuals with captions, carrying information the hero cannot. Real
  imagery, not decorative icons. A gradient block is a placeholder: label it or replace it before
  shipping.
- **Depth:** overlap, layered shadows, blur, grain. Pick one light direction and keep every shadow
  consistent with it.
- **Motion:** one orchestrated moment per page; reveal on scroll; honor `prefers-reduced-motion`.
- **Texture:** a grain or noise layer at 2–4% opacity adds tactility without reading as a pattern.

## 8. Richness checklist

Run before shipping; a page that fails three or more is plain, not minimal.

1. One element at three times body size per screenful.
2. At least one full-bleed or breakout element.
3. At least one color-blocked band or tinted surface.
4. One warm accent against a cool field (or the reverse), used at most three times.
5. A type scale with at least four steps, display clearly above body.
6. A caption or b-roll strip that adds information.
7. Section spacing varies by at least two steps.
8. One texture or lighting treatment: grain, glow, duotone.
9. No three consecutive sections with the same density.
10. At `390`, the focal point survives and nothing overflows.

## Red flags

| Thought | Reality |
|---|---|
| "Clean is enough" | Clean is the floor. A page also needs a place for the eye to land. |
| "One accent is enough" | An accent without scale contrast and texture is a colored button on a grey page. |
| "White space is richness" | Empty is not airy. Airy has a focal point and a rhythm. |
| "Gradients are slop" | Gradients as light are depth; gradients as decoration are slop. |
| "Every section needs a card grid" | Identical cards flatten priority. Vary the container with the content. |
| "The photo is decorative" | A photo without a caption is b-roll without a script. |
| "The gradient panel is b-roll" | A gradient block is a placeholder. Label it or replace it with real imagery. |
| "More sections means more content" | More sections means more rhythm. Cut, merge, or vary the density. |
| "The type scale is fine" | If the headline is one step above body, there is no scale. |

## Verification

- Screenshots at `1440x900` and `390x844`, inspected side by side.
- Count per screenful: focal elements = 1; type steps >= 4; accents <= 3; pull quotes <= 1.
- Section padding varies by at least two steps across the page.
- Contrast measured for body, muted, and accent; overflow check at `390`.
- One lighting direction: every shadow and glow agrees with it.

## Sources

Numbers and devices synthesized from editorial web-design practice (thanor.ai editorial spec;
adamarant's five magazine devices; proofmatcher's cinematic-interface lighting; Chrome's visual
effects guidance). See `docs/LINEAGE.md`.
