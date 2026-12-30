#!/usr/bin/env python3
"""Validate an Agent Skill folder and its eval cases."""

from __future__ import annotations

import re
import sys
from pathlib import Path

NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
KEY_RE = re.compile(r"^([a-z][a-z0-9-]*):\s*(.*)$")
ALLOWED_KEYS = {
    "name",
    "description",
    "license",
    "allowed-tools",
    "metadata",
    "compatibility",
}
MAX_NAME = 64
MAX_DESCRIPTION = 1024
MAX_BODY_LINES = 500


def _parse_frontmatter(text: str) -> tuple[dict[str, str], str]:
    if not text.startswith("---"):
        raise ValueError("missing YAML frontmatter at the top of SKILL.md")
    lines = text.splitlines()
    end = next((i for i in range(1, len(lines)) if lines[i] == "---"), None)
    if end is None:
        raise ValueError("frontmatter is not closed with ---")
    fields: dict[str, str] = {}
    current = None
    for raw in lines[1:end]:
        if not raw.strip():
            continue
        match = KEY_RE.match(raw)
        if match:
            key, value = match.groups()
            if key in fields:
                raise ValueError(f"duplicate frontmatter key: {key}")
            fields[key] = value.strip()
            current = key
        elif raw.startswith((" ", "\t")) and current:
            fields[current] = f"{fields[current]} {raw.strip()}".strip()
        else:
            raise ValueError(f"invalid frontmatter line: {raw!r}")
    return fields, "\n".join(lines[end + 1 :]).strip()


def _without_fenced_code(text: str) -> str:
    """Keep prose, skipping backtick and tilde fenced code blocks."""
    fence = None
    lines = []
    for line in text.splitlines():
        match = re.match(r"^ {0,3}(`{3,}|~{3,})(.*)$", line)
        if fence is None:
            if match:
                marker, info = match.groups()
                # A backtick fence's info string cannot contain backticks.
                if marker[0] != "`" or "`" not in info:
                    fence = marker
                    lines.append("")
                    continue
            lines.append(line)
        else:
            if match:
                marker, rest = match.groups()
                if (
                    marker[0] == fence[0]
                    and len(marker) >= len(fence)
                    and not rest.strip(" \t")
                ):
                    fence = None
            lines.append("")
    return "\n".join(lines)


def _check_links(path: Path, root: Path, errors: list[str]) -> None:
    text = _without_fenced_code(path.read_text(encoding="utf-8"))
    targets = re.findall(r"!?\[[^\]]*\]\(([^)]+)\)", text)
    targets += re.findall(r'<img[^>]+src="([^"]+)"', text)
    for tag in re.findall(r"<img\b[^>]*>", text, re.I):
        if not re.search(r"(?<![-\w])alt\s*=", tag, re.I):
            errors.append(f"{path.relative_to(root)}: <img> tag is missing an alt attribute: {tag}")
    for raw in targets:
        target = raw.strip()
        if target.startswith(("http://", "https://", "#", "mailto:")):
            continue
        target = target.split("#", 1)[0]
        if not target:
            continue
        resolved = (path.parent / target).resolve()
        if not resolved.is_relative_to(root):
            errors.append(f"{path.relative_to(root)}: link target escapes the skill folder: {raw}")
            continue
        if not resolved.exists():
            errors.append(f"{path.relative_to(root)}: link target does not exist: {raw}")
    for ref in sorted(set(re.findall(r"`((?:references|scripts|assets)/[^`\s]+)`", text))):
        if not (root / ref).exists():
            errors.append(f"{path.relative_to(root)}: referenced file does not exist: {ref}")


def _check_evals(root: Path, errors: list[str]) -> None:
    evals = root / "evals"
    if not evals.exists():
        return
    if not evals.is_dir():
        errors.append("evals exists but is not a directory")
        return
    for case in sorted(p for p in evals.iterdir() if p.is_dir()):
        if not NAME_RE.match(case.name):
            errors.append(f"evals/{case.name}: case name must be kebab-case")
        prompt = case / "prompt.md"
        if not prompt.is_file():
            errors.append(f"evals/{case.name}: missing prompt.md")
        else:
            text = prompt.read_text(encoding="utf-8")
            if not text.startswith("---"):
                errors.append(f"evals/{case.name}/prompt.md: missing settings block")
            else:
                parts = text.split("---", 2)
                if len(parts) != 3 or not parts[2].strip():
                    errors.append(f"evals/{case.name}/prompt.md: missing prompt text")
        case_yaml = case / "case.yaml"
        if not case_yaml.is_file():
            errors.append(f"evals/{case.name}: missing case.yaml")
        else:
            meta = case_yaml.read_text(encoding="utf-8")
            if not re.search(r"^schema_version:\s*[\"']?1\.", meta, re.MULTILINE):
                errors.append(f"evals/{case.name}/case.yaml: missing schema_version")
            name_match = re.search(r"^name:\s*(\S+)\s*$", meta, re.MULTILINE)
            if not name_match or name_match.group(1) != case.name:
                errors.append(
                    f"evals/{case.name}/case.yaml: name must match the folder name"
                )
        graders = sorted((case / "graders").glob("*.md"))
        if not graders:
            errors.append(f"evals/{case.name}: missing graders/*.md")
        for grader in graders:
            text = grader.read_text(encoding="utf-8")
            if not text.startswith("---") or "type:" not in text.split("---", 2)[1]:
                errors.append(f"evals/{case.name}/graders/{grader.name}: missing grader frontmatter")


def validate_skill(skill_path: str | Path) -> list[str]:
    root = Path(skill_path).resolve()
    errors: list[str] = []
    if not root.is_dir():
        return [f"not a directory: {root}"]
    skill_md = root / "SKILL.md"
    if not skill_md.is_file():
        return ["SKILL.md not found at the skill root"]

    skill_files = [
        p
        for p in root.rglob("SKILL.md")
        if "evals" not in p.relative_to(root).parts[:-1]
    ]
    if len(skill_files) > 1:
        extras = sorted(
            str(p.relative_to(root))
            for p in skill_files
            if p.resolve() != skill_md.resolve()
        )
        errors.append(f"only one SKILL.md is allowed; extra: {', '.join(extras)}")

    text = skill_md.read_text(encoding="utf-8")
    try:
        fields, body = _parse_frontmatter(text)
    except ValueError as exc:
        return [f"SKILL.md: {exc}"]
    for key in sorted(set(fields) - ALLOWED_KEYS):
        errors.append(f"SKILL.md: unexpected frontmatter key: {key}")
    name = fields.get("name", "")
    description = fields.get("description", "")
    if not name:
        errors.append("SKILL.md: missing name")
    else:
        if not NAME_RE.match(name) or len(name) > MAX_NAME:
            errors.append(
                f"SKILL.md: name must be kebab-case and at most {MAX_NAME} characters"
            )
        if name != root.name:
            errors.append(f"SKILL.md: name '{name}' must match the folder '{root.name}'")
    if not description:
        errors.append("SKILL.md: missing description")
    else:
        if len(description) > MAX_DESCRIPTION:
            errors.append(
                f"SKILL.md: description is {len(description)} characters; max is {MAX_DESCRIPTION}"
            )
        if "<" in description or ">" in description:
            errors.append("SKILL.md: description cannot contain angle brackets")
    if not body:
        errors.append("SKILL.md: body is empty")
    body_lines = len(body.splitlines())
    if body_lines > MAX_BODY_LINES:
        errors.append(f"SKILL.md: body has {body_lines} lines; max is {MAX_BODY_LINES}")

    _check_links(skill_md, root, errors)
    readme = root / "README.md"
    if readme.is_file():
        _check_links(readme, root, errors)
    _check_evals(root, errors)
    return errors


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print("Usage: python scripts/validate_skill.py <skill_directory>")
        return 1
    errors = validate_skill(argv[1])
    if errors:
        for error in errors:
            print(f"error: {error}")
        return 1
    print(f"Skill is valid: {argv[1]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
