---
name: security
description: "Review a change for security: boundaries, secrets, injection, authz, abuse."
license: MIT
metadata:
  author: stx
---

# Security review

Use when a change touches authentication, authorization, user input, secrets, file uploads, payments,
API endpoints, or data that must not leak.

## 1. Model the trust boundary before reading the diff

- List every entry point the change adds or touches: HTTP handler, queue consumer, CLI argument, file
  upload, webhook, cron, websocket.
- For each, write one line: who can call it, what they control, what they must never reach.
- Mark the boundary: untrusted input → validate → authorize → act. Anything past the boundary is
  trusted only because a check ran, not because of where it came from.
- A hidden button is not a check. The server enforces; the client suggests.

## 2. Secrets

- No secret in source, fixtures, tests, logs, error messages, or a client bundle.
- Load from the environment or a secret manager; fail closed when the value is missing.
- Keep `.env*` out of git; scan history with `gitleaks detect` or `git log -p -S '<known-prefix>'`.
- A secret that touched a log line or a commit is burned: rotate it, do not delete the line and move on.

## 3. Input validation

- Validate with an allowlist schema at the boundary; reject unknown fields instead of ignoring them.
- Check type, range, length, encoding, and size before any use.
- File uploads: cap size, sniff the real type (not only the header), allowlist extensions, store outside
  the web root, and generate the stored name.
- Never interpolate input into SQL, shell, HTML, a path, a URL, or a redirect.

## 4. Injection surfaces

| Surface | Rule | What to look for |
|---|---|---|
| SQL | Parameterized queries only | String-built WHERE/ORDER BY, raw ORM fragments, `LIKE` concatenation |
| Shell | Argument arrays, no shell interpolation | `shell=True`, `exec`, backticks with user data |
| HTML | Escape by default | `dangerouslySetInnerHTML`, `v-html`, template `safe` filter |
| Path | Resolve, then prefix-check | `..`, absolute paths, symlinks, user-named files |
| SSRF | Allowlist hosts and schemes | URL fetchers, webhooks, image proxies, metadata IPs |
| Redirect | Relative or allowlisted | `next=`, `return_to=`, `Referer`-driven jumps |

## 5. Authentication and authorization

- Authenticate before authorize; authorize each object access, not the route alone (IDOR).
- Deny by default. Check permission server-side on each request; never trust a role claim from the body.
- Tokens: `HttpOnly`, `Secure`, `SameSite` cookies; short-lived access plus rotation; never
  `localStorage` for session tokens.
- Invalidate sessions on logout, password change, and privilege change.
- Multi-tenant: scope every query by the tenant id taken from the session, never from the request body.

## 6. Browser-side controls

- CSP starts at `default-src 'self'`; no `unsafe-inline` or `unsafe-eval` without a dated removal plan.
- CSRF: `SameSite` cookies plus a token on state-changing requests.
- CORS: explicit origins; never `*` together with credentials.
- Cookies: `HttpOnly`, `Secure`, narrow `Path`, and `__Host-` prefix where possible.

## 7. Abuse and cost

- Rate limit per IP and per identity; stricter on login, search, export, and anything expensive.
- Payments and writes: idempotency keys, replay protection, and an audit row.
- Cap payload size, request time, page size, and fan-out. An unbounded loop over user input is a DoS.

## 8. Data exposure

- Logs: no passwords, tokens, full card numbers, or personal data; redact at the call site.
- Errors: generic to the user, detailed to the server with a correlation id. No stack traces in responses.
- Responses: return only the fields the caller needs; guard against mass assignment.
- At rest: encrypt sensitive columns; protect backups with the same rigor as the database.

## 9. Dependencies and supply chain

- Commit the lockfile; run the ecosystem audit in CI (`npm audit`, `pip-audit`, `cargo audit`).
- Pin versions; review postinstall scripts; refuse unknown registries and git URLs.
- Remove unused dependencies. An unused package is still an attack surface.

## 10. Verification: prove it with negative tests

| Test | Expected |
|---|---|
| Request without a session | `401` |
| Request with the wrong role | `403` |
| Invalid or oversized input | `400` / `413` |
| Same object id from another tenant | `404` or `403`, never the object |
| Burst above the limit | `429` |
| Secret scan | no findings |
| Dependency audit | exit 0 |

Write the threat note in the change description: entry points, boundary, checks that ran, residual
risk. Three lines is enough; silence is not.

## Red flags

| Thought | Reality |
|---|---|
| "The UI hides the button" | The request can be replayed without the UI. Authorize on the server. |
| "It is internal only" | Internal networks are reachable from a compromised laptop. |
| "We will add auth later" | Later ships. Auth is a merge blocker, not a follow-up. |
| "The ORM handles injection" | Raw fragments, `order_by` strings, and `extra()` do not. |
| "The token is short-lived" | Short-lived tokens in `localStorage` are still one XSS away. |
| "The happy-path test passes" | It proves nothing about 401, 403, 400, 429. Add the negative tests. |
| "No secrets in the diff" | Check history and build output, not only the working tree. |

## Verification

- Every entry point has a boundary line and at least one negative test, quoted with its status code.
- Secret scan and dependency audit both exit 0, quoted.
- The change description carries the threat note: entry points, checks, residual risk.
