---
name: browser-qa
description: "Drive a real browser to verify a web UI end to end."
license: MIT
metadata:
  author: stx
---

# Browser QA

Use when a change touches a web UI and "it renders" has to become evidence: a screenshot, a passing assertion, and a clean console.

## 1. Choose the path

```text
Is the page static HTML with no app runtime?
├── yes → read selectors from the file, drive it from file://
└── no (dynamic app)
    ├── server already up?  curl -sf http://localhost:5173 > /dev/null && echo up
    │   ├── yes → recon, then act
    │   └── no  → start it with the project's own command, wait for the port, then recon
    └── in both cases: wait for networkidle before reading the DOM
```

| Signal | Path |
|---|---|
| `.html` file, no build step, content in the source | static: selectors from the file, no server |
| Framework dev server (`vite`, `next dev`, `manage.py runserver`) | dynamic: server plus `networkidle` |
| Content appears only after fetch or hydration | dynamic: never assert on the first paint |
| Server up but serving an old build | restart or rebuild before asserting anything |

A static page that fails to match its source is dynamic in practice: switch paths, do not patch the assertion.

## 2. Start the server the project's way

Read the command from the repo — `package.json` scripts, `Makefile`, `compose.yaml`, README — not from memory.

```bash
mkdir -p qa
set -m                                   # background job gets its own process group
npm run dev > qa/server.log 2>&1 &
SERVER_PID=$!

for i in $(seq 1 60); do                 # wait for the port, not for a guess
  curl -sf http://localhost:5173 > /dev/null && break
  sleep 1
done
curl -sf http://localhost:5173 > /dev/null || { tail -40 qa/server.log; exit 1; }
```

- Wait on the port. `sleep 5` passes on a fast laptop and fails in CI.
- Read the curl exit code. `-o /dev/null` returns 23 (write error) under git-bash's native curl and looks like a dead server; redirect with `> /dev/null` instead.
- If the port never opens, print the log tail before failing; the cause is in it.
- Kill the group when done: `kill -- -"$SERVER_PID"`. On Windows, `taskkill /T /F /PID <pid>` from `cmd`.
- Prove the kill: `curl -sf` must fail afterwards. A leftover server serves the previous build and every assertion after it is fiction.
- Two servers (API plus front end) means two ports and two waits. A green front end on a dead API is a red herring.

## 3. Wait for the app, not the document

`page.goto()` resolves when the document loads. A framework app renders after that.

```python
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page(viewport={"width": 1280, "height": 720})
    page.goto("http://localhost:5173/orders")
    page.wait_for_load_state("networkidle")   # hydration and first fetch settled
    # read the DOM only past this line
    browser.close()
```

- `networkidle` means no network connections for 500 ms. An app with a websocket or a polling loop never reaches it and the call times out: fall back to `page.wait_for_selector("[data-testid=order-table]")` and record which wait you used.
- `wait_for_timeout(3000)` is a fixed bet on a variable machine. Use it only to widen a known race while investigating, never as the primary wait.
- Headless is the default. A headless-only failure and a headed-only failure are both findings; say which one you saw.

## 4. Recon before action

Inspect the rendered page, choose locators from what exists, then act. A selector guessed from source costs one retry per guess.

```python
page.screenshot(path="qa/01-orders.png", full_page=True)
print(page.url, page.title())
print(page.locator("table tbody tr").count())
print(page.locator("button, a, input, select").all_inner_texts()[:20])
```

Locator preference, strongest first:

| Order | Locator | Why |
|---|---|---|
| 1 | `get_by_role("button", name="Save")` | survives markup churn, matches what a user sees |
| 2 | `get_by_label("Email")` | tied to the accessible name |
| 3 | `[data-testid=...]` | stable when the repo already ships them |
| 4 | CSS path | breaks on refactor; use when nothing above exists |
| 5 | `nth(i)` or coordinates | last resort; record the index you used |

Act one step at a time, capturing after each step.

## 5. Capture evidence as you go

Register the listeners before navigation, so errors thrown during load are caught.

```python
console, failed = [], []
page.on("console", lambda m: console.append(f"{m.type}: {m.text}") if m.type in ("error", "warning") else None)
page.on("pageerror", lambda e: console.append(f"pageerror: {e}"))
page.on("requestfailed", lambda r: failed.append(f"{r.method} {r.url} {r.failure}"))
page.goto(url)
page.wait_for_load_state("networkidle")
```

- One screenshot per step, numbered: `qa/03-after-save.png`. The number matches the report row.
- Read `console` and `failed` after each step, not at the end; the association between a click and an error is the evidence.
- A request that fails while the UI shows success is a finding even when the screen looks correct.
- Store artifacts under a directory that survives the run, and never commit a `storageState` file: it holds live session cookies.

## 6. Assert, do not eyeball

Four assertions cover most UI claims. Write them; do not describe them.

```python
from playwright.sync_api import expect
import re

expect(page.get_by_role("heading", name="Orders")).to_be_visible()
expect(page.locator("table tbody tr")).to_have_count(3)
expect(page).to_have_url(re.compile(r"/orders/\d+$"))
assert [e for e in console if e.startswith("error")] == [], console
```

- Visible text: assert the exact string a user must see, not a substring of a container.
- Count: assert before and after an action. "Some rows" is not a claim.
- URL: assert after navigation and after any redirect.
- Console: zero `error` entries. Read warnings, then either explain them in the report or fix them.

## 7. Pitfalls

| Pitfall | Symptom | Fix |
|---|---|---|
| Stale cache or old bundle | new code, old UI | new context per run (`browser.new_context()`), restart the dev server |
| Animation | click lands on a moving target | `page.emulate_media(reduced_motion="reduce")` or inject `*{animation:none!important;transition:none!important}` |
| Auth state | every run redirects to `/login` | seed a user, log in once, reuse `storageState` from a git-ignored path |
| Viewport | desktop passes, phone breaks | assert at 1280x720 and 390x844; the default hides overflow |
| Timing | passes locally, fails in CI | replace sleeps with waits on state |
| Hydration | text visible, handler dead | click, then assert the effect, not the label |

## 8. Report

```
target: http://localhost:5173  browser: chromium (headless)  viewport: 1280x720
1. open /orders      expected 3 rows          actual 3 rows            qa/01-orders.png
2. click Save        expected toast "Saved"   actual no toast, 500     qa/02-save.png
   console: error "POST /api/orders 500"   failed: POST /api/orders 500
verdict: ITERATE — BLOCKER at step 2, save is a no-op behind a 500
```

One to three lines per step: action, expected against actual, evidence path, then any console error or failed request under it. Findings use the shared severity words; the verdict uses `GO`, `ITERATE`, `RETHINK`, or `KILL`. State what was not tested and why, in one line.

## Red flags

| Thought | Reality |
|---|---|
| "The page loaded, so it works" | Load is not render and render is not behavior. Assert the effect. |
| "I'll wait three seconds" | A fixed wait passes on your machine and fails on the next one. |
| "The selector is in the source, it must exist" | Source is a claim. Read the rendered DOM. |
| "The screenshot looks fine" | Fine is not an assertion. Text, count, URL, console. |
| "Console errors are unrelated" | Prove it or report it. |
| "The server was already running" | It may serve the previous build. Restart and re-check. |
| "It passed headed, close enough" | Headless is the CI path. Report which mode you ran. |

## Verification

- The script exits 0 on the fixed build and non-zero on the broken one; both runs are quoted.
- Screenshots exist at the paths named in the report, and the step numbers match the file names.
- The console assertion is in the script, not only in the report text.
- The server is gone after the run: `curl -sf http://localhost:5173` fails.
