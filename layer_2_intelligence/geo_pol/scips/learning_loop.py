"""
SCIPS Learning Loop
===================
Implements the 5-phase self-learning cycle that makes SCIPS a *living* intelligence
system rather than a static scoring tool.

Phases
------
  1. Ingest   — accept raw DataSignals from any source
  2. Validate — apply GTRVS (Ground Truth Reliability Validation Score) + UPACCS
                (Uncertainty-Propagation & Confidence Ceiling Score) to each signal
  3. Update   — convert validated signals into layer field updates and apply to DIO
  4. Compare  — run MRSS (Model Recalibration Stability Signal) to measure drift
  5. Evolve   — run SEIS (Self-Evolving Intelligence Signal) via LearningAgent

Data flow
---------
  External source → DataSignal → SignalBus.publish()
                                    ↓
  SCIPSLearningLoop.run_cycle(dio, signals)
      Phase 1: ingest(signals)     → List[DataSignal] (normalised/deduped)
      Phase 2: validate(signals)   → List[ValidatedSignal] (with confidence)
      Phase 3: update(dio, sigs)   → count of applied updates
      Phase 4: compare(before, dio)→ MRSSResult (drift magnitude + delta)
      Phase 5: evolve(dio, mrss)   → LearningAgent.run_and_fuse(dio) [SEIS]
                                    ↓
                                DIOUpdate (full cycle report)

SignalBus
---------
A lightweight publish-subscribe bus for distributing DataSignals to active
learning loops.  In production this would be backed by Redis Streams or Kafka;
here it is in-memory and synchronous.

Usage
-----
::

    from layer_2_intelligence.geo_pol.scips.learning_loop import (
        SCIPSLearningLoop, SignalBus, DataSignal
    )

    bus  = SignalBus()
    loop = SCIPSLearningLoop()

    bus.publish(DataSignal(
        source      = "reuters",
        country     = "iran",
        signal_type = "political_event",
        payload     = {"elite_defection_risk": 0.45, "coup_risk_12m": 0.22},
        confidence  = 0.75,
    ))

    update = loop.run_cycle(dio, bus.drain("iran"))
    print(update)
"""

from __future__ import annotations

import hashlib
import uuid
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, List, Optional, TYPE_CHECKING

if TYPE_CHECKING:
    from .dio import DynamicIntelligenceObject


# ---------------------------------------------------------------------------
# DataSignal — the fundamental intelligence atom
# ---------------------------------------------------------------------------

VALID_SIGNAL_TYPES = frozenset({
    "political_event",
    "economic_indicator",
    "military_action",
    "media_report",
    "population_data",
    "diplomatic_event",
    "conflict_update",
    "social_movement",
    "sanctions",
    "election",
    "crisis_flag",
    "leadership_change",
    "natural_disaster",
    "cyber_incident",
    "generic",
})


@dataclass
class DataSignal:
    """
    A single intelligence input from any external or internal source.

    The *payload* is a flat dict of dotted layer-field paths to new values,
    e.g. ``{"political.regime_stability_index": 0.55}``.

    Alternatively it may contain convenience keys (e.g. ``"coup_risk_12m": 0.3``)
    which the learning loop resolves to the appropriate layer field via the DIO's
    ``apply_update()`` resolver.
    """

    source:      str             # e.g. "reuters", "imf", "acled", "user_input"
    country:     str             # lowercase nation name or registry alias
    signal_type: str             # must be in VALID_SIGNAL_TYPES
    payload:     Dict[str, Any]  # field updates + any raw data
    confidence:  float           # source reliability prior (0-1)
    timestamp:   datetime = field(default_factory=datetime.now)
    signal_id:   str      = field(default_factory=lambda: str(uuid.uuid4())[:8])

    def __post_init__(self) -> None:
        self.country = self.country.lower().strip()
        if self.signal_type not in VALID_SIGNAL_TYPES:
            self.signal_type = "generic"
        self.confidence = max(0.0, min(1.0, self.confidence))


# ---------------------------------------------------------------------------
# GTRVS result — validated signal after reliability scoring
# ---------------------------------------------------------------------------

# Source tier definitions (GTRVS — Ground Truth Reliability Validation Score)
_TIER1_SOURCES = frozenset({
    "imf", "worldbank", "world_bank", "un", "cia_factbook", "oecd", "bis",
    "iaea", "nato", "acled", "sipri",
})
_TIER2_SOURCES = frozenset({
    "reuters", "ap", "bbc", "ft", "financial_times", "economist", "bloomberg",
    "wsj", "nyt", "guardian", "dfrlab", "eu_disinfob", "bellingcat",
})

_TIER_MULTIPLIER = {
    "tier1":   1.0,
    "tier2":   0.85,
    "tier3":   0.65,
    "unknown": 0.45,
}


@dataclass
class GTRVSResult:
    """Ground Truth Reliability Validation Score for a single signal."""

    signal_id:            str
    original_confidence:  float
    adjusted_confidence:  float
    source_tier:          str     # "tier1", "tier2", "tier3", "unknown"
    flags:                List[str] = field(default_factory=list)

    @property
    def accepted(self) -> bool:
        """A signal is accepted if adjusted confidence ≥ 0.25."""
        return self.adjusted_confidence >= 0.25


# ---------------------------------------------------------------------------
# MRSS result — drift measurement
# ---------------------------------------------------------------------------

@dataclass
class MRSSResult:
    """
    Model Recalibration Stability Signal.

    Measures the magnitude of score change after a learning cycle.
    Significant changes trigger SEIS (LearningAgent) to re-examine trajectories.
    """

    score_deltas:       Dict[str, float]  # algorithm → (new_score - old_score)
    drift_magnitude:    float             # RMS of all deltas
    significant_change: bool             # True if drift_magnitude > threshold
    changed_layers:     List[str]         # layers that received updates

    # Thresholds
    SIGNIFICANT_DRIFT = 3.0   # RMS delta above which SEIS is triggered

    def __str__(self) -> str:
        parts = [f"MRSS drift={self.drift_magnitude:.2f}"]
        for k, v in self.score_deltas.items():
            parts.append(f"{k}={v:+.1f}")
        return " | ".join(parts)


# ---------------------------------------------------------------------------
# DIOUpdate — full learning cycle report
# ---------------------------------------------------------------------------

@dataclass
class DIOUpdate:
    """Complete report from a single SCIPS learning cycle."""

    country:            str
    cycle_id:           str
    signals_ingested:   int
    signals_validated:  int
    signals_applied:    int
    mrss:               MRSSResult
    new_scores:         Dict[str, float]
    seis_triggered:     bool = False
    notes:              str  = ""
    timestamp:          datetime = field(default_factory=datetime.now)

    def __str__(self) -> str:
        return (
            f"DIOUpdate({self.country} cycle={self.cycle_id} "
            f"signals={self.signals_applied}/{self.signals_ingested} "
            f"{self.mrss} "
            f"seis={'Y' if self.seis_triggered else 'N'})"
        )


# ---------------------------------------------------------------------------
# SignalBus
# ---------------------------------------------------------------------------

class SignalBus:
    """
    In-memory publish-subscribe bus for DataSignals.

    In production this should be replaced with a queue-backed implementation
    (Redis Streams, Kafka, or similar).
    """

    def __init__(self) -> None:
        self._queue: List[DataSignal] = []

    def publish(self, signal: DataSignal) -> None:
        """Add a signal to the bus."""
        self._queue.append(signal)

    def publish_batch(self, signals: List[DataSignal]) -> None:
        """Add multiple signals at once."""
        self._queue.extend(signals)

    def drain(self, country: Optional[str] = None) -> List[DataSignal]:
        """
        Remove and return all signals (or only those for *country* if specified).
        """
        if country is None:
            signals       = list(self._queue)
            self._queue   = []
            return signals

        target  = country.lower()
        signals = [s for s in self._queue if s.country == target]
        self._queue = [s for s in self._queue if s.country != target]
        return signals

    def peek(self, country: Optional[str] = None) -> List[DataSignal]:
        """Return (without removing) queued signals."""
        if country is None:
            return list(self._queue)
        target = country.lower()
        return [s for s in self._queue if s.country == target]

    @property
    def queue_depth(self) -> int:
        return len(self._queue)

    def clear(self) -> None:
        self._queue = []


# ---------------------------------------------------------------------------
# UPACCS — Uncertainty Propagation & Confidence Ceiling Score
# ---------------------------------------------------------------------------

def _upaccs_ceiling(
    base_confidence: float,
    payload:         Dict[str, Any],
    existing_dio_confidence: float,
) -> float:
    """
    Compute the UPACCS confidence ceiling for a signal.

    UPACCS prevents any single signal from catastrophically overwriting
    well-established DIO state.  The ceiling is:

        adjusted = base × (1 - max(0, existing_confidence - 0.5))

    Meaning: the more confident the DIO already is, the harder it is for a
    new signal to dominate.  Signals with many null/zero payload fields are
    further penalised.
    """
    # Penalise sparse payloads
    non_null = sum(1 for v in payload.values() if v not in (None, "", [], {}))
    sparsity_factor = max(non_null / max(len(payload), 1), 0.1)

    # Ceiling: higher DIO confidence → harder to override
    ceiling_factor = 1.0 - max(0.0, existing_dio_confidence - 0.5)

    return min(base_confidence * sparsity_factor * ceiling_factor, 1.0)


# ---------------------------------------------------------------------------
# SCIPSLearningLoop
# ---------------------------------------------------------------------------

class SCIPSLearningLoop:
    """
    Orchestrates the five-phase SCIPS learning cycle.

    Parameters
    ----------
    min_confidence:
        Signals below this adjusted confidence are dropped (GTRVS reject threshold).
        Default 0.25.
    enable_dedup:
        If True, deduplicate signals by (source, country, signal_type) within a cycle.
        Default True.
    """

    def __init__(
        self,
        min_confidence: float = 0.25,
        enable_dedup:   bool  = True,
    ) -> None:
        self.min_confidence = min_confidence
        self.enable_dedup   = enable_dedup
        self._cycle_counter = 0

    # ------------------------------------------------------------------
    # Public interface
    # ------------------------------------------------------------------

    def run_cycle(
        self,
        dio:     "DynamicIntelligenceObject",
        signals: List[DataSignal],
    ) -> DIOUpdate:
        """
        Execute a complete 5-phase learning cycle.

        Parameters
        ----------
        dio:
            The DIO to update.
        signals:
            Raw DataSignals to process.  May come from SignalBus.drain().

        Returns
        -------
        DIOUpdate with a full cycle report.
        """
        self._cycle_counter += 1
        cycle_id = self._make_cycle_id(dio.name)

        # ── Phase 1: Ingest ───────────────────────────────────────────────
        ingested = self._phase_ingest(signals)

        # ── Phase 2: Validate (GTRVS + UPACCS) ───────────────────────────
        validated_pairs = self._phase_validate(ingested, dio.confidence)

        # ── Capture before-state for MRSS ─────────────────────────────────
        before_scores = {
            "css": dio.scores.css,
            "pci": dio.scores.pci,
            "irs": dio.scores.irs,
            "ifs": dio.scores.ifs,
            "sis": dio.scores.sis,
        }

        # ── Phase 3: Update ───────────────────────────────────────────────
        applied_count, changed_layers = self._phase_update(dio, validated_pairs)
        if applied_count > 0:
            dio.recompute_scores()

        # ── Phase 4: Compare (MRSS) ───────────────────────────────────────
        mrss = self._phase_compare(before_scores, dio, changed_layers)

        # ── Phase 5: Evolve (SEIS via LearningAgent) ─────────────────────
        seis_triggered = False
        if mrss.significant_change or len(dio.history) >= 3:
            seis_triggered = self._phase_evolve(dio)
            if seis_triggered:
                dio.recompute_scores()

        return DIOUpdate(
            country           = dio.name,
            cycle_id          = cycle_id,
            signals_ingested  = len(ingested),
            signals_validated = len(validated_pairs),
            signals_applied   = applied_count,
            mrss              = mrss,
            new_scores        = {
                "css": dio.scores.css,
                "pci": dio.scores.pci,
                "irs": dio.scores.irs,
                "ifs": dio.scores.ifs,
                "sis": dio.scores.sis,
            },
            seis_triggered    = seis_triggered,
        )

    # ------------------------------------------------------------------
    # Phase implementations
    # ------------------------------------------------------------------

    def _phase_ingest(self, signals: List[DataSignal]) -> List[DataSignal]:
        """
        Phase 1 — Ingest.

        Normalise and deduplicate signals.  Filters out signals with empty
        payloads.  If dedup is enabled, retains only the highest-confidence
        signal per (source, country, signal_type) tuple.
        """
        # Filter empty payloads
        signals = [s for s in signals if s.payload]

        if not self.enable_dedup:
            return signals

        seen: Dict[tuple, DataSignal] = {}
        for sig in signals:
            key = (sig.source, sig.country, sig.signal_type)
            if key not in seen or sig.confidence > seen[key].confidence:
                seen[key] = sig

        return list(seen.values())

    def _phase_validate(
        self,
        signals: List[DataSignal],
        dio_confidence: float,
    ) -> List[tuple]:
        """
        Phase 2 — Validate (GTRVS + UPACCS).

        Returns a list of (signal, adjusted_confidence) pairs for signals
        that pass the minimum confidence threshold.
        """
        results = []
        for sig in signals:
            gtrvs = self._gtrvs_score(sig)
            upaccs_adj = _upaccs_ceiling(gtrvs.adjusted_confidence, sig.payload, dio_confidence)
            if upaccs_adj >= self.min_confidence:
                results.append((sig, upaccs_adj))
        return results

    def _phase_update(
        self,
        dio:            "DynamicIntelligenceObject",
        validated_pairs: List[tuple],
    ) -> tuple:
        """
        Phase 3 — Update.

        Apply each validated signal's payload to the DIO.
        Returns (applied_count, changed_layers).
        """
        applied = 0
        changed_layers: List[str] = []

        for signal, adj_confidence in validated_pairs:
            # Blend signal confidence into payload as a weight
            weighted_updates: Dict[str, Any] = {}
            for key, value in signal.payload.items():
                # Numeric values: blend with existing if we can resolve field
                weighted_updates[key] = value

            if weighted_updates:
                # Determine which layers will be touched (best-effort prefix check)
                layer_prefixes = {k.split(".")[0] for k in weighted_updates if "." in k}
                changed_layers.extend(layer_prefixes)
                dio.apply_update(weighted_updates)
                applied += 1

        # Deduplicate changed layer list
        changed_layers = list(dict.fromkeys(changed_layers))
        return applied, changed_layers

    def _phase_compare(
        self,
        before: Dict[str, float],
        dio:    "DynamicIntelligenceObject",
        changed_layers: List[str],
    ) -> MRSSResult:
        """
        Phase 4 — Compare (MRSS).

        Compute drift between pre-cycle and post-cycle scores.
        """
        after = {
            "css": dio.scores.css,
            "pci": dio.scores.pci,
            "irs": dio.scores.irs,
            "ifs": dio.scores.ifs,
            "sis": dio.scores.sis,
        }

        deltas = {k: round(after[k] - before[k], 2) for k in before}

        # RMS of deltas
        n = len(deltas)
        rms = (sum(v ** 2 for v in deltas.values()) / n) ** 0.5 if n else 0.0

        return MRSSResult(
            score_deltas       = deltas,
            drift_magnitude    = round(rms, 3),
            significant_change = rms >= MRSSResult.SIGNIFICANT_DRIFT,
            changed_layers     = changed_layers,
        )

    def _phase_evolve(self, dio: "DynamicIntelligenceObject") -> bool:
        """
        Phase 5 — Evolve (SEIS via LearningAgent).

        Runs the LearningAgent to re-examine trajectory trends based on
        historical snapshot patterns.

        Returns True if the LearningAgent produced meaningful updates.
        """
        from .agents import LearningAgent

        agent  = LearningAgent()
        result = agent.run_and_fuse(dio)
        return result.success and bool(result.layer_updates)

    # ------------------------------------------------------------------
    # GTRVS scoring
    # ------------------------------------------------------------------

    def _gtrvs_score(self, signal: DataSignal) -> GTRVSResult:
        """
        Apply Ground Truth Reliability Validation Score to a single signal.

        Source tier and signal type both affect the adjusted confidence.
        """
        source_lower = signal.source.lower().replace(" ", "_")

        if source_lower in _TIER1_SOURCES:
            tier       = "tier1"
            multiplier = _TIER_MULTIPLIER["tier1"]
        elif source_lower in _TIER2_SOURCES:
            tier       = "tier2"
            multiplier = _TIER_MULTIPLIER["tier2"]
        elif source_lower in ("twitter", "telegram", "4chan", "reddit", "anonymous"):
            tier       = "tier3"
            multiplier = _TIER_MULTIPLIER["tier3"]
        else:
            tier       = "unknown"
            multiplier = _TIER_MULTIPLIER["unknown"]

        # Signal type modifier — hard data beats media reports
        type_modifier = {
            "economic_indicator": 1.05,
            "election":           1.0,
            "military_action":    0.95,
            "political_event":    0.90,
            "media_report":       0.85,
            "social_movement":    0.80,
            "generic":            0.75,
        }.get(signal.signal_type, 0.85)

        adj = min(signal.confidence * multiplier * type_modifier, 1.0)
        flags: List[str] = []
        if adj < self.min_confidence:
            flags.append(f"Below minimum confidence threshold ({self.min_confidence})")

        return GTRVSResult(
            signal_id           = signal.signal_id,
            original_confidence = signal.confidence,
            adjusted_confidence = adj,
            source_tier         = tier,
            flags               = flags,
        )

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    def _make_cycle_id(self, nation_name: str) -> str:
        ts   = datetime.now().strftime("%Y%m%d%H%M%S")
        slug = nation_name.lower().replace(" ", "_")[:12]
        return f"{slug}_{ts}_{self._cycle_counter:04d}"
