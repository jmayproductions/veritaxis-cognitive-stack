"""
BUILD_COMPLETE.py - Unity Dialogue System Intelligence Verification Script
Module #175 - Build Completion Verification

This script verifies that all systems have been successfully generated.
"""

import os
import sys

def verify_file_exists(filepath):
    """Check if a file exists and return its line count"""
    if not os.path.exists(filepath):
        return False, 0
    
    with open(filepath, 'r', encoding='utf-8') as f:
        lines = len(f.readlines())
    return True, lines

def main():
    print("=" * 70)
    print("Unity Dialogue System Intelligence - Module #175")
    print("Build Verification Script")
    print("=" * 70)
    print()
    
    # Define expected files
    module_files = {
        "dialogue_engine.py": 50,
        "__init__.py": 10,
        "README.md": 500,
        "BUILD_COMPLETE.py": 100,
    }
    
    generator_files = {
        "generators/__init__.py": 10,
        "generators/dialogue_core.py": 500,
        "generators/dialogue_ui.py": 500,
        "generators/dialogue_branching.py": 500,
        "generators/dialogue_audio_localization.py": 500,
    }
    
    # Verify module files
    print("Verifying Module Files:")
    print("-" * 70)
    
    module_status = True
    for filename, min_lines in module_files.items():
        exists, lines = verify_file_exists(filename)
        status = "✓" if exists and lines >= min_lines else "✗"
        
        if exists:
            print(f"  {status} {filename:<30} ({lines:>4} lines)")
        else:
            print(f"  {status} {filename:<30} (MISSING)")
            module_status = False
    
    print()
    
    # Verify generator files
    print("Verifying Generator Files:")
    print("-" * 70)
    
    generator_status = True
    for filename, min_lines in generator_files.items():
        exists, lines = verify_file_exists(filename)
        status = "✓" if exists and lines >= min_lines else "✗"
        
        if exists:
            print(f"  {status} {filename:<30} ({lines:>4} lines)")
        else:
            print(f"  {status} {filename:<30} (MISSING)")
            generator_status = False
    
    print()
    
    # Test generation
    print("Testing Dialogue System Generation:")
    print("-" * 70)
    
    generation_status = True
    try:
        from dialogue_engine import DialogueEngine
        
        engine = DialogueEngine()
        systems = engine.generate_all_dialogue_systems()
        
        expected_systems = [
            "DialogueData.cs",
            "ConversationManager.cs",
            "DialogueDisplay.cs",
            "DialogueNPC.cs",
            "SubtitleController.cs",
            "ConditionEvaluator.cs",
            "DialogueVariableManager.cs",
            "ActionExecutor.cs",
            "DialogueAudioManager.cs",
            "LocalizationManager.cs",
        ]
        
        for system_name in expected_systems:
            if system_name in systems:
                code_lines = len(systems[system_name].splitlines())
                print(f"  ✓ {system_name:<35} ({code_lines:>4} lines)")
            else:
                print(f"  ✗ {system_name:<35} (NOT GENERATED)")
                generation_status = False
        
        print()
        print(f"Total Systems Generated: {len(systems)}/10")
        
    except Exception as e:
        print(f"  ✗ Generation failed: {str(e)}")
        generation_status = False
    
    print()
    
    # Final summary
    print("=" * 70)
    print("Build Verification Summary:")
    print("=" * 70)
    
    all_passed = module_status and generator_status and generation_status
    
    print(f"  Module Files:      {'✓ PASS' if module_status else '✗ FAIL'}")
    print(f"  Generator Files:   {'✓ PASS' if generator_status else '✗ FAIL'}")
    print(f"  System Generation: {'✓ PASS' if generation_status else '✗ FAIL'}")
    print()
    
    if all_passed:
        print("  🎉 BUILD COMPLETE - All systems verified successfully!")
        print()
        print("  Module #175 - Unity Dialogue System Intelligence")
        print("  ✓ 10 Dialogue Systems Ready")
        print("  ✓ Dialogue Core (2 systems)")
        print("  ✓ Dialogue UI (3 systems)")
        print("  ✓ Dialogue Branching (3 systems)")
        print("  ✓ Audio & Localization (2 systems)")
        print()
        print("  Features:")
        print("  • Branching dialogue trees")
        print("  • Condition & variable system")
        print("  • Action execution")
        print("  • Voice acting & audio")
        print("  • Multi-language support")
        print("  • Typewriter text effects")
        print("  • NPC interaction system")
        print()
        print("  Next Steps:")
        print("  1. Import generated C# files into Unity")
        print("  2. Create dialogue ScriptableObjects")
        print("  3. Set up dialogue manager in scene")
        print("  4. Configure UI references")
        print("  5. Add DialogueNPC components to NPCs")
        print("  6. Integrate with quest/inventory systems")
        print()
        return 0
    else:
        print("  ✗ BUILD INCOMPLETE - Some verification steps failed")
        print()
        print("  Please review the errors above and ensure all files are present")
        print("  and generation completed successfully.")
        print()
        return 1

if __name__ == "__main__":
    sys.exit(main())
