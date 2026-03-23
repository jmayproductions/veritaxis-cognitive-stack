"""
LangGraph Template Library
-------------------------

Provides ready-to-use LangGraph graph definitions inspired by Taulli's agent patterns.
These templates emphasise modular graph composition, control flow, and guard rails.

Templates included:
- research_graph: planner → researcher → critic loop with optional memory update
- synthesis_graph: multi-source combine followed by validator and publisher
- escalation_graph: watchdog monitoring with fallback to human reviewer

The functions return dictionaries describing graph nodes and edges to integrate with
LangGraph builders elsewhere in the codebase.
"""

from __future__ import annotations

from typing import Any, Dict, List


def research_graph() -> Dict[str, Any]:
    return {
        "id": "research_graph",
        "nodes": [
            {"id": "planner", "type": "agent", "role": "planner"},
            {"id": "researcher", "type": "agent", "role": "analyst"},
            {"id": "critic", "type": "agent", "role": "critic"},
            {"id": "memory", "type": "tool", "action": "update_memory"},
        ],
        "edges": [
            {"source": "planner", "target": "researcher", "condition": "plan_ready"},
            {"source": "researcher", "target": "critic", "condition": "draft_ready"},
            {"source": "critic", "target": "researcher", "condition": "needs_revision"},
            {"source": "critic", "target": "memory", "condition": "accepted"},
        ],
    }


def synthesis_graph() -> Dict[str, Any]:
    return {
        "id": "synthesis_graph",
        "nodes": [
            {"id": "ingest_a", "type": "tool", "action": "fetch_source_a"},
            {"id": "ingest_b", "type": "tool", "action": "fetch_source_b"},
            {"id": "synthesizer", "type": "agent", "role": "synthesizer"},
            {"id": "validator", "type": "agent", "role": "validator"},
            {"id": "publisher", "type": "agent", "role": "publisher"},
        ],
        "edges": [
            {"source": "ingest_a", "target": "synthesizer"},
            {"source": "ingest_b", "target": "synthesizer"},
            {"source": "synthesizer", "target": "validator"},
            {"source": "validator", "target": "synthesizer", "condition": "needs_fix"},
            {"source": "validator", "target": "publisher", "condition": "approved"},
        ],
    }


def escalation_graph() -> Dict[str, Any]:
    return {
        "id": "escalation_graph",
        "nodes": [
            {"id": "watchdog", "type": "agent", "role": "monitor"},
            {"id": "primary", "type": "agent", "role": "producer"},
            {"id": "fallback", "type": "agent", "role": "reviewer"},
            {"id": "human", "type": "human", "role": "human_reviewer"},
        ],
        "edges": [
            {"source": "primary", "target": "watchdog"},
            {"source": "watchdog", "target": "fallback", "condition": "alert"},
            {"source": "fallback", "target": "primary", "condition": "resolved"},
            {"source": "fallback", "target": "human", "condition": "escalate"},
        ],
    }


def list_templates() -> List[str]:
    return ["research_graph", "synthesis_graph", "escalation_graph"]
