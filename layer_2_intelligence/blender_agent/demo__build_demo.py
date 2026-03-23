"""
Master Demo Build Script
========================

Single-command demo regeneration.
Run this to rebuild the entire MK_DEMO from scratch.

Usage:
    python build_demo.py [--clean] [--output DIR]

Author: MaySkull AI Systems
Date: January 5, 2026
"""

import sys
import shutil
from pathlib import Path
import argparse


def clean_output(demo_root: Path) -> None:
    """Remove existing demo output"""
    if demo_root.exists():
        print(f"🗑️  Cleaning existing output: {demo_root}")
        shutil.rmtree(demo_root)
        print("✅ Clean complete\n")
    else:
        print("ℹ️  No existing output to clean\n")


def build_demo(output_dir: str) -> int:
    """Build the demo"""
    print("=" * 80)
    print("🔨 BUILDING MK DEMO")
    print("=" * 80 + "\n")
    
    try:
        # Import and run pipeline
        from mk_demo_pipeline import MKDemoPipeline, DEMO_CONFIG
        
        pipeline = MKDemoPipeline(DEMO_CONFIG, output_base=output_dir)
        pipeline.execute(pose_library_path="mk_demo_poses.json")
        
        return 0
    
    except Exception as e:
        print(f"\n❌ BUILD FAILED: {e}")
        return 1


def main():
    parser = argparse.ArgumentParser(
        description="Build MK Demo - Complete regeneration"
    )
    parser.add_argument(
        "--clean",
        action="store_true",
        help="Clean existing output before building"
    )
    parser.add_argument(
        "--output",
        type=str,
        default=".",
        help="Output directory (default: current directory)"
    )
    
    args = parser.parse_args()
    
    # Change to script directory
    script_dir = Path(__file__).parent
    import os
    os.chdir(script_dir)
    
    output_path = Path(args.output)
    demo_root = output_path / "MK_DEMO"
    
    # Clean if requested
    if args.clean:
        clean_output(demo_root)
    
    # Build
    exit_code = build_demo(args.output)
    
    if exit_code == 0:
        print("\n" + "=" * 80)
        print("✅ BUILD SUCCESS")
        print("=" * 80)
        print(f"\n📦 Demo location: {demo_root.absolute()}")
        print("\n🎯 Next steps:")
        print("   1. Review README.md in demo folder")
        print("   2. Check metadata/ for ground truth")
        print("   3. Import sprites to GameMaker or Unity")
        print("\n" + "=" * 80 + "\n")
    
    return exit_code


if __name__ == "__main__":
    sys.exit(main())
