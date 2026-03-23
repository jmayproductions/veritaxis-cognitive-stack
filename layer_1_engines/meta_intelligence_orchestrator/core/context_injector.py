"""
Context Injector — Stage 6.

Injects high-level intent, user goals, and constraints into the shared
execution context that every system receives.
"""
from __future__ import annotations

from typing import Any, Dict

from ..models import QueryClassification


class ContextInjector:
    """Build the shared injection context for all systems."""

    def inject(
        self,
        query: str,
        classification: QueryClassification,
        user_context: Dict[str, Any],
        compute_budget: Dict[str, Any],
    ) -> Dict[str, Any]:
        return {
            "original_query":     query,
            "task_types":         [t.value for t in classification.task_types],
            "domain":             classification.domain.value,
            "complexity":         classification.complexity.value,
            "urgency":            classification.urgency.value,
            "user_goals":         user_context.get("goals", []),
            "output_format":      user_context.get("output_format", "structured"),
            "domain_constraints": user_context.get("constraints", []),
            "formatting_prefs":   user_context.get("formatting", {}),
            "token_budget":       compute_budget.get("tokens", 50_000),
            "max_latency_ms":     compute_budget.get("max_latency_ms", 30_000),
        }
