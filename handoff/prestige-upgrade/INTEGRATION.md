# Codex handoff: Prestige Design upgrade integration

Owner request (Rick Katz, email 2026-12-03, subject "instinct"):
"see attached to upgrade code factory prestige design, review fully and
implement a practical upgrade integration into prestige design"

Target repo: **zrk222/code-factory-4-design** (the Prestige package; PyPI
`code-factory-4-design`, currently 0.8.0). Do NOT put these in
zrk222/code-factory main; that repo only consumes this package as the optional
dependency `code-factory-4-design==0.8.0` and gets a bump PR after release.

This package contains Rick's 7 original files verbatim under `originals/` and
the same files pre-arranged at their proposed repo paths under `proposed/`.
The proposed copies are REFERENCE STARTING POINTS. Apply the adjustments listed
below rather than committing them unchanged. Read REVIEW.md first.

## What the upgrade is

A new "interaction states" lane for Prestige: five deterministic checks
(RULE-001 4-state completeness, RULE-002 placeholder/commodity ceiling,
RULE-003 reversibility, RULE-004 Tailwind state modifiers, RULE-005 1-tap
recovery) with JSX/TSX + Tailwind awareness, plus an opt-in autofixer, a
branch-aware CI gate, a pre-commit hook installer, VS Code tasks, and a demo
component-library page.

## PR breakdown (5 PRs, in order)

### PR A - core: states audit module + CLI
- Create `prestige_design/states_audit.py` from
  `proposed/prestige_design/states_audit.py` (Rick's prestige_audit-v2.py).
- Expose as `prestige states <file> [--threshold N] [--framework auto|html|react|tailwind] [--json]`
  in `prestige_design/cli.py`, following the existing subcommand pattern.
- Add `beautifulsoup4>=4.12` to project dependencies in pyproject.toml.
- Keep the v2 scoring model (penalty from 100, threshold default 80 via
  PRESTIGE_THRESHOLD env, strict 90) as a SEPARATE lane. Do not change
  `prestige audit`'s per-law scoring.
- Follow repo conventions: reuse the `Finding`/report dataclass style from
  `prestige_design/audit.py`, and label each rule's evidence `deterministic`
  or `heuristic` the way `critique` does (RULE-003 and the React branch of
  RULE-001 are heuristic-grade regex checks - label them so).
- Tests: `tests/test_states_audit.py` - one passing fixture (reuse patterns
  from references/premium-template.html), one failing fixture per rule
  (5 fixtures), threshold boundary test, JSON output shape test, JSX fixture.
- Existing suite must stay green: `python -m pytest -q`.

### PR B - adoption kit (CI + pre-commit + VS Code + docs)
- `.github/workflows/prestige-states-audit.yml` from
  `proposed/.github/workflows/prestige-states-audit.yml`, with these changes:
  - add `permissions: contents: read`
  - pin `beautifulsoup4==4.12.*` (or repo's chosen floor) and use pip cache
  - run `prestige states` (the installed CLI from PR A), not a loose script
  - dogfood on `references/*.html` and `tests/fixtures/` in this repo; keep
    the src/public discovery for consumers documented in docs
  - keep the branch-aware thresholds exactly as Rick specced: 90 on
    main/master, 80 elsewhere
- `scripts/install_precommit.sh` from `proposed/scripts/install_precommit.sh`
  with the REQUIRED fix: if `.git/hooks/pre-commit` exists, back it up to
  `pre-commit.bak.$(date +%s)` and say so, or chain-exec it at the top of the
  new hook. Never silently overwrite.
- `editors/vscode/tasks.json` from proposed (works standalone; adjust paths to
  `prestige states` CLI instead of a loose script path).
- `editors/vscode/settings.json`: drop the `prestigeDesign.*` keys or move them
  under a clearly marked "reserved for future extension" comment - no such
  extension exists, so they are inert today. Do not document auto-fix-on-save.
- `docs/PRESTIGE_STATES.md`: the 5 rules, their law mapping (001/003 -> Trust
  Engineering, 004 -> Cognitive Fluency, 005 -> Peak-End, 002 -> 50ms Halo),
  threshold policy, deterministic-vs-heuristic labels, and the explicit note
  that these checks are heuristic review inputs, not release certification -
  same disclaimer style as the main repo's docs/PRESTIGE_DESIGN.md.

### PR C - autofixer (opt-in only)
- Create `prestige_design/autofix.py` from
  `proposed/prestige_design/autofix.py` (Rick's prestige_autofix.py) and wire
  `prestige fix <file> [--write]`.
- Dry-run is the default and stays the default. `--write` prints a diff summary
  and requires the file to be under version control (check `git ls-files`).
- Fix before shipping: do NOT inject static `aria-busy="false"` (semantically
  wrong; aria-busy must track live state). Replace that rule with a comment/
  suggestion in the report. The injected recovery button must be labeled in the
  report as markup-only (no handler attached) so users wire it themselves.
- Docs must state: fixes are class-level suggestions for human review;
  Prestige does not alter designs autonomously - this command is explicit and
  user-invoked per run.

### PR D - demo page
- `references/prestige-design-system.html` from
  `proposed/references/prestige-design-system.html` (the 94 KB component
  library). Add an HTML comment at the top: "Fictional demo surfaces. The
  'Verified Vault Account #8492' panel and its telemetry receipt are
  illustrative; the displayed hash is the SHA-256 of the empty string."
- Add a README section pointing to it as the interactive companion of
  docs/PRESTIGE_STATES.md.

### PR E - main repo bump (after release)
- Release design package as 0.9.0 (publish-pypi.yml).
- In zrk222/code-factory: bump `code-factory-4-design==0.9.0` in the `factory`
  optional-dependencies list, and add one paragraph to docs/PRESTIGE_DESIGN.md
  describing the states lane and the opt-in fixer.

## Acceptance criteria
- `prestige states references/premium-template.html` passes at threshold 80;
  a fixture with a bare `<button>` and lorem ipsum fails with RULE-001/002.
- CI green on the repo's existing matrix; new workflow green on this repo.
- No change to existing `prestige audit`/`critique` behavior or scores.
- Nothing auto-writes user files without an explicit flag.

## Suggested Codex instruction (paste with this package attached)

"Upgrade the Prestige design package per the attached INTEGRATION.md. Work
through PRs A-E in order, one PR each, against zrk222/code-factory-4-design
(PR E targets zrk222/code-factory after the 0.9.0 release). Use the files
under proposed/ as starting points and apply every adjustment listed per PR.
Keep the existing audit/critique behavior unchanged. Run the full test suite
before each PR. REVIEW.md has the safety and quality findings that motivated
the adjustments."
