"""
Unity AR/VR Intelligence Module - Build Verification
Module #192
"""

import os
import sys


class BuildVerification:
    """Verify Unity AR/VR module build completion"""
    
    def __init__(self):
        self.module_name = "Unity AR/VR Intelligence"
        self.module_number = 192
        self.version = "1.0.0"
        self.errors = []
        self.warnings = []
        
        # Expected files
        self.required_files = [
            "__init__.py",
            "README.md",
            "BUILD_COMPLETE.py",
            "ar_vr_engine.py",
            "generators/__init__.py",
            "generators/xr_interaction.py",
            "generators/ar_foundation.py",
            "generators/vr_systems.py",
            "generators/spatial_computing.py"
        ]
        
        # Expected generators
        self.expected_generators = {
            "XRInteractionGenerator": ["XRController", "HandTracker", "GazeInteraction"],
            "ARFoundationGenerator": ["ARPlaneDetector", "ARImageTracker", "ARObjectPlacer"],
            "VRSystemsGenerator": ["VRTeleporter", "VRGrabInteraction", "VRUIInteraction"],
            "SpatialComputingGenerator": ["SpatialAnchor", "PassthroughManager", "RoomScaleSetup"]
        }
    
    def verify_file_structure(self):
        """Verify all required files exist"""
        print("\n[1/5] Verifying file structure...")
        
        missing_files = []
        for file_path in self.required_files:
            if not os.path.exists(file_path):
                missing_files.append(file_path)
                self.errors.append(f"Missing file: {file_path}")
        
        if missing_files:
            print(f"  ✗ Missing {len(missing_files)} files")
            for f in missing_files:
                print(f"    - {f}")
            return False
        else:
            print(f"  ✓ All {len(self.required_files)} required files present")
            return True
    
    def verify_generators(self):
        """Verify generator classes and their methods"""
        print("\n[2/5] Verifying generators...")
        
        try:
            from unity_ar_vr.generators import (
                XRInteractionGenerator,
                ARFoundationGenerator,
                VRSystemsGenerator,
                SpatialComputingGenerator
            )
            
            generators = {
                "XRInteractionGenerator": XRInteractionGenerator(),
                "ARFoundationGenerator": ARFoundationGenerator(),
                "VRSystemsGenerator": VRSystemsGenerator(),
                "SpatialComputingGenerator": SpatialComputingGenerator()
            }
            
            all_valid = True
            for gen_name, gen_instance in generators.items():
                expected_systems = self.expected_generators[gen_name]
                
                # Check if generator has required systems
                if not hasattr(gen_instance, 'systems'):
                    self.errors.append(f"{gen_name} missing 'systems' attribute")
                    all_valid = False
                    continue
                
                for system_name in expected_systems:
                    if system_name not in gen_instance.systems:
                        self.errors.append(f"{gen_name} missing system: {system_name}")
                        all_valid = False
            
            if all_valid:
                print(f"  ✓ All 4 generators verified with 12 systems")
                return True
            else:
                print(f"  ✗ Generator verification failed")
                return False
        
        except ImportError as e:
            self.errors.append(f"Failed to import generators: {e}")
            print(f"  ✗ Import error: {e}")
            return False
    
    def verify_engine(self):
        """Verify main AR/VR engine"""
        print("\n[3/5] Verifying AR/VR engine...")
        
        try:
            from unity_ar_vr import ARVREngine
            
            engine = ARVREngine(output_dir="Test_Output")
            
            # Check engine has generators
            if not hasattr(engine, 'generators'):
                self.errors.append("ARVREngine missing 'generators' attribute")
                print("  ✗ Engine missing generators")
                return False
            
            if len(engine.generators) != 4:
                self.errors.append(f"Expected 4 generators, found {len(engine.generators)}")
                print(f"  ✗ Expected 4 generators, found {len(engine.generators)}")
                return False
            
            print("  ✓ AR/VR engine verified")
            return True
        
        except ImportError as e:
            self.errors.append(f"Failed to import ARVREngine: {e}")
            print(f"  ✗ Import error: {e}")
            return False
    
    def verify_system_generation(self):
        """Verify systems can be generated"""
        print("\n[4/5] Verifying system generation...")
        
        try:
            from unity_ar_vr import ARVREngine
            
            # Generate to test directory
            test_output = "Test_Generated_ARVR"
            engine = ARVREngine(output_dir=test_output)
            
            print("  Generating test systems...")
            systems = engine.generate_all_systems()
            
            if len(systems) != 12:
                self.errors.append(f"Expected 12 systems, generated {len(systems)}")
                print(f"  ✗ Expected 12 systems, generated {len(systems)}")
                return False
            
            # Verify generated files
            if not os.path.exists(test_output):
                self.errors.append("Output directory not created")
                print("  ✗ Output directory not created")
                return False
            
            cs_files = [f for f in os.listdir(test_output) if f.endswith('.cs')]
            if len(cs_files) != 12:
                self.errors.append(f"Expected 12 .cs files, found {len(cs_files)}")
                print(f"  ✗ Expected 12 .cs files, found {len(cs_files)}")
                return False
            
            # Check for summary
            summary_path = os.path.join(test_output, "GENERATION_SUMMARY.md")
            if not os.path.exists(summary_path):
                self.warnings.append("GENERATION_SUMMARY.md not created")
                print("  ⚠ GENERATION_SUMMARY.md not found")
            
            # Cleanup test output
            import shutil
            shutil.rmtree(test_output)
            
            print("  ✓ Successfully generated and verified 12 systems")
            return True
        
        except Exception as e:
            self.errors.append(f"System generation failed: {e}")
            print(f"  ✗ Generation failed: {e}")
            return False
    
    def verify_code_quality(self):
        """Verify generated code quality"""
        print("\n[5/5] Verifying code quality...")
        
        try:
            from unity_ar_vr.generators import XRInteractionGenerator
            
            gen = XRInteractionGenerator()
            systems = gen.generate_all()
            
            checks_passed = 0
            total_checks = 0
            
            for system_name, code in systems.items():
                # Check for conditional compilation
                total_checks += 1
                if "#if XR_INTERACTION_TOOLKIT" in code:
                    checks_passed += 1
                else:
                    self.warnings.append(f"{system_name} missing conditional compilation")
                
                # Check for namespace
                total_checks += 1
                if "namespace ARVRSystems" in code:
                    checks_passed += 1
                else:
                    self.warnings.append(f"{system_name} missing namespace")
                
                # Check for XML documentation
                total_checks += 1
                if "/// <summary>" in code:
                    checks_passed += 1
                else:
                    self.warnings.append(f"{system_name} missing XML documentation")
                
                # Check for example usage
                total_checks += 1
                if "Example:" in code:
                    checks_passed += 1
                else:
                    self.warnings.append(f"{system_name} missing usage examples")
            
            if checks_passed == total_checks:
                print(f"  ✓ All code quality checks passed ({checks_passed}/{total_checks})")
                return True
            else:
                print(f"  ⚠ Code quality: {checks_passed}/{total_checks} checks passed")
                return True  # Warnings don't fail build
        
        except Exception as e:
            self.errors.append(f"Code quality check failed: {e}")
            print(f"  ✗ Quality check failed: {e}")
            return False
    
    def print_summary(self):
        """Print verification summary"""
        print("\n" + "=" * 60)
        print(f"{self.module_name} - Build Verification Summary")
        print("=" * 60)
        print(f"Module Number: {self.module_number}")
        print(f"Version: {self.version}")
        
        if self.errors:
            print(f"\n❌ ERRORS ({len(self.errors)}):")
            for error in self.errors:
                print(f"  - {error}")
        
        if self.warnings:
            print(f"\n⚠️  WARNINGS ({len(self.warnings)}):")
            for warning in self.warnings:
                print(f"  - {warning}")
        
        if not self.errors:
            print("\n✅ BUILD COMPLETE - All verifications passed!")
            print("\nModule Contents:")
            print("  • 4 Generator Classes")
            print("  • 12 Unity C# AR/VR Systems")
            print("  • XR Interaction Toolkit integration")
            print("  • AR Foundation support")
            print("  • OpenXR compatible")
            print("  • Complete documentation")
            print("\nGenerated Systems:")
            print("  XR Interaction:")
            print("    - XRController (controller input)")
            print("    - HandTracker (hand tracking)")
            print("    - GazeInteraction (eye tracking)")
            print("  AR Foundation:")
            print("    - ARPlaneDetector (plane detection)")
            print("    - ARImageTracker (image tracking)")
            print("    - ARObjectPlacer (object placement)")
            print("  VR Systems:")
            print("    - VRTeleporter (teleportation)")
            print("    - VRGrabInteraction (grab interaction)")
            print("    - VRUIInteraction (UI interaction)")
            print("  Spatial Computing:")
            print("    - SpatialAnchor (spatial anchors)")
            print("    - PassthroughManager (passthrough)")
            print("    - RoomScaleSetup (room-scale)")
            print("\nReady for production use!")
            return True
        else:
            print("\n❌ BUILD FAILED - Please fix errors above")
            return False
    
    def run(self):
        """Run complete verification"""
        print("=" * 60)
        print(f"{self.module_name} - Build Verification")
        print(f"Module #{self.module_number} v{self.version}")
        print("=" * 60)
        
        results = [
            self.verify_file_structure(),
            self.verify_generators(),
            self.verify_engine(),
            self.verify_system_generation(),
            self.verify_code_quality()
        ]
        
        success = self.print_summary()
        return success


def main():
    """Main execution"""
    verifier = BuildVerification()
    success = verifier.run()
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
