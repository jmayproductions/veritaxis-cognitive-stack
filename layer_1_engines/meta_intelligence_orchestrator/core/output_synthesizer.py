"""
Output Synthesizer — Stage 8.

Merges outputs from all systems into a single coherent final result.

Strategies:
  hierarchical       — last (most downstream) system is authoritative
  confidence_weighted — weight each system's contribution by confidence score
  domain_aware       — pick best system for this domain; fall back to confidence
"""
from __future__ import annotations

from typing import Any, Dict, List

from ..models import DomainType, ExecutionMode, SystemResult

# Domain → preferred authoritative system
_DOMAIN_PRIMARY: Dict[str, str] = {
    "culinary":    "ASC",
    "geopolitics": "ASC",
    "ml":          "ASC",
    "dev":         "ASC",
    "finance":     "ASC",
    "legal":       "ASC",
    "security":    "ASC",
    "general":     "ASC",
}


class OutputSynthesizer:
    """Merge system outputs into the final OrchestratorResult.final_output."""

    def synthesize(
        self,
        results: List[SystemResult],
        strategy: ExecutionMode,
        domain: DomainType = DomainType.GENERAL,
    ) -> Dict[str, Any]:
        if not results:
            return {"output": None, "confidence": 0.0, "source": "none", "status": "empty"}

        done = [r for r in results if r.status == "done"]
        if not done:
            best = max(results, key=lambda r: r.confidence)
            return {
                "output":     best.output,
                "confidence": round(best.confidence, 4),
                "source":     best.system_name,
                "status":     "degraded",
                "strategy":   "fallback",
            }

        if strategy == ExecutionMode.FAST_PATH:
            return self._hierarchical(done)
        if strategy == ExecutionMode.DEEP_PATH:
            return self._confidence_weighted(done)
        return self._domain_aware(done, domain)

    # ── Strategies ────────────────────────────────────────────────────────────

    def _hierarchical(self, results: List[SystemResult]) -> Dict[str, Any]:
        """Last completed (most downstream) system is authoritative."""
        primary = results[-1]
        return {
            "output":      primary.output,
            "confidence":  round(primary.confidence, 4),
            "source":      primary.system_name,
            "all_outputs": {r.system_name: r.output for r in results},
            "strategy":    "hierarchical",
        }

    def _confidence_weighted(self, results: List[SystemResult]) -> Dict[str, Any]:
        """Primary = highest-confidence system; record weight distribution."""
        total_conf = sum(r.confidence for r in results) or 1.0
        weights    = {r.system_name: round(r.confidence / total_conf, 4) for r in results}
        primary    = max(results, key=lambda r: r.confidence)
        return {
            "output":      primary.output,
            "confidence":  round(primary.confidence, 4),
            "source":      primary.system_name,
            "weights":     weights,
            "all_outputs": {r.system_name: r.output for r in results},
            "strategy":    "confidence_weighted",
        }

    def _domain_aware(
        self, results: List[SystemResult], domain: DomainType
    ) -> Dict[str, Any]:
        """Pick preferred system for this domain; fall back to confidence."""
        preferred = _DOMAIN_PRIMARY.get(domain.value, "ASC")
        for r in results:
            if r.system_name == preferred:
                return {
                    "output":      r.output,
                    "confidence":  round(r.confidence, 4),
                    "source":      r.system_name,
                    "all_outputs": {s.system_name: s.output for s in results},
                    "strategy":    "domain_aware",
                }
        return self._confidence_weighted(results)
