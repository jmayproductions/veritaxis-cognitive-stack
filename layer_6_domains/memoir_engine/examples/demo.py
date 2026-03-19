"""
Demo script showing MEMOIR engine capabilities
"""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from MEMOIR.core.tone_engine import ToneEngine, TonePreset
from MEMOIR.core.session_manager import SessionManager
from MEMOIR.core.narrative_compiler import NarrativeCompiler
from MEMOIR.core.memory_processor import MemoryProcessor


def demo_basic_workflow():
    """Demonstrate basic memoir workflow"""
    print("=" * 70)
    print("MEMOIR ENGINE - Basic Workflow Demo")
    print("=" * 70)
    print()
    
    # Initialize components
    session_manager = SessionManager(Path("demo_sessions"))
    tone_engine = ToneEngine()
    compiler = NarrativeCompiler(tone_engine)
    
    # 1. Create a new session with Journalist tone
    print("1️⃣  Creating new session with JOURNALIST tone...")
    session = session_manager.create_session(TonePreset.JOURNALIST)
    print(f"   ✅ Created Chapter {session.chapter_number}")
    print()
    
    # 2. Add some memories
    print("2️⃣  Adding raw memories...")
    memories = [
        "Summer 2003, Coney Island. Trevor and I had two broken bikes and a gallon of Arizona tea.",
        "The ramp was plywood and prayer. We called it engineering.",
        "When my front tire hit, I saw the future - and it looked exactly like asphalt."
    ]
    
    for memory in memories:
        session_manager.add_memory(memory)
        print(f"   📝 Added: {memory[:60]}...")
    print()
    
    # 3. Compile the narrative
    print("3️⃣  Compiling narrative...")
    narrative = compiler.compile_session(session)
    session.set_narrative(narrative)
    session.set_title("The Coney Island Incident")
    print(f"   ✅ Compiled\n")
    print("   " + "-" * 66)
    print(f"   {narrative}")
    print("   " + "-" * 66)
    print()
    
    # 4. Show session info
    print("4️⃣  Session details:")
    print(f"   ID: {session.session_id}")
    print(f"   Title: {session.title}")
    print(f"   Tone: {session.tone}")
    print(f"   Memories: {len(session.raw_memories)}")
    print()


def demo_all_tones():
    """Demonstrate all five tone presets"""
    print("=" * 70)
    print("MEMOIR ENGINE - All Tone Presets Demo")
    print("=" * 70)
    print()
    
    tone_engine = ToneEngine()
    
    # Sample memory
    memory = "The workshop smelled like sawdust and regret. I measured twice, cut once, and somehow ended up with three different lengths."
    
    print(f"📝 Sample Memory:\n   '{memory}'\n")
    print("=" * 70)
    print()
    
    # Show each tone
    for tone in TonePreset:
        profile = tone_engine.get_tone_profile(tone)
        
        print(f"{profile.icon} {profile.title}")
        print(f"{'─' * 70}")
        print(f"Description: {profile.description}\n")
        
        print("Style Rules:")
        for i, rule in enumerate(profile.style_rules[:3], 1):
            print(f"  {i}. {rule}")
        
        print("\nExample Lines:")
        for example in profile.example_lines[:2]:
            print(f"  • {example}")
        
        print("\n" + "=" * 70 + "\n")


def demo_memory_processing():
    """Demonstrate memory processing and analysis"""
    print("=" * 70)
    print("MEMOIR ENGINE - Memory Processing Demo")
    print("=" * 70)
    print()
    
    processor = MemoryProcessor()
    
    memories = [
        "Portland, 2017. Rain tracing the skyline. The crew clocked in at 7:42 a.m.",
        "Marcus yelled about blueprints. Sarah laughed about the coffee machine breaking again.",
        "I watched the steel beams gleam in the wet morning light, each one a promise waiting to be kept."
    ]
    
    print("🔍 Analyzing memory cluster...\n")
    analysis = processor.analyze_memory_cluster(memories)
    
    print(f"Memory Count: {analysis['memory_count']}")
    print(f"Temporal Markers: {', '.join(analysis['temporal_span'])}")
    print(f"Locations: {', '.join(analysis['locations'])}")
    print(f"Characters: {', '.join(analysis['recurring_characters'].keys())}")
    print()
    
    print("Dominant Sensory Details:")
    for sense, count in list(analysis['dominant_senses'].items())[:5]:
        print(f"  • {sense}: {count}")
    print()
    
    # Get structure suggestion
    structure = processor.suggest_narrative_structure(memories)
    print("📐 Suggested Structure:")
    print(f"  Type: {structure['structure_type']}")
    print(f"  Approach: {structure['approach']}")
    print(f"  Opening: {structure['opening_strategy']}")
    print()


def demo_session_management():
    """Demonstrate session management features"""
    print("=" * 70)
    print("MEMOIR ENGINE - Session Management Demo")
    print("=" * 70)
    print()
    
    manager = SessionManager(Path("demo_sessions"))
    
    # Create multiple sessions
    print("1️⃣  Creating multiple sessions...\n")
    
    tones = [TonePreset.JOURNALIST, TonePreset.INVESTIGATOR, TonePreset.AUTHENTIC]
    for tone in tones:
        session = manager.create_session(tone)
        session.add_memory(f"Test memory for {tone.value} mode")
        session.set_title(f"Demo Chapter - {tone.value}")
        print(f"   ✅ Chapter {session.chapter_number}: {tone.value}")
    
    print()
    
    # List sessions
    print("2️⃣  Session list:")
    sessions = manager.list_sessions()
    for s in sessions:
        print(f"   📄 Chapter {s['chapter']}: {s['title']} ({s['tone']})")
    print()
    
    # Show stats
    print("3️⃣  Statistics:")
    stats = manager.get_stats()
    print(f"   Total Chapters: {stats['total_chapters']}")
    print(f"   Total Sessions: {stats['total_sessions']}")
    print(f"   Completed: {stats['completed_narratives']}")
    print()
    
    # Export example
    print("4️⃣  Exporting first session...")
    if manager.session_history:
        first_session = manager.session_history[0]
        export = manager.export_session(first_session.session_id, format="markdown")
        print("   ✅ Export generated (first 200 chars):")
        print("   " + "-" * 66)
        print("   " + export[:200].replace('\n', '\n   '))
        print("   ...")
        print("   " + "-" * 66)
    print()


def demo_book_compilation():
    """Demonstrate book compilation"""
    print("=" * 70)
    print("MEMOIR ENGINE - Book Compilation Demo")
    print("=" * 70)
    print()
    
    manager = SessionManager(Path("demo_sessions"))
    compiler = NarrativeCompiler()
    
    # Create sample chapters
    print("1️⃣  Creating sample chapters...")
    
    chapters = [
        {
            "tone": TonePreset.JOURNALIST,
            "title": "The First Day",
            "memory": "Portland, 2015. Rain and ambition. The job site was chaos wrapped in blueprints."
        },
        {
            "tone": TonePreset.INVESTIGATOR,
            "title": "The Missing Tool",
            "memory": "Someone took the hammer. Or I lost it. The truth was somewhere in between."
        },
        {
            "tone": TonePreset.AUTHENTIC,
            "title": "Lessons",
            "memory": "Nobody tells you resilience is mostly paperwork and showing up anyway."
        }
    ]
    
    for ch in chapters:
        session = manager.create_session(ch["tone"])
        session.add_memory(ch["memory"])
        session.set_narrative(ch["memory"])  # Simple for demo
        session.set_title(ch["title"])
        manager._save_session(session)
        print(f"   ✅ {ch['title']}")
    
    print()
    
    # Compile book
    print("2️⃣  Compiling into book...")
    output_path = Path("demo_exports/memoir_book.md")
    output_path.parent.mkdir(exist_ok=True)
    
    result = compiler.compile_book(
        manager.session_history,
        output_path,
        format="markdown"
    )
    
    print(f"   ✅ Book compiled: {result}")
    print(f"   📄 Size: {result.stat().st_size} bytes")
    print()


def main():
    """Run all demos"""
    print("\n")
    print("╔═══════════════════════════════════════════════════════════════════╗")
    print("║                      MEMOIR ENGINE DEMO                           ║")
    print("║          Modular Memoir Engine with Adjustable Tone              ║")
    print("╚═══════════════════════════════════════════════════════════════════╝")
    print("\n")
    
    demos = [
        ("Basic Workflow", demo_basic_workflow),
        ("All Tone Presets", demo_all_tones),
        ("Memory Processing", demo_memory_processing),
        ("Session Management", demo_session_management),
        ("Book Compilation", demo_book_compilation)
    ]
    
    for i, (name, demo_func) in enumerate(demos, 1):
        try:
            demo_func()
            if i < len(demos):
                input("\nPress Enter to continue to next demo...")
                print("\n" * 2)
        except Exception as e:
            print(f"❌ Error in {name} demo: {e}")
            import traceback
            traceback.print_exc()
    
    print("\n")
    print("╔═══════════════════════════════════════════════════════════════════╗")
    print("║                         DEMO COMPLETE                             ║")
    print("╚═══════════════════════════════════════════════════════════════════╝")
    print("\n")
    print("Next steps:")
    print("  • Try the CLI: python -m MEMOIR new --tone journalist")
    print("  • Integrate with LLM for enhanced narrative generation")
    print("  • Export your memoir chapters to various formats")
    print("\n")


if __name__ == '__main__':
    main()
