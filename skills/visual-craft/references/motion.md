---
name: motion
description: "Add scroll, reveal, transition, 3D, and one signature technique."
license: MIT
metadata:
  author: stx
---

# Motion and signature techniques

Use when adding scroll effects, text reveals, page transitions, magnetic controls, or 3D to a page
that already has a direction and a rich layout — and when the page must be remembered, not only pass
a design review. A signature is the one thing a visitor describes to a friend the next day.

## 1. Motion is narrative

Every motion answers one question: where did this come from, what changed, or where should the eye go
next. Motion that answers nothing is noise with a frame budget.

- One hero moment per page. Two or three supporting techniques at most.
- If removing the motion loses no meaning, remove it.
- Motion never replaces hierarchy. A dull layout with animation is still a dull layout.

## 2. Gates that are not negotiable

| Gate | Rule | Why |
|---|---|---|
| Reduced motion | `prefers-reduced-motion: reduce` disables parallax, pinning, autoplay, smooth-scroll hijack, and 3D camera moves; opacity fades or instant states remain | Vestibular disorders are real and common |
| Flashing | Never more than three flashes per second | WCAG 2.3.1 |
| Touch | Native scroll wins. No scroll hijack, no horizontal pin on touch | Users expect the platform gesture |
| Performance | Transform and opacity only; no animating `top`, `left`, `width`, or `height` | Layout animation drops frames |
| Main thread | Use CSS scroll timelines or `IntersectionObserver`; never run heavy work on every `scroll` event | Scroll fires at frame rate |
| Layout stability | Animate transform, not layout; reserve space for reveals | CLS must stay near zero |
| Focus | Transitions never trap or lose keyboard focus; View Transitions move focus deliberately | Keyboard users get stranded |
| Fallback | Every WebGL, video, and pinned scene has a static poster or normal-flow version | Slow devices and data savers |

## 3. One signature, not five

- Pick one technique and tie it to the subject's core idea: cold chain → temperature; archive →
  spatial map; print studio → halftone.
- Everything else stays quiet. Two competing signatures mean neither is remembered.
- A signature that cannot survive mobile, reduced motion, and a slow network is a demo, not a site.
- Name it in one sentence before building: "The page is a temperature readout you can scrub through
  the route." If the sentence needs a paragraph, the idea is not ready.

## 4. Choose the signature by subject

| Subject | Signature candidate | Why it fits |
|---|---|---|
| Cold chain / temperature | Live readout + scrubbed route | The product is proof of temperature |
| Archive / studio portfolio | Infinite canvas with a minimap | The work is a constellation, not a list |
| Print / risograph studio | Ordered dithering on imagery | The output is halftone |
| Music / event | Audio-reactive type or physics stickers | The product is energy |
| Engineering tool | Visible grid + measured annotations | The brand is precision |
| Fashion / editorial | Shared-element image transitions | The product is the image |

## 5. Choose motion by goal

| Goal | First choice | Second choice | Avoid |
|---|---|---|---|
| Make a long page feel continuous | CSS scroll timeline reveals | Lenis | Scroll hijack on touch |
| Explain a sequence | Scroll scrub with a pinned diagram | Step-through cards | Autoplay video with no controls |
| Make a headline land | Masked text reveal | Simple opacity and translate | Letter-by-letter on a long sentence |
| Open a detail view | View Transitions API | FLIP | Full-page white flash |
| Show depth in a hero | Parallax under 10% | Layered blur | Parallax on every section |
| Show a product in 3D | Lazy-loaded Three.js with a poster | Pre-rendered video | A 3D hero that blocks LCP |

## 6. Technique catalog

Each entry: what it does, when it earns its cost, and the fallback.

### Scroll

| Technique | Use when | Implementation | Cost and fallback |
|---|---|---|---|
| Smooth scrolling (momentum) | Long editorial page where the scroll itself is part of the feel | Lenis (`autoRaf: true`) or GSAP ScrollSmoother, synced to the GSAP ticker | Hijacks the native feel; skip on touch; fallback is native scroll. For anchor jumps, `scroll-behavior: smooth` is enough |
| Scroll scrubbing | One sequence tied to progress: a diagram assembles, a camera moves | CSS `animation-timeline: scroll()` / `view()`; GSAP `scrub: 1` | Jank on low-end phones; reduced motion shows the end state |
| Pinning + horizontal scroll | Three to five panels that must be read in order | GSAP ScrollTrigger `pin: true` with a horizontal timeline | Adds scroll length; mobile fallback is a vertical stack |
| Parallax layering | A hero needs depth between background, subject, and text | CSS 3D `translateZ` with `perspective`, or JS with `transform` | Keep the shift under 10%; more causes motion sickness; off under reduced motion |

### Type and layout

| Technique | Use when | Implementation | Cost and fallback |
|---|---|---|---|
| Text splitting + masked reveal | The headline is the hero moment | SplitType or GSAP SplitText, `clip-path` mask, stagger 30–60ms | Screen readers hear fragments; keep an `aria-label` with the full sentence. Reserve the final height |
| Kinetic typography | One brand band: marquee, variable-font weight or width on scroll | CSS marquee; `font-variation-settings` driven by scroll progress | Pause on hover and reduced motion; one band per page |
| FLIP | A card expands into a detail view or a list reorders | Measure First and Last, Invert with transform, Play | State management; prefer the View Transitions API where supported |
| Sticky stacking | Three to five panels stack like cards as you scroll | `position: sticky` with `top` offsets | Long scroll on mobile; fallback is normal flow |

### Interaction

| Technique | Use when | Implementation | Cost and fallback |
|---|---|---|---|
| Page transitions | Multi-page site that should not flash white | View Transitions API: `document.startViewTransition()` or `@view-transition { navigation: auto; }` | Browser support; fallback is instant navigation; move focus after the transition |
| Magnetic buttons | One primary CTA on a portfolio or launch page | `pointermove`, translate a few pixels, spring back on leave | Gimmick if used twice; disable on touch and reduced motion |
| Custom cursor | Agency or portfolio with a strong identity | A fixed element following the pointer; grow on targets | Never hide the native cursor without a visible replacement; no touch equivalent |
| Hover image reveal / trail | Project or menu list where a preview helps | Throttle to `requestAnimationFrame`; follow the pointer | Provide a focus and tap equivalent; trails cost paint |

### 3D and shaders

| Technique | Use when | Implementation | Cost and fallback |
|---|---|---|---|
| GLSL shaders | One hero visual where distortion or liquid is the idea | WebGL fragment shader, cap DPR at 2, pause when offscreen or hidden | GPU and battery; static poster fallback; never the LCP element |
| Interactive 3D / camera path | Product configurator or a spatial story | Three.js or WebGPU, lazy-loaded, camera bound to scroll progress | Bundle size and mobile heat; fallback image or video |
| SVG morph / path drawing | Icons and diagrams that transform or draw themselves | flubber or GSAP MorphSVG; `stroke-dasharray` for drawing | Complex paths morph badly; reduced motion shows the final shape |
| Real-time dithering / halftone | The brand is print, retro, or 1-bit | Fragment shader with a 4×4 Bayer matrix, quantized luminance, optional pixelation; video or 3D texture as input | GPU and battery; pre-dithered images or a poster as fallback |
| Live ASCII / text rendering | The brand is raw, technical, or glitch | Sample luminance into a character ramp on a 2D canvas or in a shader; cap the grid at ~120×60 | Legibility and screen readers; fallback is the image or a caption |
| Non-photorealistic 3D (matcap, toon) | Realism is wrong for the brand: clay, risograph, cartoon | Three.js `MeshMatcapMaterial` or `MeshToonMaterial`; one matcap texture, no scene lights | Asset pipeline; fallback is a pre-rendered turntable or still |
| Post-processing grade (grain, bloom, chromatic aberration) | One scene needs a filmic signature | EffectComposer pass; keep grain under 4% and bloom threshold high | Cost scales with resolution; disable on low-end devices |

### Spatial and non-linear navigation

| Technique | Use when | Implementation | Cost and fallback |
|---|---|---|---|
| Infinite 2D canvas (pan and zoom) | The content is a map or constellation: portfolio, archive, catalogue | A transformed layer (`translate` + `scale`) driven by pointer drag and wheel; cull offscreen nodes; add a minimap | Discoverability dies without an index; keyboard needs arrow-key panning; fallback is a grid index |
| Z-axis scrolling | Depth is the story: layers, tunnel, before/after | `perspective` on the container, `translateZ` per layer, scroll progress mapped to Z | Motion sickness and broken reading order; fallback is linear sections |
| Visible architectural grid | Precision is the brand: Swiss, editorial, engineering | CSS grid lines or an SVG overlay that draws on scroll; keep it 1px and low contrast | Decoration if the layout does not actually register to it; fallback is static rules |

### Playful and tactile mechanics

| Technique | Use when | Implementation | Cost and fallback |
|---|---|---|---|
| 2D physics playground | Play is the point: stickers, tags, a launch page | Matter.js engine, static walls, `MouseConstraint`; cap bodies at ~30 | Mobile CPU and accessibility; fallback is a static arrangement |
| Signature motion curve | The brand has a recognizable weight | One custom cubic-bezier or spring, used for every transition on the site | Discipline: a second curve dilutes it; fallback is the platform ease |
| Creative blend modes | Type or cursor crosses imagery | `mix-blend-mode: difference` or `exclusion` on large type or a cursor; test contrast on every background | Readability and contrast failures; fallback is a solid color |

### Bespoke storytelling

| Technique | Use when | Implementation | Cost and fallback |
|---|---|---|---|
| Canvas image sequence scrubbing | A film-like sequence sells the product | Preload 60–200 frames, draw the frame for scroll progress on a canvas, decode ahead | 10–40 MB of frames and memory; fallback is a short video or three stills |
| Generative / procedural art | No two visits should look the same | Perlin or Voronoi noise, seeded randomness, one palette; render once per load | CPU and reproducibility; fallback is a static poster |
| Scroll-linked variable type | The brand voice is typographic | Animate `font-variation-settings` axes (`wght`, `wdth`) with scroll progress | Font size and layout shift; fallback is a static weight |

### More signatures worth knowing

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

## 7. Implementation notes

- CSS scroll-driven animations: guard with `@supports (animation-timeline: view())`; set
  `animation-range: entry 0% entry 60%` for reveals; the end state must be the default without
  support. Support detection is not proof: measure the opacity at five scroll positions; if the curve
  is wrong (visible before entry, or stuck mid-fade), use `IntersectionObserver` plus a CSS
  transition instead.
- GSAP: `scrub: 1` smooths catch-up; call `ScrollTrigger.refresh()` after fonts and images load;
  use `gsap.matchMedia()` to disable pinning under `900px`.
- Lenis: run its `raf` inside the GSAP ticker, and skip initialization on touch devices.
- View Transitions: check `document.startViewTransition` before calling; for cross-document, opt in
  with `@view-transition { navigation: auto; }`; move focus to the new heading after the swap.
- FLIP: measure with `getBoundingClientRect`, apply the inverted transform, force a reflow, then
  play to identity.
- Shaders: `requestAnimationFrame` only while visible; `visibilitychange` pauses; cap
  `devicePixelRatio` at 2; never render a full-screen shader behind text without a contrast check.

## 8. Signature gates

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

## 9. Checklist

1. One signature technique, named in one sentence that names the subject; everything else stays quiet.
2. One hero moment; at most two scroll techniques.
3. A reduced-motion branch for every animation: parallax, pinning, autoplay, smooth-scroll hijack,
   and 3D camera moves off; opacity fades or instant states remain.
4. Native scroll on touch; no hijack, no horizontal pin.
5. 60fps on a mid-range phone; transform and opacity only; no long tasks during scroll.
6. CLS near zero; space reserved before reveals.
7. A static fallback exists and was tested for every WebGL, video, pinned, and physics scene.
8. LCP unaffected: the effect lazy-loads after content and never blocks the first paint.
9. Never under the headline or body without a scrim; sample the composited screenshot (4.5:1 body,
   3:1 at 24px or larger). If the scrim mutes the signature, move the signature.
10. Keyboard focus visible and never trapped by a transition; keyboard and touch equivalents exist.
11. Text and links are in the DOM, not only in a canvas; the page reads with the effect disabled.
12. One custom easing curve, used everywhere. No second shader, physics scene, or custom cursor.

## Red flags

| Thought | Reality |
|---|---|
| "Motion makes it feel premium" | Motion without meaning is noise with a frame budget. |
| "Everyone uses smooth scroll" | It changes the platform feel and breaks assistive expectations. Use it on desktop editorial only. |
| "Parallax adds depth" | Past 10% shift it adds nausea, not depth. |
| "The 3D hero is the product" | If it blocks LCP or heats the phone, it is a tax on the product. |
| "Custom cursor is branding" | It does not exist on touch, and hiding the native cursor breaks affordance. |
| "Text splitting looks great" | Without an `aria-label`, screen readers hear fragments. |
| "Scroll hijack is fine" | Keyboard and assistive tech lose control of the page. |
| "We will add reduced-motion later" | It is a merge blocker, not a polish item. |
| "It looks like Awwwards" | That is a trend, not a signature. Adapt it to the subject or skip it. |
| "We will add three signature effects" | None of them will be remembered. |
| "The shader is the content" | If the shader fails, the page is empty. Content first. |
| "The effect is behind the headline" | Move the effect or add a scrim. Never ship type that fights the signature. |
| "Physics makes it playful" | On a mid-range phone it makes it unusable. Cap bodies and test. |
| "Infinite canvas is innovative" | Without an index and keyboard panning, it is a maze. |
| "Custom easing is a detail" | It is the brand's weight; default easing is the tell. |
| "We will add the fallback later" | The fallback is the site for half the traffic. |

## Verification

- The signature is describable in one sentence, and that sentence names the subject.
- Emulate `prefers-reduced-motion: reduce`: the page is usable, nothing moves, no pinned scene traps
  the scroll.
- Lighthouse: no long tasks during scroll; CLS under 0.1; LCP unaffected by the effect.
- Keyboard: tab through the whole page; focus visible; transitions do not steal it.
- Disable JavaScript: content and navigation still work; reveals show their end state.
- Touch: native scroll; no horizontal hijack; pinned sections fall back to normal flow.
- A static poster exists for every WebGL, video, 3D, or physics scene.
- Sample the composited screenshot behind the headline and behind the accent word; contrast is
  `4.5:1` for body and `3:1` for text at `24px` or larger. The page background is not the test.
- If a visible grid overlays a dithered canvas, align the grid to a multiple of the dither cell, or
  drop one of the two patterns.
- Tested with reduced motion, JavaScript disabled, a 390px viewport, and a throttled network.

## Sources

Techniques and constraints synthesized from MDN's scroll-driven animations guide, GSAP ScrollTrigger
docs, Chrome's View Transitions documentation, the Lenis README, WCAG 2.3, Matter.js docs, Three.js
material docs, The Book of Shaders, ordered-dithering write-ups (Maxime Heckel, Codrops,
gradients.sh), and public award-site case studies.
