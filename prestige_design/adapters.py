"""Install this skill into any coding agent. The SKILL.md is the contract;
each agent reads it from a different location."""
from __future__ import annotations
from pathlib import Path

def skill_text() -> str:
    return (Path(__file__).resolve().parent/"SKILL.md").read_text()

TARGETS = {
    "claude":   [".claude/skills/prestige-design/SKILL.md"],
    "codex":    ["AGENTS.md"],           # appended, not overwritten
    "opencode": [".opencode/skills/prestige-design.md"],
    "cursor":   [".cursor/rules/prestige-design.md"],
    "generic":  ["SKILL-prestige-design.md"],
}

def install(root: Path, agent: str, *, skill: str = "prestige-design") -> list[Path]:
    root = Path(root)
    created = []
    key = {"claude-code":"claude"}.get(agent, agent)
    if skill == "app-habit-engineer":
        return _install_habit(root, key)
    if skill == "mobile-ui-builder":
        return _install_mobile_ui(root, key)
    if skill != "prestige-design":
        raise ValueError("Unknown Prestige skill")
    text = skill_text()
    for rel in TARGETS.get(key, ["AGENTS.md"]):
        dst = root / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        if dst.name == "AGENTS.md" and dst.exists():
            dst.write_text(dst.read_text().rstrip()+"\n\n"+text)
        else:
            dst.write_text(text)
        created.append(dst)
    return created


def _install_habit(root: Path, agent: str) -> list[Path]:
    relative = {
        "codex": ".agents/skills/app-habit-engineer/SKILL.md",
        "claude": ".claude/skills/app-habit-engineer/SKILL.md",
        "opencode": ".opencode/skills/app-habit-engineer/SKILL.md",
        "cursor": ".cursor/rules/app-habit-engineer.md",
    }.get(agent, "SKILL-app-habit-engineer.md")
    source = Path(__file__).parent / "skills/app-habit-engineer"
    destination = root / relative
    files = {
        destination: (source / "SKILL.md").read_bytes(),
        destination.with_name("record-journey.mjs"): (source / "record-journey.mjs").read_bytes(),
    }
    for path, data in files.items():
        if not path.resolve().is_relative_to(root.resolve()):
            raise ValueError("Skill destination leaves the workspace")
        if path.exists() and path.read_bytes() != data:
            raise ValueError("Habit skill already exists with local changes")
    destination.parent.mkdir(parents=True, exist_ok=True)
    for path, data in files.items():
        try:
            with path.open("xb") as output:
                output.write(data)
        except FileExistsError:
            if path.read_bytes() != data:
                raise ValueError("Habit skill already exists with local changes") from None
    return [destination]


def _install_mobile_ui(root: Path, agent: str) -> list[Path]:
    relative = {
        "codex": ".agents/skills/mobile-ui-builder/SKILL.md",
        "claude": ".claude/skills/mobile-ui-builder/SKILL.md",
        "opencode": ".opencode/skills/mobile-ui-builder/SKILL.md",
        "cursor": ".cursor/rules/mobile-ui-builder/SKILL.md",
    }.get(agent, "mobile-ui-builder/SKILL.md")
    source = Path(__file__).parent / "skills/mobile-ui-builder"
    destination = root / relative
    payload = {}
    for path in sorted(source.rglob("*")):
        if not path.is_file() or "__pycache__" in path.parts:
            continue
        rel = path.relative_to(source)
        target = destination if rel.as_posix() == "SKILL.md" else destination.parent / rel
        payload[target] = path.read_bytes()
    for target, data in payload.items():
        if not target.resolve().is_relative_to(root.resolve()):
            raise ValueError("Skill destination leaves the workspace")
        if target.exists() and target.read_bytes() != data:
            raise ValueError("Mobile UI builder skill already exists with local changes")
    for target, data in payload.items():
        target.parent.mkdir(parents=True, exist_ok=True)
        if target.exists():
            continue
        target.write_bytes(data)
    return [destination]
