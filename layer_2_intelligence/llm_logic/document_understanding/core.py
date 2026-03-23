"""
Document Understanding Core

Main orchestrator for document processing with structure awareness.
"""

from dataclasses import dataclass, field
from typing import Optional, List, Dict, Any
from enum import Enum
from datetime import datetime
import re


class DocumentType(Enum):
    """Supported document types"""
    TEXT = "text"
    MARKDOWN = "markdown"
    HTML = "html"
    PDF = "pdf"
    CODE = "code"
    JSON = "json"
    XML = "xml"
    CSV = "csv"
    LATEX = "latex"
    DOCX = "docx"


@dataclass
class ProcessingConfig:
    """Configuration for document processing"""
    # Chunking
    chunk_size: int = 512  # Target chunk size in tokens
    chunk_overlap: int = 50  # Overlap between chunks
    min_chunk_size: int = 100  # Minimum chunk size
    max_chunk_size: int = 1000  # Maximum chunk size
    
    # Structure
    preserve_structure: bool = True  # Keep headers, lists, etc.
    extract_metadata: bool = True  # Extract entities, keywords
    build_hierarchy: bool = True  # Build document tree
    
    # Optimization
    optimize_chunks: bool = True  # Optimize chunk quality
    semantic_splitting: bool = True  # Use semantic boundaries
    sentence_aware: bool = True  # Don't split mid-sentence
    
    # Metadata
    extract_entities: bool = True
    extract_keywords: bool = True
    generate_summaries: bool = False  # Requires LLM
    
    # Quality
    min_quality_score: float = 0.5  # Minimum chunk quality


@dataclass
class Document:
    """
    Document with content and metadata.
    
    Represents a document to be processed.
    """
    content: str
    doc_type: DocumentType = DocumentType.TEXT
    title: Optional[str] = None
    source: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    created_at: datetime = field(default_factory=datetime.now)
    language: str = "en"
    
    def __len__(self) -> int:
        """Get document length in characters"""
        return len(self.content)
    
    def token_count(self) -> int:
        """Estimate token count (rough approximation)"""
        # Rough estimate: 1 token ≈ 4 characters
        return len(self.content) // 4
    
    def line_count(self) -> int:
        """Get number of lines"""
        return len(self.content.split('\n'))


class DocumentUnderstanding:
    """
    Main orchestrator for document understanding.
    
    Provides end-to-end document processing:
    1. Parse document structure
    2. Extract metadata
    3. Build hierarchy
    4. Semantic chunking
    5. Optimize chunks
    
    Example:
        doc = Document(
            content="# Introduction\\n\\nThis is a document...",
            doc_type=DocumentType.MARKDOWN
        )
        
        processor = DocumentUnderstanding()
        result = processor.process(doc)
        
        for chunk in result.chunks:
            print(f"Chunk: {chunk.content[:100]}")
            print(f"Heading: {chunk.metadata.get('heading')}")
    """
    
    def __init__(
        self,
        config: Optional[ProcessingConfig] = None
    ):
        """
        Initialize document processor.
        
        Args:
            config: Processing configuration
        """
        self.config = config or ProcessingConfig()
        
        # Lazy-load components
        self._structure_extractor = None
        self._metadata_extractor = None
        self._hierarchy_builder = None
        self._semantic_chunker = None
        self._chunk_optimizer = None
    
    @property
    def structure_extractor(self):
        """Lazy-load structure extractor"""
        if self._structure_extractor is None:
            from .structure import StructureExtractor
            self._structure_extractor = StructureExtractor()
        return self._structure_extractor
    
    @property
    def metadata_extractor(self):
        """Lazy-load metadata extractor"""
        if self._metadata_extractor is None:
            from .metadata import MetadataExtractor
            self._metadata_extractor = MetadataExtractor()
        return self._metadata_extractor
    
    @property
    def hierarchy_builder(self):
        """Lazy-load hierarchy builder"""
        if self._hierarchy_builder is None:
            from .hierarchy import HierarchyBuilder
            self._hierarchy_builder = HierarchyBuilder()
        return self._hierarchy_builder
    
    @property
    def semantic_chunker(self):
        """Lazy-load semantic chunker"""
        if self._semantic_chunker is None:
            from .chunking import SemanticChunker
            self._semantic_chunker = SemanticChunker(self.config)
        return self._semantic_chunker
    
    @property
    def chunk_optimizer(self):
        """Lazy-load chunk optimizer"""
        if self._chunk_optimizer is None:
            from .optimizer import ChunkOptimizer
            self._chunk_optimizer = ChunkOptimizer()
        return self._chunk_optimizer
    
    def process(self, document: Document) -> 'ProcessingResult':
        """
        Process document end-to-end.
        
        Args:
            document: Document to process
            
        Returns:
            ProcessingResult with chunks and metadata
        """
        result = ProcessingResult(document=document)
        
        # Step 1: Extract structure
        if self.config.preserve_structure:
            result.structure = self.structure_extractor.extract(
                document.content,
                document.doc_type
            )
        
        # Step 2: Extract metadata
        if self.config.extract_metadata:
            result.metadata = self.metadata_extractor.extract(
                document.content,
                extract_entities=self.config.extract_entities,
                extract_keywords=self.config.extract_keywords,
                generate_summary=self.config.generate_summaries
            )
        
        # Step 3: Build hierarchy
        if self.config.build_hierarchy and result.structure:
            result.hierarchy = self.hierarchy_builder.build(
                result.structure
            )
        
        # Step 4: Semantic chunking
        result.chunks = self.semantic_chunker.chunk(
            document=document,
            structure=result.structure,
            hierarchy=result.hierarchy
        )
        
        # Step 5: Optimize chunks
        if self.config.optimize_chunks:
            result.chunks = self.chunk_optimizer.optimize(
                result.chunks,
                min_quality=self.config.min_quality_score
            )
        
        result.processing_complete = True
        result.completed_at = datetime.now()
        
        return result
    
    def quick_chunk(
        self,
        text: str,
        chunk_size: int = 512,
        overlap: int = 50
    ) -> List['Chunk']:
        """
        Quick chunking without full processing.
        
        Args:
            text: Text to chunk
            chunk_size: Target chunk size
            overlap: Overlap size
            
        Returns:
            List of chunks
        """
        from .chunking import SemanticChunker, ChunkingStrategy
        
        doc = Document(content=text)
        chunker = SemanticChunker(ProcessingConfig(
            chunk_size=chunk_size,
            chunk_overlap=overlap
        ))
        
        return chunker.chunk_simple(text)


@dataclass
class ProcessingResult:
    """Result of document processing"""
    document: Document
    chunks: List['Chunk'] = field(default_factory=list)
    structure: Optional['DocumentStructure'] = None
    metadata: Optional['DocumentMetadata'] = None
    hierarchy: Optional['DocumentTree'] = None
    processing_complete: bool = False
    completed_at: Optional[datetime] = None
    
    def __len__(self) -> int:
        """Get number of chunks"""
        return len(self.chunks)
    
    def get_chunk_by_heading(self, heading: str) -> List['Chunk']:
        """Get chunks under a specific heading"""
        return [
            chunk for chunk in self.chunks
            if chunk.metadata.heading == heading
        ]
    
    def get_chunks_by_type(self, element_type: str) -> List['Chunk']:
        """Get chunks of specific type (e.g., 'code', 'list')"""
        return [
            chunk for chunk in self.chunks
            if chunk.metadata.element_type == element_type
        ]
    
    def export_chunks(self) -> List[Dict[str, Any]]:
        """Export chunks to dict format"""
        return [
            {
                'content': chunk.content,
                'start_char': chunk.start_char,
                'end_char': chunk.end_char,
                'token_count': chunk.token_count,
                'metadata': {
                    'heading': chunk.metadata.heading,
                    'level': chunk.metadata.level,
                    'element_type': chunk.metadata.element_type,
                    'quality_score': chunk.metadata.quality_score,
                }
            }
            for chunk in self.chunks
        ]
