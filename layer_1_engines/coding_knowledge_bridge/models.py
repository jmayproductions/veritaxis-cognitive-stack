"""
CodingKnowledgeBridge — shared models.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional


class ResultKind(str, Enum):
    SKILL    = "skill"
    FUNCTION = "function"
    PATTERN  = "pattern"
    AGENT    = "agent"


@dataclass
class UnifiedResult:
    """A single result from a cross-system knowledge query."""
    kind:        ResultKind
    name:        str
    description: str
    language:    Optional[str]          = None
    source:      Optional[str]          = None    # e.g. "CKI built-in" / "veritaxis" / "codeskull"
    tags:        List[str]              = field(default_factory=list)
    confidence:  float                  = 1.0
    payload:     Dict[str, Any]         = field(default_factory=dict)   # raw underlying object

    def to_dict(self) -> Dict[str, Any]:
        return {
            "kind":        self.kind.value,
            "name":        self.name,
            "description": self.description,
            "language":    self.language,
            "source":      self.source,
            "tags":        self.tags,
            "confidence":  self.confidence,
        }


@dataclass
class QueryResponse:
    """Full response to a bridge query."""
    query:    str
    results:  List[UnifiedResult]
    skills:   List[UnifiedResult]   = field(default_factory=list)
    functions: List[UnifiedResult]  = field(default_factory=list)
    agents:   List[UnifiedResult]   = field(default_factory=list)
    patterns: List[UnifiedResult]   = field(default_factory=list)
    total:    int                   = 0

    def __post_init__(self):
        self.total = len(self.results)


@dataclass
class RAGChunk:
    """
    A chunk ready for RAG ingestion.

    Each chunk has:
      - content: the text to embed
      - metadata: filtering/attribution fields
    """
    chunk_id:  str
    content:   str
    metadata:  Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id":       self.chunk_id,
            "content":  self.content,
            "metadata": self.metadata,
        }


@dataclass
class BridgeStats:
    """Statistics across both knowledge systems."""
    cki_skills:     int
    cki_functions:  int
    cki_patterns:   int
    agent_veritaxis: int
    agent_codeskull: int
    total_agents:   int
    shared_tags:    List[str] = field(default_factory=list)

    @property
    def total_knowledge_items(self) -> int:
        return self.cki_skills + self.cki_functions + self.cki_patterns + self.total_agents
