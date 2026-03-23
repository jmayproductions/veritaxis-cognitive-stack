"""
smoke_rcces.py — Smoke tests for RCCES (Reality Convergence & Consensus Engineering System)
Module #67 — Veritaxis Cognitive Stack

43 tests across all 7 agents and the RCCESEngine.
"""

import pytest

from layer_2_intelligence.rcces import (
    RCCESEngine,
    RCCESConfig,
    ConvergenceAgent,
    BridgeAgent,
    ConsensusAgent,
    TransitionAgent,
    RiskAgent,
    StrategyAgent,
    OrchestratorAgent,
    # Schemas
    ConsensusSurface,
    BridgeNarrative,
    BridgeNarrativeViability,
    ConflictEscalationRisk,
    EscalationRisk,
    RiskAnalysis,
    ConvergenceAnalysis,
    BridgeAnalysis,
    ConsensusAnalysis,
    ConvergenceReport,
    ConvergencePathType,
)


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def two_groups():
    """Two maximally polarized belief clusters with one shared incentive."""
    return [
        {
            "id": "progressive",
            "beliefs": ["climate_real", "vaccines_safe"],
            "concerns": ["climate_crisis", "healthcare"],
            "incentives": ["clean_energy_jobs", "universal_healthcare"],
            "receptivity": 0.6,
            "openness": 0.5,
            "social_pressure": 0.4,
            "identity_threat": 0.5,
            "outgroup_hostility": 0.4,
            "emotional_temperature": 0.6,
        },
        {
            "id": "conservative",
            "beliefs": ["economy_first", "freedom_paramount"],
            "concerns": ["economy", "security"],
            "incentives": ["lower_taxes", "clean_energy_jobs"],   # ONE shared incentive
            "receptivity": 0.4,
            "openness": 0.4,
            "social_pressure": 0.6,
            "identity_threat": 0.7,
            "outgroup_hostility": 0.6,
            "emotional_temperature": 0.5,
        },
    ]


@pytest.fixture
def convergence_agent():
    return ConvergenceAgent()


@pytest.fixture
def bridge_agent():
    return BridgeAgent()


@pytest.fixture
def consensus_agent():
    return ConsensusAgent()


@pytest.fixture
def transition_agent():
    return TransitionAgent()


@pytest.fixture
def risk_agent():
    return RiskAgent()


@pytest.fixture
def strategy_agent():
    return StrategyAgent()


@pytest.fixture
def orchestrator():
    return OrchestratorAgent()


@pytest.fixture
def engine():
    return RCCESEngine()


def _run_all_agents(group_data, rfi_score=0.7):
    """Helper: run all RCCES agents and return all analysis outputs."""
    ca = ConsensusAgent()
    ba = BridgeAgent()
    conv_a = ConvergenceAgent()
    ta = TransitionAgent()
    ra = RiskAgent()
    sa = StrategyAgent()

    consensus = ca.analyze(group_data)
    bridge = ba.analyze(consensus.consensus_surfaces)

    ids = [g["id"] for g in group_data]
    inputs = []
    for i in range(len(ids)):
        for j in range(i + 1, len(ids)):
            pair_surface = next(
                (s for s in consensus.consensus_surfaces
                 if s.group_a_id == ids[i] and s.group_b_id == ids[j]),
                None,
            )
            crtg = 1.0 - (pair_surface.consensus_score if pair_surface else 0.5)
            inputs.append({
                "group_a": ids[i], "group_b": ids[j],
                "rfi": rfi_score, "crtg": crtg,
            })

    convergence = conv_a.analyze(inputs)
    transition = ta.analyze(group_data, "convergence")
    risk = ra.analyze(group_data)
    strategy = sa.recommend_strategy(convergence, bridge, consensus, risk)

    return convergence, bridge, consensus, transition, risk, strategy


# ---------------------------------------------------------------------------
# ConvergenceAgent — 6 tests
# ---------------------------------------------------------------------------

class TestConvergenceAgent:

    def test_compute_rcs_formula(self, convergence_agent):
        """RCS = 1 - (rfi + crtg) / 2"""
        rcs = convergence_agent.compute_rcs("a", "b", rfi_score=0.6, crtg_score=0.2)
        # 1 - (0.6 + 0.2) / 2 = 0.6
        assert rcs.rcs_score == pytest.approx(0.6, abs=0.001)
        assert rcs.rfi_component == pytest.approx(0.4, abs=0.001)   # 1 - 0.6
        assert rcs.crtg_component == pytest.approx(0.8, abs=0.001)  # 1 - 0.2
        assert rcs.group_a_id == "a"
        assert rcs.group_b_id == "b"

    def test_rcs_level_trivial(self, convergence_agent):
        """RCS ≥ 0.70 → trivial / DIRECT"""
        rcs = convergence_agent.compute_rcs("a", "b", rfi_score=0.1, crtg_score=0.1)
        # 1 - 0.1 = 0.9
        assert rcs.rcs_score >= 0.7
        assert rcs.alignment_difficulty == "trivial"
        assert rcs.convergence_path == ConvergencePathType.DIRECT

    def test_rcs_level_moderate(self, convergence_agent):
        """0.50 ≤ RCS < 0.70 → moderate / NARRATIVE_BRIDGE"""
        rcs = convergence_agent.compute_rcs("a", "b", rfi_score=0.5, crtg_score=0.4)
        # 1 - 0.45 = 0.55
        assert 0.5 <= rcs.rcs_score < 0.7
        assert rcs.alignment_difficulty == "moderate"
        assert rcs.convergence_path == ConvergencePathType.NARRATIVE_BRIDGE

    def test_rcs_level_hard(self, convergence_agent):
        """0.30 ≤ RCS < 0.50 → hard / MEDIATED"""
        rcs = convergence_agent.compute_rcs("a", "b", rfi_score=0.7, crtg_score=0.5)
        # 1 - 0.6 = 0.4
        assert 0.3 <= rcs.rcs_score < 0.5
        assert rcs.alignment_difficulty == "hard"
        assert rcs.convergence_path == ConvergencePathType.MEDIATED

    def test_rcs_level_extreme(self, convergence_agent):
        """RCS < 0.30 → extreme / IMPOSSIBLE"""
        rcs = convergence_agent.compute_rcs("a", "b", rfi_score=0.8, crtg_score=0.9)
        # 1 - 0.85 = 0.15
        assert rcs.rcs_score < 0.3
        assert rcs.alignment_difficulty == "extreme"
        assert rcs.convergence_path == ConvergencePathType.IMPOSSIBLE

    def test_analyze_pairwise(self, convergence_agent):
        """analyze() produces correct pairwise count, average, and paths dict."""
        inputs = [
            {"group_a": "left", "group_b": "right", "rfi": 0.7, "crtg": 0.6},
        ]
        analysis = convergence_agent.analyze(inputs)
        assert len(analysis.pairwise_rcs) == 1
        # RCS = 1 - (0.7 + 0.6) / 2 = 0.35
        assert analysis.average_rcs == pytest.approx(0.35, abs=0.001)
        assert analysis.best_convergence_pair == ("left", "right")
        assert "left|right" in analysis.convergence_paths


# ---------------------------------------------------------------------------
# BridgeAgent — 6 tests
# ---------------------------------------------------------------------------

class TestBridgeAgent:

    def test_compute_bnv_formula(self, bridge_agent):
        """BNV = (SharedValues + EmotionalNeutrality + TrustOverlap) / 3"""
        bnv = bridge_agent.compute_bnv(0.6, 0.8, 0.4)
        assert bnv.bnv_score == pytest.approx((0.6 + 0.8 + 0.4) / 3, abs=0.001)
        assert bnv.shared_values == 0.6
        assert bnv.emotional_neutrality == 0.8
        assert bnv.trust_overlap == 0.4

    def test_bnv_viable_true(self, bridge_agent):
        """BNV ≥ 0.5 → viable = True"""
        bnv = bridge_agent.compute_bnv(0.8, 0.7, 0.6)   # avg = 0.7
        assert bnv.viable is True

    def test_bnv_viable_false(self, bridge_agent):
        """BNV < 0.5 → viable = False"""
        bnv = bridge_agent.compute_bnv(0.2, 0.3, 0.1)   # avg = 0.2
        assert bnv.viable is False

    def test_build_narrative_with_anchor(self, bridge_agent):
        """Narrative references shared anchor points when they exist."""
        narrative = bridge_agent.build_narrative(
            "a", "b",
            shared_facts=["free_speech"],
            shared_concerns=["jobs"],
            shared_incentives=["prosperity"],
            shared_values=0.7,
        )
        assert narrative.group_a_id == "a"
        assert narrative.group_b_id == "b"
        assert len(narrative.anchor_points) > 0
        assert "free_speech" in narrative.anchor_points or "jobs" in narrative.anchor_points
        assert len(narrative.narrative_text) > 0

    def test_build_narrative_no_overlap(self, bridge_agent):
        """Narrative uses fallback text when no shared ground exists."""
        narrative = bridge_agent.build_narrative(
            "a", "b",
            shared_facts=[],
            shared_concerns=[],
            shared_incentives=[],
            shared_values=0.1,
        )
        assert len(narrative.anchor_points) == 0
        assert "stability" in narrative.narrative_text or "progress" in narrative.narrative_text

    def test_analyze_from_surfaces(self, bridge_agent):
        """analyze() generates a narrative for each consensus surface."""
        surface = ConsensusSurface(
            group_a_id="a", group_b_id="b",
            shared_facts=["democracy_matters"],
            shared_concerns=["economic_stability"],
            shared_incentives=["job_security"],
            consensus_score=0.5,
        )
        analysis = bridge_agent.analyze([surface])
        assert len(analysis.narratives) == 1
        assert analysis.best_narrative is not None
        # consensus_score=0.5 → shared_values=1.0; 3 shared items → trust=0.6; bnv=0.73 → viable
        assert analysis.viable_narratives == 1


# ---------------------------------------------------------------------------
# ConsensusAgent — 5 tests
# ---------------------------------------------------------------------------

class TestConsensusAgent:

    def test_find_consensus_shared_facts(self, consensus_agent):
        """Shared beliefs appear in shared_facts."""
        surface = consensus_agent.find_consensus(
            "a", "b",
            beliefs_a=["free_speech", "lower_taxes"],
            beliefs_b=["free_speech", "gun_rights"],
            concerns_a=["economy"],
            concerns_b=["safety"],
            incentives_a=["jobs"],
            incentives_b=["security"],
        )
        assert "free_speech" in surface.shared_facts
        assert surface.consensus_score > 0.0

    def test_find_consensus_shared_incentives(self, consensus_agent):
        """Shared incentives appear in shared_incentives even without fact overlap."""
        surface = consensus_agent.find_consensus(
            "a", "b",
            beliefs_a=["vaccines_ok"],
            beliefs_b=["economy_matters"],
            concerns_a=["health"],
            concerns_b=["taxes"],
            incentives_a=["good_jobs", "stability"],
            incentives_b=["good_jobs", "lower_cost"],
        )
        assert "good_jobs" in surface.shared_incentives
        assert surface.consensus_score > 0.0

    def test_find_consensus_no_overlap_score_zero(self, consensus_agent):
        """consensus_score == 0.0 when nothing is shared."""
        surface = consensus_agent.find_consensus(
            "a", "b",
            beliefs_a=["x"], beliefs_b=["y"],
            concerns_a=["z"], concerns_b=["w"],
            incentives_a=["aa"], incentives_b=["bb"],
        )
        assert surface.consensus_score == 0.0
        assert len(surface.shared_facts) == 0
        assert len(surface.shared_concerns) == 0
        assert len(surface.shared_incentives) == 0

    def test_analyze_pairwise_count(self, consensus_agent, two_groups):
        """2 groups → 1 pairwise consensus surface."""
        analysis = consensus_agent.analyze(two_groups)
        assert len(analysis.consensus_surfaces) == 1
        assert analysis.consensus_surfaces[0].group_a_id == "progressive"
        assert analysis.consensus_surfaces[0].group_b_id == "conservative"

    def test_analyze_global_topics_populated(self, consensus_agent):
        """Global consensus topics populated when shared ground exists."""
        groups = [
            {"id": "a", "beliefs": [], "concerns": ["economy"], "incentives": ["good_jobs"]},
            {"id": "b", "beliefs": [], "concerns": ["economy"], "incentives": ["good_jobs"]},
        ]
        analysis = consensus_agent.analyze(groups)
        # "economy" and "good_jobs" are fully shared → should appear in global topics
        assert len(analysis.global_consensus_topics) > 0
        all_topics = analysis.global_consensus_topics
        assert "economy" in all_topics or "good_jobs" in all_topics


# ---------------------------------------------------------------------------
# TransitionAgent — 5 tests
# ---------------------------------------------------------------------------

class TestTransitionAgent:

    def test_compute_btp_formula(self, transition_agent):
        """BTP = base * (1 - resistance), base=(r+o)/2, resistance=(sp+cn)/2"""
        btp = transition_agent.compute_btp("g1", "belief", 0.8, 0.6, 0.2, 0.2)
        base = (0.8 + 0.6) / 2.0       # 0.70
        resistance = (0.2 + 0.2) / 2.0  # 0.20
        expected = base * (1.0 - resistance)  # 0.70 * 0.80 = 0.56
        assert btp.transition_probability == pytest.approx(expected, abs=0.001)
        assert btp.group_id == "g1"
        assert btp.target_belief == "belief"

    def test_btp_window_immediate(self, transition_agent):
        """BTP ≥ 0.70 → transition_window = 'immediate'"""
        btp = transition_agent.compute_btp("g1", "b", 0.9, 0.9, 0.1, 0.1)
        # base=0.9, resistance=0.1, btp = 0.9 * 0.9 = 0.81 ≥ 0.70
        assert btp.transition_probability >= 0.70
        assert btp.transition_window == "immediate"

    def test_btp_window_unlikely(self, transition_agent):
        """BTP < 0.30 → transition_window = 'unlikely'"""
        btp = transition_agent.compute_btp("g1", "b", 0.1, 0.1, 0.9, 0.9)
        # base=0.1, resistance=0.9, btp = 0.1 * 0.1 = 0.01
        assert btp.transition_probability < 0.30
        assert btp.transition_window == "unlikely"

    def test_btp_resistance_factors(self, transition_agent):
        """High social_pressure → resistance factor appended."""
        btp = transition_agent.compute_btp("g1", "b", 0.5, 0.5, 0.9, 0.8)
        assert "in_group_social_pressure" in btp.resistance_factors

    def test_analyze_most_receptive(self, transition_agent, two_groups):
        """analyze() identifies the most receptive group correctly."""
        analysis = transition_agent.analyze(two_groups, "convergence")
        assert analysis.most_receptive_group in ["progressive", "conservative"]
        assert analysis.least_receptive_group in ["progressive", "conservative"]
        assert analysis.most_receptive_group != analysis.least_receptive_group
        # Progressive has higher receptivity (0.6 vs 0.4)
        assert analysis.most_receptive_group == "progressive"


# ---------------------------------------------------------------------------
# RiskAgent — 5 tests
# ---------------------------------------------------------------------------

class TestRiskAgent:

    def test_compute_cer_formula(self, risk_agent):
        """CER = (identity_threat + outgroup_hostility + emotional_temp + narrative_dissonance) / 4"""
        cer = risk_agent.compute_cer("g1", 0.8, 0.6, 0.7, 0.5)
        expected = (0.8 + 0.6 + 0.7 + 0.5) / 4.0  # 2.6 / 4 = 0.65
        assert cer.escalation_risk == pytest.approx(expected, abs=0.001)
        assert cer.identity_threat_score == 0.8

    def test_cer_level_critical(self, risk_agent):
        """CER ≥ 0.80 → CRITICAL"""
        cer = risk_agent.compute_cer("g1", 1.0, 0.9, 0.9, 0.8)
        # (1.0 + 0.9 + 0.9 + 0.8) / 4 = 0.9
        assert cer.escalation_risk >= 0.80
        assert cer.risk_level == EscalationRisk.CRITICAL

    def test_cer_level_low(self, risk_agent):
        """CER < 0.40 → LOW"""
        cer = risk_agent.compute_cer("g1", 0.1, 0.2, 0.3, 0.2)
        # (0.1 + 0.2 + 0.3 + 0.2) / 4 = 0.2
        assert cer.escalation_risk < 0.40
        assert cer.risk_level == EscalationRisk.LOW

    def test_cer_trigger_factors(self, risk_agent):
        """Trigger factors are populated for inputs > 0.6."""
        cer = risk_agent.compute_cer("g1", 0.9, 0.8, 0.7, 0.3)
        assert "identity_threat" in cer.trigger_factors
        assert "outgroup_hostility" in cer.trigger_factors
        assert "high_emotional_temperature" in cer.trigger_factors
        assert "narrative_dissonance" not in cer.trigger_factors  # 0.3 ≤ 0.6

    def test_analyze_highest_risk_group(self, risk_agent, two_groups):
        """analyze() identifies the highest-risk group."""
        analysis = risk_agent.analyze(two_groups)
        assert analysis.highest_risk_group in ["progressive", "conservative"]
        # Conservative has identity_threat=0.7, outgroup_hostility=0.6 → higher CER
        assert analysis.highest_risk_group == "conservative"
        assert 0.0 <= analysis.overall_escalation_risk <= 1.0


# ---------------------------------------------------------------------------
# StrategyAgent — 4 tests
# ---------------------------------------------------------------------------

class TestStrategyAgent:

    def test_strategy_de_escalation_when_high_risk(self, strategy_agent):
        """overall_risk ≥ 0.70 → de_escalation_first (top priority)"""
        cer = ConflictEscalationRisk("g1", 0.85, EscalationRisk.CRITICAL, 0.9)
        risk = RiskAnalysis({"g1": cer}, "g1", 0.85)
        convergence = ConvergenceAnalysis([], 0.3, None, {})
        bridge = BridgeAnalysis([], 0, None)
        consensus = ConsensusAnalysis([], [], 0.1)

        strategy = strategy_agent.recommend_strategy(convergence, bridge, consensus, risk)
        assert strategy.recommended_strategy == "de_escalation_first"
        assert strategy.estimated_difficulty == "critical"

    def test_strategy_consensus_first(self, strategy_agent):
        """avg_consensus > 0.40, risk < 0.70 → consensus_first"""
        cer = ConflictEscalationRisk("g1", 0.3, EscalationRisk.LOW, 0.2)
        risk = RiskAnalysis({"g1": cer}, "g1", 0.3)
        convergence = ConvergenceAnalysis([], 0.5, None, {})
        bridge = BridgeAnalysis([], 0, None)
        consensus = ConsensusAnalysis([], ["jobs", "housing"], 0.5)

        strategy = strategy_agent.recommend_strategy(convergence, bridge, consensus, risk)
        assert strategy.recommended_strategy == "consensus_first"

    def test_strategy_narrative_bridge(self, strategy_agent):
        """viable_bridges > 0, consensus ≤ 0.4, risk < 0.70 → narrative_bridge"""
        cer = ConflictEscalationRisk("g1", 0.3, EscalationRisk.LOW, 0.2)
        risk = RiskAnalysis({"g1": cer}, "g1", 0.3)
        convergence = ConvergenceAnalysis([], 0.4, None, {})
        bnv = BridgeNarrativeViability(0.8, 0.7, 0.9, 0.8, True)
        narrative = BridgeNarrative("a", "b", "Bridge text here.", bnv)
        bridge = BridgeAnalysis([narrative], 1, "Bridge text here.")
        consensus = ConsensusAnalysis([], [], 0.2)  # ≤ 0.4 → won't trigger consensus_first

        strategy = strategy_agent.recommend_strategy(convergence, bridge, consensus, risk)
        assert strategy.recommended_strategy == "narrative_bridge"

    def test_strategy_long_term_fallback(self, strategy_agent):
        """No viable path → long_term_exposure"""
        cer = ConflictEscalationRisk("g1", 0.3, EscalationRisk.LOW, 0.2)
        risk = RiskAnalysis({"g1": cer}, "g1", 0.3)
        convergence = ConvergenceAnalysis([], 0.2, None, {})  # avg_rcs < 0.5
        bridge = BridgeAnalysis([], 0, None)
        consensus = ConsensusAnalysis([], [], 0.1)  # ≤ 0.4

        strategy = strategy_agent.recommend_strategy(convergence, bridge, consensus, risk)
        assert strategy.recommended_strategy == "long_term_exposure"
        assert strategy.estimated_difficulty == "extreme"
        assert len(strategy.priority_actions) >= 1


# ---------------------------------------------------------------------------
# OrchestratorAgent — 4 tests
# ---------------------------------------------------------------------------

class TestOrchestratorAgent:

    def test_synthesize_returns_report(self, orchestrator, two_groups):
        """synthesize() returns a valid ConvergenceReport."""
        conv, bridge, consensus, transition, risk, strategy = _run_all_agents(two_groups)
        report = orchestrator.synthesize(
            "political polarization", conv, bridge, consensus, transition, risk, strategy
        )
        assert isinstance(report, ConvergenceReport)
        assert report.query == "political polarization"

    def test_report_rcs_in_valid_range(self, orchestrator, two_groups):
        """overall_rcs is clamped to 0.0–1.0."""
        conv, bridge, consensus, transition, risk, strategy = _run_all_agents(two_groups)
        report = orchestrator.synthesize("test", conv, bridge, consensus, transition, risk, strategy)
        assert 0.0 <= report.overall_rcs <= 1.0

    def test_report_feasibility_valid_value(self, orchestrator, two_groups):
        """convergence_feasibility is one of the four valid strings."""
        conv, bridge, consensus, transition, risk, strategy = _run_all_agents(two_groups)
        report = orchestrator.synthesize("test", conv, bridge, consensus, transition, risk, strategy)
        assert report.convergence_feasibility in ["high", "moderate", "low", "critical"]

    def test_report_findings_populated(self, orchestrator, two_groups):
        """top_findings and convergence_roadmap are non-empty."""
        conv, bridge, consensus, transition, risk, strategy = _run_all_agents(two_groups)
        report = orchestrator.synthesize("test", conv, bridge, consensus, transition, risk, strategy)
        assert len(report.top_findings) >= 1
        assert len(report.convergence_roadmap) >= 1
        assert report.timestamp  # ISO string


# ---------------------------------------------------------------------------
# RCCESEngine — 8 tests
# ---------------------------------------------------------------------------

class TestRCCESEngine:

    def test_init_default(self):
        """Engine initialises with default config."""
        eng = RCCESEngine()
        assert eng.config.convergence_threshold == 0.5
        assert eng.config.enable_risk_analysis is True

    def test_init_custom_config(self):
        """Engine accepts a custom RCCESConfig."""
        cfg = RCCESConfig(convergence_threshold=0.3, enable_bridge_generation=False)
        eng = RCCESEngine(config=cfg)
        assert eng.config.convergence_threshold == 0.3
        assert eng.config.enable_bridge_generation is False

    def test_convergence_plan_returns_report(self, engine, two_groups):
        """convergence_plan() returns a ConvergenceReport instance."""
        report = engine.convergence_plan("climate vs economy", two_groups)
        assert isinstance(report, ConvergenceReport)

    def test_convergence_plan_rcs_valid(self, engine, two_groups):
        """overall_rcs is in [0.0, 1.0]."""
        report = engine.convergence_plan("test query", two_groups)
        assert 0.0 <= report.overall_rcs <= 1.0

    def test_convergence_plan_two_groups_one_pair(self, engine, two_groups):
        """2 groups → exactly 1 pairwise RCS analysis."""
        report = engine.convergence_plan("polarization", two_groups)
        assert len(report.convergence.pairwise_rcs) == 1

    def test_convergence_plan_feasibility_string(self, engine, two_groups):
        """convergence_feasibility is always a valid string."""
        report = engine.convergence_plan("test", two_groups)
        assert report.convergence_feasibility in ["high", "moderate", "low", "critical"]

    def test_quick_plan_keys(self, engine):
        """quick_plan() returns a dict with all expected keys."""
        result = engine.quick_plan(
            "free speech debate",
            ["free expression is absolute", "hate speech should be protected"],
            ["hate speech causes harm", "regulation needed", "balance required"]
        )
        for key in ["query", "rcs_score", "rcs_display", "feasibility", "strategy", "top_findings"]:
            assert key in result

    def test_quick_plan_range(self, engine):
        """quick_plan() rcs_score in [0.0, 1.0] and rcs_display in [0, 100]."""
        result = engine.quick_plan(
            "climate debate",
            ["climate change is real", "humans are causing it"],
            ["climate change is natural", "policies hurt the economy"]
        )
        assert 0.0 <= result["rcs_score"] <= 1.0
        assert 0.0 <= result["rcs_display"] <= 100.0
        assert result["feasibility"] in ["high", "moderate", "low", "critical"]
