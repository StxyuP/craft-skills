---
name: narrative
description: "Shape a deck's argument, audience, and structure before any slide."
license: MIT
metadata:
  author: stx
---

# Shape the narrative

Use when deciding what a deck must say, to whom, in what order, and for how long.

## 1. Name the audience and the decision

Write these two lines before you open a slide tool:

```
audience: <who sits in the room, what they know, what they can approve>
decision: <the sentence they can say when the deck ends>
```

- **Audience.** Name roles, not "stakeholders". A CFO, a platform lead, and a store manager need
  different evidence from the same data. A slide that changes nothing for anyone in the room belongs
  in the appendix or nowhere.
- **Decision.** Give it a verb, a figure, and an owner: "The board approves THB 12M for the
  cold-chain retrofit in Q1." No decision means the deck is a report. Say so, then pick the nearest
  substitute: agreement on a diagnosis, approval to run a pilot, or a next step with a date.
- **Check.** Read each title and name the person it moves. Two titles with no name mean the audience
  is wrong or the slide is filler.

## 2. Fix the use before the format

One content set becomes four artifacts. Decide which one you are building.

| Use | Carries the argument | Slide text | Speaker notes |
|---|---|---|---|
| Live | your voice | claim plus one visual, 25 words of body at most | full narration, timing, transitions |
| Pre-read | the page | claim plus body that stands without you | optional |
| Analytical | the chart and its source | claim, chart or table, source line, method note | derivation and caveats |
| Handout | the page, printed | denser, page numbers, a source line under every figure | none |

- A deck serves two uses only after you check the second one. Cover the narration and read the page:
  if the argument disappears, it is a live deck and it cannot be mailed as a pre-read.
- A live deck that gets circulated needs a written summary page. Denser slides do not fix it.

## 3. Write the one-sentence message

- One sentence, subject-verb-object, with the figure in it: "Freight cost, not volume, drove the
  margin miss." If you cannot write it, the analysis is not finished.
- Put it on slide 2 as a statement, in the same words as the close. The deck repeats one sentence
  with evidence, not five sentences with slides.
- The message must be falsifiable by someone in the room. "We had a challenging quarter" cannot be
  proven wrong; "margin fell 4 points on freight" can.
- One message per slide. A slide carrying two claims is two slides, or one claim with the second
  demoted to a footnote.

## 4. Build the pyramid

```
message            one slide, the answer
executive summary  the sections, each with the claim it proves
sections           evidence, one claim per slide
conclusion         what follows from the evidence
next steps         the ask, the owner, the date
```

- Order top-down: answer, preview, proof. A reader who stops after page 2 has the decision; a reader
  who continues gets the reasons in the order the summary promised.
- The executive summary repeats the section claims, not the section topics. "Cost: freight added 4
  points" beats "Cost".
- Next steps carry three fields: action, owner, date. A step without an owner is a wish.

## 5. Match structure to deck size

| Slides | Structure |
|---|---|
| 3–8 | message, evidence, close. No agenda, no summary slide, no dividers, no separate conclusion |
| 9–15 | message, summary, two or three sections, close. A divider only for a section of 3+ slides |
| 16+ | full pyramid, one divider per section, an appendix for backup detail |

- A divider in front of a two-slide section costs a page and adds nothing. Cut the divider or merge
  the sections.
- An agenda earns its place only in a deck long enough to lose the thread, and only after the
  message. A five-slide deck with an agenda spends 20% of its pages on a table of contents.
- An appendix page is referenced by number from a body slide, or it is deleted.

## 6. Write titles as claims

- A title states the slide's finding, not its subject. "Q3 results" is a label; "Q3 margin fell 4
  points on freight cost" is a claim the body must support.
- Keep a title under 90 characters and under three lines at 32pt. If it needs a comma splice to fit,
  the slide carries two messages.
- No period at the end. No question in a title unless the body answers it in the first line.
- Hold one grammatical shape across the deck: all full sentences, or all "Subject: finding". Mixed
  shapes read as a draft.
- Run the titles-only test: dump the titles in order and read them as a paragraph.

```bash
python - <<'PY'
from pptx import Presentation
for n, s in enumerate(Presentation("deck.pptx").slides, 1):
    t = s.shapes.title
    print(n, t.text_frame.text if t is not None else "(no title)")
PY
```

If that paragraph argues the message from section 3, the structure holds. If it reads as a list of
topics, rewrite the titles before touching design.

## 7. Build toward the purpose

| Purpose | Structural consequence |
|---|---|
| Decide | recommendation on slide 2, options scored against named criteria, risks with mitigations, the ask and its owner on the close |
| Agree | shared facts first, the disagreement stated on one slide in both parties' words, the decision rule, then the options |
| Celebrate | results and the people who produced them, then the next chapter. Numbers support; they do not lead |
| Settle a dispute | each position at full strength, the evidence that would settle it, the test that produces that evidence |
| Open discussion | questions as the spine, one per slide, no recommendation anywhere in the body |

- A celebration deck that opens with a variance table reads as an audit. Put the result and the
  people first, the table in the appendix.
- A dispute deck that states one side fairly and the other as a straw man loses the room. Write both
  positions in the words their holders would accept.

## 8. Size the deck to the time

- Live: 1.5–2 minutes per slide, transitions included.
- A 20-minute slot holds 10–13 content slides plus a title and a close.
- A 45-minute slot holds 20–25 slides with 10 minutes of discussion carved out.
- 60 slides in 20 minutes is 20 seconds each. That is a document read aloud.
- Pre-read has no time budget: the reader stops when convinced. The answer belongs on page 1.

## Red flags

| Thought | Reality |
|---|---|
| "Open with the agenda so they know the plan" | An agenda is a table of contents. Lead with the answer; the agenda belongs on slide 2 at most, in a deck over 15 slides. |
| "Q3 results is a clear title" | A noun phrase names the topic. A claim names the finding and the number that proves it. |
| "End with Questions" | That page spends the last impression on nothing. End with the ask, the owner, and the date. |
| "The detail lives in the appendix" | An appendix no one opens is deleted work. Reference each page from the body or cut it. |
| "It is 40 slides but I will talk fast" | At 1.5 minutes each that is an hour. Cut to the time budget, not to the speed. |
| "The pre-read is the same file" | Check it: mute the narration and read only the page. If the argument vanishes, it is a live deck. |

## Verification

- The audience and decision lines exist and the decision names an owner.
- Titles pasted in order read as an argument; quote them in the report.
- Slide count ÷ 1.5 minutes fits the time slot.
- Every slide maps to a pyramid section or is cut, and the cut list is in the report.
- The deck was checked in its stated use: live (narration timed), pre-read (read without narration),
  or handout (printed and read at arm's length).
