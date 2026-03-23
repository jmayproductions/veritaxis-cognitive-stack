"""
Narrative Compiler — compiles memories into finished narrative with tone application.
Ported from Parmenion/Agents/MEMOIR/core/narrative_compiler.py
"""

import asyncio
from typing import Dict, List, Optional
from pathlib import Path

from .tone_engine import ToneEngine, TonePreset
from .memory_processor import MemoryProcessor
from .session_manager import ChapterSession


class NarrativeCompiler:
    """Compiles raw memories into finished narratives with tone application."""

    def __init__(self, tone_engine: Optional[ToneEngine] = None):
        self.tone_engine = tone_engine or ToneEngine()
        self.memory_processor = MemoryProcessor()

    def compile_session(self, session: ChapterSession, llm_callback=None) -> str:
        if not session.raw_memories:
            raise ValueError("Session has no memories to compile")

        tone = TonePreset(session.tone)
        self.tone_engine.set_tone(tone)

        tone_prompt = self.tone_engine.generate_tone_prompt()
        memory_prompt = self.memory_processor.generate_narrative_prompt(
            session.raw_memories, tone.value
        )
        full_prompt = f"{tone_prompt}\n\n{memory_prompt}"

        if llm_callback:
            if asyncio.iscoroutinefunction(llm_callback):
                loop = asyncio.get_event_loop()
                narrative = loop.run_until_complete(llm_callback(full_prompt))
            else:
                narrative = llm_callback(full_prompt)
        else:
            narrative = self._simple_compile(session.raw_memories, tone)

        return narrative

    def _simple_compile(self, memories: List[str], tone: TonePreset) -> str:
        profile = self.tone_engine.get_tone_profile(tone)
        narrative = f"[{profile.title}]\n\n"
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

    def generate_title(self, narrative: str, session: ChapterSession, llm_callback=None) -> str:
        if llm_callback:
            title_prompt = (
                f"Generate a concise, evocative title (3-7 words) for this memoir chapter.\n"
                f"Style: {session.tone}\n\nNarrative:\n{narrative[:500]}...\n\nTitle:"
            )
            if asyncio.iscoroutinefunction(llm_callback):
                loop = asyncio.get_event_loop()
                title = loop.run_until_complete(llm_callback(title_prompt))
            else:
                title = llm_callback(title_prompt)
        else:
            title = f"Chapter {session.chapter_number}"
        return title.strip().strip('"').strip("'")

    def add_reflection(self, narrative: str, tone: TonePreset, llm_callback=None) -> str:
        if llm_callback:
            reflection_prompt = (
                f"Generate a single reflective closing line (one sentence) for this memoir passage.\n"
                f"Style: {tone.value}\n\nNarrative:\n{narrative}\n\nClosing line:"
            )
            if asyncio.iscoroutinefunction(llm_callback):
                loop = asyncio.get_event_loop()
                reflection = loop.run_until_complete(llm_callback(reflection_prompt))
            else:
                reflection = llm_callback(reflection_prompt)
            return f"{narrative}\n\n{reflection.strip()}"
        return narrative

    def compile_book(
        self,
        sessions: List[ChapterSession],
        output_path: Path,
        format: str = "markdown",
        include_metadata: bool = True,
    ) -> Path:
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

        with open(output_path, "w", encoding="utf-8") as f:
            f.write(content)
        return output_path

    def _compile_markdown(self, sessions: List[ChapterSession], include_metadata: bool) -> str:
        content = f"# Memoir\n\n*{len(sessions)} Chapters*\n\n---\n\n"
        for session in sorted(sessions, key=lambda s: s.chapter_number):
            content += f"## {session.title or f'Chapter {session.chapter_number}'}\n\n"
            if include_metadata:
                content += f"*Tone: {session.tone} | Created: {session.created_at[:10]}*\n\n"
            content += (session.narrative_text + "\n\n") if session.narrative_text else "*[No narrative compiled]*\n\n"
            content += "---\n\n"
        return content

    def _compile_txt(self, sessions: List[ChapterSession], include_metadata: bool) -> str:
        content = "MEMOIR\n" + "=" * 60 + "\n\n"
        for session in sorted(sessions, key=lambda s: s.chapter_number):
            content += f"\n{session.title or f'Chapter {session.chapter_number}'}\n" + "-" * 60 + "\n\n"
            if include_metadata:
                content += f"Tone: {session.tone}\nDate: {session.created_at[:10]}\n\n"
            content += (session.narrative_text + "\n\n") if session.narrative_text else "[No narrative compiled]\n\n"
        return content

    def _compile_html(self, sessions: List[ChapterSession], include_metadata: bool) -> str:
        content = """<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>Memoir</title>
    <style>
        body {{ font-family: Georgia, serif; max-width: 800px; margin: 50px auto; line-height: 1.6; }}
        h1 {{ text-align: center; }}
        h2 {{ margin-top: 3em; }}
        .metadata {{ color: #666; font-style: italic; font-size: 0.9em; }}
        .chapter {{ margin-bottom: 3em; }}
        hr {{ margin: 3em 0; border: none; border-top: 1px solid #ccc; }}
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
                for para in session.narrative_text.split("\n\n"):
                    if para.strip():
                        content += f"        <p>{para.strip()}</p>\n"
            else:
                content += "        <p><em>[No narrative compiled]</em></p>\n"
            content += "    </div>\n    <hr>\n"
        content += "</body>\n</html>"
        return content

    def validate_narrative(self, narrative: str, tone: TonePreset) -> Dict:
        return self.tone_engine.validate_tone_application(narrative, tone)
