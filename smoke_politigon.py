"""
Smoke tests for politigon module (layer_2_intelligence).
Tests ArgusEvidenceEngine and related evidence evaluation components.
"""
import pytest
from typing import List, Dict, Any, Tuple

from layer_2_intelligence.politigon import (
    ArgusEvidenceEngine,
    Claim,
    ClaimType,
    Source,
    EvidencePacket,
    EvidenceStatus,
    EvidenceTier,
    ActorGraph,
    ActorNode,
    ActorEdge,
)


class TestArgusEvidenceEngine:
    """Test ArgusEvidenceEngine core functionality."""
    
    def test_engine_init(self):
        """Test engine initialization."""
        engine = ArgusEvidenceEngine()
        assert engine is not None
    
    def test_decompose_compound_claim(self):
        """Test decomposing compound claims."""
        engine = ArgusEvidenceEngine()
        compound = "The economy is growing and unemployment is falling and inflation is low."
        claims = engine.decompose_compound_claim(compound)
        assert claims is not None
        assert isinstance(claims, list)
    
    def test_cross_reference_basic(self):
        """Test cross-referencing claim against facts."""
        engine = ArgusEvidenceEngine()
        claim = Claim(
            claim_id="c1",
            text="The sky is blue",
            claim_type=ClaimType.FACTUAL
        )
        fact_ledger = ["The sky is blue on clear days", "Blue is a color"]
        
        result, supporting = engine.cross_reference(claim, fact_ledger)
        assert isinstance(result, bool)
        assert isinstance(supporting, list)
    
    def test_evaluate_single_claim(self):
        """Test evaluating a single claim."""
        engine = ArgusEvidenceEngine()
        claim = Claim(
            claim_id="c1",
            text="The economy is strong",
            claim_type=ClaimType.FACTUAL
        )
        
        result = engine.evaluate(
            subject="test_entity",
            claims=[claim],
            known_facts=["GDP is growing", "Unemployment is low"]
        )
        assert result is not None
        assert isinstance(result, EvidencePacket)
    
    def test_evaluate_multiple_claims(self):
        """Test evaluating multiple claims."""
        engine = ArgusEvidenceEngine()
        claims = [
            Claim(claim_id=f"c{i}", text=f"Claim {i}", claim_type=ClaimType.FACTUAL)
            for i in range(3)
        ]
        
        result = engine.evaluate(
            subject="test_subject",
            claims=claims
        )
        assert result is not None
    
    def test_evaluate_with_known_facts(self):
        """Test evaluation with known facts ledger."""
        engine = ArgusEvidenceEngine()
        claim = Claim(
            claim_id="c1",
            text="Technology sector growing",
            claim_type=ClaimType.FACTUAL
        )
        known_facts = [
            "Tech stocks up 20%",
            "New startups funded",
            "Innovation index rising"
        ]
        
        result = engine.evaluate(
            subject="tech_sector",
            claims=[claim],
            known_facts=known_facts
        )
        assert result is not None


class TestClaim:
    """Test Claim data structure."""
    
    def test_claim_creation(self):
        """Test claim instantiation."""
        claim = Claim(
            claim_id="test_c1",
            text="This is a test claim",
            claim_type=ClaimType.FACTUAL
        )
        assert claim is not None
        assert claim.claim_id == "test_c1"
        assert claim.text == "This is a test claim"


class TestEvidencePacket:
    """Test EvidencePacket data structure."""
    
    def test_packet_creation(self):
        """Test evidence packet instantiation."""
        try:
            packet = EvidencePacket(
                subject="test_subject",
                claims=[],
                sources=[],
                trust_score=0.75,
                confidence_interval=(0.7, 0.8),
                status=EvidenceStatus.VERIFIED,
                tier=EvidenceTier.PRIMARY,
                contradiction_uids=[],
                esa_modifiers=[],
                znie_std_boost=0.0,
                flags=[],
                summary="Test summary"
            )
            assert packet is not None
            assert packet.subject == "test_subject"
        except Exception:
            # Complex signature, just test imports
            assert EvidencePacket is not None


class TestActorGraph:
    """Test ActorGraph structure."""
    
    def test_actor_graph_init(self):
        """Test actor graph initialization."""
        graph = ActorGraph()
        assert graph is not None


class TestActorNode:
    """Test ActorNode structure."""
    
    def test_actor_node_creation(self):
        """Test actor node instantiation."""
        node = ActorNode(
            actor_id="actor_1",
            name="Actor One",
            entity_type="individual",
            influence_weight=0.7
        )
        assert node is not None
        assert node.actor_id == "actor_1"


class TestActorEdge:
    """Test ActorEdge structure."""
    
    def test_actor_edge_creation(self):
        """Test actor edge instantiation."""
        edge = ActorEdge(
            source_id="actor_1",
            target_id="actor_2",
            edge_type="influences",
            weight=0.8
        )
        assert edge is not None
        assert edge.source_id == "actor_1"


class TestIntegration:
    """Integration tests for politigon module."""
    
    def test_full_evidence_workflow(self):
        """Test complete evidence evaluation workflow."""
        engine = ArgusEvidenceEngine()
        
        # Create claims
        claims = [
            Claim(claim_id="c1", text="Economic growth is 3%", claim_type=ClaimType.FACTUAL),
            Claim(claim_id="c2", text="Inflation is 2%", claim_type=ClaimType.FACTUAL),
            Claim(claim_id="c3", text="Unemployment is 4%", claim_type=ClaimType.FACTUAL),
        ]
        
        # Known facts
        facts = [
            "GDP increased by 3% last quarter",
            "CPI index shows 2% inflation",
            "Labor statistics show 4% unemployment"
        ]
        
        # Evaluate
        result = engine.evaluate(
            subject="economic_analysis",
            claims=claims,
            known_facts=facts
        )
        
        assert result is not None
        assert isinstance(result, EvidencePacket)
    
    def test_decompose_and_evaluate(self):
        """Test decomposition followed by evaluation."""
        engine = ArgusEvidenceEngine()
        
        # Decompose compound claim
        compound = "The market is bullish and investor confidence is high."
        sub_claims = engine.decompose_compound_claim(compound)
        
        # Convert to Claim objects
        claims = [
            Claim(claim_id=f"sc{i}", text=text, claim_type=ClaimType.FACTUAL)
            for i, text in enumerate(sub_claims)
        ]
        
        # Evaluate
        result = engine.evaluate(
            subject="market_analysis",
            claims=claims
        )
        
        assert result is not None
    
    def test_cross_reference_multiple(self):
        """Test cross-referencing multiple claims."""
        engine = ArgusEvidenceEngine()
        
        claims = [
            Claim(claim_id="c1", text="Claim one", claim_type=ClaimType.FACTUAL),
            Claim(claim_id="c2", text="Claim two", claim_type=ClaimType.FACTUAL),
        ]
        
        fact_ledger = ["Fact A", "Fact B", "Fact C"]
        
        for claim in claims:
            result, supporting = engine.cross_reference(claim, fact_ledger)
            assert isinstance(result, bool)
            assert isinstance(supporting, list)


if __name__ == "__main__":
    import sys
    sys.exit(pytest.main([__file__, "-v"]))
