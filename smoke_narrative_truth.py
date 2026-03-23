"""
Smoke tests for narrative_truth module (layer_2_intelligence).
Tests AdversarialResilienceEngine and related components.
"""
import pytest
from typing import Dict, Any

from layer_2_intelligence.narrative_truth import (
    AdversarialResilienceEngine,
    AlgorithmicBiasMitigator,
    ClaimEvaluation,
    DriftDirection,
    ResilienceReport,
)


class TestAdversarialResilienceEngine:
    """Test AdversarialResilienceEngine core functionality."""
    
    def test_engine_init(self):
        """Test engine initialization."""
        engine = AdversarialResilienceEngine()
        assert engine is not None
    
    def test_assess_basic(self):
        """Test basic resilience assessment."""
        engine = AdversarialResilienceEngine()
        result = engine.assess(
            entity_id="test_entity",
            media_trust=0.6,
            source_diversity=0.7,
            critical_thinking_adoption=0.5,
            counter_narrative_strength=0.4
        )
        assert result is not None
        assert isinstance(result, ResilienceReport)
    
    def test_assess_defaults(self):
        """Test assessment with default parameters."""
        engine = AdversarialResilienceEngine()
        result = engine.assess(entity_id="test_entity")
        assert result is not None
    
    def test_assess_high_resilience(self):
        """Test assessment with high resilience scores."""
        engine = AdversarialResilienceEngine()
        result = engine.assess(
            entity_id="resilient_entity",
            media_trust=0.9,
            source_diversity=0.9,
            critical_thinking_adoption=0.9,
            counter_narrative_strength=0.9
        )
        assert result is not None
    
    def test_assess_low_resilience(self):
        """Test assessment with low resilience scores."""
        engine = AdversarialResilienceEngine()
        result = engine.assess(
            entity_id="vulnerable_entity",
            media_trust=0.1,
            source_diversity=0.1,
            critical_thinking_adoption=0.1,
            counter_narrative_strength=0.1
        )
        assert result is not None


class TestAlgorithmicBiasMitigator:
    """Test AlgorithmicBiasMitigator."""
    
    def test_mitigator_init(self):
        """Test mitigator initialization."""
        mitigator = AlgorithmicBiasMitigator()
        assert mitigator is not None


class TestClaimEvaluation:
    """Test ClaimEvaluation data structure."""
    
    def test_claim_creation(self):
        """Test ClaimEvaluation instantiation."""
        claim = ClaimEvaluation(
            claim_id="test_claim",
            sources_supporting=5,
            sources_contradicting=1,
            primary_source_fraction=0.8,
            recency_score=0.9,
            expert_consensus=0.75
        )
        assert claim is not None
        assert claim.claim_id == "test_claim"


class TestDriftDirection:
    """Test DriftDirection enum/class."""
    
    def test_drift_direction_exists(self):
        """Test DriftDirection type exists."""
        assert DriftDirection is not None


class TestResilienceReport:
    """Test ResilienceReport data structure."""
    
    def test_report_creation(self):
        """Test ResilienceReport instantiation."""
        report = ResilienceReport(
            entity_id="test_entity",
            resilience_score=0.7,
            vulnerability_profile={"media": 0.6, "narrative": 0.5},
            recommended_mitigations=["Increase source diversity", "Enhance critical thinking"]
        )
        assert report is not None
        assert report.entity_id == "test_entity"
        assert 0 <= report.resilience_score <= 1


class TestIntegration:
    """Integration tests for narrative_truth module."""
    
    def test_full_pipeline(self):
        """Test complete assessment pipeline."""
        engine = AdversarialResilienceEngine()
        
        # Multiple assessments
        results = []
        for i in range(3):
            result = engine.assess(
                entity_id=f"entity_{i}",
                media_trust=0.5 + i * 0.1,
                source_diversity=0.6 + i * 0.1,
                critical_thinking_adoption=0.7 + i * 0.05,
                counter_narrative_strength=0.4 + i * 0.1
            )
            results.append(result)
        
        assert len(results) == 3
        assert all(isinstance(r, ResilienceReport) for r in results)
    
    def test_edge_cases(self):
        """Test edge case parameters."""
        engine = AdversarialResilienceEngine()
        
        # Zero scores
        result_zero = engine.assess(
            entity_id="zero_entity",
            media_trust=0.0,
            source_diversity=0.0,
            critical_thinking_adoption=0.0,
            counter_narrative_strength=0.0
        )
        assert result_zero is not None
        
        # Max scores
        result_max = engine.assess(
            entity_id="max_entity",
            media_trust=1.0,
            source_diversity=1.0,
            critical_thinking_adoption=1.0,
            counter_narrative_strength=1.0
        )
        assert result_max is not None
    
    def test_different_entities(self):
        """Test assessments for different entity types."""
        engine = AdversarialResilienceEngine()
        
        entities = ["nation_state", "media_org", "social_platform", "individual"]
        for entity_id in entities:
            result = engine.assess(entity_id=entity_id)
            assert result is not None
            assert result.entity_id == entity_id


if __name__ == "__main__":
    import sys
    sys.exit(pytest.main([__file__, "-v"]))
