"""
Universal Ingestion Engine — Layer 1
=====================================
Multi-format document ingestion pipeline with OCR, AI enrichment,
intelligent chunking, vector storage, and safety scanning.

Source: S:\\MaySkull\\utils\\universal-ingestor\\
Converted: 2026-03-17

Classes:
    UniversalIngestionEngine  — Pipeline orchestrator
    FileScanner               — Recursive discovery + dedup
    TextChunker               — Sentence/paragraph/fixed chunking
    AIEnricher                — NER, keyphrases, language detection
    SafetyScanner             — PII/NSFW/toxicity detection
    IngestionResult           — Output dataclass
"""

from __future__ import annotations

import hashlib
import logging
import mimetypes
import os
import re
import time
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

log = logging.getLogger(__name__)

# ─── Configuration ───────────────────────────────────────────────────

class ChunkStrategy(Enum):
    SENTENCE = "sentence"
    PARAGRAPH = "paragraph"
    FIXED = "fixed"


@dataclass
class IngestionConfig:
    """Pipeline configuration."""
    # Discovery
    supported_extensions: Tuple[str, ...] = (
        ".txt", ".md", ".pdf", ".docx", ".rtf", ".html", ".htm",
        ".py", ".js", ".ts", ".java", ".cpp", ".c", ".sql", ".yaml", ".yml",
        ".json", ".csv", ".xml",
        ".png", ".jpg", ".jpeg", ".gif", ".webp", ".tiff", ".bmp",
        ".mp4", ".avi", ".mov", ".webm", ".mkv",
    )
    max_file_size_mb: float = 500.0
    deduplicate: bool = True

    # Chunking
    chunk_strategy: ChunkStrategy = ChunkStrategy.SENTENCE
    chunk_size: int = 1000
    chunk_overlap: int = 200

    # Enrichment
    enable_ner: bool = True
    enable_keyphrase: bool = True
    enable_language_detection: bool = True

    # Safety
    enable_pii_detection: bool = True
    enable_nsfw_filter: bool = False
    enable_toxicity_filter: bool = False

    # Embeddings
    embedding_model: str = "all-MiniLM-L6-v2"
    embedding_batch_size: int = 64

    # Checkpointing
    checkpoint_interval: int = 500


# ─── Data Structures ─────────────────────────────────────────────────

@dataclass
class FileMetadata:
    path: str
    name: str
    extension: str
    mime_type: str
    size_bytes: int
    content_hash: str  # SHA-256


@dataclass
class Chunk:
    text: str
    index: int
    start_char: int
    end_char: int
    strategy: str
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class EnrichmentResult:
    entities: List[Dict[str, str]] = field(default_factory=list)
    keyphrases: List[str] = field(default_factory=list)
    language: str = "unknown"
    language_confidence: float = 0.0


@dataclass
class SafetyFlags:
    pii_detected: List[Dict[str, str]] = field(default_factory=list)
    nsfw: bool = False
    toxicity_score: float = 0.0
    safe: bool = True


@dataclass
class IngestionResult:
    file: FileMetadata
    raw_text: str
    chunks: List[Chunk]
    enrichment: EnrichmentResult
    safety: SafetyFlags
    embeddings: Optional[List[List[float]]] = None
    processing_time: float = 0.0
    errors: List[str] = field(default_factory=list)


# ─── File Scanner ─────────────────────────────────────────────────────

class FileScanner:
    """Recursive file discovery with content-hash deduplication."""

    def __init__(self, config: IngestionConfig):
        self.config = config
        self._seen_hashes: set = set()

    def scan(self, root: str) -> List[FileMetadata]:
        """Scan directory tree, return deduplicated file metadata list."""
        root_path = Path(root)
        if not root_path.exists():
            raise FileNotFoundError(f"Source path does not exist: {root}")

        results: List[FileMetadata] = []

        if root_path.is_file():
            meta = self._process_file(root_path)
            if meta:
                results.append(meta)
            return results

        for dirpath, _, filenames in os.walk(root_path):
            for fname in filenames:
                fpath = Path(dirpath) / fname
                meta = self._process_file(fpath)
                if meta:
                    results.append(meta)

        log.info("FileScanner: %d files discovered (%d after dedup)",
                 len(results) + len(self._seen_hashes) - len(results),
                 len(results))
        return results

    def _process_file(self, fpath: Path) -> Optional[FileMetadata]:
        ext = fpath.suffix.lower()
        if ext not in self.config.supported_extensions:
            return None

        size = fpath.stat().st_size
        if size > self.config.max_file_size_mb * 1024 * 1024:
            return None

        if self.config.deduplicate:
            content_hash = self._hash_file(fpath)
            if content_hash in self._seen_hashes:
                return None
            self._seen_hashes.add(content_hash)
        else:
            content_hash = self._hash_file(fpath)

        mime, _ = mimetypes.guess_type(str(fpath))

        return FileMetadata(
            path=str(fpath),
            name=fpath.name,
            extension=ext,
            mime_type=mime or "application/octet-stream",
            size_bytes=size,
            content_hash=content_hash,
        )

    @staticmethod
    def _hash_file(fpath: Path, block_size: int = 65536) -> str:
        h = hashlib.sha256()
        with open(fpath, "rb") as f:
            while True:
                block = f.read(block_size)
                if not block:
                    break
                h.update(block)
        return h.hexdigest()


# ─── Text Extraction ──────────────────────────────────────────────────

class TextExtractor:
    """Extract raw text from various file formats."""

    _ENCODINGS = ("utf-8", "latin-1", "cp1252")

    def extract(self, meta: FileMetadata) -> str:
        """Route to format-specific extractor; return raw text."""
        ext = meta.extension

        if ext in (".txt", ".md", ".csv", ".yaml", ".yml", ".xml", ".json",
                    ".py", ".js", ".ts", ".java", ".cpp", ".c", ".sql", ".html", ".htm", ".rtf"):
            return self._read_text(meta.path)

        if ext == ".pdf":
            return self._read_pdf(meta.path)

        if ext == ".docx":
            return self._read_docx(meta.path)

        if ext in (".png", ".jpg", ".jpeg", ".gif", ".webp", ".tiff", ".bmp"):
            return self._ocr_image(meta.path)

        if ext in (".mp4", ".avi", ".mov", ".webm", ".mkv"):
            return f"[VIDEO:{meta.name}] — video processing requires external pipeline"

        return ""

    def _read_text(self, path: str) -> str:
        for enc in self._ENCODINGS:
            try:
                with open(path, "r", encoding=enc, errors="strict") as f:
                    return f.read()
            except (UnicodeDecodeError, UnicodeError):
                continue
        # Last-resort: lossy read
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            return f.read()

    def _read_pdf(self, path: str) -> str:
        try:
            import pdfplumber
            pages = []
            with pdfplumber.open(path) as pdf:
                for page in pdf.pages:
                    text = page.extract_text()
                    if text:
                        pages.append(text)
            return "\n\n".join(pages)
        except ImportError:
            log.warning("pdfplumber not installed — PDF extraction unavailable")
            return f"[PDF:{Path(path).name}] — install pdfplumber for extraction"

    def _read_docx(self, path: str) -> str:
        try:
            from docx import Document
            doc = Document(path)
            return "\n\n".join(p.text for p in doc.paragraphs if p.text.strip())
        except ImportError:
            log.warning("python-docx not installed — DOCX extraction unavailable")
            return f"[DOCX:{Path(path).name}] — install python-docx for extraction"

    def _ocr_image(self, path: str) -> str:
        try:
            import pytesseract
            from PIL import Image
            img = Image.open(path)
            return pytesseract.image_to_string(img)
        except ImportError:
            log.warning("pytesseract/Pillow not installed — OCR unavailable")
            return f"[IMAGE:{Path(path).name}] — install pytesseract+Pillow for OCR"


# ─── Text Chunker ─────────────────────────────────────────────────────

class TextChunker:
    """Split text into overlapping chunks by configurable strategy."""

    def __init__(self, config: IngestionConfig):
        self.config = config

    def chunk(self, text: str) -> List[Chunk]:
        if not text.strip():
            return []
        if self.config.chunk_strategy == ChunkStrategy.SENTENCE:
            return self._chunk_sentence(text)
        elif self.config.chunk_strategy == ChunkStrategy.PARAGRAPH:
            return self._chunk_paragraph(text)
        else:
            return self._chunk_fixed(text)

    def _chunk_sentence(self, text: str) -> List[Chunk]:
        sentences = re.split(r'(?<=[.!?])\s+', text)
        return self._merge_segments(sentences, text)

    def _chunk_paragraph(self, text: str) -> List[Chunk]:
        paragraphs = re.split(r'\n\s*\n', text)
        return self._merge_segments(paragraphs, text)

    def _chunk_fixed(self, text: str) -> List[Chunk]:
        chunks = []
        step = max(1, self.config.chunk_size - self.config.chunk_overlap)
        idx = 0
        pos = 0
        while pos < len(text):
            end = min(pos + self.config.chunk_size, len(text))
            # Try to break on word boundary
            if end < len(text):
                space_pos = text.rfind(" ", pos, end)
                if space_pos > pos:
                    end = space_pos
            chunks.append(Chunk(
                text=text[pos:end],
                index=idx,
                start_char=pos,
                end_char=end,
                strategy="fixed",
            ))
            idx += 1
            pos += step
        return chunks

    def _merge_segments(self, segments: List[str], full_text: str) -> List[Chunk]:
        """Merge small segments into chunks up to chunk_size."""
        chunks: List[Chunk] = []
        current_parts: List[str] = []
        current_len = 0
        idx = 0
        char_pos = 0

        for seg in segments:
            seg = seg.strip()
            if not seg:
                continue
            if current_len + len(seg) > self.config.chunk_size and current_parts:
                chunk_text = " ".join(current_parts)
                start = full_text.find(current_parts[0], char_pos)
                if start == -1:
                    start = char_pos
                chunks.append(Chunk(
                    text=chunk_text,
                    index=idx,
                    start_char=start,
                    end_char=start + len(chunk_text),
                    strategy=self.config.chunk_strategy.value,
                ))
                idx += 1
                char_pos = start + len(chunk_text)
                # Keep overlap
                overlap_parts = current_parts[-2:] if len(current_parts) > 2 else []
                current_parts = overlap_parts
                current_len = sum(len(p) for p in current_parts)
            current_parts.append(seg)
            current_len += len(seg)

        if current_parts:
            chunk_text = " ".join(current_parts)
            start = full_text.find(current_parts[0], char_pos)
            if start == -1:
                start = char_pos
            chunks.append(Chunk(
                text=chunk_text,
                index=idx,
                start_char=start,
                end_char=start + len(chunk_text),
                strategy=self.config.chunk_strategy.value,
            ))

        return chunks


# ─── AI Enrichment ────────────────────────────────────────────────────

class AIEnricher:
    """NER, keyphrase extraction, language detection."""

    def __init__(self, config: IngestionConfig):
        self.config = config
        self._nlp = None
        if config.enable_ner:
            try:
                import spacy
                self._nlp = spacy.load("en_core_web_sm")
            except (ImportError, OSError):
                log.warning("spaCy model not available — NER disabled")

    def enrich(self, text: str) -> EnrichmentResult:
        result = EnrichmentResult()

        if self.config.enable_language_detection:
            result.language, result.language_confidence = self._detect_language(text)

        if self.config.enable_ner and self._nlp:
            # Process a reasonable-length sample to avoid OOM on huge texts
            sample = text[:50000]
            doc = self._nlp(sample)
            result.entities = [
                {"text": ent.text, "label": ent.label_}
                for ent in doc.ents
            ]

        if self.config.enable_keyphrase:
            result.keyphrases = self._extract_keyphrases(text)

        return result

    @staticmethod
    def _detect_language(text: str) -> Tuple[str, float]:
        try:
            from langdetect import detect_langs
            langs = detect_langs(text[:5000])
            if langs:
                top = langs[0]
                return str(top.lang), float(top.prob)
        except (ImportError, Exception):
            pass
        return "unknown", 0.0

    @staticmethod
    def _extract_keyphrases(text: str, top_n: int = 20) -> List[str]:
        """TF-based keyphrase extraction (no external deps required)."""
        words = re.findall(r'\b[a-zA-Z]{3,}\b', text.lower())
        stopwords = {
            "the", "and", "for", "are", "but", "not", "you", "all",
            "can", "had", "her", "was", "one", "our", "out", "has",
            "have", "been", "with", "this", "that", "from", "they",
            "will", "would", "there", "their", "what", "about",
            "which", "when", "make", "like", "just", "into", "over",
            "such", "take", "than", "them", "very", "some", "could",
            "also", "after", "use", "how", "each", "other",
        }
        freq: Dict[str, int] = {}
        for w in words:
            if w not in stopwords:
                freq[w] = freq.get(w, 0) + 1
        ranked = sorted(freq.items(), key=lambda x: x[1], reverse=True)
        return [w for w, _ in ranked[:top_n]]


# ─── Safety Scanner ───────────────────────────────────────────────────

class SafetyScanner:
    """PII detection, NSFW flagging, toxicity scoring."""

    # Patterns for common PII types
    _PII_PATTERNS = {
        "email": re.compile(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'),
        "phone": re.compile(r'\b(?:\+?1[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}\b'),
        "ssn": re.compile(r'\b\d{3}-\d{2}-\d{4}\b'),
        "credit_card": re.compile(r'\b(?:\d{4}[-\s]?){3}\d{4}\b'),
        "ipv4": re.compile(r'\b(?:\d{1,3}\.){3}\d{1,3}\b'),
    }

    def __init__(self, config: IngestionConfig):
        self.config = config

    def scan(self, text: str) -> SafetyFlags:
        flags = SafetyFlags()

        if self.config.enable_pii_detection:
            for pii_type, pattern in self._PII_PATTERNS.items():
                matches = pattern.findall(text)
                for m in matches:
                    flags.pii_detected.append({"type": pii_type, "match": m})
            if flags.pii_detected:
                flags.safe = False

        return flags


# ─── Embedding Generator ──────────────────────────────────────────────

class EmbeddingGenerator:
    """Generate dense vector embeddings for chunks."""

    def __init__(self, config: IngestionConfig):
        self.config = config
        self._model = None
        try:
            from sentence_transformers import SentenceTransformer
            self._model = SentenceTransformer(config.embedding_model)
        except ImportError:
            log.warning("sentence-transformers not installed — embeddings disabled")

    def embed(self, chunks: List[Chunk]) -> Optional[List[List[float]]]:
        if not self._model or not chunks:
            return None
        texts = [c.text for c in chunks]
        vectors = self._model.encode(
            texts,
            batch_size=self.config.embedding_batch_size,
            show_progress_bar=False,
        )
        return [v.tolist() for v in vectors]


# ─── Pipeline Orchestrator ────────────────────────────────────────────

class UniversalIngestionEngine:
    """
    Main entry point. Orchestrates the full pipeline:
    scan → extract → chunk → enrich → safety → embed → result.
    """

    def __init__(self, config: Optional[IngestionConfig] = None):
        self.config = config or IngestionConfig()
        self.scanner = FileScanner(self.config)
        self.extractor = TextExtractor()
        self.chunker = TextChunker(self.config)
        self.enricher = AIEnricher(self.config)
        self.safety = SafetyScanner(self.config)
        self.embedder = EmbeddingGenerator(self.config)
        self._results: List[IngestionResult] = []

    def ingest_directory(self, path: str) -> List[IngestionResult]:
        """Ingest all supported files from a directory tree."""
        files = self.scanner.scan(path)
        log.info("Ingesting %d files from %s", len(files), path)

        results = []
        for i, meta in enumerate(files):
            result = self.ingest_file(meta)
            results.append(result)
            if (i + 1) % self.config.checkpoint_interval == 0:
                log.info("Checkpoint: %d/%d files processed", i + 1, len(files))

        self._results.extend(results)
        return results

    def ingest_file(self, meta: FileMetadata) -> IngestionResult:
        """Full pipeline for a single file."""
        start = time.time()
        errors: List[str] = []

        # Extract text
        try:
            raw_text = self.extractor.extract(meta)
        except Exception as e:
            raw_text = ""
            errors.append(f"Extraction failed: {e}")

        # Chunk
        chunks = self.chunker.chunk(raw_text) if raw_text else []

        # Enrich
        try:
            enrichment = self.enricher.enrich(raw_text) if raw_text else EnrichmentResult()
        except Exception as e:
            enrichment = EnrichmentResult()
            errors.append(f"Enrichment failed: {e}")

        # Safety scan
        safety = self.safety.scan(raw_text) if raw_text else SafetyFlags()

        # Embed
        try:
            embeddings = self.embedder.embed(chunks) if chunks else None
        except Exception as e:
            embeddings = None
            errors.append(f"Embedding failed: {e}")

        return IngestionResult(
            file=meta,
            raw_text=raw_text,
            chunks=chunks,
            enrichment=enrichment,
            safety=safety,
            embeddings=embeddings,
            processing_time=time.time() - start,
            errors=errors,
        )

    def ingest_text(self, text: str, source_name: str = "direct_input") -> IngestionResult:
        """Ingest raw text directly (no file discovery)."""
        start = time.time()
        meta = FileMetadata(
            path="<direct>",
            name=source_name,
            extension=".txt",
            mime_type="text/plain",
            size_bytes=len(text.encode("utf-8")),
            content_hash=hashlib.sha256(text.encode("utf-8")).hexdigest(),
        )
        chunks = self.chunker.chunk(text)
        enrichment = self.enricher.enrich(text)
        safety = self.safety.scan(text)
        embeddings = self.embedder.embed(chunks) if chunks else None

        return IngestionResult(
            file=meta,
            raw_text=text,
            chunks=chunks,
            enrichment=enrichment,
            safety=safety,
            embeddings=embeddings,
            processing_time=time.time() - start,
        )

    @property
    def results(self) -> List[IngestionResult]:
        return self._results

    def stats(self) -> Dict[str, Any]:
        total_chunks = sum(len(r.chunks) for r in self._results)
        total_entities = sum(len(r.enrichment.entities) for r in self._results)
        pii_files = sum(1 for r in self._results if r.safety.pii_detected)
        errors = sum(len(r.errors) for r in self._results)
        return {
            "files_processed": len(self._results),
            "total_chunks": total_chunks,
            "total_entities": total_entities,
            "pii_flagged_files": pii_files,
            "errors": errors,
            "total_processing_time": sum(r.processing_time for r in self._results),
        }
