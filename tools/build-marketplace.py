#!/usr/bin/env python3
"""Regenerate .claude-plugin/marketplace.json from every SKILL.md in skills/.

The entry lists no components: plugin.json is the manifest and Claude Code finds the skills in
skills/ by itself. Listing them here as well makes the plugin fail to load (conflicting manifests).
"""
import json
from pathlib import Path

root = Path(__file__).resolve().parent.parent
paths = sorted(p.parent.relative_to(root).as_posix() for p in root.glob("skills/*/SKILL.md"))

marketplace = {
    "name": "pixelstrata",
    "owner": {"name": "Jason Mello"},
    "metadata": {"description": "The planning, asset and tool layer for awesome-gamedev-agent-skills."},
    "plugins": [{
        "name": "pixelstrata",
        "source": "./",
        "description": f"PixelStrata: lifecycle, PixelLab art, ElevenLabs audio and {len(paths) - 1} tool skills. "
                       "Install gamedev@awesome-gamedev-agent-skills alongside it.",
    }],
}
out = root / ".claude-plugin" / "marketplace.json"
out.write_text(json.dumps(marketplace, indent=2, ensure_ascii=False) + "\n")
print(f"{out.relative_to(root)}: {len(paths)} skills")
