# PixelStrata: Claude Code skills for making 2D and 3D pixel-art games

[![License: Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-blue.svg)](LICENSE)
[![Claude Code skills](https://img.shields.io/badge/Claude%20Code-agent%20skills-d97757)](https://docs.claude.com/en/docs/claude-code/skills)
[![Godot 4](https://img.shields.io/badge/Godot-4.x-478cbf?logo=godotengine&logoColor=white)](https://godotengine.org)
[![PixelLab](https://img.shields.io/badge/pixel%20art-PixelLab-8a5cf6)](https://pixellab.ai)
[![ElevenLabs](https://img.shields.io/badge/audio-ElevenLabs-black)](https://elevenlabs.io)
[![GitHub stars](https://img.shields.io/github/stars/jasonmello/pixelstrata?style=social)](https://github.com/jasonmello/pixelstrata/stargazers)

**Make 2D and 3D pixel-art games with Claude Code: plan it, generate pixel-art sprites and tilesets with
PixelLab, generate sound effects, music and voices with ElevenLabs, and build it in Godot, Unity,
Phaser or three.js.** PixelStrata is an open-source Agent Skills pack (also works as a Claude
Code plugin) that adds the planning, asset and tool layer to
[awesome-gamedev-agent-skills](https://github.com/gamedev-skills/awesome-gamedev-agent-skills).

```bash
npx skills add gamedev-skills/awesome-gamedev-agent-skills -a claude-code -g   # dependency
npx skills add jasonmello/pixelstrata -a claude-code -g
```

![Age of Silence: Roots, a village at day built with Claude Code, PixelLab and Godot](docs/demo/roots-village-day.jpg)

<table>
  <tr>
    <td><img src="docs/demo/roots-village-night.jpg" alt="The same village at night, with lamps lit"></td>
    <td><img src="docs/demo/roots-story-scene.jpg" alt="A story scene with a character portrait and dialogue"></td>
  </tr>
</table>

*Age of Silence: Roots by Scraphead Games, an isometric village builder made with Claude Code in
Godot 4, with pixel art from PixelLab, the game loop verified through godot-mcp, and audio from
ElevenLabs. This is the workflow PixelStrata packages. Screenshots © Scraphead Games, all rights
reserved; not covered by this repository's license.*

awesome-gamedev-agent-skills teaches the agent how to **code** games: engine detection, 77
engine, genre and discipline skills, and a router. PixelStrata adds what happens around the
code:

1. **Plan first.** PixelStrata always starts in plan mode and asks **which visual style** you want,
   picks core mechanics from [Gameplay Atlas](https://gameplayatlas.loopyhop.com/), and shows a
   plan with a credit estimate before anything is generated.
2. **Build in phases with gates:** Setup → Concept → Prototype → Vertical slice → Production →
   Polish → Ship, with project memory in files so sessions stay short.
3. **Generate assets:** pixel art with [PixelLab](https://pixellab.ai), and SFX, music and voice
   with [ElevenLabs](https://elevenlabs.io). Everything is tracked in an `assets.json` manifest.
4. **Use open-source tools** through dedicated skills (table below).
5. **Verify in the engine:** run the game through
   [godot-mcp](https://github.com/Coding-Solo/godot-mcp) and read the errors before calling a
   change done.
6. **Hand code to the router.** Code questions go to the awesome-gamedev router.

## Skills in this repo

| Skill | What it does |
|-------|--------------|
| `pixelstrata` | entry point: plan mode, style first, lifecycle, PixelLab + ElevenLabs pipeline, manifest |
| `pixelorama` | [Pixelorama](https://github.com/Orama-Interactive/Pixelorama): clean up pixel art, CLI spritesheet export |
| `material-maker` | [Material Maker](https://github.com/RodZill4/material-maker): procedural materials written as JSON, CLI export to Godot/Unity/Unreal |
| `terrain3d` | [Terrain3D](https://github.com/TokisanGames/Terrain3D): large terrains in Godot, heightmaps, foliage, runtime edits |
| `jolt-physics` | [Jolt Physics](https://github.com/jrouwe/JoltPhysics): Godot's 3D physics engine, plus standalone C++ |
| `three-quarks` | [three.quarks](https://github.com/Alchemist0823/three.quarks): particle VFX for three.js / R3F |
| `godot-mcp` | [godot-mcp](https://github.com/Coding-Solo/godot-mcp): run Godot, read errors, build scenes from the agent |

Publishing to itch.io and Steam comes from the dependency's `itch-publish` and `steam-publish`.

## How it works

```
"make a cozy farming game"
   └─ pixelstrata (plan mode)
        1. visual style?  ─► pixel-16bit · hi-bit · pixel-in-3D · low-poly · toon · ... (references/visual-styles.md)
        2. mechanics      ─► Gameplay Atlas: farming-*, relationships-*        (references/gameplay-atlas.md)
        3. plan           ─► stack, slice scope, assets.json draft, credit estimate ─► you approve
   └─ build in phases     ─► code: gamedev router (awesome-gamedev-agent-skills)
                             art: PixelLab → Pixelorama · audio: ElevenLabs
                             3D: Material Maker · Terrain3D · Jolt · VFX: three.quarks / engine
   └─ verify             ─► godot-mcp run_project + get_debug_output ─► commit
```

Project memory lives in files, not the chat: `CLAUDE.md` (from the included template),
`docs/gdd.md`, `assets.json` and `docs/devlog.md`. You can clear the conversation between phases
without losing anything, which keeps token use low. Full lifecycle:
[`claude-code-workflow.md`](skills/pixelstrata/references/claude-code-workflow.md).

## Install

Pick **one** method.

**Skills CLI** (any agent the [`skills`](https://www.npmjs.com/package/skills) CLI supports):

```bash
npx skills add gamedev-skills/awesome-gamedev-agent-skills -a claude-code -g   # dependency
npx skills add jasonmello/pixelstrata -a claude-code -g
```

**Script.** It installs the awesome-gamedev dependency from upstream if missing, copies the
PixelStrata skills to `~/.claude/skills` (backing up any you changed), and adds missing MCP servers:

```bash
git clone https://github.com/jasonmello/pixelstrata
cd pixelstrata && ./install.sh
```

**Claude Code plugins** (install both):

```bash
claude plugin marketplace add gamedev-skills/awesome-gamedev-agent-skills
claude plugin install gamedev@awesome-gamedev-agent-skills
claude plugin marketplace add jasonmello/pixelstrata
claude plugin install pixelstrata@pixelstrata
```

Then add the keys and MCP servers you want
([`setup.md`](skills/pixelstrata/references/setup.md)):

```bash
export PIXELLAB_API_KEY=...     # pixel art
export ELEVENLABS_API_KEY=...   # audio
python3 ~/.claude/skills/pixelstrata/scripts/doctor.py   # skills CLI or install.sh
python3 "$(find ~/.claude/plugins/cache -path '*pixelstrata/scripts/doctor.py' | head -1)"   # plugin
```

## Use

```
/pixelstrata I want to make a small roguelike about a lighthouse keeper
```

The audio generator also works on its own:

```bash
python3 skills/pixelstrata/scripts/elevenlabs_gen.py sfx "short 8-bit coin pickup" -o coin.mp3 --duration 0.6
python3 skills/pixelstrata/scripts/elevenlabs_gen.py manifest assets.json
```

So does the balance simulator, which shows how long players take to reach each purchase:

```bash
python3 skills/pixelstrata/scripts/balance_sim.py economy examples/economy.json
```

## Repository layout

```
skills/
  pixelstrata/
    SKILL.md                entry point
    references/             lifecycle, visual styles, Gameplay Atlas, PixelLab, ElevenLabs, manifest, import, balance, setup
    assets/CLAUDE.template.md
    scripts/                elevenlabs_gen.py, balance_sim.py, doctor.py (stdlib only)
  pixelorama/ material-maker/ terrain3d/ jolt-physics/ three-quarks/ godot-mcp/
docs/demo/                  screenshots of Age of Silence: Roots (© Scraphead Games, not Apache-2.0)
tools/build-marketplace.py  regenerate marketplace.json
tools/check-skills.py       check skills against the Contributing rules (runs in CI)
examples/assets.json        sample manifest
examples/economy.json       sample economy for balance_sim.py
.claude-plugin/             plugin + marketplace manifests
```

## Credits

- Built on **[awesome-gamedev-agent-skills](https://github.com/gamedev-skills/awesome-gamedev-agent-skills)**
  by Abhishek Barali and contributors (Apache-2.0), installed from upstream as a dependency.
  PixelStrata follows its [skill format](https://github.com/gamedev-skills/awesome-gamedev-agent-skills/blob/main/docs/SKILL-FORMAT.md).
- Mechanics reference: [Gameplay Atlas](https://gameplayatlas.loopyhop.com/), linked, not copied.
- The tool skills document third-party open-source projects (Pixelorama, Material Maker,
  Terrain3D, Jolt Physics, three.quarks, godot-mcp). None of their code is included.

## Costs & licensing

PixelLab and ElevenLabs are paid services; every generation uses your own credits, and generated
assets follow each provider's terms for your plan. This project is not affiliated with or endorsed
by PixelLab, ElevenLabs, Gameplay Atlas, awesome-gamedev-agent-skills or the authors of any tool
listed above.

## FAQ

**Does it work without PixelLab or ElevenLabs?** Yes. Every layer degrades gracefully: without
keys you still get the planning lifecycle, the code skills and the tool skills; asset generation
is skipped and reported.

**Which engines?** Anything the awesome-gamedev router covers (Godot, Unity, Unreal, Phaser,
PixiJS, three.js, Bevy, Defold, LÖVE, pygame, Roblox, Ebitengine). The engine-in-the-loop checks
(godot-mcp) and Terrain3D are Godot-specific; three.quarks is for three.js.

**Does it work with other agents?** The skills follow the open
[Agent Skills](https://agentskills.io) format, so any client that loads `SKILL.md` folders can use
them. The plan-mode step is Claude Code specific; other clients follow the same rule without it.

**Is it free?** The skills are free and open source (Apache-2.0). PixelLab and ElevenLabs bill
your own account.

## Contributing

Issues and PRs welcome: engine import checklists, prompt patterns, new tool skills. Skills use
frontmatter with `name` + `description` only, a body under 500 lines, and depth in `references/`.
Run `python3 tools/build-marketplace.py` after adding a skill, then `python3 tools/check-skills.py`
(CI runs it on every pull request).

## License

[Apache-2.0](LICENSE). See [NOTICE](NOTICE).

🇧🇷 [Leia em português](README.pt-BR.md)
