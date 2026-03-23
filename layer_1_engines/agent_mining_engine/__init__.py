"""
Agent Mining Engine (AME v1.0)

Domain: Document Intelligence → Agent Synthesis

Extracts algorithms, logic, code, reasoning, and quantifiable data
from documents and converts them into modular agent systems.

Usage:
    from layer_1_engines.agent_mining_engine import AgentMiningEngine

    ame = AgentMiningEngine()
    result = ame.run("path/to/document.md")

    for agent in result.agents:
        print(ame.packager.to_md(agent))
"""
from __future__ import annotations

import logging
import re
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

from .models import (
    AgentSpec,
    DocumentType,
    ExtractedEntity,
    ExtractionMode,
    ExtractionResult,
)
from .core import (
    AgentPackager,
    AgentSynthesizer,
    Chunker,
    EntityDetector,
    IntelligenceIndexer,
    Ingestor,
    Normalizer,
)

__version__ = "1.0.0"
logger = logging.getLogger(__name__)


class AgentMiningEngine:
    """
    8-stage Document Intelligence → Agent Synthesis pipeline.

    Stages:
        1. Ingestion      — load + normalize document
        2. Chunking       — semantic segmentation
        3. Detection      — identify entity types
        4. Extraction     — extract raw entities with confidence
        5. Normalization  — structure raw entities
        6. Synthesis      — convert entities → agent specs
        7. Packaging      — export as md / json / hybrid (on-demand)
        8. Indexing       — build searchable intelligence index
    """

    def __init__(
        self,
        chunk_size: int = 3000,
        confidence_threshold: float = 0.75,
    ) -> None:
        self._chunk_size = chunk_size
        self._threshold = confidence_threshold

        self.ingestor = Ingestor()
        self.chunker = Chunker(chunk_size=chunk_size)
        self.detector = EntityDetector(confidence_threshold=confidence_threshold)
        self.normalizer = Normalizer()
        self.synthesizer = AgentSynthesizer()
        self.packager = AgentPackager()
        self.indexer = IntelligenceIndexer()

    def run(
        self,
        document_path: str,
        doc_type: Optional[str] = None,
        mode: ExtractionMode = ExtractionMode.FULL_SCAN,
    ) -> ExtractionResult:
        """
        Run the full AME pipeline on a document file.

        Args:
            document_path: Path to document (.pdf, .md, .txt, .html)
            doc_type:      Force document type (auto-detected if None)
            mode:          Extraction mode

        Returns:
            ExtractionResult with agents, entities, and index
        """
        t0 = time.perf_counter()
        logger.info("AME: starting extraction on %s (mode=%s)", document_path, mode)

        text = self.ingestor.load(document_path, doc_type)
        return self._process(text, document_path, mode, t0)

    def run_string(
        self,
        content: str,
        source_label: str = "<string>",
        mode: ExtractionMode = ExtractionMode.FULL_SCAN,
    ) -> ExtractionResult:
        """Run AME on an in-memory string (no file I/O)."""
        t0 = time.perf_counter()
        text = self.ingestor.load_string(content)
        return self._process(text, source_label, mode, t0)

    def _process(
        self,
        text: str,
        source_label: str,
        mode: ExtractionMode,
        t0: float,
    ) -> ExtractionResult:
        chunks = self.chunker.chunk(text)
        logger.debug("AME S2: %d chunks", len(chunks))

        entities = self.detector.detect(chunks, mode=mode)
        logger.debug("AME S3+4: %d entities", len(entities))

        entities = self.normalizer.normalize_all(entities)

        agents = self.synthesizer.synthesize(entities)
        logger.debug("AME S6: %d agents", len(agents))

        self.indexer.index_entities(entities)
        self.indexer.index_agents(agents)

        duration_ms = int((time.perf_counter() - t0) * 1000)
        stats: Dict[str, Any] = {
            **self.indexer.get_stats(),
            "duration_ms": duration_ms,
            "chunks": len(chunks),
        }

        logger.info(
            "AME: complete in %dms — %d entities → %d agents",
            duration_ms, len(entities), len(agents),
        )

        return ExtractionResult(
            source_path=source_label,
            agents=agents,
            extracted_entities=entities,
            metadata_index=self.indexer.to_dict(),
            stats=stats,
        )

    def export_agents(
        self,
        result: ExtractionResult,
        output_dir: str,
        format: str = "md",
    ) -> List[str]:
        """
        Write agent files to disk.

        Args:
            result:     ExtractionResult from run() or run_string()
            output_dir: Directory to write files into
            format:     "md", "json", or "hybrid"

        Returns:
            List of written file paths
        """
        out = Path(output_dir)
        out.mkdir(parents=True, exist_ok=True)
        written: List[str] = []

        for agent in result.agents:
            safe = re.sub(r"[^\w\-]", "_", agent.agent_name)
            if format in ("md", "hybrid"):
                p = out / f"{safe}.md"
                p.write_text(self.packager.to_md(agent), encoding="utf-8")
                written.append(str(p))
            if format in ("json", "hybrid"):
                p = out / f"{safe}.json"
                p.write_text(self.packager.to_json_string(agent), encoding="utf-8")
                written.append(str(p))

        logger.info("AME: exported %d files to %s", len(written), output_dir)
        return written

    def search(self, query: str, top_k: int = 10) -> List[Dict[str, Any]]:
        """Search the intelligence index for agents and entities."""
        return self.indexer.search(query, top_k=top_k)


__all__ = [
    "AgentMiningEngine",
    "ExtractionMode",
    "DocumentType",
    "ExtractionResult",
    "AgentSpec",
    "ExtractedEntity",
]


def get_ame_agent() -> Dict[str, Any]:
    """Return agent registry entry for AME."""
    return {
        "id": "agent_mining_engine",
        "name": "Agent Mining Engine",
        "version": __version__,
        "capabilities": [
            "document_ingestion",
            "entity_detection",
            "agent_synthesis",
            "intelligence_indexing",
        ],
        "engine": AgentMiningEngine,
    }
