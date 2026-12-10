---
name: humanize-th
description: "Strip Thai AI prose tells in order: structure, rhythm, diction."
license: MIT
metadata:
  author: stx
---

# Humanize Thai prose

Use when Thai text is grammatical but voiceless: every paragraph the same shape, every claim
inflated, and the same three phrases doing the work of an argument.

## Lock the facts before touching a sentence

- Numbers, names, dates, prices, URLs, and quotations survive the edit unchanged. If the draft says
  18%, the rewrite says 18%.
- Do not add a claim the source cannot support, including a feeling the writer never expressed.
- If a sentence needs a fact that is missing, mark it `[missing]` and cut the sentence. Never invent
  a number to make a line concrete.
- Keep the register the source established. A legal notice stays formal; a caption stays spoken.
  Humanizing is not the same as making everything casual.

## Gate order

| Gate | Question | Fix | Do not do yet |
|---|---|---|---|
| 1 Structure | Does each paragraph carry one idea, stated first and supported after? | split, merge, reorder | word-level polish |
| 2 Rhythm | Do sentence lengths vary, and does the text avoid three same-shape sentences? | split long, join short, move the subject | synonym swapping |
| 3 Diction | Is every noun concrete and every verb carrying weight? | name the object, cut the adverb | restructuring |

Editing diction before structure polishes a sentence you are about to delete. Run the gates in
order and do not go back up unless a later gate exposes a structural hole.

## Gate 1 — Structure

- One idea per paragraph. Two topic sentences in one paragraph means two paragraphs.
- Topic sentence first. A paragraph that opens with an era, a definition, or a question and reaches
  its point in the last line is inverted: move the point up and delete the runway.
- Every claim carries evidence in the same paragraph: a number, a name, an example, or a
  consequence. A claim with none is an opinion, so label it or cut it.
- End on the last fact or image. `โดยสรุปแล้ว`, `หวังว่าจะเป็นประโยชน์`, `อนาคตสดใส` are endings to
  delete, not to rewrite.
- One paragraph, one job. A paragraph that introduces a problem, explains it, and solves it is three
  paragraphs wearing one coat.

## Gate 2 — Rhythm

- In any paragraph of four or more sentences, at least one sentence is short and at least one is
  long. Thai does not put spaces between words, so count characters, not tokens: short is under 40
  characters, long is over 90. A paragraph where every sentence sits within 20% of the mean length
  gets rewritten.
- No three consecutive sentences with the same shape: same subject-first order, same connector
  opening, or same clause count. Break the third one, not the first two.
- `ที่` chain: three `ที่` in one sentence means two sentences. `จน` chain: two `จน` clauses stacked
  means split, and keep a single `จน` that carries cause and effect (`เย็นจนปวดร้าว`).
- Particles: the block budget lives in the mode table below; this gate owns two invariants. Never
  two particles in one sentence — `นะ`, `น้า`, `เนอะ`, `อ่ะ`, `ปะ`, `จ้ะ` each carry a different
  stance, so two in one breath reads as two speakers. Never a particle on every line: that is a
  costume, not a voice. Where the table allows more than one per block (caption 1–2, chat 2–4), the
  extras cluster at the end of the block, and a block the table treats as one unit counts as one
  paragraph even when it holds two lines.
- Pronoun consistency: choose one pair for the whole piece (`เรา/คุณ`, `ฉัน/คุณ`, `เค้า/เธอ`,
  `กู/มึง`) and hold it. Switching pair mid-piece reads as two authors.
- Drop the subject when the reader already knows it. Thai tolerates zero anaphora; a repeated
  `เขา` at the head of every sentence reads like a translation.
- `ครับ/ค่ะ/คะ` appear only where the source has them. Do not assign a gender to an unmarked
  narrator.

## Gate 3 — Diction

- Concrete nouns. `ระบบใหม่` becomes `หน้าจอชำระเงิน`; `ปัญหา` becomes `คำร้องที่ค้าง 40 ใบ`. If a
  noun cannot be photographed or counted, look for the thing behind it.
- Strong verbs. Cut `ทำการ`, `มีการ`, `ดำเนินการ`, `ให้ความสำคัญกับ` and put the verb back:
  `ทำการพัฒนา` becomes `พัฒนา`, `มีการปรับปรุง` becomes `ปรับปรุง`.
- Cut the adverb that props up a weak verb: `อย่างมาก`, `อย่างแท้จริง`, `ค่อนข้าง`, `จริงๆ`, `มากๆ`.
  If a sentence needs `อย่างมีนัยสำคัญ`, it needs a number instead.
- One high-register word per paragraph at most. A second `รัตติกาล`-class word in the same
  paragraph turns prose into costume.
- Repetition of a concrete noun beats a cycle of three vague synonyms. Synonym cycling is a tell,
  not a fix.

## Thai AI tells

| Tell | Why it reads as machine output | Rewrite |
|---|---|---|
| `ไม่ใช่แค่ X แต่คือ Y` | announces depth instead of showing it; two or three per piece is a signature | `อัปเดตนี้ไม่ใช่แค่เปลี่ยนหน้าตาแอป แต่คือการเปลี่ยนวิธีคุยกับลูกค้า` → `อัปเดตนี้เปลี่ยนวิธีคุยกับลูกค้า` |
| `โดยสรุปแล้ว` | tells the reader a summary is coming instead of ending | `โดยสรุปแล้ว ทีมส่งครบสามโครงการ` → `สามโครงการส่งครบเมื่อวันศุกร์` |
| `ปฏิเสธไม่ได้ว่า` | hedges a claim the writer could state | `ปฏิเสธไม่ได้ว่าค่าไฟแพงขึ้น` → `ค่าไฟปีนี้แพงกว่าปีที่แล้ว 12%` |
| `ในยุคที่` | opens with an era clause that carries no information | `ในยุคที่ใครๆ ก็ขายออนไลน์` → `ร้านเปิดขายออนไลน์ปีที่แล้ว` |
| `ถือได้ว่า` / `นับเป็น` | awards status instead of reporting the event | `นับเป็นครั้งแรกที่บริษัทเปิดสาขาต่างจังหวัด` → `สาขาแรกต่างจังหวัดอยู่ที่เชียงใหม่ เปิดเดือนมีนา` |
| `อย่างมีนัยสำคัญ` | a statistic with the number removed | `ยอดขายโตอย่างมีนัยสำคัญ` → `ยอดขายโต 18% ในไตรมาสเดียว` |
| `ยกระดับ` | marketing verb with no mechanism | `เรายกระดับประสบการณ์ลูกค้าด้วยระบบใหม่` → `ระบบใหม่ตัดขั้นตอนยืนยันตัวตนจาก 4 เหลือ 1` |
| `ปลดล็อก` | claims capability without naming it | `ฟีเจอร์นี้ปลดล็อกศักยภาพทีมขาย` → `ทีมขายปิดดีลเองได้ ไม่ต้องรออนุมัติ` |
| `อีกทั้ง` / `นอกจากนี้` / `อย่างไรก็ตาม` | written connectors where Thai places two clauses side by side | `นอกจากนี้ ราคายังถูกกว่า` → `ราคาก็ถูกกว่า` |
| `ซึ่งเป็นสิ่งที่` / `อันจะนำไปสู่` | translationese relative chain | `ซึ่งเป็นสิ่งที่ทำให้ลูกค้าพอใจ` → `ลูกค้าเลยพอใจ` |
| `อย่างแท้จริง` / `ครบครัน` / `เหนือระดับ` | adjective with no referent | `บริการครบครัน` → `บริการมีช่างติดตั้งถึงบ้าน` |

## Modes

| Mode | Sentence length | Paragraph | Particles (this column is the budget) | Ends on |
|---|---|---|---|---|
| Article | 32–100 characters, mixed | 2–5 sentences, one idea | 0–1 per paragraph | the last fact |
| Caption | 16–56 characters | 1–3 lines; line breaks carry the beat | 1–2 per caption | an image or a flat statement |
| Essay | 40–120 characters, one long sentence per paragraph | 3–6 sentences | 0–1 per paragraph | the last concrete image |
| Fiction | 12–160 characters; action short, description long | 1–4 lines on a phone | 0 outside dialogue | a status change, never a lesson |
| Chat | 8–48 characters | 1–2 lines | 2–4 per message, clustered at the end | the answer, no preamble |

The unit is characters because Thai has no spaces between words: no counter, human or machine, can
agree on where a Thai word ends, so a word budget cannot be checked. Roughly four characters per
word, if a writer needs the English figure.

Every particle count carries its unit, because `1–2` alone does not say whether a three-line caption
gets two particles in total or two per line.

Do not mix modes inside one piece. A caption built from essay sentences reads as a press release;
an essay with chat particles reads as a reply.

## Audit mode

When the user asks for `audit` or `ตรวจ`, report before rewriting:

```
27 hits · 9 structure · 12 rhythm · 6 diction

12  structure  paragraph carries two ideas            split at "แต่"
19  rhythm     three subject-first sentences          start 21 with the object
24  diction    ไม่ใช่แค่…แต่คือ                        "อัปเดตนี้เปลี่ยนวิธีคุยกับลูกค้า"
```

- One line per hit: line number, gate, what is wrong, the replacement.
- Sort by gate, then by line. Put the count at the top.
- Return the full rewritten text after the list. Never rewrite silently in audit mode.
- A hit you cannot give a replacement for is not a hit. Leave it out.
- In `polish` mode, keep the structure and touch gates 2 and 3 only. In `rewrite` mode, all three
  gates are open.

## Read-aloud test

Read the final text at speaking speed. Three failures, three fixes:

1. You run out of breath mid-clause: a `ที่` or `จน` chain. Split it.
2. You re-read a line to learn who did what: the subject was dropped too early. Restore it.
3. It sounds like a news anchor reading a caption: the particles or contractions are missing, or
   the register slipped a level.

## Red flags

| Thought | Reality |
|---|---|
| "The grammar is correct, so it is fine" | Machine Thai is grammatical. Check rhythm and diction. |
| "A particle makes it casual" | One per sentence is a costume. Density follows the mode. |
| "I'll swap synonyms to fix repetition" | A repeated concrete noun beats three vague substitutes. |
| "The ending needs a takeaway" | The takeaway is the tell. End on the last fact. |
| "It flows better with a connector" | Thai sets clauses side by side. Add `แต่` or `ก็` only when the link is unclear. |
| "I'll humanize the words first" | Word-level edits on a broken structure get deleted. Gate 1 first. |

## Verification

- Scan the output, not this file:
  `grep -nE 'ไม่ใช่แค่|โดยสรุปแล้ว|ปฏิเสธไม่ได้ว่า|ในยุคที่|ถือได้ว่า|นับเป็น|อย่างมีนัยสำคัญ|ยกระดับ|ปลดล็อก|อย่างแท้จริง|ครบครัน' <output>` returns no line.
- Every number, name, and date in the output appears in the source with the same value.
- In every paragraph of four or more sentences, the longest sentence is at least twice the shortest.
- Thai clause length (split on spaces, commas, periods): no clause over 120 characters; in any paragraph of four or more clauses, at least one under 40 and one over 80. Counting sentences by punctuation alone undercounts Thai.
- Particles: count with a right-anchored pattern, because the particle set hides inside ordinary
  words — `หน้าจอ` contains `น้า`, so an unanchored grep counts a screen as a particle:
  `grep -oP '(นะ|น้า|เนอะ|อ่ะ|ปะ|จ้ะ)(?=[[:space:],.!?…]|ค่ะ|คะ|ครับ|$)' <output> | wc -l`
  On macOS `grep` has no `-P`; use `perl -CSD -Mutf8 -ne 'print "$1\n" while /(นะ|น้า|เนอะ|อ่ะ|ปะ|จ้ะ)(?=[\s,.!?…]|ค่ะ|คะ|ครับ|$)/g'`
  — both flags are required, or the pattern matches nothing.
  The total is the budget check; distribution is read by eye. A paragraph holding two particles
  fails, and so does any two consecutive sentences holding one each — the total can be in budget
  while the spread is a costume.
- Read aloud once: no line needs a second pass to parse.
