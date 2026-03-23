"""
Demo Verification Script
=========================

Verify the MK_DEMO output is complete and valid.

Usage:
    python verify_demo.py

Author: MaySkull AI Systems
Date: January 5, 2026
"""

import json
from pathlib import Path
from typing import Dict, List, Tuple


class DemoVerifier:
    """Verify MK_DEMO completeness and validity"""
    
    def __init__(self, demo_root: Path):
        self.demo_root = demo_root
        self.errors: List[str] = []
        self.warnings: List[str] = []
        self.checks_passed = 0
        self.checks_total = 0
    
    def check_directory_structure(self) -> bool:
        """Verify all required directories exist"""
        print("📁 Checking directory structure...")
        
        required_dirs = [
            "spritesheets",
            "gifs",
            "metadata",
            "gamemaker/sprite_import_ready",
            "unity/sprite_import_ready"
        ]
        
        all_exist = True
        for dir_name in required_dirs:
            dir_path = self.demo_root / dir_name
            self.checks_total += 1
            
            if dir_path.exists():
                self.checks_passed += 1
                print(f"   ✅ {dir_name}")
            else:
                all_exist = False
                self.errors.append(f"Missing directory: {dir_name}")
                print(f"   ❌ {dir_name}")
        
        return all_exist
    
    def check_metadata_files(self) -> bool:
        """Verify required metadata files exist"""
        print("\n📋 Checking metadata files...")
        
        required_files = [
            "metadata/ground_truth.json",
            "metadata/cameras.json",
            "metadata/poses.json"
        ]
        
        all_exist = True
        for file_path in required_files:
            full_path = self.demo_root / file_path
            self.checks_total += 1
            
            if full_path.exists():
                self.checks_passed += 1
                # Verify it's valid JSON
                try:
                    with open(full_path, 'r') as f:
                        json.load(f)
                    print(f"   ✅ {file_path}")
                except json.JSONDecodeError:
                    self.errors.append(f"Invalid JSON: {file_path}")
                    print(f"   ⚠️  {file_path} (invalid JSON)")
            else:
                all_exist = False
                self.errors.append(f"Missing file: {file_path}")
                print(f"   ❌ {file_path}")
        
        return all_exist
    
    def check_sprite_sheets(self) -> bool:
        """Verify sprite sheet metadata files"""
        print("\n🖼️  Checking sprite sheets...")
        
        spritesheets_dir = self.demo_root / "spritesheets"
        if not spritesheets_dir.exists():
            self.errors.append("Spritesheets directory missing")
            return False
        
        metadata_files = list(spritesheets_dir.glob("*_metadata.json"))
        self.checks_total += 1
        
        if len(metadata_files) > 0:
            self.checks_passed += 1
            print(f"   ✅ Found {len(metadata_files)} sprite sheet metadata files")
            
            # Verify they're valid JSON
            for meta_file in metadata_files:
                try:
                    with open(meta_file, 'r') as f:
                        data = json.load(f)
                    # Check required fields
                    if "animation" in data and "camera" in data and "frames" in data:
                        continue
                    else:
                        self.warnings.append(f"Incomplete metadata: {meta_file.name}")
                except json.JSONDecodeError:
                    self.errors.append(f"Invalid JSON: {meta_file.name}")
            
            return True
        else:
            self.errors.append("No sprite sheet metadata files found")
            print(f"   ❌ No metadata files found")
            return False
    
    def check_gif_specs(self) -> bool:
        """Verify GIF specifications"""
        print("\n🎞️  Checking GIF specifications...")
        
        gifs_dir = self.demo_root / "gifs"
        if not gifs_dir.exists():
            self.errors.append("GIFs directory missing")
            return False
        
        required_gifs = [
            "idle_animation.json",
            "walk_animation.json",
            "punch_animation.json",
            "kick_animation.json",
            "gif_generation_spec.json"
        ]
        
        all_exist = True
        for gif_file in required_gifs:
            full_path = gifs_dir / gif_file
            self.checks_total += 1
            
            if full_path.exists():
                self.checks_passed += 1
                try:
                    with open(full_path, 'r') as f:
                        json.load(f)
                    print(f"   ✅ {gif_file}")
                except json.JSONDecodeError:
                    self.errors.append(f"Invalid JSON: {gif_file}")
                    print(f"   ⚠️  {gif_file} (invalid JSON)")
            else:
                all_exist = False
                self.errors.append(f"Missing GIF spec: {gif_file}")
                print(f"   ❌ {gif_file}")
        
        return all_exist
    
    def check_engine_exports(self) -> bool:
        """Verify engine export structures"""
        print("\n🎮 Checking engine exports...")
        
        engine_readmes = [
            "gamemaker/sprite_import_ready/README.txt",
            "unity/sprite_import_ready/README.txt"
        ]
        
        all_exist = True
        for readme_path in engine_readmes:
            full_path = self.demo_root / readme_path
            self.checks_total += 1
            
            if full_path.exists():
                self.checks_passed += 1
                print(f"   ✅ {readme_path}")
            else:
                all_exist = False
                self.errors.append(f"Missing README: {readme_path}")
                print(f"   ❌ {readme_path}")
        
        return all_exist
    
    def check_main_readme(self) -> bool:
        """Verify main README exists"""
        print("\n📝 Checking main README...")
        
        readme_path = self.demo_root / "README.md"
        self.checks_total += 1
        
        if readme_path.exists():
            self.checks_passed += 1
            print(f"   ✅ README.md")
            return True
        else:
            self.errors.append("Missing README.md")
            print(f"   ❌ README.md")
            return False
    
    def verify_ground_truth_stats(self) -> None:
        """Verify ground truth statistics"""
        print("\n📊 Verifying ground truth statistics...")
        
        gt_path = self.demo_root / "metadata" / "ground_truth.json"
        if not gt_path.exists():
            return
        
        try:
            with open(gt_path, 'r') as f:
                gt = json.load(f)
            
            stats = gt.get("statistics", {})
            sequences = gt.get("sequences", [])
            
            print(f"   Sequences: {len(sequences)}")
            print(f"   Total frames: {stats.get('total_frames_generated', 0)}")
            print(f"   Sprite sheets: {stats.get('total_sprites', 0)}")
            
            camera_rigs = gt.get("camera_rigs", {})
            total_cameras = sum(camera_rigs.values())
            print(f"   Total cameras: {total_cameras}")
            
        except Exception as e:
            self.warnings.append(f"Could not verify ground truth stats: {e}")
    
    def print_summary(self) -> bool:
        """Print verification summary"""
        print("\n" + "=" * 80)
        print("🔍 VERIFICATION SUMMARY")
        print("=" * 80)
        
        print(f"\n✅ Checks passed: {self.checks_passed}/{self.checks_total}")
        
        if self.warnings:
            print(f"\n⚠️  Warnings: {len(self.warnings)}")
            for warning in self.warnings:
                print(f"   - {warning}")
        
        if self.errors:
            print(f"\n❌ Errors: {len(self.errors)}")
            for error in self.errors:
                print(f"   - {error}")
            print("\n" + "=" * 80)
            print("❌ VERIFICATION FAILED")
            print("=" * 80 + "\n")
            return False
        else:
            print("\n" + "=" * 80)
            print("✅ VERIFICATION PASSED")
            print("=" * 80)
            print("\n🎉 Demo is complete and valid!")
            print("✅ All required files present")
            print("✅ All JSON files valid")
            print("✅ Directory structure correct")
            print("✅ Engine exports ready")
            print("\n📦 Demo location:", self.demo_root.absolute())
            print("\n" + "=" * 80 + "\n")
            return True
    
    def verify(self) -> bool:
        """Run all verification checks"""
        print("\n" + "=" * 80)
        print("🔍 MK_DEMO VERIFICATION")
        print("=" * 80 + "\n")
        
        self.check_directory_structure()
        self.check_metadata_files()
        self.check_sprite_sheets()
        self.check_gif_specs()
        self.check_engine_exports()
        self.check_main_readme()
        self.verify_ground_truth_stats()
        
        return self.print_summary()


# ═══════════════════════════════════════════════════════════════════════════
# CLI INTERFACE
# ═══════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    demo_root = Path("MK_DEMO")
    
    if not demo_root.exists():
        print(f"❌ Demo directory not found: {demo_root.absolute()}")
        print("   Run 'python build_demo.py' first")
        exit(1)
    
    verifier = DemoVerifier(demo_root)
    success = verifier.verify()
    
    exit(0 if success else 1)
