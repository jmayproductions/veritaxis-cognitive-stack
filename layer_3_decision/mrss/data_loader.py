"""
MRSS Data Loader — Populate registry with baseline world state and scenarios.

Seeds the MRSSRegistry with:
- WorldStateSnapshot (current reality from integrated intelligence systems)
- SimulationRuns (baseline Monte Carlo paths)
- Scenarios (baseline, optimistic, pessimistic, shock, narrative shift)
- TriggerPoints (high-leverage variables)
- DivergencePoints (where futures split)
- StressTestResults (adversarial / black swan)
- SimulationInsights (extracted patterns)

Data sourced from: CISS (CHI 51.6, RSI 64.0) + CDES (IAI 73.8, Fragmentation phase)
as validated 2026-03-22.
"""

from .models import (
    MRSSRegistry, WorldStateSnapshot, SimulationParameters, SimulationRun,
    Scenario, TriggerPoint, DivergencePoint, StressTestResult, SimulationInsight,
    ScenarioType, OutcomeType, ConfidenceLevel, TriggerType,
)


def populate_mrss_registry() -> MRSSRegistry:
    """
    Build and return a fully populated MRSSRegistry.

    Seeds the registry with current world state derived from CISS + CDES
    validated outputs, then generates baseline scenario structure, trigger
    points, divergence maps, stress tests, and extracted insights.
    """
    registry = MRSSRegistry()

    # ── 1. World State Snapshot (WSC) ─────────────────────────────────────────
    # Sourced from CISS + CDES validated outputs (2026-03-22)
    registry.current_world_state = WorldStateSnapshot(
        timestamp="2026-03-22",

        # CISS outputs
        civilizational_health=51.6,
        risk_severity=64.0,
        information_clarity=41.0,
        trust_cohesion=47.0,

        # CDES outputs
        current_phase="Fragmentation",
        instability_index=73.8,
        system_stability=4.2,
        transition_risk=43.9,

        # Economic state (estimated from DCDS/FMGS)
        economic_stress=58.0,
        financial_stability=44.0,

        # Information environment (RFPWS, CMES)
        reality_fracture_index=67.0,
        narrative_coherence=38.0,

        # Belief systems (BSEWS, CIBFS)
        belief_stability=42.0,
        cognitive_influence_level=61.0,

        # Institutional trust (IPMSIS)
        institutional_trust=37.0,

        data_sources=[
            "CISS v1.0", "CDES v1.0", "DCDS", "RFPWS",
            "CMES", "BSEWS", "CIBFS", "IPMSIS", "AIDDS",
        ],
        confidence=0.78,
        completeness=0.91,
    )

    # ── 2. Simulation Runs ────────────────────────────────────────────────────

    # Baseline run (trajectory continuation)
    baseline_run = SimulationRun(
        run_id="RUN-001-BASELINE",
        initial_state=registry.current_world_state,
        parameters=SimulationParameters(
            scenario_type=ScenarioType.BASELINE,
            time_horizon_months=24,
            time_step_days=30,
            monte_carlo_runs=1000,
            stochastic_noise=0.15,
            feedback_loop_strength=1.0,
            intervention_active=False,
        ),
        timeline=[
            {"month": 0,  "health": 51.6, "instability": 73.8, "phase": "Fragmentation"},
            {"month": 6,  "health": 49.1, "instability": 76.2, "phase": "Fragmentation"},
            {"month": 12, "health": 47.3, "instability": 79.5, "phase": "Fragmentation"},
            {"month": 18, "health": 44.8, "instability": 82.1, "phase": "Crisis"},
            {"month": 24, "health": 42.0, "instability": 84.7, "phase": "Crisis"},
        ],
        final_health=42.0,
        final_phase="Crisis",
        outcome_type=OutcomeType.FRAGMENTATION,
        volatility=38.0,
        irreversibility=62.0,
        critical_junctions=[
            "Month 12: Trust threshold breach",
            "Month 18: Phase transition to Crisis",
            "Month 22: Institutional legitimacy collapse risk",
        ],
    )
    registry.simulation_runs["RUN-001-BASELINE"] = baseline_run

    # Shock event run (black swan)
    shock_run = SimulationRun(
        run_id="RUN-002-SHOCK",
        initial_state=registry.current_world_state,
        parameters=SimulationParameters(
            scenario_type=ScenarioType.SHOCK_EVENT,
            time_horizon_months=24,
            time_step_days=30,
            monte_carlo_runs=500,
            stochastic_noise=0.35,
            feedback_loop_strength=1.6,
            shock_event="Coordinated financial + narrative shock at month 6",
        ),
        timeline=[
            {"month": 0,  "health": 51.6, "instability": 73.8, "phase": "Fragmentation"},
            {"month": 6,  "health": 38.2, "instability": 88.4, "phase": "Crisis"},
            {"month": 12, "health": 29.5, "instability": 93.1, "phase": "Collapse"},
            {"month": 18, "health": 26.0, "instability": 91.0, "phase": "Collapse"},
            {"month": 24, "health": 31.4, "instability": 82.0, "phase": "Transformation"},
        ],
        final_health=31.4,
        final_phase="Transformation",
        outcome_type=OutcomeType.COLLAPSE,
        volatility=78.0,
        irreversibility=81.0,
        critical_junctions=[
            "Month 6: Shock event initiates cascade",
            "Month 9: Point of no return",
            "Month 18: System rebuilding begins",
        ],
    )
    registry.simulation_runs["RUN-002-SHOCK"] = shock_run

    # Stabilization run (intervention active)
    stabilization_run = SimulationRun(
        run_id="RUN-003-STABILIZE",
        initial_state=registry.current_world_state,
        parameters=SimulationParameters(
            scenario_type=ScenarioType.POLICY_CHANGE,
            time_horizon_months=24,
            time_step_days=30,
            monte_carlo_runs=750,
            stochastic_noise=0.12,
            feedback_loop_strength=0.7,
            intervention_active=True,
            intervention_ids=["Media literacy campaign", "Trust rebuilding protocol"],
        ),
        timeline=[
            {"month": 0,  "health": 51.6, "instability": 73.8, "phase": "Fragmentation"},
            {"month": 6,  "health": 53.2, "instability": 70.1, "phase": "Fragmentation"},
            {"month": 12, "health": 56.8, "instability": 65.4, "phase": "Fragmentation"},
            {"month": 18, "health": 60.5, "instability": 59.2, "phase": "Stability"},
            {"month": 24, "health": 64.1, "instability": 52.7, "phase": "Stability"},
        ],
        final_health=64.1,
        final_phase="Stability",
        outcome_type=OutcomeType.CONVERGENCE,
        volatility=22.0,
        irreversibility=31.0,
        critical_junctions=[
            "Month 4: Intervention effectiveness threshold",
            "Month 14: Phase transition to Stability",
            "Month 20: Self-reinforcing stability loop activated",
        ],
    )
    registry.simulation_runs["RUN-003-STABILIZE"] = stabilization_run

    # ── 3. Scenarios ──────────────────────────────────────────────────────────

    # Scenario A — Baseline drift into crisis (45%)
    scenario_a = Scenario(
        scenario_id="SCEN-A-BASELINE",
        label="Baseline Drift",
        scenario_type=ScenarioType.BASELINE,
        probability=0.45,
        confidence_level=ConfidenceLevel.HIGH,
        confidence_band=8.0,
        outcome_type=OutcomeType.FRAGMENTATION,
        predicted_health=42.0,
        time_horizon_months=24,
        key_drivers=[
            "Reinforcing instability loops (IAI 73.8)",
            "Deteriorating institutional trust (37.0)",
            "Narrative fracture compounding (RFPWS 67.0)",
            "Economic stress without shock absorbers",
        ],
        trigger_events=[
            "No major intervention",
            "Continued trust erosion",
            "Narrative divergence acceleration",
        ],
        description=(
            "Current trajectory continues without major disruption or intervention. "
            "Fragmentation deepens gradually across all dimensions. System crosses "
            "Crisis phase threshold between months 15-20."
        ),
        implications=[
            "Institutional legitimacy reaches critical lows by month 18",
            "Narrative environment becomes ungovernable",
            "Economic stress spills into social cohesion",
            "Window for non-coercive intervention closes at month 14",
        ],
        simulation_runs=1000,
        baseline_divergence=0.0,
    )
    registry.scenarios["SCEN-A-BASELINE"] = scenario_a
    registry.baseline_scenario_id = "SCEN-A-BASELINE"

    # Scenario B — Crisis acceleration (28%)
    scenario_b = Scenario(
        scenario_id="SCEN-B-CRISIS",
        label="Crisis Acceleration",
        scenario_type=ScenarioType.SHOCK_EVENT,
        probability=0.28,
        confidence_level=ConfidenceLevel.MEDIUM,
        confidence_band=12.0,
        outcome_type=OutcomeType.COLLAPSE,
        predicted_health=28.0,
        time_horizon_months=12,
        key_drivers=[
            "Coordinated financial + narrative shock",
            "Feedback loop amplification",
            "Institutional trust collapse cascade",
            "Adversarial dynamics exploitation (AIDDS)",
        ],
        trigger_events=[
            "Financial shock >15% correction",
            "Coordinated adversarial narrative campaign",
            "Major institutional scandal or failure",
            "Multiple simultaneous pressure points",
        ],
        description=(
            "Compounding shocks trigger rapid acceleration toward system collapse. "
            "Unlike baseline, this path is fast (6-12 months) and highly irreversible. "
            "Historical analog: Weimar Republic inflation crisis (1923)."
        ),
        implications=[
            "System enters structural collapse within 12 months",
            "Recovery requires 3-7 years minimum",
            "Extreme polarization becomes self-sustaining",
            "Adversarial actors gain disproportionate influence",
        ],
        simulation_runs=500,
        baseline_divergence=72.0,
    )
    registry.scenarios["SCEN-B-CRISIS"] = scenario_b

    # Scenario C — Successful stabilization (18%)
    scenario_c = Scenario(
        scenario_id="SCEN-C-STABLE",
        label="Intervention Stabilization",
        scenario_type=ScenarioType.POLICY_CHANGE,
        probability=0.18,
        confidence_level=ConfidenceLevel.MEDIUM,
        confidence_band=10.0,
        outcome_type=OutcomeType.CONVERGENCE,
        predicted_health=64.0,
        time_horizon_months=24,
        key_drivers=[
            "Effective information integrity interventions",
            "Trust-rebuilding institutional reforms",
            "Narrative coherence restoration",
            "Coordinated non-coercive engagement",
        ],
        trigger_events=[
            "Successful media literacy campaign launch",
            "Institutional accountability measure adoption",
            "Cross-partisan trust-building initiative",
            "Economic stabilization policy",
        ],
        description=(
            "Timely, effective interventions break the fragmentation feedback loop. "
            "System stabilizes and begins gradual improvement. Requires coordinated "
            "multi-domain action within a 6-month window."
        ),
        implications=[
            "Health metric recovers to 64+ within 24 months",
            "Institutional legitimacy restores",
            "Creates self-reinforcing stability loop",
            "Window of opportunity: next 6 months",
        ],
        simulation_runs=750,
        baseline_divergence=48.0,
    )
    registry.scenarios["SCEN-C-STABLE"] = scenario_c

    # Scenario D — Phase transformation (9%)
    scenario_d = Scenario(
        scenario_id="SCEN-D-TRANSFORM",
        label="Civilizational Transformation",
        scenario_type=ScenarioType.TECHNOLOGICAL,
        probability=0.09,
        confidence_level=ConfidenceLevel.LOW,
        confidence_band=15.0,
        outcome_type=OutcomeType.TRANSFORMATION,
        predicted_health=72.0,
        time_horizon_months=36,
        key_drivers=[
            "Disruptive technological breakthrough",
            "Major narrative paradigm shift",
            "New institutional models emerging",
            "Cross-civilization coordination",
        ],
        trigger_events=[
            "Technological breakthrough changes economic paradigm",
            "Dominant narrative collapses and is replaced",
            "New coordination mechanisms emerge at scale",
        ],
        description=(
            "System doesn't stabilize — it transforms into a new equilibrium. "
            "Not necessarily better, but fundamentally different. High uncertainty, "
            "low probability, high variance outcomes."
        ),
        implications=[
            "Existing power structures may dissolve",
            "New coordination norms emerge from chaos",
            "High variance: could be significantly better or worse",
            "Requires 36+ month horizon to assess",
        ],
        simulation_runs=200,
        baseline_divergence=89.0,
    )
    registry.scenarios["SCEN-D-TRANSFORM"] = scenario_d

    # ── 4. Trigger Points ─────────────────────────────────────────────────────

    triggers = [
        TriggerPoint(
            trigger_id="TRG-001",
            label="Institutional Trust Collapse Threshold",
            trigger_type=TriggerType.INSTITUTIONAL,
            leverage_score=91.0,
            outcome_shift=34.0,
            current_value=37.0,
            threshold_value=25.0,
            distance_to_threshold=12.0,
            affected_scenarios=["SCEN-A-BASELINE", "SCEN-B-CRISIS"],
            impact_magnitude=88.0,
            controllable=True,
            intervention_cost="Medium",
        ),
        TriggerPoint(
            trigger_id="TRG-002",
            label="Narrative Fracture Point",
            trigger_type=TriggerType.NARRATIVE,
            leverage_score=85.0,
            outcome_shift=28.0,
            current_value=38.0,    # narrative coherence
            threshold_value=25.0,  # where fragmentation goes non-linear
            distance_to_threshold=13.0,
            affected_scenarios=["SCEN-A-BASELINE", "SCEN-B-CRISIS", "SCEN-D-TRANSFORM"],
            impact_magnitude=82.0,
            controllable=True,
            intervention_cost="High",
        ),
        TriggerPoint(
            trigger_id="TRG-003",
            label="Economic Stress Cascade Threshold",
            trigger_type=TriggerType.ECONOMIC,
            leverage_score=78.0,
            outcome_shift=22.0,
            current_value=58.0,
            threshold_value=75.0,
            distance_to_threshold=17.0,
            affected_scenarios=["SCEN-B-CRISIS", "SCEN-C-STABLE"],
            impact_magnitude=74.0,
            controllable=False,
            intervention_cost="High",
        ),
        TriggerPoint(
            trigger_id="TRG-004",
            label="Information Clarity Restoration Window",
            trigger_type=TriggerType.NARRATIVE,
            leverage_score=72.0,
            outcome_shift=19.0,
            current_value=41.0,
            threshold_value=55.0,
            distance_to_threshold=14.0,
            affected_scenarios=["SCEN-C-STABLE"],
            impact_magnitude=68.0,
            controllable=True,
            intervention_cost="Low",
        ),
        TriggerPoint(
            trigger_id="TRG-005",
            label="Adversarial Campaign Activation",
            trigger_type=TriggerType.SOCIAL,
            leverage_score=69.0,
            outcome_shift=16.0,
            current_value=61.0,   # cognitive influence level
            threshold_value=75.0,
            distance_to_threshold=14.0,
            affected_scenarios=["SCEN-B-CRISIS", "SCEN-D-TRANSFORM"],
            impact_magnitude=71.0,
            controllable=False,
            intervention_cost="Unknown",
        ),
        TriggerPoint(
            trigger_id="TRG-006",
            label="Belief System Bifurcation Point",
            trigger_type=TriggerType.SOCIAL,
            leverage_score=64.0,
            outcome_shift=14.0,
            current_value=42.0,
            threshold_value=30.0,
            distance_to_threshold=12.0,
            affected_scenarios=["SCEN-A-BASELINE", "SCEN-B-CRISIS"],
            impact_magnitude=61.0,
            controllable=True,
            intervention_cost="High",
        ),
    ]
    for t in triggers:
        registry.trigger_points[t.trigger_id] = t

    # ── 5. Divergence Points ──────────────────────────────────────────────────

    divergences = [
        DivergencePoint(
            divergence_id="DIV-001",
            timestamp="2026-09-01",  # ~6 months out
            branch_count=3,
            branch_scenarios=["SCEN-A-BASELINE", "SCEN-B-CRISIS", "SCEN-C-STABLE"],
            divergence_speed="Medium",
            reversibility=55.0,
            primary_driver="Institutional trust trajectory",
            contributing_factors=[
                "Effectiveness of any launched interventions",
                "Economic shock probability window",
                "Narrative coherence trends",
            ],
            probability_spread=0.34,
        ),
        DivergencePoint(
            divergence_id="DIV-002",
            timestamp="2027-03-01",  # ~12 months out
            branch_count=2,
            branch_scenarios=["SCEN-A-BASELINE", "SCEN-B-CRISIS"],
            divergence_speed="Fast",
            reversibility=22.0,
            primary_driver="Feedback loop lock-in vs. disruption",
            contributing_factors=[
                "Whether compounding loops become self-sustaining",
                "External shock probability",
                "Leadership legitimacy events",
            ],
            probability_spread=0.51,
        ),
        DivergencePoint(
            divergence_id="DIV-003",
            timestamp="2028-03-01",  # ~24 months out
            branch_count=2,
            branch_scenarios=["SCEN-C-STABLE", "SCEN-D-TRANSFORM"],
            divergence_speed="Slow",
            reversibility=68.0,
            primary_driver="Institutional reform depth",
            contributing_factors=[
                "Depth of structural changes made",
                "Technological disruption timing",
                "New coordination model emergence",
            ],
            probability_spread=0.19,
        ),
    ]
    for d in divergences:
        registry.divergence_points[d.divergence_id] = d

    # ── 6. Stress Tests ───────────────────────────────────────────────────────

    stress_tests = [
        StressTestResult(
            test_id="RST-001-BLACKSWAN",
            test_type="Black Swan",
            stress_factors=[
                "Coordinated financial collapse (-30% markets)",
                "Major adversarial narrative campaign activation",
                "Simultaneous institutional failure",
            ],
            stress_magnitude=92.0,
            breaking_point=29.0,
            resilience_score=31.0,
            recovery_time_months=48,
            failure_cascade=[
                "Financial shock triggers economic contraction",
                "Economic stress amplifies social fracture",
                "Institutional trust collapses below threshold",
                "Adversarial actors exploit coordination vacuum",
                "Narrative environment becomes unrecoverable",
            ],
            systemic_vulnerabilities=[
                "No buffer in institutional trust (37.0, near threshold)",
                "Narrative coherence already near non-linear zone (38.0)",
                "Belief system instability near bifurcation",
                "Financial stability weak (44.0)",
            ],
            effective_dampers=[
                "Pre-positioned information integrity interventions",
                "Institutional continuity protocols",
                "Economic coordination mechanisms",
            ],
            ineffective_interventions=[
                "Post-crisis narrative control (too late)",
                "Trust-building after collapse threshold crossed",
            ],
        ),
        StressTestResult(
            test_id="RST-002-ADVERSARIAL",
            test_type="Adversarial Attack",
            stress_factors=[
                "Sustained adversarial narrative campaign",
                "Targeted institutional delegitimization",
                "Belief system manipulation at scale",
            ],
            stress_magnitude=75.0,
            breaking_point=None,  # System weakens but doesn't collapse
            resilience_score=48.0,
            recovery_time_months=24,
            failure_cascade=[
                "Adversarial narrative injection degrades information clarity",
                "Trust in institutions erodes faster than baseline",
                "Belief clusters harden into irreconcilable camps",
                "Coordination capacity collapses",
            ],
            systemic_vulnerabilities=[
                "Low information clarity (41.0) — easy to degrade further",
                "High cognitive influence susceptibility (61.0)",
                "Reality fracture already elevated (67.0)",
            ],
            effective_dampers=[
                "Pre-positioned AIDDS detection systems",
                "Rapid provenance verification (GTRVS)",
                "Belief system resilience interventions (CIBFS)",
            ],
            ineffective_interventions=[
                "Reactive counter-narrative campaigns",
                "Platform-level content removal",
            ],
        ),
        StressTestResult(
            test_id="RST-003-WORSTCASE",
            test_type="Worst-case",
            stress_factors=[
                "All trigger points crossed simultaneously",
                "Feedback loops at maximum amplification",
                "No intervention capacity remaining",
            ],
            stress_magnitude=100.0,
            breaking_point=15.0,
            resilience_score=12.0,
            recovery_time_months=96,
            failure_cascade=[
                "Institutional trust → 0",
                "Narrative coherence → non-linear collapse",
                "Economic system enters structural failure",
                "Belief systems bifurcate permanently",
                "Social coordination capacity lost",
                "System enters extended collapse phase",
            ],
            systemic_vulnerabilities=[
                "All current metrics already elevated risk",
                "No metric has buffer to absorb simultaneous shocks",
                "Feedback loops reinforce rather than dampen",
            ],
            effective_dampers=[
                "Pre-positioned interventions (BEFORE threshold crossing)",
                "Modular institutional design for recovery",
            ],
            ineffective_interventions=[
                "All reactive measures (too late post-collapse)",
            ],
        ),
    ]
    for st in stress_tests:
        registry.stress_test_results[st.test_id] = st

    # ── 7. Simulation Insights ────────────────────────────────────────────────

    insights = [
        SimulationInsight(
            insight_id="INS-001",
            insight_type="Inevitability",
            title="Crisis Phase Entry Within 18 Months (Baseline)",
            description=(
                "Under baseline trajectory (no major intervention), system crosses "
                "into Crisis phase with 91% probability within 15-20 months. "
                "The transition is driven by reinforcing feedback loops (IAI 73.8) "
                "that are already past the stabilization threshold."
            ),
            evidence=[
                "CDES: IAI 73.8 (High), Fragmentation phase",
                "CDES: System stability 4.2 (reinforcing loops dominant)",
                "CISS: Trust cohesion 47.0 and declining",
                "Simulation baseline: month 18 health drops to 44.8",
            ],
            importance=95.0,
            confidence=88.0,
            actionable=True,
            recommended_actions=[
                "Launch information integrity interventions within 6 months",
                "Prioritize institutional trust-rebuilding protocols",
                "Activate CISS non-coercive intervention stack",
            ],
        ),
        SimulationInsight(
            insight_id="INS-002",
            insight_type="Leverage",
            title="Institutional Trust is the Master Trigger",
            description=(
                "Institutional trust (current: 37.0) is 12 points from the "
                "threshold that triggers cascade failure across ALL other indicators. "
                "It has the highest leverage score (91.0) of any trigger point — "
                "small changes here flip entire scenario probability distributions."
            ),
            evidence=[
                "TRG-001: leverage score 91.0, 34% scenario shift",
                "All stress tests show institutional trust as first failure point",
                "CDES historical analog: Late Roman Republic trust collapse preceded cascade",
            ],
            importance=91.0,
            confidence=85.0,
            actionable=True,
            recommended_actions=[
                "Institutional accountability interventions (highest priority)",
                "Transparency reforms to arrest trust decline",
                "Public audit and verification frameworks",
            ],
        ),
        SimulationInsight(
            insight_id="INS-003",
            insight_type="Blind Spot",
            title="Fast-Fast Path: 6-Month Crisis Window",
            description=(
                "Scenario B (Crisis Acceleration, 28%) can reach collapse-level "
                "conditions in just 6 months via coordinated financial + narrative shock. "
                "Most planning assumes 12-24 month horizons — the fast path is "
                "systematically underweighted in conventional analysis."
            ),
            evidence=[
                "RST-001: Breaking point at CHI 29.0 under coordinated shock",
                "Simulation RUN-002: Health drops from 51.6 to 38.2 in 6 months",
                "Historical analog: 1923 Weimar hyperinflation (3-month collapse)",
            ],
            importance=82.0,
            confidence=71.0,
            actionable=True,
            recommended_actions=[
                "Pre-position rapid-response protocols for 6-month horizon",
                "Activate AIDDS adversarial monitoring for coordinated campaigns",
                "Build economic shock absorbers now (before threshold proximity)",
            ],
        ),
        SimulationInsight(
            insight_id="INS-004",
            insight_type="Pattern",
            title="Intervention Window is 4-6 Months",
            description=(
                "Scenario C (Stabilization, 18%) requires interventions to be "
                "effective before the DIV-001 divergence point (month 6). After that, "
                "feedback loops lock in and intervention cost increases by 3-5x while "
                "effectiveness drops by 60%."
            ),
            evidence=[
                "DIV-001: Major branching point at 2026-09-01 (6 months)",
                "Simulation RUN-003: Intervention must show effect by month 4",
                "Trigger TRG-004: Information clarity restoration window closing",
            ],
            importance=88.0,
            confidence=82.0,
            actionable=True,
            recommended_actions=[
                "Launch NCIL interventions within 60 days",
                "Target information clarity first (lowest cost, highest return)",
                "Measure effect by month 3, course-correct by month 4",
            ],
        ),
    ]
    for ins in insights:
        registry.insights[ins.insight_id] = ins

    # ── Finalize ──────────────────────────────────────────────────────────────
    registry.last_simulation_timestamp = "2026-03-22T00:00:00"
    registry.total_monte_carlo_runs = 2450  # sum of all simulation runs

    return registry
