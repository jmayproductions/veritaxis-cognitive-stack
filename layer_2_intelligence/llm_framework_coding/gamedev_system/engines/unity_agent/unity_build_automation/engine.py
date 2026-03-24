"""
Unity Build Automation Engine
Module #195

Orchestrates build automation generation across all systems.
"""

from pathlib import Path
from typing import Dict
import sys

from unity_build_automation.generators.build_pipeline import BuildPipelineGenerator
from unity_build_automation.generators.cicd import CICDGenerator
from unity_build_automation.generators.asset_bundler import AssetBundlerGenerator
from unity_build_automation.generators.deployment import DeploymentGenerator


class BuildAutomationEngine:
    """Main engine for generating build automation systems"""
    
    def __init__(self, output_dir: str = "Generated_Build_Automation"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.generated_files: Dict[str, Path] = {}
        
    def generate_all(self) -> Dict[str, Path]:
        """Generate all build automation systems"""
        print("=" * 80)
        print("Unity Build Automation - Module #195")
        print("=" * 80)
        print()
        
        generators = [
            ("Build Pipeline", BuildPipelineGenerator),
            ("CI/CD Integration", CICDGenerator),
            ("Asset Bundler", AssetBundlerGenerator),
            ("Deployment", DeploymentGenerator)
        ]
        
        for name, generator_class in generators:
            print(f"Generating {name}...")
            generator = generator_class(self.output_dir)
            files = generator.generate_all()
            self.generated_files.update(files)
            print(f"  ✓ Generated {len(files)} systems")
        
        print()
        print(f"Total systems generated: {len(self.generated_files)}")
        print(f"Output directory: {self.output_dir.absolute()}")
        
        return self.generated_files


def main():
    """CLI entry point"""
    output_dir = sys.argv[1] if len(sys.argv) > 1 else "Generated_Build_Automation"
    
    engine = BuildAutomationEngine(output_dir)
    files = engine.generate_all()
    
    print()
    print("Generated files:")
    for name, path in files.items():
        print(f"  - {name}: {path}")


if __name__ == "__main__":
    main()
