# PixelStrata (português)

**A camada de planejamento, assets e ferramentas para o [awesome-gamedev-agent-skills](https://github.com/gamedev-skills/awesome-gamedev-agent-skills).** Faça um jogo com o Claude Code do início ao fim: o awesome-gamedev ensina o agente a programar o jogo; o PixelStrata cuida do resto.

![Age of Silence: Roots: a vila de dia](docs/demo/roots-village-day.jpg)

*Age of Silence: Roots, da Scraphead Games: um jogo de construção de vila isométrico feito com o Claude Code no Godot 4, com pixel art do PixelLab, testes pelo godot-mcp e áudio da ElevenLabs. É esse fluxo de trabalho que o PixelStrata empacota. Imagens © Scraphead Games, todos os direitos reservados; não estão cobertas pela licença do repositório.*

A skill de entrada `pixelstrata`:

1. **Planeja primeiro.** Sempre começa no modo de planejamento (plan mode) e pergunta **qual estilo visual** você quer. Escolhe as mecânicas principais no [Gameplay Atlas](https://gameplayatlas.loopyhop.com/) e mostra o plano, com estimativa de créditos, antes de gerar qualquer coisa.
2. **Constrói por fases com aprovação:** Setup → Conceito → Protótipo → Vertical slice → Produção → Polimento → Lançamento.
3. **Código:** passa para o roteador `gamedev` do [awesome-gamedev-agent-skills](https://github.com/gamedev-skills/awesome-gamedev-agent-skills) (de Abhishek Barali e colaboradores, Apache-2.0). Ele é uma dependência instalada direto da fonte original, não uma cópia.
4. **Assets:** pixel art com [PixelLab](https://pixellab.ai); efeitos, música e vozes com [ElevenLabs](https://elevenlabs.io); tudo registrado no `assets.json`.
5. **Verifica na engine:** roda o jogo pelo [godot-mcp](https://github.com/Coding-Solo/godot-mcp) e lê os erros.

Skills de ferramentas incluídas: `pixelorama` ([Pixelorama](https://github.com/Orama-Interactive/Pixelorama)), `material-maker` ([Material Maker](https://github.com/RodZill4/material-maker)), `terrain3d` ([Terrain3D](https://github.com/TokisanGames/Terrain3D)), `jolt-physics` ([Jolt](https://github.com/jrouwe/JoltPhysics)), `three-quarks` ([three.quarks](https://github.com/Alchemist0823/three.quarks)) e `godot-mcp`. A publicação no itch.io e na Steam vem das skills `itch-publish` e `steam-publish`.

A memória do projeto fica em arquivos (`CLAUDE.md`, `docs/gdd.md`, `assets.json`, `docs/devlog.md`). Assim dá para limpar a conversa entre fases sem perder nada e economizar tokens.

## Instalação (escolha **um** método)

```bash
git clone https://github.com/jasonmello/pixelstrata
cd pixelstrata && ./install.sh     # instala a dependência, faz backup de skills alteradas e adiciona MCPs que faltam
```

ou os dois plugins:

```bash
claude plugin marketplace add gamedev-skills/awesome-gamedev-agent-skills
claude plugin install gamedev@awesome-gamedev-agent-skills
claude plugin marketplace add jasonmello/pixelstrata
claude plugin install pixelstrata@pixelstrata
```

Depois:

```bash
export PIXELLAB_API_KEY=...
export ELEVENLABS_API_KEY=...
python3 ~/.claude/skills/pixelstrata/scripts/doctor.py   # skills CLI ou install.sh
python3 "$(find ~/.claude/plugins/cache -path '*pixelstrata/scripts/doctor.py' | head -1)"   # plugin
```

## Uso

```
/pixelstrata quero fazer um roguelike curto sobre um faroleiro
```

PixelLab e ElevenLabs são pagos: cada geração usa os seus créditos, e os assets seguem os termos de cada serviço. Licença [Apache-2.0](LICENSE).
