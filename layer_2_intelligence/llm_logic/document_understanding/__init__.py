"""
Document Understanding Module

Provides advanced document processing with semantic awareness:
- Semantic chunking (context-aware splitting)
- Structure preservation (headers, lists, tables, code blocks)
- Document hierarchy understanding
- Metadata extraction
- Multi-format support (PDF, Markdown, HTML, code)
- Intelligent overlap strategies
- Chunk quality scoring

Components:
- DocumentParser: Parse documents with structure awareness
- SemanticChunker: Split documents semantically
- StructureExtractor: Extract document structure
- MetadataExtractor: Extract rich metadata
- ChunkOptimizer: Optimize chunk quality
- HierarchyBuilder: Build document hierarchy

Architecture:
    Document → Parse Structure → Extract Metadata
             ↓
    Build Hierarchy → Semantic Chunking
             ↓
    Optimize Chunks → Quality Scoring
             ↓
    Output: Structured chunks with metadata

Benefits:
- Better retrieval quality (context-aware chunks)
- Preserve document structure (headers, lists, tables)
- Rich metadata for filtering
- Optimized chunk sizes
- Multi-format support
"""

from .core import (
    DocumentUnderstanding,
    Document,
    DocumentType,
    ProcessingConfig,
)

from .chunking import (
    SemanticChunker,
    ChunkingStrategy,
    Chunk,
    ChunkMetadata,
    OverlapStrategy,
)

from .structure import (
    StructureExtractor,
    DocumentStructure,
    StructureElement,
    ElementType,
    Heading,
    List,
    Table,
    CodeBlock,
)

from .metadata import (
    MetadataExtractor,
    DocumentMetadata,
    EntityExtractor,
    KeywordExtractor,
    SummaryGenerator,
)

from .hierarchy import (
    HierarchyBuilder,
    DocumentNode,
    NodeType,
    DocumentTree,
)

from .optimizer import (
    ChunkOptimizer,
    OptimizationStrategy,
    ChunkQuality,
    QualityMetric,
)

__all__ = [
    # Core
    'DocumentUnderstanding',
    'Document',
    'DocumentType',
    'ProcessingConfig',
    
    # Chunking
    'SemanticChunker',
    'ChunkingStrategy',
    'Chunk',
    'ChunkMetadata',
    'OverlapStrategy',
    
    # Structure
    'StructureExtractor',
    'DocumentStructure',
    'StructureElement',
    'ElementType',
    'Heading',
    'List',
    'Table',
    'CodeBlock',
    
    # Metadata
    'MetadataExtractor',
    'DocumentMetadata',
    'EntityExtractor',
    'KeywordExtractor',
    'SummaryGenerator',
    
    # Hierarchy
    'HierarchyBuilder',
    'DocumentNode',
    'NodeType',
    'DocumentTree',
    
    # Optimizer
    'ChunkOptimizer',
    'OptimizationStrategy',
    'ChunkQuality',
    'QualityMetric',
]
