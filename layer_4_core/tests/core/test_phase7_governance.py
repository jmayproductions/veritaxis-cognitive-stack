"""
Phase 7 Integration Tests: Governance Layer

Tests all governance components working together with actual migrated code.

Author: mayskull.core Governance Integration Test Suite
Version: 1.0.0
"""

import pytest
from datetime import datetime, timezone, timedelta

from mayskull.core.governance import (
    # Deadlock Detection
    DeadlockType, DeadlockDetectionEngine,
    
    # Weight Calculation  
    WeightComponent, WeightingStrategy, ScoringConfig,
    WeightCalculationEngine,
    
    # Adversarial Defense
    ThreatType, DefenseConfig, FeedbackAnalyzer,
    TrustScore,
    
    # Audit
    AuditTrail,
    
    # DecisionOS Integration
    DecisionEngine, ConfigBuilder,
)


class TestDeadlockDetection:
    """Test deadlock detection capabilities."""
    
    def test_deadlock_detector_initialization(self):
        """Test that deadlock detector initializes properly."""
        detector = DeadlockDetectionEngine()
        assert detector is not None
        assert hasattr(detector, 'analyze_system')
        assert hasattr(detector, 'detect_deadlocks')


class TestWeightCalculationIntegration:
    """Test weight calculation integrated with governance."""
    
    def test_weight_calculation_engine_creation(self):
        """Test creating weight calculation engine."""
        config = ScoringConfig.default()
        engine = WeightCalculationEngine(config)
        
        assert engine is not None
        assert engine.config is not None
    
    def test_scoring_config_variants(self):
        """Test different scoring configurations."""
        default_config = ScoringConfig.default()
        conservative_config = ScoringConfig.conservative()
        authority_config = ScoringConfig.authority_driven()
        
        # All should be valid
        assert default_config is not None
        assert conservative_config is not None
        assert authority_config is not None
        
        # Conservative should have different weights than default
        assert conservative_config != default_config
    
    def test_weight_components_enumeration(self):
        """Test that all weight components are defined."""
        components = list(WeightComponent)
        
        assert len(components) == 6
        assert WeightComponent.AUTHORITY in components
        assert WeightComponent.CONFIDENCE in components
        assert WeightComponent.RELIABILITY in components
        assert WeightComponent.CONTEXT_FIT in components
        assert WeightComponent.TEMPORAL_DECAY in components
        assert WeightComponent.DIVERSITY_PENALTY in components


class TestAdversarialDefenseIntegration:
    """Test adversarial defense integrated with governance."""
    
    def test_defense_analyzer_creation(self):
        """Test creating defense analyzer."""
        config = DefenseConfig()
        analyzer = FeedbackAnalyzer(config)
        
        assert analyzer is not None
        assert analyzer.config is not None
    
    def test_threat_types_enumeration(self):
        """Test that all threat types are defined."""
        threats = list(ThreatType)
        
        assert len(threats) == 7
        assert ThreatType.FEEDBACK_POISONING in threats
        assert ThreatType.SYBIL_FEEDBACK in threats
        assert ThreatType.DELAY_ATTACK in threats
    
    def test_trust_score_initialization(self):
        """Test trust score creation and bounds."""
        trust = TrustScore(trust_value=0.7)
        
        assert trust.trust_value == 0.7
        assert 0.0 <= trust.trust_value <= 1.0
    
    def test_influence_capping(self):
        """Test that low-trust sources have influence capped."""
        from mayskull.core.governance.adversarial_models import compute_influence_cap
        
        config = DefenseConfig()
        
        # Low trust score
        cap = compute_influence_cap(
            trust_score=0.05,
            has_anomalies=False,
            is_new_source=False,
            is_quarantined=False,
            config=config
        )
        
        # Should be heavily capped due to low trust
        assert cap <= config.low_trust_influence_cap


class TestAuditTrailIntegration:
    """Test audit logging across governance operations."""
    
    def test_audit_trail_creation(self):
        """Test basic audit trail creation."""
        audit = AuditTrail(trail_id="test-trail")
        
        assert audit is not None
        assert audit.trail_id == "test-trail"


class TestDecisionOSFullIntegration:
    """Test full DecisionOS with all governance modules enabled."""
    
    def test_decision_os_initializes_all_modules(self):
        """Test that DecisionOS initializes all governance modules."""
        config = (
            ConfigBuilder()
            .enable_adversarial_defense()
            .build()
        )
        
        engine = DecisionEngine(config)
        engine.initialize()
        
        # Check that key modules are initialized
        assert engine._weight_calculator is not None
        assert engine._defense_orchestrator is not None
    
    def test_end_to_end_governance_flow(self):
        """Test complete governance flow through DecisionOS."""
        config = (
            ConfigBuilder()
            .enable_adversarial_defense()
            .build()
        )
        
        engine = DecisionEngine(config)
        engine.initialize()
        
        # Verify all governance capabilities are wired
        assert hasattr(engine, '_weight_calculator')
        assert hasattr(engine, '_defense_orchestrator')
        
        # Test weight calculator works
        assert engine._weight_calculator.config is not None
        
        # Test defense orchestrator works
        assert engine._defense_orchestrator.config is not None


class TestCrossModuleInteractions:
    """Test interactions between different governance modules."""
    
    def test_all_modules_coexist(self):
        """Test that all governance modules can coexist."""
        # Create all modules
        deadlock = DeadlockDetectionEngine()
        weight_config = ScoringConfig.default()
        weight_engine = WeightCalculationEngine(weight_config)
        defense_config = DefenseConfig()
        analyzer = FeedbackAnalyzer(defense_config)
        audit = AuditTrail(trail_id="test")
        
        # All should work independently
        assert deadlock is not None
        assert weight_engine is not None
        assert analyzer is not None
        assert audit is not None


class TestGovernanceCapabilities:
    """Test governance capability coverage."""
    
    def test_weight_components_complete(self):
        """Test that all 6 weight components are available."""
        config = ScoringConfig.default()
        
        # Should have all 6 components configured
        assert len(config.component_weights) == 6
        assert WeightComponent.AUTHORITY in config.component_weights
        assert WeightComponent.CONFIDENCE in config.component_weights
        assert WeightComponent.RELIABILITY in config.component_weights
        assert WeightComponent.CONTEXT_FIT in config.component_weights
        assert WeightComponent.TEMPORAL_DECAY in config.component_weights
        assert WeightComponent.DIVERSITY_PENALTY in config.component_weights
    
    def test_threat_coverage_complete(self):
        """Test that all 7 threat types are covered."""
        threats = list(ThreatType)
        
        assert len(threats) == 7
        # Verify each threat type
        expected = [
            ThreatType.FEEDBACK_POISONING,
            ThreatType.SYBIL_FEEDBACK,
            ThreatType.DELAY_ATTACK,
            ThreatType.SELECTIVE_REPORTING,
            ThreatType.COLLUSIVE_CONFIRMATION,
            ThreatType.REWARD_HACKING,
            ThreatType.DATA_STARVATION,
        ]
        for threat in expected:
            assert threat in threats


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
