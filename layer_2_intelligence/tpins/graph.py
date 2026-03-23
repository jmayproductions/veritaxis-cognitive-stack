"""
TPINS v1.0 — Core Graph Engine
================================
TPINSGraph: in-memory directed multigraph for the global power network.

Storage:
    _entities        Dict[entity_id, Entity]
    _relationships   Dict[edge_id,   Relationship]
    _flows           Dict[flow_id,   Flow]

Indices (all O(1) lookups):
    _out_rels[entity_id]    → set of outgoing edge_ids
    _in_rels[entity_id]     → set of incoming edge_ids
    _out_flows[entity_id]   → set of outgoing flow_ids
    _in_flows[entity_id]    → set of incoming flow_ids
    _type_index[NodeType]   → set of entity_ids
    _country_index[country] → set of entity_ids
"""

from __future__ import annotations

from collections import defaultdict, deque
from typing import Dict, Iterable, List, Optional, Set, Tuple

from .models import EdgeDirection, EdgeType, Entity, Flow, FlowType, NodeType, Relationship


class TPINSGraph:
    """In-memory directed multigraph for transnational power and influence."""

    def __init__(self) -> None:
        self._entities:      Dict[str, Entity]       = {}
        self._relationships: Dict[str, Relationship] = {}
        self._flows:         Dict[str, Flow]          = {}

        self._out_rels:     Dict[str, Set[str]] = defaultdict(set)
        self._in_rels:      Dict[str, Set[str]] = defaultdict(set)
        self._out_flows:    Dict[str, Set[str]] = defaultdict(set)
        self._in_flows:     Dict[str, Set[str]] = defaultdict(set)
        self._type_index:   Dict[str, Set[str]] = defaultdict(set)
        self._country_index: Dict[str, Set[str]] = defaultdict(set)

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _type_key(t) -> str:
        return t.value if isinstance(t, NodeType) else str(t)

    # ------------------------------------------------------------------
    # Entity operations
    # ------------------------------------------------------------------

    def add_entity(self, entity: Entity) -> Entity:
        """Add entity; raises ValueError if id already exists."""
        if entity.id in self._entities:
            raise ValueError(f"Entity '{entity.id}' already exists — use upsert_entity().")
        self._entities[entity.id] = entity
        self._type_index[self._type_key(entity.type)].add(entity.id)
        if entity.country:
            self._country_index[entity.country.lower()].add(entity.id)
        return entity

    def upsert_entity(self, entity: Entity) -> Entity:
        """Add or update an entity in place."""
        if entity.id in self._entities:
            old = self._entities[entity.id]
            self._type_index[self._type_key(old.type)].discard(entity.id)
            if old.country:
                self._country_index[old.country.lower()].discard(entity.id)
        self._entities[entity.id] = entity
        self._type_index[self._type_key(entity.type)].add(entity.id)
        if entity.country:
            self._country_index[entity.country.lower()].add(entity.id)
        return entity

    def get_entity(self, entity_id: str) -> Optional[Entity]:
        return self._entities.get(entity_id)

    def remove_entity(self, entity_id: str) -> bool:
        """Remove entity and all its relationships/flows."""
        if entity_id not in self._entities:
            return False
        entity = self._entities.pop(entity_id)
        self._type_index[self._type_key(entity.type)].discard(entity_id)
        if entity.country:
            self._country_index[entity.country.lower()].discard(entity_id)

        for eid in set(self._out_rels[entity_id]) | set(self._in_rels[entity_id]):
            rel = self._relationships.pop(eid, None)
            if rel:
                self._out_rels[rel.source_id].discard(eid)
                self._in_rels[rel.target_id].discard(eid)

        for fid in set(self._out_flows[entity_id]) | set(self._in_flows[entity_id]):
            fl = self._flows.pop(fid, None)
            if fl:
                self._out_flows[fl.source_id].discard(fid)
                self._in_flows[fl.target_id].discard(fid)
        return True

    # ------------------------------------------------------------------
    # Relationship operations
    # ------------------------------------------------------------------

    def add_relationship(self, rel: Relationship) -> Relationship:
        if rel.source_id not in self._entities:
            raise ValueError(f"Source entity '{rel.source_id}' not found.")
        if rel.target_id not in self._entities:
            raise ValueError(f"Target entity '{rel.target_id}' not found.")

        self._relationships[rel.edge_id] = rel
        self._out_rels[rel.source_id].add(rel.edge_id)
        self._in_rels[rel.target_id].add(rel.edge_id)

        if rel.direction == EdgeDirection.BIDIRECTIONAL:
            # Bidirectional: appears in both adjacency lists for both nodes
            self._out_rels[rel.target_id].add(rel.edge_id)
            self._in_rels[rel.source_id].add(rel.edge_id)
        return rel

    def get_relationships(
        self,
        entity_id: str,
        direction: str = "out",
        rel_types: Optional[Iterable[EdgeType]] = None,
    ) -> List[Relationship]:
        """Return relationships for an entity. direction: 'out' | 'in' | 'both'."""
        if direction == "out":
            ids = set(self._out_rels.get(entity_id, set()))
        elif direction == "in":
            ids = set(self._in_rels.get(entity_id, set()))
        else:
            ids = set(self._out_rels.get(entity_id, set())) | set(self._in_rels.get(entity_id, set()))

        rels = [self._relationships[eid] for eid in ids if eid in self._relationships]

        if rel_types is not None:
            allowed = {rt.value if isinstance(rt, EdgeType) else str(rt) for rt in rel_types}
            rels = [r for r in rels if (r.type.value if isinstance(r.type, EdgeType) else str(r.type)) in allowed]

        return rels

    def get_relationships_of_type(self, rel_type: EdgeType) -> List[Relationship]:
        type_val = rel_type.value if isinstance(rel_type, EdgeType) else str(rel_type)
        return [r for r in self._relationships.values()
                if (r.type.value if isinstance(r.type, EdgeType) else str(r.type)) == type_val]

    # ------------------------------------------------------------------
    # Flow operations
    # ------------------------------------------------------------------

    def add_flow(self, flow: Flow) -> Flow:
        if flow.source_id not in self._entities:
            raise ValueError(f"Source entity '{flow.source_id}' not found.")
        if flow.target_id not in self._entities:
            raise ValueError(f"Target entity '{flow.target_id}' not found.")
        self._flows[flow.flow_id] = flow
        self._out_flows[flow.source_id].add(flow.flow_id)
        self._in_flows[flow.target_id].add(flow.flow_id)
        return flow

    def get_flows(
        self,
        entity_id: str,
        direction: str = "out",
        flow_types: Optional[Iterable[FlowType]] = None,
    ) -> List[Flow]:
        if direction == "out":
            ids = set(self._out_flows.get(entity_id, set()))
        elif direction == "in":
            ids = set(self._in_flows.get(entity_id, set()))
        else:
            ids = set(self._out_flows.get(entity_id, set())) | set(self._in_flows.get(entity_id, set()))

        flows = [self._flows[fid] for fid in ids if fid in self._flows]

        if flow_types is not None:
            allowed = {ft.value if isinstance(ft, FlowType) else str(ft) for ft in flow_types}
            flows = [f for f in flows if (f.flow_type.value if isinstance(f.flow_type, FlowType) else str(f.flow_type)) in allowed]

        return flows

    # ------------------------------------------------------------------
    # Query methods
    # ------------------------------------------------------------------

    def find_entities_by_type(self, node_type: NodeType) -> List[Entity]:
        key = self._type_key(node_type)
        return [self._entities[eid] for eid in self._type_index.get(key, set())
                if eid in self._entities]

    def find_entities_by_country(self, country: str) -> List[Entity]:
        return [self._entities[eid] for eid in self._country_index.get(country.lower(), set())
                if eid in self._entities]

    def neighbors(
        self,
        entity_id: str,
        direction: str = "out",
        rel_types: Optional[Iterable[EdgeType]] = None,
    ) -> List[Entity]:
        """Return neighboring entities, deduped."""
        rels = self.get_relationships(entity_id, direction=direction, rel_types=rel_types)
        seen: Set[str] = set()
        result: List[Entity] = []
        for r in rels:
            nid = r.target_id if r.source_id == entity_id else r.source_id
            if nid not in seen:
                seen.add(nid)
                e = self._entities.get(nid)
                if e:
                    result.append(e)
        return result

    def path_exists(self, source_id: str, target_id: str, max_depth: int = 5) -> bool:
        """BFS reachability check (follows outgoing edges only)."""
        if source_id not in self._entities or target_id not in self._entities:
            return False
        visited: Set[str] = {source_id}
        queue: deque = deque([(source_id, 0)])
        while queue:
            current, depth = queue.popleft()
            if depth >= max_depth:
                continue
            for rel in self.get_relationships(current, direction="out"):
                nid = rel.target_id
                if nid == target_id:
                    return True
                if nid not in visited:
                    visited.add(nid)
                    queue.append((nid, depth + 1))
        return False

    def find_paths(
        self,
        source_id: str,
        target_id: str,
        max_depth: int = 4,
    ) -> List[List[str]]:
        """Return all simple paths (entity_id lists) from source to target."""
        if source_id not in self._entities or target_id not in self._entities:
            return []
        results: List[List[str]] = []

        def _dfs(current: str, path: List[str], visited: Set[str]) -> None:
            if len(path) > max_depth + 1:
                return
            if current == target_id and len(path) > 1:
                results.append(list(path))
                return
            for rel in self.get_relationships(current, direction="out"):
                nid = rel.target_id
                if nid not in visited:
                    visited.add(nid)
                    path.append(nid)
                    _dfs(nid, path, visited)
                    path.pop()
                    visited.discard(nid)

        _dfs(source_id, [source_id], {source_id})
        return results

    def connected_components(self) -> List[Set[str]]:
        """Weakly connected components (ignores edge direction)."""
        visited: Set[str] = set()
        components: List[Set[str]] = []

        def _bfs(start: str) -> Set[str]:
            component: Set[str] = set()
            queue: deque = deque([start])
            while queue:
                node = queue.popleft()
                if node in visited:
                    continue
                visited.add(node)
                component.add(node)
                for rel in self.get_relationships(node, direction="both"):
                    nid = rel.target_id if rel.source_id == node else rel.source_id
                    if nid not in visited:
                        queue.append(nid)
            return component

        for eid in self._entities:
            if eid not in visited:
                components.append(_bfs(eid))

        return sorted(components, key=len, reverse=True)

    # ------------------------------------------------------------------
    # Merge
    # ------------------------------------------------------------------

    def merge(self, other: "TPINSGraph", overwrite_entities: bool = False) -> int:
        """
        Merge another TPINSGraph into this one.
        Returns the count of new entities added.
        """
        added = 0
        for eid, entity in other._entities.items():
            if eid not in self._entities:
                self.add_entity(entity)
                added += 1
            elif overwrite_entities:
                self.upsert_entity(entity)

        for rel in other._relationships.values():
            if (rel.source_id in self._entities
                    and rel.target_id in self._entities
                    and rel.edge_id not in self._relationships):
                self.add_relationship(rel)

        for flow in other._flows.values():
            if (flow.source_id in self._entities
                    and flow.target_id in self._entities
                    and flow.flow_id not in self._flows):
                self.add_flow(flow)

        return added

    # ------------------------------------------------------------------
    # Stats
    # ------------------------------------------------------------------

    @property
    def entity_count(self) -> int:
        return len(self._entities)

    @property
    def relationship_count(self) -> int:
        return len(self._relationships)

    @property
    def flow_count(self) -> int:
        return len(self._flows)

    def stats(self) -> dict:
        type_breakdown: Dict[str, int] = {}
        for e in self._entities.values():
            k = self._type_key(e.type)
            type_breakdown[k] = type_breakdown.get(k, 0) + 1

        rel_breakdown: Dict[str, int] = {}
        for r in self._relationships.values():
            k = r.type.value if isinstance(r.type, EdgeType) else str(r.type)
            rel_breakdown[k] = rel_breakdown.get(k, 0) + 1

        components = self.connected_components()
        return {
            "entities":                 self.entity_count,
            "relationships":            self.relationship_count,
            "flows":                    self.flow_count,
            "entity_type_breakdown":    type_breakdown,
            "relationship_type_breakdown": rel_breakdown,
            "connected_components":     len(components),
            "largest_component_size":   len(components[0]) if components else 0,
        }

    # ------------------------------------------------------------------
    # Serialisation
    # ------------------------------------------------------------------

    def to_dict(self) -> dict:
        return {
            "entities":      [e.to_dict() for e in self._entities.values()],
            "relationships": [r.to_dict() for r in self._relationships.values()],
            "flows":         [f.to_dict() for f in self._flows.values()],
        }

    @classmethod
    def from_dict(cls, d: dict) -> "TPINSGraph":
        g = cls()
        for ed in d.get("entities", []):
            g.add_entity(Entity.from_dict(ed))
        for rd in d.get("relationships", []):
            try:
                g.add_relationship(Relationship.from_dict(rd))
            except (ValueError, KeyError):
                pass
        for fd in d.get("flows", []):
            try:
                g.add_flow(Flow.from_dict(fd))
            except (ValueError, KeyError):
                pass
        return g

    # ------------------------------------------------------------------
    # Mermaid
    # ------------------------------------------------------------------

    def to_mermaid(self, max_edges: int = 50) -> str:
        lines = ["graph LR"]
        seen_nodes: Set[str] = set()

        def _safe(s: str) -> str:
            for ch in " -'\"()[]{}":
                s = s.replace(ch, "_")
            return s[:30]

        for rel in list(self._relationships.values())[:max_edges]:
            src = self._entities.get(rel.source_id)
            tgt = self._entities.get(rel.target_id)
            if not src or not tgt:
                continue

            src_key = _safe(rel.source_id)
            tgt_key = _safe(rel.target_id)

            if rel.source_id not in seen_nodes:
                t = self._type_key(src.type)
                lines.append(f'    {src_key}["{src.name}\\n{t}"]')
                seen_nodes.add(rel.source_id)
            if rel.target_id not in seen_nodes:
                t = self._type_key(tgt.type)
                lines.append(f'    {tgt_key}["{tgt.name}\\n{t}"]')
                seen_nodes.add(rel.target_id)

            edge_val = rel.type.value if isinstance(rel.type, EdgeType) else str(rel.type)
            arrow = "<-->" if rel.direction == EdgeDirection.BIDIRECTIONAL else "-->"
            lines.append(f'    {src_key} {arrow}|"{edge_val} {rel.strength:.0f}"| {tgt_key}')

        return "\n".join(lines)
