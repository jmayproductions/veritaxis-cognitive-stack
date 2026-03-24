"""
Unity Save System Intelligence - Build Verification
Module #173

Verifies all save system components are correctly generated.
"""

import os
import sys


def verify_module_structure():
    """Verify all required files exist"""
    required_files = [
        "__init__.py",
        "save_engine.py",
        "README.md",
        "BUILD_COMPLETE.py",
        "generators/__init__.py",
        "generators/save_manager.py",
        "generators/serialization_systems.py",
        "generators/cloud_save_systems.py",
        "generators/auto_save_backup.py"
    ]
    
    print("Verifying module structure...")
    missing_files = []
    
    for file_path in required_files:
        if not os.path.exists(file_path):
            missing_files.append(file_path)
    
    if missing_files:
        print(f"✗ Missing files: {missing_files}")
        return False
    
    print("✓ All module files present")
    return True


def verify_generators():
    """Verify all generators can be imported and instantiated"""
    print("\nVerifying generators...")
    
    try:
        from generators.save_manager import SaveManagerGenerator
        from generators.serialization_systems import SerializationGenerator
        from generators.cloud_save_systems import CloudSaveGenerator
        from generators.auto_save_backup import AutoSaveBackupGenerator
        
        # Create instances
        save_manager_gen = SaveManagerGenerator()
        serialization_gen = SerializationGenerator()
        cloud_save_gen = CloudSaveGenerator()
        auto_save_backup_gen = AutoSaveBackupGenerator()
        
        # Verify methods exist
        expected_methods = [
            'generate_all_save_manager_systems',
            'generate_all_serialization_systems',
            'generate_all_cloud_save_systems',
            'generate_all_auto_save_backup_systems'
        ]
        
        generators = [save_manager_gen, serialization_gen, cloud_save_gen, auto_save_backup_gen]
        methods = [expected_methods[0], expected_methods[1], expected_methods[2], expected_methods[3]]
        
        for gen, method_name in zip(generators, methods):
            if not hasattr(gen, method_name):
                print(f"✗ Generator missing method: {method_name}")
                return False
        
        print("✓ All generators working")
        return True
        
    except Exception as e:
        print(f"✗ Generator verification failed: {e}")
        return False


def verify_engine():
    """Verify main engine works"""
    print("\nVerifying save engine...")
    
    try:
        from save_engine import SaveEngine
        
        engine = SaveEngine()
        systems = engine.generate_all_save_systems()
        
        expected_count = 11
        if len(systems) != expected_count:
            print(f"✗ Expected {expected_count} systems, got {len(systems)}")
            return False
        
        print(f"✓ Engine generates {len(systems)} systems")
        return True
        
    except Exception as e:
        print(f"✗ Engine verification failed: {e}")
        return False


def verify_generated_code():
    """Verify generated code is valid"""
    print("\nVerifying generated code...")
    
    try:
        from save_engine import SaveEngine
        
        engine = SaveEngine()
        systems = engine.generate_all_save_systems()
        
        expected_systems = [
            "SaveManager.cs",
            "SaveSlotManager.cs",
            "BinarySerializer.cs",
            "JSONSerializer.cs",
            "ObjectSerializer.cs",
            "CloudSaveManager.cs",
            "SyncManager.cs",
            "ConflictResolver.cs",
            "AutoSaveManager.cs",
            "BackupManager.cs",
            "SaveStateTracker.cs"
        ]
        
        for system_name in expected_systems:
            if system_name not in systems:
                print(f"✗ Missing system: {system_name}")
                return False
            
            code = systems[system_name]
            
            # Basic validation
            if len(code) < 100:
                print(f"✗ System {system_name} code too short")
                return False
            
            if "class" not in code:
                print(f"✗ System {system_name} missing class definition")
                return False
        
        print("✓ All generated code valid")
        return True
        
    except Exception as e:
        print(f"✗ Code verification failed: {e}")
        return False


def main():
    """Run all verification tests"""
    print("=" * 80)
    print("Unity Save System Intelligence - Build Verification")
    print("Module #173")
    print("=" * 80)
    print()
    
    tests = [
        verify_module_structure,
        verify_generators,
        verify_engine,
        verify_generated_code
    ]
    
    results = []
    for test in tests:
        results.append(test())
    
    print("\n" + "=" * 80)
    
    if all(results):
        print("✓ BUILD COMPLETE - All systems verified!")
        print()
        print("11 Save Systems Ready:")
        print("  - 2 Save Manager systems")
        print("  - 3 Serialization systems")
        print("  - 3 Cloud Save systems")
        print("  - 3 Auto-Save & Backup systems")
        print()
        print("Module #173 successfully built!")
        print("=" * 80)
        return 0
    else:
        print("✗ BUILD FAILED - Some verifications failed")
        print("=" * 80)
        return 1


if __name__ == "__main__":
    sys.exit(main())
