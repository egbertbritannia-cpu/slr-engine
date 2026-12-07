"""Deterministic harness integrity verifier for slr-engine."""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

import yaml

EXPECTED_SKILLS: tuple[str, ...] = (
    "slr-ai-evaluation",
    "slr-bugfix-and-refactor",
    "slr-dev-verify",
    "slr-prisma-swt302",
)
FORBIDDEN_ROOT_DIRS: tuple[str, ...] = (
    "skills",
    "specialists",
    "paper-qa",
    ".taste-skill",
)
PATH_PATTERN = re.compile(
    r"`((?:src|tests|docs|scripts|_research_intelligence|\.agents)/[A-Za-z0-9_./#-]+)`"
)


def _parse_frontmatter(text: str) -> tuple[dict | None, str | None]:
    match = re.match(r"^---\r?\n(.*?)\r?\n---(?:\r?\n|$)", text, re.DOTALL)
    if not match:
        return None, "missing YAML frontmatter block"
    try:
        data = yaml.safe_load(match.group(1))
    except yaml.YAMLError as exc:
        return None, f"invalid YAML frontmatter: {exc}"
    if not isinstance(data, dict):
        return None, "YAML frontmatter must decode to a mapping"
    return data, None


def _check_markdown_paths(root: Path, md_file: Path, errors: list[str]) -> None:
    rel = md_file.relative_to(root).as_posix()
    text = md_file.read_text(encoding="utf-8")
    for raw in PATH_PATTERN.findall(text):
        if "*" in raw or "<" in raw or ">" in raw:
            continue
        cleaned = raw.split("#", 1)[0].rstrip("/")
        if not cleaned:
            continue
        if not (root / cleaned).exists():
            errors.append(f"path: unresolved reference `{raw}` in {rel}")


def check_harness_layout(root: Path, *, scope: str = "all") -> list[str]:
    errors: list[str] = []
    agents_md = root / "AGENTS.md"
    safety_rule = root / ".agents" / "rules" / "git-and-workspace-safety.md"
    agents_dir = root / ".agents"
    skills_dir = agents_dir / "skills"

    if not agents_md.is_file():
        errors.append("agents_md: missing root AGENTS.md")
    else:
        raw_bytes = agents_md.read_bytes()
        lines = raw_bytes.decode("utf-8").splitlines()
        if not lines:
            errors.append("agents_md: AGENTS.md is empty")
        if len(lines) > 110:
            errors.append(f"agents_md: AGENTS.md has {len(lines)} lines (limit 110)")
        if len(raw_bytes) >= 8000:
            errors.append(f"agents_md: AGENTS.md is {len(raw_bytes)} bytes (limit < 8000)")
        _check_markdown_paths(root, agents_md, errors)

    if not safety_rule.is_file():
        errors.append("agents_md: missing .agents/rules/git-and-workspace-safety.md")
    else:
        _check_markdown_paths(root, safety_rule, errors)

    if not skills_dir.is_dir():
        errors.append("skill: missing .agents/skills directory")
    else:
        actual = tuple(sorted(p.name for p in skills_dir.iterdir() if p.is_dir()))
        if actual != EXPECTED_SKILLS:
            errors.append(f"skill: expected {list(EXPECTED_SKILLS)}, found {list(actual)}")
        for name in actual:
            skill_md = skills_dir / name / "SKILL.md"
            if not skill_md.is_file():
                errors.append(f"skill: missing SKILL.md in .agents/skills/{name}")
                continue
            content = skill_md.read_text(encoding="utf-8")
            line_count = len(content.splitlines())
            if line_count > 140:
                errors.append(f"skill: {name}/SKILL.md has {line_count} lines (limit 140)")
            fm, err = _parse_frontmatter(content)
            if err:
                errors.append(f"skill: {name}/SKILL.md {err}")
            else:
                if fm.get("name") != name:
                    errors.append(f"skill: {name}/SKILL.md frontmatter name={fm.get('name')!r} != {name!r}")
                desc = str(fm.get("description") or "").strip()
                if len(desc) < 40:
                    errors.append(f"skill: {name}/SKILL.md description too short ({len(desc)} < 40)")
            _check_markdown_paths(root, skill_md, errors)

    if agents_dir.is_dir():
        for file_path in agents_dir.rglob("*"):
            if not file_path.is_file():
                continue
            if file_path.name in {"hooks.json", "plugin.json"} or file_path.suffix.lower() == ".sh":
                rel = file_path.relative_to(root).as_posix()
                errors.append(f"skill: forbidden hook/plugin/shell artifact inside .agents/: {rel}")

    if scope == "config":
        return errors

    # Full workspace checks (scope == "all")
    stage = subprocess.run(
        ["git", "-C", str(root), "ls-files", "--stage"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if stage.returncode != 0:
        errors.append(f"git: ls-files failed ({stage.stderr.strip()})")
    else:
        for line in stage.stdout.splitlines():
            if line.startswith("160000 "):
                errors.append(f"git: orphan gitlink in index: {line}")

    sub = subprocess.run(
        ["git", "-C", str(root), "submodule", "status"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if sub.returncode != 0:
        errors.append(f"git: submodule status exited {sub.returncode}: {sub.stderr.strip()}")

    for dirname in FORBIDDEN_ROOT_DIRS:
        if (root / dirname).exists():
            errors.append(f"root: unarchived external directory still at root: {dirname}/")

    for ignore_name in (".gitignore", ".ignore"):
        ignore_file = root / ignore_name
        if not ignore_file.is_file():
            errors.append(f"root: missing {ignore_name}")
        else:
            lines = {ln.strip() for ln in ignore_file.read_text(encoding="utf-8").splitlines()}
            if "_external_harnesses/" not in lines:
                errors.append(f"root: {ignore_name} missing `_external_harnesses/` entry")

    staleness_script = root / "_research_intelligence" / "checkpoints" / "check_staleness.py"
    if not staleness_script.is_file():
        errors.append("staleness: missing _research_intelligence/checkpoints/check_staleness.py")
    else:
        stale_run = subprocess.run(
            [sys.executable, str(staleness_script)],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        if stale_run.returncode != 0:
            errors.append(f"staleness: check_staleness.py failed: {stale_run.stdout.strip() or stale_run.stderr.strip()}")

    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify slr-engine workspace harness integrity.")
    parser.add_argument("--scope", choices=("all", "config"), default="all")
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[4]
    errors = check_harness_layout(root, scope=args.scope)
    print(json.dumps({"scope": args.scope, "ok": not errors, "error_count": len(errors), "errors": errors}, ensure_ascii=False, indent=2))
    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())
