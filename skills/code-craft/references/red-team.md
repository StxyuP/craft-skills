---
name: red-team
description: "Attack a change, rule, or decision table before users do."
license: MIT
metadata:
  author: stx
---

# Red-team a change

Use when a change, rule, SOP, or decision table is about to meet users and the failures need finding now, with evidence and a guard for each.

## 1. Split collection from judgment

| Role | Produces | Never does |
|---|---|---|
| Scout | facts with coordinates: the input tried, the output observed, the file and line, the time | judge, rank, or propose fixes |
| Critic | findings judged against the stated intent, ordered by blast radius, each with its smallest guard | invent evidence, soften a finding to stay agreeable |

Run them as two passes, in that order. A scout who ranks findings stops collecting at the first interesting one. A critic who collects starts arguing with the evidence instead of reading it.

Intent comes first: quote the sentence the change must satisfy, from the issue, PRD, or rule text. Without that sentence, "wrong" has no definition and every finding is taste.

## 2. Walk the boundary matrix

Four dimensions, every time. Skipping one is the standard failure of this procedure.

| Dimension | Probes | The cell people miss |
|---|---|---|
| Input | empty, one char, max, max+1, unicode (combining, RTL, emoji, zero-width), malformed, wrong type, duplicate | business uniqueness: two records differing only by case or a trailing space |
| State | first run, no data, resumed after a crash, two writers at once, out-of-order events, retried request | illegal transition: the action the UI hides and the API accepts |
| Time | midnight, month end, leap day, DST forward and back, expiry at the boundary second, clock skew between hosts | period rollover: a job at 00:00 that counts the same day twice |
| Resource | disk full, read-only filesystem, network down mid-request, 429, timeout, pool exhausted, 1 GB body | connection or file-handle exhaustion before memory exhaustion |

Write each probe as a command or a payload, run it, record the observed output. A cell you reasoned about but did not run is `[hypothesis]` and is reported as one.

## 3. Hunt exceptions in rules and decision tables

A rule fails three ways: silent, contradictory, unenforceable. Read the table as data, not as prose.

| Failure | Question that finds it | Example |
|---|---|---|
| Silent | which input classes match no row? | rows cover `paid` and `refunded`; `partial` falls through |
| Contradictory | which two rows match one input with different actions? | `amount > 100 → review` and `vip → auto-approve` both match a VIP at 150 |
| Unenforceable | who observes the violation, and what happens then? | "operators must not paste customer data", with no check and no consequence |

Procedure:

1. List the condition columns and every value each can take, including null and "unknown".
2. Cross them. Mark each combination covered, silent, or double-covered.
3. For each silent combination, read the code that runs instead. A silent row is not "handled by the fallback" until you have read the fallback.
4. For each action, name the observer: the check that rejects it, the log that records it, the test that proves it. No observer means the rule is a wish.
5. Check the order. Two matching rows are resolved by row order, and row order is a hidden rule; write it into the text or the finding.

The same pass works on prose SOPs: each "must" is a row, each exception clause is a condition column.

## 4. Every finding carries evidence or a label

| Label | Meaning | Required in the finding |
|---|---|---|
| `[verified]` | ran it, saw the result | the command or payload, and the output |
| `[hypothesis]` | reasoned from the code, not run | the `file:line` behind it, and the probe that would settle it |
| `[not found]` | looked, the case is absent | what you searched |

- No finding without one of the three. "This could break under load", with no probe and no line, is noise.
- Never upgrade a hypothesis by tone. If the sentence says "will fail", a run has to sit behind it.
- Keep the failing payload. A finding a developer cannot re-run gets closed as "cannot reproduce".
- Separate the observation from the inference in the same line: `[verified] 500 on empty body (curl above) → [hypothesis] retry storm under 10 rps`.

## 5. Rank, then propose the smallest guard

| Blast radius | Weight | Likelihood | Weight |
|---|---|---|---|
| data loss, wrong money, security, outage | 4 | every run, every user | 4 |
| wrong output a user acts on | 3 | common input or common state | 3 |
| degraded but correct | 2 | rare input, needs timing | 2 |
| confusion, cosmetic | 1 | needs an adversary or a rare clock | 1 |

Rank is radius × likelihood. Report in descending order and state the score, so a 16 is visibly not a 4.

Guard ladder — take the first rung that holds:

1. Validate where the bad value enters: one check, one place.
2. Constrain the type or schema so the bad state cannot be represented.
3. Add the failing case as a test.
4. Document the limit in the rule text when a guard costs more than the failure.
5. Accept it and record the reason and the owner.

A guard costing more than the failure is a finding about the design, not a fix to ship quietly.

## 6. If it is clean, say clean

"Clean" is a claim about coverage, not a mood. It is allowed only with the matrix attached:

```
attacked:    input (empty, max+1, unicode RTL), state (concurrent write, resumed job),
             time (DST fall-back), resource (429)
not attacked: disk full (no harness), multi-region clock skew
findings:    none at BLOCKER or CONFLICT; 1 NOTE at src/limits.py:12
```

A report with no findings and no coverage list reads as "I did not look". Name what you skipped and why.

## 7. Report format

```
intent: "orders over 100 go to review" — PRD §3.2
1. BLOCKER  score 16  src/rules.py:41 — VIP at 150 matches both rows; row order decides.
   repro: pytest tests/test_rules.py::test_vip_over_threshold → auto-approved
   guard: reject overlap at load time (rung 1)
2. NOTE     score 4   docs/sop.md:12 — "must not paste customer data" has no observer.
   guard: redact on ingest (rung 1) or accept and record the owner (rung 5)
verdict: ITERATE
```

Three lines per finding: what, coordinate with repro, guard. No praise, no summary of the artifact.

## Red flags

| Thought | Reality |
|---|---|
| "The happy path works, so the change is fine" | The happy path is the one case the author ran. The matrix is the rest. |
| "That input will never happen" | Name the check that rejects it. If none, it happens. |
| "The rule is clear enough" | Clear to the author. Cross the condition columns. |
| "I found nothing, so it is clean" | Nothing found with no coverage list means nothing looked at. |
| "I'll call it a blocker to be safe" | Inflating one finding discounts every other. Label it `[hypothesis]`. |
| "The fix needs a big refactor" | Propose the smallest guard first; refactor is a separate decision. |
| "Scout and critic can be one pass" | Judgment contaminates collection. Separate them. |
| "The screenshot proves the bug" | A screenshot proves a render, not a cause. Attach the repro. |

## Verification

- Every finding carries a label plus either a repro command or a `file:line`.
- The coverage line names the cells attacked and the cells skipped, with a reason for each skip.
- Findings are ordered by radius × likelihood, and each names exactly one guard.
- A clean verdict ships with the matrix that justifies it; a non-clean one ends in `ITERATE`, `RETHINK`, or `KILL`.
