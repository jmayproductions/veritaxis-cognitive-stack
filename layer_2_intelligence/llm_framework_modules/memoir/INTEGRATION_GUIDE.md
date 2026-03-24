# MEMOIR Integration Guide

Complete guide for integrating MEMOIR into your projects.

## Table of Contents

1. [Basic Integration](#basic-integration)
2. [LLM Integration](#llm-integration)
3. [Custom Tone Presets](#custom-tone-presets)
4. [Export Pipelines](#export-pipelines)
5. [Advanced Workflows](#advanced-workflows)
6. [Production Deployment](#production-deployment)

---

## Basic Integration

### Minimal Setup

```python
from MEMOIR.core.session_manager import SessionManager
from MEMOIR.core.narrative_compiler import NarrativeCompiler
from MEMOIR.core.tone_engine import TonePreset

# Initialize
manager = SessionManager()
compiler = NarrativeCompiler()

# Create session and add memories
session = manager.create_session(TonePreset.JOURNALIST)
manager.add_memory("Your memory here...")

# Compile
narrative = compiler.compile_session(session)
session.set_narrative(narrative)

print(narrative)
```

### With Custom Storage

```python
from pathlib import Path

manager = SessionManager(storage_path=Path("/custom/memoir/storage"))
```

---

## LLM Integration

### OpenAI Integration

```python
from MEMOIR.core.llm_integration import create_llm_adapter, MemoirLLMIntegration
from MEMOIR.core.narrative_compiler import NarrativeCompiler
import os

# Setup adapter
adapter = create_llm_adapter(
    provider="openai",
    api_key=os.getenv("OPENAI_API_KEY"),
    model="gpt-4",
    temperature=0.7,
    max_tokens=500
)

# Create integration
llm = MemoirLLMIntegration(adapter)
compiler = NarrativeCompiler()

# Use LLM callback
def llm_callback(prompt):
    return llm.generate_narrative_sync(
        memories=session.raw_memories,
        tone=session.tone,
        tone_prompt=prompt,
        style_rules=[]
    )

# Compile with LLM
narrative = compiler.compile_session(session, llm_callback=llm_callback)

# Generate title with LLM
title = llm.generate_title_sync(narrative, session.tone)
session.set_title(title)

# Add reflection with LLM
narrative_with_reflection = llm.generate_reflection_sync(narrative, session.tone)
```

### Anthropic (Claude) Integration

```python
adapter = create_llm_adapter(
    provider="anthropic",
    api_key=os.getenv("ANTHROPIC_API_KEY"),
    model="claude-3-sonnet"
)

llm = MemoirLLMIntegration(adapter)
```

### Ollama (Local LLM) Integration

```bash
# First, start Ollama
ollama serve

# Pull a model
ollama pull llama2
```

```python
adapter = create_llm_adapter(
    provider="ollama",
    model="llama2",
    host="http://localhost:11434"
)

llm = MemoirLLMIntegration(adapter)
```

### Async LLM Usage

```python
import asyncio

async def generate_narrative_async():
    narrative = await llm.generate_narrative(
        memories=session.raw_memories,
        tone=session.tone,
        tone_prompt=compiler.tone_engine.generate_tone_prompt(),
        style_rules=[]
    )
    return narrative

narrative = asyncio.run(generate_narrative_async())
```

---

## Custom Tone Presets

### Extending ToneEngine

```python
from MEMOIR.core.tone_engine import ToneEngine, ToneProfile
from enum import Enum

# Define custom tone
class CustomTone(Enum):
    ACADEMIC = "academic"

# Create profile
academic_profile = ToneProfile(
    key="academic",
    title="🎓 Academic Mode",
    icon="🎓",
    description="Scholarly analysis with rigor",
    style_rules=[
        "Use formal language",
        "Include citations and references",
        "Maintain objective distance",
        "Structure with clear thesis"
    ],
    example_lines=[
        "The incident, when examined retrospectively, reveals...",
        "Multiple factors contributed to the outcome..."
    ],
    voice_markers={
        "sentence_style": "formal, structured",
        "detail_focus": "analytical, theoretical",
        "emotional_strategy": "intellectual distance",
        "pacing": "measured academic rhythm"
    }
)

# Register with engine
tone_engine = ToneEngine()
tone_engine.TONE_PROFILES[CustomTone.ACADEMIC] = academic_profile
```

### Creating Tone Variants

```python
# Create variant of existing tone
journalist_profile = tone_engine.get_tone_profile(TonePreset.JOURNALIST)

gonzo_profile = ToneProfile(
    key="gonzo",
    title="🔥 Gonzo Mode",
    icon="🔥",
    description="Hunter S. Thompson-style journalism",
    style_rules=[
        *journalist_profile.style_rules,  # Inherit base rules
        "Break fourth wall occasionally",
        "Use vivid, visceral language",
        "Embrace subjective perspective"
    ],
    example_lines=[
        "The job site was a fever dream of plywood and anxiety...",
    ],
    voice_markers={
        **journalist_profile.voice_markers,
        "emotional_strategy": "subjective immersion"
    }
)
```

---

## Export Pipelines

### Multi-Format Export

```python
from pathlib import Path

def export_all_formats(session_id: str, base_path: Path):
    """Export session to all formats"""
    
    formats = ["json", "markdown", "txt"]
    outputs = {}
    
    for fmt in formats:
        content = manager.export_session(session_id, format=fmt)
        output_file = base_path / f"chapter_{session_id[:8]}.{fmt}"
        output_file.write_text(content, encoding='utf-8')
        outputs[fmt] = output_file
    
    return outputs

# Usage
outputs = export_all_formats(session.session_id, Path("exports"))
print(f"Exported to: {list(outputs.values())}")
```

### Custom Export Format

```python
def export_custom(session: ChapterSession) -> str:
    """Custom export format"""
    
    output = f"""
╔══════════════════════════════════════╗
║  {session.title or f'Chapter {session.chapter_number}'}
╚══════════════════════════════════════╝

Tone: {session.tone}
Created: {session.created_at[:10]}

{session.narrative_text or '[No narrative]'}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
"""
    return output

print(export_custom(session))
```

### Notion Export

```python
def export_to_notion(session: ChapterSession, notion_client, database_id: str):
    """Export to Notion database"""
    
    # Requires: pip install notion-client
    from notion_client import Client
    
    notion = Client(auth=os.getenv("NOTION_TOKEN"))
    
    notion.pages.create(
        parent={"database_id": database_id},
        properties={
            "Title": {
                "title": [{"text": {"content": session.title or f"Chapter {session.chapter_number}"}}]
            },
            "Tone": {
                "select": {"name": session.tone}
            },
            "Chapter": {
                "number": session.chapter_number
            }
        },
        children=[
            {
                "object": "block",
                "type": "paragraph",
                "paragraph": {
                    "rich_text": [{"type": "text", "text": {"content": session.narrative_text or ""}}]
                }
            }
        ]
    )
```

---

## Advanced Workflows

### Batch Processing

```python
def process_memory_batch(memories_file: Path, tone: TonePreset):
    """Process a file of memories into a chapter"""
    
    # Read memories
    memories = memories_file.read_text().strip().split('\n\n')
    
    # Create session
    session = manager.create_session(tone)
    
    # Add all memories
    for memory in memories:
        if memory.strip():
            manager.add_memory(memory.strip())
    
    # Compile
    narrative = compiler.compile_session(session, llm_callback=llm_callback)
    session.set_narrative(narrative)
    
    # Auto-title
    title = llm.generate_title_sync(narrative, session.tone)
    session.set_title(title)
    
    return session

# Usage
session = process_memory_batch(Path("memories.txt"), TonePreset.AUTHENTIC)
```

### Multi-Chapter Pipeline

```python
def create_memoir_pipeline(memory_clusters: List[Dict]):
    """Process multiple memory clusters into chapters"""
    
    chapters = []
    
    for cluster in memory_clusters:
        # Create session
        session = manager.create_session(TonePreset(cluster['tone']))
        
        # Add memories
        for memory in cluster['memories']:
            manager.add_memory(memory)
        
        # Compile
        narrative = compiler.compile_session(session, llm_callback=llm_callback)
        session.set_narrative(narrative)
        
        # Title
        session.set_title(cluster.get('title') or f"Chapter {session.chapter_number}")
        
        chapters.append(session)
    
    # Compile book
    book_path = compiler.compile_book(
        chapters,
        Path("complete_memoir.md"),
        format="markdown"
    )
    
    return book_path

# Usage
clusters = [
    {
        "tone": "journalist",
        "title": "The Beginning",
        "memories": ["Memory 1...", "Memory 2..."]
    },
    {
        "tone": "authentic",
        "title": "The Lesson",
        "memories": ["Memory 3...", "Memory 4..."]
    }
]

book = create_memoir_pipeline(clusters)
```

### Voice-to-Text Integration

```python
import speech_recognition as sr

def voice_to_memoir(audio_file: Path, tone: TonePreset):
    """Convert voice recording to memoir chapter"""
    
    # Transcribe
    recognizer = sr.Recognizer()
    with sr.AudioFile(str(audio_file)) as source:
        audio = recognizer.record(source)
        text = recognizer.recognize_google(audio)
    
    # Split into memories (simple sentence split)
    memories = [s.strip() + "." for s in text.split('.') if s.strip()]
    
    # Create session
    session = manager.create_session(tone)
    for memory in memories:
        manager.add_memory(memory)
    
    # Compile
    narrative = compiler.compile_session(session, llm_callback=llm_callback)
    session.set_narrative(narrative)
    
    return session
```

---

## Production Deployment

### Environment Configuration

```python
# config.py
import os
from pathlib import Path

class MemoirConfig:
    # Storage
    STORAGE_PATH = Path(os.getenv("MEMOIR_STORAGE", "memoir_sessions"))
    EXPORT_PATH = Path(os.getenv("MEMOIR_EXPORTS", "memoir_exports"))
    
    # LLM
    LLM_PROVIDER = os.getenv("LLM_PROVIDER", "openai")
    LLM_MODEL = os.getenv("LLM_MODEL", "gpt-4")
    LLM_API_KEY = os.getenv("LLM_API_KEY")
    LLM_TEMPERATURE = float(os.getenv("LLM_TEMPERATURE", "0.7"))
    
    # Defaults
    DEFAULT_TONE = os.getenv("DEFAULT_TONE", "journalist")
    
    @classmethod
    def init_paths(cls):
        cls.STORAGE_PATH.mkdir(exist_ok=True, parents=True)
        cls.EXPORT_PATH.mkdir(exist_ok=True, parents=True)

# Usage
config = MemoirConfig()
config.init_paths()

manager = SessionManager(storage_path=config.STORAGE_PATH)
```

### Error Handling

```python
from typing import Optional

class MemoirError(Exception):
    """Base exception for MEMOIR"""
    pass

class SessionNotFoundError(MemoirError):
    """Session not found"""
    pass

class CompilationError(MemoirError):
    """Compilation failed"""
    pass

def safe_compile(session_id: str) -> Optional[str]:
    """Compile with error handling"""
    try:
        session = manager.get_session_by_id(session_id)
        if not session:
            raise SessionNotFoundError(f"Session {session_id} not found")
        
        narrative = compiler.compile_session(session, llm_callback=llm_callback)
        session.set_narrative(narrative)
        
        return narrative
    
    except SessionNotFoundError as e:
        print(f"Error: {e}")
        return None
    except Exception as e:
        print(f"Compilation error: {e}")
        raise CompilationError(f"Failed to compile: {e}")
```

### Logging

```python
import logging

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('memoir.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger('memoir')

# Use in code
logger.info(f"Created session {session.session_id}")
logger.info(f"Compiled chapter {session.chapter_number}")
logger.error(f"Failed to compile: {error}")
```

### API Wrapper (Flask)

```python
from flask import Flask, request, jsonify

app = Flask(__name__)
manager = SessionManager()
compiler = NarrativeCompiler()

@app.route('/sessions', methods=['POST'])
def create_session():
    data = request.json
    tone = TonePreset(data['tone'])
    session = manager.create_session(tone)
    return jsonify(session.to_dict())

@app.route('/sessions/<session_id>/memories', methods=['POST'])
def add_memory(session_id):
    data = request.json
    session = manager.get_session_by_id(session_id)
    if not session:
        return jsonify({"error": "Session not found"}), 404
    
    session.add_memory(data['memory'])
    manager._save_session(session)
    return jsonify(session.to_dict())

@app.route('/sessions/<session_id>/compile', methods=['POST'])
def compile_session(session_id):
    session = manager.get_session_by_id(session_id)
    if not session:
        return jsonify({"error": "Session not found"}), 404
    
    narrative = compiler.compile_session(session)
    session.set_narrative(narrative)
    manager._save_session(session)
    
    return jsonify({
        "session_id": session.session_id,
        "narrative": narrative
    })

if __name__ == '__main__':
    app.run(debug=True)
```

---

## Testing

### Unit Tests

```python
import pytest
from MEMOIR.core.tone_engine import ToneEngine, TonePreset

def test_tone_engine():
    engine = ToneEngine()
    engine.set_tone(TonePreset.JOURNALIST)
    
    profile = engine.get_tone_profile()
    assert profile.key == "journalist"
    assert len(profile.style_rules) > 0

def test_session_creation():
    manager = SessionManager()
    session = manager.create_session(TonePreset.AUTHENTIC)
    
    assert session.chapter_number == 1
    assert session.tone == "authentic"
    assert len(session.raw_memories) == 0
```

### Integration Tests

```python
def test_full_workflow():
    manager = SessionManager(Path("test_sessions"))
    compiler = NarrativeCompiler()
    
    # Create and populate
    session = manager.create_session(TonePreset.JOURNALIST)
    manager.add_memory("Test memory 1")
    manager.add_memory("Test memory 2")
    
    # Compile
    narrative = compiler.compile_session(session)
    session.set_narrative(narrative)
    
    # Verify
    assert session.narrative_text is not None
    assert len(session.raw_memories) == 2
    
    # Cleanup
    import shutil
    shutil.rmtree("test_sessions")
```

---

## Best Practices

1. **Always save after modifications**
   ```python
   session.add_memory("...")
   manager._save_session(session)  # Explicit save
   ```

2. **Use context managers for LLM connections**
   ```python
   with create_llm_adapter("openai") as adapter:
       # Use adapter
       pass
   ```

3. **Handle LLM rate limits**
   ```python
   import time
   
   def compile_with_retry(session, max_retries=3):
       for attempt in range(max_retries):
           try:
               return compiler.compile_session(session, llm_callback)
           except Exception as e:
               if attempt < max_retries - 1:
                   time.sleep(2 ** attempt)  # Exponential backoff
               else:
                   raise
   ```

4. **Validate before export**
   ```python
   if session.narrative_text is None:
       print("Warning: Session not compiled yet")
       narrative = compiler.compile_session(session)
       session.set_narrative(narrative)
   
   export = manager.export_session(session.session_id, "markdown")
   ```

---

## Troubleshooting

### Common Issues

**Import errors:**
```bash
export PYTHONPATH="${PYTHONPATH}:S:/Stack Template/Modules"
```

**LLM timeout:**
```python
adapter = create_llm_adapter(
    provider="openai",
    timeout=60  # Increase timeout
)
```

**Storage permission errors:**
```python
# Use absolute path with proper permissions
manager = SessionManager(Path.home() / "memoir_data")
```

---

**Need help? Check the [API Reference](API_REFERENCE.md) or run the [demos](examples/demo.py).**
