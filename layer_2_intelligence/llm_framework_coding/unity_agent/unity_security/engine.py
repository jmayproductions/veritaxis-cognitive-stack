"""Unity Security Engine - Module #196"""
from pathlib import Path
from typing import Dict
from unity_security.generators.security_manager import SecurityManagerGenerator
from unity_security.generators.anti_cheat import AntiCheatGenerator
from unity_security.generators.encryption import EncryptionGenerator
from unity_security.generators.validation import ValidationGenerator

class SecurityEngine:
    def __init__(self, output_dir: str = "Generated_Security"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.generated_files: Dict[str, Path] = {}
    
    def generate_all(self) -> Dict[str, Path]:
        print("=" * 80)
        print("Unity Security - Module #196")
        print("=" * 80)
        
        for name, gen_class in [
            ("Security Management", SecurityManagerGenerator),
            ("Anti-Cheat", AntiCheatGenerator),
            ("Encryption", EncryptionGenerator),
            ("Validation", ValidationGenerator)
        ]:
            print(f"Generating {name}...")
            files = gen_class(self.output_dir).generate_all()
            self.generated_files.update(files)
            print(f"  ✓ Generated {len(files)} systems")
        
        print(f"\nTotal: {len(self.generated_files)} systems")
        return self.generated_files

if __name__ == "__main__":
    SecurityEngine().generate_all()
