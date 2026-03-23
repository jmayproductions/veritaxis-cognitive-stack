"""
Intent Decomposer — breaks a natural language query into atomic sub-tasks.

Identifies: action verbs, domain, complexity, and task keywords.
"""
from __future__ import annotations

import re
import uuid
from typing import List

from ..models import SubTask

# ── Action verb → action type mapping ────────────────────────────────────────

_ACTION_VERBS: dict[str, str] = {
    # extraction
    "extract": "extraction", "parse": "extraction", "pull": "extraction",
    "mine": "extraction", "scrape": "extraction", "read": "extraction",
    "collect": "extraction", "gather": "extraction", "fetch": "extraction",
    # analysis
    "analyze": "analysis", "analyse": "analysis", "evaluate": "analysis",
    "assess": "analysis", "inspect": "analysis", "examine": "analysis",
    "detect": "analysis", "identify": "analysis", "measure": "analysis",
    # construction
    "build": "construction", "create": "construction", "generate": "construction",
    "make": "construction", "develop": "construction", "design": "construction",
    "construct": "construction", "produce": "construction",
    # classification
    "classify": "classification", "categorize": "classification",
    "label": "classification", "tag": "classification", "group": "classification",
    # transformation
    "transform": "transformation", "convert": "transformation",
    "translate": "transformation", "map": "transformation",
    "normalize": "transformation", "format": "transformation",
    # validation
    "validate": "validation", "verify": "validation", "check": "validation",
    "test": "validation", "confirm": "validation",
    # synthesis
    "synthesize": "synthesis", "summarize": "synthesis", "merge": "synthesis",
    "combine": "synthesis", "aggregate": "synthesis", "compile": "synthesis",
    # simulation
    "simulate": "simulation", "model": "simulation",
    "predict": "simulation", "forecast": "simulation",
    # ranking
    "rank": "ranking", "score": "ranking", "prioritize": "ranking",
    "optimize": "ranking", "sort": "ranking",
}

# ── Domain keyword sets ───────────────────────────────────────────────────────

_DOMAINS: dict[str, list[str]] = {
    "culinary":    ["recipe", "ingredient", "food", "cook", "cuisine", "meal", "dish"],
    "ml":          ["model", "training", "neural", "gradient", "embedding",
                    "classification", "prediction", "dataset", "loss", "epoch"],
    "geopolitics": ["country", "nation", "government", "policy", "war",
                    "election", "sanction", "treaty", "diplomacy",
                    "geopolitical", "geopolitics", "region", "conflict"],
    "finance":     ["price", "cost", "revenue", "profit", "market", "stock",
                    "investment", "pricing", "saas", "budget", "valuation"],
    "legal":       ["law", "regulation", "contract", "compliance", "court",
                    "rights", "clause", "statute"],
    "security":    ["threat", "attack", "vulnerability", "exploit", "breach",
                    "defense", "cve", "malware", "intrusion"],
    "software":    ["code", "function", "api", "deploy", "pipeline",
                    "algorithm", "system", "module", "endpoint", "schema"],
}

# ── Complexity signals ────────────────────────────────────────────────────────

_COMPLEXITY_HIGH = ["all", "entire", "comprehensive", "complete", "full",
                    "every", "deep", "thorough", "multi", "complex"]
_COMPLEXITY_LOW  = ["quick", "simple", "basic", "brief", "single", "one", "fast"]


class IntentDecomposer:
    """Decompose a free-text query into atomic sub-tasks."""

    def decompose(self, query: str) -> List[SubTask]:
        """Return a list of sub-tasks extracted from the query."""
        tokens = re.findall(r"\b\w+\b", query.lower())
        domain = self._detect_domain(tokens)
        complexity = self._detect_complexity(tokens)

        # Find action verbs
        found: list[tuple[str, str]] = []
        for token in tokens:
            if token in _ACTION_VERBS and token not in {v for _, v in found}:
                found.append((token, _ACTION_VERBS[token]))

        # Default if no verbs detected
        if not found:
            found = [("analyze", "analysis")]

        # Build one sub-task per unique action_type (deduplicate same type)
        seen_types: set[str] = set()
        tasks: List[SubTask] = []
        for verb, atype in found:
            if atype in seen_types:
                continue
            seen_types.add(atype)
            keywords = self._extract_keywords(query, verb)
            tasks.append(
                SubTask(
                    task_id=str(uuid.uuid4())[:6],
                    description=f"{verb.title()} step from: '{query[:80]}'",
                    action_verb=verb,
                    action_type=atype,
                    domain=domain,
                    complexity=complexity,
                    keywords=keywords,
                )
            )

        return tasks

    def _detect_domain(self, tokens: list[str]) -> str:
        scores: dict[str, int] = {d: 0 for d in _DOMAINS}
        for token in tokens:
            for domain, kws in _DOMAINS.items():
                if token in kws:
                    scores[domain] += 1
        best = max(scores, key=lambda d: scores[d])
        return best if scores[best] > 0 else "general"

    def _detect_complexity(self, tokens: list[str]) -> float:
        high = sum(1 for t in tokens if t in _COMPLEXITY_HIGH)
        low  = sum(1 for t in tokens if t in _COMPLEXITY_LOW)
        base = 0.5 + high * 0.1 - low * 0.1
        return round(min(1.0, max(0.1, base)), 2)

    def _extract_keywords(self, query: str, verb: str) -> list[str]:
        """Extract noun phrases near the action verb."""
        words = re.findall(r"\b[a-zA-Z]{3,}\b", query)
        stop = {"and", "the", "from", "with", "into", "that", "this",
                "for", "all", "using", "based", "then", "build", "create"}
        return [w.lower() for w in words if w.lower() not in stop
                and w.lower() != verb][:8]
