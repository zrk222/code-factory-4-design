#!/usr/bin/env bash
# Prestige Design Automated Git Pre-Commit Installer v2.0
# Sets up branch-aware pre-commit validation for HTML, React (JSX/TSX), and Tailwind CSS

HOOK_PATH=".git/hooks/pre-commit"

if [ ! -d ".git" ]; then
    echo "⚠️ Warning: Not inside a Git root repository. Creating sample hook file 'pre-commit-v2.sh'."
    HOOK_PATH="pre-commit-v2.sh"
fi

if [ -f "$HOOK_PATH" ]; then
    BACKUP="$HOOK_PATH.bak.$(date +%s)"
    cp "$HOOK_PATH" "$BACKUP"
    echo "Existing pre-commit hook backed up to $BACKUP"
fi

cat << 'EOF' > "$HOOK_PATH"
#!/usr/bin/env bash
# Prestige Design Pre-commit Verification Hook v2.0

# 1. Determine current Git branch and set dynamic score threshold
CURRENT_BRANCH=$(git rev-parse --abbrev-ref HEAD 2>/dev/null || echo "feature")
if [ "$CURRENT_BRANCH" = "main" ] || [ "$CURRENT_BRANCH" = "master" ]; then
    THRESHOLD=${PRESTIGE_THRESHOLD:-90}
    echo "🔒 [MAIN BRANCH MODE] Enforcing strict Prestige Score threshold: ${THRESHOLD}/100"
else
    THRESHOLD=${PRESTIGE_THRESHOLD:-80}
    echo "⚡ [DEV BRANCH MODE] Enforcing standard Prestige Score threshold: ${THRESHOLD}/100"
fi

# 2. Identify staged UI files
STAGED_FILES=$(git diff --cached --name-only --diff-filter=ACM | grep -E '\.(html|jsx|tsx|vue)$')

if [ -z "$STAGED_FILES" ]; then
    echo "✅ No UI files staged for commit. Skipping Prestige audit."
    exit 0
fi

echo "🔍 Running Prestige Design Psychological Audit v2.0 on staged files..."

FAILED=0
for FILE in $STAGED_FILES; do
    if [ -f "$FILE" ]; then
        python3 prestige_audit-v2.py "$FILE" --threshold "$THRESHOLD"
        if [ $? -ne 0 ]; then
            FAILED=1
        fi
    fi
done

if [ $FAILED -ne 0 ]; then
    echo "❌ COMMIT BLOCKED: One or more staged UI components failed Prestige compliance."
    echo "   Tip: Fix the reported violations or run 'git commit --no-verify' for emergency bypass."
    exit 1
fi

echo "🎉 All staged UI components passed Prestige verification!"
exit 0
EOF

chmod +x "$HOOK_PATH"
echo "✅ Prestige Design pre-commit hook v2.0 successfully configured at $HOOK_PATH!"
