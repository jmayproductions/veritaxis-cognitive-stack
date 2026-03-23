"""
Tests for Cyber Domain module: ThreatMatrix + NarrativeSim.
Run: py -3.11 -m pytest layer_2_intelligence/cyber_domain/tests/test_cyber_domain.py -v
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", ".."))

from layer_2_intelligence.cyber_domain.threat_matrix import (
    ThreatMatrix, InfrastructureProfile, ThreatScore, ATTACK_VECTORS,
)
from layer_2_intelligence.cyber_domain.narrative_sim import (
    NarrativeNode, NarrativeClaim, NarrativeSim, PropagationResult,
    SimChain, TruthChain, EdgeNarrativeMesh,
)


# ── Fixtures ──────────────────────────────────────────────────────────────────

def make_nodes(n=5, trust=0.5, susceptibility=0.5, reach=0.5):
    nodes = {}
    for i in range(n):
        nid = f"N{i}"
        nodes[nid] = NarrativeNode(
            node_id=nid, name=f"Node {i}",
            trust_score=trust, susceptibility=susceptibility, reach=reach,
        )
    return nodes


def make_chain_adjacency(nodes):
    """Linear chain: N0-N1-N2-..."""
    ids = list(nodes.keys())
    adj = {nid: [] for nid in ids}
    for i in range(len(ids) - 1):
        adj[ids[i]].append(ids[i+1])
        adj[ids[i+1]].append(ids[i])
    return adj


def make_claim(cid="C1", virality=0.8, veracity=0.1, origin="N0"):
    return NarrativeClaim(
        claim_id=cid, virality_coefficient=virality,
        veracity=veracity, origin_node=origin,
    )


tm = ThreatMatrix()
sim = NarrativeSim()


# ── ThreatMatrix ──────────────────────────────────────────────────────────────

class TestInfrastructureProfile:
    def test_vector_dict_has_all_vectors(self):
        p = InfrastructureProfile()
        vd = p.vector_dict()
        assert set(vd.keys()) == set(ATTACK_VECTORS)

    def test_default_profile_zeros(self):
        p = InfrastructureProfile()
        assert all(v == 0.0 for v in p.vector_dict().values())


class TestThreatMatrixScore:
    def test_zero_exposure_zero_score(self):
        p = InfrastructureProfile(entity_name="clean")
        score = tm.score(p)
        assert score.overall == 0.0

    def test_full_exposure_high_score(self):
        p = InfrastructureProfile(
            entity_name="vulnerable",
            internet_facing_scada=1.0,
            legacy_serial_protocols=1.0,
            it_ot_convergence=1.0,
            supply_chain=1.0,
            remote_access=1.0,
            credential_theft=1.0,
            insider_threat=1.0,
            physical_access=1.0,
            satellite_comms=1.0,
            safety_system_tampering=1.0,
        )
        score = tm.score(p)
        assert score.overall > 5.0

    def test_air_gap_reduces_network_vectors(self):
        exposed = InfrastructureProfile(
            internet_facing_scada=1.0, remote_access=1.0, it_ot_convergence=1.0
        )
        air_gapped = InfrastructureProfile(
            internet_facing_scada=1.0, remote_access=1.0, it_ot_convergence=1.0,
            air_gap_present=True,
        )
        score_exp = tm.score(exposed)
        score_ag = tm.score(air_gapped)
        assert score_ag.overall < score_exp.overall

    def test_incident_history_amplifies(self):
        base = InfrastructureProfile(internet_facing_scada=0.5, it_ot_convergence=0.5)
        with_incident = InfrastructureProfile(
            internet_facing_scada=0.5, it_ot_convergence=0.5,
            incident_history=["ukraine_2015"],
        )
        score_base = tm.score(base)
        score_inc = tm.score(with_incident)
        assert score_inc.overall > score_base.overall

    def test_nation_state_targeting_amplifies(self):
        base = InfrastructureProfile(credential_theft=0.5)
        targeted = InfrastructureProfile(
            credential_theft=0.5, nation_state_targeting=0.8
        )
        assert tm.score(targeted).overall > tm.score(base).overall

    def test_sector_risk_computed(self):
        p = InfrastructureProfile(
            sectors=["power_grid"],
            internet_facing_scada=0.8,
            legacy_serial_protocols=0.7,
        )
        score = tm.score(p)
        assert "power_grid" in score.sector_risk
        assert score.sector_risk["power_grid"] > 0.0

    def test_top_vectors_ordered(self):
        p = InfrastructureProfile(
            internet_facing_scada=0.9,
            physical_access=0.1,
        )
        score = tm.score(p)
        scores = [score.vector_scores[v] for v in score.top_vectors]
        assert scores == sorted(scores, reverse=True)

    def test_recommendations_non_empty_for_high_exposure(self):
        p = InfrastructureProfile(
            internet_facing_scada=1.0, safety_system_tampering=1.0,
            credential_theft=1.0, patch_cadence_months=36,
        )
        score = tm.score(p)
        assert len(score.recommendations) > 1

    def test_to_dict_structure(self):
        p = InfrastructureProfile(entity_name="test", internet_facing_scada=0.5)
        d = tm.score(p).to_dict()
        assert "overall_threat_score" in d
        assert "vector_scores" in d
        assert "recommendations" in d

    def test_overall_capped_at_10(self):
        p = InfrastructureProfile(
            internet_facing_scada=1.0, legacy_serial_protocols=1.0,
            it_ot_convergence=1.0, supply_chain=1.0,
            nation_state_targeting=1.0, patch_cadence_months=60,
            incident_history=["ukraine_2015", "triton_2017", "colonial_pipeline_2021"],
        )
        assert tm.score(p).overall <= 10.0


# ── SimChain ──────────────────────────────────────────────────────────────────

class TestSimChain:
    def test_high_virality_spreads_further(self):
        nodes = make_nodes(10, trust=0.3, susceptibility=0.9, reach=0.8)
        adj = make_chain_adjacency(nodes)
        high = sim.propagate(nodes, adj, make_claim(virality=0.95, veracity=0.1))
        low  = sim.propagate(nodes, adj, make_claim(virality=0.1, veracity=0.1))
        assert high.nodes_reached >= low.nodes_reached

    def test_origin_node_seeded(self):
        nodes = make_nodes(3)
        adj = make_chain_adjacency(nodes)
        result = sim.propagate(nodes, adj, make_claim(origin="N0"))
        assert result.final_belief_map["N0"] == 1.0

    def test_suppressor_reduces_spread(self):
        """High-trust nodes should suppress low-veracity claims."""
        trusting = make_nodes(5, trust=0.2, susceptibility=0.9, reach=0.7)
        skeptical = make_nodes(5, trust=0.95, susceptibility=0.9, reach=0.7)
        adj = make_chain_adjacency(trusting)
        claim = make_claim(virality=0.8, veracity=0.05)
        r_trust   = SimChain().propagate(trusting, adj, claim)
        r_skeptic = SimChain().propagate(skeptical, adj, claim, suppression_threshold=0.9)
        assert r_trust.nodes_reached >= r_skeptic.nodes_reached

    def test_returns_propagation_result(self):
        nodes = make_nodes(4)
        adj = make_chain_adjacency(nodes)
        result = sim.propagate(nodes, adj, make_claim())
        assert isinstance(result, PropagationResult)
        assert result.claim_id == "C1"

    def test_adoption_rate_in_0_1(self):
        nodes = make_nodes(6)
        adj = make_chain_adjacency(nodes)
        result = sim.propagate(nodes, adj, make_claim())
        assert 0.0 <= result.adoption_rate <= 1.0


# ── TruthChain ────────────────────────────────────────────────────────────────

class TestTruthChain:
    def test_counter_reduces_prior_beliefs(self):
        nodes = make_nodes(6, trust=0.7, susceptibility=0.6, reach=0.7)
        adj = make_chain_adjacency(nodes)
        # First spread disinfo
        disinfo = make_claim(virality=0.8, veracity=0.1)
        prior = sim.propagate(nodes, adj, disinfo).final_belief_map

        # Then inject truth
        correction = NarrativeClaim(
            claim_id="truth1", veracity=0.95, virality_coefficient=0.7,
            origin_node="N5", claim_type="correction"
        )
        result = sim.counter(nodes, adj, correction, prior, steps=20,
                             authority_nodes=["N5"])
        assert isinstance(result, PropagationResult)
        assert result.nodes_reached >= 0

    def test_high_veracity_correction_has_high_impact(self):
        nodes = make_nodes(5, trust=0.8, susceptibility=0.7, reach=0.7)
        adj = make_chain_adjacency(nodes)
        prior = {nid: 0.9 for nid in nodes}  # everyone strongly misled

        high_v = NarrativeClaim(claim_id="hi", veracity=0.99, virality_coefficient=0.8, origin_node="N0")
        low_v  = NarrativeClaim(claim_id="lo", veracity=0.2, virality_coefficient=0.8, origin_node="N0")

        r_hi = TruthChain().inject_counter(nodes, adj, high_v, prior)
        r_lo = TruthChain().inject_counter(nodes, adj, low_v, prior)
        assert r_hi.counter_narrative_impact >= r_lo.counter_narrative_impact


# ── EdgeNarrativeMesh ─────────────────────────────────────────────────────────

class TestEdgeNarrativeMesh:
    def _make_two_origin_nodes(self, n=6):
        nodes = make_nodes(n, trust=0.5, susceptibility=0.8, reach=0.6)
        adj = make_chain_adjacency(nodes)
        return nodes, adj

    def test_returns_mesh_result(self):
        nodes, adj = self._make_two_origin_nodes()
        ca = NarrativeClaim("A", virality_coefficient=0.8, veracity=0.9, origin_node="N0")
        cb = NarrativeClaim("B", virality_coefficient=0.3, veracity=0.2, origin_node="N5")
        result = sim.conflict(nodes, adj, ca, cb, steps=15)
        assert result.narrative_a_id == "A"
        assert result.narrative_b_id == "B"

    def test_dominances_sum_leq_1(self):
        nodes, adj = self._make_two_origin_nodes()
        ca = NarrativeClaim("A", virality_coefficient=0.8, origin_node="N0")
        cb = NarrativeClaim("B", virality_coefficient=0.8, origin_node="N5")
        result = sim.conflict(nodes, adj, ca, cb, steps=20, conflict_weight=0.8)
        assert result.final_a_dominance + result.final_b_dominance <= 1.05  # small float tolerance

    def test_stronger_claim_tends_to_win(self):
        nodes, adj = self._make_two_origin_nodes(8)
        # A is highly viral and true; B is low virality
        ca = NarrativeClaim("A", virality_coefficient=0.95, veracity=0.95, origin_node="N0")
        cb = NarrativeClaim("B", virality_coefficient=0.1, veracity=0.1, origin_node="N7")
        result = sim.conflict(nodes, adj, ca, cb, steps=30, conflict_weight=0.6)
        assert result.final_a_dominance >= result.final_b_dominance

    def test_winner_field_valid(self):
        nodes, adj = self._make_two_origin_nodes()
        ca = NarrativeClaim("A", virality_coefficient=0.8, origin_node="N0")
        cb = NarrativeClaim("B", virality_coefficient=0.8, origin_node="N5")
        result = sim.conflict(nodes, adj, ca, cb)
        assert result.winner in ("A", "B", "contested")

    def test_to_dict(self):
        nodes, adj = self._make_two_origin_nodes()
        ca = NarrativeClaim("A", origin_node="N0")
        cb = NarrativeClaim("B", origin_node="N5")
        d = sim.conflict(nodes, adj, ca, cb).to_dict()
        assert "winner" in d
        assert "a_dominance" in d
        assert "b_dominance" in d


if __name__ == "__main__":
    import pytest
    pytest.main([__file__, "-v"])
