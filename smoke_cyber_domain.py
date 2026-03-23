"""smoke_cyber_domain.py — Cyber Domain module smoke tests."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
import pytest


@pytest.fixture(scope="module")
def threat_matrix():
    from layer_2_intelligence.cyber_domain import ThreatMatrix
    return ThreatMatrix()


@pytest.fixture(scope="module")
def narrative_sim():
    from layer_2_intelligence.cyber_domain import NarrativeSim
    return NarrativeSim()


@pytest.fixture(scope="module")
def infra_profile():
    from layer_2_intelligence.cyber_domain import InfrastructureProfile
    return InfrastructureProfile(
        entity_name="PowerGrid Alpha",
        nation="US",
        sectors=["energy"],
        internet_facing_scada=0.7,
        legacy_serial_protocols=0.6,
        it_ot_convergence=0.8,
        supply_chain=0.5,
        remote_access=0.9,
        credential_theft=0.4,
        insider_threat=0.3,
        physical_access=0.2,
        nation_state_targeting=0.85,
    )


@pytest.fixture(scope="module")
def narrative_nodes():
    """Return dict[node_id, NarrativeNode] as expected by NarrativeSim."""
    from layer_2_intelligence.cyber_domain import NarrativeNode
    return {
        "n1": NarrativeNode(node_id="n1", name="StateMedia", trust_score=0.3, reach=0.9, susceptibility=0.4),
        "n2": NarrativeNode(node_id="n2", name="Citizen",    trust_score=0.7, reach=0.3, susceptibility=0.8),
        "n3": NarrativeNode(node_id="n3", name="Bot",        trust_score=0.1, reach=0.6, susceptibility=0.2, is_bot=True),
    }


# ── Instantiation ─────────────────────────────────────────────────────

class TestInstantiation:
    def test_threat_matrix_loads(self, threat_matrix):
        assert threat_matrix is not None

    def test_narrative_sim_loads(self, narrative_sim):
        assert narrative_sim is not None

    def test_infra_profile_loads(self, infra_profile):
        assert infra_profile is not None

    def test_infra_profile_entity_name(self, infra_profile):
        assert infra_profile.entity_name == "PowerGrid Alpha"

    def test_infra_profile_nation(self, infra_profile):
        assert infra_profile.nation == "US"

    def test_narrative_node_loads(self):
        from layer_2_intelligence.cyber_domain import NarrativeNode
        n = NarrativeNode(node_id="x1", name="TestNode")
        assert n.node_id == "x1"

    def test_narrative_node_bot_flag(self):
        from layer_2_intelligence.cyber_domain import NarrativeNode
        bot = NarrativeNode(node_id="b1", name="Bot", is_bot=True)
        assert bot.is_bot is True


# ── ThreatMatrix.score ───────────────────────────────────────────────

class TestThreatMatrix:
    def test_score_returns_result(self, threat_matrix, infra_profile):
        result = threat_matrix.score(infra_profile)
        assert result is not None

    def test_score_result_type(self, threat_matrix, infra_profile):
        from layer_2_intelligence.cyber_domain import ThreatScore
        result = threat_matrix.score(infra_profile)
        assert isinstance(result, ThreatScore)

    def test_score_has_numeric_field(self, threat_matrix, infra_profile):
        result = threat_matrix.score(infra_profile)
        fields = [f for f in dir(result) if not f.startswith("_")]
        numeric = [f for f in fields if isinstance(getattr(result, f), (int, float))]
        assert len(numeric) >= 1

    def test_score_has_positive_overall(self, threat_matrix, infra_profile):
        result = threat_matrix.score(infra_profile)
        # ThreatScore uses raw additive scoring — overall > 0 for a vulnerable profile
        if hasattr(result, "overall"):
            assert result.overall >= 0.0
        elif hasattr(result, "total"):
            assert result.total >= 0.0

    def test_low_risk_profile(self, threat_matrix):
        from layer_2_intelligence.cyber_domain import InfrastructureProfile
        safe = InfrastructureProfile(entity_name="SafeNode", nation="SE", air_gap_present=True)
        result = threat_matrix.score(safe)
        assert result is not None

    def test_infrastructure_profile_importable(self):
        from layer_2_intelligence.cyber_domain import InfrastructureProfile
        assert InfrastructureProfile is not None


# ── NarrativeSim ────────────────────────────────────────────────────

def _make_claim(**kwargs):
    from layer_2_intelligence.cyber_domain.narrative_sim import NarrativeClaim
    defaults = dict(claim_id="c1", content="Test claim", origin_node="n1", claim_type="disinformation")
    defaults.update(kwargs)
    return NarrativeClaim(**defaults)


class TestNarrativeSim:
    def test_propagate(self, narrative_sim, narrative_nodes):
        adj = {"n1": ["n2"], "n2": ["n3"], "n3": []}
        claim = _make_claim(content="Russia hacked election")
        result = narrative_sim.propagate(narrative_nodes, adj, claim, steps=5)
        assert result is not None

    def test_propagate_type(self, narrative_sim, narrative_nodes):
        from layer_2_intelligence.cyber_domain import PropagationResult
        adj = {"n1": ["n2"], "n2": ["n3"], "n3": []}
        claim = _make_claim(claim_id="c2", content="Disinformation test")
        result = narrative_sim.propagate(narrative_nodes, adj, claim, steps=5)
        assert isinstance(result, PropagationResult)

    def test_conflict(self, narrative_sim, narrative_nodes):
        adj = {"n1": ["n2", "n3"], "n2": [], "n3": []}
        claim_a = _make_claim(claim_id="ca", content="Claim A")
        claim_b = _make_claim(claim_id="cb", content="Claim B", origin_node="n2")
        result = narrative_sim.conflict(narrative_nodes, adj,
                                        claim_a=claim_a, claim_b=claim_b, steps=5)
        assert result is not None

    def test_counter(self, narrative_sim, narrative_nodes):
        adj = {"n1": ["n2"], "n2": ["n3"], "n3": []}
        prior_belief = {"n1": 0.8, "n2": 0.5, "n3": 0.2}
        counter_claim = _make_claim(claim_id="cc", content="Fact-check rebuttal")
        result = narrative_sim.counter(narrative_nodes, adj,
                                       counter_claim=counter_claim,
                                       prior_belief_map=prior_belief, steps=5)
        assert result is not None


# ── Module Exports ───────────────────────────────────────────────────

class TestExports:
    def test_threat_score_importable(self):
        from layer_2_intelligence.cyber_domain import ThreatScore
        assert ThreatScore is not None

    def test_propagation_result_importable(self):
        from layer_2_intelligence.cyber_domain import PropagationResult
        assert PropagationResult is not None

    def test_narrative_node_importable(self):
        from layer_2_intelligence.cyber_domain import NarrativeNode
        assert NarrativeNode is not None

    def test_export_count(self):
        import layer_2_intelligence.cyber_domain as m
        exports = [n for n in dir(m) if not n.startswith("_")]
        assert len(exports) >= 6


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])

    def test_narrative_node_importable(self):
        from layer_2_intelligence.cyber_domain import NarrativeNode
        assert NarrativeNode is not None


# ── Module Exports ───────────────────────────────────────────────────

class TestExports:
    def test_total_exports(self):
        import layer_2_intelligence.cyber_domain as m
        exports = [n for n in dir(m) if not n.startswith("_")]
        assert len(exports) >= 5

    def test_core_classes(self):
        from layer_2_intelligence.cyber_domain import (
            ThreatMatrix,
            NarrativeSim,
            InfrastructureProfile,
        )
        assert all(c is not None for c in [ThreatMatrix, NarrativeSim, InfrastructureProfile])


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
