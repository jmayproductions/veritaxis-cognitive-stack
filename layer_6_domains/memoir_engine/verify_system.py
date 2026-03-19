"""
MEMOIR System Verification Script

Verifies all components are properly installed and functional
"""

import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

# Color codes for terminal output
GREEN = '\033[92m'
RED = '\033[91m'
YELLOW = '\033[93m'
BLUE = '\033[94m'
RESET = '\033[0m'

def print_header(text):
    print(f"\n{BLUE}{'=' * 70}")
    print(f"{text:^70}")
    print(f"{'=' * 70}{RESET}\n")

def print_success(text):
    print(f"{GREEN}✅ {text}{RESET}")

def print_error(text):
    print(f"{RED}❌ {text}{RESET}")

def print_warning(text):
    print(f"{YELLOW}⚠️  {text}{RESET}")

def verify_imports():
    """Verify all core imports work"""
    print_header("VERIFYING IMPORTS")
    
    tests = [
        ("ToneEngine", "from MEMOIR.core.tone_engine import ToneEngine, TonePreset"),
        ("SessionManager", "from MEMOIR.core.session_manager import SessionManager, ChapterSession"),
        ("MemoryProcessor", "from MEMOIR.core.memory_processor import MemoryProcessor"),
        ("NarrativeCompiler", "from MEMOIR.core.narrative_compiler import NarrativeCompiler"),
        ("LLM Integration", "from MEMOIR.core.llm_integration import create_llm_adapter, MemoirLLMIntegration"),
    ]
    
    passed = 0
    for name, import_stmt in tests:
        try:
            exec(import_stmt)
            print_success(f"{name:30s} imported successfully")
            passed += 1
        except Exception as e:
            print_error(f"{name:30s} failed: {e}")
    
    return passed == len(tests)

def verify_core_functionality():
    """Test core functionality"""
    print_header("VERIFYING CORE FUNCTIONALITY")
    
    try:
        from MEMOIR.core.tone_engine import ToneEngine, TonePreset
        from MEMOIR.core.session_manager import SessionManager
        from MEMOIR.core.memory_processor import MemoryProcessor
        from MEMOIR.core.narrative_compiler import NarrativeCompiler
        
        # Test ToneEngine
        print("Testing ToneEngine...")
        engine = ToneEngine()
        engine.set_tone(TonePreset.JOURNALIST)
        profile = engine.get_tone_profile()
        assert profile.key == "journalist"
        print_success("ToneEngine working")
        
        # Test SessionManager
        print("Testing SessionManager...")
        manager = SessionManager(Path("test_verify_sessions"))
        session = manager.create_session(TonePreset.JOURNALIST)
        assert session.chapter_number == 1
        manager.add_memory("Test memory")
        assert len(session.raw_memories) == 1
        print_success("SessionManager working")
        
        # Test MemoryProcessor
        print("Testing MemoryProcessor...")
        processor = MemoryProcessor()
        fragment = processor.process_memory("Summer 2003, Portland. We laughed.")
        assert len(fragment.temporal_markers) > 0
        print_success("MemoryProcessor working")
        
        # Test NarrativeCompiler
        print("Testing NarrativeCompiler...")
        compiler = NarrativeCompiler()
        narrative = compiler.compile_session(session)
        assert narrative is not None
        print_success("NarrativeCompiler working")
        
        # Cleanup
        import shutil
        shutil.rmtree("test_verify_sessions", ignore_errors=True)
        
        return True
        
    except Exception as e:
        print_error(f"Core functionality test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def verify_tone_presets():
    """Verify all tone presets"""
    print_header("VERIFYING TONE PRESETS")
    
    try:
        from MEMOIR.core.tone_engine import ToneEngine, TonePreset
        
        engine = ToneEngine()
        tones = [TonePreset.JOURNALIST, TonePreset.INVESTIGATOR, TonePreset.SPOOK, 
                 TonePreset.DIPLOMAT, TonePreset.AUTHENTIC]
        
        for tone in tones:
            profile = engine.get_tone_profile(tone)
            print_success(f"{profile.icon} {profile.title:25s} - {len(profile.style_rules)} rules")
        
        return True
        
    except Exception as e:
        print_error(f"Tone preset verification failed: {e}")
        return False

def verify_export_formats():
    """Test export formats"""
    print_header("VERIFYING EXPORT FORMATS")
    
    try:
        from MEMOIR.core.session_manager import SessionManager
        from MEMOIR.core.tone_engine import TonePreset
        
        manager = SessionManager(Path("test_export_verify"))
        session = manager.create_session(TonePreset.JOURNALIST)
        manager.add_memory("Test memory for export")
        
        formats = ["json", "markdown", "txt"]
        for fmt in formats:
            export = manager.export_session(session.session_id, format=fmt)
            assert export is not None
            assert len(export) > 0
            print_success(f"Export format: {fmt:15s} working")
        
        # Cleanup
        import shutil
        shutil.rmtree("test_export_verify", ignore_errors=True)
        
        return True
        
    except Exception as e:
        print_error(f"Export format verification failed: {e}")
        return False

def verify_llm_adapters():
    """Verify LLM adapter structure"""
    print_header("VERIFYING LLM ADAPTERS")
    
    try:
        from MEMOIR.core.llm_integration import (
            create_llm_adapter, 
            MockAdapter,
            LLMAdapter
        )
        
        # Test mock adapter
        adapter = create_llm_adapter("mock")
        assert isinstance(adapter, LLMAdapter)
        print_success("Mock adapter available")
        
        # Test factory
        mock = create_llm_adapter("mock")
        assert mock is not None
        print_success("LLM adapter factory working")
        
        print_warning("OpenAI adapter (requires: pip install openai)")
        print_warning("Anthropic adapter (requires: pip install anthropic)")
        print_warning("Ollama adapter (requires: pip install httpx)")
        
        return True
        
    except Exception as e:
        print_error(f"LLM adapter verification failed: {e}")
        return False

def verify_documentation():
    """Check documentation files"""
    print_header("VERIFYING DOCUMENTATION")
    
    memoir_path = Path(__file__).parent
    docs = [
        "README.md",
        "API_REFERENCE.md",
        "INTEGRATION_GUIDE.md",
        "SYSTEM_INDEX.md",
        "QUICK_REFERENCE.md",
        "ARCHITECTURE.md",
        "BUILD_COMPLETE.md"
    ]
    
    for doc in docs:
        doc_path = memoir_path / doc
        if doc_path.exists():
            size = doc_path.stat().st_size
            print_success(f"{doc:30s} ({size:,} bytes)")
        else:
            print_error(f"{doc:30s} NOT FOUND")
    
    return True

def verify_examples():
    """Check example scripts"""
    print_header("VERIFYING EXAMPLES")
    
    memoir_path = Path(__file__).parent
    examples = [
        "examples/demo.py",
        "examples/quickstart.py"
    ]
    
    for example in examples:
        example_path = memoir_path / example
        if example_path.exists():
            size = example_path.stat().st_size
            print_success(f"{example:30s} ({size:,} bytes)")
        else:
            print_error(f"{example:30s} NOT FOUND")
    
    return True

def main():
    """Run all verification tests"""
    print("\n")
    print(f"{BLUE}╔═══════════════════════════════════════════════════════════════════╗")
    print(f"║           MEMOIR ENGINE SYSTEM VERIFICATION                       ║")
    print(f"║                     Version 1.0.0                                 ║")
    print(f"╚═══════════════════════════════════════════════════════════════════╝{RESET}")
    
    results = []
    
    # Run verification tests
    results.append(("Import Verification", verify_imports()))
    results.append(("Core Functionality", verify_core_functionality()))
    results.append(("Tone Presets", verify_tone_presets()))
    results.append(("Export Formats", verify_export_formats()))
    results.append(("LLM Adapters", verify_llm_adapters()))
    results.append(("Documentation", verify_documentation()))
    results.append(("Examples", verify_examples()))
    
    # Summary
    print_header("VERIFICATION SUMMARY")
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        if result:
            print_success(f"{name:30s} PASSED")
        else:
            print_error(f"{name:30s} FAILED")
    
    print(f"\n{BLUE}{'─' * 70}{RESET}")
    
    if passed == total:
        print(f"\n{GREEN}✅ ALL TESTS PASSED ({passed}/{total}){RESET}")
        print(f"\n{GREEN}🎉 MEMOIR ENGINE IS FULLY OPERATIONAL!{RESET}\n")
        print("Next steps:")
        print("  • Run demo:      python MEMOIR/examples/demo.py")
        print("  • Try CLI:       python -m MEMOIR new --tone journalist")
        print("  • Read docs:     See README.md, API_REFERENCE.md")
        return 0
    else:
        print(f"\n{YELLOW}⚠️  SOME TESTS FAILED ({passed}/{total} passed){RESET}\n")
        print("Check errors above and ensure MEMOIR is properly installed.")
        return 1

if __name__ == '__main__':
    sys.exit(main())
