#!/usr/bin/env python3
"""Validate every skills/*/SKILL.md against the Agent Skills specification.

Zero dependencies (Python standard library only). Exit code 0 = all valid.

Checks:
  - frontmatter starts on line 1 (--- must be the very first line)
  - required fields: name, description
  - name matches parent directory
  - name: 1-64 chars, lowercase letters / digits / single hyphens, no leading/trailing hyphen
  - description: 1-1024 chars
  - license/compatibility length limits when present
  - body under 500 lines (spec recommendation)
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS_DIR = ROOT / "skills"

NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
MAX_NAME = 64
MAX_DESC = 1024
MAX_COMPAT = 500
MAX_BODY_LINES = 500


def parse_frontmatter(text: str) -> tuple[dict, str] | None:
    if not text.startswith("---"):
        return None
    lines = text.split("\n")
    if lines[0].strip() != "---":
        return None
    end = None
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            end = i
            break
    if end is None:
        return None
    meta: dict[str, str] = {}
    for raw in lines[1:end]:
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if ":" not in line:
            continue
        key, _, val = line.partition(":")
        key = key.strip()
        val = val.strip().strip('"').strip("'")
        if key and key not in meta:
            meta[key] = val
    body = "\n".join(lines[end + 1 :])
    return meta, body


def validate_file(path: Path) -> list[str]:
    errors: list[str] = []
    rel = path.relative_to(ROOT)
    text = path.read_text(encoding="utf-8")
    folder = path.parent.name

    parsed = parse_frontmatter(text)
    if parsed is None:
        return [f"{rel}: frontmatter missing or does not start on line 1 with ---"]
    meta, body = parsed

    name = meta.get("name", "")
    desc = meta.get("description", "")

    if not name:
        errors.append(f"{rel}: required field 'name' missing")
    else:
        if name != folder:
            errors.append(f"{rel}: name '{name}' does not match folder '{folder}'")
        if not (1 <= len(name) <= MAX_NAME):
            errors.append(f"{rel}: name length {len(name)} outside 1-{MAX_NAME}")
        if not NAME_RE.match(name):
            errors.append(f"{rel}: name '{name}' must be lowercase alnum with single hyphens")

    if not desc:
        errors.append(f"{rel}: required field 'description' missing")
    elif len(desc) > MAX_DESC:
        errors.append(f"{rel}: description {len(desc)} chars > {MAX_DESC}")

    compat = meta.get("compatibility")
    if compat is not None and len(compat) > MAX_COMPAT:
        errors.append(f"{rel}: compatibility {len(compat)} chars > {MAX_COMPAT}")

    body_lines = len([ln for ln in body.split("\n")])
    if body_lines > MAX_BODY_LINES:
        errors.append(f"{rel}: body {body_lines} lines > {MAX_BODY_LINES} (move detail to references/)")

    if len(desc) > 0 and len(desc) < 60:
        errors.append(f"{rel}: description too short ({len(desc)} chars) — say what it does AND when to use it")

    return errors


def main() -> int:
    if not SKILLS_DIR.is_dir():
        print("skills/ directory not found", file=sys.stderr)
        return 1
    files = sorted(SKILLS_DIR.glob("*/SKILL.md"))
    if not files:
        print("no skills/*/SKILL.md found", file=sys.stderr)
        return 1

    all_errors: list[str] = []
    for f in files:
        errs = validate_file(f)
        status = "OK " if not errs else "FAIL"
        print(f"[{status}] {f.relative_to(ROOT)}")
        all_errors.extend(errs)

    print()
    if all_errors:
        for e in all_errors:
            print(f"  error: {e}", file=sys.stderr)
        print(f"\n{len(all_errors)} error(s) across {len(files)} skill(s)", file=sys.stderr)
        return 1
    print(f"All {len(files)} skills valid.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
