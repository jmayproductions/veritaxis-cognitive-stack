"""ANOCS agents — 7 meta-agents that orchestrate all ANOCS algorithms."""
from typing import Any, Dict, List
from ..models import ASOLevel, NCELevel, ARLLevel, SLRLevel, SSELevel, OperationMode
from ..scoring_engine import ANOCSEngine


class OrchestratorAgent:
    """Master coordinator: synthesizes all algorithms and directs operation mode."""

    def __init__(self, engine: ANOCSEngine):
        self.engine = engine

    def analyze(self) -> Dict[str, Any]:
        autonomous = self.engine.autonomous_operations()
        crisis_ops = self.engine.crisis_mode_operations()
        high_perf  = self.engine.high_performance_operations()
        top_sse    = self.engine.rank_by_sse()

        system_status = "AUTONOMOUS" if autonomous else "SUPERVISED"
        if crisis_ops:
            system_status = "CRISIS"

        return {
            "agent": "orchestrator",
            "system_status": system_status,
            "autonomous_operations": autonomous,
            "autonomous_count": len(autonomous),
            "crisis_operations": crisis_ops,
            "high_performance_operations": high_perf,
            "apex_operation": top_sse[0][0] if top_sse else None,
            "apex_sse_score": top_sse[0][1] if top_sse else None,
            "recommended_mode": "AUTONOMOUS_CONTROL" if len(autonomous) >= 2 else "STRATEGIC_OFFENSE",
            "total_operations": len(self.engine.registry.operations),
        }


class StrategyOptimizerAgent:
    """Analyzes ASO scores and identifies paths to full autonomous strategy."""

    def __init__(self, engine: ANOCSEngine):
        self.engine = engine

    def analyze(self) -> Dict[str, Any]:
        aso_rankings = self.engine.rank_by_aso()
        autonomous   = self.engine.autonomous_operations()
        non_auto     = [oid for oid, _ in aso_rankings if oid not in autonomous]

        avg_aso = (
            sum(rec.aso for rec in self.engine.registry.aso_records.values())
            / len(self.engine.registry.aso_records)
        ) if self.engine.registry.aso_records else 0.0

        return {
            "agent": "strategy_optimizer",
            "aso_rankings": aso_rankings,
            "autonomous_count": len(autonomous),
            "optimization_candidates": non_auto,
            "average_aso": round(avg_aso, 4),
            "top_strategy": aso_rankings[0][0] if aso_rankings else None,
            "aso_level_distribution": {
                level.name: len([oid for oid, rec in self.engine.registry.aso_records.items()
                                 if rec.aso_level == level])
                for level in ASOLevel
            },
        }


class ExecutionAgent:
    """Monitors NCE scores and narrative control execution quality."""

    def __init__(self, engine: ANOCSEngine):
        self.engine = engine

    def analyze(self) -> Dict[str, Any]:
        nce_rankings   = self.engine.rank_by_nce()
        max_control    = self.engine.maximum_control_operations()
        avg_nce = (
            sum(rec.nce for rec in self.engine.registry.nce_records.values())
            / len(self.engine.registry.nce_records)
        ) if self.engine.registry.nce_records else 0.0

        weakest = nce_rankings[-1] if nce_rankings else None

        return {
            "agent": "execution",
            "nce_rankings": nce_rankings,
            "maximum_control_operations": max_control,
            "maximum_control_count": len(max_control),
            "average_nce": round(avg_nce, 4),
            "strongest_execution": nce_rankings[0] if nce_rankings else None,
            "weakest_execution": weakest,
            "nce_level_distribution": {
                level.name: len([oid for oid, rec in self.engine.registry.nce_records.items()
                                 if rec.nce_level == level])
                for level in NCELevel
            },
        }


class FeedbackAgent:
    """Monitors ARL and identifies latency bottlenecks in the response loop."""

    def __init__(self, engine: ANOCSEngine):
        self.engine = engine

    def analyze(self) -> Dict[str, Any]:
        arl_rankings  = self.engine.rank_by_arl()  # ascending: fastest first
        ultra_fast    = self.engine.ultra_fast_operations()
        high_latency  = [oid for oid, rec in self.engine.registry.arl_records.items()
                         if rec.arl_level == ARLLevel.HIGH_LATENCY]

        avg_arl = (
            sum(rec.arl for rec in self.engine.registry.arl_records.values())
            / len(self.engine.registry.arl_records)
        ) if self.engine.registry.arl_records else 0.0

        return {
            "agent": "feedback",
            "arl_rankings": arl_rankings,
            "ultra_fast_operations": ultra_fast,
            "ultra_fast_count": len(ultra_fast),
            "high_latency_alerts": high_latency,
            "average_arl": round(avg_arl, 4),
            "fastest_operation": arl_rankings[0] if arl_rankings else None,
            "slowest_operation": arl_rankings[-1] if arl_rankings else None,
            "arl_level_distribution": {
                level.name: len([oid for oid, rec in self.engine.registry.arl_records.items()
                                 if rec.arl_level == level])
                for level in ARLLevel
            },
        }


class LearningAgent:
    """Tracks SLR progression and identifies self-optimizing breakthrough operations."""

    def __init__(self, engine: ANOCSEngine):
        self.engine = engine

    def analyze(self) -> Dict[str, Any]:
        slr_rankings    = self.engine.rank_by_slr()
        self_optimizing = self.engine.self_optimizing_operations()
        static_systems  = [oid for oid, rec in self.engine.registry.slr_records.items()
                           if rec.slr_level == SLRLevel.STATIC]

        avg_slr = (
            sum(rec.slr for rec in self.engine.registry.slr_records.values())
            / len(self.engine.registry.slr_records)
        ) if self.engine.registry.slr_records else 0.0

        return {
            "agent": "learning",
            "slr_rankings": slr_rankings,
            "self_optimizing_operations": self_optimizing,
            "self_optimizing_count": len(self_optimizing),
            "static_systems": static_systems,
            "average_slr": round(avg_slr, 4),
            "top_learner": slr_rankings[0] if slr_rankings else None,
            "slr_level_distribution": {
                level.name: len([oid for oid, rec in self.engine.registry.slr_records.items()
                                 if rec.slr_level == level])
                for level in SLRLevel
            },
        }


class RiskGovernorAgent:
    """Cross-algorithm risk governance: identifies dangerous mismatches and failure modes."""

    RISK_WEIGHTS = {"aso": 0.30, "nce": 0.25, "arl": 0.25, "slr": 0.20}

    def __init__(self, engine: ANOCSEngine):
        self.engine = engine

    def _compute_risk_score(self, oid: str) -> float:
        """Higher risk = lower ASO + lower SLR + higher ARL. Returns 0-100."""
        aso = self.engine.registry.aso_records[oid].aso
        nce = self.engine.registry.nce_records[oid].nce
        arl = self.engine.registry.arl_records[oid].arl
        slr = self.engine.registry.slr_records[oid].slr
        # Risk = inverse of performance (ARL is already a bad metric when high)
        return round((100 - aso) * 0.30 + (100 - nce) * 0.25 + arl * 0.25 + (100 - slr) * 0.20, 4)

    def analyze(self) -> Dict[str, Any]:
        risk_profile = {oid: self._compute_risk_score(oid)
                        for oid in self.engine.registry.operations}
        sorted_risk = sorted(risk_profile.items(), key=lambda x: x[1], reverse=True)

        high_risk = [oid for oid, score in sorted_risk if score >= 50.0]
        low_risk  = [oid for oid, score in sorted_risk if score < 30.0]

        return {
            "agent": "risk_governor",
            "risk_profile": risk_profile,
            "risk_ranking": sorted_risk,
            "high_risk_operations": high_risk,
            "low_risk_operations": low_risk,
            "highest_risk": sorted_risk[0] if sorted_risk else None,
            "lowest_risk": sorted_risk[-1] if sorted_risk else None,
            "overall_risk": "HIGH" if high_risk else "MODERATE" if any(s >= 35 for _, s in sorted_risk) else "LOW",
        }


class SimulationAgent:
    """SSE-focused agent: evaluates composite simulation capability and scenario readiness."""

    def __init__(self, engine: ANOCSEngine):
        self.engine = engine

    def analyze(self) -> Dict[str, Any]:
        sse_rankings    = self.engine.rank_by_sse()
        total_dominance = self.engine.total_dominance_operations()
        sim_only        = [oid for oid, rec in self.engine.registry.sse_records.items()
                           if rec.sse_level == SSELevel.SIMULATION_ONLY]

        avg_sse = (
            sum(rec.sse for rec in self.engine.registry.sse_records.values())
            / len(self.engine.registry.sse_records)
        ) if self.engine.registry.sse_records else 0.0

        return {
            "agent": "simulation",
            "sse_rankings": sse_rankings,
            "total_dominance_operations": total_dominance,
            "total_dominance_count": len(total_dominance),
            "simulation_only_operations": sim_only,
            "average_sse": round(avg_sse, 4),
            "recommended_scenario": sse_rankings[0][0] if sse_rankings else None,
            "sse_level_distribution": {
                level.name: len([oid for oid, rec in self.engine.registry.sse_records.items()
                                 if rec.sse_level == level])
                for level in SSELevel
            },
        }
