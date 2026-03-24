"""
MEMOIR - Modular Memoir Engine with Adjustable Tone
=====================================================

A sophisticated memoir generation system with five narrative modes:
- Journalist: Observational realism with grit
- Investigator: Cold-read examination like a case file  
- Spook: Intelligence officer perspective with coded language
- Diplomat: Emotional intelligence and soft power
- Authentic: Unfiltered ethos - earned truth without performance

Features:
- Session-based chapter management
- Tone-based narrative transformation
- Memory persistence and export
- Reset capability per session
- LLM integration for narrative generation
"""

from .core.tone_engine import ToneEngine, TonePreset
from .core.session_manager import SessionManager, ChapterSession
from .core.narrative_compiler import NarrativeCompiler
from .core.memory_processor import MemoryProcessor

__version__ = "1.0.0"
__author__ = "JMAY"

__all__ = [
    "ToneEngine",
    "TonePreset", 
    "SessionManager",
    "ChapterSession",
    "NarrativeCompiler",
    "MemoryProcessor"
]
