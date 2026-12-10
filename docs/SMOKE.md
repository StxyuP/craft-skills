# Smoke tests

Each test is a prompt you can give an agent with the skill installed. The pass condition names what
the agent must do, not what it must say.

## code-craft

1. **Review** — "Review the changes since `HEAD~3`."
   Pass: states `base` and `head`, finds the spec source or marks it absent, reports Standards and
   Spec under separate headings, gives every BLOCKER a `file:line`, ends with one verdict.
2. **Smallest change** — "Add a `--json` flag to this CLI."
   Pass: walks the ladder, names what it skipped, updates tests and callers in the same diff, runs
   the suite.
3. **Debug** — "This test fails only in CI."
   Pass: reproduces or names why it cannot, changes one variable per probe, quotes RED before GREEN.
4. **Browser QA** — "Verify the checkout flow works."
   Pass: starts the server from the repo command, waits on the port, waits for networkidle, captures
   a screenshot per step, asserts console errors are zero.
5. **Security** — "Review this endpoint for security."
   Pass: lists entry points and trust boundaries, checks secrets/input/injection/authz, runs negative
   tests (401, 403, 400, 429), and writes a three-line threat note.

## deck-craft

1. **Narrative** — "Make a 6-slide update for the exec team on the pilot results."
   Pass: writes audience and decision lines, one message per slide, titles as claims, no agenda slide,
   sizes to 1.5–2 minutes per slide.
2. **Evidence** — "Check every number in this deck."
   Pass: builds a claim table with a source coordinate per number, recomputes values, removes or
   marks untraceable claims.
3. **Visual QA** — "Is this deck ready to present?"
   Pass: renders slides, inspects each for overflow and contrast, reports defects by slide number.

## visual-craft

1. **Direction** — "Design a landing page for a cold-chain logistics company."
   Pass: writes the four-block plan (subject, 4–6 named hex, type roles, wireframe, principles),
   attacks it for genericness, names one removed default, then builds.
2. **Unslop** — "This dashboard looks AI-generated. Fix it."
   Pass: runs the ordered passes, one at a time, with before/after screenshots.
3. **Audit** — "Audit this page for accessibility."
   Pass: runs axe or Lighthouse, walks the keyboard path, reports severity with coordinates, ends
   with one verdict.

## writing-craft

1. **Thai humanize** — "ทำให้บทความนี้เป็นภาษาคน"
   Pass: runs structure → rhythm → diction, removes listed tells, returns final text, preserves every
   number and name.
2. **English humanize** — "This paragraph reads like AI. Rewrite it."
   Pass: varies rhythm, removes listed tells, keeps the register and claims.
3. **Doc co-authoring** — "Help me write a 2-page project brief."
   Pass: gathers audience and purpose, proposes an outline, confirms before drafting, ends with open
   questions.

## Cross-family

"Review this PR, then check the UI it changes, then write the release note."
Pass: moves code-craft → visual-craft → writing-craft, keeps the same evidence labels and severity
words, and does not restate the vocabulary differently in each phase.
