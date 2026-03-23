"""CDES data loader — seeds CDESRegistry with baseline temporal state, trajectories, feedback loops.

Baseline scenario: a civilization in late-stage Stability transitioning toward Fragmentation.
Historical analog: late Roman Republic (135–60 BCE) — institutional stress + narrative fracture.
"""
from __future__ import annotations
from .models import (
    CDESRegistry,
    CivilizationalStateSnapshot,
    TrajectoryVector,
    InstabilitySignal,
    FeedbackLoop,
    NarrativeEvolutionRecord,
    HistoricalAnalog,
    CivilizationalDimension,
    CulturalPhase,
    TrajectoryDirection,
    FeedbackLoopType,
)


def populate_cdes_registry(r: CDESRegistry) -> None:
    """Load baseline state snapshots, trajectory vectors, instability signals, loops, narratives."""

    # ── Current state snapshot ────────────────────────────────────────────────

    current_snapshot = CivilizationalStateSnapshot(
        timestamp="2026-03-01",
        dimension_scores={
            CivilizationalDimension.ECONOMIC_STABILITY.value:   58.0,
            CivilizationalDimension.INSTITUTIONAL_TRUST.value:  44.0,
            CivilizationalDimension.NARRATIVE_COHESION.value:   39.0,
            CivilizationalDimension.TECHNOLOGICAL_STATE.value:  82.0,
            CivilizationalDimension.CULTURAL_IDENTITY.value:    51.0,
            CivilizationalDimension.POWER_DISTRIBUTION.value:   36.0,
        },
        aggregate_health=51.7,
        phase=CulturalPhase.FRAGMENTATION,
        dominant_narratives=[
            "Economic anxiety narrative",
            "Institutional legitimacy crisis",
            "Technological acceleration vs adaptation lag",
        ],
        key_institutions=[
            "Central banks",
            "Legislative bodies",
            "Media conglomerates",
            "Tech platforms",
        ],
        power_centers=[
            "Financial capital (dispersed)",
            "Tech oligopolies",
            "Decentralized networks (emergent)",
        ],
        technological_markers=[
            "AI deployment at scale",
            "Post-truth information environment",
            "Surveillance normalization",
        ],
    )
    r.snapshots.append(current_snapshot)

    # Historical snapshots (6 months ago, 12 months ago)
    r.snapshots.append(CivilizationalStateSnapshot(
        timestamp="2025-09-01",
        dimension_scores={
            CivilizationalDimension.ECONOMIC_STABILITY.value:   62.0,
            CivilizationalDimension.INSTITUTIONAL_TRUST.value:  48.0,
            CivilizationalDimension.NARRATIVE_COHESION.value:   45.0,
            CivilizationalDimension.TECHNOLOGICAL_STATE.value:  78.0,
            CivilizationalDimension.CULTURAL_IDENTITY.value:    54.0,
            CivilizationalDimension.POWER_DISTRIBUTION.value:   40.0,
        },
        aggregate_health=54.5,
        phase=CulturalPhase.STABILITY,
        dominant_narratives=["Post-pandemic recovery", "Tech optimism"],
        key_institutions=["Central banks", "Tech platforms"],
        power_centers=["Financial capital", "Tech oligopolies"],
        technological_markers=["AI early deployment", "5G rollout"],
    ))

    r.snapshots.append(CivilizationalStateSnapshot(
        timestamp="2025-03-01",
        dimension_scores={
            CivilizationalDimension.ECONOMIC_STABILITY.value:   67.0,
            CivilizationalDimension.INSTITUTIONAL_TRUST.value:  52.0,
            CivilizationalDimension.NARRATIVE_COHESION.value:   51.0,
            CivilizationalDimension.TECHNOLOGICAL_STATE.value:  74.0,
            CivilizationalDimension.CULTURAL_IDENTITY.value:    56.0,
            CivilizationalDimension.POWER_DISTRIBUTION.value:   44.0,
        },
        aggregate_health=57.3,
        phase=CulturalPhase.STABILITY,
        dominant_narratives=["Economic recovery", "Return to normalcy"],
        key_institutions=["Central banks", "Legislatures"],
        power_centers=["Financial capital", "National governments"],
        technological_markers=["Remote work normalization"],
    ))

    # ── Trajectory vectors ────────────────────────────────────────────────────

    trajectories = [
        TrajectoryVector(
            dimension=CivilizationalDimension.ECONOMIC_STABILITY,
            velocity=-0.75,  # declining ~9 pts/year
            direction=TrajectoryDirection.DECLINING,
            confidence=0.82,
        ),
        TrajectoryVector(
            dimension=CivilizationalDimension.INSTITUTIONAL_TRUST,
            velocity=-0.67,  # declining ~8 pts/year
            direction=TrajectoryDirection.DECLINING,
            confidence=0.79,
        ),
        TrajectoryVector(
            dimension=CivilizationalDimension.NARRATIVE_COHESION,
            velocity=-1.0,   # declining ~12 pts/year
            direction=TrajectoryDirection.DECLINING,
            confidence=0.88,
        ),
        TrajectoryVector(
            dimension=CivilizationalDimension.TECHNOLOGICAL_STATE,
            velocity=+0.67,  # rising ~8 pts/year
            direction=TrajectoryDirection.RISING,
            confidence=0.91,
        ),
        TrajectoryVector(
            dimension=CivilizationalDimension.CULTURAL_IDENTITY,
            velocity=-0.42,  # declining ~5 pts/year
            direction=TrajectoryDirection.DECLINING,
            confidence=0.71,
        ),
        TrajectoryVector(
            dimension=CivilizationalDimension.POWER_DISTRIBUTION,
            velocity=-0.67,  # declining (concentration)
            direction=TrajectoryDirection.DECLINING,
            confidence=0.76,
        ),
    ]
    for tv in trajectories:
        r.trajectories[tv.dimension.value] = tv

    # ── Instability signals ───────────────────────────────────────────────────

    signals = [
        InstabilitySignal(
            signal_id="INST-001",
            label="Economic Stress Clustering",
            source="DCDS",
            severity=68.0,
            trend="increasing",
            evidence=[
                "Regional stress index +14% over 6 months",
                "Household liquidity index declining in 3 major regions",
            ],
            half_life=120,
        ),
        InstabilitySignal(
            signal_id="INST-002",
            label="Narrative Fragmentation Cascade",
            source="RFPWS/CMES",
            severity=72.0,
            trend="increasing",
            evidence=[
                "RFPWS fracture index +22 pts over 12 months",
                "CMES cross-platform divergence at historical highs",
            ],
            half_life=90,
        ),
        InstabilitySignal(
            signal_id="INST-003",
            label="Institutional Credibility Erosion",
            source="IPMSIS",
            severity=61.0,
            trend="stable",
            evidence=[
                "Trust in public institutions −18% over 24 months",
                "Legitimacy crisis signals in 3 of 5 key institutions",
            ],
            half_life=180,
        ),
        InstabilitySignal(
            signal_id="INST-004",
            label="Power Concentration Acceleration",
            source="CNDFIS",
            severity=55.0,
            trend="increasing",
            evidence=[
                "Top 1% wealth share +3.2 pts over 18 months",
                "Platform monopoly consolidation in 4 sectors",
            ],
            half_life=240,
        ),
    ]
    for sig in signals:
        r.instability_signals[sig.signal_id] = sig

    # ── Feedback loops ────────────────────────────────────────────────────────

    loops = [
        FeedbackLoop(
            loop_id="LOOP-001",
            label="Media → Belief → Behavior → Policy → Economy → Media",
            loop_type=FeedbackLoopType.REINFORCING,
            nodes=["Media framing", "Public belief", "Consumer behavior", "Policy response", "Economic outcome", "Media narrative"],
            strength=0.82,
            cycle_time=180,  # ~6 months
            description="Economic anxiety narrative reinforces itself through multiple system layers",
        ),
        FeedbackLoop(
            loop_id="LOOP-002",
            label="Trust Erosion → Institutional Paralysis → Crisis → Further Trust Erosion",
            loop_type=FeedbackLoopType.REINFORCING,
            nodes=["Institutional trust", "Decision-making capacity", "Crisis response effectiveness", "Public perception"],
            strength=0.76,
            cycle_time=360,  # ~1 year
            description="Trust collapse creates a self-reinforcing spiral",
        ),
        FeedbackLoop(
            loop_id="LOOP-003",
            label="Tech Acceleration ↔ Adaptation Lag",
            loop_type=FeedbackLoopType.OSCILLATING,
            nodes=["Technological deployment", "Social adaptation", "Regulatory response", "Innovation pace"],
            strength=0.68,
            cycle_time=540,  # ~18 months
            description="Society oscillates between tech adoption and backlash",
        ),
        FeedbackLoop(
            loop_id="LOOP-004",
            label="Inequality → Political Capture → Policy Tilt → Inequality",
            loop_type=FeedbackLoopType.REINFORCING,
            nodes=["Economic inequality", "Political influence", "Policy outcomes", "Wealth concentration"],
            strength=0.71,
            cycle_time=720,  # ~2 years
            description="Power concentration reinforces itself through political channels",
        ),
    ]
    for loop in loops:
        r.feedback_loops[loop.loop_id] = loop

    # ── Narrative evolution records ───────────────────────────────────────────

    narratives = [
        NarrativeEvolutionRecord(
            narrative_id="NARR-001",
            label="Economic Anxiety Narrative",
            emergence_date="2023-06-01",
            peak_influence=78.0,
            current_influence=82.0,
            trajectory="rising",
            key_mutations=[
                "Shift from 'inflation' to 'permanent precarity'",
                "Integration with generational grievance framing",
            ],
        ),
        NarrativeEvolutionRecord(
            narrative_id="NARR-002",
            label="Institutional Legitimacy Crisis",
            emergence_date="2022-01-01",
            peak_influence=68.0,
            current_influence=71.0,
            trajectory="rising",
            key_mutations=[
                "From 'corruption' to 'systemic capture'",
                "Cross-partisan convergence on distrust",
            ],
        ),
        NarrativeEvolutionRecord(
            narrative_id="NARR-003",
            label="Tech Optimism",
            emergence_date="2020-03-01",
            peak_influence=85.0,
            current_influence=42.0,
            trajectory="declining",
            key_mutations=[
                "Peak during pandemic (digital solutions)",
                "Collapse after AI anxiety + surveillance awareness",
            ],
        ),
    ]
    for nar in narratives:
        r.narrative_records[nar.narrative_id] = nar

    # ── Historical analogs ────────────────────────────────────────────────────

    analogs = [
        HistoricalAnalog(
            analog_id="HIST-001",
            label="Late Roman Republic (135–60 BCE)",
            civilization="Rome",
            phase=CulturalPhase.FRAGMENTATION,
            state_signature={
                CivilizationalDimension.ECONOMIC_STABILITY.value:   55.0,
                CivilizationalDimension.INSTITUTIONAL_TRUST.value:  38.0,
                CivilizationalDimension.NARRATIVE_COHESION.value:   35.0,
                CivilizationalDimension.POWER_DISTRIBUTION.value:   32.0,
            },
            outcome="Transition to autocracy (Imperial period)",
            lessons=[
                "Institutional paralysis → strongman appeal",
                "Economic inequality + veteran discontent → civil war cycles",
                "Narrative fracture → authority collapse",
            ],
        ),
        HistoricalAnalog(
            analog_id="HIST-002",
            label="Weimar Republic (1929–1933)",
            civilization="Germany",
            phase=CulturalPhase.CRISIS,
            state_signature={
                CivilizationalDimension.ECONOMIC_STABILITY.value:   22.0,
                CivilizationalDimension.INSTITUTIONAL_TRUST.value:  28.0,
                CivilizationalDimension.NARRATIVE_COHESION.value:   18.0,
                CivilizationalDimension.POWER_DISTRIBUTION.value:   25.0,
            },
            outcome="Democratic collapse → totalitarianism",
            lessons=[
                "Economic shock + narrative fragmentation = existential vulnerability",
                "Institutional legitimacy erosion opens space for radical alternatives",
            ],
        ),
    ]
    for analog in analogs:
        r.historical_analogs[analog.analog_id] = analog
