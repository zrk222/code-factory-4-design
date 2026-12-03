"""prestige fix: opt-in, class-level fix suggestions for the states lane.

Prestige does not alter designs autonomously. This command runs only when a
user explicitly invokes it, dry-run is always the default, and --write
requires the file to be tracked by git and prints a diff summary before
writing. Every fix is a class-level suggestion for human review, not an
autonomous design change.

Deliberate deviations from the original script (see
handoff/prestige-upgrade/REVIEW.md):
- It NEVER injects a static aria-busy="false": aria-busy must track live
  state, so a hard-coded value is accessibility theater. Missing loading
  state handling is reported as a suggestion instead.
- The injected recovery button is markup-only (no handler attached) and the
  report says so; the user wires data-action="retry" themselves.
"""
from __future__ import annotations

import difflib
import re
import subprocess
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class FixReport:
    filename: str
    fixes: list = field(default_factory=list)      # applied class-level changes
    suggestions: list = field(default_factory=list)  # reported, NOT applied

    @property
    def fixes_applied(self) -> int:
        return len(self.fixes)

    def to_dict(self) -> dict:
        return {"filename": self.filename, "fixes_applied": self.fixes_applied,
                "fixes": self.fixes, "suggestions": self.suggestions}


def suggest_fixes(content: str, filename: str) -> tuple[str, FixReport]:
    """Return (fixed_content, report). Class-level suggestions only."""
    report = FixReport(filename=filename)

    # Tailwind state modifiers on interactive elements.
    pattern = r'<(button|a|input)\b([^>]*?)\b(class|className)=(["\'])(.*?)\4([^>]*?)>'

    def replacer(match):
        tag, pre_attrs, attr_name, quote, classes, post_attrs = match.groups()
        added = []
        if 'focus:' not in classes and 'focus-visible:' not in classes:
            classes += ' focus:outline-none focus:ring-2 focus:ring-indigo-500'
            added.append('focus-ring')
        if 'active:' not in classes and tag == 'button':
            classes += ' active:scale-95 transition-transform'
            added.append('tactile-active')
        if 'disabled:' not in classes and tag in ('button', 'input'):
            classes += ' disabled:opacity-50 disabled:cursor-not-allowed'
            added.append('disabled-state')
        if added:
            report.fixes.append(f"Patched <{tag}> classes: added {', '.join(added)} "
                                "(review these class suggestions before keeping them)")
            return f'<{tag}{pre_attrs}{attr_name}={quote}{classes.strip()}{quote}{post_attrs}>'
        return match.group(0)

    content = re.sub(pattern, replacer, content, flags=re.IGNORECASE)

    # Loading-state handling: reported, never injected. A static aria-busy
    # value is semantically wrong; the attribute must track live state.
    if re.search(r'<button\b', content, re.IGNORECASE) and \
            not re.search(r'aria-busy|isLoading|isPending|isSubmitting', content):
        report.suggestions.append(
            "Buttons have no loading/pending state handling. Wire a live state "
            "(aria-busy bound to real loading state, or isLoading/isSubmitting props) - "
            "NOT injected automatically, because a hard-coded aria-busy value is "
            "accessibility theater.")

    # 1-tap recovery in error containers: markup-only injection, clearly labeled.
    try:
        from bs4 import BeautifulSoup
    except ImportError:  # pragma: no cover - dependency declared in pyproject
        raise RuntimeError("beautifulsoup4 is required for the fixer: pip install beautifulsoup4")
    soup = BeautifulSoup(content, "html.parser")
    containers = soup.find_all(class_=re.compile(r"error|alert|failure", re.I)) + \
        soup.find_all(attrs={"role": "alert"})
    injected = False
    for container in containers:
        if container.find_all(["button", "a"]):
            continue
        button = soup.new_tag("button")
        button["data-action"] = "retry"
        button["class"] = ("mt-2 px-3 py-1 bg-red-600 text-white text-xs font-semibold rounded "
                           "hover:bg-red-700 focus:outline-none focus:ring-2 focus:ring-red-500 "
                           "active:scale-95 transition-transform")
        button.string = "1-Tap Re-sync Connection"
        container.append(button)
        injected = True
    if injected:
        content = str(soup)
        report.fixes.append(
            "Injected a 1-tap recovery button into dead-end error container(s) - MARKUP ONLY: "
            "no handler is attached. Wire data-action=\"retry\" to a real retry path yourself "
            "before shipping.")

    return content, report


def is_tracked(path: Path) -> bool:
    """True when the file is under git version control (required for --write)."""
    try:
        result = subprocess.run(
            ["git", "ls-files", "--error-unmatch", str(path)],
            cwd=str(path.parent), capture_output=True, text=True, timeout=15)
        return result.returncode == 0
    except (OSError, subprocess.SubprocessError):
        return False


def diff_summary(original: str, fixed: str, filename: str, max_lines: int = 60) -> str:
    diff = list(difflib.unified_diff(original.splitlines(), fixed.splitlines(),
                                     fromfile=f"a/{filename}", tofile=f"b/{filename}",
                                     lineterm=""))
    if len(diff) > max_lines:
        diff = diff[:max_lines] + [f"... ({len(diff) - max_lines} more diff lines)"]
    return "\n".join(diff)


def fix_file(path: Path, write: bool = False) -> tuple[FixReport, str]:
    """Run suggestions over a file. Returns (report, diff_text).

    Dry-run unless write=True. write=True requires the file to be git-tracked
    and raises ValueError otherwise. Nothing else writes user files.
    """
    original = path.read_text(encoding="utf-8")
    fixed, report = suggest_fixes(original, path.name)
    diff = diff_summary(original, fixed, path.name)
    if write and fixed != original:
        if not is_tracked(path):
            raise ValueError(
                f"refusing to write {path}: file is not under git version control. "
                "Track it first so the change is reviewable and revertible.")
        path.write_text(fixed, encoding="utf-8")
    return report, diff
