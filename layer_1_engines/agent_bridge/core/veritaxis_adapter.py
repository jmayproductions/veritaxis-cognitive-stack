"""
VeritaxisAdapter — loads our 204 agents from layer_3_agents/registry.py
into the UnifiedAgent format.
"""
from __future__ import annotations

import logging
import os
from pathlib import Path
from typing import List, Optional

from ..models import AgentSource, UnifiedAgent

logger = logging.getLogger(__name__)

# Map our category names → canonical capability tags
_CATEGORY_CAPS = {
    "analysis":        ["analysis", "reasoning", "evidence_evaluation"],
    "generation":      ["generation", "content", "narrative"],
    "routing":         ["routing", "orchestration", "planning"],
    "synthesis":       ["synthesis", "integration"],
    "persistence":     ["memory", "persistence", "storage"],
    "ingestion":       ["ingestion", "parsing", "extraction"],
    "monitoring":      ["monitoring", "observability", "health"],
    "security":        ["security", "audit", "compliance"],
    "output":          ["output", "reporting", "formatting"],
    "evolution":       ["learning", "adaptation", "evolution"],
    "orchestration":   ["orchestration", "coordination", "swarm"],
    "governance":      ["governance", "oversight", "control"],
    "action":          ["action", "execution", "command"],
    "validation":      ["validation", "verification", "fact_check"],
    "psychology":      ["psychology", "bias_detection", "behavioral"],
    "geopolitics":     ["geopolitics", "nations", "political_analysis"],
    "investigation":   ["investigation", "osint", "intelligence"],
    "journalism":      ["journalism", "writing", "publishing"],
    "decision":        ["decision", "judgment", "recommendation"],
    "graph":           ["graph", "network", "relationship"],
    "scoring":         ["scoring", "rating", "evaluation"],
}

# Tier assignment based on category
_CATEGORY_TIER = {
    "routing":     0,
    "governance":  0,
    "security":    0,
    "validation":  0,
    "analysis":    1,
    "generation":  1,
    "synthesis":   1,
    "psychology":  1,
    "geopolitics": 1,
    "investigation": 1,
    "journalism":  1,
    "decision":    1,
    "graph":       1,
    "scoring":     1,
    "persistence": 2,
    "ingestion":   2,
    "monitoring":  2,
    "output":      2,
    "action":      2,
    "evolution":   3,
    "orchestration": 1,
}


def load_veritaxis_agents(registry_root: Optional[str] = None) -> List[UnifiedAgent]:
    """
    Load all active Veritaxis agents from layer_3_agents/registry.py.

    Args:
        registry_root: Path to the thinking_types root. Defaults to auto-detected.

    Returns:
        List of UnifiedAgent instances.
    """
    if registry_root is None:
        # Auto-detect: walk up from this file to find thinking_types root
        here = Path(__file__).resolve()
        for parent in here.parents:
            if (parent / "layer_3_agents" / "registry.py").exists():
                registry_root = str(parent)
                break

    if registry_root is None:
        logger.warning("Could not locate layer_3_agents/registry.py — returning empty")
        return []

    # Validate the path actually contains our registry before importing
    registry_py = Path(registry_root) / "layer_3_agents" / "registry.py"
    if not registry_py.exists():
        logger.warning("No layer_3_agents/registry.py at %s — returning empty", registry_root)
        return []

    import sys
    if registry_root not in sys.path:
        sys.path.insert(0, registry_root)

    try:
        from layer_3_agents.registry import AgentRegistry
        reg = AgentRegistry()
        reg.load()
        active = reg.list_active()
        logger.info("Veritaxis: loaded %d active agents", len(active))
    except Exception as e:
        logger.error("Failed to load Veritaxis registry: %s", e)
        return []

    agents: List[UnifiedAgent] = []
    for spec in active:
        cat = (spec.category or "").lower().strip()
        base_caps = _CATEGORY_CAPS.get(cat, [cat]) if cat else []
        all_caps  = list(dict.fromkeys(base_caps + (spec.capability_tags or [])))
        tier = _CATEGORY_TIER.get(cat, 1)

        agents.append(UnifiedAgent(
            agent_id        = f"veritaxis:{spec.id}",
            key             = spec.id,
            name            = spec.name,
            source          = AgentSource.VERITAXIS,
            category        = cat or "general",
            capability_tags = all_caps,
            description     = (spec.body or "")[:200].strip(),
            status          = spec.status,
            tier            = tier,
            dependencies    = spec.dependencies or [],
            collaborators   = spec.collaborators or [],
            raw_meta        = spec.to_dict(),
        ))

    logger.info("Veritaxis adapter: %d agents normalised", len(agents))
    return agents
