"""
Value Extractor — Stage 1.

Identifies monetizable value units from outputs (AME / ASC / AEE / CLM).
Categories: tool | knowledge_system | workflow | asset
"""
from __future__ import annotations

import uuid
from typing import Any, Dict, List, Optional

from ..models import ValueUnit


_CATEGORY_KEYWORDS: Dict[str, List[str]] = {
    "tool": [
        "tool", "engine", "generator", "processor", "converter",
        "calculator", "analyzer", "parser", "builder",
    ],
    "knowledge_system": [
        "knowledge", "system", "framework", "protocol", "methodology",
        "database", "corpus", "index", "intelligence",
    ],
    "workflow": [
        "workflow", "pipeline", "process", "automation", "flow",
        "sequence", "loop", "orchestrat",
    ],
    "asset": [
        "pdf", "template", "script", "prompt", "dataset",
        "training", "model", "report", "playbook",
    ],
}

_HIGH_VALUE_SIGNALS  = {"production", "enterprise", "deploy", "scalable", "optimize", "revenue", "saas"}
_MED_VALUE_SIGNALS   = {"process", "automate", "analyze", "generate", "build", "create"}


class ValueExtractor:
    """Extract monetizable value units from engine outputs."""

    def extract(
        self,
        outputs: Any,
        context: Dict[str, Any],
    ) -> List[ValueUnit]:
        units: List[ValueUnit] = []

        if isinstance(outputs, dict):
            self._from_dict(outputs, units, context)
        elif isinstance(outputs, list):
            for item in outputs:
                if isinstance(item, dict):
                    self._from_dict(item, units, context)
                elif isinstance(item, str) and item.strip():
                    units.append(self._unit_from_string(item, context))

        if not units:
            units.append(self._fallback_unit(outputs, context))

        # Filter low-signal units
        return [u for u in units if u.estimated_value >= 0.1]

    # ── private helpers ────────────────────────────────────────────────────────

    def _from_dict(
        self,
        data: Dict[str, Any],
        units: List[ValueUnit],
        context: Dict[str, Any],
    ) -> None:
        for key, value in data.items():
            unit = self._classify(key, value, context)
            if unit:
                units.append(unit)

    def _classify(
        self,
        key: str,
        value: Any,
        context: Dict[str, Any],
    ) -> Optional[ValueUnit]:
        key_lower = key.lower()
        category  = self._detect_category(key_lower)
        score     = self._score_value(key_lower, value, context)

        if score < 0.1:
            return None

        if isinstance(value, dict):
            desc = str(list(value.keys()))[:120]
        else:
            desc = str(value)[:120]

        return ValueUnit(
            unit_id         = str(uuid.uuid4())[:8],
            name            = key.replace("_", " ").title(),
            category        = category,
            description     = desc,
            estimated_value = round(min(score, 1.0), 4),
            source          = context.get("source_engine", "unknown"),
            tags            = self._extract_tags(key_lower, value),
        )

    def _unit_from_string(self, text: str, context: Dict[str, Any]) -> ValueUnit:
        words = text.lower().split()
        category = "workflow"
        for cat, kws in _CATEGORY_KEYWORDS.items():
            if any(kw in words for kw in kws):
                category = cat
                break
        score = 0.3 + 0.1 * sum(1 for w in words if w in _HIGH_VALUE_SIGNALS)
        return ValueUnit(
            unit_id         = str(uuid.uuid4())[:8],
            name            = text[:60].title(),
            category        = category,
            description     = text[:120],
            estimated_value = round(min(score, 1.0), 4),
            source          = context.get("source_engine", "unknown"),
            tags            = [w for w in words if w in _HIGH_VALUE_SIGNALS][:5],
        )

    def _detect_category(self, key: str) -> str:
        for category, keywords in _CATEGORY_KEYWORDS.items():
            if any(kw in key for kw in keywords):
                return category
        return "workflow"

    def _score_value(self, key: str, value: Any, context: Dict[str, Any]) -> float:
        text = (key + " " + str(value)).lower()
        score = 0.3
        for sig in _HIGH_VALUE_SIGNALS:
            if sig in text:
                score += 0.15
        for sig in _MED_VALUE_SIGNALS:
            if sig in text:
                score += 0.07
        return score

    def _extract_tags(self, key: str, value: Any) -> List[str]:
        text = (key + " " + str(value)).lower()
        tags: List[str] = []
        for cat, kws in _CATEGORY_KEYWORDS.items():
            for kw in kws:
                if kw in text and kw not in tags:
                    tags.append(kw)
                    break
        return tags[:5]

    def _fallback_unit(self, outputs: Any, context: Dict[str, Any]) -> ValueUnit:
        domain = context.get("domain", "general")
        return ValueUnit(
            unit_id         = str(uuid.uuid4())[:8],
            name            = f"{domain.title()} Intelligence System",
            category        = "knowledge_system",
            description     = f"Extracted intelligence from the {domain} domain.",
            estimated_value = 0.5,
            source          = context.get("source_engine", "unknown"),
            tags            = [domain],
        )
