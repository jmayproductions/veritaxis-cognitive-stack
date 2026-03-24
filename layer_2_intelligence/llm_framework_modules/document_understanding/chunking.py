"""
Semantic Chunking Implementation

Provides context-aware document chunking with multiple strategies.
"""

from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any
from enum import Enum
import re


class ChunkingStrategy(Enum):
    """Strategies for chunking documents"""
    FIXED_SIZE = "fixed_size"  # Fixed token count
    SENTENCE = "sentence"  # Sentence boundaries
    PARAGRAPH = "paragraph"  # Paragraph boundaries
    SEMANTIC = "semantic"  # Semantic similarity
    STRUCTURE = "structure"  # Document structure (headings, etc.)
    HYBRID = "hybrid"  # Combined approach (recommended)


class OverlapStrategy(Enum):
    """Strategies for chunk overlap"""
    FIXED = "fixed"  # Fixed number of tokens
    SENTENCE = "sentence"  # Complete sentences
    SLIDING_WINDOW = "sliding_window"  # Moving window
    SEMANTIC = "semantic"  # Semantically relevant overlap


@dataclass
class ChunkMetadata:
    """Metadata for a chunk"""
    chunk_id: int = 0
    heading: Optional[str] = None  # Parent heading
    level: int = 0  # Heading level (0 = no heading)
    element_type: Optional[str] = None  # 'text', 'code', 'list', 'table'
    start_line: int = 0
    end_line: int = 0
    quality_score: float = 0.0
    entities: List[str] = field(default_factory=list)
    keywords: List[str] = field(default_factory=list)
    parent_chunk_id: Optional[int] = None
    children_chunk_ids: List[int] = field(default_factory=list)


@dataclass
class Chunk:
    """
    A chunk of document content.
    
    Represents a semantically meaningful piece of a document.
    """
    content: str
    start_char: int
    end_char: int
    metadata: ChunkMetadata = field(default_factory=ChunkMetadata)
    
    @property
    def token_count(self) -> int:
        """Estimate token count"""
        return len(self.content) // 4
    
    @property
    def char_count(self) -> int:
        """Get character count"""
        return len(self.content)
    
    @property
    def word_count(self) -> int:
        """Get word count"""
        return len(self.content.split())
    
    def __len__(self) -> int:
        """Get character length"""
        return len(self.content)


class SemanticChunker:
    """
    Semantic chunker that creates context-aware chunks.
    
    Unlike simple fixed-size chunking, this preserves:
    - Sentence boundaries
    - Paragraph structure
    - Heading hierarchy
    - Code blocks
    - Lists and tables
    """
    
    def __init__(self, config: 'ProcessingConfig'):
        """
        Initialize semantic chunker.
        
        Args:
            config: Processing configuration
        """
        self.config = config
    
    def chunk(
        self,
        document: 'Document',
        structure: Optional['DocumentStructure'] = None,
        hierarchy: Optional['DocumentTree'] = None
    ) -> List[Chunk]:
        """
        Chunk document semantically.
        
        Args:
            document: Document to chunk
            structure: Document structure (optional)
            hierarchy: Document hierarchy (optional)
            
        Returns:
            List of semantic chunks
        """
        if structure and self.config.preserve_structure:
            return self._chunk_with_structure(document, structure, hierarchy)
        elif self.config.semantic_splitting:
            return self._chunk_semantic(document.content)
        else:
            return self._chunk_simple(document.content)
    
    def _chunk_with_structure(
        self,
        document: 'Document',
        structure: 'DocumentStructure',
        hierarchy: Optional['DocumentTree']
    ) -> List[Chunk]:
        """Chunk while preserving document structure"""
        chunks = []
        current_heading = None
        current_level = 0
        chunk_id = 0
        
        for element in structure.elements:
            if element.type == 'heading':
                current_heading = element.content
                current_level = element.metadata.get('level', 0)
            
            # Create chunks for this element
            element_chunks = self._chunk_element(
                element,
                current_heading,
                current_level,
                chunk_id
            )
            
            chunks.extend(element_chunks)
            chunk_id += len(element_chunks)
        
        return chunks
    
    def _chunk_element(
        self,
        element: 'StructureElement',
        heading: Optional[str],
        level: int,
        start_id: int
    ) -> List[Chunk]:
        """Chunk a single structure element"""
        chunks = []
        content = element.content
        
        # Special handling for code blocks and tables
        if element.type in ['code', 'table']:
            # Keep as single chunk if possible
            if len(content) // 4 <= self.config.max_chunk_size:
                chunk = Chunk(
                    content=content,
                    start_char=element.start_char,
                    end_char=element.end_char,
                    metadata=ChunkMetadata(
                        chunk_id=start_id,
                        heading=heading,
                        level=level,
                        element_type=element.type,
                        quality_score=1.0  # Complete element = high quality
                    )
                )
                return [chunk]
        
        # For text, use semantic chunking
        text_chunks = self._chunk_semantic(content)
        
        # Add metadata
        for i, text_chunk in enumerate(text_chunks):
            text_chunk.metadata.chunk_id = start_id + i
            text_chunk.metadata.heading = heading
            text_chunk.metadata.level = level
            text_chunk.metadata.element_type = element.type
            chunks.append(text_chunk)
        
        return chunks
    
    def _chunk_semantic(self, text: str) -> List[Chunk]:
        """Chunk text at semantic boundaries (sentences, paragraphs)"""
        chunks = []
        
        # Split into sentences
        sentences = self._split_sentences(text)
        
        current_chunk = []
        current_size = 0
        start_char = 0
        
        for sentence in sentences:
            sentence_tokens = len(sentence) // 4
            
            # Check if adding this sentence would exceed max size
            if current_size + sentence_tokens > self.config.max_chunk_size and current_chunk:
                # Create chunk from accumulated sentences
                chunk_text = ' '.join(current_chunk)
                chunks.append(Chunk(
                    content=chunk_text,
                    start_char=start_char,
                    end_char=start_char + len(chunk_text)
                ))
                
                # Start new chunk with overlap
                overlap_sentences = self._get_overlap_sentences(
                    current_chunk,
                    self.config.chunk_overlap
                )
                current_chunk = overlap_sentences
                current_size = sum(len(s) // 4 for s in current_chunk)
                start_char += len(chunk_text) - sum(len(s) for s in overlap_sentences)
            
            current_chunk.append(sentence)
            current_size += sentence_tokens
        
        # Add remaining chunk
        if current_chunk:
            chunk_text = ' '.join(current_chunk)
            chunks.append(Chunk(
                content=chunk_text,
                start_char=start_char,
                end_char=start_char + len(chunk_text)
            ))
        
        return chunks
    
    def _chunk_simple(self, text: str) -> List[Chunk]:
        """Simple fixed-size chunking (fallback)"""
        return self.chunk_simple(text)
    
    def chunk_simple(self, text: str) -> List[Chunk]:
        """
        Simple chunking without structure awareness.
        
        Args:
            text: Text to chunk
            
        Returns:
            List of fixed-size chunks
        """
        chunks = []
        chunk_size_chars = self.config.chunk_size * 4  # Rough token->char conversion
        overlap_chars = self.config.chunk_overlap * 4
        
        start = 0
        chunk_id = 0
        
        while start < len(text):
            end = min(start + chunk_size_chars, len(text))
            
            # Try to break at sentence boundary
            if self.config.sentence_aware and end < len(text):
                # Look for sentence ending
                last_period = text.rfind('.', start, end)
                last_newline = text.rfind('\n', start, end)
                break_point = max(last_period, last_newline)
                
                if break_point > start:
                    end = break_point + 1
            
            chunk_text = text[start:end].strip()
            
            if chunk_text:
                chunk = Chunk(
                    content=chunk_text,
                    start_char=start,
                    end_char=end,
                    metadata=ChunkMetadata(chunk_id=chunk_id)
                )
                chunks.append(chunk)
                chunk_id += 1
            
            # Move to next chunk with overlap
            start = end - overlap_chars
        
        return chunks
    
    def _split_sentences(self, text: str) -> List[str]:
        """
        Split text into sentences.
        
        Handles common abbreviations and edge cases.
        """
        # Simple sentence splitter
        # In production, use spaCy or NLTK for better accuracy
        
        # Handle common abbreviations
        text = text.replace('Dr.', 'Dr<period>')
        text = text.replace('Mr.', 'Mr<period>')
        text = text.replace('Mrs.', 'Mrs<period>')
        text = text.replace('Ms.', 'Ms<period>')
        text = text.replace('e.g.', 'e<period>g<period>')
        text = text.replace('i.e.', 'i<period>e<period>')
        text = text.replace('etc.', 'etc<period>')
        
        # Split on sentence endings
        sentences = re.split(r'(?<=[.!?])\s+', text)
        
        # Restore abbreviations
        sentences = [
            s.replace('<period>', '.')
            for s in sentences
            if s.strip()
        ]
        
        return sentences
    
    def _get_overlap_sentences(
        self,
        sentences: List[str],
        overlap_tokens: int
    ) -> List[str]:
        """Get sentences for overlap"""
        overlap_sentences = []
        current_tokens = 0
        
        # Take sentences from the end until we reach overlap size
        for sentence in reversed(sentences):
            sentence_tokens = len(sentence) // 4
            if current_tokens + sentence_tokens <= overlap_tokens:
                overlap_sentences.insert(0, sentence)
                current_tokens += sentence_tokens
            else:
                break
        
        return overlap_sentences
    
    def rechunk(
        self,
        chunks: List[Chunk],
        target_size: int
    ) -> List[Chunk]:
        """
        Re-chunk existing chunks to different size.
        
        Args:
            chunks: Existing chunks
            target_size: New target size
            
        Returns:
            Re-chunked list
        """
        # Merge all chunks back to text
        full_text = ' '.join(chunk.content for chunk in chunks)
        
        # Re-chunk with new size
        old_size = self.config.chunk_size
        self.config.chunk_size = target_size
        new_chunks = self.chunk_simple(full_text)
        self.config.chunk_size = old_size
        
        return new_chunks
    
    def merge_small_chunks(
        self,
        chunks: List[Chunk],
        min_size: int = 100
    ) -> List[Chunk]:
        """
        Merge chunks smaller than minimum size.
        
        Args:
            chunks: Chunks to process
            min_size: Minimum chunk size in tokens
            
        Returns:
            Merged chunks
        """
        if not chunks:
            return []
        
        merged = []
        current_merge = []
        current_size = 0
        
        for chunk in chunks:
            chunk_size = chunk.token_count
            
            if chunk_size < min_size:
                # Small chunk - add to merge buffer
                current_merge.append(chunk)
                current_size += chunk_size
                
                # If merged size is good, commit
                if current_size >= min_size:
                    merged_chunk = self._merge_chunks(current_merge)
                    merged.append(merged_chunk)
                    current_merge = []
                    current_size = 0
            else:
                # Normal chunk
                if current_merge:
                    # Commit any pending merge
                    merged_chunk = self._merge_chunks(current_merge)
                    merged.append(merged_chunk)
                    current_merge = []
                    current_size = 0
                
                merged.append(chunk)
        
        # Handle remaining merge buffer
        if current_merge:
            if merged:
                # Merge with last chunk
                last = merged.pop()
                current_merge.insert(0, last)
            merged_chunk = self._merge_chunks(current_merge)
            merged.append(merged_chunk)
        
        return merged
    
    def _merge_chunks(self, chunks: List[Chunk]) -> Chunk:
        """Merge multiple chunks into one"""
        if len(chunks) == 1:
            return chunks[0]
        
        content = ' '.join(chunk.content for chunk in chunks)
        start_char = chunks[0].start_char
        end_char = chunks[-1].end_char
        
        # Merge metadata
        metadata = ChunkMetadata(
            chunk_id=chunks[0].metadata.chunk_id,
            heading=chunks[0].metadata.heading,
            level=chunks[0].metadata.level,
            element_type=chunks[0].metadata.element_type,
            start_line=chunks[0].metadata.start_line,
            end_line=chunks[-1].metadata.end_line,
        )
        
        return Chunk(
            content=content,
            start_char=start_char,
            end_char=end_char,
            metadata=metadata
        )
