"""
AME Data Models — shared dataclasses for the Agent Mining Engine.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional


class EntityType(str, Enum):
    ALGORITHM = "algorithm"
    CODE_BLOCK = "code_block"
    LOGIC_RULE = "logic_rule"
    REASONING_PATTERN = "reasoning_pattern"
    QUANTITATIVE_DATA = "quantitative_data"
    WORKFLOW = "workflow"
    SCHEMA = "schema"


class DocumentType(str, Enum):
    PDF = "pdf"
    MD = "md"
    TXT = "txt"
    HTML = "html"


class ExtractionMode(str, Enum):
    FULL_SCAN = "full_scan"
    TARGETED_SCAN = "targeted_scan"
    ALGORITHM_ONLY = "algorithm_only"
    CODE_ONLY = "code_only"
    LOGIC_ONLY = "logic_only"


@dataclass
class Chunk:
    chunk_id: str
    text: str
    heading: Optional[str]
    token_estimate: int
    start_line: int = 0


@dataclass
class ExtractedEntity:
    entity_id: str
    entity_type: EntityType
    raw_excerpt: str
    confidence: float
    source_chunk_id: str
    keywords: List[str] = field(default_factory=list)
    normalized: Optional[Dict[str, Any]] = None


@dataclass
class AgentSpec:
    agent_name: str
    domain: str
    inputs: List[str]
    output_type: str
    rules: List[str]
    source_entities: List[str]
    confidence: float
    description: str = ""


@dataclass
class ExtractionResult:
    source_path: str
    agents: List[AgentSpec]
    extracted_entities: List[ExtractedEntity]
    metadata_index: Dict[str, Any]
    stats: Dict[str, Any]
