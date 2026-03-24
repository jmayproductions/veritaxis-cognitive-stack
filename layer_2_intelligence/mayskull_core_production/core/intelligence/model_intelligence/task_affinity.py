# ═══════════════════════════════════════════════════════════════════════════════
# ModelIntelligenceCore - Task Affinity Engine
# ═══════════════════════════════════════════════════════════════════════════════
# Maps task types to optimal models using semantic understanding.
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

import logging
from typing import Dict, List, Optional, Tuple
from decimal import Decimal

from .schemas import (
    ModelProfile,
    TaskType,
    TaskAffinityScore,
    SpecializationDomain,
)
from .scoring import ScoringEngine

logger = logging.getLogger(__name__)


class TaskAffinityEngine:
    """
    Semantic task-to-model mapping engine.
    
    Computes affinity scores between task types and models based on:
    - Model specialization domains
    - Historical performance
    - Reasoning requirements
    - Quality expectations
    """
    
    # Task type to domain mapping
    TASK_DOMAIN_MAP = {
        TaskType.CODE_GENERATION: {SpecializationDomain.CODE},
        TaskType.CODE_REVIEW: {SpecializationDomain.CODE, SpecializationDomain.ANALYSIS},
        TaskType.MATH: {SpecializationDomain.MATH, SpecializationDomain.REASONING},
        TaskType.SCIENCE: {SpecializationDomain.SCIENCE, SpecializationDomain.REASONING},
        TaskType.CREATIVE_WRITING: {SpecializationDomain.CREATIVE},
        TaskType.CHAT: {SpecializationDomain.CHAT, SpecializationDomain.GENERAL},
        TaskType.REASONING: {SpecializationDomain.REASONING},
        TaskType.ANALYSIS: {SpecializationDomain.ANALYSIS, SpecializationDomain.REASONING},
        TaskType.CLASSIFICATION: {SpecializationDomain.CLASSIFICATION},
        TaskType.SUMMARIZATION: {SpecializationDomain.SUMMARIZATION},
        TaskType.QUESTION_ANSWERING: {SpecializationDomain.GENERAL, SpecializationDomain.REASONING},
        TaskType.TRANSLATION: {SpecializationDomain.GENERAL},
        TaskType.EXTRACTION: {SpecializationDomain.ANALYSIS},
        TaskType.PLANNING: {SpecializationDomain.REASONING},
        TaskType.CRITIQUE: {SpecializationDomain.ANALYSIS, SpecializationDomain.REASONING},
    }
    
    # Task complexity scores (0-1, affects reasoning requirement)
    TASK_COMPLEXITY = {
        TaskType.CHAT: 0.3,
        TaskType.CLASSIFICATION: 0.4,
        TaskType.SUMMARIZATION: 0.5,
        TaskType.TRANSLATION: 0.5,
        TaskType.EXTRACTION: 0.6,
        TaskType.QUESTION_ANSWERING: 0.6,
        TaskType.CODE_GENERATION: 0.7,
        TaskType.ANALYSIS: 0.7,
        TaskType.CODE_REVIEW: 0.75,
        TaskType.CREATIVE_WRITING: 0.6,
        TaskType.REASONING: 0.8,
        TaskType.MATH: 0.85,
        TaskType.SCIENCE: 0.85,
        TaskType.PLANNING: 0.9,
        TaskType.CRITIQUE: 0.75,
    }
    
    def __init__(self):
        """Initialize task affinity engine."""
        self._scoring_engine = ScoringEngine()
    
    def compute_affinity(
        self,
        profile: ModelProfile,
        task_type: TaskType,
    ) -> TaskAffinityScore:
        """
        Compute affinity score between a model and task type.
        
        Args:
            profile: Model profile
            task_type: Task type
            
        Returns:
            Task affinity score with reasoning
        """
        # Check if model has explicit affinity data
        if task_type in profile.task_affinities:
            return profile.task_affinities[task_type]
        
        # Compute heuristic affinity
        return self._compute_heuristic_affinity(profile, task_type)
    
    def _compute_heuristic_affinity(
        self,
        profile: ModelProfile,
        task_type: TaskType,
    ) -> TaskAffinityScore:
        """
        Compute affinity using heuristic rules when no explicit data exists.
        """
        affinity_components = []
        reasoning_parts = []
        
        # 1. Domain overlap (40% weight)
        domain_score, domain_reason = self._score_domain_overlap(profile, task_type)
        affinity_components.append(('domain', domain_score, 0.40))
        reasoning_parts.append(domain_reason)
        
        # 2. Reasoning capability (30% weight)
        reasoning_score, reasoning_reason = self._score_reasoning_fit(profile, task_type)
        affinity_components.append(('reasoning', reasoning_score, 0.30))
        reasoning_parts.append(reasoning_reason)
        
        # 3. Known optimal tasks (20% weight)
        optimal_score, optimal_reason = self._score_optimal_tasks(profile, task_type)
        affinity_components.append(('optimal', optimal_score, 0.20))
        reasoning_parts.append(optimal_reason)
        
        # 4. Capability match (10% weight)
        capability_score, capability_reason = self._score_capability_match(profile, task_type)
        affinity_components.append(('capability', capability_score, 0.10))
        reasoning_parts.append(capability_reason)
        
        # Compute weighted affinity
        affinity_score = sum(score * weight for _, score, weight in affinity_components)
        
        # Estimate latency (use profile P95)
        expected_latency = profile.dimensions.latency_p95_ms
        
        # Estimate cost (assume 500 input, 150 output tokens)
        from .cost_model import CostModel
        cost_model = CostModel()
        expected_cost = cost_model.estimate_request_cost(
            profile.economics,
            input_tokens=500,
            output_tokens=150
        )
        
        # Expected quality (based on affinity and reasoning)
        expected_quality = affinity_score * 0.7 + reasoning_score * 0.3
        
        # Confidence (lower for heuristic)
        confidence = 0.6
        
        # Recommendation
        recommended = affinity_score >= 0.7
        
        # Find alternatives if not recommended
        alternative_models = []
        if not recommended:
            # Would query registry for better alternatives
            pass
        
        reasoning = " | ".join(reasoning_parts)
        
        return TaskAffinityScore(
            task_type=task_type,
            affinity_score=affinity_score,
            confidence=confidence,
            reasoning=reasoning,
            expected_quality=expected_quality,
            expected_latency_ms=expected_latency,
            expected_cost_usd=expected_cost,
            recommended=recommended,
            alternative_models=alternative_models,
        )
    
    def _score_domain_overlap(
        self,
        profile: ModelProfile,
        task_type: TaskType,
    ) -> Tuple[float, str]:
        """Score domain specialization overlap."""
        required_domains = self.TASK_DOMAIN_MAP.get(task_type, set())
        model_domains = profile.dimensions.specialization_domains
        
        if not required_domains:
            return 0.5, "No specific domain requirements"
        
        overlap = required_domains & model_domains
        overlap_ratio = len(overlap) / len(required_domains)
        
        if overlap_ratio == 1.0:
            return 1.0, f"Perfect domain match: {', '.join(d.value for d in overlap)}"
        elif overlap_ratio >= 0.5:
            return 0.7, f"Partial domain match: {', '.join(d.value for d in overlap)}"
        else:
            return 0.3, "Limited domain specialization for this task"
    
    def _score_reasoning_fit(
        self,
        profile: ModelProfile,
        task_type: TaskType,
    ) -> Tuple[float, str]:
        """Score reasoning capability fit."""
        required_reasoning = self.TASK_COMPLEXITY.get(task_type, 0.5)
        model_reasoning = profile.dimensions.reasoning_depth
        
        if model_reasoning >= required_reasoning:
            excess = model_reasoning - required_reasoning
            if excess < 0.1:
                return 1.0, f"Reasoning capability matches requirement ({model_reasoning:.2f})"
            else:
                return 0.9, f"Reasoning exceeds requirement (may be over-powered)"
        else:
            shortfall = required_reasoning - model_reasoning
            score = max(0.0, 1.0 - shortfall * 2)
            return score, f"Reasoning below requirement (gap: {shortfall:.2f})"
    
    def _score_optimal_tasks(
        self,
        profile: ModelProfile,
        task_type: TaskType,
    ) -> Tuple[float, str]:
        """Score based on known optimal task types."""
        if task_type in profile.dimensions.optimal_task_types:
            return 1.0, "Listed as optimal task type"
        else:
            return 0.5, "Not explicitly optimized for this task"
    
    def _score_capability_match(
        self,
        profile: ModelProfile,
        task_type: TaskType,
    ) -> Tuple[float, str]:
        """Score capability requirements match."""
        # Task-specific capability requirements
        if task_type == TaskType.CODE_GENERATION:
            if profile.capabilities.can_generate_code:
                return 1.0, "Code generation capability available"
            else:
                return 0.3, "No specific code generation capability"
        
        # Default: general capability is sufficient
        return 0.7, "General capabilities sufficient"
    
    def rank_models_for_task(
        self,
        profiles: Dict[str, ModelProfile],
        task_type: TaskType,
        top_k: int = 5,
    ) -> List[Tuple[str, TaskAffinityScore]]:
        """
        Rank models by affinity for a task type.
        
        Args:
            profiles: Model profiles to rank
            task_type: Task type
            top_k: Number of top models to return
            
        Returns:
            List of (model_id, affinity_score) tuples, sorted by affinity
        """
        scored_models = []
        
        for model_id, profile in profiles.items():
            affinity = self.compute_affinity(profile, task_type)
            scored_models.append((model_id, affinity))
        
        # Sort by affinity score (descending)
        scored_models.sort(key=lambda x: x[1].affinity_score, reverse=True)
        
        return scored_models[:top_k]


__all__ = ["TaskAffinityEngine"]
