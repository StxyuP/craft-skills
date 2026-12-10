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

## 5. visual-craft — richness pass (after the first critique)

- **Ran:** rebuilt the cold-chain page against `richness.md`: full-bleed dark hero with a radial key
  light, a `−18.4°C` readout as the focal element, an amber ticker, a b-roll strip, a paper editorial
  section with a pull quote and a 12 numeral, and a deep-teal stats band. Captured at `1440x900` and
  `390x844`; `scrollWidth === innerWidth` at both.
- **Passed:** the page now has one focal element at ~5× body, a cold/warm color strategy, a four-step
  type scale, and a dark → amber → paper → deep section rhythm. The mobile layout keeps the focal
  point and does not overflow.
- **Found:** the b-roll panels were gradient placeholders, not real imagery. The rule now says a
  gradient block is a placeholder and must be labeled or replaced.
- **Found (false positives):** the vision review called the amber ticker and the stats labels
  low-contrast. Measured ratios were **5.43:1** and **6.96:1**, both passing.
- **Fixed:** b-roll rule and red flag in `richness.md`; the richness checklist is now part of the
  visual-craft verification.

## 6. visual-craft — motion pass

- **Ran:** added a masked headline, scroll-driven section reveals, and a three-card sticky stack to
  the rich page. Tested at seven scroll positions and under `prefers-reduced-motion: reduce`.
- **Found:** `CSS.supports('animation-timeline','view()')` returned true, but the actual opacity
  curve was wrong: 1 before entry, 0.887 mid-view, 1 at exit. Support detection is not proof.
- **Fixed:** the demo uses `IntersectionObserver` plus a CSS transition, which produced the expected
  0→1 on entry; `motion.md` now requires measuring the curve at five scroll positions and falling
  back to `IntersectionObserver` when the curve is wrong.
- **Passed:** the sticky stack holds at its top offsets (110/130/150px); reduced motion disables
  animation and transition while keeping the content visible.

## 7. visual-craft — signature pass

- **Ran:** built a dithered thermal canvas (ordered Bayer 4×4, four inks) with a visible architectural
  grid, tied to the cold-chain subject. Measured FPS, mobile overflow, reduced motion, and a no-JS
  fallback.
- **Passed:** 60fps (120 frames in 2s), no overflow at `390`, reduced motion renders one static frame
  (0 animation frames), and the no-JS poster is fully readable.
- **Found:** the headline sat over the hottest part of the dither and became unreadable. A left scrim
  fixed it without killing the effect. The vision review also claimed the second headline line was
  clipped; `scrollWidth === clientWidth` proved it was a false positive.
- **Fixed:** `signature.md` now has a reading-path gate (never put the signature under the headline;
  move it rather than dim it further) and a verification rule to sample contrast from the composited
  screenshot, not the page background.

## 8. gate hardening — what the gate could not see

- **Ran:** an adversarial read of `scripts/check.py` and both installers against the files on disk,
  then 21 tests in `scripts/test_gate.py`, each breaking exactly one thing in a temp copy of the repo.
- **Found (gate):** the frontmatter parser was line-based, so a malformed block was silently accepted
  and its keys misread — the docstring claimed a `metadata.author` check that did not exist in code.
  Descriptions were capped at 90 chars while the Hermes skill index truncates at 60, so all four
  SKILL.md descriptions were cut in the listing (66–79 chars).
- **Found (installers):** `install.ps1` skipped any existing link without reading where it pointed, so
  a link aimed at an old clone stayed broken; `install.sh` had the same gap and used `ln -sfn`, which
  rewrites silently. Neither script had a dry run or a way to undo itself.
- **Fixed:** frontmatter now goes through PyYAML with a strict fallback parser; the gate checks name,
  description caps, license, author, unknown keys, reference pointers, orphan references, and local
  Markdown links. Both installers repoint a stale link, back up a real directory under a timestamped
  name, verify the junction target after creating it, and support `-DryRun`/`--dry-run` and
  `-Uninstall`/`--uninstall`. `install.sh` refuses to run under MSYS without native symlinks, where
  `ln -s` would copy the directory instead.
- **Proof:** `python scripts/test_gate.py` → 21 tests, OK. Installer run on Windows: link, idempotent
  rerun, repoint, dry run, backup, uninstall-restores-backup — all pass, repo intact after uninstall.
- **False positive the gate itself produced:** scanning reference files for `references/*.md` flagged
  `skill-authoring.md`, which teaches the naming convention with examples like `references/api.md`.
  Pointers are now validated in SKILL.md only.

## 9. humanize-th — the particle rule, and the grep that lied

- **Ran:** a claim that the particle rule contradicted the mode table. Compared `humanize-th.md:56`
  with the Modes table at `:98–104`, then ran both candidate counting commands on Thai samples.
- **Found (not a contradiction):** the two places agreed on every value — Article 0–1, Caption 1–2,
  Essay 0–1, Chat 2–4. The real defects were that the table column carried no unit (`1–2` per
  caption or per line?) and the numbers were restated in two places, so a future edit to one would
  leave the other stale.
- **Fixed:** the Modes table is now the only place a number lives, and every cell states its unit
  (`0–1 per paragraph`, `2–4 per message, clustered at the end`). Gate 2 keeps only the two
  invariants: never one particle per sentence, one particle per paragraph. The Verification section
  gained a counting command.
- **Found (false positive, twice):** `grep -oE 'นะ|น้า|…'` counts `หน้าจอ` as a particle, because
  `น้า` sits inside the word — a writer following that check would delete a screen. A right-anchored
  pattern fixes it: `(นะ|น้า|เนอะ|อ่ะ|ปะ|จ้ะ)(?=[[:space:],.!?…]|ค่ะ|คะ|ครับ|$)`. The macOS `perl`
  fallback then returned 0 matches until `-Mutf8` was added next to `-CSD`; both flags are needed, and
  the file now says so.
- **Proof:** on a three-line sample the anchored grep reports `นะ` / `น้า` / `จ้ะ` and 0 for
  `หน้าจอชำระเงิน`; `grep -P` and `perl -CSD -Mutf8` agree on 3.

## Gate after fixes

```bash
python scripts/check.py
# checked 31 files, 0 problems
python scripts/test_gate.py
# Ran 21 tests — OK
```

## What this round proves

The procedures run end to end on real artifacts. The two defects they surfaced (a broken markdown
table and a missing optical-balance check) were fixed in the skills, and the gate now enforces the
table class. The two false alarms (vision contrast, Thai sentence counting) became explicit rules so
the next run does not repeat them.
