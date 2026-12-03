# Prestige states: the interaction-states lane

`prestige states` checks the things teams skip: loading states, recovery
paths, reversibility, focus and disabled affordances. It is a separate lane
from `prestige audit` - different model, different job. `prestige audit`
scores the five laws per-law and judges the whole surface; `prestige states`
is a gate that subtracts penalties from 100 for missing interaction states.

```
prestige states <file> [--threshold N] [--framework auto|html|react|tailwind] [--json]
```

Exit code is nonzero when the score is below the threshold, so it drops
straight into CI and pre-commit hooks.

## The five rules

| Rule | What it checks | Law mapping | Evidence |
| --- | --- | --- | --- |
| RULE-001 | Interactive elements have explicit loading/pending state handling (`aria-busy`, spinner classes, `isLoading`/`isSubmitting`) | Trust Engineering | deterministic (HTML DOM) / heuristic (React regex branch) |
| RULE-002 | No lorem ipsum, placeholder copy, or stock placeholder images | 50ms Halo | deterministic |
| RULE-003 | Destructive actions carry an undo/recovery hook (`data-undo`, undo toast) | Trust Engineering | heuristic (word matching cannot tell a real destructive action from copy) |
| RULE-004 | Tailwind interactive classes include `focus:`/`focus-visible:`, `active:`, and `disabled:` modifiers | Cognitive Fluency | deterministic |
| RULE-005 | Error containers (`role="alert"`, error/alert/failure classes) are not dead ends: a 1-tap recovery action is present | Peak-End Rule | deterministic |

## Threshold policy

- Default threshold is 80; `PRESTIGE_THRESHOLD` env overrides it.
- Production branches (main/master) enforce 90; everywhere else 80. The CI
  workflow (`.github/workflows/prestige-states-audit.yml`) and the pre-commit
  hook (`scripts/install_precommit.sh`) both implement this branch-aware
  policy.

## Honest limits

These checks are heuristic review inputs, not release certification - the
same stance as the main Prestige docs. A pass means the expected state
markers are present, not that the states behave well; a heuristic finding
(RULE-003, React RULE-001) is a prompt for human review, not proof of a
defect. The lane never rewrites files; the opt-in fixer is a separate,
explicit command (`prestige fix`) that only ever runs when a user invokes it.

## Dogfooding and consumer setup

The CI workflow audits this repo's own `references/*.html` and
`tests/fixtures/` surfaces. Consumers should point the same loop at their
`src/` and `public/` UI files (HTML, JSX, TSX, Vue), and can install the
pre-commit hook with `bash scripts/install_precommit.sh` (an existing hook is
always backed up and chained, never overwritten).

The interactive companion to this doc is
`references/prestige-design-system.html`, a fictional demo component library
showing every state the lane checks for.
