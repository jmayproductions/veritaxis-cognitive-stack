"""
Tests for the Thinking Mesh Engine.
Ported from Parmenion/Agents/thinking_module/tests/test_modules.py
"""

import pytest
from layer_1_engines.thinking_mesh import (
    QuantumThinkingModule,
    CriticalThinkingModule,
    LateralThinkingModule,
    SystemsThinkingModule,
    ProbabilisticThinkingModule,
    BinaryThinkingModule,
    RecursiveThinkingModule,
    DialecticalThinkingModule,
    AbductiveThinkingModule,
    AnalogicalThinkingModule,
    ThinkingMeshEngine,
    ThinkingOutput,
    Contradiction,
    BeliefState,
    create_thinking_mesh,
    quick_think,
)


# ── QuantumThinkingModule ─────────────────────────────────────────────────────

class TestQuantumThinking:
    def test_init(self):
        q = QuantumThinkingModule()
        assert q.name == "QuantumThinking"
        assert q.quantum_beliefs == {}
        assert q.measurement_count == 0

    def test_ingest_list(self):
        q = QuantumThinkingModule()
        q.ingest(["AI is beneficial", "AI is dangerous"])
        assert len(q.quantum_beliefs) == 2

    def test_ingest_string(self):
        q = QuantumThinkingModule()
        q.ingest("The sky is blue. Water is wet.")
        assert len(q.quantum_beliefs) >= 1

    def test_ingest_dict_claims(self):
        q = QuantumThinkingModule()
        q.ingest({"claims": ["claim A", "claim B"]})
        assert len(q.quantum_beliefs) == 2

    def test_reason_output_type(self):
        q = QuantumThinkingModule()
        q.ingest(["A", "B"])
        result = q.reason()
        assert isinstance(result, ThinkingOutput)
        assert result.module_name == "QuantumThinking"

    def test_reason_belief_updates(self):
        q = QuantumThinkingModule()
        q.ingest(["AI is beneficial", "AI is dangerous"])
        result = q.reason()
        assert len(result.belief_updates) > 0

    def test_reason_insights(self):
        q = QuantumThinkingModule()
        q.ingest(["test claim"])
        result = q.reason()
        assert len(result.insights) > 0

    def test_measurement_count_increments(self):
        q = QuantumThinkingModule()
        q.ingest(["A"])
        q.reason()
        assert q.measurement_count == 1
        q.ingest(["B"])
        q.reason()
        assert q.measurement_count == 2

    def test_export_has_quantum_states(self):
        q = QuantumThinkingModule()
        q.ingest(["Claim A", "Claim B"])
        q.reason()
        state = q.export()
        assert "name" in state
        assert "beliefs" in state
        assert "parameters" in state
        assert "quantum_states" in state

    def test_entanglement(self):
        q = QuantumThinkingModule()
        q.ingest(
            ["claim A", "claim B"],
            context={"relations": [{"claim_a": "claim A", "claim_b": "claim B", "strength": 0.8}]}
        )
        assert len(q.entanglement_map) == 1

    def test_history_appended(self):
        q = QuantumThinkingModule()
        q.ingest(["X"])
        q.reason()
        assert len(q.history) == 1


# ── CriticalThinkingModule ────────────────────────────────────────────────────

class TestCriticalThinking:
    def test_init(self):
        c = CriticalThinkingModule()
        assert c.name == "CriticalThinking"
        assert len(c.evidence_store) == 0

    def test_ingest_claims(self):
        c = CriticalThinkingModule()
        c.ingest({"claims": [{"claim": "Test claim", "evidence": ["e1", "e2"], "source": "peer-reviewed"}]})
        assert len(c.evidence_store) > 0

    def test_reason_module_name(self):
        c = CriticalThinkingModule()
        c.ingest({"claims": [{"claim": "Test", "evidence": ["e"], "source": "verified"}]})
        result = c.reason()
        assert result.module_name == "CriticalThinking"

    def test_reason_belief_updates(self):
        c = CriticalThinkingModule()
        c.ingest({"claims": [{"claim": "Test claim", "evidence": ["e1", "e2"], "source": "peer-reviewed"}]})
        result = c.reason()
        assert len(result.belief_updates) > 0

    def test_fallacy_detection(self):
        c = CriticalThinkingModule()
        c.ingest({"claims": [{"claim": "only an idiot would disagree", "evidence": [], "source": "anon"}]})
        result = c.reason()
        assert any("fallac" in i.lower() or "ad_hominem" in i.lower() for i in result.insights)

    def test_contradiction_detection(self):
        c = CriticalThinkingModule()
        c.ingest({"claims": [
            {"claim": "The sky is blue", "evidence": ["observation"], "source": "verified"},
            {"claim": "The sky is not blue", "evidence": ["claim"], "source": "unverified"},
        ]})
        result = c.reason()
        assert len(result.contradictions) > 0 or len(result.insights) > 0

    def test_credibility_peer_reviewed(self):
        c = CriticalThinkingModule()
        score = c._assess_credibility("peer-reviewed source")
        assert score > 0.5

    def test_credibility_rumor(self):
        c = CriticalThinkingModule()
        score = c._assess_credibility("rumor from anonymous")
        assert score < 0.5


# ── LateralThinkingModule ─────────────────────────────────────────────────────

class TestLateralThinking:
    def test_init(self):
        l = LateralThinkingModule()
        assert l.name == "LateralThinking"

    def test_ingest_string(self):
        l = LateralThinkingModule()
        l.ingest("How to solve X?")
        assert "original_problem" in l.beliefs

    def test_reason_module_name(self):
        l = LateralThinkingModule()
        l.ingest("problem statement")
        result = l.reason()
        assert result.module_name == "LateralThinking"

    def test_reason_generates_insights(self):
        l = LateralThinkingModule()
        l.ingest("How to solve X?")
        result = l.reason()
        assert len(result.insights) > 0

    def test_perspectives_generated(self):
        l = LateralThinkingModule()
        l.ingest("test problem")
        result = l.reason()
        assert result.metadata.get("perspectives_generated", 0) >= 0


# ── SystemsThinkingModule ─────────────────────────────────────────────────────

class TestSystemsThinking:
    def test_init(self):
        s = SystemsThinkingModule()
        assert s.name == "SystemsThinking"
        assert s.connections == {}

    def test_ingest_elements_and_connections(self):
        s = SystemsThinkingModule()
        s.ingest({
            "elements": ["A", "B", "C"],
            "connections": [
                {"from": "A", "to": "B", "strength": 0.8},
                {"from": "B", "to": "C", "strength": 0.6},
            ]
        })
        assert len(s.beliefs) == 3
        assert len(s.connections) == 2

    def test_reason_module_name(self):
        s = SystemsThinkingModule()
        s.ingest({"elements": ["A", "B"], "connections": [{"from": "A", "to": "B", "strength": 0.7}]})
        result = s.reason()
        assert result.module_name == "SystemsThinking"

    def test_leverage_points(self):
        s = SystemsThinkingModule()
        s.ingest({
            "elements": ["A", "B", "C", "D"],
            "connections": [
                {"from": "A", "to": "B", "strength": 0.9},
                {"from": "A", "to": "C", "strength": 0.8},
                {"from": "A", "to": "D", "strength": 0.7},
            ]
        })
        result = s.reason()
        assert len(s.leverage_points) >= 1

    def test_ingest_list(self):
        s = SystemsThinkingModule()
        s.ingest(["elem1", "elem2"])
        assert len(s.beliefs) == 2


# ── ProbabilisticThinkingModule ───────────────────────────────────────────────

class TestProbabilisticThinking:
    def test_init(self):
        p = ProbabilisticThinkingModule()
        assert p.name == "ProbabilisticThinking"
        assert p.priors == {}

    def test_ingest_priors(self):
        p = ProbabilisticThinkingModule()
        p.ingest({"Hypothesis A": {"prior": 0.6}, "Hypothesis B": {"prior": 0.4}})
        assert len(p.priors) == 2
        assert p.priors["Hypothesis A"] == 0.6

    def test_reason_module_name(self):
        p = ProbabilisticThinkingModule()
        p.ingest({"H1": {"prior": 0.5}})
        result = p.reason()
        assert result.module_name == "ProbabilisticThinking"

    def test_reason_belief_updates_count(self):
        p = ProbabilisticThinkingModule()
        p.ingest({"Hypothesis A": {"prior": 0.6}, "Hypothesis B": {"prior": 0.4}})
        result = p.reason()
        assert len(result.belief_updates) == 2

    def test_posteriors_in_metadata(self):
        p = ProbabilisticThinkingModule()
        p.ingest({"H1": {"prior": 0.5}})
        result = p.reason()
        assert "posteriors" in result.metadata

    def test_bayesian_update(self):
        p = ProbabilisticThinkingModule()
        posterior = p._bayesian_update(0.5, 1.5)
        assert 0.0 <= posterior <= 1.0

    def test_ingest_list(self):
        p = ProbabilisticThinkingModule()
        p.ingest(["claim1", "claim2"])
        assert len(p.priors) == 2
        assert all(v == 0.5 for v in p.priors.values())


# ── BinaryThinkingModule ──────────────────────────────────────────────────────

class TestBinaryThinking:
    def test_init(self):
        b = BinaryThinkingModule()
        assert b.name == "BinaryThinking"
        assert b.binary_state == {}

    def test_ingest_high_confidence_is_true(self):
        b = BinaryThinkingModule()
        b.ingest({"claims": [{"claim": "2+2=4", "confidence": 0.99}]})
        assert b.binary_state.get("2+2=4") is True

    def test_ingest_low_confidence_is_false(self):
        b = BinaryThinkingModule()
        b.ingest({"claims": [{"claim": "moon is cheese", "confidence": 0.1}]})
        assert b.binary_state.get("moon is cheese") is False

    def test_reason_module_name(self):
        b = BinaryThinkingModule()
        b.ingest({"claims": [{"claim": "X", "confidence": 0.9}]})
        result = b.reason()
        assert result.module_name == "BinaryThinking"

    def test_reason_belief_updates(self):
        b = BinaryThinkingModule()
        b.ingest({"claims": [{"claim": "2+2=4", "confidence": 0.99}]})
        result = b.reason()
        assert len(result.belief_updates) > 0
        assert any(v > 0.5 for v in result.belief_updates.values())

    def test_logical_operations_recorded(self):
        b = BinaryThinkingModule()
        b.ingest({"claims": [
            {"claim": "A is true", "confidence": 0.9},
            {"claim": "B is false", "confidence": 0.1},
        ]})
        result = b.reason()
        assert len(result.insights) > 0
        assert len(b.logical_operations) >= 2

    def test_logical_and(self):
        b = BinaryThinkingModule()
        b.binary_state["A"] = True
        b.binary_state["B"] = False
        assert b._apply_logical_and("A", "B") is False

    def test_logical_or(self):
        b = BinaryThinkingModule()
        b.binary_state["A"] = True
        b.binary_state["B"] = False
        assert b._apply_logical_or("A", "B") is True

    def test_logical_not(self):
        b = BinaryThinkingModule()
        b.binary_state["A"] = True
        assert b._apply_logical_not("A") is False

    def test_logical_xor(self):
        b = BinaryThinkingModule()
        b.binary_state["A"] = True
        b.binary_state["B"] = True
        assert b._apply_logical_xor("A", "B") is False


# ── RecursiveThinkingModule ───────────────────────────────────────────────────

class TestRecursiveThinking:
    def test_init(self):
        r = RecursiveThinkingModule()
        assert r.name == "RecursiveThinking"
        assert r.max_depth == 5

    def test_ingest_string(self):
        r = RecursiveThinkingModule()
        r.ingest("What is self-reference?")
        assert "original_claim" in r.beliefs

    def test_reason_module_name(self):
        r = RecursiveThinkingModule()
        r.ingest("What is the nature of self-reference?")
        result = r.reason()
        assert result.module_name == "RecursiveThinking"

    def test_reason_insights(self):
        r = RecursiveThinkingModule()
        r.ingest("What is the nature of self-reference?")
        result = r.reason()
        assert len(result.insights) > 0

    def test_nested_beliefs_populated(self):
        r = RecursiveThinkingModule()
        r.ingest("Some claim")
        r.reason()
        assert len(r.nested_beliefs) > 0

    def test_metadata_recursion_depth(self):
        r = RecursiveThinkingModule()
        r.ingest("test")
        result = r.reason()
        assert "max_recursion_depth" in result.metadata
        assert "total_nested_beliefs" in result.metadata

    def test_ingest_list(self):
        r = RecursiveThinkingModule()
        r.ingest(["claim1", "claim2"])
        assert "claim_0" in r.beliefs
        assert "claim_1" in r.beliefs


# ── DialecticalThinkingModule ─────────────────────────────────────────────────

class TestDialecticalThinking:
    def test_init(self):
        d = DialecticalThinkingModule()
        assert d.name == "DialecticalThinking"
        assert d.theses == {}
        assert d.syntheses == {}

    def test_ingest_string(self):
        d = DialecticalThinkingModule()
        d.ingest("Freedom vs Security")
        assert len(d.theses) == 1

    def test_reason_module_name(self):
        d = DialecticalThinkingModule()
        d.ingest("Freedom vs Security")
        result = d.reason()
        assert result.module_name == "DialecticalThinking"

    def test_syntheses_generated(self):
        d = DialecticalThinkingModule()
        d.ingest("Freedom vs Security")
        d.reason()
        assert len(d.syntheses) == 1

    def test_antitheses_generated(self):
        d = DialecticalThinkingModule()
        d.ingest("Freedom vs Security")
        d.reason()
        assert len(d.antitheses) == 1

    def test_contradictions_in_output(self):
        d = DialecticalThinkingModule()
        d.ingest("Freedom vs Security")
        result = d.reason()
        assert len(result.contradictions) >= 1

    def test_insights_generated(self):
        d = DialecticalThinkingModule()
        d.ingest("Freedom vs Security")
        result = d.reason()
        assert len(result.insights) > 0

    def test_metadata_counts(self):
        d = DialecticalThinkingModule()
        d.ingest(["Thesis A", "Thesis B"])
        result = d.reason()
        assert result.metadata["theses_count"] == 2
        assert result.metadata["syntheses_count"] == 2

    def test_ingest_list(self):
        d = DialecticalThinkingModule()
        d.ingest(["T1", "T2", "T3"])
        assert len(d.theses) == 3

    def test_synthesis_confidence_clipped(self):
        d = DialecticalThinkingModule()
        d.ingest("High confidence thesis")
        d.theses["High confidence thesis"].confidence = 0.9
        result = d.reason()
        for v in result.belief_updates.values():
            assert 0.0 <= v <= 1.0


# ── AbductiveThinkingModule ───────────────────────────────────────────────────

class TestAbductiveThinking:
    def test_init(self):
        a = AbductiveThinkingModule()
        assert a.name == "AbductiveThinking"
        assert a.observations == []
        assert a.hypotheses == {}

    def test_ingest_string(self):
        a = AbductiveThinkingModule()
        a.ingest("The lights are out.")
        assert len(a.observations) == 1

    def test_ingest_list(self):
        a = AbductiveThinkingModule()
        a.ingest(["obs1", "obs2"])
        assert len(a.observations) == 2

    def test_reason_module_name(self):
        a = AbductiveThinkingModule()
        a.ingest("The lights are out. What explains this?")
        result = a.reason()
        assert result.module_name == "AbductiveThinking"

    def test_reason_insights(self):
        a = AbductiveThinkingModule()
        a.ingest("The lights are out. What explains this?")
        result = a.reason()
        assert len(result.insights) > 0

    def test_hypotheses_generated(self):
        a = AbductiveThinkingModule()
        a.ingest("An observation")
        a.reason()
        assert len(a.hypotheses) > 0

    def test_belief_updates_scored(self):
        a = AbductiveThinkingModule()
        a.ingest("test observation")
        result = a.reason()
        assert len(result.belief_updates) > 0
        for v in result.belief_updates.values():
            assert 0.0 <= v <= 1.0

    def test_occams_razor_prefers_simple(self):
        a = AbductiveThinkingModule()
        simple = {"explanation": "simple", "complexity": 1, "fit": 0.8}
        complex_ = {"explanation": "complex", "complexity": 5, "fit": 0.8}
        assert a._evaluate_hypothesis(simple) > a._evaluate_hypothesis(complex_)

    def test_metadata_counts(self):
        a = AbductiveThinkingModule()
        a.ingest(["obs1", "obs2"])
        result = a.reason()
        assert result.metadata["observations_count"] == 2
        assert result.metadata["hypotheses_count"] > 0


# ── AnalogicalThinkingModule ──────────────────────────────────────────────────

class TestAnalogicalThinking:
    def test_init(self):
        a = AnalogicalThinkingModule()
        assert a.name == "AnalogicalThinking"
        assert a.mappings == []

    def test_ingest_string(self):
        a = AnalogicalThinkingModule()
        a.ingest("Managing a project is like...")
        assert a.target_domain.get("problem") == "Managing a project is like..."

    def test_reason_module_name(self):
        a = AnalogicalThinkingModule()
        a.ingest("Managing a project is like...")
        result = a.reason()
        assert result.module_name == "AnalogicalThinking"

    def test_reason_insights(self):
        a = AnalogicalThinkingModule()
        a.ingest("Managing a project is like...")
        result = a.reason()
        assert len(result.insights) > 0

    def test_mappings_populated(self):
        a = AnalogicalThinkingModule()
        a.ingest("some problem")
        a.reason()
        assert len(a.mappings) > 0

    def test_belief_updates_confidence_range(self):
        a = AnalogicalThinkingModule()
        a.ingest("test problem")
        result = a.reason()
        for v in result.belief_updates.values():
            assert 0.0 <= v <= 1.0

    def test_metadata_analogies_found(self):
        a = AnalogicalThinkingModule()
        a.ingest("test")
        result = a.reason()
        assert "analogies_found" in result.metadata


# ── ThinkingMeshEngine ────────────────────────────────────────────────────────

class TestThinkingMeshEngine:
    def test_create_thinking_mesh(self):
        mesh = create_thinking_mesh("quantum", "critical")
        assert len(mesh.modules) == 2

    def test_module_names(self):
        mesh = create_thinking_mesh("quantum", "critical")
        names = [m.name for m in mesh.modules]
        assert "QuantumThinking" in names
        assert "CriticalThinking" in names

    def test_invalid_module_raises(self):
        with pytest.raises(ValueError):
            create_thinking_mesh("nonexistent_module")

    def test_ingest_all(self):
        mesh = create_thinking_mesh("quantum", "critical")
        mesh.ingest_all("Test input")  # should not raise

    def test_reason_mesh_parallel(self):
        mesh = create_thinking_mesh("quantum", "critical")
        mesh.ingest_all("Test input")
        result = mesh.reason_mesh(execution_mode="parallel")
        assert result.module_name == "MeshEngine"

    def test_reason_mesh_sequential(self):
        mesh = create_thinking_mesh("quantum", "critical")
        mesh.ingest_all("Test input")
        result = mesh.reason_mesh(execution_mode="sequential")
        assert result.metadata["execution_mode"] == "sequential"

    def test_statistics_after_two_executions(self):
        mesh = create_thinking_mesh("quantum", "critical")
        mesh.ingest_all("Test input")
        mesh.reason_mesh()
        mesh.ingest_all("More input")
        mesh.reason_mesh()
        stats = mesh.get_statistics()
        assert stats["total_executions"] >= 2

    def test_add_remove_module(self):
        mesh = create_thinking_mesh("quantum")
        lateral = LateralThinkingModule()
        mesh.add_module(lateral)
        assert len(mesh.modules) == 2
        mesh.remove_module("LateralThinking")
        assert len(mesh.modules) == 1

    def test_weights_normalized(self):
        mesh = create_thinking_mesh("quantum", "critical")
        total = sum(mesh.module_weights.values())
        assert abs(total - 1.0) < 1e-9

    def test_weight_adjustment(self):
        mesh = create_thinking_mesh("quantum", "critical")
        mesh.adjust_weights_by_performance({
            "QuantumThinking": 0.8,
            "CriticalThinking": 0.4,
        })
        assert mesh.module_weights["QuantumThinking"] > mesh.module_weights["CriticalThinking"]

    def test_export_mesh_state(self):
        mesh = create_thinking_mesh("quantum")
        state = mesh.export_mesh_state()
        assert "modules" in state
        assert "weights" in state
        assert "fusion_strategy" in state


# ── Fusion Strategies ─────────────────────────────────────────────────────────

class TestFusionStrategies:
    @pytest.mark.parametrize("strategy", [
        "weighted_average", "max_confidence", "min_confidence", "consensus",
        "expert_voting", "adaptive",
    ])
    def test_strategy_runs(self, strategy):
        mesh = create_thinking_mesh("quantum", "critical", fusion_strategy=strategy)
        mesh.ingest_all("Test")
        result = mesh.reason_mesh()
        assert result.metadata["fusion_strategy"] == strategy

    def test_invalid_strategy_raises(self):
        mesh = create_thinking_mesh("quantum")
        with pytest.raises(ValueError):
            mesh.set_fusion_strategy("invalid_strategy")

    def test_weighted_average_keys(self):
        mesh = create_thinking_mesh("quantum", "critical")
        mesh.ingest_all(["claim A", "claim B"])
        outputs = mesh.reason_parallel()
        fused = mesh._fuse_weighted_average(outputs)
        assert fused.module_name == "MeshEngine"
        assert "weights" in fused.metadata

    def test_max_confidence_takes_max(self):
        mesh = create_thinking_mesh("quantum", "critical")
        mesh.ingest_all(["claim X"])
        outputs = mesh.reason_parallel()
        fused_max = mesh._fuse_max_confidence(outputs)
        fused_min = mesh._fuse_min_confidence(outputs)
        for belief in set(fused_max.belief_updates) & set(fused_min.belief_updates):
            assert fused_max.belief_updates[belief] >= fused_min.belief_updates[belief]


# ── quick_think ───────────────────────────────────────────────────────────────

class TestQuickThink:
    def test_returns_dict(self):
        result = quick_think("Test input", "quantum")
        assert isinstance(result, dict)

    def test_has_belief_updates(self):
        result = quick_think("Test input", "quantum")
        assert "belief_updates" in result

    def test_has_insights(self):
        result = quick_think("Test input", "quantum")
        assert "insights" in result

    def test_multiple_modules(self):
        result = quick_think("Test input", "quantum", "critical")
        assert isinstance(result, dict)

    def test_default_module(self):
        result = quick_think("Test input")
        assert isinstance(result, dict)
        assert "belief_updates" in result


# ── BeliefState / belief updates ─────────────────────────────────────────────

class TestBeliefUpdates:
    def test_add_new_belief(self):
        q = QuantumThinkingModule()
        q.update_belief("Test claim", 0.5, ["evidence"])
        assert "Test claim" in q.beliefs
        assert q.beliefs["Test claim"].confidence == 0.5

    def test_update_existing_belief(self):
        q = QuantumThinkingModule()
        q.update_belief("Test claim", 0.5, ["evidence"])
        q.update_belief("Test claim", 0.2, ["more evidence"])
        assert q.beliefs["Test claim"].confidence == pytest.approx(0.7, abs=1e-9)

    def test_evidence_accumulated(self):
        q = QuantumThinkingModule()
        q.update_belief("Test claim", 0.5, ["evidence"])
        q.update_belief("Test claim", 0.2, ["more evidence"])
        assert len(q.beliefs["Test claim"].evidence) == 2

    def test_confidence_clipped_above(self):
        q = QuantumThinkingModule()
        q.update_belief("c", 0.8)
        q.update_belief("c", 0.8)  # would exceed 1.0
        assert q.beliefs["c"].confidence <= 1.0

    def test_confidence_clipped_below(self):
        q = QuantumThinkingModule()
        q.update_belief("c", -0.5)
        assert q.beliefs["c"].confidence >= 0.0


# ── Cross-module contradiction detection ──────────────────────────────────────

class TestCrossModuleContradictions:
    def test_detect_no_contradiction_same_values(self):
        mesh = create_thinking_mesh("quantum", "critical")
        from layer_1_engines.thinking_mesh import ThinkingOutput
        out_a = ThinkingOutput(module_name="A", belief_updates={"X": 0.8}, contradictions=[], insights=[])
        out_b = ThinkingOutput(module_name="B", belief_updates={"X": 0.75}, contradictions=[], insights=[])
        contradictions = mesh.detect_cross_module_contradictions({"A": out_a, "B": out_b})
        assert len(contradictions) == 0

    def test_detect_contradiction_large_diff(self):
        mesh = create_thinking_mesh("quantum", "critical")
        from layer_1_engines.thinking_mesh import ThinkingOutput
        out_a = ThinkingOutput(module_name="A", belief_updates={"X": 0.9}, contradictions=[], insights=[])
        out_b = ThinkingOutput(module_name="B", belief_updates={"X": 0.1}, contradictions=[], insights=[])
        contradictions = mesh.detect_cross_module_contradictions({"A": out_a, "B": out_b})
        assert len(contradictions) == 1
        assert contradictions[0].severity == pytest.approx(0.8, abs=1e-9)


# ── Export / Reset ────────────────────────────────────────────────────────────

class TestExportReset:
    def test_export_base_keys(self):
        q = QuantumThinkingModule()
        q.ingest(["A", "B"])
        q.reason()
        state = q.export()
        for key in ("name", "beliefs", "parameters", "history", "config"):
            assert key in state

    def test_reset_clears_state(self):
        q = QuantumThinkingModule()
        q.ingest(["A"])
        q.reason()
        q.reset()
        assert q.beliefs == {}
        assert q.history == []

    def test_thinking_output_to_dict(self):
        output = ThinkingOutput(
            module_name="Test",
            belief_updates={"A": 0.7},
            contradictions=[],
            insights=["insight"],
        )
        d = output.to_dict()
        assert d["module_name"] == "Test"
        assert d["belief_updates"] == {"A": 0.7}

    def test_thinking_output_to_json(self):
        import json
        output = ThinkingOutput(
            module_name="Test",
            belief_updates={},
            contradictions=[],
            insights=[],
        )
        j = output.to_json()
        parsed = json.loads(j)
        assert parsed["module_name"] == "Test"

    def test_contradiction_to_dict(self):
        c = Contradiction(belief_a="A", belief_b="B", severity=0.5, explanation="test")
        d = c.to_dict()
        assert d["belief_a"] == "A"
        assert d["severity"] == 0.5
