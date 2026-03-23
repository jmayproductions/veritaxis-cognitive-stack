"""
UPACCS — Universal Provenance, Audit & Chain-of-Custody System
Stack position 23 | final_output = "Verifiable Intelligence Dossier (VID)"

Algorithms: CCIS, PCS, RI, ELD, TAS, TrustScore
"""
from __future__ import annotations

import statistics
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional


# ── Enums ─────────────────────────────────────────────────────────────────────

class ArtifactType(Enum):
    RAW_SIGNAL          = "raw_signal"
    TRANSFORMED_SIGNAL  = "transformed_signal"
    CLAIM               = "claim"
    EVIDENCE_ARTIFACT   = "evidence_artifact"
    MODEL_OUTPUT        = "model_output"
    DECISION            = "decision"


class EdgeRelation(Enum):
    DERIVED_FROM       = "derived_from"
    TRANSFORMED_BY     = "transformed_by"
    VALIDATED_BY       = "validated_by"
    USED_IN            = "used_in"
    APPROVED_BY        = "approved_by"


class ProvenanceFailureArchetype(Enum):
    MISSING_ORIGIN          = "missing_origin"
    BROKEN_CHAIN            = "broken_chain"
    MUTABLE_SOURCE          = "mutable_source"
    UNDOCUMENTED_TRANSFORM  = "undocumented_transform"
    ACCESS_DRIFT            = "access_drift"


class CCISLevel(Enum):
    BROKEN   = "broken"     # 0–25
    WEAK     = "weak"       # 26–50
    MODERATE = "moderate"   # 51–74
    STRONG   = "strong"     # 75–89
    PRISTINE = "pristine"   # 90+


class PCSLevel(Enum):
    INCOMPLETE   = "incomplete"    # 0–25
    PARTIAL      = "partial"       # 26–50
    SUBSTANTIAL  = "substantial"   # 51–74
    COMPLETE     = "complete"      # 75–89
    VERIFIED     = "verified"      # 90+


class RILevel(Enum):
    NON_REPRODUCIBLE = "non_reproducible"  # 0–25
    LOW              = "low"               # 26–50
    MODERATE         = "moderate"          # 51–74
    HIGH             = "high"              # 75–89
    DETERMINISTIC    = "deterministic"     # 90+


class TASLevel(Enum):
    CLEAN            = "clean"            # 0–25
    LOW_ANOMALY      = "low_anomaly"      # 26–50
    MODERATE_ANOMALY = "moderate_anomaly" # 51–74
    HIGH_ANOMALY     = "high_anomaly"     # 75–89
    CRITICAL         = "critical"         # 90+


class TrustScoreLevel(Enum):
    UNTRUSTED = "untrusted"  # 0–25
    LOW       = "low"        # 26–50
    MODERATE  = "moderate"   # 51–74
    TRUSTED   = "trusted"    # 75–89
    VERIFIED  = "verified"   # 90+


# ── Level helpers ──────────────────────────────────────────────────────────────

def _ccis_level(v: float) -> CCISLevel:
    if v <= 25: return CCISLevel.BROKEN
    if v <= 50: return CCISLevel.WEAK
    if v <= 74: return CCISLevel.MODERATE
    if v <= 89: return CCISLevel.STRONG
    return CCISLevel.PRISTINE


def _pcs_level(v: float) -> PCSLevel:
    if v <= 25: return PCSLevel.INCOMPLETE
    if v <= 50: return PCSLevel.PARTIAL
    if v <= 74: return PCSLevel.SUBSTANTIAL
    if v <= 89: return PCSLevel.COMPLETE
    return PCSLevel.VERIFIED


def _ri_level(v: float) -> RILevel:
    if v <= 25: return RILevel.NON_REPRODUCIBLE
    if v <= 50: return RILevel.LOW
    if v <= 74: return RILevel.MODERATE
    if v <= 89: return RILevel.HIGH
    return RILevel.DETERMINISTIC


def _tas_level(v: float) -> TASLevel:
    if v <= 25: return TASLevel.CLEAN
    if v <= 50: return TASLevel.LOW_ANOMALY
    if v <= 74: return TASLevel.MODERATE_ANOMALY
    if v <= 89: return TASLevel.HIGH_ANOMALY
    return TASLevel.CRITICAL


def _trust_level(v: float) -> TrustScoreLevel:
    if v <= 25: return TrustScoreLevel.UNTRUSTED
    if v <= 50: return TrustScoreLevel.LOW
    if v <= 74: return TrustScoreLevel.MODERATE
    if v <= 89: return TrustScoreLevel.TRUSTED
    return TrustScoreLevel.VERIFIED


# ── Dataclasses ────────────────────────────────────────────────────────────────

@dataclass
class ArtifactRecord:
    artifact_id:       str
    name:              str
    artifact_type:     ArtifactType
    domain:            str
    node_count:        int
    failure_archetype: Optional[ProvenanceFailureArchetype] = None
    metadata:          Dict = field(default_factory=dict)


@dataclass
class CCISRecord:
    """Chain-of-Custody Integrity Score.
    CCIS = mean(hash_continuity, signature_validity,
                timestamp_consistency, access_audit_completeness)
    """
    artifact_id:              str
    hash_continuity:          float  # 0–100
    signature_validity:       float  # 0–100
    timestamp_consistency:    float  # 0–100
    access_audit_completeness: float  # 0–100
    ccis:       float     = field(init=False)
    ccis_level: CCISLevel = field(init=False)

    def __post_init__(self) -> None:
        self.ccis = statistics.mean([
            self.hash_continuity,
            self.signature_validity,
            self.timestamp_consistency,
            self.access_audit_completeness,
        ])
        self.ccis_level = _ccis_level(self.ccis)


@dataclass
class PCSRecord:
    """Provenance Coverage Score.
    PCS = (covered_nodes / required_nodes) * evidence_quality_weight * 100
    capped to [0, 100].
    """
    artifact_id:            str
    covered_nodes:          float
    required_nodes:         float
    evidence_quality_weight: float  # 0.0–1.0
    pcs:       float    = field(init=False)
    pcs_level: PCSLevel = field(init=False)

    def __post_init__(self) -> None:
        raw = (self.covered_nodes / self.required_nodes) * self.evidence_quality_weight * 100.0
        self.pcs = min(100.0, max(0.0, raw))
        self.pcs_level = _pcs_level(self.pcs)


@dataclass
class RIRecord:
    """Reproducibility Index.
    RI = mean(config_determinism, data_versioning,
              environment_parity, seed_control)
    """
    artifact_id:         str
    config_determinism:  float  # 0–100
    data_versioning:     float  # 0–100
    environment_parity:  float  # 0–100
    seed_control:        float  # 0–100
    ri:       float   = field(init=False)
    ri_level: RILevel = field(init=False)

    def __post_init__(self) -> None:
        self.ri = statistics.mean([
            self.config_determinism,
            self.data_versioning,
            self.environment_parity,
            self.seed_control,
        ])
        self.ri_level = _ri_level(self.ri)


@dataclass
class ELDRecord:
    """Evidence Lineage Depth.
    eld_depth = mean(path_lengths)
    eld_score = min(100, eld_depth * 10)  — normalised
    """
    artifact_id:  str
    path_lengths: List[float]
    eld_depth: float = field(init=False)
    eld_score: float = field(init=False)

    def __post_init__(self) -> None:
        self.eld_depth = statistics.mean(self.path_lengths) if self.path_lengths else 0.0
        self.eld_score = min(100.0, self.eld_depth * 10.0)


@dataclass
class TASRecord:
    """Temporal Anomaly Score.
    TAS = 0.35*hash_mismatch + 0.20*out_of_order_timestamps
        + 0.25*signature_gaps + 0.20*access_pattern_anomalies
    """
    artifact_id:              str
    hash_mismatch:            float  # 0–100
    out_of_order_timestamps:  float  # 0–100
    signature_gaps:           float  # 0–100
    access_pattern_anomalies: float  # 0–100
    tas:       float    = field(init=False)
    tas_level: TASLevel = field(init=False)

    _WEIGHTS: tuple = field(default=(0.35, 0.20, 0.25, 0.20), init=False, repr=False, compare=False)

    def __post_init__(self) -> None:
        w = (0.35, 0.20, 0.25, 0.20)
        self.tas = (
            self.hash_mismatch            * w[0]
            + self.out_of_order_timestamps * w[1]
            + self.signature_gaps          * w[2]
            + self.access_pattern_anomalies * w[3]
        )
        self.tas_level = _tas_level(self.tas)


@dataclass
class TrustScoreRecord:
    """Composite TrustScore.
    trust_score = max(0, (ccis + pcs + ri) / 3 - tas * 0.5)
    capped to [0, 100].
    """
    artifact_id:  str
    ccis:         float
    pcs:          float
    ri:           float
    tas:          float
    trust_score:  float           = field(init=False)
    trust_level:  TrustScoreLevel = field(init=False)

    def __post_init__(self) -> None:
        raw = (self.ccis + self.pcs + self.ri) / 3.0 - self.tas * 0.5
        self.trust_score = max(0.0, min(100.0, raw))
        self.trust_level = _trust_level(self.trust_score)


# ── Registry ───────────────────────────────────────────────────────────────────

@dataclass
class UPACCSRegistry:
    artifacts:     Dict[str, ArtifactRecord]    = field(default_factory=dict)
    ccis_records:  Dict[str, CCISRecord]        = field(default_factory=dict)
    pcs_records:   Dict[str, PCSRecord]         = field(default_factory=dict)
    ri_records:    Dict[str, RIRecord]          = field(default_factory=dict)
    eld_records:   Dict[str, ELDRecord]         = field(default_factory=dict)
    tas_records:   Dict[str, TASRecord]         = field(default_factory=dict)
    trust_records: Dict[str, TrustScoreRecord]  = field(default_factory=dict)

    def add(
        self,
        artifact: ArtifactRecord,
        ccis:     CCISRecord,
        pcs:      PCSRecord,
        ri:       RIRecord,
        eld:      ELDRecord,
        tas:      TASRecord,
    ) -> TrustScoreRecord:
        aid = artifact.artifact_id
        self.artifacts[aid]    = artifact
        self.ccis_records[aid] = ccis
        self.pcs_records[aid]  = pcs
        self.ri_records[aid]   = ri
        self.eld_records[aid]  = eld
        self.tas_records[aid]  = tas
        trust = TrustScoreRecord(
            artifact_id=aid,
            ccis=ccis.ccis,
            pcs=pcs.pcs,
            ri=ri.ri,
            tas=tas.tas,
        )
        self.trust_records[aid] = trust
        return trust

    def __len__(self) -> int:
        return len(self.artifacts)
