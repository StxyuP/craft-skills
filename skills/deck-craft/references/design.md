---
name: design
description: "Set one visual direction: palette, type, grid, charts, slide shapes."
license: MIT
metadata:
  author: stx
---

# Design one direction

Use when choosing hierarchy, type, color, grid, and chart form, then holding them across every slide.

## 1. Write the direction before the slides

A direction is a block you apply without deciding again:

```
palette  ink #12212B · paper #F7F4EE · mid #5B6B75 · rule #D8D2C6 · accent #C2410C
type     headings Cambria 34/40pt · body Calibri 20/1.2
grid     12 columns · 0.6in margins · 0.25in gutter · 13.333 × 7.5in
charts   horizontal bar · one accent series · direct labels · no gridlines
```

- 4–6 hex values total: paper, ink, mid, rule, accent. At most one semantic pair for good and bad.
- Two type families at most: one for headings, one for body. A single family in two weights is
  allowed and easier to hold.
- One grid, one chart style, one image treatment. Novelty per slide reads as a different deck.
- Name the element the subject supplies: a ledger rule, a map grid, a lab label. A direction that
  would suit any topic is a default with a name.

## 2. Color: one accent, checked contrast

- One accent color, and it covers under 10% of any slide. The accent marks the number or the series
  the claim depends on; when everything is accented, nothing is.
- Body text reaches 4.5:1 against its background; text at 24pt and above reaches 3:1. Check the
  pair, do not judge by eye:

```bash
python - <<'PY'
def lum(h):
    c = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
    c = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]
def ratio(a, b):
    hi, lo = sorted((lum(a), lum(b)), reverse=True)
    return round((hi + 0.05) / (lo + 0.05), 2)
print(ratio("12212B", "F7F4EE"))   # 14.97 passes body
print(ratio("C2410C", "F7F4EE"))   # 4.72 passes body with 0.22 to spare
PY
```

- A pair below 4.5:1 fails for body text, whatever it looks like on your monitor. A pair between 4.5
  and 5 is allowed only for text outside the reading path — a caption, a label, a source line.
- Never carry meaning in hue alone. Pair the color with a label, a shape, or a position, so the deck
  survives a monochrome print and a color-blind reader.
- Photographs get a scrim or a solid panel behind text. Text over a busy image is a contrast defect
  at projection distance even when it measures fine on the file.

## 3. Type: one scale, projection-safe

| Role | Live room | Pre-read | Notes |
|---|---|---|---|
| Title | 32–40pt | 28–32pt | one size deck-wide, bold |
| Section header | 20–24pt | 18–22pt | bold |
| Body | 24pt | 14–18pt | 18pt is the absolute floor in a small room |
| Caption, label | 12–14pt | 10–12pt | muted, still above 9pt |
| Footnote, source | 10–12pt | 9–10pt | the only text allowed at 9pt |

- The back row decides the floor: at 8m from a 2.4m screen, 18pt is the smallest line that survives.
  Anything the room must read sits at 24pt or above.
- Line length lands between 45 and 75 characters; 90 is the hard ceiling. Measure characters, not
  inches — the same box holds twice the words at 14pt.
- Line height 1.15–1.3. Space between blocks is larger than space inside a block, always.
- Left-align body text. Center only a title or a single statement. Justified text on a slide opens
  rivers at projection size.

## 4. Set the grid once

- 12 columns, margins of at least 0.5in, gutters of 0.2–0.3in. Every element starts and ends on a
  column edge or the baseline grid.
- Content slides put the title at the same x and y on every page. A title that moves 0.2in between
  slides reads as a mistake even when no one can name it.
- The footer band holds the source line, the section, and the page number at one fixed height.
- Test with an overlay: render the grid as a transparent PNG at slide size and stack it on a
  screenshot. Edges that miss by more than 1/16in are defects, not taste.

## 5. One focal element per slide

- Each slide has exactly one element that wins: the claim title, the chart, or a single number.
  Everything else is at least one step smaller, lighter, or grayer.
- Two elements at the same weight split attention and the reader picks neither. Demote one.
- The squint test: at 25% zoom the focal element is the only thing still readable. If two things
  survive, the hierarchy is flat.
- White space is the cheapest hierarchy tool. When a slide feels crowded, delete a block before
  shrinking the type.

## 6. Chart form follows the question

| The slide asks | Form | Never |
|---|---|---|
| Comparison: which category is larger | horizontal bar, sorted by value | pie with more than three slices |
| Trend: how it changed over time | line, time on x, one axis | bar for 20 periods |
| Distribution: how values spread | histogram, or a dot strip under 30 points | average-only bar |
| Correlation: whether two measures move together | scatter, one point per case | two bars side by side |
| Composition: how the total splits | stacked bar, or waterfall for change | 3D anything |
| Flow: where the volume goes | waterfall or Sankey | table of flows |

- Bars start at zero. A truncated axis is allowed only on a line chart of a price or index, and it
  carries a break mark and a note saying where the axis starts.
- One value axis per chart. A second axis appears only when both series are labeled and both units
  are written on the chart; otherwise split into two charts.
- Direct labels on the series, not a legend, when there are three series or fewer. A legend plus
  direct labels is duplication.
- No 3D, no perspective, no drop shadow, no gradient fill on data. Depth adds pixels that encode
  nothing.
- Data-ink discipline: drop gridlines unless they help read a value, drop the chart border, drop the
  plot background, drop the y-axis when every bar carries its number.
- State the unit on the axis and the period in the subtitle. A chart without a period is a chart
  without a claim.

## 7. Slide archetypes

| Archetype | Job | Shape |
|---|---|---|
| Title | name the deck, audience, date | one line, no subtitle unless it carries the message |
| Statement | land the message | one sentence at 36–44pt, one supporting line, no bullets |
| Evidence | prove one claim | claim title, chart at ~60% of the slide, one callout, source line |
| Diagram | show a mechanism or sequence | nine nodes at most, labeled arrows, no legend |
| Comparison | put two or three options against criteria | same rows in the same order, criteria named at left |
| Quote | let a source speak | quote at 28–32pt, attribution below, no image behind the text |
| Divider | mark a section | section number, section claim, nothing else |
| Close | ask for the decision | the ask, the owner, the date, one line each |

- Vary the archetype by what the slide has to do, not by page count. Three evidence slides in a row
  are fine when three claims need proving.
- A comparison puts the recommended option in the same column position on every page that compares
  it. A reader should not hunt for which column is yours.

## 8. Density defaults

| Use | Body words | Blocks | Visual |
|---|---|---|---|
| Live | 25 or fewer | 3 bullets or fewer | one chart, diagram, or image |
| Pre-read | 60 or fewer | one table or chart plus two callouts | carries the detail |
| Analytical | 40 or fewer | one chart plus three callouts | chart is the slide |

- Never more than six bullets on a slide, never more than two levels of nesting. A third level is a
  document wearing a slide's clothes.
- A bullet list of full sentences is a paragraph with dots. Cut to the noun phrases that carry the
  claim, or move the prose to the notes.

## Red flags

| Thought | Reality |
|---|---|
| "Bullets are the fastest way to say this" | Six bullets is a page of prose at 20pt. Pick the claim and one proof object. |
| "Add every partner logo for credibility" | A logo strip spends attention on the sender, not the argument. One logo, or none. |
| "The template has this chrome, so keep it" | Decorative bars, swooshes, and corner shapes cost contrast and say nothing. Delete them. |
| "A gradient makes it feel modern" | Gradients behind text cut contrast and date fast. Flat fills, one accent. |
| "The clip art fills the empty half" | Decoration in the empty half tells the reader the slide has nothing to say. Crop a real image or leave it empty. |
| "Make it pop" | Name the element that should win and the one that should recede. Otherwise nothing changes. |

## Verification

- The direction block exists and matches the deck: every hex value, font, and size in the file is in
  the block or is derived from it.
- Contrast ratios printed for every text/background pair; body pairs at 4.5:1 or above.
- The grid overlay on three rendered slides shows edges within 1/16in of a column line.
- At 25% zoom, one element per slide remains readable.
- Every chart matches its row in section 6, starts bars at zero, and carries a unit and a period.
