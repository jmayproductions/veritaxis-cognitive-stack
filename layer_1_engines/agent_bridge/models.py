"""
AgentBridge Models — unified agent representation across both registries.
"""
from __future__ import annotations

from dataclasses import dataclass, field, asdict
from enum import Enum
from typing import Any, Dict, List, Optional


class AgentSource(str, Enum):
    VERITAXIS  = "veritaxis"   # Our 204 agents in layer_3_agents/
    CODESKULL  = "codeskull"   # CodeSkull's 211 agents in Parmenion


@dataclass
class UnifiedAgent:
    """
    Normalised agent representation spanning both registries.

    All fields are populated regardless of source; missing data is filled
    with sensible defaults so consumers don't need to branch on source.
    """
    agent_id:       str                  # Globally unique: "<source>:<key>"
    key:            str                  # Native key in originating registry
    name:           str
    source:         AgentSource
    category:       str                  # High-level grouping
    capability_tags: List[str]           # Capability keywords for routing
    description:    str    = ""
    status:         str    = "active"
    tier:           int    = 1           # 0=system, 1=specialized, 2=support, 3=experimental
    icon:           str    = "🤖"
    dependencies:   List[str] = field(default_factory=list)
    collaborators:  List[str] = field(default_factory=list)
    raw_meta:       Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        d = asdict(self)
        d["source"] = self.source.value
        return d


@dataclass
class RoutingResult:
    """Result of a bridge routing query."""
    query:       str
    agents:      List[UnifiedAgent]
    total_found: int
    sources:     Dict[str, int]   # {source: count}

    def to_dict(self) -> Dict[str, Any]:
        return {
            "query":       self.query,
            "total_found": self.total_found,
            "sources":     self.sources,
            "agents":      [a.to_dict() for a in self.agents],
        }


@dataclass
class BridgeStats:
    veritaxis_count: int
    codeskull_count:  int
    total_count:      int
    total_capabilities: int
    shared_capabilities: List[str]

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


__all__ = ["AgentSource", "UnifiedAgent", "RoutingResult", "BridgeStats"]
