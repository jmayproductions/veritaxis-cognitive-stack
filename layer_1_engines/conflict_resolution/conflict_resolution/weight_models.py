"""
Weight & Confidence Engine - Data Models
=========================================
Production-grade weight assignment and confidence scoring framework.
Part of the ITT++ Deterministic Decision Engine.

This module defines:
- Weight component types (authority, confidence, reliability, etc.)
- Weighted entity data structures
- Scoring configuration models
- Audit trail for weight calculations

Design Principles:
- Scores are NOT interchangeable (each measures different dimension)
- Composite weights are EXPLAINABLE (full breakdown required)
- Missing data reduces confidence (no neutral assumptions)
- Circular reinforcement is detected and penalized
- All scoring is deterministic (no randomness, no ML)

Author: Weight & Confidence Engine v1.0
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Dict, List, Optional, Tuple


# =============================================================================
# WEIGHT COMPONENT ENUMERATION
# =============================================================================

class WeightComponent(Enum):
    """
    Individual components that contribute to final composite weight.
    Each component measures a distinct dimension and is NOT interchangeable.
    """
    
    # Structural importance (e.g., system rule > heuristic rule)
    AUTHORITY = "AUTHORITY"
    
    # Certainty of the assertion given available evidence
    CONFIDENCE = "CONFIDENCE"
    
    # Historical accuracy of the entity
    RELIABILITY = "RELIABILITY"
    
    # How well the entity applies to the current context
    CONTEXT_FIT = "CONTEXT_FIT"
    
    # How relevance degrades over time
    TEMPORAL_DECAY = "TEMPORAL_DECAY"
    
    # Penalty for lack of source diversity
    DIVERSITY_PENALTY = "DIVERSITY_PENALTY"


class WeightingStrategy(Enum):
    """
    Strategy for combining weight components into composite score.
    Each strategy has different mathematical properties.
    """
    
    # Weighted arithmetic mean (default, balanced)
    WEIGHTED_MEAN = "WEIGHTED_MEAN"
    
    # Geometric mean (penalizes low outliers heavily)
    GEOMETRIC_MEAN = "GEOMETRIC_MEAN"
    
    # Harmonic mean (most conservative, dominated by lowest score)
    HARMONIC_MEAN = "HARMONIC_MEAN"
    
    # Minimum (worst-case, very conservative)
    MIN = "MIN"
    
    # Custom formula (must be explicitly defined)
    CUSTOM = "CUSTOM"


class BiasType(Enum):
    """
    Known bias types that can affect weight calculations.
    Used for audit and mitigation.
    """
    
    # Entities from same source artificially agree
    SOURCE_CORRELATION = "SOURCE_CORRELATION"
    
    # Circular reference between entities
    CIRCULAR_REINFORCEMENT = "CIRCULAR_REINFORCEMENT"
    
    # Recent entities favored regardless of quality
    RECENCY_BIAS = "RECENCY_BIAS"
    
    # High authority overrides all other signals
    AUTHORITY_DOMINANCE = "AUTHORITY_DOMINANCE"
    
    # Consensus manufactured by quantity not quality
    BANDWAGON_EFFECT = "BANDWAGON_EFFECT"
    
    # Missing data assumed neutral instead of reducing confidence
    MISSING_DATA_NEUTRALITY = "MISSING_DATA_NEUTRALITY"


# =============================================================================
# SCORING CONFIGURATION
# =============================================================================

@dataclass
class ScoringConfig:
    """
    Configuration for weight calculation.
    Defines how each component contributes to composite weight.
    """
    
    # Weight of each component (must sum to 1.0)
    component_weights: Dict[WeightComponent, float]
    
    # Strategy for combining components
    combination_strategy: WeightingStrategy = WeightingStrategy.WEIGHTED_MEAN
    
    # Temporal decay parameters
    temporal_half_life_seconds: float = 3600.0  # 1 hour default
    temporal_decay_enabled: bool = True
    
    # Diversity penalty parameters
    diversity_penalty_enabled: bool = True
    diversity_threshold: float = 0.3  # Below this diversity, penalty applies
    
    # Confidence degradation for missing data
    missing_data_penalty: float = 0.2  # Reduce score by 20% per missing component
    
    # Circular reinforcement detection
    detect_circular_reinforcement: bool = True
    circular_penalty: float = 0.5  # Reduce score by 50% if circular
    
    # Uncertainty margin calculation
    uncertainty_margin_enabled: bool = True
    
    def __post_init__(self):
        """Validate configuration."""
        self._validate()
    
    def _validate(self) -> None:
        """Ensure configuration is valid."""
        # Check weights sum to 1.0
        total = sum(self.component_weights.values())
        if not (0.99 <= total <= 1.01):  # Allow small floating point error
            raise ValueError(f"Component weights must sum to 1.0, got {total}")
        
        # Check all weights are 0.0-1.0
        for component, weight in self.component_weights.items():
            if not (0.0 <= weight <= 1.0):
                raise ValueError(f"{component} weight must be 0.0-1.0, got {weight}")
        
        # Check penalty values
        if not (0.0 <= self.missing_data_penalty <= 1.0):
            raise ValueError(f"missing_data_penalty must be 0.0-1.0")
        
        if not (0.0 <= self.circular_penalty <= 1.0):
            raise ValueError(f"circular_penalty must be 0.0-1.0")
    
    @staticmethod
    def default() -> ScoringConfig:
        """Create default balanced configuration."""
        return ScoringConfig(
            component_weights={
                WeightComponent.AUTHORITY: 0.25,
                WeightComponent.CONFIDENCE: 0.25,
                WeightComponent.RELIABILITY: 0.20,
                WeightComponent.CONTEXT_FIT: 0.15,
                WeightComponent.TEMPORAL_DECAY: 0.10,
                WeightComponent.DIVERSITY_PENALTY: 0.05,
            },
            combination_strategy=WeightingStrategy.WEIGHTED_MEAN
        )
    
    @staticmethod
    def conservative() -> ScoringConfig:
        """Create conservative configuration (penalizes low scores)."""
        return ScoringConfig(
            component_weights={
                WeightComponent.AUTHORITY: 0.20,
                WeightComponent.CONFIDENCE: 0.30,
                WeightComponent.RELIABILITY: 0.25,
                WeightComponent.CONTEXT_FIT: 0.15,
                WeightComponent.TEMPORAL_DECAY: 0.05,
                WeightComponent.DIVERSITY_PENALTY: 0.05,
            },
            combination_strategy=WeightingStrategy.HARMONIC_MEAN
        )
    
    @staticmethod
    def authority_driven() -> ScoringConfig:
        """Create authority-driven configuration."""
        return ScoringConfig(
            component_weights={
                WeightComponent.AUTHORITY: 0.50,
                WeightComponent.CONFIDENCE: 0.20,
                WeightComponent.RELIABILITY: 0.15,
                WeightComponent.CONTEXT_FIT: 0.10,
                WeightComponent.TEMPORAL_DECAY: 0.03,
                WeightComponent.DIVERSITY_PENALTY: 0.02,
            },
            combination_strategy=WeightingStrategy.WEIGHTED_MEAN
        )


# =============================================================================
# WEIGHT BREAKDOWN (AUDIT TRAIL)
# =============================================================================

@dataclass
class ComponentScore:
    """
    Individual component score with explanation.
    Provides full transparency into how score was calculated.
    """
    component: WeightComponent
    raw_score: float  # 0.0-1.0, before weighting
    weighted_score: float  # After applying component weight
    component_weight: float  # Weight used from config
    explanation: str  # Human-readable explanation
    inputs: Dict[str, any]  # Machine-readable inputs used
    
    def to_dict(self) -> dict:
        return {
            "component": self.component.value,
            "raw_score": self.raw_score,
            "weighted_score": self.weighted_score,
            "component_weight": self.component_weight,
            "explanation": self.explanation,
            "inputs": self.inputs
        }


@dataclass
class WeightBreakdown:
    """
    Complete breakdown of how composite weight was calculated.
    Ensures full explainability and auditability.
    """
    component_scores: Tuple[ComponentScore, ...]
    combination_strategy: WeightingStrategy
    composite_weight: float  # Final calculated weight
    uncertainty_margin: float  # ±uncertainty
    penalties_applied: Tuple[str, ...]  # List of penalties (e.g., "circular_reinforcement")
    warnings: Tuple[str, ...]  # Non-fatal issues detected
    calculation_timestamp: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    
    @property
    def total_weighted_score(self) -> float:
        """Sum of all weighted component scores."""
        return sum(cs.weighted_score for cs in self.component_scores)
    
    @property
    def has_penalties(self) -> bool:
        """True if any penalties were applied."""
        return len(self.penalties_applied) > 0
    
    @property
    def has_warnings(self) -> bool:
        """True if any warnings were issued."""
        return len(self.warnings) > 0
    
    def to_dict(self) -> dict:
        return {
            "component_scores": [cs.to_dict() for cs in self.component_scores],
            "combination_strategy": self.combination_strategy.value,
            "composite_weight": self.composite_weight,
            "uncertainty_margin": self.uncertainty_margin,
            "total_weighted_score": self.total_weighted_score,
            "penalties_applied": list(self.penalties_applied),
            "warnings": list(self.warnings),
            "has_penalties": self.has_penalties,
            "has_warnings": self.has_warnings,
            "calculation_timestamp": self.calculation_timestamp.isoformat()
        }


# =============================================================================
# WEIGHTED ENTITY (PRIMARY OUTPUT)
# =============================================================================

@dataclass
class WeightedEntity:
    """
    An entity from a conflict with all weight components calculated.
    This is the primary output of the weight calculation engine.
    
    INVARIANTS:
    - All scores are 0.0-1.0
    - composite_weight has full explainable breakdown
    - Reproducibility guaranteed through deterministic calculation
    """
    
    # Entity identification
    entity_id: str
    entity_type: str  # "signal", "rule", "agent", "override"
    conflict_id: str  # Which conflict this entity is involved in
    
    # Individual weight components (0.0-1.0)
    authority_weight: float
    confidence_score: float
    reliability_score: float
    context_fit_score: float
    temporal_decay_factor: float
    diversity_score: float  # 1.0 = high diversity, 0.0 = no diversity
    
    # Composite weight and explanation
    composite_weight: float  # Final weighted score
    uncertainty_margin: float  # ±uncertainty
    weight_breakdown: WeightBreakdown  # Full audit trail
    
    # Machine-readable explanation
    weight_explanation: Dict[str, any]
    
    # Metadata
    calculation_timestamp: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    reproducibility_hash: str = ""
    
    def __post_init__(self):
        """Validate after initialization."""
        self._validate()
        if not self.reproducibility_hash:
            self.reproducibility_hash = self._compute_hash()
    
    def _validate(self) -> None:
        """Enforce data invariants."""
        scores = {
            "authority_weight": self.authority_weight,
            "confidence_score": self.confidence_score,
            "reliability_score": self.reliability_score,
            "context_fit_score": self.context_fit_score,
            "temporal_decay_factor": self.temporal_decay_factor,
            "diversity_score": self.diversity_score,
            "composite_weight": self.composite_weight,
            "uncertainty_margin": self.uncertainty_margin,
        }
        
        for name, value in scores.items():
            if not (0.0 <= value <= 1.0):
                raise ValueError(f"{name} must be 0.0-1.0, got {value}")
    
    def _compute_hash(self) -> str:
        """Compute deterministic hash of entity weights."""
        hasher = hashlib.sha256()
        
        # Hash all components in deterministic order
        data = (
            self.entity_id,
            self.entity_type,
            self.conflict_id,
            self.authority_weight,
            self.confidence_score,
            self.reliability_score,
            self.context_fit_score,
            self.temporal_decay_factor,
            self.diversity_score,
        )
        
        for item in data:
            hasher.update(str(item).encode('utf-8'))
        
        return hasher.hexdigest()
    
    @property
    def is_high_confidence(self) -> bool:
        """True if confidence score is high (>0.7)."""
        return self.confidence_score > 0.7
    
    @property
    def is_low_confidence(self) -> bool:
        """True if confidence score is low (<0.3)."""
        return self.confidence_score < 0.3
    
    @property
    def is_high_authority(self) -> bool:
        """True if authority weight is high (>0.7)."""
        return self.authority_weight > 0.7
    
    @property
    def is_temporally_stale(self) -> bool:
        """True if temporal decay is significant (<0.5)."""
        return self.temporal_decay_factor < 0.5
    
    @property
    def effective_weight(self) -> float:
        """
        Composite weight adjusted for uncertainty.
        Returns the lower bound (conservative estimate).
        """
        return max(0.0, self.composite_weight - self.uncertainty_margin)
    
    def to_dict(self) -> dict:
        """Convert to dictionary for serialization."""
        return {
            "entity_id": self.entity_id,
            "entity_type": self.entity_type,
            "conflict_id": self.conflict_id,
            "authority_weight": self.authority_weight,
            "confidence_score": self.confidence_score,
            "reliability_score": self.reliability_score,
            "context_fit_score": self.context_fit_score,
            "temporal_decay_factor": self.temporal_decay_factor,
            "diversity_score": self.diversity_score,
            "composite_weight": self.composite_weight,
            "uncertainty_margin": self.uncertainty_margin,
            "effective_weight": self.effective_weight,
            "weight_breakdown": self.weight_breakdown.to_dict(),
            "weight_explanation": self.weight_explanation,
            "calculation_timestamp": self.calculation_timestamp.isoformat(),
            "reproducibility_hash": self.reproducibility_hash,
            "flags": {
                "high_confidence": self.is_high_confidence,
                "low_confidence": self.is_low_confidence,
                "high_authority": self.is_high_authority,
                "temporally_stale": self.is_temporally_stale,
            }
        }
    
    def to_json(self) -> str:
        """Serialize to JSON string."""
        return json.dumps(self.to_dict(), indent=2, default=str)


# =============================================================================
# WEIGHTED CONFLICT (COLLECTION OF WEIGHTED ENTITIES)
# =============================================================================

@dataclass
class WeightedConflict:
    """
    A conflict with all involved entities weighted and scored.
    Provides comparative analysis across entities.
    """
    conflict_id: str
    conflict_type: str
    entities: Tuple[WeightedEntity, ...]
    scoring_config: ScoringConfig
    detected_biases: Tuple[BiasType, ...]
    calculation_timestamp: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    
    @property
    def entity_count(self) -> int:
        """Number of entities in conflict."""
        return len(self.entities)
    
    @property
    def highest_weight_entity(self) -> WeightedEntity:
        """Entity with highest composite weight."""
        return max(self.entities, key=lambda e: e.composite_weight)
    
    @property
    def lowest_weight_entity(self) -> WeightedEntity:
        """Entity with lowest composite weight."""
        return min(self.entities, key=lambda e: e.composite_weight)
    
    @property
    def weight_spread(self) -> float:
        """Difference between highest and lowest weight."""
        return self.highest_weight_entity.composite_weight - self.lowest_weight_entity.composite_weight
    
    @property
    def average_weight(self) -> float:
        """Mean composite weight across all entities."""
        if not self.entities:
            return 0.0
        return sum(e.composite_weight for e in self.entities) / len(self.entities)
    
    @property
    def average_confidence(self) -> float:
        """Mean confidence score across all entities."""
        if not self.entities:
            return 0.0
        return sum(e.confidence_score for e in self.entities) / len(self.entities)
    
    @property
    def has_clear_leader(self) -> bool:
        """True if one entity significantly outweighs others (spread > 0.3)."""
        return self.weight_spread > 0.3
    
    @property
    def is_deadlocked(self) -> bool:
        """True if all entities have similar weights (spread < 0.1)."""
        return self.weight_spread < 0.1
    
    @property
    def all_low_confidence(self) -> bool:
        """True if all entities have low confidence."""
        return all(e.is_low_confidence for e in self.entities)
    
    def entities_by_weight(self, descending: bool = True) -> Tuple[WeightedEntity, ...]:
        """Return entities sorted by composite weight."""
        return tuple(sorted(
            self.entities,
            key=lambda e: e.composite_weight,
            reverse=descending
        ))
    
    def entities_by_confidence(self, descending: bool = True) -> Tuple[WeightedEntity, ...]:
        """Return entities sorted by confidence score."""
        return tuple(sorted(
            self.entities,
            key=lambda e: e.confidence_score,
            reverse=descending
        ))
    
    def to_dict(self) -> dict:
        return {
            "conflict_id": self.conflict_id,
            "conflict_type": self.conflict_type,
            "entity_count": self.entity_count,
            "entities": [e.to_dict() for e in self.entities],
            "detected_biases": [b.value for b in self.detected_biases],
            "statistics": {
                "highest_weight": self.highest_weight_entity.composite_weight,
                "lowest_weight": self.lowest_weight_entity.composite_weight,
                "weight_spread": self.weight_spread,
                "average_weight": self.average_weight,
                "average_confidence": self.average_confidence,
                "has_clear_leader": self.has_clear_leader,
                "is_deadlocked": self.is_deadlocked,
                "all_low_confidence": self.all_low_confidence,
            },
            "scoring_config": {
                "strategy": self.scoring_config.combination_strategy.value,
                "component_weights": {k.value: v for k, v in self.scoring_config.component_weights.items()}
            },
            "calculation_timestamp": self.calculation_timestamp.isoformat()
        }
    
    def to_json(self) -> str:
        return json.dumps(self.to_dict(), indent=2, default=str)


# =============================================================================
# ENTITY INPUT DATA (REQUIRED FOR WEIGHT CALCULATION)
# =============================================================================

@dataclass
class EntityInputData:
    """
    Input data required to calculate weights for an entity.
    All fields are optional but missing data reduces confidence.
    """
    
    # Identity
    entity_id: str
    entity_type: str  # "signal", "rule", "agent", "override"
    conflict_id: str
    
    # Authority inputs (structural importance)
    authority_level: Optional[int] = None  # 0-10 scale
    entity_source_type: Optional[str] = None  # "system", "user", "external", "heuristic"
    
    # Confidence inputs
    declared_confidence: Optional[float] = None  # Self-reported confidence
    evidence_count: Optional[int] = None  # Number of supporting evidence points
    data_completeness: Optional[float] = None  # Fraction of required data present
    
    # Reliability inputs (historical accuracy)
    historical_accuracy: Optional[float] = None  # Past success rate
    sample_size: Optional[int] = None  # Number of historical samples
    
    # Context fit inputs
    context_tags: Optional[Tuple[str, ...]] = None  # Tags describing current context
    entity_applicable_contexts: Optional[Tuple[str, ...]] = None  # Where entity applies
    context_match_score: Optional[float] = None  # Pre-calculated match
    
    # Temporal inputs
    entity_timestamp: Optional[datetime] = None
    context_timestamp: Optional[datetime] = None
    
    # Diversity inputs
    source_id: Optional[str] = None  # Origin of entity
    correlated_entity_ids: Optional[Tuple[str, ...]] = None  # Entities from same source
    
    # Additional metadata
    metadata: Dict[str, any] = field(default_factory=dict)
    
    @property
    def missing_fields(self) -> List[str]:
        """List of optional fields that are None."""
        missing = []
        optional_fields = [
            'authority_level', 'entity_source_type', 'declared_confidence',
            'evidence_count', 'data_completeness', 'historical_accuracy',
            'sample_size', 'context_tags', 'entity_applicable_contexts',
            'context_match_score', 'entity_timestamp', 'context_timestamp',
            'source_id', 'correlated_entity_ids'
        ]
        for field_name in optional_fields:
            if getattr(self, field_name) is None:
                missing.append(field_name)
        return missing
    
    @property
    def data_completeness_score(self) -> float:
        """Calculate how much input data is present (0.0-1.0)."""
        optional_count = 14  # Number of optional fields
        missing_count = len(self.missing_fields)
        return (optional_count - missing_count) / optional_count
    
    def to_dict(self) -> dict:
        return {
            "entity_id": self.entity_id,
            "entity_type": self.entity_type,
            "conflict_id": self.conflict_id,
            "authority_level": self.authority_level,
            "entity_source_type": self.entity_source_type,
            "declared_confidence": self.declared_confidence,
            "evidence_count": self.evidence_count,
            "data_completeness": self.data_completeness,
            "historical_accuracy": self.historical_accuracy,
            "sample_size": self.sample_size,
            "context_tags": list(self.context_tags) if self.context_tags else None,
            "entity_applicable_contexts": list(self.entity_applicable_contexts) if self.entity_applicable_contexts else None,
            "context_match_score": self.context_match_score,
            "entity_timestamp": self.entity_timestamp.isoformat() if self.entity_timestamp else None,
            "context_timestamp": self.context_timestamp.isoformat() if self.context_timestamp else None,
            "source_id": self.source_id,
            "correlated_entity_ids": list(self.correlated_entity_ids) if self.correlated_entity_ids else None,
            "missing_fields": self.missing_fields,
            "data_completeness_score": self.data_completeness_score,
            "metadata": self.metadata
        }


# =============================================================================
# TYPE ALIASES
# =============================================================================

WeightedEntitySet = Tuple[WeightedEntity, ...]
EntityInputSet = Tuple[EntityInputData, ...]
