#!/usr/bin/env python3
"""Build a distributable .skill archive from a skill folder."""

from __future__ import annotations

import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from validate_skill import validate_skill

INCLUDE_FILES = {"SKILL.md", "LICENSE"}
INCLUDE_DIRS = {"references", "assets"}
FIXED_TIME = (2026, 1, 1, 0, 0, 0)


def _skill_files(root: Path) -> list[Path]:
    files: list[Path] = []
    for name in INCLUDE_FILES:
        entry = root / name
        if entry.is_symlink():
            raise ValueError(f"symlinks are not allowed in skill package: {entry.relative_to(root).as_posix()}")
        if entry.is_file():
            files.append(entry)
    for dirname in INCLUDE_DIRS:
        folder = root / dirname
        if folder.is_symlink():
            raise ValueError(f"symlinks are not allowed in skill package: {folder.relative_to(root).as_posix()}")
        if folder.is_dir():
            for p in sorted(folder.rglob("*")):
                if p.name.startswith("."):
                    continue
                if p.is_symlink():
                    raise ValueError(f"symlinks are not allowed in skill package: {p.relative_to(root).as_posix()}")
                if p.is_file():
                    files.append(p)
    return sorted(files)


def build_package(skill_path: str | Path, output_dir: str | Path | None = None) -> Path:
    root = Path(skill_path).resolve()
    errors = validate_skill(root)
    if errors:
        raise ValueError("; ".join(errors))
    out_dir = Path(output_dir).resolve() if output_dir else Path.cwd() / "dist"
    out_dir.mkdir(parents=True, exist_ok=True)
    archive = out_dir / f"{root.name}.skill"
    with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as zf:
        for path in _skill_files(root):
            arcname = f"{root.name}/{path.relative_to(root).as_posix()}"
            info = zipfile.ZipInfo(arcname, date_time=FIXED_TIME)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            zf.writestr(info, path.read_bytes())
    return archive


def main(argv: list[str]) -> int:
    if len(argv) not in (2, 3):
        print("Usage: python scripts/package_skill.py <skill_directory> [output_dir]")
        return 1
    try:
        archive = build_package(argv[1], argv[2] if len(argv) == 3 else None)
    except ValueError as exc:
        print(f"error: {exc}")
        return 1
    print(f"Built {archive}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
