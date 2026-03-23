"""
Query Classifier — Stage 1.

Determines:
  task_types  (extraction / generation / analysis / simulation / multi_step)
  domain      (culinary / geopolitics / ml / dev / finance / legal / security / general)
  complexity  (low / medium / high)
  urgency     (realtime / batch)
"""
from __future__ import annotations

import re
from typing import Any, Dict, List

from ..models import Complexity, DomainType, QueryClassification, TaskType, Urgency

# ── Task type verb mapping ─────────────────────────────────────────────────────

_TASK_VERBS: Dict[str, TaskType] = {
    # extraction
    "extract":   TaskType.EXTRACTION, "mine":    TaskType.EXTRACTION,
    "parse":     TaskType.EXTRACTION, "scrape":  TaskType.EXTRACTION,
    "ingest":    TaskType.EXTRACTION, "import":  TaskType.EXTRACTION,
    "load":      TaskType.EXTRACTION, "read":    TaskType.EXTRACTION,
    # generation
    "generate":  TaskType.GENERATION, "create":  TaskType.GENERATION,
    "write":     TaskType.GENERATION, "build":   TaskType.GENERATION,
    "produce":   TaskType.GENERATION, "draft":   TaskType.GENERATION,
    "compose":   TaskType.GENERATION, "design":  TaskType.GENERATION,
    # analysis
    "analyze":   TaskType.ANALYSIS,   "analyse": TaskType.ANALYSIS,
    "evaluate":  TaskType.ANALYSIS,   "assess":  TaskType.ANALYSIS,
    "compare":   TaskType.ANALYSIS,   "score":   TaskType.ANALYSIS,
    "rank":      TaskType.ANALYSIS,   "audit":   TaskType.ANALYSIS,
    "review":    TaskType.ANALYSIS,   "examine": TaskType.ANALYSIS,
    # simulation
    "simulate":  TaskType.SIMULATION, "model":   TaskType.SIMULATION,
    "predict":   TaskType.SIMULATION, "forecast":TaskType.SIMULATION,
    "estimate":  TaskType.SIMULATION,
    # multi_step
    "optimize":  TaskType.MULTI_STEP, "improve": TaskType.MULTI_STEP,
    "refine":    TaskType.MULTI_STEP, "orchestrate": TaskType.MULTI_STEP,
    "pipeline":  TaskType.MULTI_STEP, "workflow":TaskType.MULTI_STEP,
    "automate":  TaskType.MULTI_STEP, "chain":   TaskType.MULTI_STEP,
    "iterate":   TaskType.MULTI_STEP,
}

# ── Domain keyword mapping ─────────────────────────────────────────────────────

_DOMAIN_PHRASES: Dict[str, DomainType] = {
    "machine learning": DomainType.ML,
    "deep learning":    DomainType.ML,
    "neural network":   DomainType.ML,
}

_DOMAIN_WORDS: Dict[str, DomainType] = {
    "culinary":    DomainType.CULINARY,  "recipe":    DomainType.CULINARY,
    "food":        DomainType.CULINARY,  "cooking":   DomainType.CULINARY,
    "cuisine":     DomainType.CULINARY,  "restaurant":DomainType.CULINARY,
    "geopolitics": DomainType.GEOPOLITICS, "geopolitical": DomainType.GEOPOLITICS,
    "political":   DomainType.GEOPOLITICS, "nation":   DomainType.GEOPOLITICS,
    "country":     DomainType.GEOPOLITICS, "conflict": DomainType.GEOPOLITICS,
    "military":    DomainType.GEOPOLITICS, "diplomacy":DomainType.GEOPOLITICS,
    "ml":          DomainType.ML,        "neural":    DomainType.ML,
    "training":    DomainType.ML,        "dataset":   DomainType.ML,
    "code":        DomainType.DEV,       "software":  DomainType.DEV,
    "api":         DomainType.DEV,       "programming":DomainType.DEV,
    "developer":   DomainType.DEV,       "codebase":  DomainType.DEV,
    "finance":     DomainType.FINANCE,   "financial": DomainType.FINANCE,
    "market":      DomainType.FINANCE,   "trading":   DomainType.FINANCE,
    "investment":  DomainType.FINANCE,   "stock":     DomainType.FINANCE,
    "legal":       DomainType.LEGAL,     "law":       DomainType.LEGAL,
    "contract":    DomainType.LEGAL,     "compliance":DomainType.LEGAL,
    "regulation":  DomainType.LEGAL,     "lawsuit":   DomainType.LEGAL,
    "security":    DomainType.SECURITY,  "cyber":     DomainType.SECURITY,
    "threat":      DomainType.SECURITY,  "malware":   DomainType.SECURITY,
    "vulnerability":DomainType.SECURITY, "exploit":   DomainType.SECURITY,
}

_REALTIME_SIGNALS = {
    "fast", "quick", "quickly", "realtime", "real-time",
    "urgent", "urgently", "now", "immediately", "asap", "instant",
}
_HIGH_COMPLEXITY_SIGNALS = {
    "multi-step", "pipeline", "orchestrat", "workflow",
    "cross-domain", "multiple", "complex", "comprehensive",
}
_LOW_COMPLEXITY_SIGNALS = {
    "simple", "quick", "single", "basic", "just", "only",
}


class QueryClassifier:
    """Classify a natural language query into structured task dimensions."""

    def classify(
        self,
        query: str,
        user_context: Dict[str, Any] = None,
    ) -> QueryClassification:
        ctx     = user_context or {}
        q_lower = query.lower()
        words   = set(re.findall(r"\b\w+\b", q_lower))

        task_types = self._detect_task_types(q_lower, words)
        domain     = self._detect_domain(q_lower, words, ctx)
        complexity = self._detect_complexity(q_lower, words, task_types)
        urgency    = self._detect_urgency(words, ctx)
        keywords   = sorted({w for w in words if len(w) > 3}, key=len, reverse=True)[:20]

        return QueryClassification(
            task_types=task_types,
            domain=domain,
            complexity=complexity,
            urgency=urgency,
            keywords=keywords,
        )

    # ── Private helpers ────────────────────────────────────────────────────────

    def _detect_task_types(self, q_lower: str, words: set) -> List[TaskType]:
        detected: List[TaskType] = []
        for verb, task_type in _TASK_VERBS.items():
            if verb in words and task_type not in detected:
                detected.append(task_type)
        if not detected:
            # Implicit multi-step: "X and Y" pattern
            if " and " in q_lower or " + " in q_lower:
                detected = [TaskType.MULTI_STEP]
            else:
                detected = [TaskType.ANALYSIS]
        return detected

    def _detect_domain(
        self, q_lower: str, words: set, ctx: Dict[str, Any]
    ) -> DomainType:
        # User context override
        if ctx.get("domain"):
            try:
                return DomainType(ctx["domain"])
            except ValueError:
                pass
        # Phrase matching first
        for phrase, dtype in _DOMAIN_PHRASES.items():
            if phrase in q_lower:
                return dtype
        # Word matching
        for word in words:
            if word in _DOMAIN_WORDS:
                return _DOMAIN_WORDS[word]
        return DomainType.GENERAL

    def _detect_complexity(
        self, q_lower: str, words: set, task_types: List[TaskType]
    ) -> Complexity:
        if any(sig in q_lower for sig in _HIGH_COMPLEXITY_SIGNALS):
            return Complexity.HIGH
        if any(sig in words for sig in _LOW_COMPLEXITY_SIGNALS):
            return Complexity.LOW
        if len(task_types) >= 3:
            return Complexity.HIGH
        if len(task_types) == 2:
            return Complexity.MEDIUM
        return Complexity.MEDIUM

    def _detect_urgency(self, words: set, ctx: Dict[str, Any]) -> Urgency:
        if ctx.get("urgency") == "realtime":
            return Urgency.REALTIME
        if words & _REALTIME_SIGNALS:
            return Urgency.REALTIME
        return Urgency.BATCH
