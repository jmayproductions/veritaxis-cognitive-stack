"""
MEMOIR CLI - Command-line interface for the Memoir Engine
"""

import sys
import argparse
from pathlib import Path
from typing import Optional

from .core.tone_engine import ToneEngine, TonePreset
from .core.session_manager import SessionManager, ChapterSession
from .core.narrative_compiler import NarrativeCompiler
from .core.memory_processor import MemoryProcessor


class MemoirCLI:
    """Command-line interface for memoir engine"""
    
    def __init__(self):
        self.session_manager = SessionManager()
        self.tone_engine = ToneEngine()
        self.compiler = NarrativeCompiler(self.tone_engine)
        self.memory_processor = MemoryProcessor()
    
    def run(self):
        """Main CLI entry point"""
        parser = argparse.ArgumentParser(
            description="MEMOIR - Modular Memoir Engine with Adjustable Tone",
            formatter_class=argparse.RawDescriptionHelpFormatter,
            epilog="""
Examples:
  # Start a new session
  memoir new --tone journalist
  
  # Add a memory to current session
  memoir add "Summer 2003, Coney Island..."
  
  # Compile current session
  memoir compile
  
  # List all sessions
  memoir list
  
  # Export session
  memoir export --session-id abc123 --format markdown
  
  # Reset current session
  memoir reset
  
  # Show statistics
  memoir stats
"""
        )
        
        subparsers = parser.add_subparsers(dest='command', help='Commands')
        
        # New session
        new_parser = subparsers.add_parser('new', help='Start a new memoir session')
        new_parser.add_argument('--tone', choices=['journalist', 'investigator', 'spook', 'diplomat', 'authentic'],
                               required=True, help='Narrative tone preset')
        
        # Add memory
        add_parser = subparsers.add_parser('add', help='Add memory to current session')
        add_parser.add_argument('memory', help='Raw memory text')
        
        # Compile
        compile_parser = subparsers.add_parser('compile', help='Compile current session into narrative')
        compile_parser.add_argument('--add-reflection', action='store_true', help='Add reflective closing line')
        compile_parser.add_argument('--title', help='Manually set title')
        
        # List sessions
        list_parser = subparsers.add_parser('list', help='List all sessions')
        
        # Export
        export_parser = subparsers.add_parser('export', help='Export a session')
        export_parser.add_argument('--session-id', help='Session ID to export')
        export_parser.add_argument('--chapter', type=int, help='Chapter number to export')
        export_parser.add_argument('--format', choices=['json', 'markdown', 'txt'], default='markdown')
        export_parser.add_argument('--output', help='Output file path')
        
        # Compile book
        book_parser = subparsers.add_parser('book', help='Compile all sessions into a book')
        book_parser.add_argument('--output', required=True, help='Output file path')
        book_parser.add_argument('--format', choices=['markdown', 'txt', 'html'], default='markdown')
        
        # Reset
        reset_parser = subparsers.add_parser('reset', help='Reset current session')
        reset_parser.add_argument('--preserve-tone', action='store_true', help='Preserve current tone')
        
        # Stats
        stats_parser = subparsers.add_parser('stats', help='Show session statistics')
        
        # Tones
        tones_parser = subparsers.add_parser('tones', help='List available tone presets')
        
        args = parser.parse_args()
        
        if not args.command:
            parser.print_help()
            return
        
        # Execute command
        try:
            if args.command == 'new':
                self.cmd_new(args)
            elif args.command == 'add':
                self.cmd_add(args)
            elif args.command == 'compile':
                self.cmd_compile(args)
            elif args.command == 'list':
                self.cmd_list(args)
            elif args.command == 'export':
                self.cmd_export(args)
            elif args.command == 'book':
                self.cmd_book(args)
            elif args.command == 'reset':
                self.cmd_reset(args)
            elif args.command == 'stats':
                self.cmd_stats(args)
            elif args.command == 'tones':
                self.cmd_tones(args)
        except Exception as e:
            print(f"❌ Error: {e}", file=sys.stderr)
            sys.exit(1)
    
    def cmd_new(self, args):
        """Start a new session"""
        tone = TonePreset(args.tone)
        session = self.session_manager.create_session(tone)
        
        profile = self.tone_engine.get_tone_profile(tone)
        print(f"✅ Created new session: Chapter {session.chapter_number}")
        print(f"{profile.icon} Tone: {profile.title}")
        print(f"📝 Session ID: {session.session_id}")
        print(f"\n{profile.description}")
        print(f"\nStart adding memories with: memoir add \"Your memory here...\"")
    
    def cmd_add(self, args):
        """Add memory to current session"""
        if not self.session_manager.current_session:
            print("❌ No active session. Create one with: memoir new --tone [tone]")
            sys.exit(1)
        
        self.session_manager.add_memory(args.memory)
        session = self.session_manager.current_session
        
        print(f"✅ Added memory to Chapter {session.chapter_number}")
        print(f"📊 Total memories in session: {len(session.raw_memories)}")
    
    def cmd_compile(self, args):
        """Compile current session"""
        if not self.session_manager.current_session:
            print("❌ No active session")
            sys.exit(1)
        
        session = self.session_manager.current_session
        
        print(f"🔨 Compiling Chapter {session.chapter_number}...")
        print(f"📝 Processing {len(session.raw_memories)} memories...")
        
        # Compile (without LLM for now - using simple compilation)
        narrative = self.compiler.compile_session(session)
        
        # Add reflection if requested
        if args.add_reflection:
            narrative = self.compiler.add_reflection(
                narrative,
                TonePreset(session.tone)
            )
        
        # Set title
        if args.title:
            title = args.title
        else:
            title = f"Chapter {session.chapter_number}"
        
        session.set_narrative(narrative)
        session.set_title(title)
        self.session_manager._save_session(session)
        
        print(f"\n✅ Compiled: {title}")
        print(f"\n{narrative}")
        print(f"\n💾 Saved to session {session.session_id}")
    
    def cmd_list(self, args):
        """List all sessions"""
        sessions = self.session_manager.list_sessions()
        
        if not sessions:
            print("📭 No sessions yet. Create one with: memoir new --tone [tone]")
            return
        
        print(f"📚 {len(sessions)} Session(s):\n")
        
        for s in sessions:
            status = "✅" if s['has_narrative'] else "📝"
            current = "→ " if (self.session_manager.current_session and 
                              self.session_manager.current_session.session_id == s['session_id']) else "  "
            
            print(f"{current}{status} Chapter {s['chapter']}: {s['title']}")
            print(f"    Tone: {s['tone']} | Created: {s['created_at'][:10]}")
            print(f"    ID: {s['session_id']}\n")
    
    def cmd_export(self, args):
        """Export a session"""
        # Determine session
        if args.session_id:
            session_id = args.session_id
        elif args.chapter:
            session = self.session_manager.get_session_by_chapter(args.chapter)
            if not session:
                print(f"❌ Chapter {args.chapter} not found")
                sys.exit(1)
            session_id = session.session_id
        elif self.session_manager.current_session:
            session_id = self.session_manager.current_session.session_id
        else:
            print("❌ No session specified. Use --session-id or --chapter")
            sys.exit(1)
        
        # Export
        content = self.session_manager.export_session(session_id, args.format)
        
        if args.output:
            Path(args.output).write_text(content, encoding='utf-8')
            print(f"✅ Exported to {args.output}")
        else:
            print(content)
    
    def cmd_book(self, args):
        """Compile book from all sessions"""
        sessions = self.session_manager.session_history
        
        if not sessions:
            print("❌ No sessions to compile")
            sys.exit(1)
        
        print(f"📚 Compiling {len(sessions)} chapters into book...")
        
        output_path = self.compiler.compile_book(
            sessions,
            Path(args.output),
            format=args.format
        )
        
        print(f"✅ Book compiled: {output_path}")
    
    def cmd_reset(self, args):
        """Reset current session"""
        if not self.session_manager.current_session:
            print("ℹ️  No active session to reset")
            return
        
        old_chapter = self.session_manager.current_session.chapter_number
        self.session_manager.reset_session(preserve_tone=args.preserve_tone)
        
        if args.preserve_tone and self.session_manager.current_session:
            print(f"🔄 Reset Chapter {old_chapter} → Started Chapter {self.session_manager.current_session.chapter_number}")
            print(f"   Tone preserved: {self.session_manager.current_session.tone}")
        else:
            print(f"🔄 Session reset. Start new session with: memoir new --tone [tone]")
    
    def cmd_stats(self, args):
        """Show statistics"""
        stats = self.session_manager.get_stats()
        
        print("📊 MEMOIR Statistics\n")
        print(f"Total Chapters: {stats['total_chapters']}")
        print(f"Total Sessions: {stats['total_sessions']}")
        print(f"Completed Narratives: {stats['completed_narratives']}")
        print(f"Total Memories: {stats['total_memories']}")
        
        if stats['active_session']:
            print(f"\nActive Session: {stats['active_session']}")
        
        if stats['tones_used']:
            print(f"\nTones Used:")
            for tone, count in stats['tones_used'].items():
                print(f"  {tone}: {count}")
    
    def cmd_tones(self, args):
        """List available tones"""
        tones = self.tone_engine.list_tones()
        
        print("🎭 Available Tone Presets:\n")
        
        for tone in tones:
            print(f"{tone['icon']} {tone['title']}")
            print(f"   Key: {tone['key']}")
            print(f"   {tone['description']}\n")


def main():
    """Entry point for CLI"""
    cli = MemoirCLI()
    cli.run()


if __name__ == '__main__':
    main()
