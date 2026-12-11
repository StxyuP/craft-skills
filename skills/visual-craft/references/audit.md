---
name: audit
description: "Audit UX, accessibility, and performance with severity and a verdict."
license: MIT
metadata:
  author: stx
---

# Audit an interface

Use when critiquing a built interface before ship: UX heuristics, accessibility, and performance, with
findings a developer can act on.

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
| "Correctness passes, so it ships" | Beauty is a separate gate from correctness. Run the render-inspect-fix loop before GO; a plain read after the loop is ITERATE, not GO. |
| "The report says GO on all counts" | Cross-check every quoted number against computed styles and screenshots. Agents miscount hues, chroma, and type scale steps; a report matching its own claim may still be wrong. |

## Verification

- The report names the build (commit or file), both viewports, and exactly one verdict.
- Every `BLOCKER` and `CONFLICT` carries a coordinate and an evidence line another person can re-run.
- `lh-a11y.json` and `lh-perf.json` exist, and each quoted audit name appears in them.
- The keyboard walk was performed, not assumed: at least one screenshot shows a visible focus ring.
- Beauty iteration gate: after all `BLOCKER` and `CONFLICT` are resolved, run the render-inspect-fix
  loop at both breakpoints before issuing `GO`. One pass always; if a screenshot still reads plain,
  flat, or empty, keep looping (two or more passes) until it stops reading plain. Each pass is logged.
  A plain read after the loop is an `ITERATE` with named deficits, never a `GO`. A counted-pass page
  that still feels flat needs structure (rhythm, b-roll, texture), not another hue.
