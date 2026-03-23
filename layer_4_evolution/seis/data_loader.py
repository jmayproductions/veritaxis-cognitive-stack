"""
SEIS — Self-Evolving Intelligence System
Data Loader

Seeds the SEISRegistry with:
- Current system performance metrics (from CISS/CDES/MRSS outputs)
- Historical feedback signals (confirmed/pending/refuted)
- Generated learning adjustments
- Model mutations (tested variants)
- Validation results
- Deployed upgrade records
- 3 completed evolution cycles + 1 active

Baseline world state: CHI 51.6 | IAI 73.8 | Phase: Fragmentation | Alert: RED
"""

from datetime import datetime, timedelta
from .models import (
    SEISRegistry, SystemMetrics, FeedbackSignal, LearningAdjustment,
    StrategyOptimization, ModelMutation, ValidationResult, UpgradeRecord,
    EvolutionCycle, EvolutionScore,
    PerformanceTier, FeedbackType, MutationType, ValidationStatus, UpgradeStatus,
    EvolutionCycleStatus,
)


def populate_seis_registry() -> SEISRegistry:
    """Create and populate the SEIS registry with baseline data."""
    reg = SEISRegistry()

    # ── 1. SYSTEM METRICS (t=0, from CISS/CDES/MRSS outputs) ─────────────────
    #
    # These scores are derived from validated stack outputs:
    # MRSS: 4 scenarios, 2450 MC runs, resilience 30/100 → moderate confidence
    # CISS: CHI 51.6, RSI 64.0 → fair-range accuracy
    # CDES: IAI 73.8, 7 agents consistent → good detection
    # CIVWS: not yet calibrated → weaker crowd alignment

    reg.current_metrics = SystemMetrics(
        timestamp="2026-03-22",

        # Component accuracy scores (0.0–1.0)
        mrss_prediction_accuracy=0.71,   # MRSS 2450 MC runs, moderate confidence
        truth_accuracy=0.68,             # GTRVS ground truth alignment (needs calibration)
        detection_accuracy=0.74,         # AIDDS adversarial detection rate
        crowd_alignment=0.61,            # CIVWS crowd signal — weakest component

        # System performance
        system_latency_ms=248.0,         # Full stack end-to-end
        data_completeness=0.87,          # 87% of key data domains covered
        agent_coherence=0.79,            # Cross-agent agreement rate

        # Composite (weighted: accuracy ×0.40, detection ×0.20, crowd ×0.15,
        #             truth ×0.15, coherence ×0.10)
        overall_score=0.695,
        performance_tier=PerformanceTier.FAIR,

        component_scores={
            "mrss_prediction": 0.71,
            "truth_accuracy": 0.68,
            "detection": 0.74,
            "crowd_alignment": 0.61,
            "data_completeness": 0.87,
            "agent_coherence": 0.79,
        },
        weak_components=["crowd_alignment", "truth_accuracy"],
        strong_components=["detection_accuracy", "data_completeness"],
    )

    # ── 2. FEEDBACK SIGNALS (real-world outcome tracking) ────────────────────

    reg.feedback_signals = {
        "FBK-001": FeedbackSignal(
            signal_id="FBK-001",
            source_system="CISS",
            feedback_type=FeedbackType.PREDICTION_CONFIRMED,
            description="Institutional trust (TCI) declining below 50-point threshold",
            confirmed=True,
            confirmation_date="2026-03-15",
            confidence=0.91,
            impact_score=94.0,
            affected_components=["CISS", "MRSS", "trigger_engine"],
            recommended_adjustment="Increase TCI weight in alert calculation",
        ),
        "FBK-002": FeedbackSignal(
            signal_id="FBK-002",
            source_system="CDES",
            feedback_type=FeedbackType.PREDICTION_CONFIRMED,
            description="Economic stress escalating — RSI composite rising to 64.0",
            confirmed=True,
            confirmation_date="2026-03-10",
            confidence=0.85,
            impact_score=81.0,
            affected_components=["CDES", "MRSS", "scenario_engine"],
            recommended_adjustment="Raise economic stress cascade threshold sensitivity",
        ),
        "FBK-003": FeedbackSignal(
            signal_id="FBK-003",
            source_system="MRSS",
            feedback_type=FeedbackType.PREDICTION_PENDING,
            description="Crisis phase entry within 18 months — MRSS inevitable outcome",
            confirmed=None,
            confirmation_date=None,
            confidence=0.78,
            impact_score=95.0,
            affected_components=["MRSS", "CDES", "Orchestrator"],
            recommended_adjustment="Monitor IAI monthly; trigger early warning at IAI>75",
        ),
        "FBK-004": FeedbackSignal(
            signal_id="FBK-004",
            source_system="CISS",
            feedback_type=FeedbackType.PREDICTION_REFUTED,
            description="Narrative coherence stabilizing — predicted further decline not observed",
            confirmed=False,
            confirmation_date="2026-03-18",
            confidence=0.52,
            impact_score=47.0,
            affected_components=["CISS", "MRSS"],
            recommended_adjustment="Reduce narrative decline drift rate from -0.5 to -0.3/month",
        ),
    }

    # ── 3. LEARNING ADJUSTMENTS (ALE output) ─────────────────────────────────

    reg.learning_adjustments = {
        "ADJ-001": LearningAdjustment(
            adjustment_id="ADJ-001",
            target_system="MRSS",
            parameter="iai_alert_weight",
            old_value=0.20,
            new_value=0.28,
            adjustment_reason=(
                "FBK-001 confirmed: IAI above 70 is a stronger crisis predictor "
                "than current weight reflects. Bayesian update from confirmed signals."
            ),
            expected_improvement=2.3,
            status="applied",
        ),
        "ADJ-002": LearningAdjustment(
            adjustment_id="ADJ-002",
            target_system="MRSS",
            parameter="narrative_drift_rate_per_month",
            old_value=-0.50,
            new_value=-0.30,
            adjustment_reason=(
                "FBK-004 refuted predicted narrative decline. "
                "Drift rate was overestimated. Correcting downward."
            ),
            expected_improvement=1.8,
            status="applied",
        ),
        "ADJ-003": LearningAdjustment(
            adjustment_id="ADJ-003",
            target_system="CISS",
            parameter="tci_alert_threshold",
            old_value=40.0,
            new_value=37.0,
            adjustment_reason=(
                "FBK-001 confirmed trust collapse below 50 is already dangerous. "
                "Lower detection threshold to 37 for earlier warning."
            ),
            expected_improvement=3.1,
            status="pending",
        ),
    }

    # ── 4. STRATEGY OPTIMIZATIONS (SOE output) ────────────────────────────────

    reg.strategy_optimizations = {
        "SOE-001": StrategyOptimization(
            optimization_id="SOE-001",
            description="Prioritize CISS institutional trust signal above all others in alert routing",
            current_method="Equal weighting of TCI, RSI, IAI in alert calculation",
            proposed_method="TCI weight 2× RSI when TCI < 40",
            target_component="Orchestrator._compute_alert_level",
            efficiency_gain=4.2,
            risk_level="LOW",
            status="proposed",
        ),
        "SOE-002": StrategyOptimization(
            optimization_id="SOE-002",
            description="Increase MRSS Monte Carlo runs from 2450 → 5000 for ORANGE/RED alerts",
            current_method="Fixed 2450 MC runs regardless of alert level",
            proposed_method="Dynamic MC depth: 2450 GREEN/YELLOW, 5000 ORANGE/RED",
            target_component="MRSS.scoring_engine.simulate_forward",
            efficiency_gain=8.7,
            risk_level="LOW",
            status="proposed",
        ),
        "SOE-003": StrategyOptimization(
            optimization_id="SOE-003",
            description="Improve crowd alignment by adding secondary CIVWS calibration pass",
            current_method="Single-pass crowd signal collection",
            proposed_method="Two-pass: raw signal → cross-validate with CISS TCI",
            target_component="CIVWS.signal_engine",
            efficiency_gain=11.3,
            risk_level="MEDIUM",
            status="proposed",
        ),
    }

    # ── 5. MODEL MUTATIONS (MMTS — tested variants) ───────────────────────────

    reg.model_mutations = {
        "MUT-001": ModelMutation(
            mutation_id="MUT-001",
            mutation_type=MutationType.WEIGHT_ADJUST,
            description="Increase IAI weight in Orchestrator alert calculation (0.20 → 0.28)",
            target_component="Orchestrator._compute_alert_level",
            baseline_score=0.695,
            mutated_score=0.711,
            improvement_pct=2.3,
            test_cycles=500,
            validation_status=ValidationStatus.PASS,
            notes="Consistent improvement across all 500 test scenarios",
        ),
        "MUT-002": ModelMutation(
            mutation_id="MUT-002",
            mutation_type=MutationType.THRESHOLD_TUNE,
            description="Lower narrative drift rate: -0.50 → -0.30 per month",
            target_component="MRSS.scoring_engine.simulate_forward",
            baseline_score=0.695,
            mutated_score=0.708,
            improvement_pct=1.8,
            test_cycles=500,
            validation_status=ValidationStatus.PASS,
            notes="FBK-004 refuted original rate. Adjusted matches observed data better.",
        ),
        "MUT-003": ModelMutation(
            mutation_id="MUT-003",
            mutation_type=MutationType.THRESHOLD_TUNE,
            description="Lower TCI early-warning threshold: 40.0 → 37.0",
            target_component="CISS.alert_engine",
            baseline_score=0.695,
            mutated_score=0.717,
            improvement_pct=3.1,
            test_cycles=750,
            validation_status=ValidationStatus.PASS,
            notes="Earlier TCI detection yields 3.1% improvement in lead time accuracy",
        ),
        "MUT-004": ModelMutation(
            mutation_id="MUT-004",
            mutation_type=MutationType.AGENT_MERGE,
            description="Merge CDES StateAgent + TrajectoryAgent into single StateTrajectoryAgent",
            target_component="CDES.agents",
            baseline_score=0.695,
            mutated_score=0.666,
            improvement_pct=-4.2,
            test_cycles=250,
            validation_status=ValidationStatus.FAIL,
            notes="Merged agent lost nuanced separation between state and trajectory signals. Rejected.",
        ),
    }

    # ── 6. VALIDATION RESULTS (VSL output) ───────────────────────────────────

    reg.validation_results = {
        "VAL-001": ValidationResult(
            result_id="VAL-001",
            mutation_id="MUT-001",
            passed=True,
            improvement_over_baseline=2.3,
            truth_check_passed=True,
            integrity_check_passed=True,
            drift_detected=False,
            notes="Clean pass. No integrity or drift issues.",
            validation_timestamp="2026-03-05T14:22:00",
        ),
        "VAL-002": ValidationResult(
            result_id="VAL-002",
            mutation_id="MUT-002",
            passed=True,
            improvement_over_baseline=1.8,
            truth_check_passed=True,
            integrity_check_passed=True,
            drift_detected=False,
            notes="Minor improvement. Drift monitored; none detected after 500 cycles.",
            validation_timestamp="2026-03-10T09:45:00",
        ),
        "VAL-003": ValidationResult(
            result_id="VAL-003",
            mutation_id="MUT-003",
            passed=True,
            improvement_over_baseline=3.1,
            truth_check_passed=True,
            integrity_check_passed=True,
            drift_detected=False,
            notes="Best result this cycle. Threshold change is safe and effective.",
            validation_timestamp="2026-03-15T16:08:00",
        ),
        "VAL-004": ValidationResult(
            result_id="VAL-004",
            mutation_id="MUT-004",
            passed=False,
            improvement_over_baseline=-4.2,
            truth_check_passed=False,
            integrity_check_passed=True,
            drift_detected=True,
            notes="Performance regression of -4.2%. Drift detected in trajectory accuracy. Rejected.",
            validation_timestamp="2026-03-18T11:30:00",
        ),
    }

    # ── 7. UPGRADE RECORDS (UDE — deployed improvements) ─────────────────────

    reg.upgrade_records = {
        "UPG-001": UpgradeRecord(
            upgrade_id="UPG-001",
            mutation_id="MUT-001",
            version="v1.1",
            deployed_at="2026-03-06T00:00:00",
            performance_delta=2.3,
            status=UpgradeStatus.DEPLOYED,
            changelog="Increased IAI weight in alert calculation (0.20 → 0.28)",
        ),
        "UPG-002": UpgradeRecord(
            upgrade_id="UPG-002",
            mutation_id="MUT-002",
            version="v1.2",
            deployed_at="2026-03-11T00:00:00",
            performance_delta=1.8,
            status=UpgradeStatus.DEPLOYED,
            changelog="Corrected narrative drift rate (-0.50 → -0.30/month) based on observed data",
        ),
        "UPG-003": UpgradeRecord(
            upgrade_id="UPG-003",
            mutation_id="MUT-003",
            version="v1.3",
            deployed_at="2026-03-16T00:00:00",
            performance_delta=3.1,
            status=UpgradeStatus.DEPLOYED,
            changelog="Lowered TCI early-warning threshold (40.0 → 37.0) for earlier detection",
        ),
    }

    # ── 8. EVOLUTION CYCLES (history) ────────────────────────────────────────

    reg.evolution_cycles = [
        EvolutionCycle(
            cycle_number=1,
            started_at="2026-02-15T00:00:00",
            completed_at="2026-02-28T23:59:00",
            status=EvolutionCycleStatus.COMPLETE,
            mutations_tested=2,
            mutations_deployed=1,
            mutations_rejected=1,
            ses_delta=4.1,
            notes="First cycle. MUT-001 deployed (IAI weight). One early reject (agent merge).",
        ),
        EvolutionCycle(
            cycle_number=2,
            started_at="2026-03-01T00:00:00",
            completed_at="2026-03-14T23:59:00",
            status=EvolutionCycleStatus.COMPLETE,
            mutations_tested=2,
            mutations_deployed=2,
            mutations_rejected=0,
            ses_delta=5.8,
            notes="Best cycle. Two clean improvements: narrative drift + TCI threshold.",
        ),
        EvolutionCycle(
            cycle_number=3,
            started_at="2026-03-15T00:00:00",
            completed_at="2026-03-21T23:59:00",
            status=EvolutionCycleStatus.COMPLETE,
            mutations_tested=2,
            mutations_deployed=1,
            mutations_rejected=1,
            ses_delta=3.2,
            notes="Agent merge (MUT-004) rejected. TCI threshold deployed. Stable cycle.",
        ),
        EvolutionCycle(
            cycle_number=4,
            started_at="2026-03-22T00:00:00",
            completed_at=None,
            status=EvolutionCycleStatus.ACTIVE,
            mutations_tested=0,
            mutations_deployed=0,
            mutations_rejected=0,
            ses_delta=0.0,
            notes="Active cycle. SOE-002 and SOE-003 under evaluation.",
        ),
    ]

    # ── 9. EVOLUTION SCORE (SES) ─────────────────────────────────────────────
    #
    # Baseline (pre-SEIS): SES 58.4 (system functional but unoptimized)
    # After 3 cycles:      SES 71.5 (+13.1 total)
    # Compounding: ~4.37 SES points per cycle

    reg.current_evolution_score = EvolutionScore(
        initial_ses=58.4,
        current_ses=71.5,
        delta=13.1,
        cycles_completed=3,
        accuracy_delta=+7.2,     # pp improvement in weighted prediction accuracy
        speed_delta=-42.0,       # ms reduction (-42ms faster, headroom from optimization)
        insight_delta=+9.4,      # quality score improvement in insight engine
        stability_delta=+11.2,   # stability score improvement
        trend="Improving",
        projected_ses_30d=79.3,  # 3 more cycles × ~2.6 SES each
        compounding_rate=4.37,   # avg SES gain per cycle
    )

    reg.total_improvement_pct = 7.2  # Net % accuracy improvement deployed so far
    reg.active_cycle = 4

    return reg
