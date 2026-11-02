#!/usr/bin/env python3
"""Check every skills/*/SKILL.md against the rules in README "Contributing".

Frontmatter has only `name` and `description`, `name` matches the folder, and the body stays
under 500 lines. Also fails when .claude-plugin/marketplace.json is out of date. Exits 1 on any
problem so CI can block the merge.
"""
import json
import subprocess
import sys
from pathlib import Path

root = Path(__file__).resolve().parent.parent
MAX_BODY_LINES = 500
problems = []

for skill in sorted(root.glob("skills/*/SKILL.md")):
    rel = skill.relative_to(root).as_posix()
    lines = skill.read_text(encoding="utf-8").splitlines()
    if not lines or lines[0] != "---" or "---" not in lines[1:]:
        problems.append(f"{rel}: missing frontmatter")
        continue
    end = lines.index("---", 1)
    keys = [l.split(":", 1)[0] for l in lines[1:end] if l and not l[0].isspace()]
    if sorted(keys) != ["description", "name"]:
        problems.append(f"{rel}: frontmatter keys are {keys}, expected name and description only")
    name = next((l.split(":", 1)[1].strip() for l in lines[1:end] if l.startswith("name:")), "")
    if name != skill.parent.name:
        problems.append(f"{rel}: name '{name}' does not match folder '{skill.parent.name}'")
    body = len(lines) - end - 1
    if body >= MAX_BODY_LINES:
        problems.append(f"{rel}: body is {body} lines, keep it under {MAX_BODY_LINES} (move depth to references/)")

marketplace = root / ".claude-plugin" / "marketplace.json"
before = marketplace.read_text(encoding="utf-8")
subprocess.run([sys.executable, str(root / "tools" / "build-marketplace.py")], check=True, capture_output=True)
if marketplace.read_text(encoding="utf-8") != before:
    marketplace.write_text(before, encoding="utf-8")
    problems.append(".claude-plugin/marketplace.json is out of date: run python3 tools/build-marketplace.py")
json.loads(before)

for p in problems:
    print(f"✗ {p}")
print(f"{len(list(root.glob('skills/*/SKILL.md')))} skills checked, {len(problems)} problem(s)")
sys.exit(1 if problems else 0)
