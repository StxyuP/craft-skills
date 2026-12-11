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

This section has numbers because "add some color" is advice, and a number is a target.

### 4.1 The measurement

Count before and after any color work, from the CSS the page actually serves — the rendered
page, not a draft stylesheet. Three counts, every color and size read off the computed styles
of the elements that carry them, so a palette declared in a dead rule never enters the count.

**Hues.** For each distinct hex or `rgb()` in use, take its hue angle (a color wheel or any
OKLCH converter gives it; with neither, name the hue family: red, orange, yellow, green, blue,
violet). Two colors are one hue when their angles sit within the same 30-degree bin. A color
counts as chromatic when it is visibly colored, not a tint of grey — in OKLCH terms, chroma
`C >= 0.04`.

**Peak chroma.** The strongest color on the page, in OKLCH `C`. Below `0.12` every color on the
page is a grey with a hint, however many hue families it spans.

**Type scale.** The largest font size in use, in steps of 1.25 above body text (16px unless the
design sets another body size): steps = log(largest / body) / log(1.25). Also count the distinct
sizes in use.

Run those counts over the two example pages before trusting your own reading of them: `plain.html`
has 1 hue and 1 chromatic color, `rich.html` has 3 hues and 5 chromatic colors.

The agent may quote its own counts in its report. Never trust them: recompute from `getComputedStyle`
on the served page. Agents confuse saturation with OKLCH chroma, miscount hue bins, and misstate
body size (which changes type steps).

| Floor | Value | Why it exists |

| Floor | Value | Why it exists |
|---|---|---|
| Hues | `>= 3` distinct 30-degree bins | One hue is a monochrome page with an accent. Three is a palette. |
| Peak chroma | `>= 0.12` | Below this every color is a grey with a hint. Three pastels in three hue families still read as one washed surface. |
| Type scale | `>= 3` steps of 1.25 above `16px` | A headline under `1.95x` body is a label. |
| Surface | not pure `#fff` / `#000` | A 100% neutral field has no temperature. |

Count the chromatic colors (`C >= 0.04`) alongside the hues, so you can see when a "three-hue
palette" is three greys. The floors are advisory: a miss is answered in the report — fixed, or
kept because the direction calls for it. An intentional monochrome page (a brief that calls for
black and white, a scale that carries the contrast) ships with the reason written down, not
fixed by adding a hue nobody asked for.

### 4.2 The two pages

`docs/examples/plain.html` is what this skill produces when the color section is read as advice:

```
6 colors, 1 chromatic
  hues       [240]
  max chroma 0.2152 (need 0.12)
  type scale 4.11 steps above 16px, largest 40.0px
  sizes      [14.0, 16.0, 18.0, 24.0, 32.0, 40.0]
  - hues: 1 distinct (240), need 3
  - surface: pure #ffffff — a 100% neutral field has no temperature
1 hue, pure #ffffff surface — two floors missed
```

It is clean. A reviewer would call it "professional". Nobody remembers it. White field, one blue,
cards in a row, statistics under a rule.

`docs/examples/rich.html` moves the same copy to a warm paper field with three hues:

```
11 colors, 5 chromatic
  hues       [30, 60, 180]
  max chroma 0.1739 (need 0.12)
  type scale 7.21 steps above 16px, largest 80.0px
3 hues, peak chroma 0.17, 7.21 type steps — every floor met
```

| Role | Plain | Rich | What changed |
|---|---|---|---|
| Field | `#ffffff` | `#f6f1e7` paper | A temperature, so the ink reads as ink |
| Ink | `#111827` | `#17130e` warm black | Same contrast, less clinical |
| Signal | `#2563eb` | `#c2410c` ember | A signal that belongs to the subject |
| Counterweight | none | `#0f4c46` deep teal | Cool mass against the warm field |
| Second accent | none | `#e0a21b` brass | The number and one inline word |
| Rule / border | `#e5e7eb` | `#ded3bf` | Borders tinted with the field, not grey |
| Display | 40px sans | 80px display | Scale and voice, with weight as the floor |

Hues go `[240]` to `[30, 60, 180]`: the blue stays only as a cool counterweight, and the warm field
carries the page. That is the whole difference between the two files.

### 4.3 Ratios

- **60-30-10:** dominant surface, secondary surface, accent. A page with 95% neutral and 5% accent
  reads as plain, not restrained.
- **Tinted neutrals.** Paper is warm off-white; ink is near-black with a hue. Pure `#FFF` and `#000`
  flatten the page — the checker fails a pure white surface for this reason.
- **Two signals, opposed in temperature.** Warm ember against cool teal reads as a decision; two
  cool blues read as a default. The second signal earns its place by carrying a different kind of
  information (a number, a state, a date), not by decorating a second button.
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

Two parts. The first is counted from the served CSS (sec. 4.1) and quoted in the report; the
second is a judgement call, and a page that fails three of them is plain, not minimal.

Counted, each floor met or answered in the report:

1. Hues `>= 3`, chromatic colors `>= 4`, peak chroma `>= 0.12`.
2. Type scale `>= 3` steps above body, and `>= 4` distinct sizes.
3. Surface is not pure `#fff` or `#000`.

Judged, at most two failures:

4. One element at three times body size per screenful.
5. At least one full-bleed or breakout element.
6. One color-blocked band or tinted surface carrying real content.
7. A caption or b-roll strip that adds information.
8. Section spacing varies by at least two steps.
9. One texture or lighting treatment: grain, glow, duotone.
10. No three consecutive sections with the same density.
11. At `390`, the focal point survives and nothing overflows.

A page that meets every counted floor and still feels flat is failing 6, 8 or 10: the colors
are there and the structure has no rhythm. Before `GO`, run the beauty loop on the judged items
(6, 8, 10) — section rhythm, density variation, focal survival at `390`: one pass always; if the
screenshot still reads plain, flat, or empty (an empty half, no second entry point, three pale
sections in a row), keep looping — two or more passes — until it stops reading plain. Fix the
structure (rhythm, b-roll, texture, a color-blocked band), do not add a fourth hue. Log each pass:
viewports captured, what looked flat, what changed, what remains weak. A plain read after the loop
is an `ITERATE` with named deficits, never a `GO`. Budget honestly: the loop costs roughly 3× a
single build pass; that is the allocation that closes the gap, not a defect to apologize for.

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

- The counts from sec. 4.1 (hues, chromatic colors, peak chroma, type steps, surface) are quoted
  in the report. A missed floor is answered there — fixed, or kept because the direction calls
  for it; an unanswered miss alongside the screenshots is an unfinished check.
- Screenshots at `1440x900` and `390x844`, inspected side by side.
- Count per screenful: focal elements = 1; accents <= 3; pull quotes <= 1.
- Section padding varies by at least two steps across the page.
- Contrast measured for body, muted, and accent; overflow check at `390`.
- One lighting direction: every shadow and glow agrees with it.

## Sources

Numbers and devices synthesized from editorial web-design practice (thanor.ai editorial spec;
adamarant's five magazine devices; proofmatcher's cinematic-interface lighting; Chrome's visual
effects guidance).
