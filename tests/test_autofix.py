"""Tests for the opt-in `prestige fix` lane (PR C)."""
from __future__ import annotations

import subprocess
from pathlib import Path

import pytest

from prestige_design.autofix import fix_file, suggest_fixes
from prestige_design.cli import main

TAILWIND_BUTTON = '<html><body><button class="bg-blue-600 text-white p-2 rounded">Save</button></body></html>'
ERROR_BOX = ('<html><body><span class="loading" aria-busy="true"></span>'
             '<div class="error-box" role="alert"><p>Payment failed.</p></div></body></html>')
BARE_BUTTON = '<html><body><button>Save</button></body></html>'


class TestSuggestions:
    def test_tailwind_classes_suggested(self):
        fixed, report = suggest_fixes(TAILWIND_BUTTON, "page.html")
        assert report.fixes_applied == 1
        assert "focus:ring-2" in fixed and "active:scale-95" in fixed and "disabled:opacity-50" in fixed

    def test_never_injects_static_aria_busy(self):
        fixed, report = suggest_fixes(BARE_BUTTON, "page.html")
        assert 'aria-busy="false"' not in fixed and "aria-busy" not in fixed
        assert any("aria-busy" in s for s in report.suggestions)

    def test_recovery_button_is_markup_only_and_labeled(self):
        fixed, report = suggest_fixes(ERROR_BOX, "page.html")
        assert 'data-action="retry"' in fixed
        fix_text = " ".join(report.fixes)
        assert "MARKUP ONLY" in fix_text and "no handler" in fix_text

    def test_no_error_container_no_injection(self):
        fixed, report = suggest_fixes(TAILWIND_BUTTON, "page.html")
        assert "data-action" not in fixed


class TestWritePolicy:
    def _tracked(self, tmp_path):
        subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
        target = tmp_path / "page.html"
        target.write_text(TAILWIND_BUTTON, encoding="utf-8")
        subprocess.run(["git", "add", "page.html"], cwd=tmp_path, check=True)
        return target

    def test_dry_run_is_default_and_writes_nothing(self, tmp_path):
        target = self._tracked(tmp_path)
        report, diff = fix_file(target, write=False)
        assert report.fixes_applied == 1
        assert target.read_text(encoding="utf-8") == TAILWIND_BUTTON
        assert "focus:ring-2" in diff

    def test_write_requires_git_tracking(self, tmp_path):
        target = tmp_path / "untracked.html"
        target.write_text(TAILWIND_BUTTON, encoding="utf-8")
        with pytest.raises(ValueError, match="version control"):
            fix_file(target, write=True)
        assert target.read_text(encoding="utf-8") == TAILWIND_BUTTON

    def test_write_applies_and_prints_diff(self, tmp_path):
        target = self._tracked(tmp_path)
        fix_file(target, write=True)
        assert "focus:ring-2" in target.read_text(encoding="utf-8")


class TestCli:
    def test_cli_fix_dry_run(self, tmp_path, capsys):
        target = tmp_path / "page.html"
        target.write_text(TAILWIND_BUTTON, encoding="utf-8")
        main(["fix", str(target)])
        out = capsys.readouterr().out
        assert "dry-run" in out and "focus:ring-2" in out
        assert target.read_text(encoding="utf-8") == TAILWIND_BUTTON

    def test_cli_fix_write_refuses_untracked(self, tmp_path, capsys):
        target = tmp_path / "page.html"
        target.write_text(TAILWIND_BUTTON, encoding="utf-8")
        with pytest.raises(SystemExit):
            main(["fix", str(target), "--write"])
        assert "version control" in capsys.readouterr().err
