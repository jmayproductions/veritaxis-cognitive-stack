"""
AgentRegistry — Executable Python registry for all 145+ agent specifications.

Parses YAML frontmatter from agent .md files in layer_3_agents/ and builds
a queryable, in-memory registry. This is Gap #1 from ARCHITECTURE_REFINEMENTS.md.

Usage:
    from layer_3_agents.registry import AgentRegistry

    registry = AgentRegistry()
    registry.load()

    # Lookup by ID
    agent = registry.get("critical_reasoning")

    # Find agents by capability
    agents = registry.find_by_capability("evidence_evaluation")

    # Find agents for a query context
    matches = registry.route(
        required_caps=["critical_reasoning"],
        optional_caps=["evidence_evaluation"],
        domain="analysis",
    )

    # List all active agents
    active = registry.list_active()
"""

from __future__ import annotations

import os
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional

# PyYAML is used if available; falls back to a minimal inline parser
try:
    import yaml as _yaml
    _HAS_YAML = True
except ImportError:
    _HAS_YAML = False


# ---------------------------------------------------------------------------
# Data model
# ---------------------------------------------------------------------------

@dataclass
class AgentSpec:
    """
    Parsed representation of an agent .md file.

    Mirrors the v2.0.0 schema defined in layer_3_agents/AGENT_SCHEMA.md.
    """
    id: str
    name: str
    version: str
    type: str
    layer: str
    category: str
    status: str
    capability_tags: List[str]
    dependencies: List[str]
    collaborators: List[str]
    invocation: Dict[str, Any]
    source_file: str
    body: str  # raw Markdown body after frontmatter
    raw_meta: Dict[str, Any] = field(default_factory=dict)

    # Runtime fields (populated by registry)
    performance_tier: str = "unknown"

    @property
    def is_active(self) -> bool:
        return self.status == "active"

    @property
    def is_generalist(self) -> bool:
        return len(self.capability_tags) > 6

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "name": self.name,
            "version": self.version,
            "type": self.type,
            "layer": self.layer,
            "category": self.category,
            "status": self.status,
            "capability_tags": self.capability_tags,
            "dependencies": self.dependencies,
            "collaborators": self.collaborators,
            "invocation": self.invocation,
            "source_file": self.source_file,
            "performance_tier": self.performance_tier,
        }


# ---------------------------------------------------------------------------
# YAML frontmatter parser (minimal fallback, no external deps)
# ---------------------------------------------------------------------------

_FRONTMATTER_RE = re.compile(r"^---\s*\n(.*?)\n---\s*\n", re.DOTALL)


def _parse_frontmatter(text: str) -> tuple[Dict[str, Any], str]:
    """
    Extract YAML frontmatter and body from a Markdown string.

    Returns (meta_dict, body_text). If no frontmatter, returns ({}, text).
    """
    match = _FRONTMATTER_RE.match(text)
    if not match:
        return {}, text

    yaml_block = match.group(1)
    body = text[match.end():]

    if _HAS_YAML:
        try:
            meta = _yaml.safe_load(yaml_block) or {}
        except Exception:
            meta = _minimal_yaml_parse(yaml_block)
    else:
        meta = _minimal_yaml_parse(yaml_block)

    return meta, body


def _minimal_yaml_parse(text: str) -> Dict[str, Any]:
    """
    Minimal YAML parser for the subset used in agent frontmatter.
    Handles: scalar strings, lists, nested dicts (one level deep), booleans.
    Does NOT handle multi-line strings or complex YAML features.
    """
    result: Dict[str, Any] = {}
    current_key: Optional[str] = None
    current_list: Optional[List[Any]] = None
    current_dict_key: Optional[str] = None

    for raw_line in text.splitlines():
        line = raw_line.rstrip()
        if not line:
            continue

        # List item under current key
        if line.lstrip().startswith("- ") and current_key is not None:
            value = line.lstrip()[2:].strip()
            if current_list is not None:
                current_list.append(_coerce(value))
            continue

        # Nested key (indented, contains colon)
        if raw_line.startswith("  ") and ":" in line:
            indent_line = line.strip()
            k, _, v = indent_line.partition(":")
            k = k.strip()
            v = v.strip()
            if current_dict_key is not None and isinstance(result.get(current_dict_key), dict):
                result[current_dict_key][k] = _coerce(v) if v else None
            continue

        # Top-level key
        if ":" in line and not line.startswith(" "):
            k, _, v = line.partition(":")
            k = k.strip()
            v = v.strip()
            current_key = k
            current_list = None
            current_dict_key = None

            if v:
                result[k] = _coerce(v)
            else:
                # Could be start of a list or nested dict — peek at next line
                # For now, initialize as list (most common case)
                result[k] = []
                current_list = result[k]
                current_dict_key = k

    return result


def _coerce(value: str) -> Any:
    """Coerce string YAML scalar to Python type."""
    if value.lower() in ("true", "yes"):
        return True
    if value.lower() in ("false", "no"):
        return False
    if value.lower() in ("null", "~", ""):
        return None
    try:
        return int(value)
    except ValueError:
        pass
    try:
        return float(value)
    except ValueError:
        pass
    # Strip surrounding quotes
    if (value.startswith('"') and value.endswith('"')) or \
       (value.startswith("'") and value.endswith("'")):
        return value[1:-1]
    return value


# ---------------------------------------------------------------------------
# AgentRegistry
# ---------------------------------------------------------------------------

class AgentRegistry:
    """
    Parses all agent .md files in layer_3_agents/ and provides:
    - O(1) lookup by agent ID
    - Capability-based search
    - Domain/category filtering
    - Capability scoring (v2 formula from ARCHITECTURE_REFINEMENTS.md)
    - Dependency graph validation
    """

    def __init__(self, agents_dir: Optional[str] = None):
        """
        Args:
            agents_dir: Path to layer_3_agents/. Defaults to the directory
                        containing this file.
        """
        if agents_dir is None:
            agents_dir = os.path.dirname(os.path.abspath(__file__))
        self._agents_dir = Path(agents_dir)
        self._agents: Dict[str, AgentSpec] = {}
        self._loaded = False

    # ------------------------------------------------------------------
    # Loading
    # ------------------------------------------------------------------

    def load(self, include_inactive: bool = True) -> "AgentRegistry":
        """
        Scan all .md files in agents_dir (recursively) and parse frontmatter.

        Args:
            include_inactive: If False, skip agents with status != "active".

        Returns:
            self (fluent interface)
        """
        self._agents.clear()
        errors: List[str] = []

        for md_file in self._agents_dir.rglob("*.md"):
            # Skip non-agent docs (DEPLOYMENT_MANIFEST, AGENT_SCHEMA, etc.)
            if md_file.name.isupper() or md_file.stem.startswith("_"):
                continue
            # Skip README and schema docs
            if md_file.stem.upper() in {
                "README", "DEPLOYMENT_MANIFEST", "AGENT_SCHEMA",
                "AGENT_BOOTSTRAP", "CROSS_INTEGRATION_MAP", "PLANNER",
            }:
                continue

            try:
                text = md_file.read_text(encoding="utf-8")
                meta, body = _parse_frontmatter(text)

                if not meta or "id" not in meta:
                    # Not an agent spec (no frontmatter or missing id)
                    continue

                agent_id = str(meta.get("id", "")).strip()
                if not agent_id:
                    continue

                if not include_inactive and meta.get("status") != "active":
                    continue

                spec = AgentSpec(
                    id=agent_id,
                    name=str(meta.get("name", agent_id)),
                    version=str(meta.get("version", "1.0.0")),
                    type=str(meta.get("type", "agent")),
                    layer=str(meta.get("layer", "")),
                    category=str(meta.get("category", "")),
                    status=str(meta.get("status", "active")),
                    capability_tags=_ensure_list(meta.get("capability_tags", [])),
                    dependencies=_ensure_list(meta.get("dependencies", [])),
                    collaborators=_ensure_list(meta.get("collaborators", [])),
                    invocation=meta.get("invocation", {}),
                    source_file=str(md_file),
                    body=body,
                    raw_meta=meta,
                )
                self._agents[agent_id] = spec

            except Exception as exc:
                errors.append(f"{md_file}: {exc}")

        self._loaded = True

        if errors:
            import warnings
            warnings.warn(
                f"AgentRegistry: {len(errors)} files failed to parse:\n" +
                "\n".join(f"  {e}" for e in errors[:10]),
                stacklevel=2,
            )

        return self

    # ------------------------------------------------------------------
    # Lookup
    # ------------------------------------------------------------------

    def get(self, agent_id: str) -> Optional[AgentSpec]:
        """Return agent spec by ID, or None if not found."""
        return self._agents.get(agent_id)

    def require(self, agent_id: str) -> AgentSpec:
        """Return agent spec by ID, raising KeyError if not found."""
        if agent_id not in self._agents:
            raise KeyError(
                f"Agent '{agent_id}' not found. "
                f"Available: {sorted(self._agents.keys())[:10]}..."
            )
        return self._agents[agent_id]

    def __contains__(self, agent_id: str) -> bool:
        return agent_id in self._agents

    def __len__(self) -> int:
        return len(self._agents)

    # ------------------------------------------------------------------
    # Filtering
    # ------------------------------------------------------------------

    def list_active(self) -> List[AgentSpec]:
        """Return all active agents."""
        return [a for a in self._agents.values() if a.is_active]

    def list_all(self) -> List[AgentSpec]:
        """Return all loaded agents."""
        return list(self._agents.values())

    def find_by_capability(self, capability: str) -> List[AgentSpec]:
        """Return agents that have the given capability tag."""
        return [
            a for a in self._agents.values()
            if capability in a.capability_tags and a.is_active
        ]

    def find_by_category(self, category: str) -> List[AgentSpec]:
        """Return active agents in the given category."""
        return [
            a for a in self._agents.values()
            if a.category == category and a.is_active
        ]

    def find_by_layer(self, layer: str) -> List[AgentSpec]:
        """Return active agents in the given layer."""
        return [
            a for a in self._agents.values()
            if a.layer == layer and a.is_active
        ]

    def find_dependents(self, agent_id: str) -> List[AgentSpec]:
        """Return agents that declare agent_id as a dependency."""
        return [
            a for a in self._agents.values()
            if agent_id in a.dependencies
        ]

    # ------------------------------------------------------------------
    # Capability routing (v2 scoring formula)
    # ------------------------------------------------------------------

    def route(
        self,
        required_caps: List[str],
        optional_caps: Optional[List[str]] = None,
        domain: Optional[str] = None,
        prefer_specialist: bool = True,
        agent_history: Optional[Dict[str, Dict[str, int]]] = None,
        top_k: int = 5,
    ) -> List[tuple[AgentSpec, float]]:
        """
        Score and rank agents for a query using the v2 capability formula.

        Components (from ARCHITECTURE_REFINEMENTS.md):
            Cap Match      40%  — required + optional capability coverage
            Domain Match   25%  — category alignment
            Perf Tier      15%  — response latency tier
            Layer Position 10%  — earlier layers weighted higher
            Confidence      5%  — historical success rate
            Dep Health      3%  — dependencies available
            Expertise       1%  — specialist > generalist
            Recency        -1%  — small penalty for untested agents

        Args:
            required_caps:   Capabilities the agent MUST have (hard filter if none met).
            optional_caps:   Bonus capability tags.
            domain:          Preferred category for domain match scoring.
            prefer_specialist: Penalize generalist agents when True.
            agent_history:   Dict[agent_id → {"total_calls": N, "successful_calls": M}]
            top_k:           Return only the top-K scored agents.

        Returns:
            List of (AgentSpec, score) sorted descending by score.
            Only agents scoring >= 0.50 are returned.
        """
        optional_caps = optional_caps or []
        agent_history = agent_history or {}
        results: List[tuple[AgentSpec, float]] = []

        for agent in self._agents.values():
            if not agent.is_active:
                continue

            score = self._score_agent(
                agent=agent,
                required_caps=required_caps,
                optional_caps=optional_caps,
                domain=domain,
                prefer_specialist=prefer_specialist,
                agent_history=agent_history,
            )

            if score is not None and score >= 0.50:
                results.append((agent, score))

        results.sort(key=lambda x: x[1], reverse=True)
        return results[:top_k]

    def _score_agent(
        self,
        agent: AgentSpec,
        required_caps: List[str],
        optional_caps: List[str],
        domain: Optional[str],
        prefer_specialist: bool,
        agent_history: Dict[str, Dict[str, int]],
    ) -> Optional[float]:
        """Compute v2 relevance score for one agent."""

        # 1. Capability Match (40%) — hard filter if no required caps met
        required_met = sum(1 for c in required_caps if c in agent.capability_tags)
        optional_met = sum(1 for c in optional_caps if c in agent.capability_tags)

        if required_met == 0 and required_caps:
            return None  # Hard filter

        cap_score = (
            min(required_met / max(len(required_caps), 1), 1.0) * 0.75 +
            min(optional_met / max(len(optional_caps), 1), 1.0) * 0.25
            if optional_caps else
            min(required_met / max(len(required_caps), 1), 1.0)
        )
        cap_component = 0.40 * cap_score

        # 2. Domain Specialization (25%)
        domain_score = 1.0 if domain and agent.category == domain else 0.3
        if prefer_specialist and agent.is_generalist and domain:
            domain_score *= 0.7
        domain_component = 0.25 * domain_score

        # 3. Performance Tier (15%)
        tier_scores = {
            "tier_1": 1.0, "tier_2": 0.8, "tier_3": 0.6,
            "tier_4": 0.4, "unknown": 0.5,
        }
        perf_component = 0.15 * tier_scores.get(agent.performance_tier, 0.5)

        # 4. Layer Position (10%) — layer_position from invocation or 5 default
        layer_pos = 5
        if isinstance(agent.invocation, dict):
            layer_pos = int(agent.invocation.get("layer_position", 5))
        layer_boost = max(0.0, 1.0 - layer_pos / 10.0)
        layer_component = 0.10 * layer_boost

        # 5. Confidence Factor (5%) — historical success rate
        history = agent_history.get(agent.id, {})
        total = history.get("total_calls", 0)
        success = history.get("successful_calls", 0)
        confidence = success / total if total > 0 else 0.5
        confidence_component = 0.05 * confidence

        # 6. Dependency Health (3%)
        broken = sum(1 for dep in agent.dependencies if dep not in self._agents)
        dep_health = max(0.0, 1.0 - broken / max(len(agent.dependencies), 1))
        dep_component = 0.03 * dep_health

        # 7. Expertise Depth (1%) — specialist bonus
        expertise_score = 0.3 if agent.is_generalist else 1.0
        expertise_component = 0.01 * expertise_score

        # 8. Recency Adjustment (-1%) — small penalty for zero history
        recency_penalty = 0.01 if total == 0 else 0.0

        score = (
            cap_component
            + domain_component
            + perf_component
            + layer_component
            + confidence_component
            + dep_component
            + expertise_component
            - recency_penalty
        )
        return round(score, 4)

    # ------------------------------------------------------------------
    # Validation
    # ------------------------------------------------------------------

    def validate_dependencies(self) -> Dict[str, List[str]]:
        """
        Check that all declared dependencies exist in the registry.

        Returns:
            Dict mapping agent_id → list of missing dependency IDs.
            Empty dict means all dependencies are satisfied.
        """
        broken: Dict[str, List[str]] = {}
        for agent in self._agents.values():
            missing = [dep for dep in agent.dependencies if dep not in self._agents]
            if missing:
                broken[agent.id] = missing
        return broken

    def find_circular_dependencies(self) -> List[List[str]]:
        """
        Detect circular dependency chains using DFS.

        Returns:
            List of cycles (each cycle is a list of agent IDs forming the loop).
        """
        visited: set = set()
        rec_stack: set = set()
        cycles: List[List[str]] = []

        def dfs(node: str, path: List[str]) -> None:
            visited.add(node)
            rec_stack.add(node)
            agent = self._agents.get(node)
            if agent:
                for dep in agent.dependencies:
                    if dep not in visited:
                        dfs(dep, path + [dep])
                    elif dep in rec_stack:
                        # Found a cycle
                        cycle_start = path.index(dep) if dep in path else 0
                        cycles.append(path[cycle_start:] + [dep])
            rec_stack.discard(node)

        for agent_id in self._agents:
            if agent_id not in visited:
                dfs(agent_id, [agent_id])

        return cycles

    # ------------------------------------------------------------------
    # Summary
    # ------------------------------------------------------------------

    def summary(self) -> Dict[str, Any]:
        """Return a summary of the loaded registry."""
        if not self._loaded:
            return {"loaded": False}

        by_category: Dict[str, int] = {}
        by_layer: Dict[str, int] = {}
        by_status: Dict[str, int] = {}

        for agent in self._agents.values():
            by_category[agent.category] = by_category.get(agent.category, 0) + 1
            by_layer[agent.layer] = by_layer.get(agent.layer, 0) + 1
            by_status[agent.status] = by_status.get(agent.status, 0) + 1

        broken_deps = self.validate_dependencies()
        cycles = self.find_circular_dependencies()

        return {
            "loaded": True,
            "total_agents": len(self._agents),
            "active_agents": sum(1 for a in self._agents.values() if a.is_active),
            "by_category": dict(sorted(by_category.items())),
            "by_layer": dict(sorted(by_layer.items())),
            "by_status": by_status,
            "agents_with_broken_deps": len(broken_deps),
            "circular_dependency_cycles": len(cycles),
        }

    def __repr__(self) -> str:
        status = f"{len(self._agents)} agents" if self._loaded else "not loaded"
        return f"AgentRegistry({status})"


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _ensure_list(value: Any) -> List[Any]:
    """Coerce None, str, or list to list."""
    if value is None:
        return []
    if isinstance(value, list):
        return value
    return [value]


# ---------------------------------------------------------------------------
# Singleton
# ---------------------------------------------------------------------------

_default_registry: Optional[AgentRegistry] = None


def get_registry(auto_load: bool = True) -> AgentRegistry:
    """
    Return the module-level default AgentRegistry, loading it on first call.

    Args:
        auto_load: If True, call .load() automatically if not yet loaded.
    """
    global _default_registry
    if _default_registry is None:
        _default_registry = AgentRegistry()
    if auto_load and not _default_registry._loaded:
        _default_registry.load()
    return _default_registry


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    import json
    import sys

    registry = AgentRegistry()
    registry.load()

    cmd = sys.argv[1] if len(sys.argv) > 1 else "summary"

    if cmd == "summary":
        print(json.dumps(registry.summary(), indent=2))

    elif cmd == "list":
        for agent in sorted(registry.list_active(), key=lambda a: a.id):
            print(f"  [{agent.category:20}] {agent.id:40} {agent.status}")

    elif cmd == "deps":
        broken = registry.validate_dependencies()
        if broken:
            print(f"Broken dependencies ({len(broken)} agents):")
            for aid, missing in sorted(broken.items()):
                print(f"  {aid}: {missing}")
        else:
            print("All dependencies satisfied.")
        cycles = registry.find_circular_dependencies()
        if cycles:
            print(f"\nCircular dependency cycles ({len(cycles)}):")
            for cycle in cycles:
                print(f"  {' -> '.join(cycle)}")
        else:
            print("No circular dependencies detected.")

    elif cmd == "route":
        caps = sys.argv[2:] if len(sys.argv) > 2 else ["reasoning"]
        results = registry.route(required_caps=caps, top_k=10)
        print(f"\nTop agents for capabilities {caps}:")
        for agent, score in results:
            print(f"  {score:.3f}  [{agent.category:20}] {agent.id}")

    else:
        print(f"Commands: summary | list | deps | route [cap1 cap2 ...]")
