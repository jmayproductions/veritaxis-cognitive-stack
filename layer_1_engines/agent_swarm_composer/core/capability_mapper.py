"""
Capability Mapper — scores agent candidates against each sub-task.

Scoring modes
─────────────
semantic  (sentence-transformers installed)
  weight  = semantic_similarity×0.55 + domain_affinity×0.25 + confidence×0.20

keyword   (stdlib only, automatic fallback)
  weight  = keyword_overlap×0.40    + domain_affinity×0.35 + confidence×0.25

The SemanticMatcher handles lazy model loading and embedding caching.
Agent texts are batch-encoded once on first call, then served from cache.
"""
from __future__ import annotations

import re
from typing import Any, Dict, List, Optional

from ..models import AgentCandidate, SubTask
from .semantic_matcher import SemanticMatcher

# ── Action type → preferred agent domains ────────────────────────────────────

_DOMAIN_AFFINITY: dict[str, list[str]] = {
    "extraction":     ["execution", "computation", "general"],
    "analysis":       ["analysis", "scoring", "computation", "general"],
    "construction":   ["orchestration", "computation", "execution", "general"],
    "classification": ["decision", "analysis", "scoring", "general"],
    "transformation": ["execution", "computation", "validation", "general"],
    "validation":     ["validation", "decision", "general"],
    "synthesis":      ["analysis", "orchestration", "general"],
    "simulation":     ["computation", "scoring", "general"],
    "ranking":        ["scoring", "decision", "general"],
}


# ── Agent field accessors (AgentSpec or plain dict) ───────────────────────────

def _get(agent: Any, field: str, default: Any = "") -> Any:
    if isinstance(agent, dict):
        return agent.get(field, default)
    return getattr(agent, field, default)


def _agent_text(agent: Any) -> str:
    """Flat text blob used for both keyword and semantic scoring."""
    parts = [
        _get(agent, "agent_name"),
        _get(agent, "domain"),
        _get(agent, "description"),
        " ".join(_get(agent, "rules", [])),
        " ".join(_get(agent, "inputs", [])),
        _get(agent, "output_type"),
    ]
    return " ".join(str(p) for p in parts).lower()


def _task_text(task: SubTask) -> str:
    """Text representation of a sub-task for embedding."""
    return f"{task.action_verb} {task.description} {' '.join(task.keywords)}"


def _keyword_overlap(keywords: List[str], agent_text: str) -> float:
    if not keywords:
        return 0.0
    hits = sum(1 for kw in keywords if kw.lower() in agent_text)
    return hits / len(keywords)


class CapabilityMapper:
    """Score agents against sub-tasks and return ranked candidate lists."""

    def __init__(self, matcher: Optional[SemanticMatcher] = None) -> None:
        """
        Args:
            matcher: SemanticMatcher instance.  If None, creates one.
                     Pass SemanticMatcher(model_name="...") to use a different model.
        """
        self._matcher = matcher or SemanticMatcher()

    @property
    def using_semantic(self) -> bool:
        return self._matcher.is_available()

    @property
    def backend(self) -> str:
        return self._matcher.backend

    def map(
        self,
        tasks: List[SubTask],
        agent_pool: List[Any],
        precompute: bool = True,
    ) -> Dict[str, List[AgentCandidate]]:
        """
        Score every agent against every task; return ranked lists per task.

        Args:
            tasks:       Sub-tasks from IntentDecomposer
            agent_pool:  AgentSpec list or compatible dicts
            precompute:  If True, batch-encode all agent texts before scoring
                         (recommended — much faster for pools > 5 agents)

        Returns:
            Dict[task_id → sorted List[AgentCandidate]]
        """
        if not agent_pool:
            return {t.task_id: [] for t in tasks}

        # Warm up embeddings for all agents in one batch pass
        if precompute and self._matcher.is_available():
            agent_texts = [_agent_text(a) for a in agent_pool]
            self._matcher.warm_up(agent_texts)

        result: Dict[str, List[AgentCandidate]] = {}
        for task in tasks:
            candidates = [
                self._score_agent(task, agent)
                for agent in agent_pool
            ]
            candidates.sort(key=lambda c: c.score, reverse=True)
            result[task.task_id] = candidates

        return result

    # ── Scoring ───────────────────────────────────────────────────────────────

    def _score_agent(self, task: SubTask, agent: Any) -> AgentCandidate:
        if self._matcher.is_available():
            score, breakdown = self._semantic_score(task, agent)
        else:
            score, breakdown = self._keyword_score(task, agent)
        return AgentCandidate(
            agent=agent,
            task_id=task.task_id,
            score=round(score, 4),
            score_breakdown=breakdown,
        )

    def _semantic_score(
        self, task: SubTask, agent: Any
    ) -> tuple[float, dict]:
        task_txt = _task_text(task)
        agent_txt = _agent_text(agent)

        semantic_sim = self._matcher.similarity(task_txt, agent_txt)
        domain_score = self._domain_score(task, agent)
        confidence   = float(_get(agent, "confidence", 0.75))

        total = (
            semantic_sim * 0.55
            + domain_score * 0.25
            + confidence   * 0.20
        )
        return total, {
            "semantic_similarity": round(semantic_sim, 4),
            "domain_affinity":     round(domain_score, 4),
            "agent_confidence":    round(confidence,   4),
            "method": "semantic",
        }

    def _keyword_score(
        self, task: SubTask, agent: Any
    ) -> tuple[float, dict]:
        agent_txt = _agent_text(agent)
        all_kws   = task.keywords + [task.action_verb, task.domain]

        kw_score     = _keyword_overlap(all_kws, agent_txt)
        domain_score = self._domain_score(task, agent)
        confidence   = float(_get(agent, "confidence", 0.75))

        total = (
            kw_score     * 0.40
            + domain_score * 0.35
            + confidence   * 0.25
        )
        return total, {
            "keyword_overlap":  round(kw_score,     4),
            "domain_affinity":  round(domain_score, 4),
            "agent_confidence": round(confidence,   4),
            "method": "keyword",
        }

    def _domain_score(self, task: SubTask, agent: Any) -> float:
        domain    = str(_get(agent, "domain", "general"))
        preferred = _DOMAIN_AFFINITY.get(task.action_type, ["general"])
        return 1.0 if domain in preferred else 0.3
