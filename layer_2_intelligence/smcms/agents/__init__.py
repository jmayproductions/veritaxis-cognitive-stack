"""SMCMS agents — 6 agents covering all algorithm dimensions."""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import Any
from ..models import SMCMSRegistry, PCILevel, CCILevel, ACSLevel, DISLevel, DOLSLevel, CPDSLevel
from ..scoring_engine import SMCMSEngine


# ── PlatformAgent ─────────────────────────────────────────────────────────────

@dataclass
class PlatformAgent:
    KEY = "platform"
    engine: SMCMSEngine

    def run(self) -> dict[str, Any]:
        reg = self.engine.registry
        monopoly = [pid for pid, r in reg.pci_records.items() if r.pci_level == PCILevel.MONOPOLY]
        high_or_mono = [
            pid for pid, r in reg.pci_records.items()
            if r.pci_level in (PCILevel.HIGH_CONCENTRATION, PCILevel.MONOPOLY)
        ]
        rank = self.engine.rank_by_pci()
        return {
            "agent": self.KEY,
            "monopoly_count": len(monopoly),
            "high_or_monopoly_count": len(high_or_mono),
            "top_platform": rank[0][0] if rank else None,
            "top_pci": rank[0][1] if rank else None,
            "monopoly_platforms": monopoly,
        }


# ── CreatorAgent ──────────────────────────────────────────────────────────────

@dataclass
class CreatorAgent:
    KEY = "creator"
    engine: SMCMSEngine

    def run(self) -> dict[str, Any]:
        reg = self.engine.registry
        elite = [pid for pid, r in reg.cci_records.items() if r.cci_level == CCILevel.ELITE_CAPTURE]
        high_or_elite = [
            pid for pid, r in reg.cci_records.items()
            if r.cci_level in (CCILevel.HIGH_CONCENTRATION, CCILevel.ELITE_CAPTURE)
        ]
        rank = self.engine.rank_by_cci()
        return {
            "agent": self.KEY,
            "elite_capture_count": len(elite),
            "high_or_elite_count": len(high_or_elite),
            "top_platform": rank[0][0] if rank else None,
            "top_cci": rank[0][1] if rank else None,
            "elite_capture_platforms": elite,
        }


# ── AlgorithmAgent ────────────────────────────────────────────────────────────

@dataclass
class AlgorithmAgent:
    KEY = "algorithm"
    engine: SMCMSEngine

    def run(self) -> dict[str, Any]:
        reg = self.engine.registry
        total = [pid for pid, r in reg.acs_records.items() if r.acs_level == ACSLevel.TOTAL_CONTROL]
        high_or_total = [
            pid for pid, r in reg.acs_records.items()
            if r.acs_level in (ACSLevel.HIGH_CONTROL, ACSLevel.TOTAL_CONTROL)
        ]
        rank = self.engine.rank_by_acs()
        return {
            "agent": self.KEY,
            "total_control_count": len(total),
            "high_or_total_count": len(high_or_total),
            "top_platform": rank[0][0] if rank else None,
            "top_acs": rank[0][1] if rank else None,
            "total_control_platforms": total,
        }


# ── RiskAgent ─────────────────────────────────────────────────────────────────

@dataclass
class RiskAgent:
    KEY = "risk"
    engine: SMCMSEngine

    def run(self) -> dict[str, Any]:
        reg = self.engine.registry
        critical = [pid for pid, r in reg.dis_records.items() if r.dis_level == DISLevel.CRITICAL_RISK]
        high_or_critical = [
            pid for pid, r in reg.dis_records.items()
            if r.dis_level in (DISLevel.HIGH_RISK, DISLevel.CRITICAL_RISK)
        ]
        rank = self.engine.rank_by_dis()
        return {
            "agent": self.KEY,
            "critical_risk_count": len(critical),
            "high_or_critical_count": len(high_or_critical),
            "top_platform": rank[0][0] if rank else None,
            "top_dis": rank[0][1] if rank else None,
            "critical_risk_platforms": critical,
        }


# ── DataAgent ─────────────────────────────────────────────────────────────────

@dataclass
class DataAgent:
    KEY = "data"
    engine: SMCMSEngine

    def run(self) -> dict[str, Any]:
        reg = self.engine.registry
        total = [pid for pid, r in reg.dols_records.items() if r.dols_level == DOLSLevel.TOTAL_LOCKIN]
        high_or_total = [
            pid for pid, r in reg.dols_records.items()
            if r.dols_level in (DOLSLevel.HIGH_LOCKIN, DOLSLevel.TOTAL_LOCKIN)
        ]
        rank = self.engine.rank_by_dols()
        return {
            "agent": self.KEY,
            "total_lockin_count": len(total),
            "high_or_total_count": len(high_or_total),
            "top_platform": rank[0][0] if rank else None,
            "top_dols": rank[0][1] if rank else None,
            "total_lockin_platforms": total,
        }


# ── DependencyAgent ───────────────────────────────────────────────────────────

@dataclass
class DependencyAgent:
    KEY = "dependency"
    engine: SMCMSEngine

    def run(self) -> dict[str, Any]:
        reg = self.engine.registry
        critical = [pid for pid, r in reg.cpds_records.items() if r.cpds_level == CPDSLevel.CRITICAL_DEPENDENCY]
        high_or_critical = [
            pid for pid, r in reg.cpds_records.items()
            if r.cpds_level in (CPDSLevel.HIGH_DEPENDENCY, CPDSLevel.CRITICAL_DEPENDENCY)
        ]
        rank = self.engine.rank_by_cpds()
        return {
            "agent": self.KEY,
            "critical_dependency_count": len(critical),
            "high_or_critical_count": len(high_or_critical),
            "top_platform": rank[0][0] if rank else None,
            "top_cpds": rank[0][1] if rank else None,
            "critical_dependency_platforms": critical,
        }


# ── Factory functions ─────────────────────────────────────────────────────────

def build_agents(engine: SMCMSEngine) -> dict[str, object]:
    return {
        PlatformAgent.KEY: PlatformAgent(engine),
        CreatorAgent.KEY: CreatorAgent(engine),
        AlgorithmAgent.KEY: AlgorithmAgent(engine),
        RiskAgent.KEY: RiskAgent(engine),
        DataAgent.KEY: DataAgent(engine),
        DependencyAgent.KEY: DependencyAgent(engine),
    }


def run_all_agents(engine: SMCMSEngine) -> dict[str, dict]:
    agents = build_agents(engine)
    return {key: agent.run() for key, agent in agents.items()}
