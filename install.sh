#!/usr/bin/env bash
# Install Gamedev Forge for Claude Code: its dependency (the awesome-gamedev-agent-skills router
# and skills, from upstream), the Forge skills, and the PixelLab and Godot MCP servers (only when
# missing). Forge skills that differ from an existing copy are backed up before being replaced.
set -euo pipefail

here="$(cd "$(dirname "$0")" && pwd)"
skills_dir="${CLAUDE_SKILLS_DIR:-$HOME/.claude/skills}"
backup="$(dirname "$skills_dir")/skills-backup/$(date +%Y%m%d-%H%M%S)"
backed_up=0

install_skill() {  # <source dir> <target name>
  local target="$skills_dir/$2"
  if [ -e "$target" ] && ! diff -rq "$1" "$target" >/dev/null 2>&1; then
    mkdir -p "$backup"
    mv "$target" "$backup/$2"
    backed_up=$((backed_up + 1))
  fi
  rm -rf "$target"
  cp -R "$1" "$target"
}

mkdir -p "$skills_dir"

echo "1/3 dependency: awesome-gamedev-agent-skills (router + engine/genre/discipline skills)"
if [ -f "$skills_dir/gamedev/SKILL.md" ] || [ -f "$skills_dir/router/SKILL.md" ]; then
  echo "   already installed (update with: npx skills update -g)"
elif command -v npx >/dev/null; then
  npx -y skills add gamedev-skills/awesome-gamedev-agent-skills -a claude-code -g -y \
    || echo "   ! install failed; see skills/gamedev-forge/references/setup.md §1"
else
  echo "   ! npx not found (Node.js 22.20+); install the dependency manually (setup.md §1)"
fi

echo "2/3 gamedev-forge skills -> $skills_dir"
mkdir -p "$skills_dir"
for skill in "$here"/skills/*/; do
  install_skill "$skill" "$(basename "$skill")"
  echo "   $(basename "$skill")"
done
[ "$backed_up" -eq 0 ] || echo "   $backed_up changed skill(s) backed up to $backup"

echo "3/3 MCP servers"
if ! command -v claude >/dev/null; then
  echo "   ! claude CLI not found; add PixelLab and godot-mcp manually (setup.md §2)"
else
  if claude mcp get pixellab >/dev/null 2>&1; then
    echo "   pixellab: already configured"
  elif [ -n "${PIXELLAB_API_KEY:-}" ]; then
    claude mcp add --transport http pixellab https://api.pixellab.ai/mcp \
      --header "Authorization: Bearer $PIXELLAB_API_KEY" -s user
  else
    echo "   ! pixellab: PIXELLAB_API_KEY not set; export it and re-run"
  fi
  if claude mcp get godot >/dev/null 2>&1; then
    echo "   godot: already configured"
  else
    claude mcp add godot -s user ${GODOT_PATH:+-e GODOT_PATH="$GODOT_PATH"} -- npx -y @coding-solo/godot-mcp
  fi
fi

[ -n "${ELEVENLABS_API_KEY:-}" ] || echo "note: export ELEVENLABS_API_KEY to enable audio generation"
echo "done. check with: python3 $skills_dir/gamedev-forge/scripts/forge_doctor.py"
