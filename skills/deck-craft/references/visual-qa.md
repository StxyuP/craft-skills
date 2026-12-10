---
name: visual-qa
description: "Render slides and inspect each one for defects before shipping."
license: MIT
metadata:
  author: stx
---

# Inspect the render

Use when a deck file exists and must pass a visual gate before anyone sees it in a room.

## 1. Render at presentation resolution

```bash
mkdir -p qa
rm -f qa/slide-*.png
soffice --headless --convert-to pdf --outdir qa deck.pptx
pdftoppm -png -r 150 qa/deck.pdf qa/slide
```

- 150 dpi on a 13.333 × 7.5in slide gives 2000 × 1125px, above the 1920 × 1080 a projector shows. A
  72 dpi export hides 10pt overflow and every thin rule.
- Delete the old PNGs before rendering. A stale file from the previous pass will pass a gate the
  current deck fails.
- `pdftoppm` zero-pads by page count: `slide-1` under 10 pages, `slide-01` for 10–99, `slide-001`
  above. Sort by name and map file to slide number before writing a report.
- No `soffice` and no PowerPoint means no local .pptx render. Install LibreOffice or say the render
  was not done — a visual gate that never saw an image is not a gate.
- For an HTML source, skip the PDF: open the file in Playwright at a 1280 × 720 viewport with
  `device_scale_factor=2` and call `.screenshot()` on each `section`. That writes 2560 × 1440 PNGs,
  one per slide, with no converter installed.
- Render twice is cheaper than arguing: fix, re-render the changed slides, look again.

## 2. Stage one: triage the contact sheet

Build one image with every slide, then look at it whole.

```python
from PIL import Image
import pathlib
files = sorted(pathlib.Path("qa").glob("slide-*.png"))
ims = [Image.open(f) for f in files]
tw, cols = 480, 4
th = round(ims[0].height * tw / ims[0].width)
rows = (len(ims) + cols - 1) // cols
sheet = Image.new("RGB", (cols * (tw + 10) + 10, rows * (th + 10) + 10), "#FFFFFF")
for n, im in enumerate(ims):
    sheet.paste(im.resize((tw, th)), (10 + (n % cols) * (tw + 10), 10 + (n // cols) * (th + 10)))
sheet.save("qa/contact.png")
```

- At 480px wide you can still see: a blank or duplicated slide, a page that is all text, a broken
  image, a title that wraps to three lines, a slide that left the palette, a page with no margin.
- Mark every slide `pass` or `flag` before moving on. Do not fix anything during triage — the point
  is to decide where to spend attention.
- Compare the contact sheet against the previous one, not against your memory of it.

## 3. Stage two: deep review

Open these at full resolution: every flagged slide, the cover, the close, every slide with a chart,
and every slide with text over an image. Nothing else needs a second look.

Check each one against this list, in this order — a contrast defect on a slide that is also
overflowing gets fixed last.

| Defect | What you see | Test |
|---|---|---|
| Overflow | text past its box or past the slide edge | compare the last glyph to the margin line |
| Clipping | a line cut mid-glyph, an image cropped through a label | zoom to 100% at the edge |
| Alignment | title, body, and footer left edges disagree | overlay a vertical guide at the shared x |
| Contrast | gray text on gray, a label lost on a photo | ratio from `design.md` section 2 |
| Font fallback | a serif heading rendered sans, two faces in one line | compare against the font names in the file |
| Chart legibility | labels under 9pt at render scale, overlapping values, no unit | read every label at 100% |
| Margins | the content box drifts between slides of one archetype | measure top and left on three slides |
| Stray marks | an empty placeholder, a leftover shape, a doubled rule | scan the four corners and the footer band |

- Font fallback is the defect that survives every source-level check: the file names one font, the
  renderer substitutes another, and the line breaks move. Compare the render to the font list.
- Chart labels are drawn at the size in the file, not the size you intended. A 9pt data label in a
  2000px render is 25px tall and still unreadable from row six.

## 4. Diff against an approved baseline

Keep the render set the client approved in `qa/baseline/`, one PNG per slide, same dpi.

```python
from PIL import Image, ImageChops
a = Image.open("qa/baseline/slide-07.png").convert("RGB")
b = Image.open("qa/slide-07.png").convert("RGB")
d = ImageChops.difference(a, b).convert("L")
hist = d.histogram()
changed = sum(hist[13:])                       # pixels differing by more than 12/255
print(round(100 * changed / (a.width * a.height), 2), "% of pixels")
d.save("qa/diff-07.png")
```

- Confirm comparability before reading the number: same renderer, same dpi, same fonts, same slide
  size. A font substitution flags every slide and tells you nothing.
- The percentage locates change. It does not classify it. Open the diff image and the new render.
- Classify every changed slide as one of three:

| Class | Meaning | Action |
|---|---|---|
| approved change | the brief asked for it, or the owner signed it off | keep, and update the baseline |
| regression | something that was correct is now worse | fix before shipping |
| noise | antialiasing, sub-pixel reflow, a hinting difference | ignore, do not touch the deck |

- A zero diff is not proof of correctness: the baseline can be wrong, and both renders can be wrong
  in the same way. The baseline is an earlier attempt, not a target.

## 5. Report

One row per finding. No prose paragraphs, no overall impression.

```
slide | severity | defect | evidence | fix
7  | S1 | title clipped at the right edge, "…freight co" | qa/slide-07.png, crop 1600-2000 x 80-200 | cut to 62 chars or drop to 30pt
12 | S1 | chart has no unit on the value axis | qa/slide-12.png | add "THB m" to the axis title
3  | S2 | body left edge at 0.75in, title at 0.60in | qa/slide-03.png | move body to 0.60in
9  | S2 | footer missing, page number missing | qa/slide-09.png | restore the footer band from slide 8
```

| Severity | Meaning | Gate |
|---|---|---|
| S1 | unreadable, clipped, wrong figure, missing page | blocks shipping |
| S2 | weak hierarchy, misalignment, inconsistent margin, illegible label | fix before shipping or get it accepted in writing |
| S3 | a nit that survives a squint | drop it from the report unless asked |

- The evidence column names the file and, for a local defect, the crop in pixels. "Looks off" is not
  evidence and cannot be checked by anyone else.
- Close with one verdict: `GO` ship · `ITERATE` named slide fixes · `RETHINK` the layout system is
  wrong · `KILL` start the deck over.

## Red flags

| Thought | Reality |
|---|---|
| "It looked fine in the editor" | The editor shows a different font, a different dpi, and a scrollbar. Render and inspect. |
| "The source says 24pt, so it fits" | The render decides. Substitution and padding move the line. |
| "The contact sheet is clean" | A thumbnail hides 8pt overflow and a clipped descender. Stage two exists for that. |
| "The diff is 4%, so it regressed" | The number locates change. Read the image and name what changed. |
| "It matches the baseline, so it is right" | The baseline is an earlier attempt. It can be wrong in the same place. |
| "I fixed it, no need to re-render" | Every fix gets a fresh render of that slide. Unrendered fixes are claims. |

## Verification

- `ls qa/slide-*.png | wc -l` equals the slide count from the file.
- Every slide appears in the triage as `pass` or `flag`, and every flag has a finding row in
  `qa/report.md` naming an evidence image and, for a local defect, a crop.
- Zero S1 findings remain, and every remaining S2 is listed as accepted with who accepted it.
- Each changed slide in the baseline diff is classified as approved change, regression, or noise.
- The report ends with exactly one verdict.
