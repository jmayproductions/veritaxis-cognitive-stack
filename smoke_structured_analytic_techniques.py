"""
Smoke tests for structured_analytic_techniques module (layer_2_intelligence).
Tests ACH (Analysis of Competing Hypotheses) and related analytical methods.
"""
import pytest
from typing import List, Dict

from layer_2_intelligence.structured_analytic_techniques import (
    ACH,
    ACHHypothesis,
    ACHEvidence,
    SATResult,
    AlternativeFuturesAnalysis,
    DevilsAdvocacy,
)


class TestACH:
    """Test ACH (Analysis of Competing Hypotheses) core functionality."""
    
    def test_ach_init(self):
        """Test ACH initialization."""
        ach = ACH()
        assert ach is not None
    
    def test_analyze_basic(self):
        """Test basic ACH analysis."""
        ach = ACH()
        
        hypotheses = [
            ACHHypothesis(label="Hypothesis 1", prior_probability=0.5),
            ACHHypothesis(label="Hypothesis 2", prior_probability=0.5),
        ]
        
        evidence = [
            ACHEvidence(description="Evidence 1", consistency={"Hypothesis 1": 0.8, "Hypothesis 2": 0.4}, credibility=0.8),
            ACHEvidence(description="Evidence 2", consistency={"Hypothesis 1": 0.5, "Hypothesis 2": 0.7}, credibility=0.6),
        ]
        
        result = ach.analyze(hypotheses, evidence)
        assert result is not None
        assert isinstance(result, SATResult)
    
    def test_analyze_multiple_hypotheses(self):
        """Test analysis with multiple competing hypotheses."""
        ach = ACH()
        
        hypotheses = [
            ACHHypothesis(label=f"Hypothesis {i}", prior_probability=0.25)
            for i in range(4)
        ]
        
        evidence = [
            ACHEvidence(
                description=f"Evidence {i}",
                consistency={f"Hypothesis {j}": 0.5 for j in range(4)},
                credibility=0.7
            )
            for i in range(3)
        ]
        
        result = ach.analyze(hypotheses, evidence)
        assert result is not None


class TestACHHypothesis:
    """Test ACHHypothesis data structure."""
    
    def test_hypothesis_creation(self):
        """Test hypothesis instantiation."""
        hyp = ACHHypothesis(
            label="This is a test hypothesis",
            prior_probability=0.3
        )
        assert hyp is not None
        assert hyp.label == "This is a test hypothesis"


class TestACHEvidence:
    """Test ACHEvidence data structure."""
    
    def test_evidence_creation(self):
        """Test evidence instantiation."""
        evidence = ACHEvidence(
            description="This is test evidence",
            consistency={"Hypothesis A": 0.8, "Hypothesis B": 0.3},
            credibility=0.75
        )
        assert evidence is not None
        assert evidence.description == "This is test evidence"
        assert 0 <= evidence.credibility <= 1


class TestSATResult:
    """Test SATResult data structure."""
    
    def test_result_exists(self):
        """Test SATResult type exists."""
        assert SATResult is not None


class TestAlternativeFuturesAnalysis:
    """Test AlternativeFuturesAnalysis."""
    
    def test_afa_init(self):
        """Test Alternative Futures Analysis initialization."""
        afa = AlternativeFuturesAnalysis()
        assert afa is not None


class TestDevilsAdvocacy:
    """Test DevilsAdvocacy."""
    
    def test_devils_advocacy_init(self):
        """Test Devil's Advocacy initialization."""
        da = DevilsAdvocacy()
        assert da is not None


class TestIntegration:
    """Integration tests for structured_analytic_techniques module."""
    
    def test_full_ach_workflow(self):
        """Test complete ACH workflow."""
        ach = ACH()
        
        # Multiple hypotheses
        hypotheses = [
            ACHHypothesis(label="Insider threat", prior_probability=0.4),
            ACHHypothesis(label="External attack", prior_probability=0.4),
            ACHHypothesis(label="Accidental breach", prior_probability=0.2),
        ]
        
        # Supporting/contradicting evidence
        evidence = [
            ACHEvidence(
                description="Access logs show internal activity",
                consistency={"Insider threat": 0.9, "External attack": 0.2, "Accidental breach": 0.5},
                credibility=0.9
            ),
            ACHEvidence(
                description="Firewall reported external probes",
                consistency={"Insider threat": 0.3, "External attack": 0.9, "Accidental breach": 0.1},
                credibility=0.7
            ),
            ACHEvidence(
                description="No malicious code found",
                consistency={"Insider threat": 0.4, "External attack": 0.2, "Accidental breach": 0.8},
                credibility=0.8
            ),
        ]
        
        result = ach.analyze(hypotheses, evidence)
        assert result is not None
        assert isinstance(result, SATResult)
    
    def test_varying_evidence_reliability(self):
        """Test ACH with varying evidence reliability."""
        ach = ACH()
        
        hypotheses = [
            ACHHypothesis(label="Scenario 1", prior_probability=0.5),
            ACHHypothesis(label="Scenario 2", prior_probability=0.5),
        ]
        
        # Evidence with different reliability levels
        evidence = [
            ACHEvidence(description="High reliability evidence", consistency={"Scenario 1": 0.8, "Scenario 2": 0.3}, credibility=0.95),
            ACHEvidence(description="Medium reliability evidence", consistency={"Scenario 1": 0.5, "Scenario 2": 0.6}, credibility=0.6),
            ACHEvidence(description="Low reliability evidence", consistency={"Scenario 1": 0.3, "Scenario 2": 0.7}, credibility=0.3),
        ]
        
        result = ach.analyze(hypotheses, evidence)
        assert result is not None


if __name__ == "__main__":
    import sys
    sys.exit(pytest.main([__file__, "-v"]))
