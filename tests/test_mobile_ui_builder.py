"""Skill contract for the packaged Prestige Mobile UI Builder skill."""
from __future__ import annotations

import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

from prestige_design.adapters import install

SKILL_DIR = (
    Path(__file__).resolve().parent.parent
    / "prestige_design" / "skills" / "mobile-ui-builder"
)
LINTER = SKILL_DIR / "tools" / "prestige_audit-v2.py"
PASS_FIXTURE = SKILL_DIR / "tools" / "fixtures" / "premium-pass.html"
FAIL_FIXTURE = SKILL_DIR / "tools" / "fixtures" / "design-theater-fail.html"

REQUIRED_FILES = [
    "SKILL.md",
    "system-prompt.md",
    "harness.md",
    "patterns.md",
    "tools/prestige_audit-v2.py",
    "tools/install_precommit.sh",
    "tools/prestige-ci-workflow.yml",
    "references/PremiumUIComponents.tsx",
    "references/PremiumUIComponents.swift",
]


def _frontmatter(text: str) -> dict[str, str]:
    match = re.match(r"^---\n(.*?)\n---\n", text, re.DOTALL)
    assert match, "SKILL.md must open with a YAML frontmatter block"
    fields: dict[str, str] = {}
    for line in match.group(1).splitlines():
        if ":" in line and not line.startswith((" ", "-")):
            key, _, value = line.partition(":")
            fields[key.strip()] = value.strip()
    return fields


def test_skill_md_frontmatter_has_name_and_description():
    fields = _frontmatter((SKILL_DIR / "SKILL.md").read_text(encoding="utf-8"))
    assert fields.get("name") == "prestige-mobile-ui-builder"
    assert fields.get("description"), "frontmatter description is required"


def test_required_files_exist():
    missing = [rel for rel in REQUIRED_FILES if not (SKILL_DIR / rel).is_file()]
    assert not missing, f"missing skill files: {missing}"


def test_relative_links_resolve():
    pattern = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
    for doc in ("SKILL.md", "harness.md", "patterns.md"):
        text = (SKILL_DIR / doc).read_text(encoding="utf-8")
        for target in pattern.findall(text):
            if "://" in target or target.startswith("#"):
                continue
            path = target.split("#", 1)[0]
            if not path:
                continue
            assert (SKILL_DIR / path).exists(), f"{doc} links to missing {target}"


def _run_linter(path: Path, threshold: int) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(LINTER), str(path), "--threshold", str(threshold)],
        capture_output=True,
        text=True,
        encoding="cp1252",
        env={**os.environ, "PYTHONUTF8": "0", "PYTHONIOENCODING": "cp1252"},
    )


def test_linter_passes_premium_fixture_at_80():
    pytest.importorskip("bs4")
    result = _run_linter(PASS_FIXTURE, 80)
    assert result.returncode == 0, result.stderr or result.stdout
    assert "[PASS]" in result.stdout


def test_linter_fails_design_theater_fixture():
    pytest.importorskip("bs4")
    result = _run_linter(FAIL_FIXTURE, 80)
    assert result.returncode == 1
    assert "[FAIL]" in result.stdout
    assert "Design Theater" in result.stdout or "RULE-001" in result.stdout


def test_install_writes_full_skill_tree(tmp_path):
    created = install(tmp_path, "codex", skill="mobile-ui-builder")
    root = tmp_path / ".agents" / "skills" / "mobile-ui-builder"
    assert created == [root / "SKILL.md"]
    assert (root / "harness.md").is_file()
    assert (root / "tools" / "prestige_audit-v2.py").is_file()
    assert (root / "references" / "PremiumUIComponents.tsx").is_file()


def test_install_refuses_conflicting_local_changes(tmp_path):
    install(tmp_path, "generic", skill="mobile-ui-builder")
    target = tmp_path / "mobile-ui-builder" / "SKILL.md"
    target.write_text("local edits", encoding="utf-8")
    with pytest.raises(ValueError, match="local changes"):
        install(tmp_path, "generic", skill="mobile-ui-builder")
