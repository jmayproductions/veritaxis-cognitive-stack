"""Tests for the Universal Ingestion Engine."""

import os
import tempfile
import pytest
from layer_1_engines.universal_ingestion_engine import (
    ChunkStrategy,
    IngestionConfig,
    FileMetadata,
    Chunk,
    EnrichmentResult,
    SafetyFlags,
    IngestionResult,
    FileScanner,
    TextExtractor,
    TextChunker,
    AIEnricher,
    SafetyScanner,
    UniversalIngestionEngine,
)


# ── IngestionConfig ───────────────────────────────────────────────────────────

class TestIngestionConfig:
    def test_defaults(self):
        config = IngestionConfig()
        assert config.chunk_strategy == ChunkStrategy.SENTENCE
        assert config.chunk_size == 1000
        assert config.chunk_overlap == 200
        assert config.deduplicate is True
        assert config.enable_pii_detection is True
        assert ".txt" in config.supported_extensions

    def test_custom_config(self):
        config = IngestionConfig(chunk_strategy=ChunkStrategy.FIXED, chunk_size=500)
        assert config.chunk_strategy == ChunkStrategy.FIXED
        assert config.chunk_size == 500

    def test_chunk_strategy_enum(self):
        assert ChunkStrategy.SENTENCE.value == "sentence"
        assert ChunkStrategy.PARAGRAPH.value == "paragraph"
        assert ChunkStrategy.FIXED.value == "fixed"


# ── FileScanner ───────────────────────────────────────────────────────────────

class TestFileScanner:
    def test_scan_directory(self, tmp_path):
        # Create test files
        (tmp_path / "file1.txt").write_text("hello world", encoding="utf-8")
        (tmp_path / "file2.md").write_text("# header", encoding="utf-8")
        (tmp_path / "ignored.xyz").write_text("no", encoding="utf-8")

        config = IngestionConfig()
        scanner = FileScanner(config)
        results = scanner.scan(str(tmp_path))

        assert len(results) == 2
        names = [m.name for m in results]
        assert "file1.txt" in names
        assert "file2.md" in names

    def test_scan_single_file(self, tmp_path):
        f = tmp_path / "test.txt"
        f.write_text("content", encoding="utf-8")
        config = IngestionConfig()
        scanner = FileScanner(config)
        results = scanner.scan(str(f))
        assert len(results) == 1
        assert results[0].name == "test.txt"

    def test_deduplication(self, tmp_path):
        content = "identical content for dedup test"
        (tmp_path / "a.txt").write_text(content, encoding="utf-8")
        (tmp_path / "b.txt").write_text(content, encoding="utf-8")

        config = IngestionConfig(deduplicate=True)
        scanner = FileScanner(config)
        results = scanner.scan(str(tmp_path))
        assert len(results) == 1  # deduped

    def test_no_deduplication(self, tmp_path):
        content = "identical content"
        (tmp_path / "a.txt").write_text(content, encoding="utf-8")
        (tmp_path / "b.txt").write_text(content, encoding="utf-8")

        config = IngestionConfig(deduplicate=False)
        scanner = FileScanner(config)
        results = scanner.scan(str(tmp_path))
        assert len(results) == 2

    def test_missing_path_raises(self):
        config = IngestionConfig()
        scanner = FileScanner(config)
        with pytest.raises(FileNotFoundError):
            scanner.scan("/nonexistent/path/xyz")

    def test_file_metadata_fields(self, tmp_path):
        f = tmp_path / "test.txt"
        f.write_text("test content", encoding="utf-8")
        config = IngestionConfig()
        scanner = FileScanner(config)
        results = scanner.scan(str(f))
        meta = results[0]
        assert meta.extension == ".txt"
        assert meta.size_bytes > 0
        assert len(meta.content_hash) == 64  # SHA-256 hex

    def test_max_file_size_filter(self, tmp_path):
        f = tmp_path / "big.txt"
        f.write_text("x" * 1000, encoding="utf-8")
        # Set max size to 0.0001 MB (~100 bytes)
        config = IngestionConfig(max_file_size_mb=0.0001)
        scanner = FileScanner(config)
        results = scanner.scan(str(f))
        assert len(results) == 0


# ── TextExtractor ─────────────────────────────────────────────────────────────

class TestTextExtractor:
    def test_extract_txt(self, tmp_path):
        f = tmp_path / "test.txt"
        f.write_text("Hello, world! This is a test.", encoding="utf-8")
        meta = FileMetadata(
            path=str(f), name="test.txt", extension=".txt",
            mime_type="text/plain", size_bytes=f.stat().st_size,
            content_hash="abc",
        )
        extractor = TextExtractor()
        text = extractor.extract(meta)
        assert "Hello" in text
        assert "world" in text

    def test_extract_md(self, tmp_path):
        f = tmp_path / "test.md"
        f.write_text("# Title\n\nSome content here.", encoding="utf-8")
        meta = FileMetadata(
            path=str(f), name="test.md", extension=".md",
            mime_type="text/markdown", size_bytes=f.stat().st_size,
            content_hash="abc",
        )
        extractor = TextExtractor()
        text = extractor.extract(meta)
        assert "Title" in text

    def test_extract_unknown_extension(self, tmp_path):
        f = tmp_path / "test.xyz"
        f.write_text("content", encoding="utf-8")
        meta = FileMetadata(
            path=str(f), name="test.xyz", extension=".xyz",
            mime_type="application/octet-stream", size_bytes=7,
            content_hash="abc",
        )
        extractor = TextExtractor()
        text = extractor.extract(meta)
        assert text == ""  # Unknown extension returns empty


# ── TextChunker ───────────────────────────────────────────────────────────────

class TestTextChunker:
    def test_chunk_sentence_strategy(self):
        config = IngestionConfig(chunk_strategy=ChunkStrategy.SENTENCE, chunk_size=100)
        chunker = TextChunker(config)
        text = "First sentence here. Second sentence follows. Third sentence ends."
        chunks = chunker.chunk(text)
        assert len(chunks) >= 1
        assert all(isinstance(c, Chunk) for c in chunks)

    def test_chunk_paragraph_strategy(self):
        config = IngestionConfig(chunk_strategy=ChunkStrategy.PARAGRAPH, chunk_size=200)
        chunker = TextChunker(config)
        text = "First paragraph.\n\nSecond paragraph.\n\nThird paragraph."
        chunks = chunker.chunk(text)
        assert len(chunks) >= 1

    def test_chunk_fixed_strategy(self):
        config = IngestionConfig(chunk_strategy=ChunkStrategy.FIXED, chunk_size=50, chunk_overlap=10)
        chunker = TextChunker(config)
        text = "a" * 200
        chunks = chunker.chunk(text)
        assert len(chunks) > 1
        for c in chunks:
            assert c.strategy == "fixed"

    def test_empty_text_returns_no_chunks(self):
        config = IngestionConfig()
        chunker = TextChunker(config)
        chunks = chunker.chunk("")
        assert chunks == []

    def test_chunk_indices(self):
        config = IngestionConfig(chunk_strategy=ChunkStrategy.FIXED, chunk_size=30, chunk_overlap=0)
        chunker = TextChunker(config)
        chunks = chunker.chunk("a" * 100)
        for i, c in enumerate(chunks):
            assert c.index == i

    def test_chunk_has_text(self):
        config = IngestionConfig(chunk_strategy=ChunkStrategy.SENTENCE, chunk_size=1000)
        chunker = TextChunker(config)
        chunks = chunker.chunk("Short text. Another sentence.")
        for c in chunks:
            assert len(c.text) > 0

    def test_large_text_splits(self):
        config = IngestionConfig(chunk_strategy=ChunkStrategy.FIXED, chunk_size=100, chunk_overlap=0)
        chunker = TextChunker(config)
        text = " ".join(f"word{i}" for i in range(200))
        chunks = chunker.chunk(text)
        assert len(chunks) > 1


# ── AIEnricher ────────────────────────────────────────────────────────────────

class TestAIEnricher:
    def test_enrich_returns_result(self):
        config = IngestionConfig()
        enricher = AIEnricher(config)
        result = enricher.enrich("Python is a programming language used for data science.")
        assert isinstance(result, EnrichmentResult)

    def test_keyphrases_extracted(self):
        config = IngestionConfig(enable_keyphrase=True)
        enricher = AIEnricher(config)
        result = enricher.enrich("Machine learning and artificial intelligence are transforming technology industry.")
        assert isinstance(result.keyphrases, list)
        assert len(result.keyphrases) > 0

    def test_keyphrases_disabled(self):
        config = IngestionConfig(enable_keyphrase=False)
        enricher = AIEnricher(config)
        result = enricher.enrich("Some text content here with words.")
        assert result.keyphrases == []

    def test_stopwords_filtered(self):
        config = IngestionConfig(enable_keyphrase=True)
        enricher = AIEnricher(config)
        result = enricher.enrich("the and for are but not you all can had")
        # Common stopwords should not dominate keyphrases
        for kp in result.keyphrases:
            assert kp not in {"the", "and", "for", "are", "but", "not"}

    def test_language_detection_disabled(self):
        config = IngestionConfig(enable_language_detection=False)
        enricher = AIEnricher(config)
        result = enricher.enrich("Hello world")
        assert result.language == "unknown"

    def test_ner_disabled(self):
        config = IngestionConfig(enable_ner=False)
        enricher = AIEnricher(config)
        result = enricher.enrich("Barack Obama visited Washington")
        assert result.entities == []

    def test_empty_text(self):
        config = IngestionConfig()
        enricher = AIEnricher(config)
        result = enricher.enrich("")
        assert isinstance(result, EnrichmentResult)


# ── SafetyScanner ─────────────────────────────────────────────────────────────

class TestSafetyScanner:
    def test_clean_text_is_safe(self):
        config = IngestionConfig(enable_pii_detection=True)
        scanner = SafetyScanner(config)
        flags = scanner.scan("The sky is blue and water flows in rivers.")
        assert flags.safe is True
        assert flags.pii_detected == []

    def test_email_detected(self):
        config = IngestionConfig(enable_pii_detection=True)
        scanner = SafetyScanner(config)
        flags = scanner.scan("Contact us at user@example.com for more info.")
        assert not flags.safe
        types = [p["type"] for p in flags.pii_detected]
        assert "email" in types

    def test_phone_detected(self):
        config = IngestionConfig(enable_pii_detection=True)
        scanner = SafetyScanner(config)
        flags = scanner.scan("Call us at 555-123-4567 today.")
        assert not flags.safe
        types = [p["type"] for p in flags.pii_detected]
        assert "phone" in types

    def test_ssn_detected(self):
        config = IngestionConfig(enable_pii_detection=True)
        scanner = SafetyScanner(config)
        flags = scanner.scan("SSN: 123-45-6789")
        types = [p["type"] for p in flags.pii_detected]
        assert "ssn" in types

    def test_pii_disabled(self):
        config = IngestionConfig(enable_pii_detection=False)
        scanner = SafetyScanner(config)
        flags = scanner.scan("Email: user@example.com Phone: 555-123-4567")
        assert flags.pii_detected == []
        assert flags.safe is True

    def test_safety_flags_defaults(self):
        flags = SafetyFlags()
        assert flags.safe is True
        assert flags.nsfw is False
        assert flags.toxicity_score == 0.0
        assert flags.pii_detected == []


# ── UniversalIngestionEngine (full pipeline) ──────────────────────────────────

class TestUniversalIngestionEngine:
    def test_ingest_text(self):
        engine = UniversalIngestionEngine()
        result = engine.ingest_text("Python is a great programming language for data science.")
        assert isinstance(result, IngestionResult)
        assert result.raw_text != ""
        assert len(result.chunks) > 0

    def test_ingest_text_source_name(self):
        engine = UniversalIngestionEngine()
        result = engine.ingest_text("Some text", source_name="test_source")
        assert result.file.name == "test_source"

    def test_ingest_text_chunks_populated(self):
        engine = UniversalIngestionEngine()
        long_text = " ".join(f"word{i}" for i in range(300))
        result = engine.ingest_text(long_text)
        assert len(result.chunks) >= 1

    def test_ingest_text_enrichment(self):
        engine = UniversalIngestionEngine()
        result = engine.ingest_text("Machine learning and AI are transforming industries.")
        assert isinstance(result.enrichment, EnrichmentResult)
        assert isinstance(result.enrichment.keyphrases, list)

    def test_ingest_text_safety_scan(self):
        engine = UniversalIngestionEngine()
        result = engine.ingest_text("Contact: user@example.com")
        assert isinstance(result.safety, SafetyFlags)

    def test_ingest_text_processing_time(self):
        engine = UniversalIngestionEngine()
        result = engine.ingest_text("short text")
        assert result.processing_time >= 0.0

    def test_ingest_file(self, tmp_path):
        f = tmp_path / "test.txt"
        f.write_text("Hello world. This is test content for ingestion.", encoding="utf-8")
        config = IngestionConfig()
        scanner = FileScanner(config)
        metas = scanner.scan(str(f))
        engine = UniversalIngestionEngine(config)
        result = engine.ingest_file(metas[0])
        assert isinstance(result, IngestionResult)
        assert "Hello" in result.raw_text

    def test_ingest_directory(self, tmp_path):
        (tmp_path / "a.txt").write_text("File A content here.", encoding="utf-8")
        (tmp_path / "b.txt").write_text("File B content here.", encoding="utf-8")
        engine = UniversalIngestionEngine()
        results = engine.ingest_directory(str(tmp_path))
        assert len(results) == 2
        assert all(isinstance(r, IngestionResult) for r in results)

    def test_stats_after_ingestion(self, tmp_path):
        (tmp_path / "a.txt").write_text("Some text here.", encoding="utf-8")
        engine = UniversalIngestionEngine()
        engine.ingest_directory(str(tmp_path))
        stats = engine.stats()
        assert stats["files_processed"] == 1
        assert "total_chunks" in stats
        assert "total_entities" in stats
        assert "errors" in stats

    def test_results_property(self):
        engine = UniversalIngestionEngine()
        engine.ingest_text("text 1")
        engine.ingest_text("text 2")
        # ingest_text does NOT add to self._results — only ingest_directory does
        assert isinstance(engine.results, list)

    def test_content_hash_computed(self):
        engine = UniversalIngestionEngine()
        result = engine.ingest_text("deterministic content")
        assert len(result.file.content_hash) == 64

    def test_pii_flagged_in_stats(self, tmp_path):
        (tmp_path / "pii.txt").write_text("Email: user@example.com", encoding="utf-8")
        engine = UniversalIngestionEngine()
        engine.ingest_directory(str(tmp_path))
        stats = engine.stats()
        assert stats["pii_flagged_files"] >= 1

    def test_custom_config(self):
        config = IngestionConfig(chunk_strategy=ChunkStrategy.FIXED, chunk_size=50, chunk_overlap=0)
        engine = UniversalIngestionEngine(config)
        result = engine.ingest_text("a" * 200)
        assert len(result.chunks) > 1

    def test_ingestion_result_fields(self):
        engine = UniversalIngestionEngine()
        result = engine.ingest_text("test content for field validation")
        assert hasattr(result, "file")
        assert hasattr(result, "raw_text")
        assert hasattr(result, "chunks")
        assert hasattr(result, "enrichment")
        assert hasattr(result, "safety")
        assert hasattr(result, "processing_time")
        assert hasattr(result, "errors")

    def test_chunk_dataclass(self):
        c = Chunk(text="hello", index=0, start_char=0, end_char=5, strategy="sentence")
        assert c.text == "hello"
        assert c.index == 0
        assert c.strategy == "sentence"
