"""
Unreal Character Movement Module Generator
Module #225 - 14 Systems

This module is part of the Unreal Agent System.
Run BUILD_COMPLETE.py to generate all systems.
"""

import os
from pathlib import Path

class UnrealCharacterMovementGenerator:
    def __init__(self):
        self.module_name = "UnrealCharacterMovement"
        self.output_dir = Path("Generated_UnrealCharacterMovement_Plugin")
        self.systems = []
        
    def generate_all(self):
        """Generate all systems for this module"""
        print(f"Generating {self.module_name} Module...")
        print(f"Target: Unreal Engine 5.3+")
        print(f"Systems to generate: 14")
        print(f"="*60)
        
        # Create directory structure
        self.create_directory_structure()
        
        # Generate plugin descriptor
        self.generate_plugin_descriptor()
        
        # Generate build file
        self.generate_build_file()
        
        # TODO: Implement system generators here
        # self.generate_system_1()
        # self.generate_system_2()
        # ... etc
        
        print(f"\nGeneration Complete!")
        print(f"Output: {self.output_dir}")
        
    def create_directory_structure(self):
        """Create plugin directory structure"""
        dirs = [
            self.output_dir,
            self.output_dir / "Source" / self.module_name,
            self.output_dir / "Source" / self.module_name / "Public",
            self.output_dir / "Source" / self.module_name / "Private",
            self.output_dir / "Content",
        ]
        for dir_path in dirs:
            dir_path.mkdir(parents=True, exist_ok=True)
            
    def generate_plugin_descriptor(self):
        """Generate .uplugin file"""
        content = f'''{
    "FileVersion": 3,
    "Version": 1,
    "VersionName": "1.0.0",
    "FriendlyName": "Unreal Character Movement",
    "Description": "Unreal Character Movement systems for Unreal Engine 5",
    "Category": "Game Systems",
    "CreatedBy": "Unreal Agent System",
    "CreatedByURL": "",
    "Modules": [
        {
            "Name": "{self.module_name}",
            "Type": "Runtime",
            "LoadingPhase": "Default"
        }
    ]
}'''
        
        file_path = self.output_dir / f"{self.module_name}.uplugin"
        file_path.write_text(content)
        print(f"Generated: {file_path.name}")
        
    def generate_build_file(self):
        """Generate .Build.cs file"""
        content = f'''using UnrealBuildTool;

public class {self.module_name} : ModuleRules
{
    public {self.module_name}(ReadOnlyTargetRules Target) : base(Target)
    {
        PCHUsage = ModuleRules.PCHUsageMode.UseExplicitOrSharedPCHs;
        
        PublicDependencyModuleNames.AddRange(
            new string[]
            {
                "Core",
                "CoreUObject",
                "Engine",
            }
        );
    }
}'''
        
        file_path = self.output_dir / "Source" / self.module_name / f"{self.module_name}.Build.cs"
        file_path.write_text(content)
        print(f"Generated: {file_path.name}")

if __name__ == "__main__":
    generator = UnrealCharacterMovementGenerator()
    generator.generate_all()
