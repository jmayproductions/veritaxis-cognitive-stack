"""
MEMOIR — Modular Memoir Engine with Adjustable Tone.
Ported from Parmenion/Agents/MEMOIR/

Five narrative modes: Journalist, Investigator, Spook, Diplomat, Authentic.
"""

from .core.tone_engine import ToneEngine, TonePreset, ToneProfile
from .core.session_manager import SessionManager, ChapterSession
from .core.narrative_compiler import NarrativeCompiler
from .core.memory_processor import MemoryProcessor, MemoryFragment
from .core.llm_integration import LLMAdapter, MockAdapter, MemoirLLMIntegration, create_llm_adapter

__version__ = "1.0.0"

__all__ = [
    "ToneEngine", "TonePreset", "ToneProfile",
    "SessionManager", "ChapterSession",
    "NarrativeCompiler",
    "MemoryProcessor", "MemoryFragment",
    "LLMAdapter", "MockAdapter", "MemoirLLMIntegration", "create_llm_adapter",
    "get_memoir_agent", "get_narrative_agent",
]


def get_memoir_agent() -> dict:
    return {
        "id": "memoir",
        "name": "Memoir Writing Agent",
        "session_manager": SessionManager,
        "tone_engine": ToneEngine,
        "capabilities": ["narrative", "structure", "authenticity", "voice"],
    }


def get_narrative_agent() -> dict:
    return {
        "id": "narrative",
        "name": "Narrative Craft Agent",
        "compiler": NarrativeCompiler,
        "capabilities": ["storytelling", "pacing", "tension", "character"],
    }
