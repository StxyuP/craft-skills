---
name: copy
description: "Write interface copy that names the action and the outcome."
license: MIT
metadata:
  author: stx
---

# Write interface copy

Use when writing or fixing labels, buttons, errors, empty states, loading text, and dialogs, or when a
screen reads like a template rather than a product.

## 1. One job per element

Every string does one of three jobs: name a thing, state a condition, or ask for a decision. A string
that does two jobs splits into two.

- Delete the element. If nothing is lost, it was decoration; leave it deleted.
- Read the string with no screenshot. If you cannot tell what it refers to, it is too generic.
- A heading names the screen's content, not the product's ambition: "Invoices", not "Take control of
  your billing".
- A label names what the control does, in the user's words, not the database's: "Billing email", not
  "Primary contact record".

## 2. Voice constant, tone by context

Voice is the product's character and stays fixed. Tone follows the moment.

| Context | Tone | Rule |
|---|---|---|
| Success | Quiet | State what changed. No "Successfully!" and no confetti in words. |
| Setup / neutral | Direct | Verb first, one instruction per sentence. |
| Error | Plain, specific | What failed, why when known, the next action. No blame. |
| Destructive | Sober | Name the object and what is lost. No jokes near a delete. |
| Empty | Helpful | What belongs here, why it is empty, one action to fill it. |
| Onboarding | Brief | One idea per step; skip what the interface already shows. |

## 3. Plain verbs, sentence case

- Sentence case for headings, labels, buttons, and menu items. Capitalise proper nouns only.
- Start with the verb the user performs: "Add member", "Export CSV", "Reset password".
- Cut nominalisations: "perform a search" → "Search"; "make a selection" → "Select".
- Keep one term per concept. If the button says "Publish", the toast says "Published", not "Saved".

| Replace | With |
|---|---|
| `utilise`, `leverage` | Use |
| Configure | Set up, when the user is not technical |
| Authenticate | Sign in |
| In order to | To |
| Prior to | Before |
| Please note that | (delete) |
| Are you sure you want to…? | The action and its object, as the dialog title |

## 4. Buttons

- Verb + object, three words or fewer: "Save changes", "Delete 3 files", "Send invite".
- The label names the result, not the mechanism: "Send invite", not "Submit".
- The primary button is the one the screen exists for. Secondary actions get quieter labels, not equal
  weight.
- Never "OK", "Yes", "Submit", or "Continue" alone when a specific verb exists. "Continue" is allowed
  only in a multi-step flow where the next step is visible.
- Pair every destructive button with an escape that names the alternative: "Delete project" /
  "Keep project".

## 5. Errors

An error carries three parts: what happened, why, and the next action. Put it next to the field, and
put a summary with links at the top of a long form.

```
Card declined. Try another card or contact your bank.
Could not save: the file is 24 MB and the limit is 10 MB. Choose a smaller file.
Invite already sent to this address. Resend it, or use a different address.
```

- No "Oops", "Whoops", "Uh oh", or an exclamation mark. The user is mid-task and needs the next step.
- No bare code: "Error 422" is a support ticket, not a message. Keep the code in a details line when
  support needs it.
- No blame: "You entered an invalid date" → "Enter a date after today".
- No promise the system cannot keep: "This will only take a moment" over a one-minute import.

## 6. Empty, loading, confirming

- **Empty state**: one sentence on what belongs here, one action to add it, one line on why it is
  empty when that differs ("No invoices yet" vs "No results for `acme`"). Filtered views get a
  clear-filters action.
- **Loading**: name the work and the progress: "Importing 1,204 rows…", "Saving draft…". A skeleton
  after 300 ms; a spinner only for waits under 2 s. No "Loading…" for an operation with a countable
  unit.
- **Confirmation**: title = the action and its object; body = the consequence and whether it is
  reversible; buttons = the verbs. "Delete 3 files?" / "Delete files" / "Keep files". Never "Yes" /
  "No".

## 7. Numbers, dates, plurals

- Write the unit: "3 files", "2.4 MB", "12 days". A bare number is a bug.
- Handle 0, 1, and n: "No files", "1 file", "3 files". Never "file(s)".
- Dates: spell the month or use ISO `2026-12-10`; `03/04` is ambiguous across locales.
- Counts in buttons stay exact: "Delete 3 files", not "Delete files" when the count is known.

## 8. Thai and English

- Write each language from the intent, not from the other language's sentence. A literal translation
  keeps English word order and reads as a manual.
- Keep particles natural and sparse. `ครับ` / `ค่ะ` belong in conversational UI, not in table headers,
  buttons, or error codes. Do not render "please" mechanically as `กรุณา` on every instruction.
- Thai buttons are verb + object with no politeness prefix: the bare verb, not the prefixed form.
- Do not stack nominalisers to sound formal; use the verb the user would say.
- Keep product nouns the team already uses in English (dashboard, workspace) instead of inventing a
  Thai equivalent per screen.
- Sentence case does not apply to Thai, which has no case. Apply the intent instead: one clause per
  line where the layout allows.
- Test both locales at 390 px. Thai strings run longer and have no spaces to break on.

## Red flags

| Thought | Reality |
|---|---|
| "It's only a label" | The label is the whole interface for a screen reader and for every repeat user. |
| "Short is always better" | "Delete" is shorter and worse than "Delete 3 files". Specific beats short. |
| "The error is obvious from the code" | The user never sees the code. Write the sentence. |
| "Exclamation marks make it friendly" | They read as shouting or as alarm. Cut them. |
| "Marketing voice sells the product" | On an Operate screen it slows the task. Persuasion belongs on Persuade surfaces. |
| "We'll fix the copy after launch" | Copy ships as UI. A wrong string is a shipped defect. |
| "Translate the English string word for word" | Word-for-word Thai reads foreign. Rewrite from the intent. |

## Verification

- `grep -rniE 'revolutionary|seamless|unlock|oops|whoops' src/` returns no user-facing string.
- No exclamation mark appears in a rendered label: read the 1440 px screenshot.
- Every button label starts with a verb and is ≤ 3 words; each destructive one names its object.
- Every error string contains an action the user can take, checked by reading each one with no
  surrounding screen.
- Every count string handles 0, 1, and n; `grep -rn '(s)' src/` finds no plural placeholder.
- The Thai and English builds were rendered at 390 px and no string overflowed its container.
