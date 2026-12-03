# Review: Rick's Prestige Design upgrade kit (7 attachments)

Source: Rick's email, rkatz22@gmail.com, subject "instinct", sent 2026-12-03 11:39 +07
(Gmail message 1a23a338fed56a14). His ask: "see attached to upgrade code factory
prestige design, review fully and implement a practical upgrade integration into
prestige design".

## Where this belongs

"Prestige design" is the package in **zrk222/code-factory-4-design** (PyPI
`code-factory-4-design` 0.8.0, CLI `prestige`). The main zrk222/code-factory repo
only consumes it as an optional dependency (`factory = [..., "code-factory-4-design==0.8.0"]`)
and documents it in docs/PRESTIGE_DESIGN.md. So the upgrade lands in
code-factory-4-design; the main repo only needs a version bump + doc line after release.

## Existing Prestige capabilities (repo, v0.8.0)

- `prestige audit <file.html> [--css] [--json] [--strict]`: scores 5 laws
  (halo, fluency, trust, peak, horn) per-law 0-100, pass = every law >= 60,
  hard failures for unlabeled primary action, missing img alt, hidden surface.
  HTML + CSS only; no JSX/TSX awareness.
- `prestige critique` (7-lens receipts, deterministic vs heuristic labels,
  challenge mutations), `score`, `purpose`, `theme`, `render-audit` (Playwright),
  `challenge`, `workflows`, `purposes`.
- `references/premium-template.html` is the self-dogfooding fixture; CI
  (.github/workflows/ci.yaml) runs pytest on 3 OS x 2 Python plus
  `prestige audit references/premium-template.html --strict` and render proofs.
- Documented stance (docs/PRESTIGE_DESIGN.md in main repo): Prestige "does not
  alter a design" on its own; scores are heuristic review inputs; findings are
  labeled deterministic vs heuristic.

## File-by-file review

### 1. prestige_audit-v2.py (11 KB) - SAFE, useful, overlaps partially
- What it adds over repo audit: five new deterministic-ish checks the repo does
  NOT have: RULE-001 4-state completeness (loading/pending indicators),
  RULE-003 reversibility (undo for destructive actions), RULE-004 Tailwind
  focus/active/disabled modifiers, RULE-005 1-tap recovery in error containers,
  RULE-002 placeholder text/stock-image (repo's halo law covers similar ground).
- JSX/TSX + Tailwind awareness - the repo linter is HTML+CSS only, so this is
  the genuinely new capability.
- Code: clean, readable, no network, no subprocess, no eval/exec, reads one
  file, prints report. Only dependency: beautifulsoup4.
- Weaknesses: regex heuristics with real false-positive risk (RULE-003 fires on
  the words "remove"/"cancel" anywhere, including copy and comments; RULE-001
  React button regex misses multiline props). Scoring model differs from the
  repo: penalty-from-100 with 80/90 thresholds vs the repo's per-law 0-100 with
  60 pass. Keep as a separate lane rather than merging into `prestige audit`
  scoring.

### 2. prestige_autofix.py (6 KB) - SAFE but cosmetically risky; make opt-in
- No network/eval; dry-run by default; `-w` writes in place.
- Concerns: (a) regex-rewrites class attributes - can silently change a design;
  (b) injects static `aria-busy="false"` on every button, which is semantically
  wrong (aria-busy must reflect live state; a hard-coded false is accessibility
  theater - exactly what the linter itself penalizes); (c) auto-injected
  "1-Tap Re-sync Connection" button has `data-action="retry"` but no handler -
  a cosmetic fix for a functional gap. Position as a suggestion generator with
  human review, never as an automatic fixer. Conflicts with the documented
  "Prestige does not alter a design" stance unless explicitly opt-in per run.

### 3. prestige-ci-workflow.yml (2 KB) - SAFE, needs small hardening
- Branch-aware thresholds (90 main/master, 80 elsewhere) is a good policy and
  matches Rick's intent. Installs beautifulsoup4, audits HTML/JSX/TSX/Vue under
  src/ and public/ with fallback to top-level HTML.
- Fixes needed: pin/cache pip install; `github.base_ref || github.ref_name` is
  fine but document push-vs-PR behavior; on large repos it re-audits everything
  on every push (acceptable for this repo size); add `permissions: contents: read`.

### 4. install_git_hook-v2.sh (2 KB) - SAFE but destructive to existing hooks
- Writes .git/hooks/pre-commit and chmod +x. No network.
- FIX REQUIRED: it silently OVERWRITES any existing pre-commit hook. Patch to
  back up an existing hook (pre-commit.bak.<timestamp>) or chain to it.

### 5. vscode-tasks.json (1 KB) - SAFE, works standalone
- Two shell tasks running the audit script. Fine as-is once paths are adjusted.

### 6. vscode-settings.json (0.5 KB) - INERT as shipped
- The `prestigeDesign.*` keys (autoFixOnSave, autofixPath, auditPath) belong to
  a VS Code extension that does not exist in the repo or on the Marketplace.
  They do nothing today. Either ship them as "reserved for a future extension"
  with a comment, or drop them. Do NOT advertise auto-fix-on-save: combined with
  concern 2 above it would rewrite UI files on every save.

### 7. Prestige_Design_System_Component_Library.html (94 KB) - SAFE, demo only
- Static demo/showcase page of the design system: 4-state components, spatial
  anchors, focus rings, recovery lab, reusable markup, DESIGN.md contract.
- External refs: Google Fonts stylesheet and unpkg lucide icons only; JS is
  inline; only navigator.clipboard usage (copy-markup buttons). No fetch, no
  eval, no storage, no exfiltration.
- "Verified Vault Account #8492": fictional demo fintech surface inside the
  template, not a real account or credential. Its displayed SHA-256
  (e3b0c442...) is the well-known hash of the empty string - hard-coded filler.
  Keep the page clearly labeled as a fictional demo so screenshots are not
  mistaken for real receipts.

## Verdict

Nothing malicious; nothing does anything beyond lint/autofix/demo. The kit is
real, aligned with the existing 5-laws model, and its JSX/TSX + interaction-state
checks are a genuine upgrade. Main integration risks are conceptual (autofix vs
the "does not alter a design" stance; scoring-model mismatch) and two small
safety fixes (hook backup, inert VS Code settings).
