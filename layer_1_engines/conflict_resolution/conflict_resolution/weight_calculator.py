"""
Weight & Confidence Calculator
===============================
Deterministic algorithms for calculating entity weights and confidence scores.
Part of the ITT++ Deterministic Decision Engine.

This module implements:
- Individual component calculators (authority, confidence, reliability, etc.)
- Normalization functions
- Composite weight calculation with full breakdown
- Bias detection and penalties
- Uncertainty quantification

Design Principles:
- Deterministic: Same inputs → same outputs
- Transparent: Every score has full explanation
- Conservative: Missing data reduces confidence
- Bias-aware: Detects and penalizes gaming attempts

Author: Weight & Confidence Engine v1.0
"""

from __future__ import annotations

import math
import time
from collections import Counter
from datetime import datetime, timezone
from typing import Dict, List, Optional, Set, Tuple

from .weight_models import (
    BiasType,
    ComponentScore,
    EntityInputData,
    EntityInputSet,
    ScoringConfig,
    WeightBreakdown,
    WeightComponent,
    WeightedConflict,
    WeightedEntity,
    WeightedEntitySet,
    WeightingStrategy,
)


# =============================================================================
# NORMALIZATION FUNCTIONS
# =============================================================================

def normalize_to_unit_interval(value: float, min_val: float, max_val: float) -> float:
    """
    Normalize a value to [0.0, 1.0] range.
    
    Args:
        value: Value to normalize
        min_val: Minimum possible value
        max_val: Maximum possible value
    
    Returns:
        Normalized value in [0.0, 1.0]
    """
    if max_val == min_val:
        return 0.5  # Default to middle if no range
    
    normalized = (value - min_val) / (max_val - min_val)
    return max(0.0, min(1.0, normalized))


def sigmoid_normalize(value: float, midpoint: float = 0.5, steepness: float = 10.0) -> float:
    """
    Normalize using sigmoid function for smooth non-linear scaling.
    
    Args:
        value: Value in [0.0, 1.0] to transform
        midpoint: Point where sigmoid = 0.5
        steepness: How steep the curve is
    
    Returns:
        Transformed value in [0.0, 1.0]
    """
    return 1.0 / (1.0 + math.exp(-steepness * (value - midpoint)))


def apply_missing_data_penalty(
    score: float,
    data_completeness: float,
    penalty_rate: float = 0.2
) -> float:
    """
    Reduce score based on missing input data.
    
    PRINCIPLE: Missing data reduces confidence, not assumes neutrality.
    
    Args:
        score: Original score
        data_completeness: Fraction of data present (0.0-1.0)
        penalty_rate: How much to penalize per missing data point
    
    Returns:
        Penalized score
    """
    missing_fraction = 1.0 - data_completeness
    penalty = missing_fraction * penalty_rate
    return score * (1.0 - penalty)


# =============================================================================
# AUTHORITY WEIGHT CALCULATOR
# =============================================================================

class AuthorityCalculator:
    """
    Calculates AUTHORITY_WEIGHT: Structural importance.
    
    Authority is about WHERE the entity comes from, not HOW CERTAIN it is.
    """
    
    # Authority levels for different source types
    SOURCE_TYPE_AUTHORITY = {
        "system": 1.0,          # System-level rules (highest)
        "verified": 0.9,        # Verified external sources
        "policy": 0.85,         # Policy-driven rules
        "user_expert": 0.7,     # Expert user input
        "computed": 0.6,        # Computed/derived values
        "user": 0.5,            # Regular user input
        "heuristic": 0.4,       # Heuristic rules
        "external": 0.3,        # Unverified external
        "inferred": 0.2,        # Inferred/guessed values
        "unknown": 0.1,         # Unknown source
    }
    
    @staticmethod
    def calculate(input_data: EntityInputData) -> ComponentScore:
        """
        Calculate authority weight for an entity.
        
        Algorithm:
        1. Start with source type authority (default 0.5)
        2. Adjust by authority level if provided (0-10 scale)
        3. Apply missing data penalty
        """
        # Base authority from source type
        source_type = input_data.entity_source_type or "unknown"
        base_authority = AuthorityCalculator.SOURCE_TYPE_AUTHORITY.get(
            source_type.lower(), 0.5
        )
        
        # Adjust by authority level if provided
        if input_data.authority_level is not None:
            level_score = normalize_to_unit_interval(
                input_data.authority_level, 0, 10
            )
            # Weighted combination: 60% source type, 40% level
            raw_score = (base_authority * 0.6) + (level_score * 0.4)
        else:
            raw_score = base_authority
        
        # Apply missing data penalty
        fields_used = []
        if input_data.entity_source_type:
            fields_used.append("entity_source_type")
        if input_data.authority_level is not None:
            fields_used.append("authority_level")
        
        data_completeness = len(fields_used) / 2  # 2 possible fields
        raw_score = apply_missing_data_penalty(raw_score, data_completeness)
        
        explanation = (
            f"Authority based on source_type='{source_type}' "
            f"(base={base_authority:.2f})"
        )
        if input_data.authority_level is not None:
            explanation += f", level={input_data.authority_level}/10"
        
        return ComponentScore(
            component=WeightComponent.AUTHORITY,
            raw_score=raw_score,
            weighted_score=0.0,  # Set by composite calculator
            component_weight=0.0,  # Set by composite calculator
            explanation=explanation,
            inputs={
                "source_type": source_type,
                "authority_level": input_data.authority_level,
                "base_authority": base_authority,
                "data_completeness": data_completeness
            }
        )


# =============================================================================
# CONFIDENCE SCORE CALCULATOR
# =============================================================================

class ConfidenceCalculator:
    """
    Calculates CONFIDENCE_SCORE: Certainty of assertion given evidence.
    
    Confidence is about HOW CERTAIN we are, not how important it is.
    """
    
    @staticmethod
    def calculate(input_data: EntityInputData) -> ComponentScore:
        """
        Calculate confidence score for an entity.
        
        Algorithm:
        1. Start with declared confidence (if available)
        2. Adjust by evidence count
        3. Adjust by data completeness
        4. Apply penalties for insufficient evidence
        """
        scores = []
        
        # Declared confidence (self-reported)
        if input_data.declared_confidence is not None:
            scores.append(input_data.declared_confidence)
        
        # Evidence-based confidence
        if input_data.evidence_count is not None:
            # More evidence = higher confidence (logarithmic scale)
            # 0 evidence = 0.0, 1 = 0.3, 5 = 0.7, 10+ = 0.9
            evidence_conf = min(0.9, math.log10(input_data.evidence_count + 1) / math.log10(11))
            scores.append(evidence_conf)
        
        # Data completeness confidence
        if input_data.data_completeness is not None:
            scores.append(input_data.data_completeness)
        
        # Combine available scores (mean)
        if scores:
            raw_score = sum(scores) / len(scores)
        else:
            # No confidence data = low confidence (not neutral!)
            raw_score = 0.3
        
        # Apply missing data penalty
        fields_available = sum([
            input_data.declared_confidence is not None,
            input_data.evidence_count is not None,
            input_data.data_completeness is not None
        ])
        data_completeness = fields_available / 3
        raw_score = apply_missing_data_penalty(raw_score, data_completeness)
        
        explanation = f"Confidence from {len(scores)} indicators"
        if input_data.declared_confidence is not None:
            explanation += f", declared={input_data.declared_confidence:.2f}"
        if input_data.evidence_count is not None:
            explanation += f", evidence_count={input_data.evidence_count}"
        
        return ComponentScore(
            component=WeightComponent.CONFIDENCE,
            raw_score=raw_score,
            weighted_score=0.0,
            component_weight=0.0,
            explanation=explanation,
            inputs={
                "declared_confidence": input_data.declared_confidence,
                "evidence_count": input_data.evidence_count,
                "data_completeness": input_data.data_completeness,
                "scores_used": scores,
                "data_completeness_factor": data_completeness
            }
        )


# =============================================================================
# RELIABILITY SCORE CALCULATOR
# =============================================================================

class ReliabilityCalculator:
    """
    Calculates RELIABILITY_SCORE: Historical accuracy.
    
    Reliability is about PAST PERFORMANCE, not current certainty.
    """
    
    @staticmethod
    def calculate(input_data: EntityInputData) -> ComponentScore:
        """
        Calculate reliability score based on historical accuracy.
        
        Algorithm:
        1. Use historical accuracy if available
        2. Adjust by sample size (more samples = more reliable)
        3. Apply Wilson score interval for small samples
        """
        if input_data.historical_accuracy is None:
            # No history = neutral reliability (0.5)
            raw_score = 0.5
            explanation = "No historical data available (default 0.5)"
            sample_adjusted = False
        else:
            raw_score = input_data.historical_accuracy
            sample_adjusted = False
            
            # Adjust for sample size using Wilson score interval
            if input_data.sample_size is not None and input_data.sample_size > 0:
                # Apply confidence interval shrinkage for small samples
                z = 1.96  # 95% confidence
                n = input_data.sample_size
                p = input_data.historical_accuracy
                
                # Wilson score interval lower bound (conservative)
                denominator = 1 + (z**2 / n)
                numerator = p + (z**2 / (2*n)) - z * math.sqrt((p*(1-p) + z**2/(4*n)) / n)
                wilson_score = numerator / denominator
                
                raw_score = wilson_score
                sample_adjusted = True
            
            explanation = f"Historical accuracy={input_data.historical_accuracy:.2f}"
            if sample_adjusted:
                explanation += f", sample_size={input_data.sample_size} (Wilson adjusted)"
        
        # Apply missing data penalty
        fields_available = sum([
            input_data.historical_accuracy is not None,
            input_data.sample_size is not None
        ])
        data_completeness = fields_available / 2
        raw_score = apply_missing_data_penalty(raw_score, data_completeness)
        
        return ComponentScore(
            component=WeightComponent.RELIABILITY,
            raw_score=raw_score,
            weighted_score=0.0,
            component_weight=0.0,
            explanation=explanation,
            inputs={
                "historical_accuracy": input_data.historical_accuracy,
                "sample_size": input_data.sample_size,
                "sample_adjusted": sample_adjusted,
                "data_completeness_factor": data_completeness
            }
        )


# =============================================================================
# CONTEXT FIT CALCULATOR
# =============================================================================

class ContextFitCalculator:
    """
    Calculates CONTEXT_FIT_SCORE: How well entity applies to current context.
    
    Context fit is about APPLICABILITY, not quality.
    """
    
    @staticmethod
    def calculate(input_data: EntityInputData) -> ComponentScore:
        """
        Calculate context fit score.
        
        Algorithm:
        1. Use pre-calculated match score if available
        2. Otherwise, calculate tag overlap (Jaccard similarity)
        3. Default to neutral (0.5) if no context data
        """
        # Use pre-calculated score if available
        if input_data.context_match_score is not None:
            raw_score = input_data.context_match_score
            explanation = f"Pre-calculated context match={raw_score:.2f}"
        
        # Calculate from tag overlap
        elif (input_data.context_tags is not None and 
              input_data.entity_applicable_contexts is not None):
            
            context_set = set(input_data.context_tags)
            entity_set = set(input_data.entity_applicable_contexts)
            
            if not context_set and not entity_set:
                raw_score = 0.5
                explanation = "No context tags available"
            else:
                # Jaccard similarity
                intersection = len(context_set & entity_set)
                union = len(context_set | entity_set)
                raw_score = intersection / union if union > 0 else 0.0
                explanation = (
                    f"Tag overlap: {intersection}/{union} "
                    f"(Jaccard={raw_score:.2f})"
                )
        
        # No context data
        else:
            raw_score = 0.5
            explanation = "No context data (default 0.5)"
        
        # Apply missing data penalty
        fields_available = sum([
            input_data.context_match_score is not None,
            input_data.context_tags is not None,
            input_data.entity_applicable_contexts is not None
        ])
        data_completeness = min(1.0, fields_available / 2)  # Need at least 2
        raw_score = apply_missing_data_penalty(raw_score, data_completeness)
        
        return ComponentScore(
            component=WeightComponent.CONTEXT_FIT,
            raw_score=raw_score,
            weighted_score=0.0,
            component_weight=0.0,
            explanation=explanation,
            inputs={
                "context_match_score": input_data.context_match_score,
                "context_tags": input_data.context_tags,
                "entity_applicable_contexts": input_data.entity_applicable_contexts,
                "data_completeness_factor": data_completeness
            }
        )


# =============================================================================
# TEMPORAL DECAY CALCULATOR
# =============================================================================

class TemporalDecayCalculator:
    """
    Calculates TEMPORAL_DECAY_FACTOR: Relevance degradation over time.
    
    Temporal decay is about AGE, not quality.
    """
    
    @staticmethod
    def calculate(
        input_data: EntityInputData,
        half_life_seconds: float = 3600.0
    ) -> ComponentScore:
        """
        Calculate temporal decay factor.
        
        Algorithm:
        1. Calculate age (context_timestamp - entity_timestamp)
        2. Apply exponential decay with configurable half-life
        3. Return 1.0 if no timestamp data (no penalty)
        """
        if (input_data.entity_timestamp is None or 
            input_data.context_timestamp is None):
            # No temporal data = no decay (1.0)
            raw_score = 1.0
            explanation = "No timestamp data (no decay applied)"
            age_seconds = None
        else:
            # Calculate age in seconds
            age_seconds = (
                input_data.context_timestamp - input_data.entity_timestamp
            ).total_seconds()
            
            # Exponential decay: decay = 0.5^(age / half_life)
            if age_seconds < 0:
                # Entity from the future? No decay
                raw_score = 1.0
                explanation = "Entity timestamp is in future (no decay)"
            elif age_seconds == 0:
                raw_score = 1.0
                explanation = "Entity is current (no decay)"
            else:
                raw_score = 0.5 ** (age_seconds / half_life_seconds)
                explanation = (
                    f"Age={age_seconds:.0f}s, half_life={half_life_seconds:.0f}s, "
                    f"decay={raw_score:.3f}"
                )
        
        return ComponentScore(
            component=WeightComponent.TEMPORAL_DECAY,
            raw_score=raw_score,
            weighted_score=0.0,
            component_weight=0.0,
            explanation=explanation,
            inputs={
                "entity_timestamp": input_data.entity_timestamp.isoformat() if input_data.entity_timestamp else None,
                "context_timestamp": input_data.context_timestamp.isoformat() if input_data.context_timestamp else None,
                "age_seconds": age_seconds,
                "half_life_seconds": half_life_seconds
            }
        )


# =============================================================================
# DIVERSITY SCORE CALCULATOR
# =============================================================================

class DiversityCalculator:
    """
    Calculates DIVERSITY_SCORE: Penalty for lack of source diversity.
    
    PRINCIPLE: Consensus from correlated sources is weaker than from diverse sources.
    """
    
    @staticmethod
    def calculate(
        input_data: EntityInputData,
        all_entities: EntityInputSet,
        diversity_threshold: float = 0.3
    ) -> ComponentScore:
        """
        Calculate diversity score for entity within a conflict.
        
        Algorithm:
        1. Count unique sources in conflict
        2. Count entities from this entity's source
        3. Calculate diversity ratio
        4. Apply penalty if below threshold
        """
        if input_data.source_id is None:
            # No source tracking = assume diverse (1.0)
            raw_score = 1.0
            explanation = "No source tracking (assume diverse)"
            unique_sources = None
            same_source_count = None
        else:
            # Count sources
            all_sources = [e.source_id for e in all_entities if e.source_id is not None]
            unique_sources = len(set(all_sources))
            total_entities = len(all_sources)
            
            if total_entities == 0:
                raw_score = 1.0
                explanation = "No other entities with sources"
                same_source_count = 0
            else:
                # Count entities from same source
                same_source_count = sum(
                    1 for s in all_sources if s == input_data.source_id
                )
                
                # Diversity ratio: unique sources / total sources
                diversity_ratio = unique_sources / total_entities
                
                # Penalize this entity if it's part of a low-diversity group
                source_concentration = same_source_count / total_entities
                
                # High concentration = low diversity score
                raw_score = 1.0 - source_concentration
                
                explanation = (
                    f"Source '{input_data.source_id}': {same_source_count}/{total_entities} entities, "
                    f"{unique_sources} unique sources, diversity={raw_score:.2f}"
                )
                
                # Apply threshold penalty
                if diversity_ratio < diversity_threshold:
                    penalty = 1.0 - (diversity_ratio / diversity_threshold)
                    raw_score *= (1.0 - penalty * 0.3)  # Up to 30% penalty
                    explanation += f" (below threshold, penalized)"
        
        return ComponentScore(
            component=WeightComponent.DIVERSITY_PENALTY,
            raw_score=raw_score,
            weighted_score=0.0,
            component_weight=0.0,
            explanation=explanation,
            inputs={
                "source_id": input_data.source_id,
                "unique_sources": unique_sources,
                "same_source_count": same_source_count,
                "diversity_threshold": diversity_threshold
            }
        )


# =============================================================================
# BIAS DETECTION
# =============================================================================

class BiasDetector:
    """
    Detects known bias patterns in entity weights.
    """
    
    @staticmethod
    def detect_source_correlation(
        all_entities: EntityInputSet
    ) -> Tuple[bool, float]:
        """
        Detect if entities are heavily correlated by source.
        
        Returns: (is_biased, correlation_score)
        """
        sources = [e.source_id for e in all_entities if e.source_id is not None]
        if len(sources) < 2:
            return False, 0.0
        
        source_counts = Counter(sources)
        most_common_count = source_counts.most_common(1)[0][1]
        correlation = most_common_count / len(sources)
        
        # Biased if >60% from same source
        return (correlation > 0.6, correlation)
    
    @staticmethod
    def detect_circular_reinforcement(
        input_data: EntityInputData,
        all_entities: EntityInputSet
    ) -> bool:
        """
        Detect if entity is part of circular reference.
        
        Returns: True if circular reinforcement detected
        """
        if input_data.correlated_entity_ids is None:
            return False
        
        # Check if any correlated entities also reference this one
        entity_id = input_data.entity_id
        for other in all_entities:
            if (other.entity_id in input_data.correlated_entity_ids and
                other.correlated_entity_ids is not None and
                entity_id in other.correlated_entity_ids):
                return True
        
        return False
    
    @staticmethod
    def detect_all_biases(
        input_data: EntityInputData,
        all_entities: EntityInputSet
    ) -> Tuple[BiasType, ...]:
        """
        Run all bias detectors and return detected biases.
        """
        biases = []
        
        # Source correlation
        is_correlated, _ = BiasDetector.detect_source_correlation(all_entities)
        if is_correlated:
            biases.append(BiasType.SOURCE_CORRELATION)
        
        # Circular reinforcement
        if BiasDetector.detect_circular_reinforcement(input_data, all_entities):
            biases.append(BiasType.CIRCULAR_REINFORCEMENT)
        
        return tuple(biases)


# =============================================================================
# COMPOSITE WEIGHT CALCULATOR
# =============================================================================

class CompositeWeightCalculator:
    """
    Combines component scores into final composite weight.
    Provides full breakdown and explanation.
    """
    
    @staticmethod
    def combine_weighted_mean(
        component_scores: List[ComponentScore],
        config: ScoringConfig
    ) -> float:
        """Weighted arithmetic mean."""
        return sum(cs.weighted_score for cs in component_scores)
    
    @staticmethod
    def combine_geometric_mean(
        component_scores: List[ComponentScore],
        config: ScoringConfig
    ) -> float:
        """Geometric mean (penalizes low outliers)."""
        product = 1.0
        for cs in component_scores:
            # Add small epsilon to avoid zero
            product *= (cs.raw_score + 0.001) ** config.component_weights[cs.component]
        return min(1.0, product)
    
    @staticmethod
    def combine_harmonic_mean(
        component_scores: List[ComponentScore],
        config: ScoringConfig
    ) -> float:
        """Harmonic mean (very conservative, dominated by lowest)."""
        if not component_scores:
            return 0.0
        
        weighted_reciprocals = 0.0
        total_weight = 0.0
        
        for cs in component_scores:
            weight = config.component_weights[cs.component]
            # Avoid division by zero
            score = max(0.001, cs.raw_score)
            weighted_reciprocals += weight / score
            total_weight += weight
        
        if weighted_reciprocals == 0:
            return 0.0
        
        return total_weight / weighted_reciprocals
    
    @staticmethod
    def combine_min(
        component_scores: List[ComponentScore],
        config: ScoringConfig
    ) -> float:
        """Minimum (worst-case scenario)."""
        if not component_scores:
            return 0.0
        return min(cs.raw_score for cs in component_scores)
    
    @staticmethod
    def calculate(
        component_scores: List[ComponentScore],
        config: ScoringConfig,
        penalties: Optional[List[str]] = None,
        warnings: Optional[List[str]] = None
    ) -> Tuple[float, float, WeightBreakdown]:
        """
        Calculate composite weight with full breakdown.
        
        Returns: (composite_weight, uncertainty_margin, breakdown)
        """
        penalties = penalties or []
        warnings = warnings or []
        
        # Apply component weights to raw scores
        for cs in component_scores:
            cs.component_weight = config.component_weights[cs.component]
            cs.weighted_score = cs.raw_score * cs.component_weight
        
        # Combine according to strategy
        if config.combination_strategy == WeightingStrategy.WEIGHTED_MEAN:
            composite = CompositeWeightCalculator.combine_weighted_mean(
                component_scores, config
            )
        elif config.combination_strategy == WeightingStrategy.GEOMETRIC_MEAN:
            composite = CompositeWeightCalculator.combine_geometric_mean(
                component_scores, config
            )
        elif config.combination_strategy == WeightingStrategy.HARMONIC_MEAN:
            composite = CompositeWeightCalculator.combine_harmonic_mean(
                component_scores, config
            )
        elif config.combination_strategy == WeightingStrategy.MIN:
            composite = CompositeWeightCalculator.combine_min(
                component_scores, config
            )
        else:
            # Default to weighted mean
            composite = CompositeWeightCalculator.combine_weighted_mean(
                component_scores, config
            )
        
        # Apply penalties
        if "circular_reinforcement" in penalties:
            composite *= (1.0 - config.circular_penalty)
        
        # Ensure bounds
        composite = max(0.0, min(1.0, composite))
        
        # Calculate uncertainty margin
        if config.uncertainty_margin_enabled:
            # Uncertainty from variance in component scores
            scores = [cs.raw_score for cs in component_scores]
            mean_score = sum(scores) / len(scores) if scores else 0.5
            variance = sum((s - mean_score) ** 2 for s in scores) / len(scores) if scores else 0.0
            std_dev = math.sqrt(variance)
            uncertainty = min(0.3, std_dev)  # Cap at 0.3
        else:
            uncertainty = 0.0
        
        breakdown = WeightBreakdown(
            component_scores=tuple(component_scores),
            combination_strategy=config.combination_strategy,
            composite_weight=composite,
            uncertainty_margin=uncertainty,
            penalties_applied=tuple(penalties),
            warnings=tuple(warnings)
        )
        
        return composite, uncertainty, breakdown


# =============================================================================
# MAIN WEIGHT CALCULATION ENGINE
# =============================================================================

class WeightCalculationEngine:
    """
    Main orchestrator for weight calculation.
    Calculates weights for all entities in a conflict.
    """
    
    def __init__(self, config: Optional[ScoringConfig] = None):
        self.config = config or ScoringConfig.default()
    
    def calculate_entity_weight(
        self,
        input_data: EntityInputData,
        all_entities: EntityInputSet
    ) -> WeightedEntity:
        """
        Calculate complete weight for a single entity.
        """
        warnings = []
        penalties = []
        
        # Calculate individual components
        authority = AuthorityCalculator.calculate(input_data)
        confidence = ConfidenceCalculator.calculate(input_data)
        reliability = ReliabilityCalculator.calculate(input_data)
        context_fit = ContextFitCalculator.calculate(input_data)
        temporal_decay = TemporalDecayCalculator.calculate(
            input_data,
            self.config.temporal_half_life_seconds
        )
        diversity = DiversityCalculator.calculate(
            input_data,
            all_entities,
            self.config.diversity_threshold
        )
        
        component_scores = [
            authority, confidence, reliability,
            context_fit, temporal_decay, diversity
        ]
        
        # Detect biases
        biases = BiasDetector.detect_all_biases(input_data, all_entities)
        
        if BiasType.CIRCULAR_REINFORCEMENT in biases:
            penalties.append("circular_reinforcement")
            warnings.append("Circular reinforcement detected - weight reduced")
        
        if BiasType.SOURCE_CORRELATION in biases:
            warnings.append("High source correlation detected")
        
        # Low data completeness warning
        if input_data.data_completeness_score < 0.5:
            warnings.append(
                f"Low data completeness ({input_data.data_completeness_score:.1%}) "
                "- confidence reduced"
            )
        
        # Calculate composite weight
        composite, uncertainty, breakdown = CompositeWeightCalculator.calculate(
            component_scores,
            self.config,
            penalties,
            warnings
        )
        
        # Build explanation
        explanation = {
            "strategy": self.config.combination_strategy.value,
            "component_breakdown": {
                cs.component.value: {
                    "raw": cs.raw_score,
                    "weighted": cs.weighted_score,
                    "weight": cs.component_weight
                }
                for cs in component_scores
            },
            "biases_detected": [b.value for b in biases],
            "penalties": penalties,
            "warnings": warnings
        }
        
        return WeightedEntity(
            entity_id=input_data.entity_id,
            entity_type=input_data.entity_type,
            conflict_id=input_data.conflict_id,
            authority_weight=authority.raw_score,
            confidence_score=confidence.raw_score,
            reliability_score=reliability.raw_score,
            context_fit_score=context_fit.raw_score,
            temporal_decay_factor=temporal_decay.raw_score,
            diversity_score=diversity.raw_score,
            composite_weight=composite,
            uncertainty_margin=uncertainty,
            weight_breakdown=breakdown,
            weight_explanation=explanation
        )
    
    def calculate_conflict_weights(
        self,
        conflict_id: str,
        conflict_type: str,
        entities: EntityInputSet
    ) -> WeightedConflict:
        """
        Calculate weights for all entities in a conflict.
        """
        weighted_entities = []
        
        for entity_input in entities:
            weighted = self.calculate_entity_weight(entity_input, entities)
            weighted_entities.append(weighted)
        
        # Detect conflict-level biases
        biases = []
        is_correlated, _ = BiasDetector.detect_source_correlation(entities)
        if is_correlated:
            biases.append(BiasType.SOURCE_CORRELATION)
        
        return WeightedConflict(
            conflict_id=conflict_id,
            conflict_type=conflict_type,
            entities=tuple(weighted_entities),
            scoring_config=self.config,
            detected_biases=tuple(biases)
        )


# =============================================================================
# CONVENIENCE FUNCTION
# =============================================================================

def calculate_weights(
    conflict_id: str,
    conflict_type: str,
    entities: EntityInputSet,
    config: Optional[ScoringConfig] = None
) -> WeightedConflict:
    """
    Convenience function for one-shot weight calculation.
    
    Usage:
        weighted_conflict = calculate_weights(
            conflict_id="CONF-123",
            conflict_type="RULE_CONTRADICTION",
            entities=entity_inputs
        )
    """
    engine = WeightCalculationEngine(config)
    return engine.calculate_conflict_weights(conflict_id, conflict_type, entities)
