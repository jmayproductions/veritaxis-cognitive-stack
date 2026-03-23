"""
CodingKnowledgeBridge v1.0

Unified query layer across:
  - CKI (Coding Knowledge Ingester) — skills, functions, patterns
  - AgentBridge — Veritaxis + CodeSkull agents

Usage::

    from layer_1_engines.coding_knowledge_bridge import CodingKnowledgeBridge
    from layer_1_engines.coding_knowledge_ingester import CodingKnowledgeIngester
    from layer_1_engines.agent_bridge import AgentBridge

    cki    = CodingKnowledgeIngester()
    bridge = AgentBridge()

    ckb = CodingKnowledgeBridge(cki=cki, agent_bridge=bridge)

    # Unified query — returns skills + functions + agents for "fastapi"
    response = ckb.query("fastapi")

    # Find the best agent for a named skill
    agents = ckb.agents_for_skill("FastAPI Endpoint with Pydantic")

    # Export all knowledge as RAG chunks
    chunks = ckb.export_rag_chunks()

    # Summary
    print(ckb.report())
"""
from __future__ import annotations

import json
import logging
import uuid
from typing import Any, Dict, List, Optional

from .models import BridgeStats, QueryResponse, RAGChunk, ResultKind, UnifiedResult

__version__ = "1.0.0"
logger = logging.getLogger(__name__)

# Capability tags that indicate coding capability in agent registry
_CODING_CAPS = {
    "python", "javascript", "typescript", "java", "fastapi", "django", "flask",
    "sqlalchemy", "asyncio", "pytest", "debugging", "refactoring", "code_review",
    "api", "rest", "orm", "sql", "docker", "ci_cd", "code_generation",
    "static_analysis", "linting", "compilation", "parsing", "ast",
}


class CodingKnowledgeBridge:
    """
    Unified query interface across CKI knowledge store and AgentBridge registry.

    Provides:
      - Unified text search across skills, functions, patterns, agents
      - Agent-to-skill mapping (which agents handle which skill categories)
      - RAG chunk export for embedding pipelines
      - Coverage stats
    """

    def __init__(
        self,
        cki:          Optional[Any] = None,   # CodingKnowledgeIngester instance
        agent_bridge: Optional[Any] = None,   # AgentBridge instance
    ) -> None:
        self._cki    = cki
        self._bridge = agent_bridge

    # ── Core query ─────────────────────────────────────────────────────────────

    def query(
        self,
        text:       str,
        language:   Optional[str] = None,
        max_skills: int = 5,
        max_fns:    int = 5,
        max_agents: int = 5,
    ) -> QueryResponse:
        """
        Unified knowledge search.

        Searches CKI (skills, functions, patterns) and AgentBridge (agents)
        in parallel and returns a merged, ranked response.

        Args:
            text:       Free-text query (keyword, technology, pattern name).
            language:   Optional language filter (e.g. "python", "javascript").
            max_skills: Max skill results.
            max_fns:    Max function results.
            max_agents: Max agent results.

        Returns:
            QueryResponse with categorised result lists.
        """
        skills   = self._query_skills(text, language, max_skills)
        fns      = self._query_functions(text, language, max_fns)
        patterns = self._query_patterns(text, language)
        agents   = self._query_agents(text, max_agents)

        all_results = skills + fns + patterns + agents
        # Sort: skills first (highest practical value), then fns, patterns, agents
        kind_order = {ResultKind.SKILL: 0, ResultKind.FUNCTION: 1,
                      ResultKind.PATTERN: 2, ResultKind.AGENT: 3}
        all_results.sort(key=lambda r: (kind_order.get(r.kind, 9), -r.confidence))

        resp = QueryResponse(
            query    = text,
            results  = all_results,
            skills   = skills,
            functions= fns,
            agents   = agents,
            patterns = patterns,
        )
        logger.debug(
            "CKB query=%r → skills=%d fns=%d agents=%d patterns=%d",
            text, len(skills), len(fns), len(agents), len(patterns),
        )
        return resp

    # ── Agent-to-skill mapping ─────────────────────────────────────────────────

    def agents_for_skill(self, skill_name: str) -> List[UnifiedResult]:
        """
        Return agents best suited to execute or extend a named skill.

        Strategy: extract keywords from skill_name and tags, then route
        through AgentBridge.
        """
        if not self._bridge:
            return []

        # Pull skill from CKI to get its tags
        skill_tags: List[str] = []
        if self._cki:
            hits = self._cki.find_skills(skill_name, tag=None)
            if hits:
                skill_tags = hits[0].get("tags", [])

        # Build keyword list: words from name + tags
        keywords = skill_name.lower().split() + skill_tags
        seen:    set     = set()
        agents:  List[UnifiedResult] = []

        for kw in keywords:
            result = self._bridge.route(kw, limit=3)
            for agent in result.agents:
                if agent.agent_id not in seen:
                    seen.add(agent.agent_id)
                    agents.append(UnifiedResult(
                        kind        = ResultKind.AGENT,
                        name        = agent.name,
                        description = agent.description,
                        source      = agent.source.value,
                        tags        = agent.capability_tags[:6],
                        confidence  = 0.8,
                        payload     = {"agent_id": agent.agent_id, "tier": agent.tier},
                    ))

        return agents[:8]

    def coding_agents(self, source: Optional[str] = None) -> List[UnifiedResult]:
        """
        Return all agents from AgentBridge that have at least one coding-related
        capability tag.

        Args:
            source: "veritaxis" | "codeskull" | None (both).
        """
        if not self._bridge:
            return []
        seen: set = set()
        results: List[UnifiedResult] = []
        for cap in _CODING_CAPS:
            for agent in self._bridge.find_by_cap(cap, source=source):
                if agent.agent_id not in seen:
                    seen.add(agent.agent_id)
                    results.append(UnifiedResult(
                        kind        = ResultKind.AGENT,
                        name        = agent.name,
                        description = agent.description,
                        source      = agent.source.value,
                        tags        = agent.capability_tags[:6],
                        confidence  = 1.0,
                        payload     = {"agent_id": agent.agent_id, "tier": agent.tier},
                    ))
        return sorted(results, key=lambda r: r.name.lower())

    # ── RAG export ────────────────────────────────────────────────────────────

    def export_rag_chunks(self, output_path: Optional[str] = None) -> List[RAGChunk]:
        """
        Export all CKI knowledge as RAG-ready text chunks.

        Each chunk contains:
          - A skill template / function signature / agent description
          - Metadata (kind, language, source, tags) for filtering

        Args:
            output_path: If given, writes chunks as JSONL to this path.

        Returns:
            List of RAGChunk objects.
        """
        chunks: List[RAGChunk] = []
        chunks.extend(self._skill_chunks())
        chunks.extend(self._function_chunks())
        chunks.extend(self._agent_chunks())

        if output_path:
            with open(output_path, "w", encoding="utf-8") as f:
                for chunk in chunks:
                    f.write(json.dumps(chunk.to_dict()) + "\n")
            logger.info("CKB: wrote %d RAG chunks to %s", len(chunks), output_path)

        return chunks

    # ── Stats / report ────────────────────────────────────────────────────────

    def stats(self) -> BridgeStats:
        cki_skills    = 0
        cki_functions = 0
        cki_patterns  = 0
        if self._cki:
            # wildcard query to count items
            cki_skills    = len(self._cki.find_skills(""))
            cki_functions = len(self._cki.find_functions(""))
            cki_patterns  = len(self._cki.find_patterns())

        v_count = c_count = 0
        shared: List[str] = []
        if self._bridge:
            s = self._bridge.stats()
            v_count = s.veritaxis_count
            c_count = s.codeskull_count
            shared  = s.shared_capabilities

        return BridgeStats(
            cki_skills      = cki_skills,
            cki_functions   = cki_functions,
            cki_patterns    = cki_patterns,
            agent_veritaxis = v_count,
            agent_codeskull = c_count,
            total_agents    = v_count + c_count,
            shared_tags     = shared,
        )

    def report(self) -> str:
        s = self.stats()
        lines = [
            f"CodingKnowledgeBridge v{__version__}",
            "",
            "KNOWLEDGE STORE (CKI):",
            f"  Skills    : {s.cki_skills}",
            f"  Functions : {s.cki_functions}",
            f"  Patterns  : {s.cki_patterns}",
            "",
            "AGENT REGISTRY:",
            f"  Veritaxis : {s.agent_veritaxis}",
            f"  CodeSkull : {s.agent_codeskull}",
            f"  Total     : {s.total_agents}",
            "",
            f"TOTAL KNOWLEDGE ITEMS: {s.total_knowledge_items}",
        ]
        if s.shared_tags:
            preview = ", ".join(s.shared_tags[:10])
            lines += ["", f"SHARED CAPABILITY TAGS: {preview}"]
        return "\n".join(lines)

    # ── Private helpers ────────────────────────────────────────────────────────

    def _query_skills(
        self, text: str, language: Optional[str], limit: int
    ) -> List[UnifiedResult]:
        if not self._cki:
            return []
        hits = self._cki.find_skills(text, language=language)[:limit]
        return [
            UnifiedResult(
                kind        = ResultKind.SKILL,
                name        = h["name"],
                description = h["description"],
                language    = h.get("language"),
                source      = h.get("source", "CKI"),
                tags        = h.get("tags", []),
                confidence  = h.get("confidence", 1.0),
                payload     = h,
            )
            for h in hits
        ]

    def _query_functions(
        self, text: str, language: Optional[str], limit: int
    ) -> List[UnifiedResult]:
        if not self._cki:
            return []
        hits = self._cki.find_functions(text, language=language)[:limit]
        return [
            UnifiedResult(
                kind        = ResultKind.FUNCTION,
                name        = h.get("name", ""),
                description = h.get("docstring", "") or f"{h.get('language', '')} function",
                language    = h.get("language"),
                source      = h.get("path", ""),
                tags        = ["function"],
                confidence  = 0.9,
                payload     = h,
            )
            for h in hits
        ]

    def _query_patterns(
        self, text: str, language: Optional[str]
    ) -> List[UnifiedResult]:
        if not self._cki:
            return []
        hits = self._cki.find_patterns(language=language)
        # Filter by text if provided
        q = text.lower()
        if q:
            hits = [h for h in hits
                    if q in h.get("name", "").lower()
                    or q in h.get("category", "").lower()]
        return [
            UnifiedResult(
                kind        = ResultKind.PATTERN,
                name        = h.get("name", ""),
                description = h.get("description", "") or h.get("category", ""),
                language    = h.get("language"),
                source      = "CKI",
                tags        = [h.get("category", "pattern")],
                confidence  = 0.85,
                payload     = h,
            )
            for h in hits[:5]
        ]

    def _query_agents(self, text: str, limit: int) -> List[UnifiedResult]:
        if not self._bridge:
            return []
        result = self._bridge.route(text, limit=limit)
        return [
            UnifiedResult(
                kind        = ResultKind.AGENT,
                name        = a.name,
                description = a.description,
                source      = a.source.value,
                tags        = a.capability_tags[:6],
                confidence  = 0.75,
                payload     = {"agent_id": a.agent_id, "tier": a.tier,
                               "category": a.category},
            )
            for a in result.agents
        ][:limit]

    def _skill_chunks(self) -> List[RAGChunk]:
        if not self._cki:
            return []
        chunks: List[RAGChunk] = []
        for skill in self._cki.find_skills(""):
            content = (
                f"SKILL: {skill['name']}\n"
                f"Language: {skill.get('language', 'generic')}\n"
                f"Description: {skill['description']}\n"
                f"Tags: {', '.join(skill.get('tags', []))}\n"
                f"Template:\n{skill.get('template', '')[:800]}"
            )
            chunks.append(RAGChunk(
                chunk_id = f"skill:{str(uuid.uuid4())[:8]}",
                content  = content,
                metadata = {
                    "kind":     "skill",
                    "name":     skill["name"],
                    "language": skill.get("language"),
                    "tags":     skill.get("tags", []),
                    "source":   skill.get("source", "CKI"),
                },
            ))
        return chunks

    def _function_chunks(self) -> List[RAGChunk]:
        if not self._cki:
            return []
        chunks: List[RAGChunk] = []
        for fn in self._cki.find_functions("")[:100]:
            sig = f"def {fn.get('name', '')}({', '.join(fn.get('params', []))})"
            content = (
                f"FUNCTION: {sig}\n"
                f"Language: {fn.get('language', '')}\n"
                f"Module: {fn.get('path', '')}\n"
                f"Docstring: {fn.get('docstring', '') or 'n/a'}"
            )
            chunks.append(RAGChunk(
                chunk_id = f"fn:{str(uuid.uuid4())[:8]}",
                content  = content,
                metadata = {
                    "kind":     "function",
                    "name":     fn.get("name"),
                    "language": fn.get("language"),
                    "path":     fn.get("path"),
                },
            ))
        return chunks

    def _agent_chunks(self) -> List[RAGChunk]:
        if not self._bridge:
            return []
        chunks: List[RAGChunk] = []
        for agent in self.coding_agents():
            content = (
                f"AGENT: {agent.name}\n"
                f"Source: {agent.source}\n"
                f"Capabilities: {', '.join(agent.tags)}\n"
                f"Description: {agent.description}"
            )
            chunks.append(RAGChunk(
                chunk_id = f"agent:{str(uuid.uuid4())[:8]}",
                content  = content,
                metadata = {
                    "kind":   "agent",
                    "name":   agent.name,
                    "source": agent.source,
                    "tags":   agent.tags,
                },
            ))
        return chunks


def get_coding_knowledge_bridge_agent() -> Dict[str, Any]:
    return {
        "id":      "coding_knowledge_bridge",
        "name":    "Coding Knowledge Bridge",
        "version": __version__,
        "capabilities": [
            "unified_knowledge_query",
            "skill_to_agent_mapping",
            "rag_chunk_export",
            "cross_system_search",
            "coding_agent_discovery",
        ],
        "engine": CodingKnowledgeBridge,
    }


__all__ = ["CodingKnowledgeBridge", "get_coding_knowledge_bridge_agent"]
