"""
Storage Module

FAISS vector storage, MongoDB/SQLite metadata storage, and chunking system.
"""

import logging
import sqlite3
import json
import hashlib
import time
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, asdict
from pathlib import Path
import uuid

# Vector storage
try:
    import faiss
    import numpy as np
    HAS_FAISS = True
except ImportError:
    HAS_FAISS = False

# Embeddings
try:
    from sentence_transformers import SentenceTransformer
    HAS_SENTENCE_TRANSFORMERS = True
except ImportError:
    HAS_SENTENCE_TRANSFORMERS = False

# MongoDB (optional)
try:
    from pymongo import MongoClient
    HAS_PYMONGO = True
except ImportError:
    HAS_PYMONGO = False

from ingestor.config import UniversalIngestorConfig

logger = logging.getLogger(__name__)


@dataclass
class Document:
    """Document metadata and content."""
    
    id: str
    file_path: str
    file_hash: str
    content: str
    content_type: str
    file_size: int
    created_at: float
    processed_at: float
    
    # Metadata
    metadata: Dict[str, Any]
    
    # AI enrichment
    language: Optional[str] = None
    entities: List[Dict] = None
    keyphrases: List[str] = None
    objects: List[Dict] = None
    caption: Optional[str] = None
    
    # Safety
    is_safe: bool = True
    safety_flags: List[str] = None
    
    # Processing info
    processing_time: float = 0.0
    chunk_count: int = 0
    
    def __post_init__(self):
        if self.entities is None:
            self.entities = []
        if self.keyphrases is None:
            self.keyphrases = []
        if self.objects is None:
            self.objects = []
        if self.safety_flags is None:
            self.safety_flags = []


@dataclass
class Chunk:
    """Text chunk for vector storage."""
    
    id: str
    document_id: str
    content: str
    chunk_index: int
    start_char: int
    end_char: int
    metadata: Dict[str, Any]
    embedding: Optional[np.ndarray] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary (excluding embedding)."""
        data = asdict(self)
        data.pop('embedding', None)  # Remove embedding for serialization
        return data


class TextChunker:
    """Text chunking service."""
    
    def __init__(self, config: UniversalIngestorConfig):
        self.config = config.storage.chunking
    
    def chunk_text(self, text: str, document_id: str) -> List[Chunk]:
        """Chunk text into smaller pieces."""
        if not text.strip():
            return []
        
        chunks = []
        
        if self.config.method == "sentence":
            chunks = self._chunk_by_sentences(text, document_id)
        elif self.config.method == "paragraph":
            chunks = self._chunk_by_paragraphs(text, document_id)
        else:  # "fixed"
            chunks = self._chunk_by_fixed_size(text, document_id)
        
        return chunks
    
    def _chunk_by_sentences(self, text: str, document_id: str) -> List[Chunk]:
        """Chunk by sentences with overlap."""
        import re
        
        # Simple sentence splitting
        sentences = re.split(r'[.!?]+', text)
        chunks = []
        
        current_chunk = ""
        current_start = 0
        chunk_index = 0
        
        for i, sentence in enumerate(sentences):
            sentence = sentence.strip()
            if not sentence:
                continue
            
            # Check if adding this sentence would exceed max size
            test_chunk = current_chunk + " " + sentence if current_chunk else sentence
            
            if len(test_chunk) > self.config.max_chunk_size and current_chunk:
                # Save current chunk
                chunk_id = f"{document_id}_chunk_{chunk_index}"
                chunks.append(Chunk(
                    id=chunk_id,
                    document_id=document_id,
                    content=current_chunk.strip(),
                    chunk_index=chunk_index,
                    start_char=current_start,
                    end_char=current_start + len(current_chunk),
                    metadata={'sentences': i}
                ))
                
                # Start new chunk with overlap
                overlap_sentences = sentences[max(0, i - self.config.overlap_sentences):i]
                current_chunk = " ".join(s.strip() for s in overlap_sentences if s.strip())
                current_start = text.find(current_chunk)
                chunk_index += 1
            
            current_chunk = test_chunk
        
        # Add final chunk
        if current_chunk.strip():
            chunk_id = f"{document_id}_chunk_{chunk_index}"
            chunks.append(Chunk(
                id=chunk_id,
                document_id=document_id,
                content=current_chunk.strip(),
                chunk_index=chunk_index,
                start_char=current_start,
                end_char=current_start + len(current_chunk),
                metadata={'sentences': len(sentences)}
            ))
        
        return chunks
    
    def _chunk_by_paragraphs(self, text: str, document_id: str) -> List[Chunk]:
        """Chunk by paragraphs."""
        paragraphs = text.split('\n\n')
        chunks = []
        chunk_index = 0
        char_offset = 0
        
        for paragraph in paragraphs:
            paragraph = paragraph.strip()
            if not paragraph:
                char_offset += 2  # Account for \n\n
                continue
            
            # Split large paragraphs
            if len(paragraph) > self.config.max_chunk_size:
                # Fall back to fixed size chunking for this paragraph
                para_chunks = self._chunk_by_fixed_size(paragraph, document_id, chunk_index)
                chunks.extend(para_chunks)
                chunk_index += len(para_chunks)
            else:
                chunk_id = f"{document_id}_chunk_{chunk_index}"
                chunks.append(Chunk(
                    id=chunk_id,
                    document_id=document_id,
                    content=paragraph,
                    chunk_index=chunk_index,
                    start_char=char_offset,
                    end_char=char_offset + len(paragraph),
                    metadata={'type': 'paragraph'}
                ))
                chunk_index += 1
            
            char_offset += len(paragraph) + 2
        
        return chunks
    
    def _chunk_by_fixed_size(self, text: str, document_id: str, start_index: int = 0) -> List[Chunk]:
        """Chunk by fixed character size with overlap."""
        chunks = []
        chunk_index = start_index
        start = 0
        
        while start < len(text):
            end = min(start + self.config.max_chunk_size, len(text))
            
            # Try to break at word boundary
            if end < len(text):
                last_space = text.rfind(' ', start, end)
                if last_space > start:
                    end = last_space
            
            chunk_content = text[start:end].strip()
            if chunk_content:
                chunk_id = f"{document_id}_chunk_{chunk_index}"
                chunks.append(Chunk(
                    id=chunk_id,
                    document_id=document_id,
                    content=chunk_content,
                    chunk_index=chunk_index,
                    start_char=start,
                    end_char=end,
                    metadata={'type': 'fixed'}
                ))
                chunk_index += 1
            
            # Move start with overlap
            start = end - self.config.overlap_chars
            if start <= 0:
                start = end
        
        return chunks


class EmbeddingGenerator:
    """Generate embeddings for text chunks."""
    
    def __init__(self, config: UniversalIngestorConfig):
        self.config = config.storage.embeddings
        self.model = None
        
        if HAS_SENTENCE_TRANSFORMERS:
            try:
                self.model = SentenceTransformer(self.config.model)
            except Exception as e:
                logger.warning(f"Embedding model loading failed: {e}")
    
    def generate_embeddings(self, texts: List[str]) -> Optional[np.ndarray]:
        """Generate embeddings for list of texts."""
        if not self.model or not texts:
            return None
        
        try:
            embeddings = self.model.encode(
                texts,
                batch_size=self.config.batch_size,
                show_progress_bar=False
            )
            return embeddings
        except Exception as e:
            logger.error(f"Embedding generation failed: {e}")
            return None
    
    def generate_embedding(self, text: str) -> Optional[np.ndarray]:
        """Generate embedding for single text."""
        result = self.generate_embeddings([text])
        return result[0] if result is not None else None


class FAISSVectorStore:
    """FAISS vector storage."""
    
    def __init__(self, config: UniversalIngestorConfig):
        self.config = config.storage.vector
        self.index = None
        self.chunk_ids = []
        self.dimension = self.config.dimension
        
        if HAS_FAISS:
            self._initialize_index()
    
    def _initialize_index(self):
        """Initialize FAISS index."""
        try:
            if self.config.index_type == "flat":
                self.index = faiss.IndexFlatIP(self.dimension)  # Inner product (cosine similarity)
            elif self.config.index_type == "ivf":
                quantizer = faiss.IndexFlatIP(self.dimension)
                self.index = faiss.IndexIVFFlat(quantizer, self.dimension, self.config.nlist)
            else:
                # Default to flat
                self.index = faiss.IndexFlatIP(self.dimension)
            
            logger.info(f"Initialized FAISS index: {self.config.index_type}")
            
        except Exception as e:
            logger.error(f"FAISS index initialization failed: {e}")
            self.index = None
    
    def add_embeddings(self, embeddings: np.ndarray, chunk_ids: List[str]):
        """Add embeddings to index."""
        if not self.index or embeddings is None:
            return
        
        try:
            # Normalize embeddings for cosine similarity
            faiss.normalize_L2(embeddings)
            
            # Train index if needed (IVF)
            if hasattr(self.index, 'is_trained') and not self.index.is_trained:
                self.index.train(embeddings)
            
            # Add to index
            self.index.add(embeddings)
            self.chunk_ids.extend(chunk_ids)
            
            logger.info(f"Added {len(chunk_ids)} embeddings to FAISS index")
            
        except Exception as e:
            logger.error(f"Failed to add embeddings: {e}")
    
    def search(self, query_embedding: np.ndarray, k: int = 10) -> List[Tuple[str, float]]:
        """Search for similar embeddings."""
        if not self.index or query_embedding is None:
            return []
        
        try:
            # Normalize query
            query_embedding = query_embedding.reshape(1, -1)
            faiss.normalize_L2(query_embedding)
            
            # Search
            scores, indices = self.index.search(query_embedding, min(k, len(self.chunk_ids)))
            
            results = []
            for score, idx in zip(scores[0], indices[0]):
                if idx >= 0 and idx < len(self.chunk_ids):
                    results.append((self.chunk_ids[idx], float(score)))
            
            return results
            
        except Exception as e:
            logger.error(f"Vector search failed: {e}")
            return []
    
    def save_index(self, path: Path):
        """Save FAISS index to disk."""
        if not self.index:
            return
        
        try:
            faiss.write_index(self.index, str(path / "faiss.index"))
            
            # Save chunk ID mapping
            with open(path / "chunk_ids.json", 'w') as f:
                json.dump(self.chunk_ids, f)
            
            logger.info(f"Saved FAISS index to {path}")
            
        except Exception as e:
            logger.error(f"Failed to save FAISS index: {e}")
    
    def load_index(self, path: Path):
        """Load FAISS index from disk."""
        try:
            index_path = path / "faiss.index"
            chunk_ids_path = path / "chunk_ids.json"
            
            if index_path.exists() and chunk_ids_path.exists():
                self.index = faiss.read_index(str(index_path))
                
                with open(chunk_ids_path, 'r') as f:
                    self.chunk_ids = json.load(f)
                
                logger.info(f"Loaded FAISS index from {path}")
            
        except Exception as e:
            logger.error(f"Failed to load FAISS index: {e}")


class SQLiteMetadataStore:
    """SQLite metadata storage."""
    
    def __init__(self, config: UniversalIngestorConfig):
        self.config = config.storage.metadata
        self.db_path = Path(config.output.base_path) / "metadata.db"
        self.connection = None
        
        self._initialize_db()
    
    def _initialize_db(self):
        """Initialize SQLite database."""
        try:
            self.connection = sqlite3.connect(str(self.db_path), check_same_thread=False)
            self.connection.row_factory = sqlite3.Row
            
            # Create tables
            self._create_tables()
            
            logger.info(f"Initialized SQLite database: {self.db_path}")
            
        except Exception as e:
            logger.error(f"SQLite initialization failed: {e}")
    
    def _create_tables(self):
        """Create database tables."""
        cursor = self.connection.cursor()
        
        # Documents table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS documents (
                id TEXT PRIMARY KEY,
                file_path TEXT NOT NULL,
                file_hash TEXT UNIQUE NOT NULL,
                content_type TEXT,
                file_size INTEGER,
                created_at REAL,
                processed_at REAL,
                language TEXT,
                is_safe BOOLEAN,
                processing_time REAL,
                chunk_count INTEGER,
                metadata TEXT,
                entities TEXT,
                keyphrases TEXT,
                objects TEXT,
                caption TEXT,
                safety_flags TEXT
            )
        """)
        
        # Chunks table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS chunks (
                id TEXT PRIMARY KEY,
                document_id TEXT NOT NULL,
                content TEXT NOT NULL,
                chunk_index INTEGER,
                start_char INTEGER,
                end_char INTEGER,
                metadata TEXT,
                FOREIGN KEY (document_id) REFERENCES documents (id)
            )
        """)
        
        # Indexes
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_documents_hash ON documents (file_hash)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_chunks_document ON chunks (document_id)")
        
        self.connection.commit()
    
    def save_document(self, document: Document) -> bool:
        """Save document to database."""
        try:
            cursor = self.connection.cursor()
            
            cursor.execute("""
                INSERT OR REPLACE INTO documents (
                    id, file_path, file_hash, content_type, file_size,
                    created_at, processed_at, language, is_safe,
                    processing_time, chunk_count, metadata, entities,
                    keyphrases, objects, caption, safety_flags
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                document.id, document.file_path, document.file_hash,
                document.content_type, document.file_size,
                document.created_at, document.processed_at,
                document.language, document.is_safe,
                document.processing_time, document.chunk_count,
                json.dumps(document.metadata),
                json.dumps(document.entities),
                json.dumps(document.keyphrases),
                json.dumps(document.objects),
                document.caption,
                json.dumps(document.safety_flags)
            ))
            
            self.connection.commit()
            return True
            
        except Exception as e:
            logger.error(f"Failed to save document {document.id}: {e}")
            return False
    
    def save_chunks(self, chunks: List[Chunk]) -> bool:
        """Save chunks to database."""
        try:
            cursor = self.connection.cursor()
            
            chunk_data = [
                (chunk.id, chunk.document_id, chunk.content,
                 chunk.chunk_index, chunk.start_char, chunk.end_char,
                 json.dumps(chunk.metadata))
                for chunk in chunks
            ]
            
            cursor.executemany("""
                INSERT OR REPLACE INTO chunks (
                    id, document_id, content, chunk_index,
                    start_char, end_char, metadata
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
            """, chunk_data)
            
            self.connection.commit()
            return True
            
        except Exception as e:
            logger.error(f"Failed to save chunks: {e}")
            return False
    
    def get_document(self, document_id: str) -> Optional[Document]:
        """Get document by ID."""
        try:
            cursor = self.connection.cursor()
            cursor.execute("SELECT * FROM documents WHERE id = ?", (document_id,))
            row = cursor.fetchone()
            
            if row:
                return Document(
                    id=row['id'],
                    file_path=row['file_path'],
                    file_hash=row['file_hash'],
                    content="",  # Content not stored in metadata
                    content_type=row['content_type'],
                    file_size=row['file_size'],
                    created_at=row['created_at'],
                    processed_at=row['processed_at'],
                    language=row['language'],
                    is_safe=bool(row['is_safe']),
                    processing_time=row['processing_time'],
                    chunk_count=row['chunk_count'],
                    metadata=json.loads(row['metadata'] or '{}'),
                    entities=json.loads(row['entities'] or '[]'),
                    keyphrases=json.loads(row['keyphrases'] or '[]'),
                    objects=json.loads(row['objects'] or '[]'),
                    caption=row['caption'],
                    safety_flags=json.loads(row['safety_flags'] or '[]')
                )
            
            return None
            
        except Exception as e:
            logger.error(f"Failed to get document {document_id}: {e}")
            return None
    
    def document_exists(self, file_hash: str) -> bool:
        """Check if document with hash exists."""
        try:
            cursor = self.connection.cursor()
            cursor.execute("SELECT 1 FROM documents WHERE file_hash = ?", (file_hash,))
            return cursor.fetchone() is not None
        except Exception as e:
            logger.error(f"Failed to check document existence: {e}")
            return False


class StorageEngine:
    """Main storage orchestrator."""
    
    def __init__(self, config: UniversalIngestorConfig):
        self.config = config
        
        # Initialize components
        self.chunker = TextChunker(config)
        self.embedding_generator = EmbeddingGenerator(config)
        self.vector_store = FAISSVectorStore(config) if HAS_FAISS else None
        self.metadata_store = SQLiteMetadataStore(config)
        
        # Load existing index if available
        if self.vector_store:
            index_path = Path(config.output.base_path) / "vector_index"
            if index_path.exists():
                self.vector_store.load_index(index_path)
    
    def store_document(self, document: Document) -> bool:
        """Store document with chunking and embeddings."""
        try:
            # Check if already processed
            if self.metadata_store.document_exists(document.file_hash):
                logger.info(f"Document already exists: {document.file_path}")
                return True
            
            # Chunk the content
            chunks = self.chunker.chunk_text(document.content, document.id)
            document.chunk_count = len(chunks)
            
            # Generate embeddings
            if chunks and self.embedding_generator and self.vector_store:
                chunk_texts = [chunk.content for chunk in chunks]
                embeddings = self.embedding_generator.generate_embeddings(chunk_texts)
                
                if embeddings is not None:
                    # Add to vector store
                    chunk_ids = [chunk.id for chunk in chunks]
                    self.vector_store.add_embeddings(embeddings, chunk_ids)
                    
                    # Store embeddings in chunks (optional)
                    for chunk, embedding in zip(chunks, embeddings):
                        chunk.embedding = embedding
            
            # Save to metadata store
            success = self.metadata_store.save_document(document)
            if success and chunks:
                success = self.metadata_store.save_chunks(chunks)
            
            return success
            
        except Exception as e:
            logger.error(f"Failed to store document {document.id}: {e}")
            return False
    
    def search_similar(self, query: str, k: int = 10) -> List[Tuple[str, float]]:
        """Search for similar content."""
        if not self.embedding_generator or not self.vector_store:
            return []
        
        # Generate query embedding
        query_embedding = self.embedding_generator.generate_embedding(query)
        if query_embedding is None:
            return []
        
        # Search in vector store
        return self.vector_store.search(query_embedding, k)
    
    def save_state(self):
        """Save storage state to disk."""
        if self.vector_store:
            index_path = Path(self.config.output.base_path) / "vector_index"
            index_path.mkdir(exist_ok=True)
            self.vector_store.save_index(index_path)


if __name__ == "__main__":
    # Test storage functionality
    from ingestor.config import load_config
    
    config = load_config()
    storage_engine = StorageEngine(config)
    
    print("💾 Testing storage systems...")
    print(f"FAISS available: {'✅' if HAS_FAISS else '❌'}")
    print(f"Sentence Transformers available: {'✅' if HAS_SENTENCE_TRANSFORMERS else '❌'}")
    print(f"PyMongo available: {'✅' if HAS_PYMONGO else '❌'}")
    
    # Test document storage
    test_doc = Document(
        id=str(uuid.uuid4()),
        file_path="test.txt",
        file_hash="test_hash_123",
        content="This is a test document with some sample content for testing the storage system.",
        content_type="text/plain",
        file_size=100,
        created_at=time.time(),
        processed_at=time.time(),
        metadata={"test": True}
    )
    
    success = storage_engine.store_document(test_doc)
    
    if success:
        print(f"✅ Document storage success")
        print(f"📝 Chunks created: {test_doc.chunk_count}")
        
        # Test search
        results = storage_engine.search_similar("test document", k=5)
        print(f"🔍 Search results: {len(results)}")
    else:
        print("❌ Document storage failed")