---
name: voice-capture
description: "Capture a person's voice as a tested card of rules and examples."
license: MIT
metadata:
  author: stx
---

# Capture a voice

Use when writing as a specific person (ghostwriting, captions, replies, a pen name) and the output
has to pass as theirs to the one reader who can tell.

## Collect samples

- 5–10 samples, in the same mode as the target. Captions for captions, chat for chat, essays for
  essays. A card built from essays produces essays, whatever the brief asks for.
- Each sample: written by the person, unedited, at least 150 words, or 20 messages for chat. Drafts
  with someone else's edits measure the editor, not the person.
- Prefer the last two years. A voice from five years ago is a different voice.
- Hold back 2–3 samples for validation and do not read them while building the card. They are the
  test set; a test set you have memorized measures nothing.
- Record the mode of each sample: channel, audience, length, and whether it was written in a hurry.
  A rushed message and a published piece from the same person are two different cards.
- If no sample exists in the target mode, say so and name the closest mode you used. Do not
  extrapolate a chat voice from a thesis.

## Measure

| Metric | How to measure | What it decides |
|---|---|---|
| Sentence length | words per sentence across all samples: mean, shortest, longest, share under 8 words | rhythm rules |
| Paragraph length | sentences per paragraph, and lines per paragraph on a phone | structure rules |
| Punctuation | dashes, ellipses, parentheses, commas per sentence, whether sentences end with a full stop | punctuation rules |
| Particles | which ones, per 100 words, and where they land: end of line, after a question, mid-clause | register rules |
| Lexicon | 10 words or phrases that recur; 5 words the person never uses | vocabulary rules |
| Openers | how the first line starts: object, verb, question, timestamp, greeting | opening rules |
| Closers | how the last line ends: fact, image, question, nothing at all | ending rules |
| Banned moves | what the person refuses to say: comfort, apology, hype, advice | anti-rules |

Two measurements decide most of the card: the sentence-length distribution and the closer. Get
those two right and the rest is detail; get them wrong and no amount of vocabulary matching saves
the imitation.

Count rather than impressions. "Writes short" is not a rule; "mean 9 words, never over 22, one
sentence under 5 per paragraph" is.

## Build the card

Ten rules, ten exemplars, five anti-examples. Exactly those counts. A card with thirty rules is a
corpus, and nobody applies a corpus while writing.

- Rule shape: measurable. "Sentences average 11 words, one under 6 per paragraph" beats "writes
  casually".
- Exemplars: short phrases in the person's voice, each tagged with the rule it demonstrates.
  Paraphrase from the samples; never publish a whole message.
- Anti-examples: a line the person would never write, plus one clause on why. These catch the
  failures the rules cannot see, because a rule list always has gaps.
- One rule per line. If two rules need each other to make sense, they are one rule.

```
# Voice card — <name or handle>
Mode: <channel> · Audience: <who> · Built from: <n> samples, <date range>
1. <measurable rule> — e.g. "<short exemplar>"
...
Anti: "<line they would never write>" — <why, in one clause>
```

Keep the card under a page. If it does not fit, the rules are too fine; merge the ones that fail
together in the blind test.

## Blind validation

The test that matters: can the person tell their own writing from yours?

1. Take 3 held-back samples. Rewrite 2 of them in the captured voice, keeping the facts.
2. Present all 5 in random order, similar length, no labels.
3. Ask one question: "which of these did you write?"

| Result | Reading | Next move |
|---|---|---|
| All 3 real samples named, both rewrites rejected | pass | ship the card |
| 3 real named, one rewrite accepted | partial | the accepted rewrite names the rule that is too strong; weaken it |
| A rewrite accepted while a real sample is missed, or the person cannot tell | fail | the card is a caricature; return to measurement |

Always ask the second question: "what gave it away?" The answer is worth more than the verdict.
Turn it into one rule and drop the rule it contradicts.

Iterate one rewrite per round, two rounds per session. A rule that survives three blind rounds
stays. A rule that fails once gets rewritten, not defended; the person is the authority and the
card is the hypothesis.

## Privacy

- The card and the raw samples live in a private path: not a public repo, not a shared drive, not a
  skill that ships to other people.
- Strip names, handles, addresses, employers, and anything that identifies a third party. A voice
  card is a description of how someone writes, not a record of what they said.
- Quote phrases, not messages. One line per exemplar is enough to demonstrate a rule.
- Delete the raw samples once the card passes, unless the person asked you to keep them.
- If the person is not the one asking, get their consent before building the card. Writing as
  someone without it is impersonation with better grammar.

## Red flags

| Thought | Reality |
|---|---|
| "I've read a few of their posts, I have the voice" | Reading is not measuring. Count sentence lengths. |
| "More samples is better" | Ten in the right mode beat fifty across five modes. |
| "The card sounds like them to me" | You are not the test. The person is. |
| "They'll never notice" | The blind test exists because they will. |
| "I'll add their favourite words" | A word list without placement produces parody. |
| "It passed once" | One round is one sample. Run three. |
| "I'll keep the samples, they might be useful" | Unconsented archives are a liability. Keep the card, delete the corpus. |

## Verification

- The card has exactly 10 rules, 10 exemplars, and 5 anti-examples.
- Every rule names a measurement or a check, not an adjective; a reader can test each one against a
  new sample without asking what it means.
- The blind test is recorded: how many of 3 real samples were identified, and how many rewrites were
  rejected, per round.
- No sample text longer than one line appears in the card, and no third-party identifier appears
  anywhere in it.
- The card is untracked: `git ls-files --error-unmatch <card path>` exits non-zero, and
  `git -C <card dir> remote -v` prints nothing, because the directory is either not a repository or
  a repository with no remote.
