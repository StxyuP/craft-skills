---
name: direction
description: "Choose a visual direction from the subject, then pressure-test it."
license: MIT
metadata:
  author: stx
---

# Set the direction

Use when a brief is open enough that several looks could fit, and the page needs the one that belongs to this subject.

A direction is not a mood. It is a small set of decisions, written down before code, that another designer could follow and reproduce the same page. Two passes: write it, then attack it for genericness.

## 1. Read the subject first

Four inputs decide more than any trend. Answer them in writing, one line each.

| Input | Question | What it decides |
|---|---|---|
| Industry | What business is this, and what do its artifacts look like? | density, register, how much chrome the page can carry |
| Materials | What is the thing made of: paper, glass, steel, soil, film, solder? | palette, radius, weight, texture |
| Vernacular | Which words, marks, and formats does the trade use: gauge faces, ledger rules, ticket stubs, spec sheets, lab labels? | type, rules, numbering, icon set |
| Audience | Who uses this, in what posture and light: standing on a platform, at a desk for six hours, on a phone in a truck? | scale, contrast, tap size, tone |

- Name one material and one vernacular artifact per project. If you cannot, you have not read the subject yet; ask or research before designing.
- A dashboard for night-shift operators and a toy for eight-year-olds share no visual decisions. If your plan would fit both, it came from habit.
- If the brief names no subject, name one concrete subject yourself and confirm it before building.
- The brief's own words win. If it asks for cream, serif, and clay, deliver exactly that. The fingerprints in section 4 apply only to axes the brief leaves free.

**Free axes.** List what the brief fixes (palette, type, density, tone) and what it leaves open. Spend the open axes deliberately. A brief that fixes nothing is asking you to decide, not to default.

**References.** Collect two or three screens from adjacent trades and write one line each on what you take: composition, density, a type pairing, a way of handling a table. Take structure, never surface, and never a competitor's layout wholesale. A reference you cannot describe in one line is a mood board, not evidence.

## 2. Pass one: write the compact plan

Five lines, in this shape, before any markup:

```
subject    a wine importer's spring release, for restaurant buyers
palette    ink #1A1712  paper #F6F1E6  bottle #2E4A34  wax #8C2F1E  straw #C8A96A
type       display <serif> 500, 56-96px / body <sans> 400, 17px / figures tabular
layout     ledger: left-aligned masthead, then a ruled table of wines; no cards
principles
- reads like the printed allocation sheet the buyer already receives
- every wine is one row, and the price sits in a fixed right column
- color appears only in the bottle photograph and the allocation bar
```

- **Palette**: 4-6 named hex values. Name them by material, not by hue: `bottle`, `wax`,
  `straw`, not `green-700`. Cover a ground, one surface, one text color, one accent, and at most
  one supporting tone. Then state the temperature in one word (`warm paper`, `cold steel`) and
  check the spread: if every hex lands in one 30-degree hue bin, the plan is plain by construction
  and no amount of spacing will save it. A warm ground with a cool accent is the cheapest way to
  a page that has a temperature.
- **Type**: name the families, their roles, and the sizes that matter. Two families maximum; a third only for code or data.
- **Layout**: one sentence plus two or three ASCII wireframes to compare. Label each by its organizing idea, not by `option 1`. State the alignment: left for reading, centered only for one or two short lines, justified never.
- **Principles**: three to five lines that would be false on another project. `Generous whitespace` is true everywhere and therefore says nothing. `Prices right-aligned in a fixed column so a buyer can scan a page of them` is a decision.

```
A masthead                B split                    C index
┌──────────────┐          ┌────────┬─────────┐       ┌────┬──────────────┐
│ wordmark     │          │ h1     │         │       │ 01 │ wine     £   │
│ ──────────── │          │ 2 lines│  plate  │       │ 02 │ wine     £   │
│ h1           │          │ [action│         │       │ 03 │ wine     £   │
│ sub    [act] │          └────────┴─────────┘       └────┴──────────────┘
└──────────────┘
```

## 3. Pass two: attack the plan

Four tests, in this order, each written down.

1. **Substitution.** Swap the subject for a neighbour in the same category (roaster to bike shop, clinic to law firm) and reread. Any block that still reads as true was a category reflex; rewrite it.
2. **Blind plan.** Write the plan you would produce for the same prompt with no brief at all. Compare line by line. Matches are defaults. Revise each one, or justify it with a fact from section 1.
3. **Evidence.** Every principle cites an input from the table. A principle with no citation is a mood.
4. **Brief fit.** Re-read the brief sentence by sentence and point each requirement at the plan line that satisfies it. A requirement with no line is a hole; a plan line with no requirement is decoration.

Record the outcome in a revision log, in the plan file:

```
revised  palette   dropped the clay accent #D97757 for bottle green #2E4A34;
                   clay is the reflex on any warm brief, and the glass is green
revised  layout    replaced three feature cards with one ruled table;
                   buyers compare prices across rows, not across boxes
kept     type      high-contrast serif display; the client's labels already use it
```

- At least one entry. A plan that survived all four tests unchanged is either exceptional or unexamined; say which.
- Name the default you removed, not the improvement you made. `Removed the reflex` is checkable; `made it warmer` is not.

## 4. Fingerprints to refuse

These are the shapes generated pages fall into regardless of subject. Each is legitimate for some brief; none is legitimate as a default. When the brief leaves an axis free, do not spend that freedom here.

| Fingerprint | Concrete values | Legitimate when |
|---|---|---|
| Warm paper, serif, clay | `#F4F1EA` ground, high-contrast serif display, `#D97757` accent | the brief is about paper, food, or craft and the values came from the client's material. Shift at least one of the three. |
| Near-black plus one acid | `#0B0B0B` to `#111111` ground, `#C6F24E` or `#FF4D2E` accent, `#262626` hairlines | the product is a console, a dev tool, or a night instrument. Take the accent from the product's own signal. |
| Broadsheet | 1px `#E3E0D8` rules, `border-radius: 0`, three or four dense columns, 11px captions | the content is a dated feed of items that deserve equal weight |
| SaaS card kit | every block an identical `16px` card, `box-shadow: 0 1px 3px rgba(0,0,0,.1)`, a `linear-gradient(135deg, ...)` wash | almost never. Cards are a grouping shortcut for content with no natural structure. |
| Template chrome | `.12em` tracked ALL-CAPS eyebrows, `A · B · C` meta strings, `WORD — fragment` labels, `#0B0B0B` standing in for black, mono micro-labels, `→` on buttons | the product's own interface uses them: CLI docs, a terminal, a spec sheet |

## 5. Typographic tells

These treatments read as generated whatever the palette.

- **One accented word.** A single word in italic, bold, or a second color inside a headline. Set the headline in one weight and one color, or give the accent a job: a figure in the display face, a verb at a different size. Decoration is not a job.
- **All-caps labels.** `text-transform: uppercase` with `letter-spacing: .1em` at 11-12px. Use sentence case at 12-13px, weight 500, and separate with space rather than case.
- **Eyebrows.** A small label above a heading: `ABOUT`, `HOW IT WORKS`, `THE PROCESS`. Delete it; the heading already says what the section is. Keep a label only when it names a state or a column (`Overdue`, `Q3`).
- **Numbered markers** (`01 / 02 / 03`) only when the content is a real sequence: steps, a timeline, ranked results. Three feature cards are not a sequence.

## 6. Open with the subject

The first screen shows the most distinctive object or moment in the subject's world, in whatever form carries it best: a headline, a plate of photography, a live demo, a specimen, a table of real data, an object at full bleed.

- The big number, small label, and gradient accent is the default opening. Use it only when the number is the product's actual claim and the label is not a placeholder.
- The 50/50 split (headline, paragraph, two buttons, three stat columns on the right) is the template. Let the headline take the full width, sit it over the plate, or put the product view below it.
- A tool, dashboard, index, or document opens into its content. No marketing banner above the thing the page is for.
- State the opening's job in one sentence before building: `shows the allocation`, `lets you try a query`, `proves the fit`. If you cannot, the opening is decoration.

## 7. Spend the boldness once

- Name one memorable element in the plan (`bold: the allocation bar`). Everything within a screen of it stays quiet: no second accent, no second display face, no second animation.
- Before shipping, remove one accessory: the gradient, the second CTA, the badge row, the icon set, the divider rules. Removing is the default; adding needs a reason.
- A page with five bold moments has none. If you cannot name the one, the page is noise.

## 8. Motion

- One orchestrated moment per page, named in the plan: a load sequence, a single reveal, a transition between two states.
- Motion that answers an action is welcome: a row opening, a plan expanding, a save confirming, a slider dragging. It shows what changed.
- Per-section fade-and-slide on scroll, and hover-lift on every card, are defaults. Delete them.
- Respect `prefers-reduced-motion`; content must be legible at rest with all motion off.

## 9. Copy is design content

Words set the size of everything around them. Write them before the layout, not after.

- A heading states the thing. `Allocation 2026` beats `Crafted for the moments that matter`.
- One job per string. A label names, a caption explains, a button says what happens.
- Real content: real names, plausible numbers, actual product nouns. `Lorem ipsum` and `Your headline here` hide the wrapping problems that decide the layout.
- Length is a constraint. A four-word headline sets at 72px; a twelve-word one sets at 40px. Write to the size you designed.
- No exclamation marks, no greeting headlines, no claims you cannot check.

## Red flags

| Thought | Reality |
|---|---|
| "The brief is vague, so a safe palette is fine" | Safe means the palette every other page already uses. |
| "Cream and serif reads premium" | It reads as the last six pages the client saw. |
| "I'll add an eyebrow so the section is clear" | The heading does that. The eyebrow is decoration with a job title. |
| "One gradient won't hurt" | A gradient is the cheapest way to look designed without deciding anything. |
| "The hero needs stats to feel credible" | Invented stats are a claim. Use a fact from the subject or drop the row. |
| "Both buttons are useful" | Two primary actions means neither is primary. |
| "Motion makes it feel alive" | Scroll-triggered fades are the template, not the life. |
| "It looks clean" | Clean is the absence of decisions, and the absence is visible. |

## Verification

- The plan file holds 4-6 named hex values, type roles, one chosen wireframe, and three to five principles.
- The palette line carries a temperature word, and the hexes span at least three 30-degree hue bins
  — checked by running `python scripts/visual_check.py` on a throwaway page built from the plan's
  palette, and pasting the `hues` line into the plan.
- Each principle cites an input from section 1; a principle that would fit a neighbouring project is rewritten.
- The revision log has at least one entry naming the default that was removed and why.
- The blind plan was written and compared, and the differences are listed.
- One bold element is named, and one accessory was removed before shipping.
- `grep -oE '#[0-9A-Fa-f]{6}' styles.css | sort -u` returns nothing outside the plan's palette.
