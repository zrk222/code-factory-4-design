# The 15-Step Deterministic Execution Pipeline

Five phases, fifteen discrete steps, modeled on the Nessie development
methodology and Cash App's Builder Lab. The agent executes them in order.
Phases 1-2 are code-first; no pixels before the logic works.

## Phase 1: Zero-Pixel Functional Spike & Scope Pruning

**Step 1: Code-First Functional Prototype (no Figma).** Execute a raw, working
code spike to solve the core problem immediately. Do not open design tools
before verifying the underlying product logic works with real or simulated
data.

**Step 2: Single-User Feature Pruning & Human Review Gate.** Simplify to the
single core user flow. Strict rule: any data inferred or guessed by the AI
requires an explicit review/confirmation step before saving.

## Phase 2: Category Design Language & System Foundations

**Step 3: Category Language Alignment.** Analyze top-performing apps in the
target category through our mob-intel MCP (`wmm-full-intel`): query the mob-ui
design corpus tools (`mobbin_stats`, `mobbin_harvest`) for real category
screens, and the store-intel tools (`app_search`, `charts_snapshot`, `movers`)
for category
leaders. Adopt established category signals (calm trust blue for fintech,
moody dark tones for personal vaults). Fall back to manual category research
only when the MCP is unreachable.

**Step 4: Lock Mathematical System Primitives.** Enforce rigid design tokens:
dual corner-radius ratio (24px outer cards, 16px inner elements); 44pt minimum
tap targets (Apple HIG); 4px-multiple spacing grid; tabular (monospaced)
digits for all financial and quantitative figures to prevent update jitter.

Tokenize color into five jobs - functional (UI status), emotional (vibe),
cultural (audience context), competitive (category positioning) and strategic
(brand identity) - so every palette decision is auditable per layer.

**Step 5: Narrative Naming & Brand Story.** A distinctive app identity and
tagline anchoring the visual metaphor.

**Step 6: Unglamorous State Engineering.** Mandate explicit code for the
screens teams skip: loading skeletons that shimmer in the shape of the layout
(never a generic central spinner); empty states (soft contextual icon, one
explanatory sentence, one 1-tap primary action); actionable errors (what
failed, why, and a direct recovery button).

## Phase 3: Brand Soul, Materials & Native Graphics Engine

**Step 7: Mood Board Synthesis & Anti-Vibe Rules.** Extract 3-5 core feeling
adjectives plus an explicit list of what the app must NOT feel like.

**Step 8: Multi-Direction Parallel Exploration.** Generate at least 3 distinct
visual directions in parallel, each showing both the home screen and the
busiest screen.

**Step 9: Material Shaders & Materials Board.** Build a materials board with
programmable shaders (Metal, SwiftUI mesh gradients) for subtle textures:
liquid motion, frosted glass, film grain.

**Step 10: Native Compilation & Battery Optimization.** Compile shaders to
native GPU code. Cap background animation at 30fps, tie motion to a shared
clock, and ship an instant freeze-frame fallback for Reduce Motion and Low
Power Mode.

## Phase 4: Tactical Polish, Typography, Haptics & Security

**Step 11: Dark UI Contrast & Noise Reduction.** Eliminate clutter (replace
per-row drag handles with a single modal reorder sheet); constrain dynamic
background light to screen headers.

**Step 12: Dual-Font System & Dynamic Type Locks.** Exactly two fonts: one
clear UI font for body, one warm display font for titles. Scale via Dynamic
Type hooks and verify layout reflow at maximum accessibility sizes.

**Step 13: Sensory Haptics & Dampened Springs.** Bind standard sensory
feedback to key state changes (card drops, tab switches, success) while
forbidding stacked haptics. Animate financial values with independent rolling
digit wheels that settle without excess bounce.

**Step 14: Biometric Vaults & Privacy Shields.** Face ID/passcode protection;
automatically blur or replace sensitive screens with ambient brand graphics in
the OS app switcher.

**Step 14b: Temporal Rhythm, Onboarding Routing & Permission Timing.**
Structure screen motion as a 3-beat rhythm: punch (a fast, high-contrast hero
element), linger (secondary typography for detailed scanning), pause (open
whitespace around the primary CTA). Route users to their entry intent in 2-3
taps; forbid tooltip tours and tutorial banners - a correct layout is the
product education. Request system permissions (notifications, camera,
biometrics) only at the exact moment of feature invocation, paired with
explicit value copy and a visual target indicator.

## Phase 5: Iconography Matrix & Automated Linter Audit

**Step 15: 30-Iteration Icon Matrix & AST Audit.** Generate and evaluate 30+
app icon variants at 60px home-screen scale; export final 1024x1024 assets
with dark and tinted variants. Then run the static audit
(`tools/prestige_audit-v2.py`) through the pre-commit hook and CI, enforcing
90/100 on production branches.

## Pipeline overview

```
PHASE 1: SPIKE & VALIDATE    --> PHASE 2: SYSTEM FOUNDATIONS --> PHASE 3: BRAND & SHADERS
(Steps 1-2: code-first)         (Steps 3-6: primitives+states)  (Steps 7-10: vibe & Metal)
                                                                          |
PHASE 5: QA & LINTER         <--  PHASE 4: REFINEMENT & SENSORY <---------+
(Step 15: AST & CI audit)         (Steps 11-14: haptics & security)
```
