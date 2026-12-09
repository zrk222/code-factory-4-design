# Prestige Design

Review one app route before opening a pull request. Prestige checks the layout
your browser renders at desktop and phone widths, and flags hidden content,
page overflow, overlapping sections, and missing visible actions.
It also checks HTML and CSS against your approved design tokens and helps your
coding agent plan the interface.

## Run your first browser check

Start your app as usual and pick a route with a primary action that a fresh
browser can open. With Python 3.11 or newer, run these commands and replace the
URL with your route.

```sh
python -m pip install "code-factory-4-design[render]==0.8.0"
python -m playwright install chromium
prestige render-audit http://localhost:3000 --out-dir .prestige/render
```

Open `render-receipt.json` in `.prestige/render` and follow the screenshots
listed for each viewport. A pass covers the initial render in headless Chromium at
1440×900 and 390×844. Use interaction tests, accessibility checks, and native
device runs to cover behavior beyond that first render.

Try `prestige challenge page.html` on a local HTML page to see whether the
design gate rejects deliberately hidden, overflowing, and actionless versions.

## Seven-lens critique

`prestige critique` turns visual review into a compact, machine-readable
receipt spanning visual hierarchy, composition, color, affordance, information
density, typography, and brand consistency:

```bash
prestige critique site.html --css site.css --json
prestige critique site.html --design DESIGN.md --challenge --strict --out .prestige/critique.json
```

Every finding uses an Observation / Problem / Fix shape and labels its evidence
as `deterministic` or `heuristic`. Only deterministic P1/P2 findings block
strict mode. Heuristic judgments carry confidence and never masquerade as
measured conversion or accessibility conformance.

The challenge creates seven isolated defects and must reject all seven before
emitting `CRITIQUE_MUTATIONS_REJECTED`. Optional `DESIGN.md`, `MOOD.md`, and
`VOICE.md` contracts are hashed when present and reported as missing when
absent; their bodies are never copied into the receipt.

## Prestige states demo page

The published [0.8.0 package](https://pypi.org/project/code-factory-4-design/0.8.0/)
includes the render audit, token checks, and critique. The source checkout also
includes interaction-state checks, recorded browser journeys, and a mobile UI
builder skill. See [interaction states](docs/PRESTIGE_STATES.md) and
[browser journeys](docs/HABIT_ENGINEER.md).

`references/prestige-design-system.html` is the interactive companion to
`docs/PRESTIGE_STATES.md`: a fictional demo component library showing the
4-state patterns, spatial anchors, focus rings and recovery flows the states
lane checks for. All surfaces are illustrative; nothing on the page is a real
account or receipt.

## Use Prestige with Code Factory

Code Factory can emit blocked `web`, Expo `mobile`, and supervised
`agent-ui` starters from one reviewed prompt or PRD. Prestige is the
user-facing proof lane after generation: compile a purpose-fit design brief,
apply the committed tokens, capture desktop and mobile render evidence, and
challenge hidden, overflowing, overlapping, or action-hollow mutants.

```mermaid
flowchart LR
    A["Intent"] --> B["Build and gate"]
    B --> C["Compile and verify"]
    C --> D["Signed receipts and human-owned ship"]
```

Keep the route receipt and screenshots with the generated starter so a reviewer
can inspect the route, viewport, and failing check. Use the app's journey tests
for recorded interactions and AppForge's supervised device evidence for native
device behavior.

## Workflow at a glance

```mermaid
flowchart LR
    A["User journey or page brief"] --> B["Select workflow and purpose"]
    B --> C["Build premium UI"]
    C --> D["Audit five laws"]
    D --> E["Score bias, CTA, hook, mobile, and purpose fit"]
    E -->|"fails"| F["Fix ranked recommendations"]
    F --> D
    E -->|"passes"| F2["Lint frozen DESIGN.md tokens"]
    F2 -->|"off-token"| F["Apply localized token correction"]
    F2 -->|"on-token"| G["Mutation-check exercised tokens"]
    G -->|"passes"| H["Ship UI with design receipt"]
```

## Install into your agent (any OS)

```bash
python install.py                 # Windows / macOS / Linux (installs + verifies)
# then, inside your project:
prestige install claude           # or: codex · opencode · cursor · generic
```
That drops `SKILL.md` where your agent auto-reads it. From then on, any
"design a landing page / make this premium / build a checkout" request triggers
the skill.

## What the agent gets

**A design contract (`SKILL.md`)** encoding five laws it applies every time:

1. **The 50ms Halo** — hero section, one bold headline, high-fidelity cover imagery.
2. **Cognitive Fluency** — Hick's/Miller's Law, extreme whitespace, one goal per section, `line-height ≥ 1.6`.
3. **Trust Engineering** — security + social-proof cues at decision points, total price incl. fees upfront, guest checkout.
4. **Peak-End Rule** — micro-interactions at the peaks, inline form validation, a rewarding confirmation ending.
5. **Horn-Effect Defense** — one Visual DNA in CSS variables, mobile-first stability, no dated cues.

**An executable linter (`prestige audit`)** that scores generated HTML/CSS on all
five laws and **hard-fails on major functional flaws** — because the skill's one
non-negotiable rule is *never let aesthetics mask a broken primary action or an
inaccessible UI.*

```bash
prestige scaffold site.html        # premium starter (scores 100/100)
prestige brief PRD.md --purpose developer # opinionated design brief before UI work
prestige audit site.html           # score the five laws + catch Horn-Effect triggers
prestige purpose site.html --purpose developer  # opinionated purpose-fit audit
prestige audit site.html --strict  # exit 1 if failing — use as an agent/CI gate
prestige audit . --strict          # apply the same checks to each HTML page
```

Directory audit reports per-page five-law scores for up to 200 local HTML
files. It skips generated directories and links and passes only when each
eligible page passes. `prestige states <file>` measures interaction-state
coverage on its own scale.

## Design brief compiler

Prestige now compiles an opinionated Visual DNA before implementation and
collects browser evidence after implementation:

```bash
prestige theme developer --out prestige.theme.json
prestige brief PRD.md --purpose developer --out DESIGN_BRIEF.md
prestige audit app.html --strict
prestige render-audit app.html --out-dir .prestige/render
prestige challenge app.html --purpose developer --workflow product
```

`theme` controls palette semantics, typography, density, spacing, geometry,
imagery, motion, trust placement, and purpose-specific anti-patterns.
`render-audit` captures desktop and mobile screenshots and blocks hidden pages,
horizontal overflow, incoherent region overlap, and missing visible actions.
`challenge` proves the instrument rejects hidden, mobile-broken, and
action-hollow mutants before its receipt can enter a Factory Passport.

To try the checkout features, run `python -m pip install ".[render]"` from the
Prestige repository. Add `--ready-selector '[data-ready]'` when the route
renders after load. The audit reports redirects so you can check the intended
route. A failed capture can produce a receipt without new screenshots. Use the
files named by the receipt.

When attaching an app-route receipt with `prestige pr`, pass the same URL with
`--render-target`. For file captures, the receipt binds the HTML bytes and
screenshots. Rerun it when linked stylesheets or scripts change. Older render
receipts can be opened in a report and need a fresh capture for a passing PR
verdict.

`prestige brief` turns a PRD or page brief into an opinionated design contract:
the audience psychology, purpose-fit directives, anti-patterns, required
sections, and verification commands. Use it before generating UI so the agent
does not pick a generic landing-page style for a developer tool, healthcare
workflow, fintech surface, marketplace, SaaS dashboard, luxury brand, or
editorial page.

The brief is intentionally prescriptive. A developer tool should lead with
docs, commands, screenshots, GitHub/demo trust, and receipts. A healthcare
workflow should feel calm, consent-aware, private, and clinically restrained.

## v0.6.1 - Mutation-Verified Design Contracts

`verify-tokens` is the differentiator: it mutation-tests the committed token
contract, proving that every token the page actually exercises can make the
gate fail. A contract that cannot fail is decoration; a surviving mutation is
reported as `HOLLOW_TOKEN`.

Prestige consumes an upstream-compatible YAML contract subset from the alpha
[`DESIGN.md` format](https://github.com/google-labs-code/design.md)
(colors, typography, spacing, and rounded), while continuing to read the
legacy fenced-JSON format generated by Prestige 0.6.0. It is a frozen,
committed contract during a gate run, never a live Figma or design-system
query. Literal CSS values are checked against it and an `OFF_TOKEN` finding
includes a localized nearest-token correction.

```bash
prestige tokens init                         # writes an upstream-compatible DESIGN.md subset
prestige tokens lint page.html --strict      # diagnoses and exits non-zero for OFF_TOKEN, CONTRACT_MISSING, or CONTRACT_INVALID
prestige verify-tokens page.html             # mutation-checks every exercised token
```

`verify-tokens` temporarily removes every token exercised by the page. If a
page still passes after a used token is removed, the receipt reports
`HOLLOW_TOKEN`. The command also refuses to certify a page that already has an
off-token baseline. This keeps the correction local and reversible: `5px` is
reported with its nearest allowed value; Prestige never regenerates a layout to
fix a token mismatch.

Malformed contracts are rejected with the parser diagnostic and a non-zero
exit in strict mode. This is compatibility for the supported token contract,
not a claim to implement or replace the upstream document linter.

## v0.7 - Proof That Developers Can Act On

Prestige now turns a token finding into a local, reviewable repair path:

```bash
prestige init --root . --out DESIGN.md                 # scan a proposed contract; review it before gating
prestige pr page.html --design DESIGN.md --root .       # JSON, HTML, Markdown, and annotation artifacts
prestige ci init --platform github --page page.html     # copy-paste pull-request workflow
prestige benchmark --json                               # measured fixture outcomes, never hand-typed rates
```

`prestige pr` creates a static proof viewer plus a compact PR summary. It
separates blocking **contract failures** (`OFF_TOKEN`), blocking **proof
failures** (`HOLLOW_TOKEN`), and non-blocking design advisories. Each literal
contract failure includes the approved nearest value and literal source
references when they can be found. Suggested repairs are reviewable; Prestige
does not silently change product code.

The included benchmark suite covers static HTML, compiled React CSS Modules,
and compiled Tailwind CSS fixtures. Its true/false-positive results are derived
from committed labels at runtime. They are fixture evidence, not a claim of
production framework coverage or flake rate. See [ADOPTION.md](docs/ADOPTION.md)
for the workflow, CI templates, and exact evidence boundary.

Example on a deliberately clunky page:
```
Overall: 18/100   Verdict: NEEDS WORK
halo:15  fluency:20  trust:20  peak:20  horn:15
⛔ HARD FAILURES (fix before shipping — function over aesthetics):
   MAJOR_FLAW: primary action button has no accessible label/text.
   ✗ [trust] T_NO_SECURITY: Transactional UI with no security cue near actions.
   ✗ [horn]  C_NO_VIEWPORT: Missing viewport meta — mobile layout will break.
```

## The workflow the skill teaches

`Discovery` (audit the journey for trust gaps) → `Build` (apply the five laws)
→ `Verify` (`prestige audit`, fix flags, then present). The agent treats a
failing audit like a failing test — which is exactly how "premium" stops being
a vibe and becomes a checkable property.

## The psychology, sourced
Halo Effect & the 50ms window · Aesthetic-Usability Effect · Hick's & Miller's
Law · Fitts's Law · Peak-End Rule · Negativity/Horn Effect. Detailed playbooks
in `references/` (hero-halo, cognitive-fluency, trust-engineering, peak-end).

## v0.2 — deeper psychology, stricter scoring, five workflows

- **Cognitive Bias Engine** — six research-backed biases (Von Restorff, Anchoring,
  Social Proof, Loss Aversion, Reciprocity, Cognitive Fluency) with detectors,
  quality scoring, and precise recommendations.
- **CTA & Hook Verification** — scores whether your call-to-action and headline
  are engineered to convert (weak-verb detection, reader-focus, power words,
  CTA-competition penalty) with exact rewrites.
- **Strict Mobile Judge** — thumb-reach tap targets, viewport discipline, real
  breakpoints, legible base text, sticky-CTA guidance — because trust breaks on
  mobile first.
- **Five Design-Principle Workflows** — Conversion Architect, Luxury Minimalist,
  Trust Engineer, Editorial Storyteller, Product-Led Pragmatist. Each is a
  distinct optimization strategy that re-weights the score.
- **Precision Scoring** — `prestige score <file> --workflow <key>` fuses laws +
  biases + CTA/hooks + mobile into a 0–100 conversion-readiness grade with
  **recommendations ranked by conversion impact**.

```bash
prestige workflows                          # see the five lenses
prestige score site.html --workflow trust   # precise score + ranked fixes
prestige score site.html --strict           # exit 1 if not conversion-ready
```

Grounded in established design research, the psychology profiles are design
hypotheses and lint rules, not measured
conversion lift. Product conversion claims require the project's own experiment
or analytics receipt.

## v0.3 - purpose-fit design judgment

Workflows answer **what the page optimizes for**. Purpose lenses answer **what
psychological job the design must do for this audience and domain**.

Prestige now ships deterministic purpose-fit profiles:

- `developer` - concrete proof, docs, CLI/API clarity, GitHub/demo trust.
- `healthcare` - calm reassurance, privacy, clinician proof, no miracle hype.
- `fintech` - security, transparent fees/rates, control, compliance cues.
- `luxury` - restraint, craft, whitespace, fewer louder elements.
- `marketplace` - bilateral buyer/seller trust, reviews, protection, comparison.
- `saas` - product visibility, integrations, ROI, low-friction activation.
- `editorial` - narrative rhythm, sources, evidence, satisfying end beat.

```bash
prestige purposes
prestige purpose site.html --purpose healthcare --strict
prestige score site.html --workflow trust --purpose healthcare
```

The purpose gate scores intent clarity, proof fit, visual theme fit, action
language, and purpose-specific anti-patterns. This makes Prestige more
opinionated in the right way: not just "pretty," but fit for the decision the
interface exists to change.

## License
Dual-licensed **Apache-2.0 OR MIT** — pick whichever your project prefers.
## Criterion attribution

Prestige 0.2.1 wraps its existing five per-law scores in the factory attribution
envelope. Run `prestige audit page.html --json` to receive one unit per design
criterion, its score and threshold, and the unchanged overall verdict.
[![CI](https://github.com/zrk222/code-factory-4-design/actions/workflows/ci.yaml/badge.svg)](https://github.com/zrk222/code-factory-4-design/actions/workflows/ci.yaml)
[![PyPI](https://img.shields.io/pypi/v/code-factory-4-design.svg)](https://pypi.org/project/code-factory-4-design/)

## Habit design

Install the App Habit Engineer skill with `prestige install codex --skill app-habit-engineer`. Replay your app's existing Playwright tests to audit matched journeys and attach recovery findings to the design PR report. Use `prestige habit-remediate` for JSX/TSX structural repairs and `prestige brief --components` to design with the app's own components. [Commands and example](docs/HABIT_ENGINEER.md)

## Mobile UI builder

Install the Prestige Mobile UI Builder skill with `prestige install codex --skill mobile-ui-builder`. It is a deterministic execution harness for AI agents building native mobile interfaces (SwiftUI, React Native/Expo): a 15-step pipeline that enforces the 4 Prestige pillars (commodity ceiling, design-theater defense, macro spatial consistency, service recovery) with a static linter quality gate, plus reference component libraries for both stacks in `references/`. The packaged linter lives at `prestige_design/skills/mobile-ui-builder/tools/prestige_audit-v2.py`; the canonical in-repo gate is the `prestige states` lane (see docs/PRESTIGE_STATES.md).
