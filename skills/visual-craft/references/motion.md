---
name: motion
description: "Add scroll, reveal, transition, and 3D motion without hurting speed or access."
license: MIT
metadata:
  author: stx
---

# Motion and interaction

Use when adding scroll effects, text reveals, page transitions, magnetic controls, or 3D to a page
that already has a direction and a rich layout.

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

## 3. Technique catalog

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

## 4. Choose by goal

| Goal | First choice | Second choice | Avoid |
|---|---|---|---|
| Make a long page feel continuous | CSS scroll timeline reveals | Lenis | Scroll hijack on touch |
| Explain a sequence | Scroll scrub with a pinned diagram | Step-through cards | Autoplay video with no controls |
| Make a headline land | Masked text reveal | Simple opacity and translate | Letter-by-letter on a long sentence |
| Open a detail view | View Transitions API | FLIP | Full-page white flash |
| Show depth in a hero | Parallax under 10% | Layered blur | Parallax on every section |
| Show a product in 3D | Lazy-loaded Three.js with a poster | Pre-rendered video | A 3D hero that blocks LCP |

## 5. Implementation notes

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

## 6. Motion checklist

1. One hero moment; at most two scroll techniques.
2. A reduced-motion branch for every animation.
3. Native scroll on touch; no hijack.
4. 60fps on a mid-range phone; no long tasks during scroll.
5. CLS near zero; space reserved before reveals.
6. Keyboard focus visible and never trapped by a transition.
7. A static fallback for WebGL, video, and pinned scenes.
8. The page is usable with JavaScript disabled.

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

## Verification

- Emulate `prefers-reduced-motion: reduce`: the page is usable, nothing moves, no pinned scene traps
  the scroll.
- Lighthouse: no long tasks during scroll; CLS under 0.1; LCP unaffected by the effect.
- Keyboard: tab through the whole page; focus visible; transitions do not steal it.
- Disable JavaScript: content and navigation still work; reveals show their end state.
- Touch: native scroll; no horizontal hijack; pinned sections fall back to normal flow.
- A static poster exists for every WebGL, video, or 3D scene.

## Sources

Techniques and constraints synthesized from MDN's scroll-driven animations guide, GSAP ScrollTrigger
docs, Chrome's View Transitions documentation, the Lenis README, and WCAG 2.3. See
`docs/LINEAGE.md`.
