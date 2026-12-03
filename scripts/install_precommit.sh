#!/usr/bin/env bash
# Prestige states pre-commit installer.
# Installs a branch-aware pre-commit hook that gates staged UI files with the
# `prestige states` CLI (90 on main/master, 80 elsewhere, PRESTIGE_THRESHOLD
# overrides). NEVER silently overwrites an existing hook: an existing
# .git/hooks/pre-commit is backed up to pre-commit.bak.<timestamp> and chained
# at the top of the new hook.
set -euo pipefail

HOOK_PATH=".git/hooks/pre-commit"

if [ ! -d ".git" ]; then
    echo "Warning: not inside a Git repository root. Writing sample hook to ./pre-commit-v2.sh instead."
    HOOK_PATH="pre-commit-v2.sh"
fi

CHAIN_LINE=":"
if [ -f "$HOOK_PATH" ]; then
    BACKUP="${HOOK_PATH}.bak.$(date +%s)"
    mv "$HOOK_PATH" "$BACKUP"
    echo "Existing hook found: backed up to $BACKUP and chained at the top of the new hook."
    CHAIN_LINE="\"$BACKUP\" || exit \$?"
fi

{
    echo '#!/usr/bin/env bash'
    echo '# Prestige states pre-commit gate (installed by scripts/install_precommit.sh).'
    echo ''
    echo '# Chained previous hook (backed up during install). Remove this line to unchain.'
    echo "$CHAIN_LINE"
    cat <<'HOOK'

CURRENT_BRANCH=$(git rev-parse --abbrev-ref HEAD 2>/dev/null || echo "feature")
if [ "$CURRENT_BRANCH" = "main" ] || [ "$CURRENT_BRANCH" = "master" ]; then
    THRESHOLD=${PRESTIGE_THRESHOLD:-90}
    echo "[main branch mode] prestige states threshold: ${THRESHOLD}/100"
else
    THRESHOLD=${PRESTIGE_THRESHOLD:-80}
    echo "[dev branch mode] prestige states threshold: ${THRESHOLD}/100"
fi

if ! command -v prestige >/dev/null 2>&1; then
    echo "prestige CLI not found on PATH (pip install code-factory-4-design). Skipping states gate."
    exit 0
fi

STAGED_FILES=$(git diff --cached --name-only --diff-filter=ACM | grep -E '\.(html|jsx|tsx|vue)$' || true)

if [ -z "$STAGED_FILES" ]; then
    echo "No UI files staged; prestige states gate skipped."
    exit 0
fi

FAILED=0
for FILE in $STAGED_FILES; do
    if [ -f "$FILE" ]; then
        prestige states "$FILE" --threshold "$THRESHOLD" || FAILED=1
    fi
done

if [ $FAILED -ne 0 ]; then
    echo "COMMIT BLOCKED: staged UI files failed the prestige states lane."
    echo "Fix the findings, or bypass once with 'git commit --no-verify'."
    exit 1
fi

echo "All staged UI files passed the prestige states lane."
exit 0
HOOK
} > "$HOOK_PATH"

chmod +x "$HOOK_PATH"
echo "Prestige states pre-commit hook installed at $HOOK_PATH"
