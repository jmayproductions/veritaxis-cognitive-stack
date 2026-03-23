"""
Weight & Confidence Engine — Test Suite & Examples
===================================================
Exhaustive test cases for weight calculation algorithms.

This file serves as:
1. Test suite for weight calculation
2. Living documentation of scoring behavior
3. Edge case coverage proof

Run with: python -m pytest test_weight_calculation.py -v
"""

from __future__ import annotations

import unittest
from datetime import datetime, timezone, timedelta

from weight_models import (
    BiasType,
    EntityInputData,
    ScoringConfig,
    WeightComponent,
    WeightingStrategy,
)
from weight_calculator import (
    AuthorityCalculator,
    BiasDetector,
    ConfidenceCalculator,
    ContextFitCalculator,
    DiversityCalculator,
    ReliabilityCalculator,
    TemporalDecayCalculator,
    WeightCalculationEngine,
    calculate_weights,
    normalize_to_unit_interval,
    apply_missing_data_penalty,
)


# =============================================================================
# TEST FIXTURES
# =============================================================================

def make_timestamp(offset_hours: float = 0) -> datetime:
    """Create test timestamp with hour offset."""
    return datetime(2026, 1, 5, 12, 0, 0, tzinfo=timezone.utc) + timedelta(hours=offset_hours)


def make_entity_input(
    entity_id: str,
    conflict_id: str = "CONF-TEST",
    **kwargs
) -> EntityInputData:
    """Create test entity input with defaults."""
    defaults = {
        "entity_type": "rule",
        "authority_level": 5,
        "entity_source_type": "user",
        "declared_confidence": 0.7,
        "evidence_count": 3,
        "data_completeness": 0.8,
        "historical_accuracy": 0.75,
        "sample_size": 100,
        "context_match_score": 0.8,
        "entity_timestamp": make_timestamp(-1),
        "context_timestamp": make_timestamp(0),
        "source_id": f"source_{entity_id}",
    }
    defaults.update(kwargs)
    
    return EntityInputData(
        entity_id=entity_id,
        conflict_id=conflict_id,
        **defaults
    )


# =============================================================================
# TEST UTILITY FUNCTIONS
# =============================================================================

class TestUtilityFunctions(unittest.TestCase):
    """Tests for normalization and utility functions."""
    
    def test_normalize_standard_range(self):
        """Test normalization with standard range."""
        result = normalize_to_unit_interval(5, 0, 10)
        self.assertEqual(result, 0.5)
    
    def test_normalize_clamps_to_bounds(self):
        """Test that normalization clamps to [0, 1]."""
        result1 = normalize_to_unit_interval(-5, 0, 10)
        result2 = normalize_to_unit_interval(15, 0, 10)
        
        self.assertEqual(result1, 0.0)
        self.assertEqual(result2, 1.0)
    
    def test_normalize_zero_range(self):
        """Test normalization when min == max."""
        result = normalize_to_unit_interval(5, 5, 5)
        self.assertEqual(result, 0.5)
    
    def test_missing_data_penalty_full_data(self):
        """No penalty when data is complete."""
        result = apply_missing_data_penalty(0.8, 1.0, 0.2)
        self.assertEqual(result, 0.8)
    
    def test_missing_data_penalty_half_data(self):
        """Penalty applied for half missing data."""
        result = apply_missing_data_penalty(0.8, 0.5, 0.2)
        # 50% missing, penalty = 0.5 * 0.2 = 0.1
        # result = 0.8 * (1 - 0.1) = 0.72
        self.assertAlmostEqual(result, 0.72, places=2)
    
    def test_missing_data_penalty_no_data(self):
        """Maximum penalty when all data missing."""
        result = apply_missing_data_penalty(0.8, 0.0, 0.2)
        # 100% missing, penalty = 0.2
        # result = 0.8 * 0.8 = 0.64
        self.assertAlmostEqual(result, 0.64, places=2)


# =============================================================================
# TEST AUTHORITY CALCULATOR
# =============================================================================

class TestAuthorityCalculator(unittest.TestCase):
    """Tests for AUTHORITY_WEIGHT calculation."""
    
    def test_system_source_highest_authority(self):
        """System sources should have highest authority."""
        input_data = make_entity_input(
            "e1",
            entity_source_type="system",
            authority_level=None
        )
        
        result = AuthorityCalculator.calculate(input_data)

        self.assertGreaterEqual(result.raw_score, 0.9)
        self.assertEqual(result.component, WeightComponent.AUTHORITY)
    
    def test_unknown_source_lowest_authority(self):
        """Unknown sources should have lowest authority."""
        input_data = make_entity_input(
            "e1",
            entity_source_type="unknown",
            authority_level=None
        )
        
        result = AuthorityCalculator.calculate(input_data)
        
        self.assertLess(result.raw_score, 0.2)
    
    def test_authority_level_adjusts_score(self):
        """Authority level should influence final score."""
        input_low = make_entity_input(
            "e1",
            entity_source_type="user",
            authority_level=1
        )
        input_high = make_entity_input(
            "e2",
            entity_source_type="user",
            authority_level=9
        )
        
        result_low = AuthorityCalculator.calculate(input_low)
        result_high = AuthorityCalculator.calculate(input_high)
        
        self.assertLess(result_low.raw_score, result_high.raw_score)
    
    def test_missing_source_type_uses_default(self):
        """Missing source type should use 'unknown' default."""
        input_data = make_entity_input(
            "e1",
            entity_source_type=None,
            authority_level=None
        )
        
        result = AuthorityCalculator.calculate(input_data)
        
        # Should be low due to 'unknown' and missing data penalty
        self.assertLess(result.raw_score, 0.15)


# =============================================================================
# TEST CONFIDENCE CALCULATOR
# =============================================================================

class TestConfidenceCalculator(unittest.TestCase):
    """Tests for CONFIDENCE_SCORE calculation."""
    
    def test_high_confidence_with_evidence(self):
        """High declared confidence + evidence = high score."""
        input_data = make_entity_input(
            "e1",
            declared_confidence=0.95,
            evidence_count=10,
            data_completeness=1.0
        )
        
        result = ConfidenceCalculator.calculate(input_data)
        
        self.assertGreater(result.raw_score, 0.85)
    
    def test_no_confidence_data_defaults_low(self):
        """No confidence data should default to LOW (not neutral)."""
        input_data = make_entity_input(
            "e1",
            declared_confidence=None,
            evidence_count=None,
            data_completeness=None
        )
        
        result = ConfidenceCalculator.calculate(input_data)
        
        # Should be significantly below 0.5 due to penalty
        self.assertLess(result.raw_score, 0.3)
    
    def test_high_declared_low_evidence(self):
        """High self-report but no evidence should be moderate."""
        input_data = make_entity_input(
            "e1",
            declared_confidence=1.0,
            evidence_count=0,
            data_completeness=None
        )
        
        result = ConfidenceCalculator.calculate(input_data)
        
        # Should be pulled down by zero evidence
        self.assertLess(result.raw_score, 0.7)
    
    def test_evidence_count_scaling(self):
        """More evidence should increase confidence (logarithmic)."""
        input_1 = make_entity_input("e1", evidence_count=1, declared_confidence=None, data_completeness=None)
        input_5 = make_entity_input("e2", evidence_count=5, declared_confidence=None, data_completeness=None)
        input_10 = make_entity_input("e3", evidence_count=10, declared_confidence=None, data_completeness=None)
        
        result_1 = ConfidenceCalculator.calculate(input_1)
        result_5 = ConfidenceCalculator.calculate(input_5)
        result_10 = ConfidenceCalculator.calculate(input_10)
        
        self.assertLess(result_1.raw_score, result_5.raw_score)
        self.assertLess(result_5.raw_score, result_10.raw_score)


# =============================================================================
# TEST RELIABILITY CALCULATOR
# =============================================================================

class TestReliabilityCalculator(unittest.TestCase):
    """Tests for RELIABILITY_SCORE calculation."""
    
    def test_no_history_defaults_neutral(self):
        """No historical data should default to 0.5 (neutral)."""
        input_data = make_entity_input(
            "e1",
            historical_accuracy=None,
            sample_size=None
        )
        
        result = ReliabilityCalculator.calculate(input_data)
        
        # Should be around 0.5 but reduced by missing data penalty
        self.assertGreater(result.raw_score, 0.3)
        self.assertLess(result.raw_score, 0.7)
    
    def test_high_accuracy_large_sample(self):
        """High accuracy with large sample = high reliability."""
        input_data = make_entity_input(
            "e1",
            historical_accuracy=0.95,
            sample_size=1000
        )
        
        result = ReliabilityCalculator.calculate(input_data)
        
        self.assertGreater(result.raw_score, 0.9)
    
    def test_small_sample_reduces_reliability(self):
        """Small sample size should reduce reliability (Wilson interval)."""
        input_large = make_entity_input(
            "e1",
            historical_accuracy=0.95,
            sample_size=1000
        )
        input_small = make_entity_input(
            "e2",
            historical_accuracy=0.95,
            sample_size=10
        )
        
        result_large = ReliabilityCalculator.calculate(input_large)
        result_small = ReliabilityCalculator.calculate(input_small)
        
        # Small sample should have lower score due to confidence interval
        self.assertLess(result_small.raw_score, result_large.raw_score)
    
    def test_perfect_accuracy_zero_sample(self):
        """Perfect accuracy with 0 samples should not crash."""
        input_data = make_entity_input(
            "e1",
            historical_accuracy=1.0,
            sample_size=0
        )
        
        result = ReliabilityCalculator.calculate(input_data)
        
        # Should not crash, score should be reasonable
        self.assertGreaterEqual(result.raw_score, 0.0)
        self.assertLessEqual(result.raw_score, 1.0)


# =============================================================================
# TEST CONTEXT FIT CALCULATOR
# =============================================================================

class TestContextFitCalculator(unittest.TestCase):
    """Tests for CONTEXT_FIT_SCORE calculation."""
    
    def test_precalculated_match_used(self):
        """Pre-calculated match score should be used directly."""
        input_data = make_entity_input(
            "e1",
            context_match_score=0.87
        )
        
        result = ContextFitCalculator.calculate(input_data)
        
        # Should be close to 0.87 (may have small penalty)
        self.assertGreater(result.raw_score, 0.75)
    
    def test_perfect_tag_overlap(self):
        """Perfect tag overlap should give high score."""
        input_data = make_entity_input(
            "e1",
            context_tags=("payment", "fraud", "validation"),
            entity_applicable_contexts=("payment", "fraud", "validation"),
            context_match_score=None
        )
        
        result = ContextFitCalculator.calculate(input_data)
        
        # Jaccard = 3/3 = 1.0
        self.assertGreater(result.raw_score, 0.9)
    
    def test_no_tag_overlap(self):
        """No tag overlap should give low score."""
        input_data = make_entity_input(
            "e1",
            context_tags=("payment", "fraud"),
            entity_applicable_contexts=("profile", "settings"),
            context_match_score=None
        )
        
        result = ContextFitCalculator.calculate(input_data)
        
        # Jaccard = 0/4 = 0.0
        self.assertLess(result.raw_score, 0.2)
    
    def test_partial_overlap(self):
        """Partial overlap should give moderate score."""
        input_data = make_entity_input(
            "e1",
            context_tags=("payment", "fraud", "validation"),
            entity_applicable_contexts=("payment", "profile"),
            context_match_score=None
        )
        
        result = ContextFitCalculator.calculate(input_data)
        
        # Jaccard = 1/4 = 0.25
        self.assertGreater(result.raw_score, 0.1)
        self.assertLess(result.raw_score, 0.4)


# =============================================================================
# TEST TEMPORAL DECAY CALCULATOR
# =============================================================================

class TestTemporalDecayCalculator(unittest.TestCase):
    """Tests for TEMPORAL_DECAY_FACTOR calculation."""
    
    def test_no_timestamps_no_decay(self):
        """No timestamp data should result in no decay (1.0)."""
        input_data = make_entity_input(
            "e1",
            entity_timestamp=None,
            context_timestamp=None
        )
        
        result = TemporalDecayCalculator.calculate(input_data)
        
        self.assertEqual(result.raw_score, 1.0)
    
    def test_current_entity_no_decay(self):
        """Current entity (age=0) should have no decay."""
        ts = make_timestamp(0)
        input_data = make_entity_input(
            "e1",
            entity_timestamp=ts,
            context_timestamp=ts
        )
        
        result = TemporalDecayCalculator.calculate(input_data)
        
        self.assertEqual(result.raw_score, 1.0)
    
    def test_one_halflife_decay(self):
        """Entity at 1 half-life should decay to 0.5."""
        input_data = make_entity_input(
            "e1",
            entity_timestamp=make_timestamp(-1),  # 1 hour ago
            context_timestamp=make_timestamp(0)
        )
        
        result = TemporalDecayCalculator.calculate(
            input_data,
            half_life_seconds=3600  # 1 hour
        )
        
        self.assertAlmostEqual(result.raw_score, 0.5, places=2)
    
    def test_two_halflife_decay(self):
        """Entity at 2 half-lives should decay to 0.25."""
        input_data = make_entity_input(
            "e1",
            entity_timestamp=make_timestamp(-2),  # 2 hours ago
            context_timestamp=make_timestamp(0)
        )
        
        result = TemporalDecayCalculator.calculate(
            input_data,
            half_life_seconds=3600
        )
        
        self.assertAlmostEqual(result.raw_score, 0.25, places=2)
    
    def test_future_entity_no_decay(self):
        """Entity from future should have no decay."""
        input_data = make_entity_input(
            "e1",
            entity_timestamp=make_timestamp(1),  # 1 hour in future
            context_timestamp=make_timestamp(0)
        )
        
        result = TemporalDecayCalculator.calculate(input_data)
        
        self.assertEqual(result.raw_score, 1.0)


# =============================================================================
# TEST DIVERSITY CALCULATOR
# =============================================================================

class TestDiversityCalculator(unittest.TestCase):
    """Tests for DIVERSITY_SCORE calculation."""
    
    def test_no_source_tracking_assumes_diverse(self):
        """No source tracking should assume diverse (1.0)."""
        input_data = make_entity_input("e1", source_id=None)
        all_entities = (input_data,)
        
        result = DiversityCalculator.calculate(input_data, all_entities)
        
        self.assertEqual(result.raw_score, 1.0)
    
    def test_all_unique_sources(self):
        """All unique sources should have high diversity."""
        entities = tuple(
            make_entity_input(f"e{i}", source_id=f"source_{i}")
            for i in range(5)
        )
        
        result = DiversityCalculator.calculate(entities[0], entities)
        
        # Each entity from unique source
        self.assertGreaterEqual(result.raw_score, 0.8)
    
    def test_low_diversity_penalty(self):
        """Many entities from same source should be penalized."""
        entities = tuple(
            make_entity_input(f"e{i}", source_id="same_source")
            for i in range(5)
        )
        
        result = DiversityCalculator.calculate(entities[0], entities)
        
        # All from same source = 0 diversity
        self.assertLess(result.raw_score, 0.2)
    
    def test_moderate_diversity(self):
        """Mix of sources should give moderate diversity."""
        entities = (
            make_entity_input("e1", source_id="source_a"),
            make_entity_input("e2", source_id="source_a"),
            make_entity_input("e3", source_id="source_b"),
        )
        
        result_a = DiversityCalculator.calculate(entities[0], entities)
        
        # 2/3 from source_a, concentration = 0.67, diversity = 0.33
        self.assertGreater(result_a.raw_score, 0.2)
        self.assertLess(result_a.raw_score, 0.5)


# =============================================================================
# TEST BIAS DETECTION
# =============================================================================

class TestBiasDetector(unittest.TestCase):
    """Tests for bias detection algorithms."""
    
    def test_detect_source_correlation_high(self):
        """Should detect when >60% from same source."""
        entities = tuple(
            make_entity_input(f"e{i}", source_id="same_source" if i < 4 else "other")
            for i in range(5)
        )
        
        is_biased, correlation = BiasDetector.detect_source_correlation(entities)
        
        self.assertTrue(is_biased)
        self.assertGreater(correlation, 0.6)
    
    def test_no_source_correlation_diverse(self):
        """Should not detect bias when sources are diverse."""
        entities = tuple(
            make_entity_input(f"e{i}", source_id=f"source_{i}")
            for i in range(5)
        )
        
        is_biased, correlation = BiasDetector.detect_source_correlation(entities)
        
        self.assertFalse(is_biased)
    
    def test_detect_circular_reinforcement(self):
        """Should detect when entities reference each other."""
        e1 = make_entity_input("e1", source_id="s1", correlated_entity_ids=("e2",))
        e2 = make_entity_input("e2", source_id="s2", correlated_entity_ids=("e1",))
        e3 = make_entity_input("e3", source_id="s3", correlated_entity_ids=())
        
        entities = (e1, e2, e3)
        
        is_circular_1 = BiasDetector.detect_circular_reinforcement(e1, entities)
        is_circular_3 = BiasDetector.detect_circular_reinforcement(e3, entities)
        
        self.assertTrue(is_circular_1)
        self.assertFalse(is_circular_3)


# =============================================================================
# TEST COMPOSITE WEIGHT CALCULATION
# =============================================================================

class TestWeightCalculationEngine(unittest.TestCase):
    """Tests for complete weight calculation engine."""
    
    def test_basic_weight_calculation(self):
        """Test basic end-to-end weight calculation."""
        input_data = make_entity_input("e1")
        all_entities = (input_data,)
        
        engine = WeightCalculationEngine()
        result = engine.calculate_entity_weight(input_data, all_entities)
        
        self.assertIsNotNone(result)
        self.assertEqual(result.entity_id, "e1")
        self.assertGreaterEqual(result.composite_weight, 0.0)
        self.assertLessEqual(result.composite_weight, 1.0)
        self.assertIsNotNone(result.weight_breakdown)
    
    def test_high_authority_low_confidence(self):
        """High authority + low confidence should NOT produce high weight."""
        input_data = make_entity_input(
            "e1",
            entity_source_type="system",  # High authority
            authority_level=10,
            declared_confidence=0.1,      # Low confidence
            evidence_count=0,
            data_completeness=0.2
        )
        all_entities = (input_data,)
        
        engine = WeightCalculationEngine()
        result = engine.calculate_entity_weight(input_data, all_entities)
        
        # Should be moderate, not high
        self.assertLess(result.composite_weight, 0.7)
        self.assertGreater(result.authority_weight, 0.8)
        self.assertLess(result.confidence_score, 0.3)
    
    def test_all_high_scores(self):
        """All high component scores should produce high composite."""
        input_data = make_entity_input(
            "e1",
            entity_source_type="system",
            authority_level=10,
            declared_confidence=0.95,
            evidence_count=10,
            data_completeness=1.0,
            historical_accuracy=0.98,
            sample_size=1000,
            context_match_score=0.95,
            entity_timestamp=make_timestamp(0),
            context_timestamp=make_timestamp(0)
        )
        all_entities = (input_data,)
        
        engine = WeightCalculationEngine()
        result = engine.calculate_entity_weight(input_data, all_entities)
        
        self.assertGreater(result.composite_weight, 0.8)
    
    def test_circular_reinforcement_penalty(self):
        """Circular reinforcement should reduce weight."""
        e1_no_circular = make_entity_input("e1", correlated_entity_ids=())
        e2_circular = make_entity_input("e2", correlated_entity_ids=("e3",))
        e3_circular = make_entity_input("e3", correlated_entity_ids=("e2",))
        
        engine = WeightCalculationEngine()
        
        result_no = engine.calculate_entity_weight(e1_no_circular, (e1_no_circular,))
        result_yes = engine.calculate_entity_weight(e2_circular, (e2_circular, e3_circular))
        
        # Circular should have lower weight
        self.assertLess(result_yes.composite_weight, result_no.composite_weight)
        self.assertIn("circular_reinforcement", result_yes.weight_breakdown.penalties_applied)
    
    def test_missing_data_reduces_weight(self):
        """Missing data should reduce composite weight."""
        input_complete = make_entity_input("e1")
        input_sparse = make_entity_input(
            "e2",
            authority_level=None,
            entity_source_type=None,
            declared_confidence=None,
            evidence_count=None,
            historical_accuracy=None,
            context_match_score=None
        )
        
        engine = WeightCalculationEngine()
        
        result_complete = engine.calculate_entity_weight(input_complete, (input_complete,))
        result_sparse = engine.calculate_entity_weight(input_sparse, (input_sparse,))
        
        self.assertLess(result_sparse.composite_weight, result_complete.composite_weight)
        self.assertGreater(len(result_sparse.weight_breakdown.warnings), 0)


# =============================================================================
# TEST WEIGHTED CONFLICT
# =============================================================================

class TestWeightedConflict(unittest.TestCase):
    """Tests for conflict-level weight calculation."""
    
    def test_calculate_conflict_weights(self):
        """Test calculating weights for multiple entities in conflict."""
        entities = tuple(
            make_entity_input(f"e{i}")
            for i in range(3)
        )
        
        weighted_conflict = calculate_weights(
            conflict_id="CONF-123",
            conflict_type="RULE_CONTRADICTION",
            entities=entities
        )
        
        self.assertEqual(weighted_conflict.entity_count, 3)
        self.assertEqual(len(weighted_conflict.entities), 3)
        self.assertIsNotNone(weighted_conflict.highest_weight_entity)
        self.assertIsNotNone(weighted_conflict.lowest_weight_entity)
    
    def test_clear_leader_detection(self):
        """Should detect when one entity clearly leads."""
        entities = (
            make_entity_input(
                "strong",
                entity_source_type="system",
                declared_confidence=0.99,
                historical_accuracy=0.99,
                authority_level=10,
                data_completeness=1.0,
                evidence_count=50,
            ),
            make_entity_input(
                "weak1",
                entity_source_type="inferred",
                declared_confidence=0.1,
                historical_accuracy=0.1,
                authority_level=1,
                data_completeness=0.2,
                evidence_count=1,
            ),
            make_entity_input(
                "weak2",
                entity_source_type="inferred",
                declared_confidence=0.1,
                historical_accuracy=0.1,
                authority_level=1,
                data_completeness=0.2,
                evidence_count=1,
            ),
        )

        weighted_conflict = calculate_weights(
            conflict_id="CONF-123",
            conflict_type="AGENT_DISAGREEMENT",
            entities=entities
        )

        self.assertGreater(weighted_conflict.weight_spread, 0.1)
        if weighted_conflict.weight_spread > 0.3:
            self.assertTrue(weighted_conflict.has_clear_leader)
    
    def test_deadlock_detection(self):
        """Should detect when all entities have similar weights."""
        entities = tuple(
            make_entity_input(f"e{i}")
            for i in range(3)
        )
        
        weighted_conflict = calculate_weights(
            conflict_id="CONF-123",
            conflict_type="PRIORITY_COLLISION",
            entities=entities
        )
        
        # Similar entities should be deadlocked
        if weighted_conflict.weight_spread < 0.1:
            self.assertTrue(weighted_conflict.is_deadlocked)
    
    def test_entities_sorted_by_weight(self):
        """Should correctly sort entities by weight."""
        entities = (
            make_entity_input("low", declared_confidence=0.3),
            make_entity_input("high", declared_confidence=0.95),
            make_entity_input("mid", declared_confidence=0.6),
        )
        
        weighted_conflict = calculate_weights(
            conflict_id="CONF-123",
            conflict_type="SIGNAL_CONFLICT",
            entities=entities
        )
        
        sorted_entities = weighted_conflict.entities_by_weight(descending=True)
        
        # Should be in descending order
        for i in range(len(sorted_entities) - 1):
            self.assertGreaterEqual(
                sorted_entities[i].composite_weight,
                sorted_entities[i + 1].composite_weight
            )


# =============================================================================
# TEST EDGE CASES
# =============================================================================

class TestEdgeCases(unittest.TestCase):
    """Tests for documented edge cases."""
    
    def test_all_low_confidence(self):
        """All entities with low confidence should be detected."""
        entities = tuple(
            make_entity_input(
                f"e{i}",
                declared_confidence=0.2,
                evidence_count=0,
                data_completeness=0.3
            )
            for i in range(3)
        )
        
        weighted_conflict = calculate_weights(
            conflict_id="CONF-123",
            conflict_type="AMBIGUOUS_STATE",
            entities=entities
        )
        
        self.assertTrue(weighted_conflict.all_low_confidence)
    
    def test_temporally_stale_but_reliable(self):
        """Old but reliable entity should have reduced weight."""
        input_data = make_entity_input(
            "e1",
            historical_accuracy=0.99,
            sample_size=10000,
            entity_timestamp=make_timestamp(-24),  # 24 hours ago
            context_timestamp=make_timestamp(0)
        )
        
        engine = WeightCalculationEngine()
        result = engine.calculate_entity_weight(input_data, (input_data,))
        
        # High reliability but very low temporal decay
        self.assertGreater(result.reliability_score, 0.95)
        self.assertLess(result.temporal_decay_factor, 0.01)
        # Overall weight reduced by staleness
        self.assertLess(result.composite_weight, result.reliability_score)
    
    def test_identical_composite_weights(self):
        """Entities with identical weights should be detected as deadlock."""
        # Create identical entities
        entities = tuple(
            make_entity_input(
                f"e{i}",
                declared_confidence=0.7,
                evidence_count=5,
                historical_accuracy=0.75,
                sample_size=100
            )
            for i in range(3)
        )
        
        weighted_conflict = calculate_weights(
            conflict_id="CONF-123",
            conflict_type="PRIORITY_COLLISION",
            entities=entities
        )
        
        # Should have very small spread
        self.assertLess(weighted_conflict.weight_spread, 0.15)


# =============================================================================
# TEST CONFIGURATION PRESETS
# =============================================================================

class TestScoringConfigs(unittest.TestCase):
    """Tests for different scoring configurations."""
    
    def test_default_config_balanced(self):
        """Default config should balance all components."""
        config = ScoringConfig.default()
        
        # Authority and confidence should have equal weight
        self.assertEqual(
            config.component_weights[WeightComponent.AUTHORITY],
            config.component_weights[WeightComponent.CONFIDENCE]
        )
        
        # Should use weighted mean
        self.assertEqual(config.combination_strategy, WeightingStrategy.WEIGHTED_MEAN)
    
    def test_conservative_config_harmonic(self):
        """Conservative config should use harmonic mean."""
        config = ScoringConfig.conservative()
        
        self.assertEqual(config.combination_strategy, WeightingStrategy.HARMONIC_MEAN)
    
    def test_authority_driven_config(self):
        """Authority-driven config should heavily weight authority."""
        config = ScoringConfig.authority_driven()
        
        authority_weight = config.component_weights[WeightComponent.AUTHORITY]
        confidence_weight = config.component_weights[WeightComponent.CONFIDENCE]
        
        self.assertGreater(authority_weight, confidence_weight * 2)


# =============================================================================
# RUN TESTS
# =============================================================================

if __name__ == "__main__":
    unittest.main(verbosity=2)
