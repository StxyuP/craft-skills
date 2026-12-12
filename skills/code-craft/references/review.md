---
name: review
description: "Review a change along standards and spec axes, with severity and a verdict."
license: MIT
metadata:
  author: stx
---

# Review a change

Use when reviewing a branch, PR, or work-in-progress diff against a fixed point.

## 1. Pin the fixed point

- Use the commit, branch, tag, or `merge-base` the user named. If they named none, ask; never assume
  `main`.
- Record both ends in the report: `base: <sha>` and `head: <sha>`.
- Size the diff first: `git diff --stat <base>..<head>`. Over ~400 changed lines, split the review by
  file group and review each group alone.

## 2. Find the two sources

- **Spec**: the originating issue, PRD, ticket, or commit message, in that order. Quote the sentence
  the change is supposed to satisfy.
- **Standards**: `CONTRIBUTING.md`, `CODING_STANDARDS.md`, linter and formatter config, ADRs, and the
  neighbouring code that already ships. When a standards file exists, it must be in the list.
- No spec anywhere: say `spec: absent` and review on standards and correctness only. Do not infer
  intent from the code and call it spec compliance.

## 3. Run two axes, separately

- **Standards axis**: does the code follow this repo's documented way of writing code?
- **Spec axis**: does the code do what the originating request asked, no more and no less?
- Run them as two passes, in parallel subagents when available. Report them under separate headings.
- Never merge, dedupe, or rerank findings across axes. A change can satisfy one axis while failing the other,
  and a merged report hides exactly that.

## 4. Five quality dimensions (inside the standards axis)

| Dimension | Questions that produce findings |
|---|---|
| Correctness | Does it match the spec? Are null, empty, and boundary values handled? Is an unparsable value rejected by name, or silently replaced by a default? Do error paths work, or only the happy path? Do the tests assert behavior or only exercise it? Any off-by-one, race, or stale-state window? |
| Readability | Are names specific (`data`, `temp`, `result` are findings)? Is control flow linear? Dead artifacts: no-op variables, compat shims, `// removed` comments? Could this be fewer lines without becoming cryptic? |
| Architecture | Does it follow an existing pattern or invent one, and is the invention justified? Are module boundaries intact? Is the new branch bolted onto an unrelated flow? When the same shape is tested by repeated conditionals, is a model or dispatcher missing? |
| Security | Is every trust boundary validated? Injection surface (SQL, shell, HTML, path)? Secrets in code or logs? Authorization checked on the server, not only hidden in UI? New dependency risk? |
| Performance | Only with evidence: N+1 queries, unbounded loops, allocation in a hot path, payload growth, missing index. Name the measurement; do not speculate. |

An abstraction earns its complexity at the third real use. Before that, duplication is cheaper.

## 5. Structural remedies

- Separate a nit from a design smell. A finding that needs a paragraph to explain is structural:
  propose the helper, state, policy, or dispatcher that removes the class of bug, not the patch that
  hides this instance.
- If the diff does two things, say so and split it. Refactors never ride with behavior changes.
- If the change is too large to review with confidence, that is the first finding: `BLOCKER — change
  size`, with a proposed split.

## 6. Severity and verdict

| Severity | Meaning | Example |
|---|---|---|
| `BLOCKER` | Breaks correctness, data, security, or the stated spec | Token check returns `null` on expiry and the caller treats it as authorized |
| `CONFLICT` | Two sources disagree and someone must decide | Standards doc says UTC; new code writes local time |
| `DRIFT` | Works, but diverges from the documented design | New endpoint bypasses the service layer |
| `NOTE` | Worth knowing, not blocking | Naming inconsistent with a neighbour |

Verdict: `GO` merge as-is · `ITERATE` named fixes, then re-review · `RETHINK` the approach is wrong ·
`KILL` do not merge this change.

## 7. Verify claims, do not trust them

- Docstrings, comments, and PR descriptions are claims. Open the implementation before repeating one.
- A change that affects runtime behavior gets a real run or a real API call; mocks alone do not prove
  the contract.
- A bug fix must show RED before GREEN: reproduce the failure on the base commit, then show the fix
  passing. A fix with no failing-first evidence is unproven.
- A tool result is a claim too. `{status: "ok"}` from an action that only queued or parked the work
  is not evidence the effect happened: verify the file, the row, or the open tab before reporting it done.
- Quote the command and the output line that proves the point.

## 8. Report format

```
base: <sha>  head: <sha>  spec: <link or absent>

## Standards
- BLOCKER src/auth.ts:42 — token check returns null on expiry; guard at the call site or return 401
  from middleware. [verified: repro test_auth_expired.py]
- NOTE src/auth.ts:88 — `data` holds the parsed claims; rename to `claims`.

## Spec
- DRIFT — spec asked for rate limiting per key; implementation limits per IP.

## Verdict: ITERATE
```

Three lines per finding: what, coordinate plus evidence, fix options. No praise, no diff summary, no
"overall this looks good". Findings and verdict only.

## Red flags

| Thought | Reality |
|---|---|
| "Tests pass, so it is correct" | Tests can assert the mock. Read what they assert. |
| "The docstring says it validates" | The docstring is a claim. Open the function. |
| "I'll merge both axes for a cleaner report" | Merging lets one axis mask the other. Keep them separate. |
| "That's just a nit" | If it needs a paragraph, it is structural. Propose the remedy. |
| "No spec, so I'll infer intent from the code" | That is the standards axis. Mark spec absent. |
| "The diff is huge but I'll skim it" | Change size is the first finding. Split before reviewing. |
| "`args.get('x') or 1` is a harmless default" | A default hides the malformed input that will one day arrive. Reject it at the boundary; default only where the spec calls the value optional. |

## Verification

- `base` and `head` are recorded and the diff was actually read.
- Every `BLOCKER` and `CONFLICT` has a `file:line` coordinate and an evidence line.
- Every bug fix shows a failing-first run and a passing run, quoted.
- The report ends with exactly one verdict.

## 9. Receive a review

The other side of this file. Feedback on your own change is a claim about the code: read it whole,
restate each item with a coordinate, and verify it against the source before implementing anything —
`references/receive-review.md` carries the full procedure, including when to push back and why an
unclear item blocks the clear ones.
