---
name: build
description: "Build or edit the deck file with python-pptx, pptxgenjs, or HTML."
license: MIT
metadata:
  author: stx
---

# Build the file

Use when an approved slide plan has to become a .pptx, a PDF, or an edit to a deck that already exists.

## 1. Pick the pipeline

| Situation | Pipeline | Trade-off |
|---|---|---|
| Editable .pptx, Python present | python-pptx — hand off to a python-pptx skill when the host ships one (`office-docs` in Hermes, `powerpoint` in some libraries) | native shapes, tables, notes; no JS toolchain |
| Editable .pptx, geometry-heavy, native charts | pptxgenjs | inches as numbers, one script rebuilds the deck |
| Pixel-exact layout, print, web fonts, no editing needed | HTML → PDF via Playwright | CSS does the layout; the output is not editable |
| Visual fidelity matters more than editability | one generated image per slide, composed full-bleed into .pptx | text is baked in; no editing, no accessibility, larger files |
| A deck that already exists with brand masters | unpack, edit XML, repack | keeps theme, layouts, and notes intact |

Check the toolchain before writing a line. On a bare Windows host this is the difference between a
plan and a deliverable:

```bash
python -c "import pptx; print(pptx.__version__)"
node -e "require('pptxgenjs')"
which soffice pdftoppm
```

### Image-per-slide branch

Use when the deck is a visual artifact (launch, portfolio, keynote) and nobody will edit it.

1. Lock the narrative, then write one prompt per slide: palette, composition, and whether text is
   baked into the image or left blank for a text box.
2. Generate one 16:9 image at a time; reject any image whose text is garbled or whose style drifts
   from the first slide.
3. Compose in python-pptx: one full-bleed picture per slide, speaker notes from the narrative.
4. QA legibility at presentation size. Baked text cannot be restyled, so contrast and size are
   decided in the image.
5. State the trade-off in the handoff: not editable, not accessible, not searchable.

If `soffice` and `pdftoppm` are both absent and PowerPoint is not installed, this machine cannot
render a .pptx to images. Install LibreOffice, or build in HTML and print with Playwright.

## 2. python-pptx

- Set the canvas before the first slide. The default presentation is 4:3 at 10 × 7.5in:

```python
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import MSO_AUTO_SIZE

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
slide = prs.slides.add_slide(prs.slide_layouts[6])   # 6 = blank in the default template
```

- **Autofit is not automatic.** A new text frame defaults to `SHAPE_TO_FIT_TEXT`, so the box grows
  with the text and the height you set is a suggestion. Set `tf.auto_size = MSO_AUTO_SIZE.NONE` and
  size the box from your own measurement. `tf.fit_text()` needs the font file, changes font size
  only, and will break a fixed type scale — do not call it on a designed deck.
- **Set the font on every run.** `paragraph.font` misses runs that already exist, and
  `text_frame.text = "..."` collapses the frame to one unstyled run. Assign `run.text`, then
  `run.font.name`, `.size`, `.bold`, `.color.rgb`.
- Spacing lives on the paragraph: `p.line_spacing = 1.2`, `p.space_after = Pt(8)`. Set
  `tf.margin_left` and friends to 0 when text must align with a shape edge.
- Images: `add_picture(path, left, top, width=w, height=h)` with both width and height distorts the
  aspect ratio. Read `PIL.Image.open(path).size`, fit inside the box, and pass one dimension.
- Tables: `shapes.add_table(rows, cols, left, top, width, height)`. Style every cell explicitly —
  `cell.fill.solid()`, `cell.fill.fore_color.rgb`, `cell.text_frame.paragraphs[0]` — because the
  default banding and theme accents fight your palette. Row heights grow to fit text, so re-render
  after any copy change.
- Notes: `slide.notes_slide.notes_text_frame.text = "..."`, one call per slide.
- Charts: `add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, ...)`; the data lives in an embedded workbook,
  so edit it through the chart object, never by editing the XML.

## 3. pptxgenjs

- Set `pres.layout` before the first slide. `LAYOUT_16x9` is 10 × 5.625in, not 13.333 wide;
  `LAYOUT_WIDE` is 13.333 × 7.5. Coordinates outside the canvas are not clamped: they are written,
  and the shape lands off-slide.
- Colors are six hex digits with no `#`. Eight digits, or a leading `#`, corrupt the file.
  Transparency is a separate option on fills and images.
- One options object per call. The library mutates options in place, converting to EMU on first use,
  so a shared `shadow` object produces wrong geometry on its second appearance.
- Text does not shrink to fit. Leave 15% slack in every box and confirm in the render; a table cell
  wraps its text but the row does not grow, so long strings spill over the row below.
- Font names are strings in the XML, resolved on the machine that opens the deck. A font that is not
  installed there is substituted, and every line reflows. Pick faces that exist on both ends, or
  accept that the render you approved is not the deck the client sees.
- Bullets: `bullet: true` on each item, `breakLine: true` on all but the last. A literal "•" in the
  string renders a second bullet.
- Set `margin: 0` on a text box that must align with a shape or icon at the same x — boxes carry
  internal padding by default.
- Notes go through `slide.addNotes("...")`, once per slide, never into a text box on the slide.
- Native charts render bare until you set `showValue`, `dataLabelPosition`, and `chartColors`, and
  turn the legend off when the chart carries one series. A stacked bar rejects a label position of
  `outEnd` (the file corrupts); use `ctr`, `inEnd`, or `inBase`.
- One `new pptxgen()` per output file. Reusing an instance writes the previous slides into the next
  deck.

## 4. HTML to PDF with Playwright

Use this when the layout is easier to express in CSS than in shape coordinates, and the client does
not need to edit the file.

- One `<section>` per slide, fixed at the slide size, `overflow: hidden`, `page-break-after: always`.
  Overflow is clipped, which makes it visible in QA instead of silently reflowing.
- Set the page box in CSS and let the print call read it:

```css
@page { size: 13.333in 7.5in; margin: 0 }
section { width: 13.333in; height: 7.5in; overflow: hidden; break-after: page }
```

```python
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    page = p.chromium.launch().new_page()
    page.goto("file:///C:/work/deck.html")
    page.wait_for_load_state("networkidle")
    page.evaluate("document.fonts.ready")
    page.pdf(path="deck.pdf", width="13.333in", height="7.5in",
             print_background=True, prefer_css_page_size=True)
```

- Await `document.fonts.ready` before printing. Without it the PDF is laid out in the fallback font
  and every line break moves.
- Call `page.emulate_media(media="print")` when the CSS has print-only rules.
- A PDF has no notes, no editable text, and no slide-level structure. Say which artifact you shipped.

## 5. Edit the existing deck instead of rebuilding

A rebuild throws away the master, the theme, the layouts, and the client's brand. Edit instead.

```bash
unzip -o deck.pptx -d unpacked
# structural edits first: ppt/presentation.xml -> <p:sldIdLst>
# then content: ppt/slides/slideN.xml
python - <<'PY'
import pathlib, zipfile
out = pathlib.Path("out.pptx"); out.unlink(missing_ok=True)
root = pathlib.Path("unpacked")
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    z.write(root / "[Content_Types].xml", "[Content_Types].xml")
    for f in sorted(root.rglob("*")):
        if f.is_file() and f.name != "[Content_Types].xml":
            z.write(f, f.relative_to(root).as_posix())
PY
```

- **Reorder and delete** by moving or removing `<p:sldId id=".." r:id="rIdN"/>` elements inside
  `<p:sldIdLst>` in `ppt/presentation.xml`. The `r:id` resolves through
  `ppt/_rels/presentation.xml.rels` to `slides/slideN.xml`; the file names do not renumber.
- **Do all structural work before content work.** A duplicated slide copies the text it has at that
  moment, and a slide missing from `sldIdLst` is ignored by every reader even though its XML remains.
- **One `<a:p>` per paragraph.** Text sits in `<a:t>` runs inside `<a:r>`. Copy the sibling
  `<a:pPr>` to keep spacing; set `xml:space="preserve"` on text with leading or trailing spaces.
- Parse with `lxml` or `defusedxml`. A generic `ElementTree` round-trip changes namespace prefixes,
  and PowerPoint then offers to repair the file.
- `[Content_Types].xml` goes in first when you repack, and the output file is deleted before the
  write, or stale parts from the previous run survive inside the archive.

## 6. Templates and masters

- Render the template's layouts to thumbnails before choosing, then map each archetype from
  `design.md` to one layout. Do not put every section on title-and-bullets.
- Anything that repeats — title position, footer, colors, fonts — belongs on the master or the
  layout, not on each slide. Per-slide overrides drift the moment someone edits the theme.
- A template slot with no content is a hole: if the layout shows four team members and you have
  three, delete the fourth group (image, text, and rule), not the text alone.
- A deck built on layouts can be restyled from the theme in one place. A deck built from absolute
  coordinates cannot.

## 7. Export for QA

```bash
mkdir -p render
soffice --headless --convert-to pdf --outdir render deck.pptx
pdftoppm -png -r 150 render/deck.pdf render/slide
```

- 150 dpi on a 13.333in slide gives a 2000px-wide image. A 72 dpi export hides 10pt overflow.
- `pdftoppm` zero-pads by page count: `slide-1` under 10 pages, `slide-01` for 10–99. Sort by name
  and map the file to the slide number before reporting.
- With no `soffice` and no PowerPoint, there is no local .pptx → image path. Install LibreOffice or
  ship the HTML → PDF pipeline; do not describe a render you did not produce.

## 8. Deliverable checks

- **Fonts.** List every `font.name` in the file and confirm each exists on the machine that will
  open it. A missing font reflows every line, and your render was made with the substitute.
- **Overflow.** Every text box measured against its rendered bounds, not against its declared size.
- **Notes.** Every slide that carries narration has notes; count them, do not spot-check.
- **File.** Opens without a repair prompt. If a validator ships with the toolkit, run it and read the
  exit code.
- **Name and numbers.** The file name, the date on the title slide, and the slide count match the
  brief.

## Red flags

| Thought | Reality |
|---|---|
| "Autofit will shrink it" | The flag is written, the shrink happens when someone edits in PowerPoint. Size the box yourself. |
| "I will fix the layout in PowerPoint afterwards" | You will not. The render is the deliverable. |
| "x=12 is on the slide" | The pptxgenjs default canvas is 10in wide. Set the layout before the first slide. |
| "The template has a slot for it" | A slot with no content is a hole. Delete the group. |
| "Rebuilding is cleaner than editing XML" | A rebuild drops the master, theme, and layouts the client owns. |
| "The PDF is the deck" | A PDF cannot be edited or carry notes. Name the artifact you shipped. |

## Verification

- `python -c "from pptx import Presentation; print(len(Presentation('out.pptx').slides))"` equals the
  slide count in the plan.
- `pdftoppm` wrote one PNG per slide; `ls render/slide-*.png | wc -l` matches the slide count.
- The font list from the file is a subset of the fonts installed on the target machine.
- The file opens without a repair prompt, and the validator exits 0 when one is available.
- The report names the pipeline, the render command, and the artifact handed over.
