"""
Test suite for Weight Calculation System.

Tests core functionality:
1. Weight components and strategies
2. Scoring configuration
3. Entity weight models
4. Integration with DecisionOS
"""

import pytest
from datetime import datetime, timezone

from mayskull.core.governance import (
    # Enums
    WeightComponent,
    WeightingStrategy,
    BiasType,
    # Models
    ScoringConfig,
    EntityInputData,
    # Engine
    WeightCalculationEngine,
    # Utilities
    normalize_to_unit_interval,
    sigmoid_normalize,
    apply_missing_data_penalty,
    # DecisionOS
    DecisionEngine,
    ConfigBuilder,
)


class TestWeightEnums:
    """Test weight calculation enumerations."""
    
    def test_weight_components(self):
        """Test that all weight components are defined."""
        expected = [
            'AUTHORITY', 'CONFIDENCE', 'RELIABILITY',
            'CONTEXT_FIT', 'TEMPORAL_DECAY', 'DIVERSITY_PENALTY'
        ]
        actual = [c.name for c in WeightComponent]
        assert set(expected) == set(actual)
    
    def test_weighting_strategies(self):
        """Test that all weighting strategies are defined."""
        expected = [
            'WEIGHTED_MEAN', 'GEOMETRIC_MEAN', 'HARMONIC_MEAN',
            'MIN', 'CUSTOM'
        ]
        actual = [s.name for s in WeightingStrategy]
        assert set(expected) == set(actual)
    
    def test_bias_types(self):
        """Test that all bias types are defined."""
        expected = [
            'SOURCE_CORRELATION', 'CIRCULAR_REINFORCEMENT',
            'RECENCY_BIAS', 'AUTHORITY_DOMINANCE',
            'BANDWAGON_EFFECT', 'MISSING_DATA_NEUTRALITY'
        ]
        actual = [b.name for b in BiasType]
        assert set(expected) == set(actual)


class TestScoringConfig:
    """Test scoring configuration model."""
    
    def test_default_config(self):
        """Test default scoring configuration."""
        config = ScoringConfig.default()
        assert config.combination_strategy == WeightingStrategy.WEIGHTED_MEAN
        assert config.component_weights is not None
        assert len(config.component_weights) == 6
    
    def test_conservative_config(self):
        """Test conservative scoring configuration."""
        config = ScoringConfig.conservative()
        assert config.combination_strategy == WeightingStrategy.HARMONIC_MEAN
        assert config.component_weights is not None
    
    def test_authority_driven_config(self):
        """Test authority-driven configuration."""
        config = ScoringConfig.authority_driven()
        assert config.component_weights[WeightComponent.AUTHORITY] >= 0.5


class TestUtilityFunctions:
    """Test normalization and penalty functions."""
    
    def test_normalize_to_unit_interval(self):
        """Test linear normalization."""
        assert normalize_to_unit_interval(5.0, 0.0, 10.0) == 0.5
        assert normalize_to_unit_interval(0.0, 0.0, 10.0) == 0.0
        assert normalize_to_unit_interval(10.0, 0.0, 10.0) == 1.0
    
    def test_sigmoid_normalize(self):
        """Test sigmoid normalization."""
        result = sigmoid_normalize(0.5, midpoint=0.5, steepness=10.0)
        assert 0.4 < result < 0.6  # Should be around 0.5
        
        result_low = sigmoid_normalize(0.1, midpoint=0.5, steepness=10.0)
        result_high = sigmoid_normalize(0.9, midpoint=0.5, steepness=10.0)
        assert result_low < result < result_high
    
    def test_apply_missing_data_penalty(self):
        """Test missing data penalty."""
        full_score = apply_missing_data_penalty(1.0, 1.0, 0.2)
        assert full_score == 1.0
        
        half_data = apply_missing_data_penalty(1.0, 0.5, 0.2)
        assert half_data < 1.0
        
        no_data = apply_missing_data_penalty(1.0, 0.0, 0.2)
        assert no_data < half_data


class TestEntityInputData:
    """Test entity input data model."""
    
    def test_create_minimal_entity(self):
        """Test creating entity with minimal required fields."""
        entity = EntityInputData(
            entity_id="test-1",
            entity_type="rule",
            conflict_id="conflict-1"
        )
        assert entity.entity_id == "test-1"
        assert entity.entity_type == "rule"
        assert entity.conflict_id == "conflict-1"
    
    def test_entity_data_completeness(self):
        """Test data completeness calculation."""
        # Minimal entity - mostly missing data
        entity_min = EntityInputData(
            entity_id="test-1",
            entity_type="rule",
            conflict_id="conflict-1"
        )
        assert entity_min.data_completeness_score < 0.3
        
        # Full entity - all optional fields
        entity_full = EntityInputData(
            entity_id="test-2",
            entity_type="rule",
            conflict_id="conflict-1",
            authority_level=8,
            entity_source_type="system",
            declared_confidence=0.9,
            evidence_count=5,
            data_completeness=1.0,
            historical_accuracy=0.95,
            sample_size=100,
            source_id="system-1",
            entity_timestamp=datetime.now(timezone.utc)
        )
        assert entity_full.data_completeness_score > 0.5


class TestWeightCalculationEngine:
    """Test main weight calculation engine."""
    
    def test_engine_initialization_default(self):
        """Test engine initialization with default config."""
        engine = WeightCalculationEngine()
        assert engine is not None
        assert engine.config is not None
    
    def test_engine_initialization_custom(self):
        """Test engine initialization with custom config."""
        config = ScoringConfig.conservative()
        engine = WeightCalculationEngine(config)
        assert engine.config.combination_strategy == WeightingStrategy.HARMONIC_MEAN


class TestIntegrationWithDecisionOS:
    """Test weight calculation integration with DecisionOS."""
    
    def test_weight_calculator_initialization(self):
        """Test that weight calculator is properly initialized in DecisionOS."""
        config = ConfigBuilder().build()
        engine = DecisionEngine(config)
        engine.initialize()
        
        # Check that weight calculator is initialized
        assert engine._weight_calculator is not None
        assert isinstance(engine._weight_calculator, WeightCalculationEngine)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
