"""
Smoke tests for psych_module (layer_2_intelligence).
Tests CounterSocialEngineering and related psychological analysis components.
"""
import pytest
from typing import Dict, Any, List

from layer_2_intelligence.psych_module import (
    CounterSocialEngineering,
    AffectQuadrant,
    AgentArchetype,
    AnalysisDomain,
    AnalysisResult,
    RiskLevel,
)


class TestCounterSocialEngineering:
    """Test CounterSocialEngineering core functionality."""
    
    def test_engine_init(self):
        """Test engine initialization."""
        engine = CounterSocialEngineering()
        assert engine is not None
    
    def test_assess_interaction_basic(self):
        """Test basic interaction assessment."""
        engine = CounterSocialEngineering()
        interaction = {
            "actor": "test_actor",
            "target": "test_target",
            "method": "persuasion",
            "intensity": 0.7
        }
        
        result = engine.assess_interaction(interaction)
        assert result is not None
        assert isinstance(result, dict)
    
    def test_assess_interaction_phishing(self):
        """Test assessment of phishing attempt."""
        engine = CounterSocialEngineering()
        interaction = {
            "actor": "phisher",
            "target": "victim",
            "method": "phishing",
            "urgency": 0.9,
            "authority_claim": True
        }
        
        result = engine.assess_interaction(interaction)
        assert result is not None
    
    def test_assess_interaction_pretexting(self):
        """Test assessment of pretexting scenario."""
        engine = CounterSocialEngineering()
        interaction = {
            "actor": "social_engineer",
            "target": "employee",
            "method": "pretexting",
            "fabricated_scenario": "IT support",
            "information_sought": "credentials"
        }
        
        result = engine.assess_interaction(interaction)
        assert result is not None
    
    def test_assess_interaction_baiting(self):
        """Test assessment of baiting attack."""
        engine = CounterSocialEngineering()
        interaction = {
            "actor": "attacker",
            "target": "user",
            "method": "baiting",
            "lure": "free_software",
            "delivery": "usb_drop"
        }
        
        result = engine.assess_interaction(interaction)
        assert result is not None
    
    def test_assess_interaction_tailgating(self):
        """Test assessment of tailgating attempt."""
        engine = CounterSocialEngineering()
        interaction = {
            "actor": "intruder",
            "target": "facility",
            "method": "tailgating",
            "social_leverage": "politeness"
        }
        
        result = engine.assess_interaction(interaction)
        assert result is not None


class TestAffectQuadrant:
    """Test AffectQuadrant enum/class."""
    
    def test_affect_quadrant_exists(self):
        """Test AffectQuadrant type exists."""
        assert AffectQuadrant is not None


class TestAgentArchetype:
    """Test AgentArchetype enum/class."""
    
    def test_archetype_exists(self):
        """Test AgentArchetype type exists."""
        assert AgentArchetype is not None


class TestAnalysisDomain:
    """Test AnalysisDomain enum/class."""
    
    def test_domain_exists(self):
        """Test AnalysisDomain type exists."""
        assert AnalysisDomain is not None


class TestAnalysisResult:
    """Test AnalysisResult data structure."""
    
    def test_result_creation(self):
        """Test analysis result instantiation."""
        result = AnalysisResult(
            domain=AnalysisDomain.SOCIAL,
            findings={"threat_level": "high"},
            confidence=0.8,
            risk_level=RiskLevel.HIGH
        )
        assert result is not None
        assert isinstance(result.domain, AnalysisDomain)


class TestIntegration:
    """Integration tests for psych_module."""
    
    def test_multiple_interaction_assessments(self):
        """Test assessing multiple interactions."""
        engine = CounterSocialEngineering()
        
        interactions = [
            {"actor": "a1", "target": "t1", "method": "phishing"},
            {"actor": "a2", "target": "t2", "method": "pretexting"},
            {"actor": "a3", "target": "t3", "method": "baiting"},
        ]
        
        results = []
        for interaction in interactions:
            result = engine.assess_interaction(interaction)
            results.append(result)
        
        assert len(results) == 3
        assert all(isinstance(r, dict) for r in results)
    
    def test_varying_threat_levels(self):
        """Test interactions with varying threat levels."""
        engine = CounterSocialEngineering()
        
        # Low threat
        low_threat = {
            "actor": "curious_user",
            "target": "public_info",
            "method": "inquiry",
            "intensity": 0.2
        }
        result_low = engine.assess_interaction(low_threat)
        
        # High threat
        high_threat = {
            "actor": "apt_group",
            "target": "critical_system",
            "method": "spear_phishing",
            "intensity": 0.95,
            "sophistication": 0.9
        }
        result_high = engine.assess_interaction(high_threat)
        
        assert result_low is not None
        assert result_high is not None
    
    def test_complex_interaction_details(self):
        """Test assessment with complex interaction details."""
        engine = CounterSocialEngineering()
        
        interaction = {
            "actor": "advanced_threat",
            "target": "organization",
            "method": "multi_stage_attack",
            "phases": ["reconnaissance", "trust_building", "exploitation"],
            "duration_days": 30,
            "psychological_techniques": [
                "authority",
                "scarcity",
                "urgency",
                "reciprocity"
            ],
            "technical_vectors": ["email", "phone", "in_person"],
            "success_indicators": {
                "information_gathered": True,
                "access_gained": False,
                "suspicion_aroused": False
            }
        }
        
        result = engine.assess_interaction(interaction)
        assert result is not None
        assert isinstance(result, dict)
    
    def test_defensive_scenarios(self):
        """Test defensive social engineering scenarios."""
        engine = CounterSocialEngineering()
        
        # Employee training scenario
        training = {
            "actor": "security_team",
            "target": "employees",
            "method": "awareness_training",
            "topics": ["phishing", "password_security", "physical_security"]
        }
        
        result = engine.assess_interaction(training)
        assert result is not None
    
    def test_edge_case_interactions(self):
        """Test edge case interaction patterns."""
        engine = CounterSocialEngineering()
        
        # Minimal interaction
        minimal = {"actor": "a", "target": "t"}
        result_minimal = engine.assess_interaction(minimal)
        
        # Empty details (should handle gracefully)
        try:
            empty = {}
            result_empty = engine.assess_interaction(empty)
            assert result_empty is not None
        except Exception:
            # May require minimum fields
            pass
        
        assert result_minimal is not None


if __name__ == "__main__":
    import sys
    sys.exit(pytest.main([__file__, "-v"]))
