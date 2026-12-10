---
name: build
description: "Build the page from structure to surface, then verify computed values."
license: MIT
metadata:
  author: stx
---

# Build the page

Use when the direction is settled and the work is to turn it into markup that holds at 1440x900 and 390x844.

Build in one order: structure, hierarchy, spacing, type, color, then motion. Each layer is judged while the others are still plain, so a failure is attributable to the layer you added.

## 1. Structure before surface

- Write the page as a heading tree first: one `h1`, one `h2` per section, `h3` inside. Read it back as a table of contents. If the tree does not describe the subject, no amount of layout saves it.
- One job per section. If describing a section needs the word "and", split it.
- Landmarks: `header`, `nav`, `main`, `footer`, and a skip link as the first focusable element.
- Load it once with the browser's default styles. Tab through it. Reading order and focus order must match the visual order before any CSS exists.
- Any color or shadow chosen before the hierarchy is settled gets redone. Keep the first pass black on white.

## 2. Hierarchy and the squint test

- Screenshot at 1440x900, downscale to 25%, and name the three things you see, in order. That order is the page's real hierarchy. If it is not what the page is for, change size, contrast, or position.
- One element per level: one display block, one section-title size, one body size, one caption size. Two elements competing at one level means one of them loses weight.
- Adjacent levels differ by at least 1.25x in size, or by a clear color step. An 18px heading over 16px body reads as a mistake, not as a level.
- The primary action is findable in two seconds at arm's length. If you have to hunt for it, it is not primary.

## 3. Spacing on one scale

Scale: `4 8 12 16 24 32 48 64 96 128`. Two pixels is allowed only for an optical nudge inside a control.

| Token | Value | Use |
|---|---|---|
| `--space-1` | 4px | icon to label, tight padding |
| `--space-2` | 8px | inside a control, row gap |
| `--space-3` | 12px | label to field |
| `--space-4` | 16px | compact card padding, mobile gutter |
| `--space-6` | 24px | card padding, block gap |
| `--space-8` | 32px | desktop gutter, group gap |
| `--space-12` | 48px | block to block |
| `--space-16` | 64px | section padding, mobile |
| `--space-24` | 96px | section padding, desktop |
| `--space-32` | 128px | page top and bottom |

- Same relationship, same token. Two gaps that both mean "between sections" use one token even when the content differs.
- Space inside a group is at most half the space between groups. When rows and sections share a gap, the page reads as one undifferentiated block.
- One section gap for the whole page. Alternating 64/96/48 reads as noise even though every value is on the scale.
- Check with `grep -oE '[0-9]+px' styles.css | sort -n | uniq -c` and list every value off the scale. `13px`, `18px`, `22px`, `30px` are findings.

## 4. Type

- Two families maximum: one for display and body, or one display plus one text face. A third only for code or tabular data, and prefer `font-variant-numeric: tabular-nums` on the body face.
- One scale, chosen once and never extended. Use only these steps:

| Step | Size | Use |
|---|---|---|
| caption | 12px | labels, table headers, footnotes |
| small | 14px | secondary text, metadata |
| body | 17px | prose, controls |
| lead | 20px | intro paragraph |
| h3 | 24px | subsection |
| h2 | 32px | section |
| h1 | 44-56px | page title |
| display | `clamp(3rem, 7vw, 6rem)` | opening statement |

- Body 16-18px. Caption never below 12px; 11px only inside a dense table.
- Line length: `max-width: 65ch` on prose, hard ceiling 80 characters. A full-width paragraph at 1440px runs past 140 characters and the eye loses the return line.
- Line height: sans body 1.45-1.55, serif body 1.5-1.65 (a serif carries a smaller x-height and needs more air), display 0.95-1.05, captions 1.35.
- Tracking: `-0.01em` to `-0.03em` on display sizes, `0` on body, never negative below 16px.
- Weights: 400 and 500 do the work, 600 for rare emphasis. A heading that needs 800 means the scale is wrong.
- Set `text-wrap: balance` on `h1`-`h3` and check that the last line is not one orphaned word.

## 5. Color

Components reference semantic tokens, never raw hex:

```css
:root {
  --bg: #FBFAF7;
  --surface: #FFFFFF;
  --surface-2: #F3F1EC;
  --text: #17150F;
  --text-muted: #6B675C;
  --border: rgb(23 21 15 / 0.10);
  --accent: #1F5C4A;
  --accent-ink: #FFFFFF;
}
```

- Contrast: 4.5:1 for text below 24px, 3:1 for large text and for control borders that must be perceivable. Compute it in the console; do not judge by eye.
- The accent does one job: the primary action, the current selection, or one figure. Five accent moments means there is no accent.
- A dark theme takes depth from surface steps and hairlines. Shadows on dark surfaces read as smudges.
- Color never carries meaning alone. Pair a status with a word or a shape.
- Every token pair ships checked in both themes when both exist. A palette that only works light is half a palette.

## 6. CSS that does not fight itself

- Keep specificity flat: one class per rule, no IDs, no element selector carrying layout, descendant chains no deeper than two.
- The classic cancellation: `.section { padding-block: 96px }` plus a later `section { margin-block: 32px }`. Different properties, so both apply, and the gap becomes 128px. The same failure in one property: `.card .title` and `.title` both set `font-size`, and the longer chain wins silently.
- Put resets in `@layer base` and components in `@layer components`, so a reset can never outrank a component.
- Zero `!important` outside the reduced-motion override in section 9. If a declaration needs it, the selector is wrong; fix the selector. Check with `grep -c '!important' styles.css`.
- Prefer `gap` in flex and grid, and `padding-block` on sections, over stacked margins. Margin collapse merges two 24px gaps into one and the rhythm breaks where you least expect it.
- One property, one owner. If a block's padding is set in three rules, delete two.

## 7. Responsive, measured

Two required viewports: `1440x900` and `390x844`. Screenshot both and inspect the render, not the stylesheet.

- No horizontal overflow: `document.documentElement.scrollWidth <= window.innerWidth` at both sizes. Check `document.body.scrollWidth` too.
- Usual causes: `100vw` with a visible scrollbar, a fixed-width child, `min-width` on a grid track, an unbreakable string (a URL, a long email), a negative margin faking a bleed.
- Grid children shrink only with `minmax(0, 1fr)`. A bare `1fr` refuses to go below content width.
- Display sizes use `clamp()`. Do not step every heading at every breakpoint.
- Tap targets at least 44x44 with 8px between them. Inputs at 16px minimum on mobile, or iOS zooms the page on focus.
- Reflow order equals reading order. Nothing moves to a position that only makes sense visually.

## 8. Verify computed, not declared

Declared CSS is a claim. The cascade decides what ships.

```bash
curl -s http://localhost:5173/styles.css | grep -n -- '--space-6'
```

- `getComputedStyle` returns the value after the cascade, inheritance, and `clamp()`:

```js
const s = getComputedStyle(document.querySelector('.hero'));
console.log(s.paddingBlockStart, s.fontSize, s.borderRadius, s.color);
```

- `getBoundingClientRect()` returns layout truth. Use it for the content column, the hero height, and anything you suspect of overflowing.

```js
const r = document.querySelector('.content').getBoundingClientRect();
console.log(r.width, r.x, document.documentElement.scrollWidth, innerWidth);
```

- Confirm the font loaded: `document.fonts.check('16px "Family Name"')`. A fallback face changes every measurement on the page.
- When a value surprises you, read the winning rule in devtools. A shorthand is usually resetting what you set.

## 9. Motion

- Animate `transform` and `opacity`. `clip-path` and `filter` are allowed for a single reveal. Never animate `width`, `height`, `top`, `left`, or margins: they trigger layout and stutter on weak devices.
- One orchestrated moment per page, named in the plan.
- Feedback 120-180ms, entrances 300-500ms, one easing curve such as `cubic-bezier(.22, 1, .36, 1)`. Never `ease-in` on an entrance, never `transition: all`.
- Action-triggered motion shows what changed and where it came from: a row expands from its own edge, a panel slides from its trigger.
- `prefers-reduced-motion: reduce` removes transforms and keeps opacity, or removes both. Content must be visible at rest; never ship `opacity: 0` as the initial state without a no-motion fallback.

```css
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after {
    animation-duration: .01ms !important;
    transition-duration: .01ms !important;
  }
}
```

## Red flags

| Thought | Reality |
|---|---|
| "It looks right" | Measure it. `getBoundingClientRect` disagrees with impressions. |
| "The CSS says 24px" | `getComputedStyle` says what won. Read that value. |
| "I'll add `!important`" | The selector is wrong. Fix the selector. |
| "It has media queries, so it is responsive" | `scrollWidth` at 390 is the test. Media queries are not. |
| "It looked fine at 1280" | The required sizes are 1440x900 and 390x844. |
| "`transition: all` is convenient" | It animates layout properties and drops frames. |
| "The font is loaded" | `document.fonts.check` returns a boolean. Ask it. |
| "The margin is 32px" | Collapse may have merged it with the next one. Measure both rects. |

## Verification

- `curl` output quoted, showing the changed token in the served file.
- `getComputedStyle` output for padding, font size, radius, and color, each matching a token.
- `document.documentElement.scrollWidth === innerWidth` at 1440x900 and at 390x844.
- Screenshots at both sizes, inspected, with one named defect fixed per pass.
- `grep -c '!important'` returns 0 outside the reduced-motion block.
- A reduced-motion render shows every element visible.
- `document.fonts.check` returns true for each declared family.
