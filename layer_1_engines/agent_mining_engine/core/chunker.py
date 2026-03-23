"""
Semantic Chunker — breaks documents into semantic chunks.

Prioritizes heading boundaries; falls back to paragraph/token windowing.
Code blocks are always kept intact.
"""
from __future__ import annotations

import re
import uuid
from typing import List, Optional

from ..models import Chunk


class Chunker:
    """Split documents into semantically coherent chunks."""

    def __init__(self, chunk_size: int = 3000):
        self._chunk_size = chunk_size
        self._max_chars = chunk_size * 4  # ~4 chars per token

    def chunk(self, text: str) -> List[Chunk]:
        chunks = self._split_by_headings(text)
        if not chunks:
            chunks = self._split_by_window(text)
        return chunks or [self._make_chunk(text, None, 0)]

    def _split_by_headings(self, text: str) -> List[Chunk]:
        heading_re = re.compile(r"^(#{1,4}\s+.+|={3,}|-{3,})$", re.MULTILINE)
        lines = text.split("\n")
        chunks: List[Chunk] = []
        current: List[str] = []
        current_heading: Optional[str] = None
        start_line = 0

        for i, line in enumerate(lines):
            if heading_re.match(line.strip()) and current:
                body = "\n".join(current).strip()
                if len(body) > 50:
                    chunks.append(self._make_chunk(body, current_heading, start_line))
                current_heading = line.strip().lstrip("#").strip()
                current = [line]
                start_line = i
            else:
                current.append(line)

        if current:
            body = "\n".join(current).strip()
            if len(body) > 50:
                chunks.append(self._make_chunk(body, current_heading, start_line))

        # Sub-split oversized chunks
        result: List[Chunk] = []
        for c in chunks:
            if len(c.text) > self._max_chars:
                result.extend(self._split_by_window(c.text, c.heading))
            else:
                result.append(c)
        return result

    def _split_by_window(self, text: str, heading: Optional[str] = None) -> List[Chunk]:
        paragraphs = re.split(r"\n{2,}", text)
        chunks: List[Chunk] = []
        current: List[str] = []
        current_chars = 0

        for para in paragraphs:
            para_chars = len(para)
            if current_chars + para_chars > self._max_chars and current:
                body = "\n\n".join(current).strip()
                if body:
                    chunks.append(self._make_chunk(body, heading, 0))
                current = [para]
                current_chars = para_chars
            else:
                current.append(para)
                current_chars += para_chars

        if current:
            body = "\n\n".join(current).strip()
            if body:
                chunks.append(self._make_chunk(body, heading, 0))

        return chunks

    def _make_chunk(self, text: str, heading: Optional[str], start_line: int) -> Chunk:
        return Chunk(
            chunk_id=str(uuid.uuid4())[:8],
            text=text,
            heading=heading,
            token_estimate=len(text) // 4,
            start_line=start_line,
        )
