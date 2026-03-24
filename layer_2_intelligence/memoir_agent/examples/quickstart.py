"""
MEMOIR Quickstart Example

Simple walkthrough of the core features
"""

import sys
from pathlib import Path

# Add parent to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from MEMOIR.core.tone_engine import ToneEngine, TonePreset
from MEMOIR.core.session_manager import SessionManager
from MEMOIR.core.narrative_compiler import NarrativeCompiler


def main():
    print("\n" + "=" * 70)
    print("MEMOIR Engine - Quickstart")
    print("=" * 70 + "\n")
    
    # 1. Initialize
    print("✨ Initializing MEMOIR engine...")
    manager = SessionManager(Path("quickstart_sessions"))
    compiler = NarrativeCompiler()
    print("✅ Ready\n")
    
    # 2. Create session
    print("📝 Creating new memoir session with AUTHENTIC tone...")
    session = manager.create_session(TonePreset.AUTHENTIC)
    print(f"✅ Chapter {session.chapter_number} created\n")
    
    # 3. Add memories
    print("💭 Adding memories...")
    memories = [
        "Nobody warned me about the weight of a circular saw after hour nine.",
        "The crew called me 'Measure Twice' for three months straight.",
        "Some lessons arrive with sawdust in your eyes and humility in your pocket."
    ]
    
    for i, memory in enumerate(memories, 1):
        manager.add_memory(memory)
        print(f"   {i}. {memory}")
    
    print()
    
    # 4. Compile
    print("🔨 Compiling narrative...")
    narrative = compiler.compile_session(session)
    session.set_narrative(narrative)
    session.set_title("Lessons from the Saw")
    print("✅ Compiled\n")
    
    # 5. Display result
    print("=" * 70)
    print(f"CHAPTER {session.chapter_number}: {session.title}")
    print("=" * 70)
    print(f"\n{narrative}\n")
    print("=" * 70 + "\n")
    
    # 6. Export
    print("💾 Exporting to Markdown...")
    export_path = Path("quickstart_exports/chapter_1.md")
    export_path.parent.mkdir(exist_ok=True)
    
    export_content = manager.export_session(session.session_id, format="markdown")
    export_path.write_text(export_content, encoding='utf-8')
    
    print(f"✅ Exported to: {export_path}")
    print()
    
    # 7. Stats
    print("📊 Session Statistics:")
    stats = manager.get_stats()
    print(f"   Total Chapters: {stats['total_chapters']}")
    print(f"   Total Memories: {stats['total_memories']}")
    print(f"   Completed Narratives: {stats['completed_narratives']}")
    print()
    
    print("=" * 70)
    print("🎉 Quickstart Complete!")
    print("=" * 70)
    print("\nNext steps:")
    print("  • Try different tones: journalist, investigator, spook, diplomat")
    print("  • Use the CLI: python -m MEMOIR new --tone authentic")
    print("  • Integrate with LLM for enhanced narratives")
    print("  • Compile multiple chapters into a book")
    print()


if __name__ == '__main__':
    main()
