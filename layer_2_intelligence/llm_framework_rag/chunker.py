"""
Text Chunker - Document Chunking Strategies for RAG.

Provides multiple chunking strategies:
- Fixed size with overlap
- Sentence-based
- Paragraph-based
- Semantic chunking
- Recursive splitting

Extracted from: llm_logic/text_splitting.py, llm_logic/pdf_enhanced_workflows.py
"""

from __future__ import annotations

import logging
import re
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Callable, Dict, List, Optional

logger = logging.getLogger(__name__)


class ChunkingStrategy(Enum):
    """Available chunking strategies."""
    
    FIXED = "fixed"              # Fixed size chunks
    SENTENCE = "sentence"        # Sentence-based chunks
    PARAGRAPH = "paragraph"      # Paragraph-based chunks
    RECURSIVE = "recursive"      # Recursive splitting
    SEMANTIC = "semantic"        # Semantic similarity-based


@dataclass
class Chunk:
    """A chunk of text from a document."""
    
    content: str
    index: int
    start_char: int
    end_char: int
    
    # Source information
    source: Optional[str] = None
    page: Optional[int] = None
    
    # Metadata
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    # Token count (if computed)
    token_count: Optional[int] = None
    
    def __len__(self) -> int:
        return len(self.content)


@dataclass
class ChunkerConfig:
    """Configuration for text chunking."""
    
    strategy: ChunkingStrategy = ChunkingStrategy.RECURSIVE
    chunk_size: int = 1000       # Target chunk size in characters
    chunk_overlap: int = 200     # Overlap between chunks
    min_chunk_size: int = 100    # Minimum chunk size
    
    # Separators for recursive splitting (in priority order)
    separators: List[str] = field(default_factory=lambda: [
        "\n\n",      # Double newline (paragraphs)
        "\n",        # Single newline
        ". ",        # Sentence end
        "! ",        # Exclamation
        "? ",        # Question
        "; ",        # Semicolon
        ", ",        # Comma
        " ",         # Space
    ])
    
    # For semantic chunking
    similarity_threshold: float = 0.8


class TextChunker:
    """
    Split text into chunks for RAG processing.
    
    Supports multiple chunking strategies with configurable
    parameters for chunk size, overlap, and splitting logic.
    
    Example:
        chunker = TextChunker(config=ChunkerConfig(
            strategy=ChunkingStrategy.RECURSIVE,
            chunk_size=1000,
            chunk_overlap=200,
        ))
        
        chunks = chunker.chunk(document_text, source="manual.pdf")
        
        for chunk in chunks:
            print(f"Chunk {chunk.index}: {len(chunk)} chars")
    """
    
    def __init__(
        self,
        config: Optional[ChunkerConfig] = None,
    ):
        self.config = config or ChunkerConfig()
        
        # Sentence tokenizer pattern
        self._sentence_pattern = re.compile(
            r'(?<=[.!?])\s+(?=[A-Z])|(?<=[.!?])\s*\n'
        )
        
        logger.info(
            f"TextChunker initialized (strategy: {self.config.strategy.value}, "
            f"size: {self.config.chunk_size})"
        )
    
    def chunk(
        self,
        text: str,
        source: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> List[Chunk]:
        """
        Split text into chunks.
        
        Args:
            text: Text to chunk
            source: Source document identifier
            metadata: Metadata to attach to all chunks
        
        Returns:
            List of Chunk objects
        """
        if not text or not text.strip():
            return []
        
        strategy = self.config.strategy
        
        if strategy == ChunkingStrategy.FIXED:
            chunks = self._fixed_chunk(text)
        elif strategy == ChunkingStrategy.SENTENCE:
            chunks = self._sentence_chunk(text)
        elif strategy == ChunkingStrategy.PARAGRAPH:
            chunks = self._paragraph_chunk(text)
        elif strategy == ChunkingStrategy.RECURSIVE:
            chunks = self._recursive_chunk(text)
        elif strategy == ChunkingStrategy.SEMANTIC:
            chunks = self._semantic_chunk(text)
        else:
            chunks = self._recursive_chunk(text)
        
        # Assign metadata
        for chunk in chunks:
            chunk.source = source
            if metadata:
                chunk.metadata.update(metadata)
        
        logger.debug(f"Created {len(chunks)} chunks from {len(text)} chars")
        return chunks
    
    def _fixed_chunk(self, text: str) -> List[Chunk]:
        """Fixed-size chunking with overlap."""
        chunks = []
        start = 0
        chunk_index = 0
        
        while start < len(text):
            end = start + self.config.chunk_size
            
            # Find a good break point near the end
            if end < len(text):
                # Look for whitespace to break on
                for i in range(min(50, end - start)):
                    if text[end - i] in ' \n\t':
                        end = end - i + 1
                        break
            
            content = text[start:end].strip()
            
            if len(content) >= self.config.min_chunk_size:
                chunks.append(Chunk(
                    content=content,
                    index=chunk_index,
                    start_char=start,
                    end_char=end,
                ))
                chunk_index += 1
            
            # Move start with overlap
            start = end - self.config.chunk_overlap
            if start <= chunks[-1].start_char if chunks else 0:
                start = end  # Prevent infinite loop
        
        return chunks
    
    def _sentence_chunk(self, text: str) -> List[Chunk]:
        """Chunk by sentences, combining until size limit."""
        # Split into sentences
        sentences = self._sentence_pattern.split(text)
        sentences = [s.strip() for s in sentences if s.strip()]
        
        chunks = []
        current_chunk = []
        current_length = 0
        start_char = 0
        chunk_index = 0
        
        for sentence in sentences:
            sentence_len = len(sentence)
            
            if current_length + sentence_len > self.config.chunk_size and current_chunk:
                # Save current chunk
                content = ' '.join(current_chunk)
                chunks.append(Chunk(
                    content=content,
                    index=chunk_index,
                    start_char=start_char,
                    end_char=start_char + len(content),
                ))
                chunk_index += 1
                
                # Start new chunk with overlap
                overlap_sentences = []
                overlap_length = 0
                for s in reversed(current_chunk):
                    if overlap_length + len(s) > self.config.chunk_overlap:
                        break
                    overlap_sentences.insert(0, s)
                    overlap_length += len(s) + 1
                
                current_chunk = overlap_sentences
                current_length = overlap_length
                start_char = start_char + len(content) - overlap_length
            
            current_chunk.append(sentence)
            current_length += sentence_len + 1
        
        # Don't forget the last chunk
        if current_chunk:
            content = ' '.join(current_chunk)
            if len(content) >= self.config.min_chunk_size:
                chunks.append(Chunk(
                    content=content,
                    index=chunk_index,
                    start_char=start_char,
                    end_char=start_char + len(content),
                ))
        
        return chunks
    
    def _paragraph_chunk(self, text: str) -> List[Chunk]:
        """Chunk by paragraphs, combining small ones."""
        # Split by double newlines
        paragraphs = re.split(r'\n\s*\n', text)
        paragraphs = [p.strip() for p in paragraphs if p.strip()]
        
        chunks = []
        current_chunk = []
        current_length = 0
        start_char = 0
        chunk_index = 0
        char_pos = 0
        
        for para in paragraphs:
            para_len = len(para)
            
            # If single paragraph exceeds limit, split it
            if para_len > self.config.chunk_size:
                # Save current chunk first
                if current_chunk:
                    content = '\n\n'.join(current_chunk)
                    chunks.append(Chunk(
                        content=content,
                        index=chunk_index,
                        start_char=start_char,
                        end_char=start_char + len(content),
                    ))
                    chunk_index += 1
                    current_chunk = []
                    current_length = 0
                
                # Split large paragraph recursively
                sub_chunks = self._recursive_chunk(para)
                for sub in sub_chunks:
                    sub.index = chunk_index
                    sub.start_char += char_pos
                    sub.end_char += char_pos
                    chunks.append(sub)
                    chunk_index += 1
            
            elif current_length + para_len > self.config.chunk_size and current_chunk:
                # Save current chunk
                content = '\n\n'.join(current_chunk)
                chunks.append(Chunk(
                    content=content,
                    index=chunk_index,
                    start_char=start_char,
                    end_char=start_char + len(content),
                ))
                chunk_index += 1
                
                current_chunk = [para]
                current_length = para_len
                start_char = char_pos
            
            else:
                current_chunk.append(para)
                current_length += para_len + 2
            
            char_pos += para_len + 2
        
        # Last chunk
        if current_chunk:
            content = '\n\n'.join(current_chunk)
            if len(content) >= self.config.min_chunk_size:
                chunks.append(Chunk(
                    content=content,
                    index=chunk_index,
                    start_char=start_char,
                    end_char=start_char + len(content),
                ))
        
        return chunks
    
    def _recursive_chunk(
        self,
        text: str,
        separators: Optional[List[str]] = None,
    ) -> List[Chunk]:
        """
        Recursively split text using decreasing separator hierarchy.
        
        This is the most robust chunking strategy, as it tries to split
        on natural boundaries (paragraphs, sentences, etc.) before
        falling back to character splits.
        """
        separators = separators or list(self.config.separators)
        
        chunks = []
        self._recursive_split(
            text=text,
            separators=separators,
            chunks=chunks,
            start_offset=0,
        )
        
        # Assign indices
        for i, chunk in enumerate(chunks):
            chunk.index = i
        
        return chunks
    
    def _recursive_split(
        self,
        text: str,
        separators: List[str],
        chunks: List[Chunk],
        start_offset: int,
    ) -> None:
        """Recursive helper for splitting."""
        if len(text) <= self.config.chunk_size:
            if len(text) >= self.config.min_chunk_size:
                chunks.append(Chunk(
                    content=text.strip(),
                    index=0,  # Will be set later
                    start_char=start_offset,
                    end_char=start_offset + len(text),
                ))
            return
        
        if not separators:
            # No more separators, force split at chunk_size
            self._force_split(text, chunks, start_offset)
            return
        
        separator = separators[0]
        remaining_separators = separators[1:]
        
        # Split on current separator
        parts = text.split(separator)
        
        if len(parts) == 1:
            # Separator not found, try next one
            self._recursive_split(text, remaining_separators, chunks, start_offset)
            return
        
        # Combine parts into chunks
        current_part = ""
        current_offset = start_offset
        
        for i, part in enumerate(parts):
            part_with_sep = part + (separator if i < len(parts) - 1 else "")
            
            if len(current_part) + len(part_with_sep) <= self.config.chunk_size:
                current_part += part_with_sep
            else:
                # Process current accumulated text
                if current_part:
                    if len(current_part) > self.config.chunk_size:
                        self._recursive_split(
                            current_part,
                            remaining_separators,
                            chunks,
                            current_offset,
                        )
                    elif len(current_part) >= self.config.min_chunk_size:
                        chunks.append(Chunk(
                            content=current_part.strip(),
                            index=0,
                            start_char=current_offset,
                            end_char=current_offset + len(current_part),
                        ))
                
                current_offset += len(current_part)
                current_part = part_with_sep
        
        # Handle remaining text
        if current_part:
            if len(current_part) > self.config.chunk_size:
                self._recursive_split(
                    current_part,
                    remaining_separators,
                    chunks,
                    current_offset,
                )
            elif len(current_part) >= self.config.min_chunk_size:
                chunks.append(Chunk(
                    content=current_part.strip(),
                    index=0,
                    start_char=current_offset,
                    end_char=current_offset + len(current_part),
                ))
    
    def _force_split(
        self,
        text: str,
        chunks: List[Chunk],
        start_offset: int,
    ) -> None:
        """Force split at chunk_size boundaries."""
        start = 0
        while start < len(text):
            end = min(start + self.config.chunk_size, len(text))
            content = text[start:end].strip()
            
            if len(content) >= self.config.min_chunk_size:
                chunks.append(Chunk(
                    content=content,
                    index=0,
                    start_char=start_offset + start,
                    end_char=start_offset + end,
                ))
            
            start = end - self.config.chunk_overlap
            if start <= 0:
                start = end
    
    def _semantic_chunk(self, text: str) -> List[Chunk]:
        """
        Chunk based on semantic similarity.
        
        Groups sentences that are semantically similar together.
        Requires an embedding manager for similarity computation.
        
        Falls back to recursive chunking if embeddings not available.
        """
        # For now, fall back to sentence chunking
        # Full implementation would use embeddings
        logger.warning(
            "Semantic chunking requires embeddings, falling back to sentence chunking"
        )
        return self._sentence_chunk(text)
    
    def chunk_documents(
        self,
        documents: List[Dict[str, Any]],
        content_key: str = "content",
        id_key: str = "id",
    ) -> List[Chunk]:
        """
        Chunk multiple documents.
        
        Args:
            documents: List of document dictionaries
            content_key: Key for content in each document
            id_key: Key for document ID
        
        Returns:
            List of all chunks from all documents
        """
        all_chunks = []
        
        for doc in documents:
            content = doc.get(content_key, "")
            source = doc.get(id_key, doc.get("source", "unknown"))
            
            # Extract metadata (excluding content and id)
            metadata = {
                k: v for k, v in doc.items()
                if k not in (content_key, id_key)
            }
            
            chunks = self.chunk(content, source=source, metadata=metadata)
            all_chunks.extend(chunks)
        
        # Re-index all chunks globally
        for i, chunk in enumerate(all_chunks):
            chunk.index = i
        
        return all_chunks


__all__ = [
    "TextChunker",
    "ChunkingStrategy",
    "ChunkerConfig",
    "Chunk",
]
