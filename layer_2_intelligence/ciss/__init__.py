"""
CISS — Civilizational Intelligence & Stewardship System
========================================================

Purpose
-------
A public-interest intelligence layer that:
  - Monitors long-term societal health (economy, trust, cohesion, information integrity)
  - Forecasts emerging risks (instability, misinformation waves, polarisation spikes)
  - Surfaces verifiable, uncertainty-tagged insights for decision-makers and the public
  - Recommends transparent, non-coercive interventions (education, communication, resource allocation)

Directive: observe → forecast → safeguard → inform
No covert influence. No behavioural manipulation. Transparency + auditability only.

Metrics
-------
CHI  — Civilizational Health Index        (0–100 per domain + composite)
RSI  — Risk Severity Index                (0–100, tier: stable / watch / elevated / critical)
ICI  — Information Clarity Index          (signal vs noise ratio)
TCI  — Trust Cohesion Index               (institutional trust + social cohesion)
IRI  — Intervention Result Index          (measured impact over time)

Agent swarm
-----------
HealthAgent       → computes CHI across 5 domains
RiskAgent         → runs REWE, produces RSI and active risk flags
EvidenceAgent     → enforces GTRVS confidence + UPACCS provenance on all outputs
InsightAgent      → generates EBIG briefs (what / verified / uncertain / next)
InterventionAgent → selects from NCIL (non-coercive only, human oversight required)
OutcomeAgent      → measures IRI, prepares governance-gated ANOCS feedback
GovernanceAgent   → enforces 6 hard guardrails, writes immutable audit log

Stack integration
-----------------
CSIADS / CIVWS   → authentic crowd signal validation
RFPWS / CIBFS    → fracture mapping and belief formation signals
CMES  / BSEWS    → narrative instability detection
DCDS  / FMGS     → economic stress signals
IPMSIS / MTCDS   → institutional trust + media credibility tracking
AIDDS / CNDFIS   → deception detection and claim forensic validation
GTRVS / UPACCS   → ground truth confidence + provenance chain
ANOCS            → adaptive outcome learning (governance-gated)

Hard guardrails (non-negotiable)
---------------------------------
1. No covert targeting of groups or individuals
2. No manipulation of beliefs or emotions
3. All outputs cite evidence and state uncertainty explicitly
4. Full UPACCS provenance on all claims
5. Human oversight required before any intervention is implemented
6. Strict separation: analysis ≠ advocacy

Quick start
-----------
    from layer_2_intelligence.ciss import CISSSystem

    system = CISSSystem.load()
    report = system.report()

    print(report.chi.composite)        # e.g. 51.6
    print(report.chi.level)            # "Moderate"
    print(report.rsi.tier.value)       # "Elevated"
    print(report.ici.signal_ratio)     # e.g. 0.41
    print(report.tci.score)            # e.g. 47.0
    print(report.iri.score)            # e.g. 71.5

    # Per-agent results
    agents = system.run_agents()
    for result in agents:
        print(result["agent"], result)

    # Governance check alone
    gov = system.agents()["governance"]
    print(gov.run())
"""
from __future__ import annotations
from typing import Any, Dict, List

from .models import (
    CISSRegistry,
    DomainHealthRecord,
    RiskRecord,
    InterventionRecord,
    OutcomeRecord,
    AuditLogEntry,
    CivilizationalHealthIndex,
    RiskSeverityIndex,
    InformationClarityIndex,
    TrustCohesionIndex,
    InterventionResultIndex,
    CISSReport,
    HealthDomain,
    RiskTier,
    InterventionType,
    GuardrailStatus,
)
from .data_loader import populate_ciss_registry
from .scoring_engine import CISSEngine
from .agents import build_agents, run_all_agents


class CISSSystem:
    """
    Civilizational Intelligence & Stewardship System — public facade.

    Use CISSSystem.load() to instantiate with default baseline data.
    Pass a pre-populated CISSRegistry for custom data.
    """

    def __init__(self, registry: CISSRegistry, engine: CISSEngine) -> None:
        self.registry = registry
        self.engine = engine

    @classmethod
    def load(cls) -> "CISSSystem":
        """Load with baseline data from the CISS data loader."""
        r = CISSRegistry()
        populate_ciss_registry(r)
        e = CISSEngine(r)
        return cls(r, e)

    # ── Full report ───────────────────────────────────────────────────────────

    def report(self) -> CISSReport:
        """Generate a complete, auditable CISSReport."""
        return self.engine.generate_report()

    # ── Individual metric accessors ───────────────────────────────────────────

    def chi(self) -> CivilizationalHealthIndex:
        return self.engine.compute_chi()

    def rsi(self) -> RiskSeverityIndex:
        return self.engine.compute_rsi()

    def ici(self) -> InformationClarityIndex:
        return self.engine.compute_ici()

    def tci(self) -> TrustCohesionIndex:
        return self.engine.compute_tci()

    def iri(self) -> InterventionResultIndex:
        return self.engine.compute_iri()

    # ── Agent access ──────────────────────────────────────────────────────────

    def agents(self) -> Dict[str, Any]:
        """Return a dict of instantiated agents keyed by name."""
        return build_agents(self.engine)

    def run_agents(self) -> List[Dict[str, Any]]:
        """Run all 7 agents in sequence and return their result dicts."""
        return run_all_agents(self.engine)

    # ── Registry convenience ──────────────────────────────────────────────────

    def domain_health(self, domain: HealthDomain) -> DomainHealthRecord:
        return self.registry.domain_records[domain.value]

    def risk(self, risk_id: str) -> RiskRecord:
        return self.registry.risk_records[risk_id]

    def audit_log(self) -> List[AuditLogEntry]:
        return self.registry.audit_log


__all__ = [
    # Facade
    "CISSSystem",
    # Engine
    "CISSEngine",
    # Registry
    "CISSRegistry",
    # Report
    "CISSReport",
    # Record types
    "DomainHealthRecord",
    "RiskRecord",
    "InterventionRecord",
    "OutcomeRecord",
    "AuditLogEntry",
    # Computed scores
    "CivilizationalHealthIndex",
    "RiskSeverityIndex",
    "InformationClarityIndex",
    "TrustCohesionIndex",
    "InterventionResultIndex",
    # Enums
    "HealthDomain",
    "RiskTier",
    "InterventionType",
    "GuardrailStatus",
]
