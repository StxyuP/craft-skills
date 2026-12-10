---
name: doc-coauthoring
description: "Co-author a long document in stages, ending with open questions."
license: MIT
metadata:
  author: stx
---

# Co-author a document

Use when a document is long enough that structure is the hard part, or when more than one person
has to agree on what it says before it can be written.

## When to offer

| Signal | Offer the staged workflow |
|---|---|
| Three or more sections, or likely over 1,500 words | yes |
| More than one stakeholder signs off | yes |
| The user knows the content but not the shape | yes |
| A paragraph, an email, a caption | no, write it |
| A template exists and needs filling | no, fill it |
| The user says "just write it" | no; offer once, then write |

Offer in two sentences: gather context, build it section by section, test it on a reader. If the
user declines, work freeform and do not offer again.

## Stage 1 — Gather context

Ask five questions in one message, numbered, and say shorthand is fine:

1. What kind of document is this: spec, decision doc, proposal, memo, report?
2. Who reads it, and what do they do after reading?
3. What has to be true for this document to have worked?
4. Is there a template, a house format, or a length limit?
5. What else matters: deadline, politics, prior attempts?

Then ask for the dump, and say explicitly that it does not need to be organized:

- Background on the problem, and why it is a problem now.
- Alternatives that were rejected, and the reason each one lost.
- Team context: who disagrees, who owns what, what happened last time.
- Timeline pressure, dependencies, and anything already promised to someone.
- Stakeholder concerns, including the ones that will not appear in the document.

Read existing material before asking a second round: prior drafts, the ticket, the thread, the
template, the previous version of this document. Reading first turns ten questions into three.

Exit condition: you can ask about a trade-off or an edge case without having the basics explained
to you. If you cannot, ask one more round. Then ask whether to start drafting.

## Stage 2 — Refine and structure

Order sections by unknowns, not by document order. Start with the section that carries the
decision; write the summary last, when you know what it summarizes.

Per section, run the same loop:

| Step | Do | Output |
|---|---|---|
| 1 Questions | 5–10 questions specific to this section | answers, or "you decide" |
| 2 Options | brainstorm 10–20 candidate points, including one the user did not raise | an unranked list |
| 3 Curate | user keeps, cuts, or merges; ask why for two of them | a ranked set |
| 4 Gap check | "what would a reader ask that this section does not answer?" | additions |
| 5 Outline | one line per paragraph, claim first | an outline the user approves |
| 6 Draft | write this section only | text |
| 7 Edit | patch the section; never reprint the document | a diff |

The brainstorm is where co-authoring earns its cost: a point the user forgot is cheaper to add as
an option than to discover after the draft.

Play back understanding before drafting, in three bullets: the claim is X, the evidence is Y, the
reader should do Z. Confirm those three before writing 800 words on a wrong premise.

When three consecutive edit rounds produce no substantive change, stop and ask what can be cut.
That question finds more than another polish pass does.

## Stage 3 — Review

**Reader test.** The document works when the reader does the thing it was written to cause. Write
the five questions the target reader will actually ask ("can we ship this in Q1?", "who pays for the
migration?", "what happens to existing data?"), then answer each from the document alone, with no
memory of the conversation that produced it.

- A question the document cannot answer is a gap.
- A question it answers wrongly is a defect.
- A question no section touches is either a missing section or a question the reader will not ask.
  Decide which, and write the answer down either way.

With a subagent available, hand it the document and one reader question and read only its answer.
It has no context to fill your gaps with, which is the point.

**Fact check.** Every number, name, date, and quotation against a named source. Mark each
`[verified]` or `[missing]`. A document with an unmarked number is not finished, however good the
prose is.

**Cut.** Delete any section no reader question touched. Then delete any paragraph whose removal no
reader would notice. A document that survives both cuts is shorter and better, and the second cut
is the one that finds the padding.

## Working cadence

- One section per turn. Two sections in one message means the user reviews neither.
- Short chunks. Ask "does this section say what you meant?", not "how is it going?".
- Play back in the user's words. If you cannot restate their point in one sentence, you do not have
  it yet.
- Confirm before drafting; patch after. Never regenerate a document the user has already edited.
- When the user corrects a fact, search the document for the same fact elsewhere before replying.
- Keep a running list of decisions as they are made, with the reason. It becomes the open-questions
  list and the changelog.

## Deliverable

Two artifacts, always:

1. The final text, in the file the user will actually use.
2. An open-questions list: every decision the document defers, who owns it, and what it blocks.

```
## Open questions
- [ ] Which pricing tier applies to the 50-seat plan — owner: sales — blocks: §3 Cost
- [ ] Does the migration include archived workspaces — owner: platform — blocks: §5 Timeline
```

A document with no open questions is either finished or hiding one. Check which before delivering.
An empty list on a first draft is almost always the second case.

## Red flags

| Thought | Reality |
|---|---|
| "I'll draft the whole thing and let them edit" | They will rewrite it. Section-by-section is cheaper for both of you. |
| "The dump is disorganized, I'll impose order now" | Order comes after the gap check. Early structure hides missing content. |
| "This section is obvious, skip the questions" | Obvious sections hold the assumptions everyone shares and nobody wrote down. |
| "The reader will figure it out" | The reader test exists to catch that sentence. |
| "No open questions, we're done" | Undecided things survive in the draft as vague sentences. Find them. |
| "The user approved the outline, so the draft is safe" | Approval covers structure, not facts. Fact-check the draft. |

## Verification

- The reader-question list exists, and each question is answered from the document alone.
- `grep -n '\[missing\]' <final>` returns nothing, and every `[verified]` line names its source.
- The open-questions list is non-empty, and every item names an owner and the section it blocks.
- The final text lives in the target file, and the user has seen diffs rather than reprints.
