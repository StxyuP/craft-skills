---
name: writing-craft
description: "Write prose that sounds human, keeps its facts, and matches the intended voice."
license: MIT
metadata:
  author: stx
  version: "3.0.0"
  family: craft-skills
---

# writing-craft

Use when drafting, editing, humanizing, or voice-matching prose in Thai or English, or when writing
documents and skills for agents.

## Operating contract

1. **Work top-down: structure → rhythm → diction.** Lock the facts and the argument first, then
   sentence rhythm, then word choice. Editing diction before structure polishes the wrong sentence.
2. **Preserve facts and voice.** Do not add claims the source does not support. Do not flatten a
   distinct voice into neutral prose; match its particles, cadence, and vocabulary.
3. **Match rules to language.** Thai and English have different tells and different fixes. Never
   apply English-only rules (em-dash bans, contraction policy) to Thai, or the reverse.
4. **Read it aloud.** A sentence that trips the tongue is not finished. Vary sentence length; break
   any run of three sentences with the same shape.
5. **Return the text, not a lecture.** Unless the user asks for an audit, deliver the final prose
   directly. Commentary goes in one short note after it, never between paragraphs.
6. **No AI tells.** Cut the phrases and shapes listed in the language reference. If a sentence
   survives only because it sounds impressive, delete it.

## Phase router

| Task | Read |
|---|---|
| Thai article, caption, essay, fiction, "ทำให้เป็นภาษาคน" | `references/humanize-th.md` |
| English prose, AI-tell removal, rhythm | `references/humanize-en.md` |
| Long document written with the user (report, spec, memo) | `references/doc-coauthoring.md` |
| Write or refactor a skill, `AGENTS.md`, or `CLAUDE.md` | `references/skill-authoring.md` |
| Capture and validate a person's voice | `references/voice-capture.md` |

## Shared vocabulary

- Fact status: `[verified]` sourced · `[assumed]` plausible, unmarked · `[missing]` absent. Only
  `[verified]` facts may be stated as fact.
- Edit mode: `polish` keeps structure · `rewrite` may restructure · `audit` reports with examples
  instead of returning text.

## Handoffs

- Full Thai corpus, fiction modes, and measurement scripts: a dedicated Thai prose skill when available.
- One person's private voice DNA: keep it in a private reference, never in a public repo.
- Citation-heavy research prose: pair with the `source-truth` reference in the `code-craft` skill.

## Verification

- Read the final text aloud once; no sentence needs a second pass to parse.
- The language's banned-phrase list returns zero hits.
- Facts unchanged: diff the claims against the source before and after editing.
