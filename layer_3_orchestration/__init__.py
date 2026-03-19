"""
Layer 3 Orchestration — Agent routing, registry, and execution harness.

Modules:
    agent_registry  — Parse + index all 177 agent MD specs
    agent_routing   — Capability matching, DAG construction, routing engine
"""

from .agent_registry import AgentRegistry, AgentSpec, AgentStatus

__all__ = ["AgentRegistry", "AgentSpec", "AgentStatus"]
