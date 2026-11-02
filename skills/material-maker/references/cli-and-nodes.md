# Material Maker: CLI, custom nodes and painting

Checked against Material Maker 1.8 source (`parse_args.gd`, `addons/material_maker/nodes/*.mmg`,
`material_maker/doc/*.rst`). The docs page on the command line is incomplete. The source is
authoritative.

## Command line

```
material_maker --export-material [-t|--target "<Profile>"] [-o|--output-dir <dir>]
               [--output-file <pattern>] [--size <px>] <files...>
```

`--export-material` must be the first argument: the parser skips whatever comes first. Use
absolute paths for `-o` and the input files: relative ones resolve from the app's own folder.

| Flag | Default | Notes |
|------|---------|-------|
| `--export-material` / `--export` | — | export, then quit |
| `-t`, `--target` | `Godot/Godot 4 Standard` | inexact names are fuzzy-matched (it prints `Using target X`) |
| `-o`, `--output-dir` | current dir | only the last folder is created: `mkdir -p` it first |
| `--output-file` | `%f` | `%f` file basename, `%N`/`%n` material name (`%n` lowercase_underscored), `%A`/`%a` author |
| `--size` | 2048 | pixels, power of two |
| `--no-splash` | — | skip the splash screen |

- Inputs may use `*` wildcards (matches `.ptex` only).
- `website:1591-1606` or `website:12,15,20` downloads materials from materialmaker.org by id and
  exports them.
- Export and Auto Export nodes in the graph also run.
- `material_maker file.ptex` (no export flag) opens the file in the UI.

Batch example:

```bash
material_maker --export-material -t "Godot/Godot 4 ORM" --size 1024 \
  -o "$PWD/assets/materials" --output-file "%n" "$PWD"/materials/*.ptex
```

## Custom GLSL nodes (`.mmg`, JSON)

Create one in the UI with Miscellaneous → Custom Shader, or press Ctrl+W on any shader node to
make it editable. Saved nodes are JSON with a `shader_model`:

```json
{
  "name": "stripes", "type": "shader",
  "shader_model": {
    "name": "Stripes",
    "parameters": [{"name": "count", "type": "float", "default": 8, "min": 1, "max": 64, "step": 1}],
    "inputs": [{"name": "in", "type": "f", "default": "1.0"}],
    "outputs": [{"type": "f", "f": "$in($uv) * step(0.5, fract($uv.x * $count))"}],
    "global": "", "instance": "", "code": ""
  }
}
```

- Output types: `f` (grayscale), `rgb`, `rgba`, `sdf2d`, `sdf3d`, `tex3d`.
- Parameters: float, size, enum, boolean, color, gradient (`$grad($uv.x)`), curve, polygon,
  polyline, splines, pixels, lattice. Reference them as `$name` or `$(name)`.
- Inputs are functions of a vec2: `$in(2.0 * $uv)`. `$uv` is implicit. Input defaults are GLSL
  expressions.
- Tabs: General (params/inputs), Outputs, Global functions, Instance functions, Main code.
- Compare with a real definition in `addons/material_maker/nodes/` before relying on a field
  name. The JSON above shows the shape, not a verified file.

Export targets of a material node can be edited too ("Edit export targets"). Templates use
`$if`/`$fi`, `$(param:x)`, `$(connected:x)` and `$begin_generate`/`$end_generate`.

## Painting projects

File → New paint project: a mesh (.obj/.glb/.gltf/.fbx) with UVs and **one submesh**, plus a
texture size, saved as `.mmpp`. There are two painting engines: view space (crosses UV seams, may
stretch) and texture space (no stretch, stops at seams). Brushes are graphs and layers can be
procedural. Export the painted maps like a material.
