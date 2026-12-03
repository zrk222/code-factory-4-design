#!/usr/bin/env python3
"""
Prestige Design Linter & Psychological Audit Tool v2.0
Evaluates HTML, React (JSX/TSX), and Tailwind CSS interfaces against the 5 Laws of Prestige Design
and psychological principles from 'The Psychology of Premium Apps'.

Supports:
- Configurable thresholds (--threshold N, env PRESTIGE_THRESHOLD)
- React (JSX/TSX) & Tailwind CSS pattern verification
- Flexible output formats (Text, JSON)
- CI/CD branch-aware strictness modes
"""

import sys
import os
import re
import json
import argparse
from pathlib import Path
from bs4 import BeautifulSoup

class PrestigeAuditorV2:
    def __init__(self, content: str, filename: str = "index.html", threshold: int = 80, framework: str = "auto"):
        self.content = content
        self.filename = filename
        self.threshold = threshold
        self.framework = self.detect_framework(filename, content) if framework == "auto" else framework
        self.findings = []
        self.score = 100
        
        if self.filename.endswith(('.jsx', '.tsx', '.js', '.ts')):
            self.soup = None  # JSX parsing handled via regex/token scanning
        else:
            try:
                self.soup = BeautifulSoup(content, 'html.parser')
            except Exception:
                self.soup = None

    def detect_framework(self, filename: str, content: str) -> str:
        if filename.endswith(('.jsx', '.tsx')):
            return "react"
        if "className=" in content or re.search(r'\b(flex|grid|p-\d|m-\d|bg-|text-)\b', content):
            return "tailwind"
        return "html"

    def add_finding(self, rule_id: str, law: str, severity: str, message: str, penalty: int):
        self.score = max(0, self.score - penalty)
        self.findings.append({
            "rule_id": rule_id,
            "law": law,
            "severity": severity,
            "message": message,
            "penalty": penalty
        })

    def audit_commodity_ceiling(self):
        """Rule 002: Commodity Ceiling & Proof of Depth (Law 1: 50ms Halo)"""
        # 1. Lorem ipsum check
        if re.search(r'lorem ipsum|placeholder text|sample text|temp body', self.content, re.IGNORECASE):
            self.add_finding(
                "RULE-002",
                "50ms Halo",
                "HIGH",
                "Generic placeholder text detected ('Lorem Ipsum' / 'Sample Text'). Premium UI must show authentic domain content.",
                15
            )
        
        # 2. Stock placeholder image check
        if re.search(r'via\.placeholder\.com|placeholder\.com|src=["\']["\']|src=["\']#["\']', self.content):
            self.add_finding(
                "RULE-002",
                "50ms Halo",
                "MEDIUM",
                "Unstyled or stock placeholder image detected in component markup.",
                10
            )

    def audit_system_states(self):
        """Rule 001: 4-State Completeness (Law 3: Trust Engineering)"""
        if self.framework == "react":
            # JSX / TSX check
            buttons = re.findall(r'<(?:button|Button|IconButton|SubmitButton)\b[^>]*>', self.content)
            if buttons:
                has_loading_state = re.search(r'isLoading|isPending|isSubmitting|loading|aria-busy|Spinner|Loader', self.content)
                if not has_loading_state:
                    self.add_finding(
                        "RULE-001",
                        "Trust Engineering",
                        "HIGH",
                        f"Found {len(buttons)} React interactive button(s) lacking explicit loading/pending state handling (`isLoading`, `isSubmitting`, `aria-busy`). Risks 'Design Theater'.",
                        20
                    )
        else:
            # HTML DOM Check
            if self.soup:
                buttons = self.soup.find_all(['button', 'input'])
                interactive_count = len(buttons)
                loading_indicators = self.soup.find_all(attrs={"aria-busy": True}) + \
                                     self.soup.find_all(class_=re.compile(r'spin|loader|loading|progress', re.I))
                
                if interactive_count > 0 and len(loading_indicators) == 0:
                    self.add_finding(
                        "RULE-001",
                        "Trust Engineering",
                        "HIGH",
                        f"Found {interactive_count} interactive buttons/inputs but NO explicit loading/in-progress indicators (`aria-busy` or spinner classes).",
                        20
                    )

    def audit_tailwind_states(self):
        """Rule 004: Tailwind Micro-Interactions & State Modifiers (Law 2: Cognitive Fluency)"""
        class_names = re.findall(r'className=["\']([^"\']+)["\']', self.content) + re.findall(r'class=["\']([^"\']+)["\']', self.content)
        all_classes = " ".join(class_names)

        if class_names:
            # Check for focus state modifiers on interactive elements
            if re.search(r'\b(button|a|input|select)\b', self.content, re.I):
                if not re.search(r'focus:|focus-visible:', all_classes):
                    self.add_finding(
                        "RULE-004",
                        "Cognitive Fluency",
                        "MEDIUM",
                        "Tailwind interactive classes missing explicit focus ring modifiers (`focus:ring-...` or `focus-visible:outline`). Weakens keyboard accessibility.",
                        10
                    )
                
                if not re.search(r'active:|active:scale-', all_classes):
                    self.add_finding(
                        "RULE-004",
                        "Cognitive Fluency",
                        "LOW",
                        "Tailwind button classes missing tactile active click states (`active:scale-95` or `active:bg-...`).",
                        5
                    )
                
                if not re.search(r'disabled:|disabled:opacity-', all_classes):
                    self.add_finding(
                        "RULE-004",
                        "Cognitive Fluency",
                        "LOW",
                        "Tailwind interactive components missing disabled visual states (`disabled:opacity-50` or `disabled:cursor-not-allowed`).",
                        5
                    )

    def audit_reversibility(self):
        """Rule 003: Reversibility Guarantee (Law 3: Trust Engineering)"""
        destructive = re.findall(r'delete|remove|destroy|cancelSubscription|data-destructive', self.content, re.IGNORECASE)
        undo_elements = re.findall(r'data-undo|undo|recovery|restore|rollback|toast', self.content, re.IGNORECASE)
        
        if len(destructive) > 0 and len(undo_elements) == 0:
            self.add_finding(
                "RULE-003",
                "Trust Engineering",
                "HIGH",
                f"Found destructive action pattern(s) without an explicit Undo toast or recovery hook (`data-undo`).",
                15
            )

    def audit_service_recovery(self):
        """Rule 005: 1-Tap Service Recovery (Law 4: Peak-End Rule)"""
        error_containers = re.findall(r'class(?:Name)?=["\'][^"\']*\b(?:error|alert|failure|offline)\b[^"\']*["\']', self.content, re.IGNORECASE) + \
                          re.findall(r'role=["\']alert["\']', self.content, re.IGNORECASE)
        
        if error_containers:
            has_recovery_btn = re.search(r'data-recovery|retry|resync|onRetry|handleRetry|<button', self.content, re.IGNORECASE)
            if not has_recovery_btn:
                self.add_finding(
                    "RULE-005",
                    "Peak-End Rule",
                    "MEDIUM",
                    "Dead-end error container detected without a 1-tap recovery button (`data-recovery` or retry handler).",
                    10
                )

    def run_all(self):
        self.audit_commodity_ceiling()
        self.audit_system_states()
        self.audit_tailwind_states()
        self.audit_reversibility()
        self.audit_service_recovery()

        passed = self.score >= self.threshold

        return {
            "filename": self.filename,
            "prestige_score": self.score,
            "threshold": self.threshold,
            "passed": passed,
            "framework": self.framework,
            "rating": "PREMIUM" if self.score >= 90 else ("STANDARD" if self.score >= 75 else "COMMODITY / SUBPAR"),
            "findings_count": len(self.findings),
            "findings": self.findings
        }

def main():
    parser = argparse.ArgumentParser(description="Prestige Design Psychological Linter v2.0")
    parser.add_argument("filepath", nargs="?", help="Path to UI template or component file (.html, .jsx, .tsx, .vue)")
    parser.add_argument("--threshold", type=int, default=int(os.getenv("PRESTIGE_THRESHOLD", "80")), help="Minimum passing score (default: 80, prod: 90)")
    parser.add_argument("--framework", choices=["auto", "html", "react", "tailwind"], default="auto", help="Framework mode for rule evaluation")
    parser.add_argument("--json", action="store_true", help="Output results in JSON format")

    args = parser.parse_args()

    if not args.filepath:
        # Default mock check if no file provided
        mock_jsx = """
        export function PaymentCard() {
          return (
            <div className="p-4 bg-white shadow rounded">
              <h2>Payment Overview</h2>
              <p>Lorem ipsum dolor sit amet.</p>
              <button className="bg-blue-600 text-white p-2 rounded">Submit Payment</button>
              <div className="error-box" role="alert">
                <p>Failed to process transaction.</p>
              </div>
            </div>
          );
        }
        """
        auditor = PrestigeAuditorV2(mock_jsx, "PaymentCard.jsx", threshold=args.threshold, framework="react")
        report = auditor.run_all()
        if args.json:
            print(json.dumps(report, indent=2))
        else:
            print("\n--- SAMPLE REACT/TAILWIND AUDIT REPORT (v2.0) ---")
            print(json.dumps(report, indent=2))
        return

    path = Path(args.filepath)
    if not path.exists():
        print(f"Error: File '{args.filepath}' does not exist.")
        sys.exit(1)

    content = path.read_text(encoding="utf-8")
    auditor = PrestigeAuditorV2(content, path.name, threshold=args.threshold, framework=args.framework)
    report = auditor.run_all()

    if args.json:
        print(json.dumps(report, indent=2))
    else:
        status_symbol = "✅ PASS" if report['passed'] else "❌ FAIL"
        print(f"\n==========================================")
        print(f" PRESTIGE DESIGN AUDIT v2.0 [{status_symbol}]")
        print(f" Target: {report['filename']} ({report['framework'].upper()})")
        print(f" Score: {report['prestige_score']}/100 (Required: {report['threshold']}) -> [{report['rating']}]")
        print(f" Total Issues: {report['findings_count']}")
        print(f"==========================================\n")

        for idx, f in enumerate(report['findings'], 1):
            print(f"{idx}. [{f['severity']}] {f['law']} ({f['rule_id']})")
            print(f"   Penalty: -{f['penalty']} pts")
            print(f"   Issue: {f['message']}\n")

    if not report['passed']:
        sys.exit(1)

if __name__ == "__main__":
    main()
