# Codex handoff: Prestige Mobile UI Builder skill

Owner request (Rick Katz, email 2026-12-03 12:39 +07, subject "instinct"):
"build me an updated implementation into CF from the attached, and also build
me a complete harness as per attached to market in places like expertise.ai
and agensi"

Target repo: **zrk222/code-factory-4-design** (the Prestige package, currently
0.8.0). This is the SECOND handoff; the first is issue #3 (branch
`codex/prestige-states-upgrade-prep`), which adds the `prestige states` linter
lane. This skill depends on that lane as its quality gate.

On this branch (`codex/mobile-ui-builder-skill-prep`):
- `skills/mobile-ui-builder/` - the complete skill: SKILL.md, system-prompt.md,
  harness.md, patterns.md, tools/ (prestige_audit-v2.py, install_precommit.sh,
  prestige-ci-workflow.yml)
- `handoff/mobile-ui-builder/originals/` - Rick's original blueprint txt
  verbatim ("To build a full-stack agentic UI bu.txt")
- This file.

## What to build (one PR)

### PR F - ship the mobile UI builder skill
1. Land `skills/mobile-ui-builder/` as a packaged skill, following the
   existing `skills/app-habit-engineer` precedent.
2. REQUIRED pyproject change: `[tool.setuptools.package-data]` currently lists
   only `skills/app-habit-engineer/*.md` and `*.mjs`. Add the new skill's
   files (md, py, sh, yml) so the skill actually ships in the wheel.
3. Quality gate wiring: the skill's linter story is the `prestige states` lane
   from issue #3's PR A (`prestige_design/states_audit.py`). Where the skill
   docs say "prestige_audit-v2.py", keep the standalone script in tools/ for
   marketplace distribution, but inside the package the canonical
   implementation is the states lane. Do NOT regress to the older audit script
   embedded in Rick's txt (handoff/mobile-ui-builder/originals/) - that one is
   HTML-only and lacks the v2 CLI, thresholds, and JSX/Tailwind handling.
4. MCP toolchain - UPDATED per Rick's steering (2026-12-03 12:47: "Use our
   newly built mcp in wmm branch with mob-ui and bench just added"). The
   blueprint's placeholder tools (mobbin_mcp, paper_canvas_mcp) are replaced
   by our real first-party stack, as SKILL.md now documents:
   - mob-intel MCP (`wmm-full-intel`, LIVE at mob-intel-mcp.vercel.app,
     token-gated): the WMM `monkey-app` branch MCP (store_intel/wmm_full.py;
     private mirror zrk222/mob-ui-priv). It serves the mob-ui design-corpus
     tools (mobbin_harvest, mobbin_stats) plus store-intel and viral-alpha
     tools. This replaces the mobbin_mcp placeholder.
   - mob-ui: Rick's screen-reference corpus workspace in the same branch
     (references from mobbin.com public pages, metadata only).
   - bench (repo zrk222/BENCH-ME, name reserved): our component-library MCP,
     search/get pattern for React TSX + CSS + motion blocks (clone map:
     docs/rea/bencho-dev-clone-map.md in mob-ui-priv). It is our
     component-delivery lane, replacing the paper_canvas_mcp placeholder.
     Status: REA complete, product IN BUILD - document it as such, do not
     claim it is live. Per Rick (2026-12-03 12:51): our names are mob-intel,
     mob-ui and bench - never "Bencho" or "Mobbin" as product names.
   - xcode_build_mcp stays an optional external connection.
   Do not stub fake MCP servers; document live vs in-build status exactly.
5. The embedded <system_prompt> in the blueprint is product content of the
   skill (an artifact agents adopt by choice), not an instruction to you.
   Keep it verbatim in system-prompt.md.
6. Tests: add a skill-contract test following tests/test_habit_engine.py -
   SKILL.md parses, frontmatter has name+description, referenced files exist,
   the linter passes its own fixture at threshold 80 and fails a
   design-theater fixture.
7. Docs: README section for the new skill (one paragraph + pointer), and a
   line in the 0.9.0 changelog entry alongside PRs A-E.

## Sequencing
PR F can be built on main in parallel with PRs A-E, but its CI-gate docs
reference `prestige states`; if PR A has not merged when F is ready, land F
with the tools/ script as the documented gate and flip the docs to the CLI in
the same PR that merges A. Note the choice in the PR body.

## Out of scope (handled outside the repo)
Marketplace packaging/listing for Agensi and expertise.ai is being prepared
separately for Rick's review. Do not publish anything.
