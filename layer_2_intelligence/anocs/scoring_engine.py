"""ANOCS scoring_engine — rankings, filters, validation, and report generation."""
from typing import Any, Dict, List, Tuple
from .models import (
    ANOCSRegistry, ASOLevel, NCELevel, ARLLevel, SLRLevel, SSELevel, OperationMode,
)


class ANOCSEngine:
    """ANOCS scoring and analysis engine."""

    def __init__(self, registry: ANOCSRegistry):
        self.registry = registry

    # ── Ranking methods ───────────────────────────────────────────────────────

    def rank_by_aso(self) -> List[Tuple[str, float]]:
        """Rank operations by Autonomous Strategy Optimization (descending)."""
        return sorted(
            [(oid, rec.aso) for oid, rec in self.registry.aso_records.items()],
            key=lambda x: x[1], reverse=True,
        )

    def rank_by_nce(self) -> List[Tuple[str, float]]:
        """Rank operations by Narrative Control Effectiveness (descending)."""
        return sorted(
            [(oid, rec.nce) for oid, rec in self.registry.nce_records.items()],
            key=lambda x: x[1], reverse=True,
        )

    def rank_by_arl(self) -> List[Tuple[str, float]]:
        """Rank operations by Adaptive Response Latency (ascending — lower is faster)."""
        return sorted(
            [(oid, rec.arl) for oid, rec in self.registry.arl_records.items()],
            key=lambda x: x[1], reverse=False,
        )

    def rank_by_slr(self) -> List[Tuple[str, float]]:
        """Rank operations by System Learning Rate (descending)."""
        return sorted(
            [(oid, rec.slr) for oid, rec in self.registry.slr_records.items()],
            key=lambda x: x[1], reverse=True,
        )

    def rank_by_sse(self) -> List[Tuple[str, float]]:
        """Rank operations by Simulation & Scenario Engine composite (descending)."""
        return sorted(
            [(oid, rec.sse) for oid, rec in self.registry.sse_records.items()],
            key=lambda x: x[1], reverse=True,
        )

    # ── Category filters ──────────────────────────────────────────────────────

    def autonomous_operations(self) -> List[str]:
        """Operations where ASO has reached AUTONOMOUS tier (≥90)."""
        return [oid for oid, rec in self.registry.aso_records.items()
                if rec.aso_level == ASOLevel.AUTONOMOUS]

    def ultra_fast_operations(self) -> List[str]:
        """Operations with ULTRA_FAST response latency (ARL ≤25)."""
        return [oid for oid, rec in self.registry.arl_records.items()
                if rec.arl_level == ARLLevel.ULTRA_FAST]

    def maximum_control_operations(self) -> List[str]:
        """Operations with MAXIMUM_CONTROL narrative effectiveness (NCE ≥90)."""
        return [oid for oid, rec in self.registry.nce_records.items()
                if rec.nce_level == NCELevel.MAXIMUM_CONTROL]

    def self_optimizing_operations(self) -> List[str]:
        """Operations where system has reached SELF_OPTIMIZING learning state (SLR ≥90)."""
        return [oid for oid, rec in self.registry.slr_records.items()
                if rec.slr_level == SLRLevel.SELF_OPTIMIZING]

    def total_dominance_operations(self) -> List[str]:
        """Operations achieving TOTAL_DOMINANCE composite score (SSE ≥90)."""
        return [oid for oid, rec in self.registry.sse_records.items()
                if rec.sse_level == SSELevel.TOTAL_DOMINANCE]

    def crisis_mode_operations(self) -> List[str]:
        """Operations running in CRISIS_RESPONSE mode."""
        return [oid for oid, op in self.registry.operations.items()
                if op.operation_mode == OperationMode.CRISIS_RESPONSE]

    def high_performance_operations(self) -> List[str]:
        """Operations with AUTONOMOUS ASO and ≥FULL_CONTROL SSE — true elite tier."""
        autonomous = set(self.autonomous_operations())
        full_or_total = set(
            oid for oid, rec in self.registry.sse_records.items()
            if rec.sse_level in (SSELevel.FULL_CONTROL, SSELevel.TOTAL_DOMINANCE)
        )
        return list(autonomous & full_or_total)

    def underperforming_operations(self) -> List[str]:
        """Operations with MODERATE_CONTROL or INEFFECTIVE NCE — below threshold."""
        return [oid for oid, rec in self.registry.nce_records.items()
                if rec.nce_level in (NCELevel.MODERATE_CONTROL, NCELevel.INEFFECTIVE)]

    # ── Aggregate validation ──────────────────────────────────────────────────

    def validate_all(self) -> Dict[str, Dict[str, int]]:
        """Tally level distribution for all 5 algorithms."""
        aso_counts: Dict[str, int] = {}
        for rec in self.registry.aso_records.values():
            k = rec.aso_level.name
            aso_counts[k] = aso_counts.get(k, 0) + 1

        nce_counts: Dict[str, int] = {}
        for rec in self.registry.nce_records.values():
            k = rec.nce_level.name
            nce_counts[k] = nce_counts.get(k, 0) + 1

        arl_counts: Dict[str, int] = {}
        for rec in self.registry.arl_records.values():
            k = rec.arl_level.name
            arl_counts[k] = arl_counts.get(k, 0) + 1

        slr_counts: Dict[str, int] = {}
        for rec in self.registry.slr_records.values():
            k = rec.slr_level.name
            slr_counts[k] = slr_counts.get(k, 0) + 1

        sse_counts: Dict[str, int] = {}
        for rec in self.registry.sse_records.values():
            k = rec.sse_level.name
            sse_counts[k] = sse_counts.get(k, 0) + 1

        return {
            "aso": aso_counts,
            "nce": nce_counts,
            "arl": arl_counts,
            "slr": slr_counts,
            "sse": sse_counts,
        }

    # ── Reports ───────────────────────────────────────────────────────────────

    def generate_anocs_report(self) -> Dict[str, Any]:
        """Generate comprehensive ANOCS system report."""
        aso_top  = self.rank_by_aso()
        nce_top  = self.rank_by_nce()
        arl_top  = self.rank_by_arl()
        slr_top  = self.rank_by_slr()
        sse_top  = self.rank_by_sse()
        val      = self.validate_all()

        autonomous = self.autonomous_operations()
        total_dom  = self.total_dominance_operations()
        crisis_ops = self.crisis_mode_operations()
        high_perf  = self.high_performance_operations()

        return {
            "module": "ANOCS",
            "stack_position": 20,
            "total_operations": len(self.registry.operations),
            "rankings": {
                "by_aso": aso_top,
                "by_nce": nce_top,
                "by_arl": arl_top,
                "by_slr": slr_top,
                "by_sse": sse_top,
            },
            "level_distribution": val,
            "autonomous_operations": autonomous,
            "total_dominance_operations": total_dom,
            "crisis_mode_operations": crisis_ops,
            "high_performance_operations": high_perf,
            "underperforming_operations": self.underperforming_operations(),
            "apex_operation": sse_top[0][0] if sse_top else None,
            "fastest_response": arl_top[0][0] if arl_top else None,
            "system_status": "AUTONOMOUS" if autonomous else "SUPERVISED",
        }

    def veritaxis_entry(self) -> Dict[str, Any]:
        """Return ANOCS Veritaxis stack integration metadata."""
        return {
            "module": "ANOCS",
            "version": "1.0.0",
            "stack_position": 20,
            "full_name": "Autonomous Narrative Orchestration & Control System",
            "final_output": "Autonomous Cognitive Intelligence Engine (ACIE)",
            "algorithms": ["ASO", "NCE", "ARL", "SLR", "SSE"],
            "operation_count": len(self.registry.operations),
            "capabilities": [
                "autonomous_strategy_optimization",
                "narrative_control_effectiveness",
                "adaptive_response_latency",
                "system_learning_rate",
                "simulation_scenario_engine",
            ],
            "meta_agents": [
                "OrchestratorAgent",
                "StrategyOptimizerAgent",
                "ExecutionAgent",
                "FeedbackAgent",
                "LearningAgent",
                "RiskGovernorAgent",
                "SimulationAgent",
            ],
            "layer": "layer_2_intelligence",
            "role": "autonomous_orchestration_capstone",
        }
