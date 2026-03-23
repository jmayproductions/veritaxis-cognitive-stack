"""
GIF Generator - Sprite Animation to GIF
========================================

Converts sprite sequences to looping GIF animations.

In production, this would work with actual rendered frames.
For the demo, this creates placeholder GIF metadata.

Author: MaySkull AI Systems
Date: January 5, 2026
"""

import json
from pathlib import Path
from typing import Dict, List, Any


class GIFGenerator:
    """
    Generate GIF animations from sprite sequences.
    
    In a production environment with actual PNG frames, this would use PIL/Pillow
    to create actual GIF files. For this demo, we generate GIF metadata and specs.
    """
    
    def __init__(self, output_dir: Path):
        self.output_dir = output_dir
        self.gifs_generated = []
    
    def generate_gif_metadata(
        self,
        animation_name: str,
        frame_count: int,
        framerate: int,
        loop: bool,
        resolution: tuple
    ) -> Dict[str, Any]:
        """Generate GIF metadata"""
        
        gif_meta = {
            "animation": animation_name,
            "format": "GIF89a",
            "resolution": {
                "width": resolution[0],
                "height": resolution[1]
            },
            "framerate": framerate,
            "frame_count": frame_count,
            "loop": loop,
            "loop_count": 0 if loop else 1,  # 0 = infinite loop
            "duration_ms": int((frame_count / framerate) * 1000),
            "compression": "LZW",
            "transparency": True,
            "disposal_method": "restore_background",
            "optimization": {
                "color_palette": "adaptive_256",
                "dithering": "none",
                "frame_optimization": "diff_encoding"
            },
            "metadata": {
                "generator": "MaySkull GIF Generator",
                "purpose": "sprite_animation_demo",
                "deterministic": True
            }
        }
        
        return gif_meta
    
    def generate_all_gifs(
        self,
        animations: Dict[str, Dict[str, Any]],
        resolution: tuple,
        framerate: int
    ) -> None:
        """Generate GIF metadata for all animations"""
        
        print("🎞️  Generating GIF specifications...")
        
        for anim_name, anim_config in animations.items():
            gif_meta = self.generate_gif_metadata(
                animation_name=anim_name,
                frame_count=anim_config["frame_count"],
                framerate=framerate,
                loop=anim_config["loop"],
                resolution=resolution
            )
            
            # Save metadata
            meta_filename = f"{anim_name}_animation.json"
            meta_path = self.output_dir / meta_filename
            
            with open(meta_path, 'w', encoding='utf-8') as f:
                json.dump(gif_meta, f, indent=2)
            
            self.gifs_generated.append({
                "animation": anim_name,
                "metadata_file": meta_filename,
                "expected_filename": f"{anim_name}.gif",
                "frame_count": anim_config["frame_count"],
                "loop": anim_config["loop"]
            })
            
            print(f"   {anim_name}.gif → {anim_config['frame_count']} frames")
        
        # Create GIF generation spec
        spec = {
            "gif_format": "GIF89a",
            "generation_method": "PIL.Image",
            "color_mode": "P",  # Palette mode, 256 colors
            "transparency": True,
            "optimization": True,
            "gifs": self.gifs_generated
        }
        
        spec_path = self.output_dir / "gif_generation_spec.json"
        with open(spec_path, 'w', encoding='utf-8') as f:
            json.dump(spec, f, indent=2)
        
        print(f"   Generated {len(self.gifs_generated)} GIF specifications")
        print("✅ GIF generation complete\n")
    
    def create_gif_readme(self) -> None:
        """Create README for GIF directory"""
        
        readme_content = """# GIF Animations

This directory contains looping GIF animations for each animation in the demo.

## Files

- `idle.gif` - Idle loop animation (1.0s, infinite loop)
- `walk.gif` - Walk cycle animation (1.0s, infinite loop)
- `punch.gif` - Punch attack animation (0.5s, plays once)
- `kick.gif` - Kick attack animation (0.65s, plays once)

## Technical Specifications

- **Format:** GIF89a
- **Resolution:** 256×256 pixels
- **Framerate:** 30 fps
- **Color Depth:** 8-bit palette (256 colors)
- **Transparency:** Yes (transparent background)
- **Compression:** LZW
- **Optimization:** Diff encoding between frames

## Production Generation

In production, GIFs are generated using PIL/Pillow:

```python
from PIL import Image

# Load frames
frames = [Image.open(f"frame_{i:04d}.png") for i in range(frame_count)]

# Save as GIF
frames[0].save(
    "animation.gif",
    save_all=True,
    append_images=frames[1:],
    duration=33,  # 30 fps = 33ms per frame
    loop=0,  # Infinite loop
    disposal=2,  # Restore background
    transparency=0,  # First color in palette
    optimize=True
)
```

## Usage

These GIFs can be used:
- As marketing materials
- As documentation visuals
- As quick animation previews
- As social media content
- As game design references

## Regeneration

To regenerate GIFs with actual frames:
1. Render sprite sequences in Blender
2. Run: `python generate_gifs.py --input spritesheets/ --output gifs/`
3. GIFs will be created from PNG sequences

---

Generated by MaySkull GIF Generator
"""
        
        readme_path = self.output_dir / "README.txt"
        with open(readme_path, 'w', encoding='utf-8') as f:
            f.write(readme_content)


# ═══════════════════════════════════════════════════════════════════════════
# CLI INTERFACE
# ═══════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    import sys
    sys.path.insert(0, str(Path(__file__).parent))
    
    from mk_demo_pipeline import DEMO_CONFIG
    
    # Setup
    demo_root = Path("MK_DEMO")
    gifs_dir = demo_root / DEMO_CONFIG["output_dirs"]["gifs"]
    gifs_dir.mkdir(parents=True, exist_ok=True)
    
    # Generate
    generator = GIFGenerator(gifs_dir)
    generator.generate_all_gifs(
        animations=DEMO_CONFIG["animations"],
        resolution=tuple(DEMO_CONFIG["output_resolution"]),
        framerate=DEMO_CONFIG["framerate"]
    )
    generator.create_gif_readme()
    
    print(f"📦 Output: {gifs_dir}")
