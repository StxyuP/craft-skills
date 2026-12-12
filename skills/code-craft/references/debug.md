---
name: debug
description: "Find the root cause of a failure and fix it once."
license: MIT
metadata:
  author: stx
---

# Debug a failure

Use when a test fails, a bug reproduces, or behavior contradicts the code, and you need the cause rather than a patch over it.

## 1. Stop the line

A red test blocks new work. Not "noted and continued" — blocked.

- Freeze the branch: no feature commit, no refactor, no dependency bump until the suite is green again.
- Record the failure before touching anything: the command, the full output, `git rev-parse HEAD`, and `git status --short`.
- Keep the failing state. Do not stash it, revert it to make CI pass, or mark the test `skip`.

The line stops for the repository, not for one file. A failure in `parse` can come from a change in `config`, and continuing work in `config` moves the ground under the investigation.

## 2. Reproduce

A failure you cannot re-run is a rumor. Get one command that fails on demand — and treat that
command as a product to tighten, not a hurdle to clear once. A loop that goes red on this bug is
worth more than any amount of staring at the code; every later step just consumes it.

Build it, roughly in this order: a failing test at the narrowest seam that reaches the bug; an
HTTP call against a running dev server; a CLI invocation diffed against a known-good output; a
headless-browser script asserting on DOM, console, or network; a replayed captured trace; a
throwaway harness with the dependencies stubbed. Then tighten it:

- **Faster:** cache the setup, skip unrelated init, narrow the scope to the one test.
- **Sharper:** assert the user's exact symptom, not "did not crash".
- **Steadier:** pin the clock, seed the RNG, isolate the filesystem, freeze the network.

A 30-second flaky loop is barely better than no loop. For a bug that fires only sometimes, the goal
is a higher reproduction rate, not a clean repro: loop the trigger, parallelize, add stress, narrow
the timing window until the failure is common enough to debug against.

Done means one named command, already run at least once, that is red-capable on this bug,
deterministic (or pinned at a high rate), fast, and runnable unattended. Reading code to build a
theory before that command exists is the failure this section prevents; if no loop can be built,
say so, list what was tried, and ask for the reproducing environment or a captured artifact instead
of hypothesizing without one.

| Step | Command shape | Rules out |
|---|---|---|
| One test | `pytest tests/test_parse.py::test_empty -q` | sibling tests masking or polluting it |
| Same fixture state | clear shared singletons in the fixture (scopes, queues, caches) | grants or side effects from one test silently passing or failing the next |
| Verbose | `-vv` (pytest), `--reporter=verbose` (vitest), `-v` (go test) | truncated assertion detail |
| Isolated | `-p no:randomly` (pytest-randomly), `-n0` (pytest-xdist), `--runInBand` (jest), `-count=1` (go test) | order dependence, cache, parallel race |
| Same box | `docker compose run --rm app <cmd>` | host toolchain drift |

Then shrink. Halve the input, drop fixtures, stub the dependency, delete assertions that already pass. Stop when removing one more line makes the failure vanish; the last line you removed is a suspect, not noise.

If it does not reproduce, stop fixing and start recording: runtime versions (`node -v`, `python -V`), the data, the timestamp, the request id. Write the conditions into the issue. A fix for an unreproduced bug cannot be verified, so it is a guess with a commit message.

## 3. Localize

Read the error before reading the code. The line that raises is rarely the line that is wrong.

- Take the last frame in your own source, not the first frame in a framework. Quote it as `file:line` and read the value that frame received.
- Trace the bad value backwards. At each call level ask whether the value is already wrong. The defect sits between the last level where it is correct and the first where it is not.
- For a regression, bisect commits. `git bisect run` needs a command whose exit code answers the question.

```bash
git bisect start
git bisect bad HEAD
git bisect good v1.4.2
git bisect run npx vitest run src/parse.test.ts
```

Exit 0 marks good, non-zero marks bad, `125` skips the commit (build broken there). Put the resulting sha in the issue.

- For a bad input, bisect the input instead: cut the payload in half, keep the half that still fails, repeat. Ten iterations take 1000 fields to one.
- Run one probe per execution. Two edits per run produce one bit of information and two suspects.

## 4. Hypothesize and falsify

Write the prediction before the probe. A probe with no prediction confirms whatever it shows.

| Field | Example |
|---|---|
| Hypothesis | `parse_duration` floors before multiplying |
| Probe | call it with `"1.9s"`, print the return |
| Predicted | `1.0`, not `1.9` |
| Observed | `1.0` → survives; `1.9` → dead, do not patch around it |

- Change one variable per probe: same input, same environment, one difference.
- A hypothesis that survives three probes is still a hypothesis. Write `[hypothesis]` until a probe makes it `[verified]`.
- Keep probe scripts in the scratch directory. They become the regression test in step 7 or they get deleted; they do not stay in `src/`.

## 5. Three strikes, then change class

Three failed fixes on the same hypothesis mean the hypothesis is in the wrong class, not that it needs a fourth attempt.

| Class | Signature | Discriminating probe |
|---|---|---|
| Data | fails on specific rows, passes on fixtures | run the real row through the function; print types, not values |
| Concurrency | passes alone, fails under load or order | run single-threaded (`-n0`), then with 50 parallel calls |
| Environment | fails in CI or a container, passes locally | diff `env`, versions, locale, timezone, filesystem case |
| Dependency | broke without a change in your code | `git log -p <lockfile>`; pin the previous version and re-run |

Name the class before the fourth probe. "It must be the parser" after three parser fixes is the moment to test whether the parser is reached at all: log at the entry point.

## 6. Fix the root cause, once, in shared code

A guard at each caller is the same bug copied with a delay. Fix where the invariant belongs.

- List every caller before editing: `rg -n "parse\(" src tests`. Paste the list into the report.
- For each caller, state the contract it relies on. Two callers relying on different contracts mean the function has two jobs, and the fix is a split rather than a branch.
- Place the check where bad input first becomes possible: validate, return an error, or raise — choose one and apply it at that boundary.

| Symptom fix | Root fix |
|---|---|
| `[...new Set(rows)]` in the view | the JOIN that produces duplicate rows |
| `if (x == null) return` at six call sites | the function that returns `null` for a missing record |
| retry loop around a flaky call | the race the retry hides |

Do not bundle. The fix commit holds the fix and the regression test, nothing else.

## 7. The failing case becomes a test

- Put the test at the narrowest public seam that observes the bug — the function contract, the
  HTTP response, the CLI output — never against an internal. A test coupled to internals breaks on
  every refactor that preserves behavior, and teaches you nothing when it goes red for the wrong
  reason. Name the seam before writing the test; if the only reachable seam is an internal detail,
  that is a design finding, not a testing convenience.
- Assert the observed wrong behavior as the expected right one: exact value, exact error type.
- Name it after the behavior that broke: `test_empty` or `test_empty_returns_dict`, not `test_parse`.
- Run it against the unfixed code first: stash the fix, run, unstash. It must fail.
- After the fix it passes, and the full suite stays green.

## 8. RED before GREEN, quoted

The report carries two transcripts, not a summary of them.

```text
$ pytest tests/test_parse.py::test_empty -q
FAILED tests/test_parse.py::test_empty - AssertionError: assert None == {}
1 failed in 0.19s

$ pytest tests/test_parse.py::test_empty -q
1 passed in 0.04s
```

Missing first transcript: the fix is unverified. Identical transcripts: the test does not cover the bug.

## 9. Report

```
bug: parse("") returns None instead of {}
cause: the empty branch returns before building the dict — src/parse.py:41
callers: src/report.py:88, src/cli.py:12 (both expect a dict; unchanged)
fix: return {} from the empty branch — src/parse.py:41
test: tests/test_parse.py::test_empty
red:   FAILED tests/test_parse.py::test_empty - AssertionError: assert None == {} — 1 failed
green: 1 passed; full suite green, 0 failed
```

One screen. Coordinates, not narrative.

## Red flags

| Thought | Reality |
|---|---|
| "The test is probably wrong" | Verify it. A broken test gets repaired in its own commit, with the reason. |
| "I'll skip this one and come back" | A skipped red ships as a bug. The line stops. |
| "It works now" | Without a cause it will fail again, with no way to recognize it. |
| "One more fix attempt" | Three failures changed the class. Go to step 5. |
| "I'll add a null check here and here" | Two guards, one cause. Grep the callers. |
| "Reproducing takes too long" | A fix you cannot re-run is a guess. |
| "The stack trace points at the framework" | The last frame in your code holds the bad value. Read it. |
| "I'll fold the fix into the next commit" | The next commit builds on a broken floor. |

## Verification

- The failing command and its output are quoted in the report, captured before the fix.
- The regression test fails when the fix is reverted:

  ```bash
  git stash push -- src/parse.py
  pytest tests/test_parse.py::test_empty    # must fail
  git stash pop
  ```

- `rg` output lists every caller of the changed function; each is updated or unchanged on purpose.
- Full suite green, build green, and the original scenario run once by hand.
- The report names the feedback-loop command used, and the seam the regression test asserts at.
