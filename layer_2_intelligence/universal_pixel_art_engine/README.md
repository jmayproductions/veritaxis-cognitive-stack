# UPAS - Universal Pixel Art System

A comprehensive pixel art generation and manipulation system.

## Overview

UPAS (Universal Pixel Art System) provides tools for creating, editing, and managing pixel art assets with support for sprites, animations, and color palettes.

## Features

- Sprite creation and editing
- Color palette management
- Animation support
- Asset dataset management
- Aseprite integration

## Installation

```bash
pip install -e .
```

## Quick Start

```python
from upas.core import SpriteEditor

# Create a sprite editor
editor = SpriteEditor(width=32, height=32)

# Draw pixel art
editor.set_pixel(16, 16, color=(255, 0, 0))
editor.save("sprite.png")
```

## Architecture

```
upas/
├── core/              # Core sprite editing
├── aseprite/          # Aseprite integration
├── dataset/           # Asset datasets
└── training/          # ML training utilities
```

## Documentation

See `docs/` directory for detailed documentation.

## License

See LICENSE file for details.

## Security

See SECURITY.md for vulnerability reporting and security policies.
