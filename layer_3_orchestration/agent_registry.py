"""
AgentRegistry — Parse and index all agent MD specs in layer_3_agents/.

Usage:
    from layer_3_orchestration.agent_registry import AgentRegistry

    registry = AgentRegistry()
    print(registry.summary())
    agents = registry.get_by_capability("reasoning")
    agent  = registry.get_agent("planner_agent")
"""

from __future__ import annotations

import logging
import re
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Dict, List, Optional

import yaml

log = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Layer ordering (string layer names → numeric priority for sequencing)
# Lower number = earlier in execution pipeline
# ---------------------------------------------------------------------------
LAYER_ORDER: Dict[str, int] = {
    "reality":        0,
    "power_control":  1,
    "psychology":     2,
    "reasoning":      3,
    "L3":             3,
    "decision":       4,
    "L4":             4,
    "L4-L5":          4,
    "memory":         5,
    "L5-L6":          5,
    "graph":          6,
    "identity":       7,
    "execution":      8,
    "extraction":     9,
    "investigation": 10,
    "osint":         11,
    "meta":          12,
    "orchestration": 13,
    "thinking":      14,
    "validation":    15,
    "scoring":       16,
    "governance":    17,
    "geopolitics":   18,
    "swarm":         19,
    "autonomy":      20,
    "simulation":    21,
    "scaling":       22,
    "system_health": 23,
    "interface":     24,
    "infrastructure":25,
    "monetization":  26,
    "content":       27,
    "storage":       28,
    "security":      29,
}

# Files to skip during discovery (meta/doc files, not real agents)
SKIP_FILENAMES = {
    "AGENT_BOOTSTRAP.md",
    "AGENT_SCHEMA.md",
    "CHANGES.md",
    "CROSS_INTEGRATION_MAP.md",
    "DEPLOYMENT_MANIFEST.md",
    "README.md",
}

# ---------------------------------------------------------------------------
# Data model
# ---------------------------------------------------------------------------

class AgentStatus(str, Enum):
    ACTIVE       = "active"
    DRAFT        = "draft"
    DEPRECATED   = "deprecated"
    EXPERIMENTAL = "experimental"
    DEGRADED     = "degraded"
    UNHEALTHY    = "unhealthy"


class InvocationTrigger(str, Enum):
    STARTUP        = "startup"
    PIPELINE_STAGE = "pipeline_stage"
    ON_DEMAND      = "on_demand"
    EVENT_DRIVEN   = "event_driven"
    ALWAYS         = "always"


@dataclass
class AgentSpec:
    """Parsed, normalised agent specification from an MD file."""

    id:               str
    name:             str
    version:          str
    type:             str              # agent | orchestrator | persona
    layer_name:       str              # raw string from YAML (e.g. "reasoning")
    layer_order:      int              # numeric ordering derived from layer_name
    category:         str
    status:           AgentStatus
    model:            Optional[str]
    capability_tags:  List[str]
    dependencies:     List[str]        # hard requirements
    collaborators:    List[str]        # soft / cooperative
    trigger:          InvocationTrigger
    layer_position:   Optional[int]
    parallel:         bool
    priority:         str
    file_path:        Path

    # Runtime fields (set by registry)
    broken_deps:      List[str] = field(default_factory=list)
    relevance_penalty: float    = 0.0

    def __hash__(self) -> int:
        return hash(self.id)

    def __repr__(self) -> str:
        return (
            f"AgentSpec(id={self.id!r}, layer={self.layer_name!r}, "
            f"status={self.status.value}, caps={len(self.capability_tags)})"
        )


# ---------------------------------------------------------------------------
# Parser helpers
# ---------------------------------------------------------------------------

_FRONTMATTER_RE = re.compile(r"^---\s*\r?\n(.*?)\r?\n---", re.DOTALL)


def _parse_frontmatter(text: str) -> Optional[Dict]:
    """Return parsed YAML frontmatter dict, or None if not present."""
    m = _FRONTMATTER_RE.match(text)
    if not m:
        return None
    try:
        return yaml.safe_load(m.group(1)) or {}
    except yaml.YAMLError as exc:
        log.debug("YAML parse error: %s", exc)
        return None


def _coerce_list(val) -> List[str]:
    """Ensure value is always a list of strings."""
    if val is None:
        return []
    if isinstance(val, list):
        return [str(v) for v in val]
    return [str(val)]


def _build_spec(fm: Dict, file_path: Path) -> AgentSpec:
    """Convert raw frontmatter dict → AgentSpec (with safe defaults)."""
    layer_name = str(fm.get("layer", "reasoning")).strip()
    layer_order = LAYER_ORDER.get(layer_name, 50)  # unknown layers go last

    raw_status = str(fm.get("status", "active")).strip().lower()
    try:
        status = AgentStatus(raw_status)
    except ValueError:
        status = AgentStatus.DRAFT

    invocation: Dict = fm.get("invocation") or {}
    raw_trigger = str(invocation.get("trigger", "on_demand")).strip().lower()
    # normalise "pipeline_stage" aliases
    if raw_trigger in ("pipeline", "stage"):
        raw_trigger = "pipeline_stage"
    try:
        trigger = InvocationTrigger(raw_trigger)
    except ValueError:
        trigger = InvocationTrigger.ON_DEMAND

    return AgentSpec(
        id              = str(fm.get("id", file_path.stem)).strip(),
        name            = str(fm.get("name", file_path.stem)).strip(),
        version         = str(fm.get("version", "1.0.0")).strip(),
        type            = str(fm.get("type", "agent")).strip(),
        layer_name      = layer_name,
        layer_order     = layer_order,
        category        = str(fm.get("category", "unspecified")).strip(),
        status          = status,
        model           = fm.get("model"),
        capability_tags = _coerce_list(fm.get("capability_tags")),
        dependencies    = _coerce_list(fm.get("dependencies")),
        collaborators   = _coerce_list(fm.get("collaborators")),
        trigger         = trigger,
        layer_position  = invocation.get("layer_position"),
        parallel        = bool(invocation.get("parallel", False)),
        priority        = str(invocation.get("priority", "normal")).strip(),
        file_path       = file_path,
    )


# ---------------------------------------------------------------------------
# Registry
# ---------------------------------------------------------------------------

class AgentRegistry:
    """
    Central registry: loads, parses and indexes every agent MD spec.

    Indices maintained:
        agents              — id → AgentSpec
        capability_index    — capability_tag → [agent_ids]
        layer_index         — layer_name → [agent_ids]
        layer_order_index   — layer_order_int → [agent_ids]
        category_index      — category → [agent_ids]
        dependency_graph    — agent_id → [dep_ids]   (hard + soft)
    """

    def __init__(self, repo_root: Optional[Path] = None):
        if repo_root is None:
            # Default: two levels up from this file
            repo_root = Path(__file__).parent.parent

        self.agents_dir: Path = repo_root / "layer_3_agents"

        self.agents:             Dict[str, AgentSpec]        = {}
        self.capability_index:   Dict[str, List[str]]        = {}
        self.layer_index:        Dict[str, List[str]]        = {}
        self.layer_order_index:  Dict[int,  List[str]]       = {}
        self.category_index:     Dict[str, List[str]]        = {}
        self.dependency_graph:   Dict[str, List[str]]        = {}
        self._parse_errors:      List[str]                   = []

        self._scan_and_parse()
        self._build_indices()
        self._validate_dependencies()

    # -----------------------------------------------------------------------
    # Internal: scan
    # -----------------------------------------------------------------------

    def _scan_and_parse(self) -> None:
        if not self.agents_dir.exists():
            raise FileNotFoundError(
                f"layer_3_agents directory not found at {self.agents_dir}"
            )

        md_files = sorted(self.agents_dir.rglob("*.md"))
        log.info("Discovered %d .md files in %s", len(md_files), self.agents_dir)

        for md_file in md_files:
            if md_file.name in SKIP_FILENAMES:
                continue

            try:
                text = md_file.read_text(encoding="utf-8", errors="replace")
                fm = _parse_frontmatter(text)
                if fm is None:
                    log.debug("No frontmatter: %s", md_file.name)
                    continue

                spec = _build_spec(fm, md_file)
                if spec.id in self.agents:
                    log.warning(
                        "Duplicate agent id %r — keeping first (from %s), skipping %s",
                        spec.id,
                        self.agents[spec.id].file_path.name,
                        md_file.name,
                    )
                    continue

                self.agents[spec.id] = spec

            except Exception as exc:
                err = f"{md_file.name}: {exc}"
                self._parse_errors.append(err)
                log.warning("Parse error — %s", err)

        log.info(
            "Registry loaded: %d agents (%d parse errors)",
            len(self.agents),
            len(self._parse_errors),
        )

    def _build_indices(self) -> None:
        for agent_id, spec in self.agents.items():

            for cap in spec.capability_tags:
                self.capability_index.setdefault(cap, []).append(agent_id)

            self.layer_index.setdefault(spec.layer_name, []).append(agent_id)
            self.layer_order_index.setdefault(spec.layer_order, []).append(agent_id)
            self.category_index.setdefault(spec.category, []).append(agent_id)

            all_deps = spec.dependencies + spec.collaborators
            self.dependency_graph[agent_id] = all_deps

    def _validate_dependencies(self) -> None:
        """Mark agents whose hard dependencies are missing from the registry."""
        for agent_id, spec in self.agents.items():
            broken = [d for d in spec.dependencies if d not in self.agents]
            spec.broken_deps = broken
            if broken:
                log.debug(
                    "Agent %r has %d unresolved dep(s): %s",
                    agent_id,
                    len(broken),
                    broken,
                )

    # -----------------------------------------------------------------------
    # Public API
    # -----------------------------------------------------------------------

    def get_agent(self, agent_id: str) -> Optional[AgentSpec]:
        return self.agents.get(agent_id)

    def get_by_capability(self, capability: str) -> List[AgentSpec]:
        ids = self.capability_index.get(capability, [])
        return [self.agents[i] for i in ids if i in self.agents]

    def get_by_layer(self, layer_name: str) -> List[AgentSpec]:
        ids = self.layer_index.get(layer_name, [])
        return [self.agents[i] for i in ids if i in self.agents]

    def get_by_layer_order(self, order: int) -> List[AgentSpec]:
        ids = self.layer_order_index.get(order, [])
        return [self.agents[i] for i in ids if i in self.agents]

    def get_by_category(self, category: str) -> List[AgentSpec]:
        ids = self.category_index.get(category, [])
        return [self.agents[i] for i in ids if i in self.agents]

    def get_active(self) -> List[AgentSpec]:
        return [s for s in self.agents.values() if s.status == AgentStatus.ACTIVE]

    def get_broken_deps(self) -> Dict[str, List[str]]:
        """Return {agent_id: [missing_dep_ids]} for agents with broken hard deps."""
        return {
            aid: spec.broken_deps
            for aid, spec in self.agents.items()
            if spec.broken_deps
        }

    def search(self, query: str) -> List[AgentSpec]:
        """Fuzzy search by id, name, or capability tag (case-insensitive)."""
        q = query.lower()
        results = []
        for spec in self.agents.values():
            if (
                q in spec.id.lower()
                or q in spec.name.lower()
                or any(q in cap.lower() for cap in spec.capability_tags)
            ):
                results.append(spec)
        return sorted(results, key=lambda s: s.layer_order)

    def summary(self) -> Dict:
        agents_by_layer = {
            k: len(v) for k, v in sorted(
                self.layer_index.items(),
                key=lambda x: LAYER_ORDER.get(x[0], 99),
            )
        }
        total_broken = sum(
            1 for s in self.agents.values() if s.broken_deps
        )
        return {
            "total_agents":         len(self.agents),
            "active_agents":        len(self.get_active()),
            "total_capabilities":   len(self.capability_index),
            "total_layers":         len(self.layer_index),
            "total_categories":     len(self.category_index),
            "agents_with_broken_deps": total_broken,
            "parse_errors":         len(self._parse_errors),
            "agents_by_layer":      agents_by_layer,
        }


# ---------------------------------------------------------------------------
# CLI entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    import json
    import sys

    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")

    root = Path(sys.argv[1]) if len(sys.argv) > 1 else None
    reg = AgentRegistry(root)

    summary = reg.summary()
    print(json.dumps(summary, indent=2))

    broken = reg.get_broken_deps()
    if broken:
        print(f"\n⚠  {len(broken)} agents have unresolved hard dependencies:")
        for aid, deps in list(broken.items())[:10]:
            print(f"   {aid}: {deps}")
