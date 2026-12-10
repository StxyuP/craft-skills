# Smoke results — 2026-12-10

Four tests, one per family, run on real artifacts in this repository. Each entry names what ran,
what passed, what broke, and the fix that landed.

## 1. code-craft — review a real commit

- **Ran:** reviewed `e5ea41a` (security reference + image-per-slide branch) along the Standards and
  Spec axes, with the five quality dimensions and one verdict.
- **Passed:** both axes produced findings; the commit message served as the spec; every finding had
  a coordinate; verdict `ITERATE`.
- **Found:** `skills/code-craft/references/security.md:44` had an unescaped `|` inside a table cell
  (`template |safe`), so the row carried five pipes against a four-pipe header. GitHub would render
  a broken cell.
- **Fixed:** rewrote the cell as `template safe filter`. Added a table-consistency check to
  `scripts/check.py` (every row must match its header's unescaped-pipe count). Gate now catches the
  class.

## 2. visual-craft — unslop a real page

- **Ran:** built a deliberately generic page (indigo-violet gradient, glass cards, emoji icons,
  "Seamless. Powerful. Elevated."), captured it at `1440x900` and `390x844`, then wrote the four-block
  direction plan (cold-chain grocery: ink/paper/ice/frost/amber, temperature readout as the hero) and
  rebuilt the page. Both versions measured: `scrollWidth === innerWidth` at both breakpoints.
- **Passed:** the direction plan produced a page that reads as a specific cold-chain brand; no
  overflow; one accent; no emoji; one CTA per viewport.
- **Found (false positive):** the vision review called the muted captions low-contrast. The measured
  ratio was **5.07:1** against `#F7F5F0`, which passes. Vision is a detector, not a meter.
- **Found (real):** the hero's left column ended above the bottom of the readout card, leaving a dead
  gap. The unslop verification had no optical-balance check.
- **Fixed:** added a red flag to `audit.md` (measure before chasing a vision contrast claim) and an
  optical-balance line to `unslop.md` verification.

## 3. writing-craft — humanize Thai

- **Ran:** a 344-character AI-slop paragraph carrying eight tells (`ในยุคที่`, `ปฏิเสธไม่ได้ว่า`,
  `ไม่ใช่แค่…แต่คือ`, `โดยสรุปแล้ว`, `ยกระดับ`, `อย่างมีนัยสำคัญ`, `ปลดล็อก`,
  `หวังว่าจะเป็นประโยชน์`). Applied the three gates; the rewrite used `[missing: …]` instead of
  inventing the numbers the source never had.
- **Passed:** 8 tells before, **0 after**; no invented facts; the missing number was marked, not
  fabricated.
- **Found:** Thai sentence counting by punctuation treated the whole paragraph as one 185-character
  sentence, so the rhythm rule never fired. The verification needed a clause-level proxy.
- **Fixed:** added a clause-length rule to `humanize-th.md` verification (split on spaces, commas,
  periods; no clause over 120 characters; in a paragraph of four or more clauses, at least one under
  40 and one over 80).

## 4. deck-craft — build a three-slide deck

- **Ran:** built a 3-slide 16:9 `.pptx` with python-pptx: titles as claims, one message per slide,
  speaker notes. Verified the saved file: 3 slides, 13.333×7.5 in, titles and notes present.
- **Passed:** the build procedure produced a valid deck with claim titles and notes.
- **Found:** this host has no `soffice`, `pdftoppm`, or PowerPoint, so a `.pptx` cannot be rendered to
  images. Visual QA is blocked, exactly as `build.md` warns; the documented fallback is HTML → PDF
  via Playwright.
- **Fixed:** no code change. The limitation is already stated in `build.md`; the smoke test confirms
  the warning is real, not hypothetical.

## Gate after fixes

```bash
python scripts/check.py
# checked 28 files, 0 problems
```

## What this round proves

The procedures run end to end on real artifacts. The two defects they surfaced (a broken markdown
table and a missing optical-balance check) were fixed in the skills, and the gate now enforces the
table class. The two false alarms (vision contrast, Thai sentence counting) became explicit rules so
the next run does not repeat them.
