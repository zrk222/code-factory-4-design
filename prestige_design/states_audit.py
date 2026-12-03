"""prestige states: the interaction-states lane.

Five checks (RULE-001 4-state completeness, RULE-002 placeholder/commodity
ceiling, RULE-003 reversibility, RULE-004 Tailwind state modifiers,
RULE-005 1-tap recovery) with JSX/TSX + Tailwind awareness. This is a
SEPARATE lane from `prestige audit`: it keeps the v2 scoring model
(penalty from 100, threshold default 80 via PRESTIGE_THRESHOLD, strict 90
on production branches) and does not change the per-law scoring of
`prestige audit`.

Findings carry an evidence grade like `critique` does: "deterministic" for
checks that observe a concrete pattern, "heuristic" for regex review inputs
(RULE-003 and the React branch of RULE-001) - they inform review, they are
not release certification.
"""
from __future__ import annotations

import os
import re
from dataclasses import dataclass, field

DEFAULT_THRESHOLD = 80


@dataclass
class StateFinding:
    rule: str            # RULE-001 .. RULE-005
    law: str             # Prestige law mapping
    level: str           # "warn" | "fail"
    message: str
    penalty: int
    evidence: str        # "deterministic" | "heuristic"


@dataclass
class StatesReport:
    filename: str
    framework: str
    threshold: int
    findings: list = field(default_factory=list)

    @property
    def score(self) -> int:
        return max(0, 100 - sum(f.penalty for f in self.findings))

    @property
    def passed(self) -> bool:
        return self.score >= self.threshold

    @property
    def rating(self) -> str:
        if self.score >= 90:
            return "PREMIUM"
        if self.score >= 75:
            return "STANDARD"
        return "COMMODITY / SUBPAR"

    def to_dict(self) -> dict:
        return {
            "filename": self.filename,
            "framework": self.framework,
            "threshold": self.threshold,
            "score": self.score,
            "passed": self.passed,
            "rating": self.rating,
            "findings_count": len(self.findings),
            "findings": [f.__dict__ for f in self.findings],
        }


def resolve_threshold(threshold=None) -> int:
    if threshold is not None:
        return int(threshold)
    return int(os.environ.get("PRESTIGE_THRESHOLD", str(DEFAULT_THRESHOLD)))


def detect_framework(filename: str, content: str) -> str:
    if filename.endswith((".jsx", ".tsx")):
        return "react"
    if "className=" in content or re.search(r"\b(flex|grid|p-\d|m-\d|bg-|text-)\b", content):
        return "tailwind"
    return "html"


def _parse_html(content: str):
    try:
        from bs4 import BeautifulSoup
    except ImportError:  # pragma: no cover - dependency declared in pyproject
        raise RuntimeError("beautifulsoup4 is required for the states lane: pip install beautifulsoup4")
    try:
        return BeautifulSoup(content, "html.parser")
    except Exception:
        return None


def audit_states(content: str, filename: str, threshold=None, framework: str = "auto") -> StatesReport:
    """Run the five interaction-state checks and return a StatesReport."""
    report = StatesReport(
        filename=filename,
        framework=detect_framework(filename, content) if framework == "auto" else framework,
        threshold=resolve_threshold(threshold),
    )
    is_jsx = filename.endswith((".jsx", ".tsx", ".js", ".ts"))
    soup = None if is_jsx else _parse_html(content)

    def add(rule, law, level, message, penalty, evidence):
        report.findings.append(StateFinding(rule, law, level, message, penalty, evidence))

    # RULE-002: commodity ceiling & proof of depth (50ms Halo). Deterministic.
    if re.search(r"lorem ipsum|placeholder text|sample text|temp body", content, re.IGNORECASE):
        add("RULE-002", "50ms Halo", "fail",
            "Generic placeholder text detected ('Lorem Ipsum' / 'Sample Text'). "
            "Premium UI must show authentic domain content.", 15, "deterministic")
    if re.search(r"via\.placeholder\.com|placeholder\.com|src=[\"'][\"']|src=[\"']#[\"']", content):
        add("RULE-002", "50ms Halo", "warn",
            "Unstyled or stock placeholder image detected in component markup.", 10, "deterministic")

    # RULE-001: 4-state completeness (Trust Engineering). HTML branch is
    # deterministic (DOM evidence); the React regex branch is heuristic.
    if report.framework == "react":
        buttons = re.findall(r"<(?:button|Button|IconButton|SubmitButton)\b[^>]*>", content)
        if buttons and not re.search(r"isLoading|isPending|isSubmitting|loading|aria-busy|Spinner|Loader", content):
            add("RULE-001", "Trust Engineering", "fail",
                f"Found {len(buttons)} React interactive button(s) lacking explicit loading/pending "
                "state handling (`isLoading`, `isSubmitting`, `aria-busy`). Risks 'Design Theater'.",
                20, "heuristic")
    elif soup is not None:
        buttons = soup.find_all(["button", "input"])
        indicators = soup.find_all(attrs={"aria-busy": True}) + \
            soup.find_all(class_=re.compile(r"spin|loader|loading|progress", re.I))
        if buttons and not indicators:
            add("RULE-001", "Trust Engineering", "fail",
                f"Found {len(buttons)} interactive buttons/inputs but NO explicit loading/in-progress "
                "indicators (`aria-busy` or spinner classes).", 20, "deterministic")

    # RULE-004: Tailwind state modifiers (Cognitive Fluency). Deterministic.
    class_names = re.findall(r"className=[\"']([^\"']+)[\"']", content) + \
        re.findall(r"class=[\"']([^\"']+)[\"']", content)
    all_classes = " ".join(class_names)
    if class_names and re.search(r"\b(button|a|input|select)\b", content, re.I):
        if not re.search(r"focus:|focus-visible:", all_classes):
            add("RULE-004", "Cognitive Fluency", "warn",
                "Tailwind interactive classes missing explicit focus ring modifiers "
                "(`focus:ring-...` or `focus-visible:outline`). Weakens keyboard accessibility.",
                10, "deterministic")
        if not re.search(r"active:|active:scale-", all_classes):
            add("RULE-004", "Cognitive Fluency", "warn",
                "Tailwind button classes missing tactile active click states "
                "(`active:scale-95` or `active:bg-...`).", 5, "deterministic")
        if not re.search(r"disabled:|disabled:opacity-", all_classes):
            add("RULE-004", "Cognitive Fluency", "warn",
                "Tailwind interactive components missing disabled visual states "
                "(`disabled:opacity-50` or `disabled:cursor-not-allowed`).", 5, "deterministic")

    # RULE-003: reversibility guarantee (Trust Engineering). Heuristic: word
    # matches cannot distinguish a real destructive action from copy.
    if re.findall(r"delete|remove|destroy|cancelSubscription|data-destructive", content, re.IGNORECASE) and \
            not re.findall(r"data-undo|undo|recovery|restore|rollback|toast", content, re.IGNORECASE):
        add("RULE-003", "Trust Engineering", "fail",
            "Found destructive action pattern(s) without an explicit Undo toast or recovery hook "
            "(`data-undo`).", 15, "heuristic")

    # RULE-005: 1-tap service recovery (Peak-End Rule). Deterministic.
    error_containers = re.findall(r"class(?:Name)?=[\"'][^\"']*\b(?:error|alert|failure|offline)\b[^\"']*[\"']",
                                  content, re.IGNORECASE) + re.findall(r"role=[\"']alert[\"']", content, re.IGNORECASE)
    if error_containers and not re.search(r"data-recovery|retry|resync|onRetry|handleRetry|<button",
                                          content, re.IGNORECASE):
        add("RULE-005", "Peak-End Rule", "warn",
            "Dead-end error container detected without a 1-tap recovery button "
            "(`data-recovery` or retry handler).", 10, "deterministic")

    return report
