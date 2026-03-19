"""
Session Manager - Handles chapter sessions, memory persistence, and reset capability
"""

import json
import uuid
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional
from dataclasses import dataclass, asdict, field

from .tone_engine import TonePreset


@dataclass
class ChapterSession:
    """Represents a single memoir chapter session"""
    session_id: str
    chapter_number: int
    tone: str
    raw_memories: List[str] = field(default_factory=list)
    narrative_text: Optional[str] = None
    title: Optional[str] = None
    created_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())
    updated_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())
    metadata: Dict = field(default_factory=dict)
    
    def add_memory(self, memory: str) -> None:
        """Add a raw memory to the session"""
        self.raw_memories.append(memory)
        self.updated_at = datetime.utcnow().isoformat()
    
    def set_narrative(self, text: str) -> None:
        """Set the compiled narrative text"""
        self.narrative_text = text
        self.updated_at = datetime.utcnow().isoformat()
    
    def set_title(self, title: str) -> None:
        """Set the chapter title"""
        self.title = title
        self.updated_at = datetime.utcnow().isoformat()
    
    def to_dict(self) -> Dict:
        """Convert to dictionary"""
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'ChapterSession':
        """Create from dictionary"""
        return cls(**data)


class SessionManager:
    """
    Manages memoir sessions with chapter tracking and persistence
    """
    
    def __init__(self, storage_path: Optional[Path] = None):
        """
        Initialize session manager
        
        Args:
            storage_path: Path to store session data (default: ./memoir_sessions)
        """
        self.storage_path = storage_path or Path("memoir_sessions")
        self.storage_path.mkdir(parents=True, exist_ok=True)
        
        self.current_session: Optional[ChapterSession] = None
        self.session_history: List[ChapterSession] = []
        self.chapter_counter: int = 0
        
        # Load existing sessions
        self._load_sessions()
    
    def create_session(self, tone: TonePreset) -> ChapterSession:
        """
        Create a new chapter session
        
        Args:
            tone: The narrative tone preset to use
        
        Returns:
            New ChapterSession instance
        """
        self.chapter_counter += 1
        
        session = ChapterSession(
            session_id=str(uuid.uuid4()),
            chapter_number=self.chapter_counter,
            tone=tone.value
        )
        
        self.current_session = session
        self.session_history.append(session)
        self._save_session(session)
        
        return session
    
    def get_current_session(self) -> Optional[ChapterSession]:
        """Get the active session"""
        return self.current_session
    
    def reset_session(self, preserve_tone: bool = True) -> None:
        """
        Reset current session, optionally preserving tone
        
        Args:
            preserve_tone: If True, next session will use same tone
        """
        if self.current_session and preserve_tone:
            preserved_tone = self.current_session.tone
            self.current_session = None
            # Auto-create new session with preserved tone
            self.create_session(TonePreset(preserved_tone))
        else:
            self.current_session = None
    
    def add_memory(self, memory: str) -> None:
        """Add memory to current session"""
        if not self.current_session:
            raise ValueError("No active session. Create a session first.")
        
        self.current_session.add_memory(memory)
        self._save_session(self.current_session)
    
    def set_narrative(self, text: str) -> None:
        """Set narrative for current session"""
        if not self.current_session:
            raise ValueError("No active session.")
        
        self.current_session.set_narrative(text)
        self._save_session(self.current_session)
    
    def set_title(self, title: str) -> None:
        """Set title for current session"""
        if not self.current_session:
            raise ValueError("No active session.")
        
        self.current_session.set_title(title)
        self._save_session(self.current_session)
    
    def get_session_by_id(self, session_id: str) -> Optional[ChapterSession]:
        """Retrieve a session by ID"""
        for session in self.session_history:
            if session.session_id == session_id:
                return session
        return None
    
    def get_session_by_chapter(self, chapter_number: int) -> Optional[ChapterSession]:
        """Retrieve a session by chapter number"""
        for session in self.session_history:
            if session.chapter_number == chapter_number:
                return session
        return None
    
    def list_sessions(self) -> List[Dict]:
        """List all sessions with summary info"""
        return [
            {
                "session_id": s.session_id,
                "chapter": s.chapter_number,
                "tone": s.tone,
                "title": s.title or f"Chapter {s.chapter_number}",
                "created_at": s.created_at,
                "has_narrative": s.narrative_text is not None
            }
            for s in self.session_history
        ]
    
    def delete_session(self, session_id: str) -> bool:
        """Delete a session"""
        session = self.get_session_by_id(session_id)
        if not session:
            return False
        
        self.session_history.remove(session)
        if self.current_session and self.current_session.session_id == session_id:
            self.current_session = None
        
        # Delete from storage
        session_file = self.storage_path / f"{session_id}.json"
        if session_file.exists():
            session_file.unlink()
        
        return True
    
    def export_session(self, session_id: str, format: str = "json") -> str:
        """
        Export session to various formats
        
        Args:
            session_id: Session to export
            format: Output format (json, markdown, txt)
        
        Returns:
            Formatted export string
        """
        session = self.get_session_by_id(session_id)
        if not session:
            raise ValueError(f"Session {session_id} not found")
        
        if format == "json":
            return json.dumps(session.to_dict(), indent=2)
        
        elif format == "markdown":
            output = f"# {session.title or f'Chapter {session.chapter_number}'}\n\n"
            output += f"**Tone**: {session.tone}\n"
            output += f"**Created**: {session.created_at}\n\n"
            output += "---\n\n"
            
            if session.narrative_text:
                output += session.narrative_text + "\n\n"
            else:
                output += "## Raw Memories\n\n"
                for i, memory in enumerate(session.raw_memories, 1):
                    output += f"{i}. {memory}\n\n"
            
            return output
        
        elif format == "txt":
            output = f"{session.title or f'Chapter {session.chapter_number}'}\n"
            output += "=" * 50 + "\n\n"
            
            if session.narrative_text:
                output += session.narrative_text + "\n"
            else:
                for memory in session.raw_memories:
                    output += f"- {memory}\n"
            
            return output
        
        else:
            raise ValueError(f"Unsupported format: {format}")
    
    def _save_session(self, session: ChapterSession) -> None:
        """Save session to disk"""
        session_file = self.storage_path / f"{session.session_id}.json"
        with open(session_file, 'w', encoding='utf-8') as f:
            json.dump(session.to_dict(), f, indent=2)
        
        # Also save index
        self._save_index()
    
    def _load_sessions(self) -> None:
        """Load sessions from disk"""
        index_file = self.storage_path / "index.json"
        
        if index_file.exists():
            with open(index_file, 'r', encoding='utf-8') as f:
                index = json.load(f)
                self.chapter_counter = index.get('chapter_counter', 0)
                
                # Load individual sessions
                for session_id in index.get('sessions', []):
                    session_file = self.storage_path / f"{session_id}.json"
                    if session_file.exists():
                        with open(session_file, 'r', encoding='utf-8') as sf:
                            session_data = json.load(sf)
                            session = ChapterSession.from_dict(session_data)
                            self.session_history.append(session)
    
    def _save_index(self) -> None:
        """Save session index"""
        index = {
            'chapter_counter': self.chapter_counter,
            'sessions': [s.session_id for s in self.session_history],
            'updated_at': datetime.utcnow().isoformat()
        }
        
        index_file = self.storage_path / "index.json"
        with open(index_file, 'w', encoding='utf-8') as f:
            json.dump(index, f, indent=2)
    
    def get_stats(self) -> Dict:
        """Get session statistics"""
        return {
            "total_sessions": len(self.session_history),
            "total_chapters": self.chapter_counter,
            "active_session": self.current_session.session_id if self.current_session else None,
            "tones_used": {
                tone: sum(1 for s in self.session_history if s.tone == tone)
                for tone in set(s.tone for s in self.session_history)
            },
            "completed_narratives": sum(1 for s in self.session_history if s.narrative_text),
            "total_memories": sum(len(s.raw_memories) for s in self.session_history)
        }
