# MEMOIR API Reference

Complete API documentation for the MEMOIR engine.

## Table of Contents

- [Core Modules](#core-modules)
  - [ToneEngine](#toneengine)
  - [SessionManager](#sessionmanager)
  - [MemoryProcessor](#memoryprocessor)
  - [NarrativeCompiler](#narrativecompiler)
  - [LLM Integration](#llm-integration)

---

## Core Modules

### ToneEngine

Manages narrative tone presets and style application.

#### Classes

##### `TonePreset` (Enum)

Available narrative tones:
- `JOURNALIST`
- `INVESTIGATOR`
- `SPOOK`
- `DIPLOMAT`
- `AUTHENTIC`

##### `ToneProfile` (Dataclass)

```python
@dataclass
class ToneProfile:
    key: str                      # Tone identifier
    title: str                    # Display title
    icon: str                     # Emoji icon
    description: str              # Tone description
    style_rules: List[str]        # Style guidelines
    example_lines: List[str]      # Example sentences
    voice_markers: Dict[str, str] # Voice characteristics
```

##### `ToneEngine` (Class)

```python
class ToneEngine:
    """Manages tone presets and applies stylistic transformations"""
```

**Methods:**

```python
def __init__(self):
    """Initialize tone engine"""

def set_tone(self, tone: TonePreset) -> None:
    """Set the active narrative tone"""

def get_tone_profile(self, tone: Optional[TonePreset] = None) -> ToneProfile:
    """Get the complete profile for a tone preset"""

def get_style_rules(self, tone: Optional[TonePreset] = None) -> List[str]:
    """Get style rules for the current or specified tone"""

def get_voice_markers(self, tone: Optional[TonePreset] = None) -> Dict[str, str]:
    """Get voice markers for narrative generation"""

def generate_tone_prompt(self, tone: Optional[TonePreset] = None) -> str:
    """Generate LLM prompt for tone application"""

def list_tones(self) -> List[Dict[str, str]]:
    """List all available tones with descriptions"""

def validate_tone_application(self, text: str, tone: Optional[TonePreset] = None) -> Dict:
    """Validate if text matches tone characteristics"""
```

**Example:**

```python
from MEMOIR.core.tone_engine import ToneEngine, TonePreset

engine = ToneEngine()
engine.set_tone(TonePreset.JOURNALIST)

profile = engine.get_tone_profile()
print(profile.title)  # "📰 Journalist Mode"
print(profile.style_rules)  # List of style rules

prompt = engine.generate_tone_prompt()
print(prompt)  # Full prompt for LLM
```

---

### SessionManager

Handles chapter sessions, memory persistence, and reset capability.

#### Classes

##### `ChapterSession` (Dataclass)

```python
@dataclass
class ChapterSession:
    session_id: str                    # Unique session ID
    chapter_number: int                # Chapter number
    tone: str                          # Tone preset key
    raw_memories: List[str]            # Raw memory fragments
    narrative_text: Optional[str]      # Compiled narrative
    title: Optional[str]               # Chapter title
    created_at: str                    # ISO timestamp
    updated_at: str                    # ISO timestamp
    metadata: Dict                     # Additional metadata
```

**Methods:**

```python
def add_memory(self, memory: str) -> None:
    """Add a raw memory to the session"""

def set_narrative(self, text: str) -> None:
    """Set the compiled narrative text"""

def set_title(self, title: str) -> None:
    """Set the chapter title"""

def to_dict(self) -> Dict:
    """Convert to dictionary"""

@classmethod
def from_dict(cls, data: Dict) -> ChapterSession:
    """Create from dictionary"""
```

##### `SessionManager` (Class)

```python
class SessionManager:
    """Manages memoir sessions with chapter tracking and persistence"""
```

**Methods:**

```python
def __init__(self, storage_path: Optional[Path] = None):
    """Initialize session manager with optional storage path"""

def create_session(self, tone: TonePreset) -> ChapterSession:
    """Create a new chapter session"""

def get_current_session(self) -> Optional[ChapterSession]:
    """Get the active session"""

def reset_session(self, preserve_tone: bool = True) -> None:
    """Reset current session, optionally preserving tone"""

def add_memory(self, memory: str) -> None:
    """Add memory to current session"""

def set_narrative(self, text: str) -> None:
    """Set narrative for current session"""

def set_title(self, title: str) -> None:
    """Set title for current session"""

def get_session_by_id(self, session_id: str) -> Optional[ChapterSession]:
    """Retrieve a session by ID"""

def get_session_by_chapter(self, chapter_number: int) -> Optional[ChapterSession]:
    """Retrieve a session by chapter number"""

def list_sessions(self) -> List[Dict]:
    """List all sessions with summary info"""

def delete_session(self, session_id: str) -> bool:
    """Delete a session"""

def export_session(self, session_id: str, format: str = "json") -> str:
    """Export session to various formats (json, markdown, txt)"""

def get_stats(self) -> Dict:
    """Get session statistics"""
```

**Example:**

```python
from pathlib import Path
from MEMOIR.core.session_manager import SessionManager
from MEMOIR.core.tone_engine import TonePreset

manager = SessionManager(storage_path=Path("my_memoirs"))

# Create session
session = manager.create_session(TonePreset.JOURNALIST)
print(f"Created Chapter {session.chapter_number}")

# Add memories
manager.add_memory("Summer 2003, Coney Island...")
manager.add_memory("We had two broken bikes...")

# Export
export_md = manager.export_session(session.session_id, format="markdown")
print(export_md)

# Stats
stats = manager.get_stats()
print(f"Total chapters: {stats['total_chapters']}")
```

---

### MemoryProcessor

Processes raw memories into structured narrative elements.

#### Classes

##### `MemoryFragment` (Dataclass)

```python
@dataclass
class MemoryFragment:
    text: str                      # Original memory text
    temporal_markers: List[str]    # Time markers (years, seasons, etc.)
    sensory_details: List[str]     # Sensory information
    emotional_markers: List[str]   # Emotional words/actions
    characters: List[str]          # Character names
    locations: List[str]           # Location names
```

##### `MemoryProcessor` (Class)

```python
class MemoryProcessor:
    """Processes raw memory dumps into structured narrative elements"""
```

**Methods:**

```python
def __init__(self):
    """Initialize memory processor"""

def process_memory(self, raw_memory: str) -> MemoryFragment:
    """Process a raw memory into structured components"""

def analyze_memory_cluster(self, memories: List[str]) -> Dict:
    """Analyze a cluster of memories for thematic elements"""

def suggest_narrative_structure(self, memories: List[str]) -> Dict:
    """Suggest narrative structure based on memory analysis"""

def generate_narrative_prompt(self, memories: List[str], tone_profile: str) -> str:
    """Generate a structured prompt for LLM narrative generation"""
```

**Example:**

```python
from MEMOIR.core.memory_processor import MemoryProcessor

processor = MemoryProcessor()

# Process single memory
fragment = processor.process_memory("Summer 2003, Coney Island. We laughed...")
print(fragment.temporal_markers)  # ['summer', '2003']
print(fragment.locations)         # ['Coney', 'Island']
print(fragment.emotional_markers) # ['laughed']

# Analyze cluster
memories = ["Memory 1...", "Memory 2...", "Memory 3..."]
analysis = processor.analyze_memory_cluster(memories)
print(analysis['temporal_span'])
print(analysis['recurring_characters'])

# Get structure suggestions
structure = processor.suggest_narrative_structure(memories)
print(structure['structure_type'])      # 'chronological' or 'thematic'
print(structure['opening_strategy'])
```

---

### NarrativeCompiler

Compiles memories into finished narratives with tone application.

#### Classes

##### `NarrativeCompiler` (Class)

```python
class NarrativeCompiler:
    """Compiles raw memories into finished narratives with tone application"""
```

**Methods:**

```python
def __init__(self, tone_engine: Optional[ToneEngine] = None):
    """Initialize the narrative compiler"""

def compile_session(
    self, 
    session: ChapterSession,
    llm_callback: Optional[callable] = None
) -> str:
    """Compile a session's memories into narrative"""

def generate_title(
    self, 
    narrative: str, 
    session: ChapterSession,
    llm_callback: Optional[callable] = None
) -> str:
    """Generate a title for the chapter"""

def add_reflection(
    self,
    narrative: str,
    tone: TonePreset,
    llm_callback: Optional[callable] = None
) -> str:
    """Add a reflective closing line to the narrative"""

def compile_book(
    self,
    sessions: List[ChapterSession],
    output_path: Path,
    format: str = "markdown",
    include_metadata: bool = True
) -> Path:
    """Compile multiple sessions into a complete book"""

def validate_narrative(self, narrative: str, tone: TonePreset) -> Dict:
    """Validate narrative against tone rules"""
```

**Example:**

```python
from MEMOIR.core.narrative_compiler import NarrativeCompiler
from MEMOIR.core.tone_engine import ToneEngine, TonePreset

compiler = NarrativeCompiler(ToneEngine())

# Compile session
narrative = compiler.compile_session(session)
session.set_narrative(narrative)

# Generate title
title = compiler.generate_title(narrative, session)
session.set_title(title)

# Add reflection
narrative_with_reflection = compiler.add_reflection(
    narrative, 
    TonePreset.JOURNALIST
)

# Compile book
from pathlib import Path
book_path = compiler.compile_book(
    sessions=manager.session_history,
    output_path=Path("memoir.md"),
    format="markdown",
    include_metadata=True
)
```

---

### LLM Integration

Connects MEMOIR to external LLM providers.

#### Classes

##### `LLMAdapter` (Base Class)

```python
class LLMAdapter:
    """Base adapter for LLM integration"""
```

**Methods:**

```python
def __init__(self, provider: str, **kwargs):
    """Initialize LLM adapter"""

async def generate(self, prompt: str, **kwargs) -> str:
    """Generate text from prompt (async)"""

def generate_sync(self, prompt: str, **kwargs) -> str:
    """Synchronous wrapper for generate"""
```

##### Provider-Specific Adapters

**`OpenAIAdapter`**

```python
OpenAIAdapter(
    api_key: Optional[str] = None,
    model: str = "gpt-4",
    **kwargs
)
```

**`AnthropicAdapter`**

```python
AnthropicAdapter(
    api_key: Optional[str] = None,
    model: str = "claude-3-sonnet",
    **kwargs
)
```

**`OllamaAdapter`**

```python
OllamaAdapter(
    model: str = "llama2",
    host: str = "http://localhost:11434",
    **kwargs
)
```

**`MockAdapter`**

```python
MockAdapter(**kwargs)  # For testing
```

##### `MemoirLLMIntegration` (Class)

```python
class MemoirLLMIntegration:
    """High-level integration layer for MEMOIR + LLM"""
```

**Methods:**

```python
def __init__(self, adapter: Optional[LLMAdapter] = None):
    """Initialize integration with LLM adapter"""

async def generate_narrative(
    self, 
    memories: List[str],
    tone: str,
    tone_prompt: str,
    style_rules: List[str]
) -> str:
    """Generate narrative from memories with tone"""

async def generate_title(self, narrative: str, tone: str) -> str:
    """Generate chapter title"""

async def generate_reflection(self, narrative: str, tone: str) -> str:
    """Generate reflective closing line"""

def generate_narrative_sync(self, memories: List[str], tone: str, tone_prompt: str, style_rules: List[str]) -> str:
    """Synchronous wrapper"""

def generate_title_sync(self, narrative: str, tone: str) -> str:
    """Synchronous wrapper"""

def generate_reflection_sync(self, narrative: str, tone: str) -> str:
    """Synchronous wrapper"""
```

#### Factory Function

```python
def create_llm_adapter(provider: str = "mock", **kwargs) -> LLMAdapter:
    """
    Create LLM adapter by provider name
    
    Args:
        provider: Provider name (openai, anthropic, ollama, mock)
        **kwargs: Provider-specific configuration
    
    Returns:
        LLM adapter instance
    """
```

**Example:**

```python
from MEMOIR.core.llm_integration import create_llm_adapter, MemoirLLMIntegration

# Create adapter
adapter = create_llm_adapter(
    provider="openai",
    api_key="sk-...",
    model="gpt-4",
    temperature=0.7
)

# Initialize integration
llm = MemoirLLMIntegration(adapter)

# Use with compiler
def llm_callback(prompt):
    return llm.generate_narrative_sync(
        memories=session.raw_memories,
        tone=session.tone,
        tone_prompt=prompt,
        style_rules=[]
    )

narrative = compiler.compile_session(session, llm_callback=llm_callback)
```

---

## CLI Reference

### Commands

```bash
# Start new session
memoir new --tone [journalist|investigator|spook|diplomat|authentic]

# Add memory
memoir add "Raw memory text..."

# Compile current session
memoir compile [--add-reflection] [--title "Title"]

# List sessions
memoir list

# Export session
memoir export [--session-id ID] [--chapter N] [--format json|markdown|txt] [--output file]

# Compile book
memoir book --output file [--format markdown|txt|html]

# Reset session
memoir reset [--preserve-tone]

# Show statistics
memoir stats

# List tones
memoir tones
```

### Exit Codes

- `0`: Success
- `1`: Error occurred

---

## Data Structures

### Session Storage Format (JSON)

```json
{
  "session_id": "uuid-string",
  "chapter_number": 1,
  "tone": "journalist",
  "raw_memories": [
    "Memory 1...",
    "Memory 2..."
  ],
  "narrative_text": "Compiled narrative...",
  "title": "Chapter Title",
  "created_at": "2024-01-01T12:00:00",
  "updated_at": "2024-01-01T12:30:00",
  "metadata": {}
}
```

### Index Format (JSON)

```json
{
  "chapter_counter": 5,
  "sessions": [
    "session-id-1",
    "session-id-2"
  ],
  "updated_at": "2024-01-01T12:00:00"
}
```

---

## Error Handling

All methods may raise:

- `ValueError`: Invalid input parameters
- `FileNotFoundError`: Session or file not found
- `IOError`: Storage I/O errors
- Provider-specific exceptions for LLM adapters

---

## Type Hints

All modules use Python type hints:

```python
from typing import List, Dict, Optional, Any
from pathlib import Path
```

---

## Performance Notes

- Session save operations are synchronous (< 10ms typical)
- LLM calls are async-capable (seconds to complete)
- Memory processing is fast (< 1ms per fragment)
- Book compilation scales linearly with chapter count

---

## Version Compatibility

- Python 3.8+
- Optional dependencies:
  - `openai` >= 1.0.0
  - `anthropic` >= 0.18.0
  - `httpx` >= 0.24.0

---

**Last Updated:** January 2026
