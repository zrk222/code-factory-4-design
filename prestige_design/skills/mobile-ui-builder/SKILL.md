---
name: prestige-mobile-ui-builder
description: Deterministic agent harness for building production-grade native mobile UIs. Enforces the 4 Prestige pillars (commodity ceiling, design theater defense, macro spatial consistency, service recovery) through a 15-step execution pipeline with a static linter quality gate (90/100 on production branches). Use when building or reviewing mobile app interfaces (SwiftUI, React Native, Metal graphics) with an AI coding agent.
---

# Prestige Mobile UI Builder

An execution harness for AI agents building native mobile interfaces. It exists
because AI tools clear baseline visual appeal easily but hit a **commodity
ceiling** and produce **design theater**: missing system states, unhandled
errors, and jarring spatial shifts between screens. This harness makes the
agent a deterministic executor guided by human taste, explicit design
contracts, and automated static analysis.

## The 4 Prestige Pillars

| Pillar | Rule |
| --- | --- |
| 1. Commodity Ceiling | Embed visual receipts and verifiable depth in the first 50ms. No stock placeholders, no generic AI aesthetics. |
| 2. Design Theater Defense | Mandate 4-state completeness on every interactive surface: Idle, In-Progress, Success, Error + Recovery. |
| 3. Macro Consistency | Lock spatial anchors and micro-patterns across every view. No structural drift between screens. |
| 4. Service Recovery | Transform failure states into 1-tap trust-building recovery. Errors state what failed, why, and offer a contextual recovery action. |

## How to use this skill

1. Read `system-prompt.md` and adopt it as the agent's operating contract for
   the mobile build. It defines the agent identity, operating principles P1-P5,
   and psychological rules RULE-001 through RULE-004.
2. Execute the build through the 15-step pipeline in `harness.md`
   (5 phases: spike, system foundations, brand and shaders, refinement and
   sensory, QA and linter automation). Do not skip the unglamorous steps:
   state engineering (step 6) and the linter audit (step 15) are the point.
3. Gate the result with the linter before calling any screen done:

```bash
python3 tools/prestige_audit-v2.py path/to/Component.tsx --threshold 80
python3 tools/prestige_audit-v2.py path/to/Component.tsx --threshold 90   # production bar
```

Exit code is nonzero below threshold; `--json` gives machine-readable findings.
Optional enforcement tooling in `tools/`: a branch-aware pre-commit hook
installer (80 on dev branches, 90 on main/master) and a GitHub Actions
workflow with the same policy.

4. Draw surface-level patterns from `patterns.md` (Cash App, Boxbox Club,
   Stoke, One Year, Nessie, Kittl trend tear-downs) instead of inventing
   generic layouts.

## MCP toolchain (ours, live and in-build)

The harness runs on our own first-party MCP stack, not third-party
placeholders:

| Tool | Status | Responsibility |
| --- | --- | --- |
| **mob-intel** | LIVE at mob-intel-mcp.vercel.app (token-gated) | Our App Store intel MCP: 9 read-only tools verified live Dec 3 (app_lookup, app_search, charts_snapshot, movers, revenue_estimate, app_reviews, aso_audit, review_topics, keyword_track). Drives category language alignment (step 3) and market grounding. The mob-ui build adds the design-corpus tools (`mobbin_harvest`, `mobbin_stats`) and the viral-alpha lane; rollout in progress, see mob-ui for status. |
| **mob-ui** | LIVE (Rick's repo; private mirror mob-ui-priv) | Our mobile-UI screen-reference corpus and intel workspace feeding mob-intel. References are collected from mobbin.com's public pages as metadata and links only, never republished. |
| **bench** (repo: BENCH-ME) | IN BUILD | Our component-library MCP: searchable React TSX + CSS + motion blocks delivered over MCP (search/get pattern mapped 2026-12-03). This is the component-delivery lane. |
| Xcode build | EXTERNAL / optional | Compile Swift/Metal to simulator and capture screenshots; degrade to local Xcode tooling when no MCP is connected. |
| prestige_audit (v2 linter) | SHIPPED in `tools/` | Static AST lint against the design laws; the 90/100 production gate. |

## Quality bar

- Every interactive component ships all four states, engineered, not implied.
- Every destructive action has an inline reversibility mechanism (5-second undo).
- 44pt minimum touch targets, 4px spacing grid, dual-radius tokens
  (24px outer / 16px inner), tabular digits for all quantitative figures.
- Prestige Score >= 90/100 on production branches, enforced in CI.
- Any value inferred by the AI requires explicit user confirmation before
  permanent storage.

## Files

- `system-prompt.md` - the complete agent operating contract
- `harness.md` - the 5-phase, 15-step execution pipeline
- `patterns.md` - industry pattern and interaction repository
- `tools/prestige_audit-v2.py` - the design linter (HTML, JSX, TSX, Tailwind)
- `tools/install_precommit.sh` - branch-aware pre-commit enforcement installer
- `tools/prestige-ci-workflow.yml` - GitHub Actions gate (90 main / 80 dev)
