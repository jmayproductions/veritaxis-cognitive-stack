"""
Narrative Compiler - Compiles memories into finished narrative with tone application
"""

import asyncio
from typing import Dict, List, Optional
from pathlib import Path

from .tone_engine import ToneEngine, TonePreset
from .memory_processor import MemoryProcessor
from .session_manager import ChapterSession


class NarrativeCompiler:
    """
    Compiles raw memories into finished narratives with tone application
    """
    
    def __init__(self, tone_engine: Optional[ToneEngine] = None):
        """
        Initialize the narrative compiler
        
        Args:
            tone_engine: ToneEngine instance (creates new if not provided)
        """
        self.tone_engine = tone_engine or ToneEngine()
        self.memory_processor = MemoryProcessor()
    
    def compile_session(
        self, 
        session: ChapterSession,
        llm_callback: Optional[callable] = None
    ) -> str:
        """
        Compile a session's memories into narrative
        
        Args:
            session: ChapterSession with memories
            llm_callback: Optional async function to call LLM
            
        Returns:
            Compiled narrative text
        """
        if not session.raw_memories:
            raise ValueError("Session has no memories to compile")
        
        # Set tone
        tone = TonePreset(session.tone)
        self.tone_engine.set_tone(tone)
        
        # Generate narrative prompt
        tone_prompt = self.tone_engine.generate_tone_prompt()
        memory_prompt = self.memory_processor.generate_narrative_prompt(
            session.raw_memories,
            tone.value
        )
        
        full_prompt = f"{tone_prompt}\n\n{memory_prompt}"
        
        # If LLM callback provided, use it
        if llm_callback:
            if asyncio.iscoroutinefunction(llm_callback):
                # Async callback
                loop = asyncio.get_event_loop()
                narrative = loop.run_until_complete(llm_callback(full_prompt))
            else:
                # Sync callback
                narrative = llm_callback(full_prompt)
        else:
            # Fallback: simple compilation without LLM
            narrative = self._simple_compile(session.raw_memories, tone)
        
        return narrative
    
    def _simple_compile(self, memories: List[str], tone: TonePreset) -> str:
        """
        Simple compilation without LLM (fallback)
        
        Args:
            memories: Raw memory texts
            tone: Tone preset
            
        Returns:
            Basic narrative compilation
        """
        profile = self.tone_engine.get_tone_profile(tone)
        
        narrative = f"[{profile.title}]\n\n"
        
        # Join memories with appropriate connectors based on tone
        if tone == TonePreset.JOURNALIST:
            narrative += ". ".join(memories) + "."
        elif tone == TonePreset.INVESTIGATOR:
            narrative += " — ".join(memories) + "."
        elif tone == TonePreset.SPOOK:
            narrative += "\n\n".join(memories)
        elif tone == TonePreset.DIPLOMAT:
            narrative += "; ".join(memories) + "."
        else:  # AUTHENTIC
            narrative += "\n".join(memories)
        
        return narrative
    
    def generate_title(
        self, 
        narrative: str, 
        session: ChapterSession,
        llm_callback: Optional[callable] = None
    ) -> str:
        """
        Generate a title for the chapter
        
        Args:
            narrative: Compiled narrative text
            session: ChapterSession
            llm_callback: Optional LLM callback
            
        Returns:
            Generated title
        """
        if llm_callback:
            title_prompt = f"""Generate a concise, evocative title (3-7 words) for this memoir chapter.
Style: {session.tone}

Narrative:
{narrative[:500]}...

Title:"""
            
            if asyncio.iscoroutinefunction(llm_callback):
                loop = asyncio.get_event_loop()
                title = loop.run_until_complete(llm_callback(title_prompt))
            else:
                title = llm_callback(title_prompt)
        else:
            # Fallback title
            title = f"Chapter {session.chapter_number}"
        
        return title.strip().strip('"').strip("'")
    
    def add_reflection(
        self,
        narrative: str,
        tone: TonePreset,
        llm_callback: Optional[callable] = None
    ) -> str:
        """
        Add a reflective closing line to the narrative
        
        Args:
            narrative: Compiled narrative
            tone: Tone preset
            llm_callback: Optional LLM callback
            
        Returns:
            Narrative with reflection added
        """
        if llm_callback:
            reflection_prompt = f"""Generate a single reflective closing line (one sentence) for this memoir passage.
Style: {tone.value}
The line should land quietly but with impact.

Narrative:
{narrative}

Closing line:"""
            
            if asyncio.iscoroutinefunction(llm_callback):
                loop = asyncio.get_event_loop()
                reflection = loop.run_until_complete(llm_callback(reflection_prompt))
            else:
                reflection = llm_callback(reflection_prompt)
            
            return f"{narrative}\n\n{reflection.strip()}"
        else:
            # No reflection added in fallback mode
            return narrative
    
    def compile_book(
        self,
        sessions: List[ChapterSession],
        output_path: Path,
        format: str = "markdown",
        include_metadata: bool = True
    ) -> Path:
        """
        Compile multiple sessions into a complete book
        
        Args:
            sessions: List of ChapterSession objects
            output_path: Path for output file
            format: Output format (markdown, txt, html)
            include_metadata: Include session metadata
            
        Returns:
            Path to generated file
        """
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        if format == "markdown":
            content = self._compile_markdown(sessions, include_metadata)
        elif format == "txt":
            content = self._compile_txt(sessions, include_metadata)
        elif format == "html":
            content = self._compile_html(sessions, include_metadata)
        else:
            raise ValueError(f"Unsupported format: {format}")
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(content)
        
        return output_path
    
    def _compile_markdown(self, sessions: List[ChapterSession], include_metadata: bool) -> str:
        """Compile to Markdown format"""
        content = "# Memoir\n\n"
        content += f"*{len(sessions)} Chapters*\n\n"
        content += "---\n\n"
        
        for session in sorted(sessions, key=lambda s: s.chapter_number):
            content += f"## {session.title or f'Chapter {session.chapter_number}'}\n\n"
            
            if include_metadata:
                content += f"*Tone: {session.tone} | Created: {session.created_at[:10]}*\n\n"
            
            if session.narrative_text:
                content += session.narrative_text + "\n\n"
            else:
                content += "*[No narrative compiled]*\n\n"
            
            content += "---\n\n"
        
        return content
    
    def _compile_txt(self, sessions: List[ChapterSession], include_metadata: bool) -> str:
        """Compile to plain text format"""
        content = "MEMOIR\n"
        content += "=" * 60 + "\n\n"
        
        for session in sorted(sessions, key=lambda s: s.chapter_number):
            content += f"\n{session.title or f'Chapter {session.chapter_number}'}\n"
            content += "-" * 60 + "\n\n"
            
            if include_metadata:
                content += f"Tone: {session.tone}\n"
                content += f"Date: {session.created_at[:10]}\n\n"
            
            if session.narrative_text:
                content += session.narrative_text + "\n\n"
            else:
                content += "[No narrative compiled]\n\n"
        
        return content
    
    def _compile_html(self, sessions: List[ChapterSession], include_metadata: bool) -> str:
        """Compile to HTML format"""
        content = """<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>Memoir</title>
    <style>
        body { font-family: Georgia, serif; max-width: 800px; margin: 50px auto; line-height: 1.6; }
        h1 { text-align: center; }
        h2 { margin-top: 3em; }
        .metadata { color: #666; font-style: italic; font-size: 0.9em; }
        .chapter { margin-bottom: 3em; }
        hr { margin: 3em 0; border: none; border-top: 1px solid #ccc; }
    </style>
</head>
<body>
    <h1>Memoir</h1>
    <p style="text-align: center;"><em>{} Chapters</em></p>
    <hr>
""".format(len(sessions))
        
        for session in sorted(sessions, key=lambda s: s.chapter_number):
            content += f'    <div class="chapter">\n'
            content += f'        <h2>{session.title or f"Chapter {session.chapter_number}"}</h2>\n'
            
            if include_metadata:
                content += f'        <p class="metadata">Tone: {session.tone} | Created: {session.created_at[:10]}</p>\n'
            
            if session.narrative_text:
                # Convert paragraphs
                paragraphs = session.narrative_text.split('\n\n')
                for para in paragraphs:
                    if para.strip():
                        content += f'        <p>{para.strip()}</p>\n'
            else:
                content += '        <p><em>[No narrative compiled]</em></p>\n'
            
            content += '    </div>\n    <hr>\n'
        
        content += """</body>
</html>"""
        
        return content
    
    def validate_narrative(self, narrative: str, tone: TonePreset) -> Dict:
        """
        Validate narrative against tone rules
        
        Args:
            narrative: Compiled narrative text
            tone: Tone preset used
            
        Returns:
            Validation results
        """
        return self.tone_engine.validate_tone_application(narrative, tone)
