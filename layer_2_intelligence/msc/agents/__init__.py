"""
MSC Agents package — 7 specialist agents for Modern Soft Colonialism analysis.
"""
from .debt_analysis_agent import DebtAnalysisAgent
from .labor_constraint_agent import LaborConstraintAgent
from .contract_audit_agent import ContractAuditAgent
from .platform_dependency_agent import PlatformDependencyAgent
from .supply_chain_agent import SupplyChainAgent
from .narrative_audit_agent import NarrativeAuditAgent
from .scis_scoring_agent import SCISScoringAgent

__all__ = [
    "DebtAnalysisAgent",
    "LaborConstraintAgent",
    "ContractAuditAgent",
    "PlatformDependencyAgent",
    "SupplyChainAgent",
    "NarrativeAuditAgent",
    "SCISScoringAgent",
]
