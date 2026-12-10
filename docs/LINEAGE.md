# Lineage — mechanism, source, and what changed

Every entry is a mechanism we kept, the public skill it came from, its license, and how our version
differs. No upstream file is copied; the overlap gate in `scripts/check.py` enforces it.

## code-craft

| Mechanism | Source | License | Our version |
|---|---|---|---|
| Two-axis review: Standards vs Spec, run separately, never merged | `mattpocock/skills → engineering/code-review` | MIT | Kept the separation, added the five quality dimensions, severity scale, verdict, and evidence rules. The upstream subagent step is optional here. |
| Five-axis quality review: correctness, readability, architecture, security, performance | `addyosmani/agent-skills → code-review-and-quality` | MIT | Compressed into a question table inside the Standards axis; added `file:line` evidence and structural remedies. |
| Smallest-complete-change ladder: skip → reuse → stdlib → dependency → one line → minimum | `DietrichGebert/ponytail` | MIT | Kept the ladder and the never-cut list; added the scope inventory, the test rule, and the `shortcut:` comment convention. |
| Chesterton's fence, behavior preservation, one-at-a-time simplification, Rule of 500 | `addyosmani/agent-skills → code-simplification` | MIT | Kept the principles; added the wiring checklist for module splits and the measured changelog. |
| Stop-the-line debugging, reproduce → localize → root cause | `obra/superpowers → systematic-debugging` | MIT | Added the 3-strike hypothesis-class switch, the caller grep, and the quoted RED→GREEN gate. |
| Implement from versioned official docs, never from memory | `addyosmani/agent-skills → source-driven-development` | MIT | Kept the fetch discipline; added the BAD/GOOD fetch examples and the conflict-surfacing rule. |
| Playwright recon-then-action, server lifecycle helper, networkidle pitfall | `anthropics/skills → webapp-testing` | Apache-2.0 | Kept the decision tree; added evidence capture, assertions, and the report format. |
| Security checklist: secrets, input, injection, authn/authz, XSS/CSRF, rate limits, data exposure, dependencies | `affaan-m/everything-claude-code → security-review` | MIT | Rewritten as a trust-boundary procedure with negative tests and a threat note; framework examples replaced by surface rules. |
| Scout/Critic roles and boundary-condition QA | Local `scout-critic`, `qa-boundary-deep-dive` | MIT | Merged into one red-team procedure with a four-quadrant boundary matrix and a no-invention rule. |

## deck-craft

| Mechanism | Source | License | Our version |
|---|---|---|---|
| One message per slide, pyramid structure, sizing by use, 1.5–2 min per live slide | `anthropics/skills → pptx` | Apache-2.0 | Kept the rules; added the title-as-claim test, the titles-only read, and the pre-read vs live split. |
| Slide hierarchy, type, color, chart form, archetypes | Local `slide-design-mastery` | MIT (ours) | Rewritten as a design reference with chart-form decision rules and projection-safe sizes. |
| Build pipelines and gotchas (python-pptx, pptxgenjs, sldIdLst editing) | `anthropics/skills → pptx`, local `powerpoint` | Apache-2.0 / MIT | Consolidated into one build reference; python-pptx detail is delegated to the `powerpoint` skill. |
| Image-per-slide pipeline for visual-first decks | `bytedance/deer-flow → ppt-generation` | MIT | Added as a branch with explicit trade-offs: no editability, no accessibility, text baked in. |
| Claim audit against ground truth | Local `audit-presentation-deck` | MIT (ours) | Rewritten around a claim table and recomputation. |
| Rendered visual QA and baseline diff | Local `deck-visual-qa`, `visual-qa`, `compare-screenshots`, `visual-taste-gate` | MIT (ours) | Merged into a two-stage gate with a defect report. |

## visual-craft

| Mechanism | Source | License | Our version |
|---|---|---|---|
| Ground the design in the subject; hero = most characteristic thing; boldness in one place | `anthropics/skills → frontend-design` | Apache-2.0 | Kept the principles; added the two-pass plan with an explicit genericness review. |
| AI-fingerprint calibration (cream + serif + terracotta, near-black + acid, broadsheet, SaaS card kit, template chrome) and typographic tells | `anthropics/skills → frontend-design` | Apache-2.0 | Kept the observations, rewrote the list, and tied each to a replacement move. |
| Direction, typography, imagery, motion | `gemini-frontend-design` | Apache-2.0 | Used as a cross-check; the published direction reference is our synthesis. |
| Ordered unslop passes (spacing, color, icons, copy, type, layout, details, visuals, motion) | Local `unslop`, `unslop-ui` | MIT (ours) | Rewritten as ten passes with "what not to break" per pass. |
| UX, accessibility, and performance critique | Local `impeccable` | MIT (ours) | Rewritten as an audit with severity, coordinates, and evidence. |
| Design token taxonomy and `DESIGN.md` | Local `design-md` | MIT (ours) | Rewritten with validation rules (no raw hex, every token used, dark mode via semantic layer). |
| Editorial measure/scale/rule weights, five magazine devices, cinematic key light and depth, CSS depth techniques | thanor.ai, adamarant, proofmatcher, Chrome visual-effects guide | Ideas (no code) | Synthesized into `richness.md` as measurable rules and a 10-point checklist. |
| Spatial UI, signature shaders, tactile mechanics, canvas sequence scrubbing, generative art | Matter.js docs, Three.js materials, The Book of Shaders, dithering write-ups, award-site case studies | Ideas (no code) | Synthesized into `signature.md` with a subject-fit matrix, gates, and fallbacks. |

## writing-craft

| Mechanism | Source | License | Our version |
|---|---|---|---|
| Structure → rhythm → diction, Thai tells, particle discipline, audit mode | Local `humanizer` (ours) | MIT | Condensed into a standalone reference; the full corpus stays in the `humanizer` skill. |
| English rhythm, concreteness, AI-tell removal | Local `humanizer → english-humanizer` | MIT | Rewritten as a four-pass edit with a tell list. |
| Staged long-document co-authoring | `anthropics/skills → doc-coauthoring` | Apache-2.0 | Kept the stages; added the reader test and the open-questions deliverable. |
| Skill anatomy, progressive disclosure, description rules, no-surprise rule | `anthropics/skills → skill-creator`, local `writing-for-agents` | Apache-2.0 / MIT | Merged into one authoring reference with a trigger test and a task test. |
| Voice capture and blind validation | A private local voice skill | Private | Method only; no personal voice data is published. |

## Deliberately dropped

- Verbatim copies of upstream skills (Matt Pocock's review and writing-for-agents, Google's
  frontend design) — replaced by the synthesized references above.
- Tool-specific data packs (`ui-ux-pro-max` palettes, `popular-web-designs` systems, the full Thai
  humanizer corpus). They stay separate skills and are routed to from the family.
- Canva-specific procedure. The deck family routes to Canva MCP when that is the host, but the
  method does not depend on it.
