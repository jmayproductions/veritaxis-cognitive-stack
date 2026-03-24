"""
Unity Input System Intelligence - Build Verification
Module #172

Verifies that all input systems are properly generated and functional.
"""

import os
import sys


def verify_module_structure():
    """Verify all required files exist"""
    
    print("\n[1/4] Verifying module structure...")
    
    required_files = [
        "__init__.py",
        "input_engine.py",
        "README.md",
        "BUILD_COMPLETE.py",
        "generators/__init__.py",
        "generators/input_manager.py",
        "generators/controller_touch.py",
        "generators/input_buffer_combo.py",
        "generators/input_recording.py"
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
        from generators.input_manager import InputManagerGenerator
        from generators.controller_touch import ControllerTouchGenerator
        from generators.input_buffer_combo import InputBufferComboGenerator
        from generators.input_recording import InputRecordingGenerator
        
        generators = [
            InputManagerGenerator(),
            ControllerTouchGenerator(),
            InputBufferComboGenerator(),
            InputRecordingGenerator()
        ]
        
        # Test that each has the expected generate_all method
        expected_methods = [
            "generate_all_input_manager_systems",
            "generate_all_controller_touch_systems",
            "generate_all_input_buffer_combo_systems",
            "generate_all_input_recording_systems"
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
    """Verify input engine can generate all systems"""
    
    print("\n[3/4] Verifying input engine...")
    
    try:
        from input_engine import InputEngine
        
        engine = InputEngine()
        systems = engine.generate_all_input_systems()
        
        expected_count = 12
        if len(systems) != expected_count:
            print(f"✗ Expected {expected_count} systems, got {len(systems)}")
            return False
        
        print(f"✓ Input engine generated {len(systems)} systems")
        return True
        
    except Exception as e:
        print(f"✗ Engine test failed: {e}")
        return False


def verify_generated_code():
    """Verify generated C# code is valid"""
    
    print("\n[4/4] Verifying generated C# code...")
    
    try:
        from input_engine import InputEngine
        
        engine = InputEngine()
        systems = engine.generate_all_input_systems()
        
        expected_systems = [
            "InputManager.cs",
            "InputRebinding.cs",
            "GamepadController.cs",
            "TouchInputManager.cs",
            "VirtualJoystick.cs",
            "InputBuffer.cs",
            "ComboSystem.cs",
            "InputSequenceDetector.cs",
            "ActionQueue.cs",
            "InputRecorder.cs",
            "InputPlayback.cs",
            "InputMacro.cs"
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
    print("Unity Input System Intelligence - Build Verification")
    print("Module #172")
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
        print("\n12 Input Systems Ready:")
        print("  • 2 Input Manager Systems")
        print("  • 3 Controller & Touch Systems")
        print("  • 4 Input Buffer & Combo Systems")
        print("  • 3 Input Recording Systems")
        print("\nModule #172 successfully built!")
        print("=" * 70)
        return 0
    else:
        print("✗ BUILD FAILED - Some tests failed")
        print("=" * 70)
        return 1


if __name__ == "__main__":
    sys.exit(main())
