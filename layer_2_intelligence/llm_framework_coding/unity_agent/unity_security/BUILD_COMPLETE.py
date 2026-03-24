"""Unity Security - Build Verification - Module #196"""
import sys
from pathlib import Path

class BuildVerifier:
    def __init__(self):
        self.module_path = Path(__file__).parent
        self.output_dir = self.module_path / "Generated_Security"
    
    def verify_all(self) -> bool:
        print("=" * 80)
        print("Unity Security - Build Verification")
        print("Module #196")
        print("=" * 80)
        
        checks = [
            ("Module Structure", self.check_structure),
            ("Generator Files", self.check_generators),
            ("Generated Output", self.check_output),
        ]
        
        for name, func in checks:
            print(f"{name}...", end=" ")
            if func():
                print("✓ PASS")
            else:
                print("✗ FAIL")
                return False
        
        print("\n✅ Module #196 - Unity Security - COMPLETE")
        print("Systems: 12 (SecurityManager, InputValidator, SaveEncryption, +9)")
        return True
    
    def check_structure(self) -> bool:
        required = ["__init__.py", "engine.py", "README.md", "generators/__init__.py"]
        return all((self.module_path / f).exists() for f in required)
    
    def check_generators(self) -> bool:
        gens = ["security_manager.py", "anti_cheat.py", "encryption.py", "validation.py"]
        return all((self.module_path / "generators" / g).exists() for g in gens)
    
    def check_output(self) -> bool:
        from unity_security.engine import SecurityEngine
        engine = SecurityEngine(str(self.output_dir))
        files = engine.generate_all()
        return len(files) >= 12

if __name__ == "__main__":
    sys.exit(0 if BuildVerifier().verify_all() else 1)
