# Blender Agent CLI

Command-line interface for Blender Agent orchestration.

## Installation

### Option 1: Direct Execution
```bash
python cli.py <command>
```

### Option 2: Install as Package
```bash
pip install -e .
blender-agent <command>
```

## Commands

### `status` - System Health Check
```bash
blender-agent status
```
Shows version, core components, test status, and available products.

### `products` - List Available Products
```bash
blender-agent products
```
Lists all 4 product lines with their status.

### `demo` - Run Vertical Slice Demo
```bash
blender-agent demo
```
Executes the E2E DAG demonstration without Blender.

### `run` - Execute an Intent
```bash
blender-agent run "generate sprites for hero"
blender-agent run "export character for unreal" --dry-run
blender-agent run "create terrain from DEM" --workdir ./output
```

### `export` - Export Assets
```bash
blender-agent export HeroMesh WeaponMesh --engine unreal --output ./hero.fbx
blender-agent export Character --engine unity --lod 3
blender-agent export Level --engine godot
```

Supported engines: `unreal`, `unity`, `godot`

### `validate` - Validate Assets
```bash
blender-agent validate ./assets/hero.fbx
blender-agent validate ./models/*.blend --engine unity
```

### `sprites` - Generate Sprite Sheets (PixelSynth)
```bash
blender-agent sprites hero --directions 8 --animations idle,walk,attack
blender-agent sprites enemy -d 4 -a idle,attack -r 32 -o ./sprites
blender-agent sprites boss --directions 8 --verbose
```

Options:
- `--directions, -d`: Number of directions (default: 8)
- `--animations, -a`: Comma-separated animation names (default: idle)
- `--resolution, -r`: Sprite resolution in pixels (default: 64)
- `--output, -o`: Output directory (default: ./sprites)
- `--verbose, -v`: Show detailed output

## Global Options

```bash
--no-color     Disable colored output (useful for piping)
--help, -h     Show help
```

## Examples

### Full Sprite Workflow
```bash
# Check system status
blender-agent status

# Generate sprites for a character
blender-agent sprites hero --directions 8 --animations idle,walk,run,attack,death

# Export for multiple engines
blender-agent export HeroMesh --engine unreal -o ./exports/unreal/hero.fbx
blender-agent export HeroMesh --engine unity -o ./exports/unity/hero.fbx
```

### Game-Ready Export Pipeline
```bash
# Validate source asset
blender-agent validate ./source/hero.blend

# Export with LODs
blender-agent export HeroMesh --engine unreal --lod 4 -o ./game/assets/hero.fbx

# Run full orchestration
blender-agent run "process hero for production" --workdir ./output
```

## Exit Codes

- `0`: Success
- `1`: Error (validation failed, command failed, etc.)

## Product Shortcuts

The CLI includes direct shortcuts for common product operations:

| Product | Command | Example |
|---------|---------|---------|
| PixelSynth | `sprites` | `blender-agent sprites hero` |
| GameReady | `export` | `blender-agent export Hero --engine unreal` |

More product-specific commands can be added on request.
