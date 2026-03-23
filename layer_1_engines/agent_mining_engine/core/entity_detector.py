"""
Entity Detector + Extractor — identifies intelligence units in text chunks.

Entity types: algorithm, code_block, logic_rule, reasoning_pattern,
              quantitative_data, workflow, schema

Detection method: regex triggers + confidence scoring.
"""
from __future__ import annotations

import re
import uuid
from typing import Dict, List, Optional, Set

from ..models import Chunk, EntityType, ExtractedEntity, ExtractionMode


class EntityDetector:
    """Detect and extract entities from text chunks via regex heuristics."""

    # ── Trigger patterns per entity type ──────────────────────────────────

    _ALGORITHM_PATTERNS = [
        r"\balgorithm\b", r"\bpseudocode\b", r"\bprocedure\b",
        r"\bfor each\b", r"\bfor every\b", r"\biterate\b",
        r"\bstep\s+\d+\b", r"\bcomplexity\b", r"\bO\([^)]+\)",
        r"\binput[s]?:?\s", r"\boutput[s]?:?\s",
    ]

    _CODE_BLOCK_PATTERNS = [
        r"```[\s\S]*?```",
        r"~~~[\s\S]*?~~~",
        r"^\s{4,}\S",
        r"\bdef\s+\w+\s*\(", r"\bfunction\s+\w+\s*\(",
        r"\bclass\s+\w+\b", r"\breturn\s+\w+",
        r"\bimport\s+\w+", r"\bfrom\s+\w+\s+import\b",
    ]

    _LOGIC_RULE_PATTERNS = [
        r"\bIF\b.{1,100}\bTHEN\b", r"\bif\b.{1,80}\bthen\b",
        r"\bWHEN\b.{1,100}\bTHEN\b", r"→|->",
        r"\bmust\b", r"\bshould\b", r"\balways\b", r"\bnever\b",
        r"\btrigger:?\s", r"\bcondition:?\s",
        r"\bunless\b", r"\botherwise\b",
    ]

    _REASONING_PATTERNS = [
        r"\btherefore\b", r"\bthus\b", r"\bbecause\b", r"\bhence\b",
        r"\bsince\b", r"\bimplies\b", r"\bevidence\b",
        r"\bhypothesis\b", r"\bassumption\b", r"\bpremise\b",
        r"\bconclusion\b", r"\bcausal\b", r"\bcorrelation\b",
        r"\bprobabilistic\b", r"\binfer\b",
    ]

    _QUANTITATIVE_PATTERNS = [
        r"\b\d+(?:\.\d+)?%\b",
        r"\bscore\b", r"\bweight\b", r"\bthreshold\b",
        r"\bprobability\b", r"\bcoefficient\b",
        r"\b\d+\s*(?:ms|sec|km|mb|gb|kb|tokens)\b",
        r"=\s*\d+(?:\.\d+)?", r"\bmetric\b", r"\brate\b",
    ]

    _WORKFLOW_PATTERNS = [
        r"\bpipeline\b", r"\bstage\b", r"\bphase\b",
        r"\bworkflow\b", r"\bDAG\b",
        r"→\s*\w+\s*→", r"->\s*\w+\s*->",
        r"\bstep\s+\d+.*step\s+\d+\b",
        r"\bfirst\b.{1,50}\bthen\b.{1,50}\bfinally\b",
        r"\bnode\b.{1,30}\bedge\b",
    ]

    _SCHEMA_PATTERNS = [
        r"\bschema\b", r"\bfields:?\s", r"\bproperties:?\s",
        r"\btype:\s+\w+", r"\brequired:?\s", r"\boptional:?\s",
        r'"\$schema"', r"\bjson\s+schema\b", r"\byaml\b",
    ]

    _TYPE_PATTERNS: Dict[EntityType, List[str]] = {
        EntityType.CODE_BLOCK: _CODE_BLOCK_PATTERNS,
        EntityType.ALGORITHM: _ALGORITHM_PATTERNS,
        EntityType.LOGIC_RULE: _LOGIC_RULE_PATTERNS,
        EntityType.WORKFLOW: _WORKFLOW_PATTERNS,
        EntityType.SCHEMA: _SCHEMA_PATTERNS,
        EntityType.QUANTITATIVE_DATA: _QUANTITATIVE_PATTERNS,
        EntityType.REASONING_PATTERN: _REASONING_PATTERNS,
    }

    _MODE_TYPES: Dict[ExtractionMode, Set[EntityType]] = {
        ExtractionMode.ALGORITHM_ONLY: {EntityType.ALGORITHM},
        ExtractionMode.CODE_ONLY: {EntityType.CODE_BLOCK},
        ExtractionMode.LOGIC_ONLY: {EntityType.LOGIC_RULE},
    }

    def __init__(self, confidence_threshold: float = 0.75):
        self._threshold = confidence_threshold
        self._compiled: Dict[EntityType, List[re.Pattern]] = {
            etype: [
                re.compile(p, re.IGNORECASE | re.MULTILINE)
                for p in patterns
            ]
            for etype, patterns in self._TYPE_PATTERNS.items()
        }

    def detect(
        self,
        chunks: List[Chunk],
        mode: ExtractionMode = ExtractionMode.FULL_SCAN,
    ) -> List[ExtractedEntity]:
        """Detect and extract entities from a list of chunks."""
        active: Set[EntityType] = self._MODE_TYPES.get(mode, set(EntityType))
        entities: List[ExtractedEntity] = []

        for chunk in chunks:
            if EntityType.CODE_BLOCK in active:
                entities.extend(self._extract_fenced_code(chunk))

            for etype in active:
                if etype == EntityType.CODE_BLOCK:
                    continue
                entity = self._score_chunk(chunk, etype)
                if entity and entity.confidence >= self._threshold:
                    entities.append(entity)

        return self._dedup(entities)

    def _extract_fenced_code(self, chunk: Chunk) -> List[ExtractedEntity]:
        """Extract literal fenced code blocks at high confidence."""
        pattern = re.compile(r"```(\w*)\n([\s\S]*?)```", re.MULTILINE)
        entities: List[ExtractedEntity] = []
        for m in pattern.finditer(chunk.text):
            lang = m.group(1)
            code = m.group(2).strip()
            if len(code) < 10:
                continue
            kws = ([lang] if lang else []) + re.findall(
                r"\b(?:def|class|function|return|import)\b", code
            )
            entities.append(
                ExtractedEntity(
                    entity_id=str(uuid.uuid4())[:8],
                    entity_type=EntityType.CODE_BLOCK,
                    raw_excerpt=m.group(0),
                    confidence=0.97,
                    source_chunk_id=chunk.chunk_id,
                    keywords=list(set(kws[:10])),
                )
            )
        return entities

    def _score_chunk(
        self, chunk: Chunk, etype: EntityType
    ) -> Optional[ExtractedEntity]:
        """Score a chunk for a given entity type."""
        hits = 0
        keywords: List[str] = []

        for pattern in self._compiled[etype]:
            matches = pattern.findall(chunk.text)
            if matches:
                hits += 1
                first = matches[0]
                keywords.append(first if isinstance(first, str) else first[0])

        if hits == 0:
            return None

        confidence = min(1.0, 0.5 + hits * 0.1)
        return ExtractedEntity(
            entity_id=str(uuid.uuid4())[:8],
            entity_type=etype,
            raw_excerpt=chunk.text[:600].strip(),
            confidence=round(confidence, 3),
            source_chunk_id=chunk.chunk_id,
            keywords=list(set(str(k)[:40] for k in keywords[:8])),
        )

    def _dedup(self, entities: List[ExtractedEntity]) -> List[ExtractedEntity]:
        """Keep highest-confidence entity per (type, chunk) pair."""
        seen: Dict[tuple, ExtractedEntity] = {}
        for e in sorted(entities, key=lambda x: x.confidence, reverse=True):
            key = (e.entity_type, e.source_chunk_id)
            if key not in seen:
                seen[key] = e
        return list(seen.values())
