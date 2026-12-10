---
name: humanize-en
description: "Edit English prose for rhythm, concreteness, and AI tells."
license: MIT
metadata:
  author: stx
---

# Humanize English prose

Use when English text is clear sentence by sentence and still reads as machine output: uniform
length, no stance, and a vocabulary borrowed from a product page.

## Edit in four passes

| Pass | Scope | Question | Stop when |
|---|---|---|---|
| 1 Structure | the whole piece | does each paragraph do one job in the argument? | the outline reads as a list of claims, in order |
| 2 Paragraphs | each block | is the claim first and the evidence after it? | every paragraph survives "so what?" |
| 3 Sentences | each sentence | does length vary and does the subject do the action? | the read-aloud pass is clean |
| 4 Words | each word | concrete noun, working verb, no adverb propping a weak one? | the tell table returns zero hits |

Do not start at pass 4. Rewriting words inside a paragraph you will delete is the most common way
to spend an hour and ship the same text.

## Rhythm

- Vary length on purpose. After two long sentences, write one under eight words. The short sentence
  lands because the two before it set the pace.
- Never three sentences in a row with the same shape: same opening part of speech, same clause
  count, or same length band. Change the third.
- A run of sentences all between 18 and 24 words is the single most reliable tell. Count them
  before you trust your ear.
- Paragraphs run one to five sentences. A one-sentence paragraph is a drumbeat: once per piece, not
  once per section.
- Read aloud. Any sentence you restart is a sentence to split or reorder.
- Vary the opening move: subject first, then a prepositional phrase, then a verb. Three
  subject-first sentences in a row is the same shape wearing different words.

## Concreteness

- Name the thing. `the tool` becomes `the linter`; `stakeholders` becomes `the two support leads who
  sign off on refunds`.
- Numbers beat adjectives. `significantly faster` becomes `twice as fast`; `a large file` becomes
  `a 40,000-row CSV`.
- Cut the adverb, fix the verb: `walked quickly` becomes `hurried`; `spoke loudly` becomes
  `shouted`.
- Verbs over nominalizations:

| Nominalization | Verb |
|---|---|
| make a decision | decide |
| provide an explanation | explain |
| conduct an analysis | analyze |
| has the ability to | can |
| is indicative of | shows |
| in order to | to |
| at this point in time | now |
| due to the fact that | because |

- One image per paragraph. A second metaphor in the same paragraph fights the first.

## Tells to cut

| Tell | Shape it takes | Fix |
|---|---|---|
| Negative parallelism | `not merely X but Y`; `it isn't X, it's Y` | state Y and stop |
| Tricolon | three items where two carry the meaning | cut the third, or split the list |
| Em-dash habit | more than one per paragraph, or two in one sentence | comma, colon, or full stop |
| Startup verbs | `delve`, `elevate`, `seamless`, `robust` | `read`, `raise`, `works`, `holds up` |
| The important-to-note hedge | `it is important to note that the data shows` | `the data shows` |
| Era opener | `in a fast-paced world`; `in the age of AI` | start with the subject |
| Rhetorical question | a question answered in the next sentence | write the answer only |
| Signposting | `let's dive into the data`; `here's what you need to know` | start with the content |
| Copula avoidance | `serves as`, `stands as`, `represents` | `is` |
| Significance inflation | `marks a pivotal moment`, `speaks to`, `underscores` | the event, dated and placed |
| -ing tails | `..., highlighting the importance of...` | full stop |
| Hedging stack | `it could be argued that X may possibly` | `X may` |
| Bold-header list | `**Speed:** faster` | prose, or a plain list |
| Synonym cycling | the tool, the platform, the solution | repeat the noun |
| Emoji headings | a rocket before every bullet | plain heading |
| Reassurance kicker | `and that's okay` | delete; trust the reader |

## Voice preservation

Sample the source before rewriting. Measure five things:

1. Mean sentence length, and the shortest sentence in the sample.
2. Contraction rate: does the writer use `don't`, or `do not`?
3. First-person rate: `I`, `we`, or neither.
4. Punctuation habits: dashes, parentheses, semicolons, ellipses, sentence fragments.
5. Vocabulary level: `stuff` or `materials`, `kids` or `children`, `fix` or `remediate`.

Write to the sample, not to your default. A writer who averages 12 words a sentence and never
contracts is a different person from one who averages 25 and contracts every other line; a rewrite
that ignores this is a different author wearing their topic.

With no sample, match the stated register and keep one opinion in the piece. Neutral reporting with
no stance reads as machine output even after every tell is gone.

Preserve what carries meaning: a repeated phrase, an odd comma habit, a regionalism, a deliberate
fragment. Fix what obscures meaning. Do not sand off style to satisfy a rule.

Do not add facts to make a sentence concrete. If the source has no number, the rewrite has no
number; mark the gap and move on.

## Register table

| Register | Sentence length | Contractions | First person | Jokes |
|---|---|---|---|---|
| Documentation | 10–20 words | rare | `we` for the team | none |
| Essay | 8–30, mixed | as the sample does | allowed | dry, at most one |
| Release note | 6–16 | no | no | none |
| Social post | 4–14 | yes | yes | allowed |
| Email to a colleague | 6–18 | yes | yes | one line, early |

## Red flags

| Thought | Reality |
|---|---|
| "Every sentence is clear, so the prose is good" | Clear and uniform is the tell. Check variance. |
| "I removed the banned words" | The rhythm still reads as machine output. Read it aloud. |
| "The sample is too short to match" | Five sentences give you length, contractions, and punctuation. |
| "This metaphor is vivid" | If the next clause explains it, cut both. |
| "The reader needs the signpost" | The reader needs the content. |
| "Active voice everywhere" | Passive is right when the actor is unknown or irrelevant. Vary, do not ban. |
| "The paragraph needs a closing line" | It needs the next claim. |

## Verification

- Sentence spread: in any piece over 300 words, the shortest sentence is 8 words or fewer and the
  longest is 25 or more.
- Em dashes: `grep -o '—' <output> | wc -l` is at most two per 500 words.
- Tell scan: every left-column entry of the tell table returns zero hits in the output.
- Voice: mean sentence length is within 20% of the source sample's mean, and the contraction rate
  matches it.
- Read aloud once: no sentence needs a second pass to parse.
