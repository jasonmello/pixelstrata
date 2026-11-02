#!/usr/bin/env python3
"""Regenerate .claude-plugin/marketplace.json from every SKILL.md in skills/."""
import json
from pathlib import Path

root = Path(__file__).resolve().parent.parent
paths = sorted(p.parent.relative_to(root).as_posix() for p in root.glob("skills/*/SKILL.md"))

marketplace = {
    "name": "gamedev-forge",
    "owner": {"name": "Jason Mello"},
    "metadata": {"description": "The planning, asset and tool layer for awesome-gamedev-agent-skills."},
    "plugins": [{
        "name": "gamedev-forge",
        "source": "./",
        "description": f"Gamedev Forge: lifecycle, PixelLab art, ElevenLabs audio and {len(paths) - 1} tool skills. "
                       "Install gamedev@awesome-gamedev-agent-skills alongside it.",
        "strict": False,
        "skills": [f"./{p}" for p in paths],
    }],
}
out = root / ".claude-plugin" / "marketplace.json"
out.write_text(json.dumps(marketplace, indent=2, ensure_ascii=False) + "\n")
print(f"{out.relative_to(root)}: {len(paths)} skills")
