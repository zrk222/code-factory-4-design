"""Tests for the `prestige states` interaction-states lane (PR A)."""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from prestige_design.cli import main
from prestige_design.states_audit import audit_states, detect_framework, resolve_threshold

REPO = Path(__file__).resolve().parent.parent

PASSING_HTML = """<!doctype html>
<html><body>
<button class="bg-blue-600 text-white p-2 rounded focus:ring-2 focus:ring-blue-500 active:scale-95 disabled:opacity-50">Save</button>
<span class="loading-spinner" aria-busy="true">Saving</span>
</body></html>
"""

LOREM_HTML = """<html><body><p>Lorem ipsum dolor sit amet.</p>
<span class="loading" aria-busy="true"></span></body></html>"""

STOCK_IMG_HTML = """<html><body><img src="https://via.placeholder.com/150" alt="ph">
<span class="loading" aria-busy="true"></span></body></html>"""

NO_STATES_HTML = """<html><body><button>Save</button><input type="text"></body></html>"""
PLACEHOLDER_WITHOUT_STATES_HTML = NO_STATES_HTML.replace(
    "</body>", "<p>Lorem ipsum dolor sit amet.</p></body>"
)

DESTRUCTIVE_HTML = """<html><body>
<span class="loading" aria-busy="true"></span>
<button>Delete account</button>
</body></html>"""

ERROR_DEAD_END_HTML = """<html><body>
<span class="loading" aria-busy="true"></span>
<div class="error-box" role="alert"><p>Payment failed.</p></div>
</body></html>"""

NO_TAILWIND_STATES = """<html><body>
<span class="loading" aria-busy="true"></span>
<button class="bg-blue-600 text-white p-2 rounded">Save</button>
</body></html>"""

BARE_REACT = """export function PaymentCard() {
  return (
    <div className="p-4 bg-white shadow rounded focus:ring-2 active:scale-95 disabled:opacity-50">
      <h2>Payment Overview</h2>
      <button className="bg-blue-600 text-white p-2 rounded">Submit Payment</button>
    </div>
  );
}
"""

READY_REACT = """export function PaymentCard({isLoading}) {
  return (
    <div className="p-4 bg-white shadow rounded focus:ring-2 active:scale-95 disabled:opacity-50">
      <h2>Payment Overview</h2>
      <button className="bg-blue-600 text-white p-2 rounded" aria-busy={isLoading}>
        {isLoading ? <Spinner /> : "Submit Payment"}
      </button>
    </div>
  );
}
"""


def rules(report):
    return {f.rule for f in report.findings}


class TestFrameworkDetection:
    def test_detects_react_from_extension(self):
        assert detect_framework("Card.tsx", "<div/>") == "react"

    def test_detects_tailwind_from_classes(self):
        assert detect_framework("index.html", '<div class="flex p-4 bg-white">') == "tailwind"

    def test_defaults_to_html(self):
        assert detect_framework("index.html", "<html><body>Hi</body></html>") == "html"


class TestThreshold:
    def test_default_is_80(self, monkeypatch):
        monkeypatch.delenv("PRESTIGE_THRESHOLD", raising=False)
        assert resolve_threshold(None) == 80

    def test_env_override(self, monkeypatch):
        monkeypatch.setenv("PRESTIGE_THRESHOLD", "90")
        assert resolve_threshold(None) == 90

    def test_explicit_wins(self, monkeypatch):
        monkeypatch.setenv("PRESTIGE_THRESHOLD", "90")
        assert resolve_threshold(70) == 70


class TestRules:
    def test_passing_fixture_has_no_findings(self):
        report = audit_states(PASSING_HTML, "ok.html")
        assert report.findings == []
        assert report.score == 100

    def test_rule_001_html_missing_loading_states(self):
        report = audit_states(NO_STATES_HTML, "page.html")
        assert "RULE-001" in rules(report)
        finding = next(f for f in report.findings if f.rule == "RULE-001")
        assert finding.evidence == "deterministic"

    def test_rule_001_react_branch_is_heuristic(self):
        report = audit_states(BARE_REACT, "PaymentCard.jsx")
        finding = next(f for f in report.findings if f.rule == "RULE-001")
        assert finding.evidence == "heuristic"
        assert report.framework == "react"

    @pytest.mark.parametrize("busy", ['"false"', '"true"'])
    def test_rule_001_html_requires_true_busy(self, busy):
        html = f"<button aria-busy={busy}>Save</button>"
        assert ("RULE-001" in rules(audit_states(html, "page.html"))) == (busy == '"false"')

    @pytest.mark.parametrize("busy", ['"false"', "{false}", "{isBusy}"])
    def test_rule_001_react_requires_true_or_dynamic_busy(self, busy):
        jsx = f"<button aria-busy={busy}>Save</button>"
        assert ("RULE-001" in rules(audit_states(jsx, "Page.tsx"))) == (busy != "{isBusy}")

    def test_rule_002_lorem_ipsum(self):
        assert "RULE-002" in rules(audit_states(LOREM_HTML, "page.html"))

    def test_rule_002_stock_placeholder_image(self):
        assert "RULE-002" in rules(audit_states(STOCK_IMG_HTML, "page.html"))

    def test_rule_003_destructive_without_undo_is_heuristic(self):
        report = audit_states(DESTRUCTIVE_HTML, "page.html")
        finding = next(f for f in report.findings if f.rule == "RULE-003")
        assert finding.evidence == "heuristic"

    def test_rule_003_undo_present_passes(self):
        html = DESTRUCTIVE_HTML.replace("</body>", '<div data-undo class="toast">Undone</div></body>')
        assert "RULE-003" not in rules(audit_states(html, "page.html"))

    def test_rule_004_tailwind_missing_modifiers(self):
        found = rules(audit_states(NO_TAILWIND_STATES, "page.html"))
        assert "RULE-004" in found

    @pytest.mark.parametrize("filename", ["page.html", "Page.tsx"])
    def test_rule_004_leaves_plain_css_components_out_of_tailwind_rule(self, filename):
        markup = '<div class="p-4"><button class="button grid-panel text-primary" aria-busy="true">Save</button></div>'
        assert "RULE-004" not in rules(audit_states(markup, filename))

    def test_rule_005_dead_end_error_container(self):
        assert "RULE-005" in rules(audit_states(ERROR_DEAD_END_HTML, "page.html"))

    def test_rule_005_recovery_button_passes(self):
        html = ERROR_DEAD_END_HTML.replace(
            "</div>", '<button data-recovery type="button">Retry</button></div>')
        assert "RULE-005" not in rules(audit_states(html, "page.html"))

    @pytest.mark.parametrize("filename", ["page.html", "Page.tsx"])
    @pytest.mark.parametrize(
        ("near_error", "has_finding"),
        [
            ('<button>Close</button>', True),
            ('<p>Retry may help.</p><button>Close</button>', True),
            ('<button disabled>Retry</button>', True),
            ('<button>Try again</button>', False),
            ('<a href="/status" data-recovery>Reconnect</a>', False),
        ],
    )
    def test_rule_005_requires_an_action_in_the_error_container(
        self, filename, near_error, has_finding
    ):
        markup = ERROR_DEAD_END_HTML.replace("</div>", near_error + "</div>")
        markup = markup.replace("</body>", "<button>Retry download</button></body>")
        findings = [f for f in audit_states(markup, filename).findings if f.rule == "RULE-005"]
        assert bool(findings) == has_finding
        assert all(f.evidence == "heuristic" for f in findings)


class TestScoring:
    def test_threshold_boundary(self):
        # one RULE-001 finding (-20) -> score 80: passes at 80, fails at 81
        assert audit_states(NO_STATES_HTML, "page.html", threshold=80).passed
        assert not audit_states(NO_STATES_HTML, "page.html", threshold=81).passed

    def test_rating_bands(self):
        assert audit_states(PASSING_HTML, "ok.html").rating == "PREMIUM"
        assert audit_states(NO_STATES_HTML, "page.html").rating == "STANDARD"
        assert audit_states(PLACEHOLDER_WITHOUT_STATES_HTML, "page.html").rating == "COMMODITY / SUBPAR"

    def test_json_shape(self):
        payload = audit_states(NO_STATES_HTML, "page.html").to_dict()
        assert set(payload) >= {"filename", "framework", "threshold", "score",
                                "passed", "rating", "findings_count", "findings"}
        assert set(payload["findings"][0]) == {"rule", "law", "level", "message", "penalty", "evidence"}


class TestCli:
    def test_cli_states_exit_codes(self, tmp_path, capsys):
        good = tmp_path / "good.html"
        good.write_text(PASSING_HTML, encoding="utf-8")
        main(["states", str(good)])
        assert "Verdict: PASS" in capsys.readouterr().out

        bad = tmp_path / "bad.html"
        bad.write_text(PLACEHOLDER_WITHOUT_STATES_HTML, encoding="utf-8")
        with pytest.raises(SystemExit) as exc:
            main(["states", str(bad)])
        assert exc.value.code == 1

    def test_cli_states_json(self, tmp_path, capsys):
        bad = tmp_path / "bad.html"
        bad.write_text(PLACEHOLDER_WITHOUT_STATES_HTML, encoding="utf-8")
        with pytest.raises(SystemExit):
            main(["states", str(bad), "--json"])
        payload = json.loads(capsys.readouterr().out)
        assert payload["score"] == 65 and not payload["passed"]

    def test_cli_states_jsx_fixture(self, tmp_path, capsys):
        jsx = tmp_path / "Card.tsx"
        jsx.write_text(BARE_REACT + '<p>Lorem ipsum dolor sit amet.</p>', encoding="utf-8")
        with pytest.raises(SystemExit):
            main(["states", str(jsx), "--json"])
        payload = json.loads(capsys.readouterr().out)
        assert payload["framework"] == "react"
        assert any(f["rule"] == "RULE-001" for f in payload["findings"])

    def test_premium_template_passes_at_80(self):
        template = REPO / "references" / "premium-template.html"
        report = audit_states(template.read_text(encoding="utf-8"), template.name, threshold=80)
        assert report.passed, [f"{f.rule}: {f.message}" for f in report.findings]


class TestExistingLaneUnchanged:
    def test_audit_scores_untouched(self):
        from prestige_design.audit import audit_html

        report = audit_html(PASSING_HTML, "")
        assert set(report.scores) == {"halo", "fluency", "trust", "peak", "horn"}
