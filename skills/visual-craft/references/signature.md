---
name: signature
description: "Give a site one memorable technique tied to its subject, with a fallback."
license: MIT
metadata:
  author: stx
---

# Signature techniques

Use when the page must be remembered, not only pass a design review. A signature is the one thing a
visitor describes to a friend the next day.

## 1. One signature, not five

- Pick one technique and tie it to the subject's core idea: cold chain → temperature; archive →
  spatial map; print studio → halftone.
- Everything else stays quiet. Two competing signatures mean neither is remembered.
- A signature that cannot survive mobile, reduced motion, and a slow network is a demo, not a site.
- Name it in one sentence before building: "The page is a temperature readout you can scrub through
  the route." If the sentence needs a paragraph, the idea is not ready.

## 2. Spatial and non-linear navigation

| Technique | Use when | Implementation | Cost and fallback |
|---|---|---|---|
| Infinite 2D canvas (pan and zoom) | The content is a map or constellation: portfolio, archive, catalogue | A transformed layer (`translate` + `scale`) driven by pointer drag and wheel; cull offscreen nodes; add a minimap | Discoverability dies without an index; keyboard needs arrow-key panning; fallback is a grid index |
| Z-axis scrolling | Depth is the story: layers, tunnel, before/after | `perspective` on the container, `translateZ` per layer, scroll progress mapped to Z | Motion sickness and broken reading order; fallback is linear sections |
| Visible architectural grid | Precision is the brand: Swiss, editorial, engineering | CSS grid lines or an SVG overlay that draws on scroll; keep it 1px and low contrast | Decoration if the layout does not actually register to it; fallback is static rules |

## 3. Signature shaders and art direction

| Technique | Use when | Implementation | Cost and fallback |
|---|---|---|---|
| Real-time dithering / halftone | The brand is print, retro, or 1-bit | Fragment shader with a 4×4 Bayer matrix, quantized luminance, optional pixelation; video or 3D texture as input | GPU and battery; pre-dithered images or a poster as fallback |
| Live ASCII / text rendering | The brand is raw, technical, or glitch | Sample luminance into a character ramp on a 2D canvas or in a shader; cap the grid at ~120×60 | Legibility and screen readers; fallback is the image or a caption |
| Non-photorealistic 3D (matcap, toon) | Realism is wrong for the brand: clay, risograph, cartoon | Three.js `MeshMatcapMaterial` or `MeshToonMaterial`; one matcap texture, no scene lights | Asset pipeline; fallback is a pre-rendered turntable or still |
| Post-processing grade (grain, bloom, chromatic aberration) | One scene needs a filmic signature | EffectComposer pass; keep grain under 4% and bloom threshold high | Cost scales with resolution; disable on low-end devices |

## 4. Playful and tactile mechanics

| Technique | Use when | Implementation | Cost and fallback |
|---|---|---|---|
| 2D physics playground | Play is the point: stickers, tags, a launch page | Matter.js engine, static walls, `MouseConstraint`; cap bodies at ~30 | Mobile CPU and accessibility; fallback is a static arrangement |
| Signature motion curve | The brand has a recognizable weight | One custom cubic-bezier or spring, used for every transition on the site | Discipline: a second curve dilutes it; fallback is the platform ease |
| Creative blend modes | Type or cursor crosses imagery | `mix-blend-mode: difference` or `exclusion` on large type or a cursor; test contrast on every background | Readability and contrast failures; fallback is a solid color |

## 5. Bespoke storytelling

| Technique | Use when | Implementation | Cost and fallback |
|---|---|---|---|
| Canvas image sequence scrubbing | A film-like sequence sells the product | Preload 60–200 frames, draw the frame for scroll progress on a canvas, decode ahead | 10–40 MB of frames and memory; fallback is a short video or three stills |
| Generative / procedural art | No two visits should look the same | Perlin or Voronoi noise, seeded randomness, one palette; render once per load | CPU and reproducibility; fallback is a static poster |
| Scroll-linked variable type | The brand voice is typographic | Animate `font-variation-settings` axes (`wght`, `wdth`) with scroll progress | Font size and layout shift; fallback is a static weight |

## 6. More signatures worth knowing

- **Shared-element page transition** with the View Transitions API: a card becomes the next page's
  hero. Fallback: instant navigation.
- **Cursor spotlight**: a radial mask follows the pointer over a dark section. Fallback: static light.
- **SVG displacement**: `feTurbulence` + `feDisplacementMap` for liquid or paper edges. Fallback:
  static texture.
- **Split-flap / mechanical counter**: numbers roll like a departure board. Fallback: static number.
- **Scroll-velocity skew**: marquee or type skews with scroll speed, returns to rest. Fallback:
  constant speed.
- **Data-driven texture**: live numbers (temperature, price, time) rendered as a visual field.
  Fallback: last snapshot.
- **Sound design**: one subtle interaction sound, muted by default. Fallback: silence.
- **Generative identity**: the logo or pattern varies per load within a fixed system. Fallback: the
  canonical mark.

## 7. Choose by subject

| Subject | Signature candidate | Why it fits |
|---|---|---|
| Cold chain / temperature | Live readout + scrubbed route | The product is proof of temperature |
| Archive / studio portfolio | Infinite canvas with a minimap | The work is a constellation, not a list |
| Print / risograph studio | Ordered dithering on imagery | The output is halftone |
| Music / event | Audio-reactive type or physics stickers | The product is energy |
| Engineering tool | Visible grid + measured annotations | The brand is precision |
| Fashion / editorial | Shared-element image transitions | The product is the image |

## 8. Gates

| Gate | Rule |
|---|---|
| One signature | One technique per site, named in one sentence |
| Subject tie | It expresses the product, not the trend reel |
| Reading path | The signature never sits under the headline or body. Use a scrim or a side panel; if the scrim mutes the signature, move the signature instead of dimming it further |
| Fallback | Reduced motion, no JS, mobile, and slow network all get a usable version |
| Performance | 60fps on a mid-range phone; the signature never blocks LCP |
| Access | Keyboard and touch paths exist; content is readable with the effect off |
| SEO | Text and links exist in the DOM, not only in a canvas |
| Restraint | No second shader, no second physics scene, no second custom cursor |

## 9. Signature checklist

1. One technique, one sentence.
2. It is the subject's idea, not a trend.
3. A static fallback exists and was tested.
4. 60fps measured on a mid-range profile.
5. LCP unaffected; the effect loads after content.
6. Keyboard and touch equivalents exist.
7. Text and links are in the DOM.
8. One custom easing curve, used everywhere.
9. No second signature competing for attention.
10. The page still makes sense with the effect disabled.

## Red flags

| Thought | Reality |
|---|---|
| "It looks like Awwwards" | That is a trend, not a signature. Adapt it to the subject or skip it. |
| "We will add three signature effects" | None of them will be remembered. |
| "The shader is the content" | If the shader fails, the page is empty. Content first. |
| "The effect is behind the headline" | Move the effect or add a scrim. Never ship type that fights the signature. |
| "Physics makes it playful" | On a mid-range phone it makes it unusable. Cap bodies and test. |
| "Infinite canvas is innovative" | Without an index and keyboard panning, it is a maze. |
| "Generative art is unique" | If it blocks LCP, it is a tax on every visitor. |
| "Custom easing is a detail" | It is the brand's weight; default easing is the tell. |
| "We will add the fallback later" | The fallback is the site for half the traffic. |

## Verification

- The signature is describable in one sentence, and that sentence names the subject.
- Sample the composited screenshot behind the headline and behind the accent word; contrast is
  `4.5:1` for body and `3:1` for text at `24px` or larger. The page background is not the test.
- If a visible grid overlays a dithered canvas, align the grid to a multiple of the dither cell, or
  drop one of the two patterns.
- Tested with reduced motion, JavaScript disabled, a 390px viewport, and a throttled network.
- 60fps measured during the effect; LCP and CLS unaffected.
- Keyboard and touch can reach everything the effect exposes.
- The page reads with the effect disabled; text and links exist in the DOM.

## Sources

Techniques and constraints synthesized from Matter.js docs, Three.js material docs, The Book of
Shaders, ordered-dithering write-ups (Maxime Heckel, Codrops, gradients.sh), and public award-site
case studies. See `docs/LINEAGE.md`.
