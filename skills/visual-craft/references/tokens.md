---
name: tokens
description: "Define design tokens and a DESIGN.md that components consume."
license: MIT
metadata:
  author: stx
---

# Author design tokens

Use when a project needs one source of truth for color, type, space, radius, shadow, and motion, or
when a token set has drifted away from the components that read it.

## 1. Two layers, one direction

- **Primitive**: a raw value with no job. `--clay-600: #B8422E`. Components never read these.
- **Semantic**: a role pointing at a primitive. `--action-primary: var(--clay-600)`. Components read
  only these.
- Depend one way: semantic → primitive. A primitive that references a semantic token is a cycle; break
  it before adding anything else.
- Component tokens (`--button-bg`) are allowed only when no global role fits. Promote one to a
  semantic token at its second reuse.

## 2. Taxonomy

| Family | Tokens | Shape | Rule |
|---|---|---|---|
| Color | `--<hue>-<step>` primitives; `--surface-*`, `--text-*`, `--border-*`, `--action-*`, `--focus-ring` semantics | hex or `oklch()` | ≤ 12 primitives per hue; every semantic maps to one |
| Type family | `--font-sans`, `--font-serif`, `--font-mono` | stack ending in a generic | ≤ 2 families per page |
| Type size | `--text-xs` … `--text-3xl` | rem | Ratio between 1.2 and 1.333; body at `1rem` |
| Line height | `--leading-tight`, `--leading-body`, `--leading-loose` | unitless | 1.1–1.25 display, 1.5–1.6 body |
| Weight | `--weight-regular`, `--weight-medium`, `--weight-bold` | 400 / 500 / 700 | ≤ 3 weights loaded |
| Tracking | `--tracking-tight`, `--tracking-normal`, `--tracking-caps` | em | Negative only above 24 px; positive only for caps |
| Space | `--space-1` … `--space-12` | rem, 4 px step | Every padding and gap comes from the scale |
| Radius | `--radius-sm`, `--radius-md`, `--radius-lg`, `--radius-full` | px or rem | 3–4 steps; nested corners step down one |
| Shadow | `--shadow-1`, `--shadow-2`, `--shadow-3` | full value, color from a token | ≤ 3 levels, each tied to an elevation meaning |
| Motion duration | `--duration-fast`, `--duration-base`, `--duration-slow` | ms | 100–150 / 200–250 / 300–400; exits one step faster |
| Motion easing | `--ease-out`, `--ease-in-out`, `--ease-spring` | `cubic-bezier()` | No `linear` outside progress and opacity loops |

Bundle the type properties into role tokens: `--type-body: 400 1rem/1.55 var(--font-sans)`. Set once,
and components stop repeating three declarations.

## 3. Naming rules

| Rule | Pass | Fail |
|---|---|---|
| Name the role, not the pigment | `--color-danger` | `--color-red` |
| No value in the name | `--space-3` (third step) | `--space-16px` |
| No component names in global tokens | `--action-primary` | `--navbar-button-bg` |
| State is a suffix | `--action-primary-hover` | `--action-hover-primary` |
| Steps are ordinal, not t-shirt | `--space-1..12`, `--text-xs..3xl` | `--space-small`, `--space-big` |
| Dark mode keeps the names | `--surface-raised` in both themes | `--surface-raised-dark` |

The test: swap the palette and no component file changes.

## 4. One source, two exports

Keep one owner: the YAML frontmatter of `DESIGN.md`. Generate everything else from it.

```bash
node scripts/build-tokens.mjs                 # DESIGN.md frontmatter -> tokens.css + tokens.json
git diff --exit-code tokens.css tokens.json   # CI fails when an export is stale
```

```css
:root {
  --clay-600: #B8422E;                 /* primitive */
  --action-primary: var(--clay-600);   /* semantic */
}
[data-theme="dark"] {
  --action-primary: var(--clay-400);   /* semantic only */
}
```

- Both generated files carry a header naming `DESIGN.md` and the generator. A hand-edited export is a
  DRIFT; regenerate it.
- `tokens.json` uses DTCG shape (`$value`, `$type`) so other tools read it without a custom parser.
- Load the token CSS in the first stylesheet, before component CSS. Late tokens produce a flash of
  unstyled values.

## 5. DESIGN.md

`DESIGN.md` holds the tokens plus the reasoning a component author needs. YAML frontmatter carries the
normative values; the body explains when to use them.

| Section | Contents | Check |
|---|---|---|
| Palette | Every color token, its job, and its contrast pair | Each text token states its background and ratio |
| Type scale | Family, size, line-height, weight, tracking per role | Specimen rendered at 1440 px and 390 px |
| Spacing | The scale plus the rhythm rule (section gap, card padding) | No component uses a value off the scale |
| Components | Button, input, card, nav: the tokens each consumes, per state | Hover, focus, active, disabled all named |
| Do / Don't | Two columns, concrete: `Do: one primary action per view` | Every line names a token or a count |
| Accessibility notes | Contrast floor, focus style, motion policy, target size | Numbers, not adjectives |

Validate before handing the file over:

```bash
npx -y @google/design.md lint DESIGN.md                 # structure, refs, contrast
npx -y -p @google/design.md designmd lint DESIGN.md     # Windows: avoids the .md bin collision
```

Fix every `broken-ref` error and `contrast-ratio` warning before returning the file. Export only after
lint passes.

## 6. Validation rules

| Rule | Failing check | Fix |
|---|---|---|
| No raw color in components | `grep -rnE '#[0-9a-fA-F]{3,8}\|rgb\(\|hsl\(' src/components` returns a hit | Use the semantic token |
| Every token used | Token names minus `grep -rho 'var(--[a-z0-9-]*' src` leaves orphans | Delete the orphan or wire it |
| Dark mode via semantics | The `[data-theme="dark"]` block redefines a primitive | Move the override to the semantic layer |
| Contrast documented | A text/background pair has no recorded ratio | Compute it, record it, fix any pair below 4.5:1 |
| No magic numbers | `grep -rnE '(margin\|padding\|gap): *[0-9]+px' src` hits outside the token file | Snap to the nearest space step |
| Motion is tokenised | A `transition` uses a literal `0.3s` or `ease` | Use `--duration-*` and `--ease-*` |

The orphan check is the one people skip. An unused token is dead weight or a component that bypassed
the system; both are findings.

## Red flags

| Thought | Reality |
|---|---|
| "I'll add a token when a second component needs it" | The second component is the deadline. Add it then, not after the third copy. |
| "This one hex is a one-off" | Grep counts one-offs. Twelve of them are the system now. |
| "Dark mode is an inverted palette" | Inversion breaks photos, shadows, and contrast pairs. Override semantics only. |
| "Editing the generated CSS is faster" | The next build overwrites it. Edit the source, regenerate. |
| "More tokens means more control" | Every token is a decision someone must make. Cap the scale. |
| "T-shirt sizes read better" | `--space-lg` hides the ratio; ordinal steps keep the arithmetic visible. |

## Verification

- `node scripts/build-tokens.mjs && git diff --exit-code tokens.css tokens.json` exits 0.
- The raw-color grep over `src/components` returns nothing.
- Every `var(--…)` in `src` resolves to a name defined in `tokens.css`, and every defined semantic
  token appears at least once in `src`.
- `npx -y @google/design.md lint DESIGN.md` exits 0 with no `broken-ref` or `contrast-ratio` findings.
- A dark-mode screenshot at 1440×900 shows the same component names with different resolved values.
