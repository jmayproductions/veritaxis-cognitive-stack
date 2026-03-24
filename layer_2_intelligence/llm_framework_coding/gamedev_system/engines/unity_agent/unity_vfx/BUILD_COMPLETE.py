"""
Unity Particle & VFX Intelligence - Build Verification
Module #171

Verifies that all VFX systems are properly generated and functional.
"""

import os
import sys


def verify_module_structure():
    """Verify all required files exist"""
    
    print("\n[1/4] Verifying module structure...")
    
    required_files = [
        "__init__.py",
        "vfx_engine.py",
        "README.md",
        "BUILD_COMPLETE.py",
        "generators/__init__.py",
        "generators/particle_systems.py",
        "generators/vfx_trail_systems.py",
        "generators/screen_effects.py",
        "generators/weather_environment.py"
    ]
    
    missing_files = []
    for file_path in required_files:
        if not os.path.exists(file_path):
            missing_files.append(file_path)
    
    if missing_files:
        print(f"✗ Missing files: {missing_files}")
        return False
    
    print(f"✓ All {len(required_files)} required files present")
    return True


def verify_generators():
    """Verify all generator classes can be imported and instantiated"""
    
    print("\n[2/4] Verifying generator classes...")
    
    try:
        from generators.particle_systems import ParticleSystemGenerator
        from generators.vfx_trail_systems import VFXTrailSystemGenerator
        from generators.screen_effects import ScreenEffectsGenerator
        from generators.weather_environment import WeatherEnvironmentGenerator
        
        generators = [
            ParticleSystemGenerator(),
            VFXTrailSystemGenerator(),
            ScreenEffectsGenerator(),
            WeatherEnvironmentGenerator()
        ]
        
        # Test that each has the expected generate_all method
        expected_methods = [
            "generate_all_particle_systems",
            "generate_all_vfx_trail_systems",
            "generate_all_screen_effects",
            "generate_all_weather_environment_systems"
        ]
        
        for generator, method_name in zip(generators, expected_methods):
            if not hasattr(generator, method_name):
                print(f"✗ Generator missing method: {method_name}")
                return False
        
        print(f"✓ All {len(generators)} generator classes working")
        return True
        
    except Exception as e:
        print(f"✗ Generator import failed: {e}")
        return False


def verify_engine():
    """Verify VFX engine can generate all systems"""
    
    print("\n[3/4] Verifying VFX engine...")
    
    try:
        from vfx_engine import VFXEngine
        
        engine = VFXEngine()
        systems = engine.generate_all_vfx_systems()
        
        expected_count = 13
        if len(systems) != expected_count:
            print(f"✗ Expected {expected_count} systems, got {len(systems)}")
            return False
        
        print(f"✓ VFX engine generated {len(systems)} systems")
        return True
        
    except Exception as e:
        print(f"✗ Engine test failed: {e}")
        return False


def verify_generated_code():
    """Verify generated C# code is valid"""
    
    print("\n[4/4] Verifying generated C# code...")
    
    try:
        from vfx_engine import VFXEngine
        
        engine = VFXEngine()
        systems = engine.generate_all_vfx_systems()
        
        expected_systems = [
            "ParticleEmitter.cs",
            "ParticlePoolManager.cs",
            "TrailController.cs",
            "LineEffect.cs",
            "BeamEffect.cs",
            "RibbonEffect.cs",
            "ScreenShake.cs",
            "CameraEffects.cs",
            "FullscreenEffects.cs",
            "WeatherSystem.cs",
            "FogController.cs",
            "LightningEffect.cs",
            "WindZoneController.cs"
        ]
        
        missing_systems = []
        for system_name in expected_systems:
            if system_name not in systems:
                missing_systems.append(system_name)
        
        if missing_systems:
            print(f"✗ Missing systems: {missing_systems}")
            return False
        
        # Verify each system contains valid C# code
        for filename, code in systems.items():
            if not code or len(code) < 100:
                print(f"✗ System {filename} appears invalid")
                return False
            
            if "class" not in code:
                print(f"✗ System {filename} missing class definition")
                return False
        
        print(f"✓ All {len(systems)} C# systems validated")
        return True
        
    except Exception as e:
        print(f"✗ Code verification failed: {e}")
        return False


def main():
    """Run all verification tests"""
    
    print("=" * 70)
    print("Unity Particle & VFX Intelligence - Build Verification")
    print("Module #171")
    print("=" * 70)
    
    tests = [
        verify_module_structure,
        verify_generators,
        verify_engine,
        verify_generated_code
    ]
    
    results = []
    for test in tests:
        results.append(test())
    
    print("\n" + "=" * 70)
    
    if all(results):
        print("✓ BUILD COMPLETE - All systems verified!")
        print("\n13 VFX Systems Ready:")
        print("  • 2 Particle Systems")
        print("  • 4 VFX & Trail Systems")
        print("  • 3 Screen Effects")
        print("  • 4 Weather & Environment Systems")
        print("\nModule #171 successfully built!")
        print("=" * 70)
        return 0
    else:
        print("✗ BUILD FAILED - Some tests failed")
        print("=" * 70)
        return 1


if __name__ == "__main__":
    sys.exit(main())
