# House style — the writing contract for every file in this repo

Every `SKILL.md` and reference is read by an agent under time pressure. Write for that reader.

## Voice

- Imperative, second person. "Pin the fixed point." Not "the reviewer should pin…".
- Concrete nouns and verbs. Name the file, the command, the value. Replace "handle errors properly"
  with "wrap the parse in `try/except ValueError` and return the row unchanged".
- Short sentences. One idea each. A rule that needs a paragraph is a rule that is not understood yet.
- No filler: *simply, just, robust, seamless, comprehensive, powerful, leverage, elevate, delve,
  crucial, it's important to note*. No "not just X but Y". No rhetorical questions.
- No praise, no apology, no narrator. The skill does not describe itself; it instructs.

## Structure of a reference

```
# <Title>

Use when <one sentence that names the trigger and the outcome>.

## <Sections in procedure order>

## Red flags
| Thought | Reality |

## Verification
- <command, render, or observation that proves the work is done>
```

- Frontmatter: `name`, `description` (SKILL.md ≤ 60 chars for the host index, reference ≤ 90; starts
  with a verb), `license: MIT`, `metadata.author: stx`. The gate parses frontmatter with PyYAML, so a
  malformed block fails the build instead of silently passing.
- Rules are falsifiable. Each one names the check that proves it, or the failure it prevents.
- Prefer tables for decision points and checklists for gates. Prose is for reasoning, not inventory.
- Code blocks only for commands and shapes that must be exact. No pseudo-code tours.

## Size

- SKILL.md: 80–200 lines.
- Reference: 120–220 lines, hard cap 260.
- If a topic needs more, split it by phase, not by verbosity.

## Originality

- Absorb the mechanism, rewrite the text. Do not lift sentences, section titles, or example lists.
- If a phrase is the whole point (e.g. a named rule), keep the name and credit it in
  `docs/LINEAGE.md`.
- Thai text only in `writing-craft` examples. Thai rules never apply to English prose and vice versa.

## Evidence

- Every claim about a tool or version must be checkable: name the command, the flag, or the file.
- Distinguish `[verified]` (ran it, saw it), `[hypothesis]` (reasoned but untested), `[not found]`
  (looked, absent). Never upgrade a hypothesis to a fact by tone.

## Verification block

End every file with a **Verification** section. It must contain at least one of:

- a command that exits 0 or prints an expected line,
- a rendered artifact to inspect (screenshot, PDF page, browser at a stated viewport),
- a diff or file that must exist with a stated property.

"Looks good" is not verification.
