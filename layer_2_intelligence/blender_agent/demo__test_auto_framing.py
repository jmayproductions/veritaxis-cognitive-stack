"""
Auto-Framing Test & Examples
============================

Demonstrates automatic actor framing calculations.

Usage:
    python test_auto_framing.py

Author: MaySkull AI Systems
Date: January 4, 2026
"""

import sys
from pathlib import Path

# Add parent to path
sys.path.insert(0, str(Path(__file__).parent.parent))

# Import directly to avoid bpy dependency
import importlib.util
spec = importlib.util.spec_from_file_location(
    "camera_rig_builder",
    Path(__file__).parent.parent / "modules" / "camera_rig_builder.py"
)
camera_rig_builder = importlib.util.module_from_spec(spec)
spec.loader.exec_module(camera_rig_builder)

auto_frame_actor = camera_rig_builder.auto_frame_actor
calculate_actor_pixel_height = camera_rig_builder.calculate_actor_pixel_height
calculate_ortho_scale_from_ppu = camera_rig_builder.calculate_ortho_scale_from_ppu
calculate_ppu_from_ortho_scale = camera_rig_builder.calculate_ppu_from_ortho_scale


def print_framing_result(name: str, result: dict):
    """Pretty print framing results"""
    print(f"\n{'=' * 60}")
    print(f"  {name}")
    print('=' * 60)
    print(f"  Ortho Scale:      {result['ortho_scale']:.6f}")
    print(f"  PPU:              {result['PPU']} pixels/unit")
    print(f"  Camera Distance:  {result['distance']:.2f} units")
    print(f"  Clip Start:       {result['clip_start']}")
    print(f"  Clip End:         {result['clip_end']}")
    print(f"\n  Framed Dimensions (with margin):")
    print(f"    Width:  {result['bbox_with_margin']['width']:.4f} units")
    print(f"    Height: {result['bbox_with_margin']['height']:.4f} units")
    print(f"    Depth:  {result['bbox_with_margin']['depth']:.4f} units")


def test_standard_humanoid():
    """Test with standard 1.8m humanoid"""
    print("\n" + "🧍 STANDARD HUMANOID (1.8m tall)")
    
    # Typical humanoid proportions
    bbox = {
        "width": 0.6,   # Shoulder width
        "height": 1.8,  # Full height
        "depth": 0.4    # Front-to-back
    }
    
    # Test different margins
    margins = [0.15, 0.20, 0.25, 0.30]
    
    for margin in margins:
        result = auto_frame_actor(
            bbox["width"],
            bbox["height"],
            bbox["depth"],
            margin=margin
        )
        
        # Calculate sprite height
        sprite_height = calculate_actor_pixel_height(bbox["height"], result["PPU"])
        
        print(f"\n  Margin {int(margin*100)}%: PPU={result['PPU']}, "
              f"Ortho={result['ortho_scale']:.4f}, "
              f"Sprite Height={sprite_height}px")


def test_character_sizes():
    """Test different character sizes"""
    print("\n\n" + "👥 DIFFERENT CHARACTER SIZES (20% margin)")
    
    characters = [
        ("Small (1.5m)", 0.5, 1.5, 0.35),
        ("Standard (1.8m)", 0.6, 1.8, 0.4),
        ("Large (2.0m)", 0.7, 2.0, 0.45),
        ("Boss (2.5m)", 0.9, 2.5, 0.6),
    ]
    
    for name, width, height, depth in characters:
        result = auto_frame_actor(width, height, depth, margin=0.20)
        sprite_height = calculate_actor_pixel_height(height, result["PPU"])
        
        print(f"\n  {name}:")
        print(f"    PPU: {result['PPU']}, "
              f"Ortho: {result['ortho_scale']:.4f}, "
              f"Sprite: {sprite_height}px tall")


def test_ppu_presets():
    """Test standard PPU presets"""
    print("\n\n" + "🎯 STANDARD PPU PRESETS")
    
    presets = [
        (512, "Very Tight (High Detail)"),
        (256, "Standard (Clean Math)"),
        (192, "Classic Fighter (MK-style)"),
        (128, "Wide View (RTS-style)"),
        (64, "Very Wide (Cinematic)"),
    ]
    
    render_width = 256
    pixel_scale = 2
    actor_height = 1.8
    
    print(f"\n  Render: {render_width}×{render_width}, Scale: {pixel_scale}×")
    print(f"  Actor Height: {actor_height} units\n")
    
    for ppu, description in presets:
        ortho_scale = calculate_ortho_scale_from_ppu(ppu, render_width, pixel_scale)
        sprite_height = calculate_actor_pixel_height(actor_height, ppu)
        
        print(f"  PPU {ppu:3d} → Ortho {ortho_scale:6.4f} → "
              f"Sprite {sprite_height:3d}px  ({description})")


def test_ortho_to_ppu_conversion():
    """Test bidirectional conversion"""
    print("\n\n" + "🔄 ORTHO ↔ PPU CONVERSION")
    
    ortho_scales = [1.0, 2.0, 2.6667, 4.0, 8.0]
    
    print(f"\n  Render: 256×256, Scale: 2×\n")
    
    for ortho_scale in ortho_scales:
        ppu = calculate_ppu_from_ortho_scale(ortho_scale, 256, 2)
        back_to_ortho = calculate_ortho_scale_from_ppu(ppu, 256, 2)
        
        print(f"  Ortho {ortho_scale:6.4f} → PPU {ppu:3d} → "
              f"Ortho {back_to_ortho:6.4f} ✅")


def test_detailed_example():
    """Detailed example with full calculation"""
    print("\n\n" + "📊 DETAILED EXAMPLE: MK-Style Fighter")
    
    bbox = {
        "width": 0.6,
        "height": 1.8,
        "depth": 0.4
    }
    
    result = auto_frame_actor(
        bbox["width"],
        bbox["height"],
        bbox["depth"],
        render_width=256,
        pixel_scale=2,
        margin=0.20
    )
    
    print_framing_result("MK-Style Fighter (20% margin)", result)
    
    # Additional calculations
    sprite_height = calculate_actor_pixel_height(bbox["height"], result["PPU"])
    sprite_width = calculate_actor_pixel_height(bbox["width"], result["PPU"])
    
    print(f"\n  Expected Sprite Dimensions:")
    print(f"    Actor Height: {sprite_height} pixels")
    print(f"    Actor Width:  {sprite_width} pixels")
    print(f"    Frame Size:   512×512 pixels (with upscale)")
    
    print(f"\n  Framing Analysis:")
    headroom = 512 - sprite_height
    print(f"    Vertical headroom: {headroom} pixels")
    print(f"    Headroom percentage: {(headroom/512)*100:.1f}%")
    
    print(f"\n  ✅ This is classic Mortal Kombat framing!")


def main():
    """Run all tests"""
    print("\n" + "=" * 60)
    print("  AUTO-FRAMING TEST SUITE")
    print("=" * 60)
    
    test_standard_humanoid()
    test_character_sizes()
    test_ppu_presets()
    test_ortho_to_ppu_conversion()
    test_detailed_example()
    
    print("\n" + "=" * 60)
    print("  ✅ ALL TESTS COMPLETE")
    print("=" * 60)
    print("\n  Key Takeaway:")
    print("    PPU = 192 (ortho_scale ≈ 2.667) is the MK-style sweet spot")
    print("    PPU = 256 (ortho_scale = 2.0) is the cleanest math")
    print("\n" + "=" * 60 + "\n")


if __name__ == "__main__":
    main()
