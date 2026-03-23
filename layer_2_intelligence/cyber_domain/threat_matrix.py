"""
CPS/SCADA/ICS Threat Matrix
============================
Scores an entity's critical infrastructure attack surface across
10 attack vector categories.

Source: cyberwar.md — Ukraine 2015 grid attack, Triton/TRISIS (Schneider
Electric Triconex PLCs), ICS-CERT advisories, CISA KEV catalog.

Scores are 0-10 (0=no exposure, 10=critical vulnerability).
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Dict, List, Optional


# ── Attack vector taxonomy (from cyberwar.md) ─────────────────────────────────

ATTACK_VECTORS = [
    "internet_facing_scada",       # Direct internet exposure of OT systems
    "legacy_serial_protocols",     # Modbus, DNP3, IEC 60870-5-101 unencrypted
    "it_ot_convergence",           # Flat network between IT and OT
    "supply_chain",                # Compromised firmware/updates (SolarWinds model)
    "remote_access",               # VPN/RDP into OT environment
    "credential_theft",            # Phishing targeting operators
    "insider_threat",              # Disgruntled staff / state-placed personnel
    "physical_access",             # Unguarded substation / plant access
    "satellite_comms",             # Viasat-style satellite link attacks
    "safety_system_tampering",     # Targeting SIS (Triton/TRISIS pattern)
]

# Known incident reference weights — each incident raised awareness of these vectors
INCIDENT_VECTOR_MAP = {
    "ukraine_2015": {  # Sandworm / BlackEnergy — first confirmed grid attack
        "internet_facing_scada": 0.9,
        "legacy_serial_protocols": 0.8,
        "it_ot_convergence": 0.9,
        "remote_access": 0.85,
        "credential_theft": 0.7,
    },
    "ukraine_2016": {  # Industroyer/Crashoverride
        "internet_facing_scada": 0.85,
        "it_ot_convergence": 0.9,
        "legacy_serial_protocols": 0.9,
    },
    "triton_2017": {  # XENOTIME / MAGNALLIUM — Saudi Aramco safety system
        "safety_system_tampering": 1.0,
        "supply_chain": 0.7,
        "insider_threat": 0.6,
    },
    "colonial_pipeline_2021": {  # DarkSide ransomware
        "credential_theft": 0.95,
        "remote_access": 0.9,
        "it_ot_convergence": 0.8,
    },
    "oldsmar_water_2021": {  # Florida water treatment — HMI via TeamViewer
        "remote_access": 0.95,
        "internet_facing_scada": 0.9,
        "credential_theft": 0.7,
    },
}

# Sector → which vectors are most relevant
SECTOR_VECTOR_WEIGHTS: Dict[str, Dict[str, float]] = {
    "power_grid":        {"internet_facing_scada": 1.0, "legacy_serial_protocols": 0.9, "it_ot_convergence": 0.9, "safety_system_tampering": 0.7},
    "water_treatment":   {"remote_access": 1.0, "internet_facing_scada": 0.9, "credential_theft": 0.8},
    "oil_gas":           {"safety_system_tampering": 1.0, "supply_chain": 0.8, "insider_threat": 0.7},
    "financial_rail":    {"credential_theft": 1.0, "supply_chain": 0.9, "it_ot_convergence": 0.7},
    "transportation":    {"satellite_comms": 0.9, "legacy_serial_protocols": 0.8, "remote_access": 0.7},
    "nuclear":           {"insider_threat": 1.0, "physical_access": 1.0, "safety_system_tampering": 0.9},
    "telecommunications":{"supply_chain": 1.0, "satellite_comms": 0.9, "credential_theft": 0.8},
    "healthcare":        {"credential_theft": 0.9, "remote_access": 0.85, "supply_chain": 0.7},
}


@dataclass
class InfrastructureProfile:
    """
    Entity's critical infrastructure exposure profile.
    All fields are 0.0–1.0 (0=none, 1=fully exposed).
    """
    entity_name: str = ""
    nation: str = ""
    sectors: List[str] = field(default_factory=list)

    # Raw exposure signals (0-1)
    internet_facing_scada: float = 0.0
    legacy_serial_protocols: float = 0.0
    it_ot_convergence: float = 0.0
    supply_chain: float = 0.0
    remote_access: float = 0.0
    credential_theft: float = 0.0
    insider_threat: float = 0.0
    physical_access: float = 0.0
    satellite_comms: float = 0.0
    safety_system_tampering: float = 0.0

    # Meta
    patch_cadence_months: float = 12.0   # avg months between OT patches
    incident_history: List[str] = field(default_factory=list)  # past incident types
    nation_state_targeting: float = 0.0  # 0-1: is this entity a known APT target?
    air_gap_present: bool = False

    def vector_dict(self) -> Dict[str, float]:
        return {v: getattr(self, v, 0.0) for v in ATTACK_VECTORS}


@dataclass
class ThreatScore:
    """Output of ThreatMatrix.score()."""
    entity_name: str = ""
    overall: float = 0.0          # 0-10 composite
    vector_scores: Dict[str, float] = field(default_factory=dict)  # per-vector 0-10
    sector_risk: Dict[str, float] = field(default_factory=dict)    # per-sector 0-10
    top_vectors: List[str] = field(default_factory=list)           # sorted by score
    incident_amplification: float = 1.0  # multiplier from known incident history
    recommendations: List[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "entity": self.entity_name,
            "overall_threat_score": round(self.overall, 2),
            "vector_scores": {k: round(v, 2) for k, v in self.vector_scores.items()},
            "sector_risk": {k: round(v, 2) for k, v in self.sector_risk.items()},
            "top_vectors": self.top_vectors[:3],
            "incident_amplification": round(self.incident_amplification, 2),
            "recommendations": self.recommendations,
        }


class ThreatMatrix:
    """
    Scores a nation/entity's CPS/SCADA/ICS attack surface.

    Implements the cyberwar.md threat matrix:
    - 10 attack vector categories
    - Sector-specific weighting
    - Historical incident amplification
    - Air-gap and patch-cadence modifiers
    """

    def score(self, profile: InfrastructureProfile) -> ThreatScore:
        """Full threat matrix scoring for an infrastructure profile."""
        vec_dict = profile.vector_dict()

        # 1. Per-vector raw scores (0-10)
        vector_scores: Dict[str, float] = {}
        for vec, exposure in vec_dict.items():
            base = exposure * 10.0
            # Patch cadence penalty: >12 months doubles the risk on that vector
            patch_multiplier = min(2.0, profile.patch_cadence_months / 12.0)
            # Air gap reduces internet-facing and remote-access vectors by 80%
            if profile.air_gap_present and vec in (
                "internet_facing_scada", "remote_access", "it_ot_convergence"
            ):
                base *= 0.2
            vector_scores[vec] = min(10.0, round(base * patch_multiplier, 2))

        # 2. Incident history amplification
        incident_amp = self._incident_amplification(
            profile.incident_history, vector_scores
        )

        # 3. Nation-state targeting multiplier
        apt_multiplier = 1.0 + (profile.nation_state_targeting * 0.5)

        # 4. Apply amplifications
        vector_scores = {
            k: min(10.0, round(v * incident_amp * apt_multiplier, 2))
            for k, v in vector_scores.items()
        }

        # 5. Sector risk (average of sector-relevant vectors)
        sector_risk = self._sector_risk(profile.sectors, vector_scores)

        # 6. Overall score: weighted mean across all vectors
        overall = self._overall(vector_scores, profile.sectors)

        # 7. Top vectors and recommendations
        top_vectors = sorted(vector_scores, key=vector_scores.get, reverse=True)
        recommendations = self._recommendations(vector_scores, profile)

        return ThreatScore(
            entity_name=profile.entity_name,
            overall=round(overall, 2),
            vector_scores=vector_scores,
            sector_risk=sector_risk,
            top_vectors=top_vectors,
            incident_amplification=round(incident_amp, 3),
            recommendations=recommendations,
        )

    def _incident_amplification(
        self, incidents: List[str], vector_scores: Dict[str, float]
    ) -> float:
        """
        Known past incidents amplify the relevant attack vectors.
        Returns a multiplier > 1.0 if incidents occurred.
        """
        if not incidents:
            return 1.0
        max_amp = 1.0
        for incident in incidents:
            ref = INCIDENT_VECTOR_MAP.get(incident, {})
            for vec, weight in ref.items():
                if vec in vector_scores and vector_scores[vec] > 0:
                    max_amp = max(max_amp, 1.0 + weight * 0.3)
        return min(max_amp, 1.5)

    def _sector_risk(
        self, sectors: List[str], vector_scores: Dict[str, float]
    ) -> Dict[str, float]:
        risk = {}
        for sector in sectors:
            weights = SECTOR_VECTOR_WEIGHTS.get(sector, {})
            if not weights:
                continue
            weighted_sum = sum(
                vector_scores.get(v, 0.0) * w
                for v, w in weights.items()
            )
            total_weight = sum(weights.values())
            risk[sector] = round(weighted_sum / total_weight, 2) if total_weight else 0.0
        return risk

    def _overall(self, vector_scores: Dict[str, float], sectors: List[str]) -> float:
        """
        Weighted composite: sector-relevant vectors get 2x weight.
        """
        sector_vecs: set = set()
        for s in sectors:
            sector_vecs.update(SECTOR_VECTOR_WEIGHTS.get(s, {}).keys())

        total_weight = 0.0
        weighted_sum = 0.0
        for vec, score in vector_scores.items():
            w = 2.0 if vec in sector_vecs else 1.0
            weighted_sum += score * w
            total_weight += w * 10.0  # normalize to 0-10 range

        return (weighted_sum / total_weight * 10.0) if total_weight else 0.0

    def _recommendations(
        self, vector_scores: Dict[str, float], profile: InfrastructureProfile
    ) -> List[str]:
        recs = []
        if vector_scores.get("internet_facing_scada", 0) > 5:
            recs.append("Isolate SCADA systems from public internet — implement DMZ architecture")
        if vector_scores.get("legacy_serial_protocols", 0) > 5:
            recs.append("Deploy protocol-aware firewalls (Modbus/DNP3 deep packet inspection)")
        if vector_scores.get("it_ot_convergence", 0) > 5:
            recs.append("Implement network segmentation — enforce OT/IT air gap or unidirectional gateways")
        if vector_scores.get("credential_theft", 0) > 5:
            recs.append("Enforce MFA on all OT remote access; rotate default credentials")
        if vector_scores.get("safety_system_tampering", 0) > 4:
            recs.append("Audit Safety Instrumented Systems — verify firmware integrity (Triton pattern)")
        if vector_scores.get("supply_chain", 0) > 5:
            recs.append("Implement SBOM (Software Bill of Materials) for all OT firmware and updates")
        if profile.patch_cadence_months > 18:
            recs.append(f"OT patch cadence {profile.patch_cadence_months:.0f} months is critical — establish quarterly OT patching windows")
        if not profile.air_gap_present and vector_scores.get("remote_access", 0) > 6:
            recs.append("Implement privileged access workstation (PAW) for all remote OT sessions")
        return recs or ["No critical recommendations — maintain current posture"]


# ── RedTeamScoreEngine — cyberwar.md ──────────────────────────────────────────

@dataclass
class RedTeamResult:
    attack_score: float             # 0-100
    success_factor: float
    dwell_time_factor: float
    detection_factor: float
    target_value_factor: float
    risk_tier: str                  # "Critical" | "High" | "Medium" | "Low"
    emergency_pipeline: List[str]   # 7-step response plan


class RedTeamScoreEngine:
    """
    cyberwar.md — Red Team scoring model.

    attack_score: composite attacker success estimate (0-100)
    emergency_response_pipeline: 7-step incident response sequence
    """

    RISK_TIERS = [
        (80.0, "Critical"),
        (60.0, "High"),
        (35.0, "Medium"),
        (0.0,  "Low"),
    ]

    EMERGENCY_PIPELINE = [
        "1. ISOLATE  — Segment affected OT segment from enterprise network (emergency VLAN)",
        "2. CONTAIN  — Disable remote access channels; revoke compromised credentials",
        "3. ASSESS   — Triage safety systems (SIS) — verify no Triton-pattern SIS modification",
        "4. EVIDENCE — Preserve volatile memory images; clone affected PLCs before remediation",
        "5. NOTIFY   — Alert CISA / sector ISAC; trigger regulatory disclosure timers",
        "6. REMEDIATE— Restore from verified clean backups; reimage compromised endpoints",
        "7. HARDEN   — Implement gap recommendations; conduct red-team validation before resuming ops",
    ]

    def attack_score(
        self,
        success: float,          # 0-1  attacker objective achieved
        dwell_time: float,       # days attacker remained undetected
        detection: float,        # 0-1  defender detection confidence (1=certain detection)
        target_value: float,     # 0-10 criticality of compromised asset
    ) -> RedTeamResult:
        """
        Score formula (0-100):
          base     = success * 40
          dwell    = log10(max(1, dwell_time)) / log10(365) * 20   (20 pts at 1 yr dwell)
          evasion  = (1 - detection) * 20
          asset    = (target_value / 10) * 20
          total    = base + dwell + evasion + asset
        """
        import math
        base     = float(success) * 40.0
        dwell_f  = (math.log10(max(1.0, float(dwell_time))) / math.log10(365.0)) * 20.0
        evasion  = (1.0 - max(0.0, min(1.0, float(detection)))) * 20.0
        asset_f  = (max(0.0, min(10.0, float(target_value))) / 10.0) * 20.0
        total    = min(100.0, base + dwell_f + evasion + asset_f)

        tier = "Low"
        for threshold, label in self.RISK_TIERS:
            if total >= threshold:
                tier = label
                break

        return RedTeamResult(
            attack_score=round(total, 2),
            success_factor=round(base, 2),
            dwell_time_factor=round(dwell_f, 2),
            detection_factor=round(evasion, 2),
            target_value_factor=round(asset_f, 2),
            risk_tier=tier,
            emergency_pipeline=self.emergency_response_pipeline(),
        )

    def emergency_response_pipeline(self) -> List[str]:
        """Return the 7-step emergency cyber response pipeline."""
        return list(self.EMERGENCY_PIPELINE)
