---
name: evidence-audit
description: "Trace every slide number to its source and recompute it."
license: MIT
metadata:
  author: stx
---

# Audit the evidence

Use when a deck carries numbers and every one of them has to survive a question from the room.

## 1. Extract the claims, not the slides

- Pull text from the file, never from a rendered image and never from memory. A screenshot misreads
  small type and cannot show a formula.

```bash
python - <<'PY'
from pptx import Presentation
for n, s in enumerate(Presentation("deck.pptx").slides, 1):
    for sh in s.shapes:
        if sh.has_text_frame and sh.text_frame.text.strip():
            print(n, "|", sh.text_frame.text.replace("\n", " / ")[:160])
PY
```

- Enumerate every figure: counts, percentages, currency, dates, ranges, distances, durations. Then
  enumerate the sourced statements with no figure — "customers prefer", "industry standard", "best
  in class". Those are claims too.
- One row per number, not per slide. A figure repeated on three slides is one unchecked claim with
  three copies; verify once, then fix every copy.

## 2. Build the claim table

```
slide,claim,value,unit,period,source,recomputed,status
4,"Freight added 4.1 points to margin",4.1,points,Q3 2026,finance/freight.xlsx!Q3!D42,4.08,verified
7,"NPS 62",62,index,2026,(none),—,unsourced
```

| Column | Rule |
|---|---|
| `claim` | the sentence as printed, not your paraphrase |
| `source` | `file/sheet!cell`, `file/sheet!A2:D41`, or the query text plus the date it ran |
| `recomputed` | the value you produced from the source, at the precision you checked |
| `status` | `[verified]` matches · `[corrected]` source disagrees · `[unsourced]` no source found · `[withdrawn]` removed on purpose |

- A row with no source coordinate is `[unsourced]` the moment you type it. Do not leave the cell
  blank and come back.
- Keep the table as a file (`audit/claims.csv`) so the count is checkable at the end.

## 3. Recompute, do not compare

- Recompute the aggregate from the raw range. Re-reading the cell you are checking proves the cell
  agrees with itself.
- Read the formula, not the cached result. A workbook written by a script has no cache at all:

```bash
python - <<'PY'
import openpyxl
print(openpyxl.load_workbook("finance.xlsx")["Q3"]["D42"].value)                  # formula
print(openpyxl.load_workbook("finance.xlsx", data_only=True)["Q3"]["D42"].value)  # cache or None
PY
```

- For a query, re-run it with the same filters and report the row count. A result set of 9 rows and
  a slide claiming a regional total is the finding.
- For a PDF, a press release, or a web page: quote the sentence, the page or URL, and the date you
  read it.
- Fix the tolerance before you compare. A slide says "4 points" and the source gives 4.4: the same at
  zero decimals, a 10% miss at one. Write down the precision you checked and hold the slide to it.

## 4. Six checks that catch most errors

| Check | Failure it catches | Test |
|---|---|---|
| Unit | percent vs percentage points, thousands vs millions, per-store vs total | read the axis label and the sentence aloud with the unit inserted |
| Period | "Q3" on the slide, trailing twelve months in the query | compare the date filter, not the label |
| Denominator | "conversion 12%" — 12 of what | name the base; if it is not on the slide, add it to the footnote |
| Rounding | parts that do not add to the total | sum the rounded parts, compare to the rounded total, add a footnote if they differ |
| Currency | THB and USD mixed, rate unstated, date unstated | every currency figure names the currency and the rate date |
| Baseline | "up 8%" against last year, plan, or last week | the chart or the sentence names the comparison |

- Sample size belongs on the slide whenever n is under 30 or the respondents chose themselves. "NPS
  62" from eight replies is noise with a decimal point.
- A target, plan, forecast, or hypothesis is labeled as one and styled differently from an actual.
  A target drawn in the same ink as a result is a false claim, whatever the footnote says.

## 5. Chart against table

- Read the chart's embedded workbook, not the pixels. A rendered bar is a picture of a number, and a
  picture cannot be audited.
- Every plotted value equals its table value. A chart that disagrees with the table beside it is two
  claims, one of them wrong.
- Bars start at zero. A line chart with a truncated axis carries a break mark and a note naming the
  minimum.
- Each axis names its unit; a dual axis labels both series and both units, or the chart is unlabeled.
- Category order matches the table. A chart sorted by value beside a table sorted by name invites a
  misread.
- No value appears only in the chart. If the chart shows it, the source contains it.

## 6. Decide the fate of each claim

| Status | Action |
|---|---|
| `[verified]` | ship it; keep the source coordinate in the table |
| `[corrected]` | replace the figure, record old → new, re-render the slide |
| `[unsourced]` | remove the number. Keep the sentence only if it stays true without a figure |
| `[withdrawn]` | remove on the owner's instruction and record who asked |
| `[target]` | keep it, label it, and restyle it so it cannot be read as an actual |

- "Approximately", "around", and "nearly" do not rescue an untraceable number. They move the claim
  from false to unfalsifiable, which is worse for the deck.
- Softening is allowed in one case only: the sentence remains true without the figure. "Margin fell"
  survives; "margin fell about 4 points" does not.

## 7. Report

```
claims: 41 rows · 36 verified · 3 corrected · 2 unsourced · 0 withdrawn

## Slide 4 — freight added 4.1 points to margin
[verified] 4.08 pts. finance/freight.xlsx, sheet Q3, D42 = SUM(D2:D41).
Recomputed 4.08 with openpyxl; slide says 4.1 at one decimal.

## Slide 7 — NPS 62
[unsourced] no survey file in the repo, n unknown, date unknown. Figure removed; slide now reads
"retention is below target" with no number.

## Removed or changed
- s7 NPS 62 → removed (no source)
- s11 "30% share" → corrected to 22% (share.xlsx!2026!B7)
- s14 "roughly 4 points" → corrected to 4.1 points (same source as s4)
```

- Report slide by slide, then the removed-or-changed list, then the counts. A reader should be able
  to check any row without opening the deck.
- Fix data before design. Spending polish on a slide whose numbers are unverified wastes the pass.

## Red flags

| Thought | Reality |
|---|---|
| "That number was checked last quarter" | The source changed, the slide did not. Recompute against the current file. |
| "It appears on three slides, so it is consistent" | Three copies of one unchecked claim. Trace it once, then fix all three. |
| "The chart shows the trend, so the data is there" | A chart is a rendering. Open the embedded workbook. |
| "It is close enough" | State the tolerance before comparing. 4 and 4.4 agree at zero decimals and disagree at one. |
| "I will add a source line and move on" | A source line names a file. The audit recomputes the value inside it. |
| "The spreadsheet is empty, so the data does not exist" | An empty template is not an absent source. Check the exports, the local files, and the sender. |

## Verification

- `audit/claims.csv` has one row per figure and per sourced statement; every row carries a source
  coordinate or a status of `[unsourced]`.
- Every recomputation names the file, sheet, cell or query, and the command that produced it.
- No slide ships a figure without a `[verified]` row, and the counts in the report match the rows in
  the file.
- The removed-or-changed list accounts for every row not marked `[verified]`.
