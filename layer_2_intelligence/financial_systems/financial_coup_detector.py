"""
FIBAS / VIAS / SSIAS — Financial Influence Backdoor Analysis System
====================================================================
Detects anomalous financial flows between institutional investors
(BlackRock, Vanguard, State Street) and government contracts/policy.

Three sub-systems:
  FIBAS  — Financial Influence Backdoor Analysis System (core)
  VIAS   — Vanguard Influence Analysis Subsystem
  SSIAS  — State Street Influence Analysis Subsystem

Detection approach:
  - Isolation Forest ML anomaly detection on contract flow vectors
  - Rule-based threshold triggers (Z-score, delta, ratio)
  - Cross-correlation: investment position ↔ contract award timing
  - ESA modifier generation for downstream ethical scoring
  - ZNIE NPRS boost on confirmed anomalies

Spec source: polalgo.md (FIBAS/VIAS/SSIAS sections)
"""
from __future__ import annotations

import math
import statistics
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional, Tuple


# ── Enums ──────────────────────────────────────────────────────────────────

class Institution(str, Enum):
    BLACKROCK  = "blackrock"
    VANGUARD   = "vanguard"
    STATE_STREET = "state_street"


class AnomalyType(str, Enum):
    CONTRACT_SPIKE    = "contract_spike"        # Unusual award size
    TIMING_CLUSTER    = "timing_cluster"        # Awards cluster near position change
    REVOLVING_DOOR    = "revolving_door"        # Executive moves institution ↔ gov
    POLICY_ALIGNMENT  = "policy_alignment"      # Regulation favors portfolio
    DARK_POOL_SIGNAL  = "dark_pool_signal"      # Off-exchange volume anomaly
    LOBBYING_ROI      = "lobbying_roi"          # Lobbying $ → contract $ ratio spike
    BOARD_CAPTURE     = "board_capture"         # Gov board seats held by institution


class AnomalyRisk(str, Enum):
    CRITICAL = "CRITICAL"   # Score ≥ 0.80
    HIGH     = "HIGH"       # Score ≥ 0.60
    ELEVATED = "ELEVATED"   # Score ≥ 0.40
    MODERATE = "MODERATE"   # Score ≥ 0.20
    LOW      = "LOW"


# ── Data structures ─────────────────────────────────────────────────────────

@dataclass
class ContractRecord:
    """Single government contract award."""
    contract_id: str
    agency: str
    award_date: str           # ISO-8601
    award_value_usd: float
    vendor: str
    institution: Institution
    days_since_position_change: Optional[int] = None   # None = unknown
    lobbying_spend_prior_90d: float = 0.0
    revolving_door_flag: bool = False


@dataclass
class PositionRecord:
    """Institutional investor position in a sector/company."""
    ticker: str
    sector: str
    position_value_usd: float
    change_date: str
    change_pct: float          # +/- percentage change


@dataclass
class AnomalyFlag:
    anomaly_type: AnomalyType
    score: float               # 0.0–1.0
    evidence: List[str]
    esa_modifier: Optional[str] = None
    znie_nprs_boost: float = 0.0


@dataclass
class FIBASResult:
    institution: Institution
    composite_risk: float       # 0.0–1.0
    risk_tier: AnomalyRisk
    anomalies: List[AnomalyFlag]
    contract_records_analyzed: int
    position_records_analyzed: int
    esa_modifiers: List[str]
    znie_nprs_contribution: float   # Summed boost for ZNIE
    summary: str
    raw_scores: Dict[str, float] = field(default_factory=dict)


# ── Isolation Forest (pure-Python approximation) ────────────────────────────

class _IsolationTree:
    """Single isolation tree — random recursive partition."""
    def __init__(self, data: List[List[float]], max_depth: int = 8, rng_seed: int = 0):
        import random
        self._rng = random.Random(rng_seed)
        self._root = self._build(data, 0, max_depth)

    def _build(self, data, depth, max_depth):
        if depth >= max_depth or len(data) <= 1:
            return {"size": len(data), "leaf": True}
        n_features = len(data[0])
        feat = self._rng.randint(0, n_features - 1)
        vals = [row[feat] for row in data]
        lo, hi = min(vals), max(vals)
        if lo == hi:
            return {"size": len(data), "leaf": True}
        split = self._rng.uniform(lo, hi)
        left  = [r for r in data if r[feat] < split]
        right = [r for r in data if r[feat] >= split]
        return {
            "feat": feat, "split": split,
            "left": self._build(left, depth + 1, max_depth),
            "right": self._build(right, depth + 1, max_depth),
        }

    def path_length(self, point: List[float]) -> float:
        return self._traverse(self._root, point, 0)

    def _traverse(self, node, point, depth) -> float:
        if node.get("leaf"):
            return depth + self._c(node["size"])
        if point[node["feat"]] < node["split"]:
            return self._traverse(node["left"], point, depth + 1)
        return self._traverse(node["right"], point, depth + 1)

    @staticmethod
    def _c(n: int) -> float:
        if n <= 1:
            return 0.0
        return 2.0 * (math.log(n - 1) + 0.5772156649) - 2.0 * (n - 1) / n


class IsolationForest:
    """100-tree isolation forest; returns anomaly scores in [0,1]."""
    N_TREES = 100

    def __init__(self, data: List[List[float]]):
        self._n = len(data)
        self._c = _IsolationTree._c(self._n)
        self._trees = [
            _IsolationTree(data, max_depth=8, rng_seed=i)
            for i in range(self.N_TREES)
        ]

    def score(self, point: List[float]) -> float:
        """Anomaly score: 1.0 = definitely anomalous, 0.0 = normal."""
        avg_path = statistics.mean(t.path_length(point) for t in self._trees)
        if self._c == 0:
            return 0.0
        return 2.0 ** (-avg_path / self._c)


# ── Core FIBAS Analyzer ─────────────────────────────────────────────────────

class FIBASAnalyzer:
    """
    Financial Influence Backdoor Analysis System.

    Usage::
        analyzer = FIBASAnalyzer()
        contracts = [ContractRecord(...), ...]
        positions = [PositionRecord(...), ...]
        result = analyzer.analyze(Institution.BLACKROCK, contracts, positions)
    """

    # Thresholds
    CONTRACT_SPIKE_ZSCORE     = 2.5    # Z-score to flag contract spike
    TIMING_WINDOW_DAYS        = 90     # Days: position change → contract award
    LOBBYING_ROI_THRESHOLD    = 50.0   # $ returned per $ lobbied
    BOARD_SEAT_FLAG_COUNT     = 2      # Number of seats to flag board capture
    DARK_POOL_VOLUME_RATIO    = 0.40   # Off-exchange fraction to flag

    def analyze(
        self,
        institution: Institution,
        contracts: List[ContractRecord],
        positions: List[PositionRecord],
        revolving_door_count: int = 0,
        board_seats_held: int = 0,
        dark_pool_fraction: float = 0.0,
    ) -> FIBASResult:
        anomalies: List[AnomalyFlag] = []
        raw: Dict[str, float] = {}

        # ── 1. Contract Spike Detection (Isolation Forest) ──
        if contracts:
            vectors = self._contract_vectors(contracts)
            if len(vectors) >= 5:
                forest = IsolationForest(vectors)
                spike_scores = [forest.score(v) for v in vectors]
                max_spike = max(spike_scores)
            else:
                max_spike = self._zscore_spike(contracts)
            raw["contract_spike"] = max_spike
            if max_spike >= 0.65:
                anomalies.append(AnomalyFlag(
                    anomaly_type=AnomalyType.CONTRACT_SPIKE,
                    score=max_spike,
                    evidence=[
                        f"Isolation Forest anomaly score: {max_spike:.3f}",
                        f"Analyzed {len(contracts)} contract records",
                    ],
                    esa_modifier="financial_manipulation",
                    znie_nprs_boost=max_spike * 12.0,
                ))

        # ── 2. Timing Cluster Detection ──
        timing_score = self._timing_cluster_score(contracts)
        raw["timing_cluster"] = timing_score
        if timing_score >= 0.50:
            anomalies.append(AnomalyFlag(
                anomaly_type=AnomalyType.TIMING_CLUSTER,
                score=timing_score,
                evidence=[
                    f"Contract awards cluster within {self.TIMING_WINDOW_DAYS}d of position changes",
                    f"Timing score: {timing_score:.3f}",
                ],
                esa_modifier="conflict_of_interest",
                znie_nprs_boost=timing_score * 10.0,
            ))

        # ── 3. Revolving Door ──
        revolving_score = min(1.0, revolving_door_count / 5.0)
        raw["revolving_door"] = revolving_score
        if revolving_door_count >= 1:
            anomalies.append(AnomalyFlag(
                anomaly_type=AnomalyType.REVOLVING_DOOR,
                score=revolving_score,
                evidence=[f"{revolving_door_count} executive(s) moved institution↔government"],
                esa_modifier="revolving_door",
                znie_nprs_boost=revolving_score * 8.0,
            ))

        # ── 4. Lobbying ROI ──
        lobbying_roi_score = self._lobbying_roi_score(contracts)
        raw["lobbying_roi"] = lobbying_roi_score
        if lobbying_roi_score >= 0.50:
            anomalies.append(AnomalyFlag(
                anomaly_type=AnomalyType.LOBBYING_ROI,
                score=lobbying_roi_score,
                evidence=[f"Lobbying ROI exceeds {self.LOBBYING_ROI_THRESHOLD}× threshold"],
                esa_modifier="quid_pro_quo",
                znie_nprs_boost=lobbying_roi_score * 9.0,
            ))

        # ── 5. Policy Alignment ──
        policy_score = self._policy_alignment_score(positions)
        raw["policy_alignment"] = policy_score
        if policy_score >= 0.45:
            anomalies.append(AnomalyFlag(
                anomaly_type=AnomalyType.POLICY_ALIGNMENT,
                score=policy_score,
                evidence=[f"Portfolio positioning correlates with favorable regulation"],
                esa_modifier="regulatory_capture",
                znie_nprs_boost=policy_score * 7.0,
            ))

        # ── 6. Dark Pool Signal ──
        raw["dark_pool"] = dark_pool_fraction
        if dark_pool_fraction >= self.DARK_POOL_VOLUME_RATIO:
            score = min(1.0, dark_pool_fraction / 0.60)
            anomalies.append(AnomalyFlag(
                anomaly_type=AnomalyType.DARK_POOL_SIGNAL,
                score=score,
                evidence=[f"Off-exchange volume fraction: {dark_pool_fraction:.1%}"],
                esa_modifier="transparency_violation",
                znie_nprs_boost=score * 6.0,
            ))

        # ── 7. Board Capture ──
        board_score = min(1.0, board_seats_held / 5.0)
        raw["board_capture"] = board_score
        if board_seats_held >= self.BOARD_SEAT_FLAG_COUNT:
            anomalies.append(AnomalyFlag(
                anomaly_type=AnomalyType.BOARD_CAPTURE,
                score=board_score,
                evidence=[f"{board_seats_held} government board seats held by institution"],
                esa_modifier="regulatory_capture",
                znie_nprs_boost=board_score * 8.0,
            ))

        # ── Composite Risk ──
        weights = {
            "contract_spike":  0.25,
            "timing_cluster":  0.20,
            "revolving_door":  0.20,
            "lobbying_roi":    0.15,
            "policy_alignment": 0.10,
            "dark_pool":       0.05,
            "board_capture":   0.05,
        }
        composite = sum(raw.get(k, 0.0) * w for k, w in weights.items())
        composite = min(1.0, composite)

        risk_tier = (
            AnomalyRisk.CRITICAL  if composite >= 0.80 else
            AnomalyRisk.HIGH      if composite >= 0.60 else
            AnomalyRisk.ELEVATED  if composite >= 0.40 else
            AnomalyRisk.MODERATE  if composite >= 0.20 else
            AnomalyRisk.LOW
        )

        esa_modifiers = list({a.esa_modifier for a in anomalies if a.esa_modifier})
        znie_boost = min(25.0, sum(a.znie_nprs_boost for a in anomalies))

        return FIBASResult(
            institution=institution,
            composite_risk=composite,
            risk_tier=risk_tier,
            anomalies=anomalies,
            contract_records_analyzed=len(contracts),
            position_records_analyzed=len(positions),
            esa_modifiers=esa_modifiers,
            znie_nprs_contribution=znie_boost,
            summary=(
                f"{institution.value.upper()} FIBAS analysis: {risk_tier.value} risk "
                f"(composite={composite:.3f}), {len(anomalies)} anomaly flags detected."
            ),
            raw_scores=raw,
        )

    # ── Internal helpers ──

    def _contract_vectors(self, contracts: List[ContractRecord]) -> List[List[float]]:
        """Convert contracts to feature vectors: [value, lobbying_spend, timing_days]."""
        return [
            [
                c.award_value_usd,
                c.lobbying_spend_prior_90d,
                float(c.days_since_position_change or 999),
            ]
            for c in contracts
        ]

    def _zscore_spike(self, contracts: List[ContractRecord]) -> float:
        vals = [c.award_value_usd for c in contracts]
        if len(vals) < 2:
            return 0.0
        mu, sigma = statistics.mean(vals), statistics.stdev(vals)
        if sigma == 0:
            return 0.0
        z_max = max(abs(v - mu) / sigma for v in vals)
        return min(1.0, z_max / self.CONTRACT_SPIKE_ZSCORE)

    def _timing_cluster_score(self, contracts: List[ContractRecord]) -> float:
        windowed = [
            c for c in contracts
            if c.days_since_position_change is not None
            and c.days_since_position_change <= self.TIMING_WINDOW_DAYS
        ]
        if not contracts:
            return 0.0
        return min(1.0, len(windowed) / max(len(contracts), 1))

    def _lobbying_roi_score(self, contracts: List[ContractRecord]) -> float:
        total_lobbying = sum(c.lobbying_spend_prior_90d for c in contracts)
        total_awards   = sum(c.award_value_usd for c in contracts)
        if total_lobbying <= 0:
            return 0.0
        roi = total_awards / total_lobbying
        return min(1.0, roi / (self.LOBBYING_ROI_THRESHOLD * 100.0))

    def _policy_alignment_score(self, positions: List[PositionRecord]) -> float:
        if not positions:
            return 0.0
        # Heuristic: large position increases in regulated sectors
        boosted = [p for p in positions if p.change_pct > 5.0]
        return min(1.0, len(boosted) / max(len(positions), 1) * 1.5)


# ── VIAS and SSIAS — thin wrappers with institution-specific defaults ────────

class VIASAnalyzer(FIBASAnalyzer):
    """Vanguard Influence Analysis Subsystem — index fund concentration focus."""

    # Vanguard holds massive index positions; lower thresholds reflect passive scale
    CONTRACT_SPIKE_ZSCORE = 2.0
    BOARD_SEAT_FLAG_COUNT = 1   # Any board seat is notable for "passive" manager

    def analyze(
        self,
        contracts: List[ContractRecord],
        positions: List[PositionRecord],
        **kwargs,
    ) -> FIBASResult:
        return super().analyze(Institution.VANGUARD, contracts, positions, **kwargs)


class SSIASAnalyzer(FIBASAnalyzer):
    """State Street Influence Analysis Subsystem — activist voting / ESG angle."""

    LOBBYING_ROI_THRESHOLD = 30.0   # Lower threshold — ESG lobbying ROI acts faster

    def analyze(
        self,
        contracts: List[ContractRecord],
        positions: List[PositionRecord],
        **kwargs,
    ) -> FIBASResult:
        return super().analyze(Institution.STATE_STREET, contracts, positions, **kwargs)


# ── Unified facade ──────────────────────────────────────────────────────────

class FinancialCoupDetector:
    """
    Run FIBAS, VIAS, and SSIAS in one call and aggregate results.

    Usage::
        detector = FinancialCoupDetector()
        result = detector.analyze_all(
            blackrock_contracts=[...],
            vanguard_contracts=[...],
            ss_contracts=[...],
            positions_by_institution={...},
        )
    """

    def __init__(self):
        self._fibas = FIBASAnalyzer()
        self._vias  = VIASAnalyzer()
        self._ssias = SSIASAnalyzer()

    def analyze_all(
        self,
        blackrock_contracts: List[ContractRecord] = None,
        vanguard_contracts:  List[ContractRecord] = None,
        ss_contracts:        List[ContractRecord] = None,
        positions_by_institution: Dict[Institution, List[PositionRecord]] = None,
        **kwargs,
    ) -> Dict[Institution, FIBASResult]:
        positions = positions_by_institution or {}
        results: Dict[Institution, FIBASResult] = {}

        if blackrock_contracts:
            results[Institution.BLACKROCK] = self._fibas.analyze(
                Institution.BLACKROCK,
                blackrock_contracts,
                positions.get(Institution.BLACKROCK, []),
                **kwargs,
            )
        if vanguard_contracts:
            results[Institution.VANGUARD] = self._vias.analyze(
                vanguard_contracts,
                positions.get(Institution.VANGUARD, []),
                **kwargs,
            )
        if ss_contracts:
            results[Institution.STATE_STREET] = self._ssias.analyze(
                ss_contracts,
                positions.get(Institution.STATE_STREET, []),
                **kwargs,
            )
        return results

    def aggregate_znie_contribution(
        self, results: Dict[Institution, FIBASResult]
    ) -> float:
        """Sum all ZNIE NPRS contributions, cap at 25 pts."""
        return min(25.0, sum(r.znie_nprs_contribution for r in results.values()))

    def aggregate_esa_modifiers(
        self, results: Dict[Institution, FIBASResult]
    ) -> List[str]:
        """Deduplicated ESA modifier list from all institutions."""
        seen = set()
        out = []
        for r in results.values():
            for m in r.esa_modifiers:
                if m not in seen:
                    seen.add(m)
                    out.append(m)
        return out
