"""prestige CLI - audit a page or scaffold a premium starter template."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .audit import audit_html


def _safe(text: str) -> str:
    return text.encode("ascii", "replace").decode("ascii")


def _print(text: str) -> None:
    print(_safe(text))


def _score_bar(value: int | float, width: int = 10) -> str:
    clamped = max(0.0, min(100.0, float(value)))
    filled = round((clamped / 100.0) * width)
    return "[" + ("#" * filled) + ("-" * (width - filled)) + "]"


def _fmt(report, path, as_json):
    if as_json:
        return json.dumps(
            {
                "file": str(path),
                "overall": report.overall,
                "passed": report.passed,
                "scores": report.scores,
                "attribution": report.attribution.to_dict(),
                "hard_failures": report.hard_failures,
                "findings": [f.__dict__ for f in report.findings],
            },
            indent=2,
        )
    C = {"g": "\033[92m", "y": "\033[93m", "r": "\033[91m", "c": "\033[96m", "d": "\033[2m", "x": "\033[0m"}
    icon = {
        "pass": f"{C['g']}OK{C['x']}",
        "warn": f"{C['y']}WARN{C['x']}",
        "fail": f"{C['r']}FAIL{C['x']}",
        "hard_fail": f"{C['r']}BLOCK{C['x']}",
    }
    out = [f"\n{C['c']}Prestige audit - {path}{C['x']}"]
    verdict = f"{C['g']}PASS{C['x']}" if report.passed else f"{C['r']}NEEDS WORK{C['x']}"
    out.append(f"Overall: {_score_bar(report.overall)} {report.overall}/100   Verdict: {verdict}")
    out.append(f"{C['d']}" + "  ".join(f"{k}:{v}" for k, v in report.scores.items()) + C["x"])
    if report.hard_failures:
        out.append(f"\n{C['r']}HARD FAILURES (fix before shipping - function over aesthetics):{C['x']}")
        for failure in report.hard_failures:
            out.append(f"   {failure}")
    if report.findings:
        out.append("")
        for finding in report.findings:
            if finding.level == "pass":
                continue
            out.append(f"  {icon.get(finding.level, '-')} [{finding.law}] {finding.code}: {finding.message}")
    out.append(f"\nNext: prestige review {path}")
    return _safe("\n".join(out))


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv and argv[0] == "--version":
        from .provenance import provenance
        payload = provenance()
        _print(json.dumps(payload, indent=2, sort_keys=True) if "--json" in argv else f"prestige {payload['version']}")
        return
    parser = argparse.ArgumentParser(
        prog="prestige",
        description="Premium design audit and scaffold",
    )
    sub = parser.add_subparsers(required=True, dest="cmd")
    audit = sub.add_parser("audit", help="score an HTML file against the five laws")
    audit.add_argument("file")
    audit.add_argument("--css", default=None, help="optional separate CSS file")
    audit.add_argument("--json", action="store_true")
    audit.add_argument("--strict", action="store_true", help="exit nonzero if not passing")

    states = sub.add_parser("states", help="interaction-states lane: five deterministic-first checks "
                                           "(HTML, JSX/TSX, Tailwind); exits nonzero when below threshold")
    states.add_argument("file")
    states.add_argument("--threshold", type=int, default=None,
                        help="minimum passing score (default: PRESTIGE_THRESHOLD env or 80; 90 on production branches)")
    states.add_argument("--framework", default="auto", choices=["auto", "html", "react", "tailwind"])
    states.add_argument("--json", action="store_true")

    fix = sub.add_parser("fix", help="opt-in class-level fix suggestions for the states lane "
                                     "(dry-run default; --write requires git-tracked files)")
    fix.add_argument("file")
    fix.add_argument("--write", "-w", action="store_true",
                     help="apply the suggested class-level fixes in place (file must be git-tracked)")

    critique = sub.add_parser("critique", help="run a seven-lens deterministic-first interface critique")
    critique.add_argument("file")
    critique.add_argument("--css", default=None)
    critique.add_argument("--design", default="DESIGN.md")
    critique.add_argument("--mood", default="MOOD.md")
    critique.add_argument("--voice", default="VOICE.md")
    critique.add_argument("--challenge", action="store_true", help="prove all seven critique dimensions reject a mutant")
    critique.add_argument("--out", default=None, help="atomically write the critique receipt")
    critique.add_argument("--json", action="store_true")
    critique.add_argument("--strict", action="store_true", help="exit nonzero for deterministic P1 or P2 findings")

    score = sub.add_parser("score", help="conversion-readiness score with ranked recommendations")
    score.add_argument("file")
    score.add_argument("--css", default=None)
    score.add_argument("--workflow", default="conversion", choices=["conversion", "luxury", "trust", "editorial", "product"])
    score.add_argument("--purpose", default=None, help="purpose-fit lens: auto, developer, healthcare, fintech, luxury, marketplace, saas, editorial")
    score.add_argument("--json", action="store_true")
    score.add_argument("--strict", action="store_true")

    review = sub.add_parser("review", help="unified deterministic design review combining laws, critique, precision score, states, and optional tokens")
    review.add_argument("file")
    review.add_argument("--css", default=None, help="optional separate CSS file")
    review.add_argument("--design", default=None, help="optional DESIGN.md token contract path")
    review.add_argument("--workflow", default="conversion", choices=["conversion", "luxury", "trust", "editorial", "product"])
    review.add_argument("--purpose", default=None, help="purpose-fit lens: auto, developer, healthcare, fintech, luxury, marketplace, saas, editorial")
    review.add_argument("--out", default=None, help="write a Markdown review summary to this path")
    review.add_argument("--strict", action="store_true", help="exit nonzero unless all deterministic gates pass")
    review.add_argument("--json", action="store_true")

    workflows = sub.add_parser("workflows", help="list the five design-principle workflows")
    workflows.add_argument("--json", action="store_true")

    purposes = sub.add_parser("purposes", help="list purpose-fit design lenses")
    purposes.add_argument("--json", action="store_true")

    purpose_cmd = sub.add_parser("purpose", help="audit whether design choices fit the interface purpose")
    purpose_cmd.add_argument("file")
    purpose_cmd.add_argument("--css", default=None)
    purpose_cmd.add_argument("--purpose", default="auto", help="auto, developer, healthcare, fintech, luxury, marketplace, saas, editorial")
    purpose_cmd.add_argument("--json", action="store_true")
    purpose_cmd.add_argument("--strict", action="store_true")

    theme = sub.add_parser("theme", help="compile an opinionated purpose-driven Visual DNA contract")
    theme.add_argument("purpose", choices=["developer", "healthcare", "fintech", "luxury", "marketplace", "saas", "editorial"])
    theme.add_argument("--out", default=None)
    theme.add_argument("--json", action="store_true")

    render = sub.add_parser("render-audit", help="collect browser-rendered desktop and mobile evidence")
    render.add_argument("target")
    render.add_argument("--out-dir", default=".prestige/render")
    render.add_argument("--ready-selector", help="wait for this element on a route that renders after load")
    render.add_argument("--json", action="store_true")

    challenge = sub.add_parser("challenge", help="prove the design gate rejects sabotaged pages")
    challenge.add_argument("file")
    challenge.add_argument("--purpose", default="developer")
    challenge.add_argument("--workflow", default="product", choices=["conversion", "luxury", "trust", "editorial", "product"])
    challenge.add_argument("--feature", default=None)
    challenge.add_argument("--out", default=None)

    tokens = sub.add_parser("tokens", help="scaffold and lint a frozen DESIGN.md token contract")
    token_sub = tokens.add_subparsers(required=True, dest="token_cmd")
    token_init = token_sub.add_parser("init", help="write a DESIGN.md token contract template")
    token_init.add_argument("--out", default="DESIGN.md")
    token_lint = token_sub.add_parser("lint", help="lint literal CSS values against DESIGN.md")
    token_lint.add_argument("file")
    token_lint.add_argument("--design", default="DESIGN.md")
    token_lint.add_argument("--css", default=None)
    token_lint.add_argument("--strict", action="store_true")
    token_lint.add_argument("--json", action="store_true")

    verify_tokens = sub.add_parser("verify-tokens", help="mutation-test tokens exercised by a page")
    verify_tokens.add_argument("file")
    verify_tokens.add_argument("--design", default="DESIGN.md")
    verify_tokens.add_argument("--css", default=None)
    verify_tokens.add_argument("--out", default=None)

    init = sub.add_parser("init", help="scan source and propose a reviewable DESIGN.md contract")
    init.add_argument("--root", default=".")
    init.add_argument("--out", default="DESIGN.md")
    init.add_argument("--force", action="store_true")
    init.add_argument("--json", action="store_true")

    report = sub.add_parser("report", help="write a static local token-contract proof viewer")
    report.add_argument("file")
    report.add_argument("--design", default="DESIGN.md")
    report.add_argument("--css", default=None)
    report.add_argument("--root", default=None)
    report.add_argument("--out-dir", default=".prestige/report")
    report.add_argument("--changed", action="append", default=[])
    report.add_argument("--render-receipt", default=None)
    report.add_argument("--json", action="store_true")

    pr = sub.add_parser("pr", help="write PR summary, annotations, and static proof artifacts")
    pr.add_argument("file")
    pr.add_argument("--design", default="DESIGN.md")
    pr.add_argument("--css", default=None)
    pr.add_argument("--root", default=None)
    pr.add_argument("--out-dir", default=".prestige/pr")
    pr.add_argument("--changed", action="append", default=[])
    pr.add_argument("--render-receipt", default=None)
    pr.add_argument("--github-annotations", action="store_true")
    pr.add_argument("--json", action="store_true")

    for output in (report, pr):
        output.add_argument("--render-target", help="expected app URL when attaching an HTTP render receipt")
        output.add_argument("--journey", nargs=3, metavar=("CONTRACT", "BASELINE", "CANDIDATE"),
                            help="attach a paired journey to the existing proof bundle")
        output.add_argument("--include-journey-screenshots", action="store_true",
                            help="copy explicitly captured journey screenshots into the bundle")

    ci = sub.add_parser("ci", help="write a copy-paste GitHub or GitLab proof workflow")
    ci_sub = ci.add_subparsers(required=True, dest="ci_cmd")
    ci_init = ci_sub.add_parser("init", help="write a CI template without contacting a forge")
    ci_init.add_argument("--platform", choices=["github", "gitlab"], default="github")
    ci_init.add_argument("--page", required=True)
    ci_init.add_argument("--design", default="DESIGN.md")
    ci_init.add_argument("--out", default=None)

    benchmark = sub.add_parser("benchmark", help="run the transparent token-contract fixture benchmark")
    benchmark.add_argument("--root", default=None)
    benchmark.add_argument("--json", action="store_true")

    brief = sub.add_parser("brief", help="compile a purpose-driven design brief before UI work")
    brief.add_argument("source", nargs="?", default=None, help="optional PRD/spec/content file")
    brief.add_argument("--purpose", default="developer", help="developer, healthcare, fintech, luxury, marketplace, saas, editorial")
    brief.add_argument("--components", help="workspace-relative component inventory JSON")
    brief.add_argument("--root", default=".", help="root used to resolve the inventory and component files")
    brief.add_argument("--out", default=None, help="write markdown brief to this path")
    brief.add_argument("--json", action="store_true")

    scaffold = sub.add_parser("scaffold", help="write a premium starter template")
    scaffold.add_argument("out", nargs="?", default="premium-template.html")

    install_cmd = sub.add_parser("install", help="install the skill into an agent")
    install_cmd.add_argument("agent")
    install_cmd.add_argument("--root", default=".")
    install_cmd.add_argument("--skill", choices=("prestige-design", "app-habit-engineer", "mobile-ui-builder"),
                             default="prestige-design")

    habit = sub.add_parser("habit-audit", help="audit a six-step habit journey contract")
    habit.add_argument("contract", help="workspace-relative journey JSON")
    habit.add_argument("--root", default=".")
    habit.add_argument("--format", choices=("json", "markdown"), default="json")
    habit.add_argument("--strict", action="store_true", help="require observed evidence and passing metrics")
    habit.add_argument("--capture", nargs=2, metavar=("BASELINE", "CANDIDATE"),
                       help="read paired app test captures using a proposal contract")

    repair = sub.add_parser("habit-remediate", help="preview a structural JSX or TSX habit repair")
    repair.add_argument("source")
    repair.add_argument("--root", default=".")
    repair.add_argument("--apply", action="store_true")
    repair.add_argument("--expect-sha256", help="original source hash from a reviewed preview")

    version = sub.add_parser("version", help="show package provenance")
    version.add_argument("--json", action="store_true")

    args = parser.parse_args(argv)

    if args.cmd in ("habit-audit", "habit-remediate"):
        return _run_habit(args, parser)

    if args.cmd == "version":
        from .provenance import provenance
        payload = provenance()
        _print(json.dumps(payload, indent=2, sort_keys=True) if args.json else f"prestige {payload['version']}")
        return

    if args.cmd == "review":
        return _run_review(args)

    if args.cmd == "critique":
        from .critique import challenge_critique, critique_html, write_critique_receipt

        html = Path(args.file).read_text(encoding="utf-8")
        css = Path(args.css).read_text(encoding="utf-8") if args.css else ""
        payload = critique_html(
            html,
            css,
            design=Path(args.design) if args.design else None,
            mood=Path(args.mood) if args.mood else None,
            voice=Path(args.voice) if args.voice else None,
        )
        if args.challenge:
            challenge_payload = challenge_critique(html, css)
            payload["challenge"] = challenge_payload
            if challenge_payload["passed"]:
                payload["markers"].append("CRITIQUE_MUTATIONS_REJECTED")
        if args.strict:
            payload["markers"].append("CRITIQUE_STRICT_EXIT_EXACT")
        if args.out:
            payload["markers"].append("CRITIQUE_RECEIPT_ATOMIC")
            payload["receipt_path"] = str(write_critique_receipt(payload, Path(args.out)))
        if args.json:
            print(json.dumps(payload, indent=2))
        else:
            verdict = "PASS" if payload["passed"] else "BLOCK"
            _print(
                f"Prestige seven-lens critique: {verdict} | "
                f"{_score_bar(payload['overall_score'])} {payload['overall_score']}/100 (grade {payload['grade']})"
            )
            _print("  " + "  ".join(f"{key}:{value}" for key, value in payload["severity_counts"].items()))
            for dim, stats in payload["dimension_summary"].items():
                _print(f"  [{stats['status']:<5}] {dim:<21} {stats['score']:>3}/100  (P1:{stats['p1']} P2:{stats['p2']} P3:{stats['p3']})")
            for finding in payload["findings"]:
                _print(f"  {finding['severity']} [{finding['mode']}] {finding['dimension']}:{finding['code']}")
                _print(f"    observation: {finding['observation']}")
                _print(f"    fix: {finding['fix']}")
            if args.out:
                _print(f"receipt: {payload['receipt_path']}")
            _print(f"Next: prestige review {args.file}")
        if args.challenge and not payload["challenge"]["passed"]:
            raise SystemExit(1)
        if args.strict and not payload["strict_passed"]:
            raise SystemExit(1)
        return

    if args.cmd == "workflows":
        from .workflows import list_workflows

        wfs = list_workflows()
        if args.json:
            print(json.dumps(wfs, indent=2))
        else:
            C = {"c": "\033[96m", "b": "\033[1m", "d": "\033[2m", "x": "\033[0m"}
            _print(f"\n{C['b']}Five Design-Principle Workflows{C['x']}\n")
            for workflow in wfs:
                _print(f"{C['c']}{workflow['name']}{C['x']}  {C['d']}(--workflow {workflow['key']}){C['x']}")
                _print(f"  optimizes for: {workflow['optimizes_for']}")
                _print(f"  {workflow['philosophy']}")
                _print(f"  {C['d']}signature move: {workflow['signature_move']}{C['x']}\n")
        return

    if args.cmd == "purposes":
        from .purpose import list_purposes

        data = list_purposes()
        if args.json:
            print(json.dumps(data, indent=2))
        else:
            C = {"c": "\033[96m", "b": "\033[1m", "d": "\033[2m", "x": "\033[0m"}
            _print(f"\n{C['b']}Purpose-Fit Design Lenses{C['x']}\n")
            for item in data:
                _print(f"{C['c']}{item['name']}{C['x']}  {C['d']}(--purpose {item['key']}){C['x']}")
                _print(f"  {item['psychology']}")
                _print(f"  {C['d']}{item['directives'][0]}{C['x']}\n")
        return

    if args.cmd == "theme":
        from .theme import theme_for, write_theme
        payload = theme_for(args.purpose).to_dict()
        if args.out:
            write_theme(args.purpose, Path(args.out))
            payload["path"] = str(Path(args.out))
        print(json.dumps(payload, indent=2) if args.json or not args.out else f"theme written: {args.out}")
        return

    if args.cmd == "render-audit":
        from .render_audit import FINDING_HELP, render_audit
        try:
            payload = render_audit(args.target, Path(args.out_dir), ready_selector=args.ready_selector)
        except (OSError, RuntimeError, ValueError) as exc:
            _print(str(exc))
            raise SystemExit(2)
        if args.json:
            print(json.dumps(payload, indent=2))
        else:
            _print(f"Render audit {'PASS' if payload['passed'] else 'BLOCK'}")
            for viewport in payload["viewports"]:
                final_url = viewport["evidence"].get("final_url")
                if "R_ROUTE_REDIRECT" in viewport["findings"]:
                    _print(f"  {viewport['viewport']} reached {final_url}. Rerun using the route you want to check.")
                if "R_PAGE_TIMEOUT" in viewport["findings"]:
                    _print(f"  {viewport['viewport']} did not load or show the requested element in time.")
                if "R_DOCUMENT_CHANGED" in viewport["findings"]:
                    _print(f"  {viewport['viewport']} navigated again during capture. Check a stable route and retry.")
                if viewport["findings"]:
                    _print(f"  {viewport['viewport']} {', '.join(viewport['findings'])}")
                    for finding in viewport["findings"]:
                        if finding in FINDING_HELP:
                            _print(f"    {FINDING_HELP[finding]}")
                if viewport.get("screenshot"):
                    _print(f"  {viewport['viewport']} screenshot {Path(payload['receipt_path']).parent / viewport['screenshot']}")
            _print(f"Receipt {payload['receipt_path']}")
        if not payload["passed"]:
            raise SystemExit(1)
        return

    if args.cmd == "challenge":
        from .challenge import challenge_html
        payload = challenge_html(Path(args.file).read_text(encoding="utf-8"), purpose=args.purpose, workflow=args.workflow)
        payload["feature"] = args.feature
        out = Path(args.out) if args.out else Path(".prestige") / "challenge.json"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(payload, indent=2, sort_keys=True), encoding="utf-8")
        print(json.dumps(payload | {"receipt_path": str(out)}, indent=2))
        if not payload["passed"]:
            raise SystemExit(1)
        return

    if args.cmd == "init":
        from .adoption import write_scanned_contract
        try:
            payload = write_scanned_contract(Path(args.root), Path(args.out), force=args.force)
        except FileExistsError as exc:
            _print(str(exc))
            raise SystemExit(2)
        print(json.dumps(payload, indent=2) if args.json else f"reviewable contract written: {payload['contract_path']}\nscan receipt: {payload['scan_path']}")
        return

    if args.cmd in {"report", "pr"}:
        from .adoption import github_annotations, proof_report, write_pr_bundle, write_proof_report
        page = Path(args.file)
        root = Path(args.root) if args.root else page.parent
        habit = None
        assets = {} if args.include_journey_screenshots else None
        if args.include_journey_screenshots and not args.journey:
            parser.error("--include-journey-screenshots requires --journey")
        try:
            if args.journey:
                from .habit import habit_audit
                contract, *captures = args.journey
                habit = habit_audit(root, contract, captures=captures, assets=assets)
            report = proof_report(page, Path(args.design), css=Path(args.css) if args.css else None,
                                  root=root, changed=args.changed, habit=habit,
                                  render_receipt=Path(args.render_receipt) if args.render_receipt else None,
                                  render_target=args.render_target)
            writer = write_pr_bundle if args.cmd == "pr" else write_proof_report
            paths = writer(report, Path(args.out_dir), journey_assets=assets)
        except (OSError, ValueError, RecursionError) as exc:
            parser.error(str(exc))
        payload = report | {"paths": paths}
        if args.json:
            print(json.dumps(payload, indent=2))
        else:
            _print(f"Prestige {'PR bundle' if args.cmd == 'pr' else 'proof report'}: {'PASS' if report['passed'] else 'BLOCK'}")
            _print(f"blocking findings: {report['summary']['blocking']}")
            for key, value in paths.items():
                _print(f"{key}: {value}")
            for item in report["issues"]:
                _print(f"  {item['id']} {item['failure_class']}: {item['suggested_repair']}")
        if args.cmd == "pr" and args.github_annotations:
            for command in github_annotations(report):
                print(command)
        if not report["passed"]:
            raise SystemExit(1)
        return

    if args.cmd == "ci":
        from .adoption import ci_template
        out = Path(args.out) if args.out else (Path(".github/workflows/prestige.yml") if args.platform == "github" else Path(".gitlab-ci.yml"))
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(ci_template(args.platform, args.page, args.design), encoding="utf-8")
        _print(f"{args.platform} CI template written: {out}")
        return

    if args.cmd == "benchmark":
        from .benchmarks import run_benchmarks
        root = Path(args.root) if args.root else Path(__file__).with_name("benchmark_cases")
        payload = run_benchmarks(root)
        print(json.dumps(payload, indent=2) if args.json else f"benchmark cases: {len(payload['cases'])}; true-positive rate: {payload['true_positive_rate']}; false-positive rate: {payload['false_positive_rate']}")
        return

    if args.cmd == "tokens":
        from .tokens import report_tokens, write_template
        if args.token_cmd == "init":
            path = write_template(Path(args.out))
            _print(f"design token contract written: {path}")
            return
        html = Path(args.file).read_text(encoding="utf-8")
        css = Path(args.css).read_text(encoding="utf-8") if args.css else ""
        report = report_tokens(html, Path(args.design), css)
        if args.json:
            print(json.dumps(report, indent=2))
        else:
            _print(f"design tokens: {'PASS' if report['passed'] else 'BLOCK'} ({report['n_passed']}/{report['n_checked']} on-token)")
            for finding in report["findings"]:
                if finding.get("failure_class"):
                    detail = finding.get("evidence") or finding.get("nearest", "")
                    _print(f"  {finding.get('property', 'contract')}: {finding.get('value', '')} {finding['failure_class']} -> {detail}")
        if args.strict and not report["passed"]:
            raise SystemExit(1)
        return

    if args.cmd == "verify-tokens":
        from .tokens import verify_tokens
        html = Path(args.file).read_text(encoding="utf-8")
        css = Path(args.css).read_text(encoding="utf-8") if args.css else ""
        payload = verify_tokens(html, Path(args.design), css)
        out = Path(args.out) if args.out else Path(".prestige") / "tokens.challenge.json"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(payload, indent=2, sort_keys=True), encoding="utf-8")
        print(json.dumps(payload | {"receipt_path": str(out)}, indent=2))
        if not payload["passed"]:
            raise SystemExit(1)
        return

    if args.cmd == "purpose":
        from .purpose import audit_purpose

        html = Path(args.file).read_text(encoding="utf-8")
        css = Path(args.css).read_text(encoding="utf-8") if args.css else ""
        rep = audit_purpose(html, css, args.purpose)
        if args.json:
            print(
                json.dumps(
                    {
                        "purpose": rep.purpose,
                        "profile": rep.profile,
                        "score": rep.score,
                        "grade": rep.grade,
                        "passed": rep.passed,
                        "findings": [f.__dict__ for f in rep.findings],
                        "recommendations": rep.recommendations,
                        "attribution": rep.attribution.to_dict(),
                    },
                    indent=2,
                )
            )
        else:
            C = {"g": "\033[92m", "r": "\033[91m", "c": "\033[96m", "d": "\033[2m", "b": "\033[1m", "x": "\033[0m"}
            verdict = f"{C['g']}PASS{C['x']}" if rep.passed else f"{C['r']}NEEDS WORK{C['x']}"
            _print(f"\n{C['c']}Purpose fit - {args.file}{C['x']}")
            _print(f"{C['d']}profile: {rep.profile}{C['x']}")
            _print(f"{C['b']}Purpose score: {rep.score}/100  (grade {rep.grade})  {verdict}{C['x']}")
            for finding in rep.findings:
                _print(f"  {finding.criterion}: {finding.score}/100 - {finding.message}")
            if rep.recommendations:
                _print(f"\n{C['b']}Purpose recommendations:{C['x']}")
                for i, rec in enumerate(rep.recommendations[:8], 1):
                    _print(f"  {i}. {rec}")
        if args.strict and not rep.passed:
            sys.exit(1)
        return

    if args.cmd == "brief":
        from .brief import compile_brief, render_brief

        try:
            rep = compile_brief(Path(args.source) if args.source else None, purpose=args.purpose,
                                root=Path(args.root), components=args.components)
        except (OSError, ValueError, RecursionError) as exc:
            parser.error(str(exc))
        if args.json:
            print(json.dumps(rep.to_dict(), indent=2))
        else:
            rendered = render_brief(rep)
            if args.out:
                Path(args.out).write_text(rendered, encoding="utf-8")
                _print(f"design brief written: {args.out}")
            else:
                _print(rendered)
        return

    if args.cmd == "score":
        from .score import score_design

        html = Path(args.file).read_text(encoding="utf-8")
        css = Path(args.css).read_text(encoding="utf-8") if args.css else ""
        rep = score_design(html, css, args.workflow, args.purpose)
        if args.json:
            print(
                json.dumps(
                    {
                        "workflow": rep.workflow,
                        "conversion_score": rep.conversion_score,
                        "grade": rep.grade,
                        "passed": rep.passed,
                        "law_scores": rep.law_scores,
                        "bias_scores": rep.bias_scores,
                        "cta_score": rep.cta_score,
                        "hook_score": rep.hook_score,
                        "mobile_score": rep.mobile_score,
                        "purpose_score": rep.purpose_score,
                        "purpose": rep.purpose,
                        "primary_cta": rep.primary_cta,
                        "hook": rep.hook,
                        "hard_failures": rep.hard_failures,
                        "recommendations": rep.recommendations,
                        "action_plan": rep.action_plan,
                    },
                    indent=2,
                )
            )
        else:
            C = {"g": "\033[92m", "r": "\033[91m", "c": "\033[96m", "d": "\033[2m", "b": "\033[1m", "x": "\033[0m"}
            verdict = f"{C['g']}PASS{C['x']}" if rep.passed else f"{C['r']}NEEDS WORK{C['x']}"
            _print(f"\n{C['c']}Precision score - {args.file}{C['x']}")
            _print(f"{C['d']}workflow: {rep.workflow}{C['x']}")
            _print(f"{C['b']}Conversion readiness: {_score_bar(rep.conversion_score)} {rep.conversion_score}/100  (grade {rep.grade})  {verdict}{C['x']}")
            _print(
                f"{C['d']}CTA:{rep.cta_score}  Hook:{rep.hook_score}  Mobile:{rep.mobile_score}  "
                + (f"Purpose:{rep.purpose_score}  " if rep.purpose_score is not None else "")
                + "  ".join(f"{k}:{v}" for k, v in rep.law_scores.items())
                + C["x"]
            )
            if rep.primary_cta:
                _print(f'  primary CTA: "{rep.primary_cta}"')
            if rep.hook:
                _print(f'  hook: "{rep.hook}"')
            if rep.hard_failures:
                _print(f"\n{C['r']}HARD FAILURES:{C['x']}")
                for failure in rep.hard_failures:
                    _print(f"   {failure}")
            if rep.recommendations:
                _print(f"\n{C['b']}Recommendations (ranked by conversion impact):{C['x']}")
                for i, item in enumerate(rep.action_plan[:10], 1):
                    _print(f"  {i}. [{item['priority']} +{item['impact_points']}] {item['category']}: {item['action']}")
            _print(f"\nNext: prestige review {args.file}")
        if args.strict and not rep.passed:
            sys.exit(1)
        return

    if args.cmd == "audit":
        html = Path(args.file).read_text(encoding="utf-8")
        css = Path(args.css).read_text(encoding="utf-8") if args.css else ""
        rep = audit_html(html, css)
        print(_fmt(rep, args.file, args.json))
        if args.strict and not rep.passed:
            sys.exit(1)
    elif args.cmd == "states":
        from .states_audit import audit_states

        content = Path(args.file).read_text(encoding="utf-8")
        report = audit_states(content, Path(args.file).name, threshold=args.threshold,
                              framework=args.framework)
        if args.json:
            print(json.dumps(report.to_dict(), indent=2))
        else:
            verdict = "PASS" if report.passed else "FAIL"
            out = [f"\nPrestige states - {report.filename} ({report.framework})",
                   f"Score: {report.score}/100 (threshold {report.threshold})  Verdict: {verdict}  [{report.rating}]"]
            for finding in report.findings:
                out.append(f"  {finding.level.upper()} [{finding.law}] {finding.rule} "
                           f"(-{finding.penalty}, {finding.evidence}): {finding.message}")
            _print("\n".join(out))
        if not report.passed:
            sys.exit(1)
    elif args.cmd == "fix":
        from .autofix import fix_file

        try:
            report, diff = fix_file(Path(args.file), write=args.write)
        except ValueError as exc:
            parser.error(str(exc))
        out = [f"Prestige fix - {report.filename}",
               f"Class-level suggestions applied: {report.fixes_applied} "
               f"({'written in place' if args.write and report.fixes_applied else 'dry-run - pass --write to apply'})"]
        out += ["  FIX " + f for f in report.fixes]
        out += ["  SUGGEST " + s for s in report.suggestions]
        if report.fixes_applied:
            out += ["", "Diff summary:", diff]
        _print("\n".join(out))
    elif args.cmd == "install":
        from .adapters import install

        try:
            created = install(Path(args.root), args.agent, skill=args.skill)
        except (OSError, ValueError) as exc:
            parser.error(str(exc))
        _print("installed skill:\n  " + "\n  ".join(str(c) for c in created))
    elif args.cmd == "scaffold":
        template = Path(__file__).resolve().parent.parent / "references" / "premium-template.html"
        dst = Path(args.out)
        dst.write_text(template.read_text(encoding="utf-8"), encoding="utf-8")
        _print(f"Wrote premium starter -> {dst}\nNext: edit, then `prestige audit {dst}`")


def _grade_for(score: int) -> str:
    return "A" if score >= 88 else "B" if score >= 75 else "C" if score >= 60 else "D" if score >= 45 else "F"


def _review_markdown(payload: dict) -> str:
    lines = [
        f"# Prestige Design Review: {payload['file']}",
        "",
        f"- **Verdict:** {'PASS' if payload['passed'] else 'BLOCK'} (strict: {'PASS' if payload['strict_passed'] else 'BLOCK'})",
        f"- **Review Score:** `{payload['review_score']}/100` (Grade **{payload['grade']}**)",
        f"- **Five Laws:** `{payload['law_score']}/100` | **Conversion:** `{payload['conversion_score']}/100` | **Critique:** `{payload['critique_score']}/100` | **States:** `{payload['states_score']}/100`",
        "",
        "## Dimensions",
    ]
    for name, stats in payload["dimension_scores"].items():
        lines.append(f"- `{name}`: {stats['status']} ({stats['score']}/100)")
    lines.extend(["", "## Top Prioritized Fixes"])
    for idx, fix in enumerate(payload["top_fixes"], 1):
        lines.append(f"{idx}. **[{fix['priority']}] {fix['source']}**: {fix['fix']}")
    lines.extend(["", f"**Next:** `{payload['next_command']}`", ""])
    return "\n".join(lines)


def _run_review(args) -> None:
    from .critique import critique_html
    from .score import score_design
    from .states_audit import audit_states
    from .tokens import report_tokens

    target = Path(args.file)
    html = target.read_text(encoding="utf-8")
    css = Path(args.css).read_text(encoding="utf-8") if args.css else ""
    design_path = Path(args.design) if args.design else (Path("DESIGN.md") if Path("DESIGN.md").is_file() else None)

    laws = audit_html(html, css)
    precision = score_design(html, css, args.workflow, args.purpose)
    critique = critique_html(html, css, design=design_path)
    states = audit_states(html, target.name)
    token_report = report_tokens(html, design_path, css) if design_path is not None and design_path.is_file() else None

    review_score = round((laws.overall + precision.conversion_score + critique["overall_score"] + states.score) / 4)
    blockers = list(laws.hard_failures) + [
        f"{f['dimension']}:{f['code']}: {f['observation']}"
        for f in critique["findings"]
        if f["mode"] == "deterministic" and f["severity"] == "P1"
    ]
    fixes: list[dict] = []
    for f in critique["findings"]:
        fixes.append({"priority": f["severity"], "source": f["dimension"], "fix": f["fix"]})
    for item in precision.action_plan:
        fixes.append({"priority": item["priority"], "source": item["category"], "fix": item["fix_hint"]})
    for f in states.findings:
        fixes.append({"priority": "P2" if f.level == "fail" else "P3", "source": f.rule, "fix": f.message})
    seen: set[str] = set()
    top_fixes = []
    order = {"P1": 0, "P2": 1, "P3": 2}
    for row in sorted(fixes, key=lambda x: order.get(x["priority"], 3)):
        if row["fix"] not in seen:
            seen.add(row["fix"])
            top_fixes.append(row)
        if len(top_fixes) >= 8:
            break

    passed = laws.passed and critique["passed"] and not blockers
    strict_passed = passed and critique["strict_passed"] and states.passed and (True if token_report is None else token_report["passed"])
    next_cmd = f"prestige critique {args.file} --strict" if not critique["strict_passed"] else (f"prestige fix {args.file}" if not states.passed else f"prestige score {args.file} --strict")
    payload = {
        "schema": "prestige.review.v1",
        "file": str(args.file),
        "review_score": review_score,
        "grade": _grade_for(review_score),
        "passed": passed,
        "strict_passed": strict_passed,
        "law_score": laws.overall,
        "conversion_score": precision.conversion_score,
        "critique_score": critique["overall_score"],
        "states_score": states.score,
        "token_report": None if token_report is None else {
            "passed": token_report["passed"],
            "n_passed": token_report["n_passed"],
            "n_checked": token_report["n_checked"],
        },
        "dimension_scores": critique["dimension_summary"],
        "severity_counts": critique["severity_counts"],
        "blockers": blockers,
        "top_fixes": top_fixes,
        "next_command": next_cmd,
    }
    if args.out:
        out_path = Path(args.out)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(_review_markdown(payload), encoding="utf-8")
    if args.json:
        print(json.dumps(payload, indent=2))
    else:
        verdict = "PASS" if passed else "BLOCK"
        _print(f"\nPrestige review - {args.file}")
        _print(f"Overall: {_score_bar(review_score)} {review_score}/100 (grade {payload['grade']})  Verdict: {verdict}")
        _print(f"  Laws:{laws.overall}  Conversion:{precision.conversion_score}  Critique:{critique['overall_score']}  States:{states.score}" + (f"  Tokens:{token_report['n_passed']}/{token_report['n_checked']}" if token_report else ""))
        for dim, st in critique["dimension_summary"].items():
            _print(f"  [{st['status']:<5}] {dim:<21} {_score_bar(st['score'], 8)} {st['score']:>3}/100")
        if top_fixes:
            _print("\nTop prioritized fixes:")
            for i, item in enumerate(top_fixes, 1):
                _print(f"  {i}. [{item['priority']}] {item['source']}: {item['fix']}")
        if args.out:
            _print(f"\nReport written: {args.out}")
        _print(f"Next: {next_cmd}")
    if (args.strict and not strict_passed) or (not args.strict and not passed and blockers):
        sys.exit(1)


def _run_habit(args, parser):
    root = Path(args.root)
    try:
        if args.cmd == "habit-audit":
            from .habit import habit_audit, habit_markdown
            report = habit_audit(root, args.contract, captures=args.capture)
            print(habit_markdown(report) if args.format == "markdown" else json.dumps(report, indent=2))
            if args.strict and report["decision"] != "PASS":
                raise SystemExit(1)
        else:
            from .habit_ast import habit_remediate
            if args.apply != bool(args.expect_sha256):
                raise ValueError("--apply and --expect-sha256 must be supplied together")
            report = habit_remediate(root, args.source, args.expect_sha256)
            print(json.dumps(report, indent=2))
    except (OSError, ValueError, RecursionError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
