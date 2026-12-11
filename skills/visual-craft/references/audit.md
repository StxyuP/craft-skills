---
name: audit
description: "Audit UX, accessibility, and performance; strip AI-looking surface in ten ordered passes."
license: MIT
metadata:
  author: stx
---

# Audit an interface

Use when critiquing a built interface before ship: UX heuristics, accessibility, and performance, with
findings a developer can act on. When an existing screen works but reads as generated, the audit verdict
sets how far sec. 8 below may touch it, then run the unslop passes there.

## 1. Fix the frame before looking

- Record the target: URL plus commit, or the file path plus its build. An audit of an unknown build
  is an opinion.
- Capture at `1440×900` and `390×844`. Add the app's own breakpoint when it differs.
- Name the surface: Operate, Read, Persuade, or Experience. A dashboard judged as a landing page
  produces the wrong findings.
- Read the brief or ticket first and quote the sentence the interface must satisfy. No brief means the
  spec axis is absent; state that in the report.
- Do not fix while auditing. Collect, then rank. A screenshot taken after a fix no longer matches the
  report.

## 2. UX heuristics

Walk the primary task once as a new user, then again as a returning user. Write findings, not scores.

| Heuristic | Check | Finding when |
|---|---|---|
| Clarity | Can a first-time user name the screen's purpose from the H1 and the primary button alone? | The screen needs the nav or a tooltip to explain itself. |
| Feedback | After each action, is there a visible change within 100 ms and a settled state within 1 s? | A click produces no response, or a spinner replaces the whole page. |
| Error prevention | Is every destructive action guarded by a confirmation that names the object, or by undo? | Delete fires on one click with no undo. |
| Error recovery | Does each error say what happened, where, and the next action? | "Something went wrong", or one error at the top of a long form. |
| Consistency | Do the same component and the same word mean the same thing on every screen? | "Save" on one page, "Update" on the next, same behavior. |
| Efficiency | Can a repeat user finish in fewer steps than the first-time path? | Every visit replays onboarding or re-asks for known data. |

Also check: hover-only affordances, touch targets under `44×44 px`, and horizontal scroll at `390 px`.

## 3. Accessibility pass

Run the machine checks, then do the two things machines miss: keyboard and focus.

```bash
npx -y @axe-core/cli http://localhost:3000 --exit
npx -y lighthouse http://localhost:3000 --only-categories=accessibility \
  --output=json --output-path=./lh-a11y.json --chrome-flags="--headless"
```

| Check | Method | Pass condition |
|---|---|---|
| Keyboard path | `Tab` from the URL bar to the last control, then `Shift+Tab` back. | Every interactive element is reachable, in visual order, with no trap. |
| Visible focus | Screenshot each focused control. | A ring or outline shows on every one, at 3:1 against the adjacent color. |
| Contrast | Read `getComputedStyle(el).color` and `.backgroundColor`. | Body text ≥ 4.5:1; text ≥ 24 px (or ≥ 18.66 px bold) ≥ 3:1. |
| Labels | Read the accessible name in the a11y tree. | Every input has a visible label; every icon-only button has a name. |
| Reduced motion | Set `prefers-reduced-motion: reduce` in DevTools rendering. | No parallax, autoplay, or transform animation survives. |
| Semantics | Read the DOM outline. | Landmarks, headings in order, `button` for actions, `a` for navigation. |
| ARIA | Search for `role=` and `aria-`. | ARIA appears only where a native element cannot do the job. |

A `<div role="button" tabindex="0">` without key handlers is a BLOCKER. Replace it with `<button>`.

## 4. Performance pass

Measure on a throttled connection, not on localhost alone.

```bash
npx -y lighthouse http://localhost:3000 --only-categories=performance \
  --output=json --output-path=./lh-perf.json --chrome-flags="--headless"
```

| Budget | Threshold | Evidence |
|---|---|---|
| LCP | ≤ 2.5 s on mobile | `lh-perf.json` → `audits.largest-contentful-paint.numericValue` |
| CLS | ≤ 0.1 | `audits.cumulative-layout-shift.numericValue` |
| INP | ≤ 200 ms | CrUX field data, or a trace of long tasks when field data is absent |
| Hero image | ≤ 300 KB, `srcset` at 1× and 2× | `Content-Length` in the network panel |
| Total image weight | ≤ 1 MB per page | network panel filtered to Img |
| Fonts | ≤ 2 families, ≤ 4 files, `font-display: swap` | `@font-face` blocks in the built CSS |
| Layout thrash | No forced reflow inside a loop | Performance trace: "Layout" bars stacked inside one script |

A CLS above 0.1 gets its element list from `audits.layout-shift-elements`, not from a guess.

## 5. Write the finding

Two or three lines each: what is wrong, where, and the proof. Add a fix line when the remedy is not
obvious. No praise, no tour of the page.

```
BLOCKER  .checkout-total   — text #9A9A9A on #FFFFFF resolves to 2.8:1.
         evidence: getComputedStyle values + ratio calc; screenshot 390-04.png
         fix: use --text-muted (4.6:1) or darken the surface.

CONFLICT hero              — brief line 12 asks for one action per screen; build ships three CTAs.
         evidence: brief line 12 vs screenshot 1440-01.png

DRIFT    Button.tsx:88     — hover hard-codes #2563EB; tokens.css defines --action-hover: #1D4ED8.
NOTE     /settings         — "Save" and "Update" label the same action on two screens.
```

Coordinates are a selector, a `file:line`, or both. Evidence is a screenshot path, a computed value,
or a named line from the axe or Lighthouse JSON. "Looks low contrast" is not evidence.

## 6. Severity

| Severity | UI meaning |
|---|---|
| `BLOCKER` | A task cannot be completed, or a user is excluded: keyboard trap, 2.8:1 body text, dead submit. |
| `CONFLICT` | Brief and build disagree, or two screens state different rules. Someone must decide. |
| `DRIFT` | Works, but leaves the system: raw hex in a component, off-scale spacing, a fourth button style. |
| `NOTE` | Polish: wording, alignment, a missing hover state. |

## 7. Verdict

| Verdict | Condition |
|---|---|
| `GO` | No BLOCKER, no CONFLICT, and every DRIFT is listed as a follow-up with an owner. |
| `ITERATE` | Fixes are named and local: a BLOCKER with a known fix, or DRIFT confined to one component. |
| `RETHINK` | Structure fails the task: the primary action is off the first screen, or the flow demands a step the brief never asked for. |
| `KILL` | The direction is wrong for the surface: a Persuade hero on an Operate screen, or a rebuild costs less than the fix list. |

One verdict per report. Two verdicts mean the report has two targets; split it.

## 8. Unslop: strip the generated look

Use when an existing interface works but reads as generated, and the fix is craft rather than a rebuild.
Keep the product: sections, features, copy facts, and order stay; every size, color, word, and image
becomes a decision. Work one pass across the whole screen before starting the next. Spacing comes
first because rhythm changes how everything else reads; copy comes before type and layout because
word count decides size and position; visuals and motion come last because they should fit a screen
that already works without them.

### Decide how far to go

Audit first (secs. 1-7), then pick one row. The verdict decides how much of the screen you may touch.

| Verdict | Test | What it permits |
|---|---|---|
| Heavy | tells in most passes, or one tell repeated across the screen | the full ten passes, including layout and visuals |
| Light | a few tells on an otherwise designed screen | only the passes that found something; keep the palette, type, and layout, and put bigger ideas in the report as suggestions |
| None | nothing survives an honest audit | no edits. Name two refinements with exact values and stop. A clean screen is a result. |

Never change a good screen to make it different. Never swap one trend for another: glass, grain, noise, neon, and bento grids are the same move as the gradient you removed.

### Pass 0: Direction
Write five lines from the product, not from a trend.
| Line | Content |
|---|---|
| Product | What it does and for whom, in one plain sentence |
| Character | Three concrete words: `calm, exact, slightly warm` |
| World | The place or material it belongs to: paper and ink, instruments and night shifts, maps and window light |
| Moment | One or two places that earn richness: a rendered object, a chart drawn with care, a real photograph |
| Signature | One small detail only this product would have: a route line, keycaps, a live status dot |
`Clean`, `modern`, `minimal`, `sleek`, and `premium` are banned as character words; they describe every template. Every later pass cites these lines. A change that traces to none of them is taste, not direction.
Keep a real brand: a logo, a color, or a typeface the client chose stays, and the direction builds around it. A violet gradient and a sparkle inside the logo are slop even when they are official.

### Pass 1: Spacing
**Look for:** `13px`, `18px`, `22px`, `30px`; rows of different heights in one list; a group whose inner gap equals the gap between groups; icons that miss a shared left edge; a sidebar where labels drift by 2px.
**Fix:** snap every margin, padding, gap, and fixed height to `4 8 12 16 24 32 48 64 96`. Two pixels is allowed only to optically center a glyph. Same thing, same size: every row in a list shares a height, every card in a row shares padding. Space inside a group is at most half the space between groups. Padding follows density: compact panels 16, cards 20-24, page edges 24-32. Navigation rows 32-36 tall with 2-4 between them, and a section label 24 below the block above and 8 above its own items.
**Do not break:** optical centering that needs 1-2px, a 1px hairline, a 44px tap target that would fall below the minimum, a control whose height is set by its content.

### Pass 2: Color
**Look for:** hue gradients on surfaces, gradient text, colored glows, colored shadows, radial washes behind content, five accents, borders at 20% opacity, a different blue for each link state.
**Fix:** one neutral ramp, tinted toward the world from pass 0. Three text roles: primary, secondary, muted. One accent, used rarely: the primary action, the selection, one figure. Borders are the text color at 6-10% opacity. Shadows are neutral, small, and only on light surfaces. A gradient is allowed only as a tone step inside one hue, `#2B2B2B` to `#1F1F1F`, never from one hue to another.
**Do not break:** semantic colors that carry meaning. Tone down an error red, keep it red. A real brand color becomes the accent and leaves the surfaces.

### Pass 3: Icons
**Look for:** an emoji where an icon belongs, two icon families on one screen, 20px next to 16px, a 2px stroke next to a 1.5px one, icons in tinted rounded boxes, an icon above every card title, icons with their own colors.
**Fix:** one family, the one the project already loads, otherwise lucide. One size, 16 or 18px, one stroke, 1.5. Icons take the color of their text role. Fix the icon box width and the gap to the label at 8-10px so labels align down the page. Delete icons that add nothing.
**Do not break:** an icon-only button keeps its accessible name (`aria-label` or screen-reader text); icons in a toolbar or an action menu; an icon that carries meaning the text does not.

### Pass 4: Copy
**Look for:** eyebrows above headings, `NEW` / `PRO` / `AI` / `Beta` badges, a subtitle under every heading, `Learn more` and `Click here`, exclamation marks, `Welcome back, [name]!`, status strings joined with middle dots, helper text that narrates the obvious, claims with no source.
**Fix:** delete the eyebrow; the heading names the section. Delete any badge that is not bound to real state. Name the destination in a link: `Read the pricing guide`, not `Learn more`. Sentence case. One fact per status line, with its comparison: `+12% vs last month`. Empty states and errors say what happened and what to do next, in one or two sentences. Labels stay short: `Search`, not `Search anything...`.
**Do not break:** legal text, a badge the product genuinely tracks, a status bound to a value. When cut text was the only accessible name, move it into `aria-label`. Every field keeps a visible label.

### Pass 5: Type
**Look for:** three or more families, six sizes inside a 4px range, headings at 700-900, gradient text, italic for emphasis, ALL-CAPS labels with wide tracking, negative tracking on 12px text, two competing heading scales.
**Fix:** two families, one interface face plus at most a mono or a display partner. Use the named type scale in `references/richness.md` sec. 3 (ratio 1.333 from 19px, six steps). Weights 400 and 500, 600 rare. Hierarchy from size and color, not weight. Sentence case everywhere. `tabular-nums` on figures, one number format across the screen. Tracking only on display sizes, `-0.01em` to `-0.03em`.
**Do not break:** a brand face that is genuinely the brand, a mono used for code, tabular figures inside tables.

### Pass 6: Layout
**Look for:** everything centered and stacked, a row of equal-width cards each holding the same kind of content, a dashboard squeezed into a 720px column, a 50/50 hero with a stat strip under it, left edges that do not line up, one orphan card alone on a row.
**Fix:** one left edge; measure the `x` of each block and make them agree. Set the grid from the content: two or three columns sharing one 24-32px gutter, and a 12-column grid only where the content genuinely spans unevenly. Replace the split hero with an asymmetric split or a full-width scene and put the product view below it. A dashboard fills the viewport: sidebar 240-280, content fluid and capped near 1440-1600. Vary card widths by what they hold: three compact figures above one wide chart, not three equal boxes. One section gap for the whole page.
**Do not break:** section order, the information architecture, anchors and URLs, the content itself.

### Pass 7: Details
**Look for:** one radius on everything, pills around non-interactive labels, shadows on flat cards, a 2px border next to a 1px one, cards nested inside cards, focus rings removed for looks, hover on every card, a glowing active state.
**Fix:** nested radius, inner equals outer minus the padding between them, never below 4. Controls 8-10, cards 12-16, panels 14-20. One border weight. A shadow only where an element truly floats. Active state is a surface step plus a hairline, not a glow. Focus ring 2px with 2px offset, visible on every interactive element. Hover and focus stay inside the palette.
**Do not break:** focus visibility, disabled states, table row states that must stay distinguishable (header, selection, hover).

### Pass 8: Visuals
**Look for:** glossy blobs, orbs, floating cubes, mesh gradients, stock photographs of people at laptops, a gray box labeled `image`, an emoji standing in for a hero.
**Fix:** a scene from the world in pass 0, generated wide with calm empty space where the text sits, or a product view built in code with plausible data. Put one moment of richness inside it: a rendered object, a chart drawn with care, a real material. One light direction and one palette across the set.
**Do not break:** real product screenshots if they are real, and the truth of what the product does. A mock that invents a feature is a new claim.

### Pass 9: Motion
**Look for:** `animate-pulse` on things that are not live, `transition: all`, `hover:scale` on cards, a fade-and-slide on every section, parallax, a looping glow, bouncy springs.
**Fix:** keep one moment for the page and remove the rest. Action-triggered motion stays: a row expands, a plan opens, a number tweens, a save confirms. Hover is a color or surface change in 120-160ms. One entrance on load, 300-500ms. Name the properties: `transition: color, background-color, transform`.
**Do not break:** a loading indicator that is genuinely loading, a live status dot the product needs (keep it, slow the pulse), `prefers-reduced-motion`, content visible at rest.

### Before and after

- Capture `before-1440.png` and `before-390.png` before touching anything, at `1440x900` and `390x844`.
- Capture the same two frames after the last pass, at the same scroll position, with the same data.
- Put them side by side and name three differences a stranger could see. Fewer than three means the passes did not land.

### No-regression check

- Every section is still present, in the same order.
- Every link, button, and form field still exists with its `href` or handler.
- Every input keeps a visible label; every icon button keeps a name.
- No invented facts: every number and claim in the copy exists in the source.
- Contrast equal or better, focus ring visible, reduced motion honored.
- `document.documentElement.scrollWidth === innerWidth` at 390.

## Red flags

| Thought | Reality |
|---|---|
| "axe passed, so it is accessible" | axe covers a subset of WCAG. The keyboard walk covers the rest. |
| "Contrast looks fine to me" | Read the two computed colors and compute the ratio. Eyes adapt; numbers do not. |
| "The reviewer says the text looks low-contrast" | Compute the ratio before changing it. A vision model can false-positive on small muted text; a measured 5.07:1 passes. |
| "Lighthouse scored 95, ship it" | The score is a weighted average. Read the failing audits by name. |
| "The focus ring is ugly, I removed it" | Removing it is a BLOCKER. Restyle it, keep it visible. |
| "The animation is short, reduced motion can wait" | Vestibular triggers do not scale with duration. Honour the media query. |
| "I fixed a few things while auditing" | Then the screenshot no longer matches the report. Audit first, fix after. |
| "Mobile is the same layout, smaller" | Measure at `390 px`. Overflow, tap targets, and thumb reach all change. |
| "Correctness passes, so it ships" | Beauty is a separate gate from correctness. Run the render-inspect-fix loop in `references/richness.md` sec. 8 before GO; a plain read after the loop is ITERATE, not GO. |
| "The report says GO on all counts" | Cross-check every quoted number against computed styles and screenshots. Agents miscount hues, chroma, and type scale steps; a report matching its own claim may still be wrong. |
| "The screen needs a direction, but the brand already has one" | A gradient and a sparkle are not a brand. Build the direction and keep the logo. |
| "I'll fix the colors first, they are the loudest" | Spacing changes how the colors read. Do it in order. |
| "Rewriting the copy is out of scope" | Copy is the design. A template sentence keeps the template. |
| "It looks much better now" | Better is not a check. Name three visible differences and the contrast values. |

## Verification

- The report names the build (commit or file), both viewports, and exactly one verdict.
- Every `BLOCKER` and `CONFLICT` carries a coordinate and an evidence line another person can re-run.
- `lh-a11y.json` and `lh-perf.json` exist, and each quoted audit name appears in them.
- The keyboard walk was performed, not assumed: at least one screenshot shows a visible focus ring.
- Beauty iteration gate: after all `BLOCKER` and `CONFLICT` are resolved, run the render-inspect-fix
  loop in `references/richness.md` sec. 8 before issuing `GO`: one pass always, then keep looping
  until the screenshot stops reading plain. A plain read after the loop is an `ITERATE` with named
  deficits, never a `GO`. A counted-pass page that still feels flat needs structure (rhythm,
  b-roll, texture), not another hue.
- Unslop run: ten passes recorded, each with what changed and the direction line it serves; before and
  after screenshots at `1440x900` and `390x844` inspected side by side, with three visible differences
  a stranger could name.
- `grep -rE 'transition: all|animate-(pulse|ping)|text-transform: uppercase' src` returns only explained
  exceptions; no emoji remains in interface chrome; each surviving icon is one family, size, and stroke.
- Contrast measured for body text, muted text, and the accent pair; all pass 4.5:1 or are listed as
  exceptions. The no-regression list ran, and every item passed or is written down with its owner.
