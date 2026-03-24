# ═══════════════════════════════════════════════════════════════════════════════
# ModelIntelligenceCore - Intelligent Selector
# ═══════════════════════════════════════════════════════════════════════════════
# Semantic model selection engine.
# Routes requests to optimal models based on multi-dimensional intelligence.
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

import logging
from typing import Dict, List, Optional, Tuple
from datetime import datetime
from decimal import Decimal

from .schemas import (
    ModelProfile,
    SelectionRequest,
    SelectionResult,
    TaskType,
)
from .registry import ModelRegistry
from .scoring import ScoringEngine
from .task_affinity import TaskAffinityEngine
from .cost_model import CostModel
from .latency_model import LatencyModel
from .risk_model import RiskModel

logger = logging.getLogger(__name__)


class IntelligentSelector:
    """
    Intelligent model selection engine.
    
    Uses multi-dimensional analysis to select the optimal model for a request:
    - Task affinity scoring
    - Quality-speed-cost tradeoffs
    - Risk assessment
    - Capability matching
    - Constraint satisfaction
    
    This is NOT rule-based routing. This is semantic intelligence-driven selection.
    """
    
    def __init__(self, registry: ModelRegistry):
        """
        Initialize intelligent selector.
        
        Args:
            registry: Model registry to select from
        """
        self._registry = registry
        self._scoring_engine = ScoringEngine()
        self._task_affinity_engine = TaskAffinityEngine()
        self._cost_model = CostModel()
        self._latency_model = LatencyModel()
        self._risk_model = RiskModel()
        
        # Selection history for learning
        self._selection_history: List[Dict] = []
    
    async def select(
        self,
        request: SelectionRequest,
    ) -> Optional[SelectionResult]:
        """
        Select the optimal model for a request.
        
        Args:
            request: Selection request with requirements and preferences
            
        Returns:
            Selection result with chosen model and reasoning, or None if no valid model
        """
        # Get candidate models
        candidates = self._get_candidate_models(request)
        
        if not candidates:
            logger.warning(f"No candidate models found for task {request.task_type.value}")
            return None
        
        # Score all candidates
        scored_candidates = await self._score_candidates(request, candidates)
        
        if not scored_candidates:
            logger.warning("No candidates passed scoring")
            return None
        
        # Select best model
        best_model_id, best_score = max(scored_candidates, key=lambda x: x[1])
        best_profile = candidates[best_model_id]
        
        # Build selection result
        result = await self._build_selection_result(
            request,
            best_model_id,
            best_profile,
            best_score,
            scored_candidates,
        )
        
        # Record selection for learning
        self._record_selection(request, result)
        
        logger.info(
            f"Selected {best_model_id} for {request.task_type.value} "
            f"(score={best_score:.3f})"
        )
        
        return result
    
    def _get_candidate_models(
        self,
        request: SelectionRequest,
    ) -> Dict[str, ModelProfile]:
        """
        Get candidate models that match hard constraints.
        """
        all_profiles = self._registry.get_all()
        candidates = {}
        
        for model_id, profile in all_profiles.items():
            # Check provider constraints
            if request.allowed_providers:
                if profile.provider not in request.allowed_providers:
                    continue
            
            # Check exclusions
            if request.excluded_models:
                if model_id in request.excluded_models:
                    continue
            
            # Check hard capability requirements
            if request.require_streaming and not profile.capabilities.can_stream:
                continue
            
            if request.require_functions and not profile.capabilities.can_use_tools:
                continue
            
            # Check required capabilities
            if request.required_capabilities:
                model_caps = set()
                if profile.capabilities.can_stream:
                    model_caps.add("streaming")
                if profile.capabilities.can_use_tools:
                    model_caps.add("tools")
                if profile.capabilities.can_process_vision:
                    model_caps.add("vision")
                if profile.capabilities.can_process_audio:
                    model_caps.add("audio")
                
                if not request.required_capabilities.issubset(model_caps):
                    continue
            
            # Check hard latency constraint
            if request.max_latency_ms:
                if profile.dimensions.latency_p95_ms > request.max_latency_ms:
                    continue
            
            # Check hard cost constraint
            if request.max_cost_usd:
                avg_cost = (
                    profile.dimensions.cost_per_input_token * 1000 +
                    profile.dimensions.cost_per_output_token * 1000
                ) / 2
                # Rough estimate for 500 input, 150 output tokens
                estimated_cost = (
                    profile.dimensions.cost_per_input_token * 500 +
                    profile.dimensions.cost_per_output_token * 150
                )
                if estimated_cost > request.max_cost_usd:
                    continue
            
            # Check minimum reasoning requirement
            reasoning_score = self._scoring_engine.score_reasoning(profile.dimensions)
            if reasoning_score < request.min_reasoning_score:
                continue
            
            # Candidate passes all hard constraints
            candidates[model_id] = profile
        
        logger.debug(f"Found {len(candidates)} candidate models")
        return candidates
    
    async def _score_candidates(
        self,
        request: SelectionRequest,
        candidates: Dict[str, ModelProfile],
    ) -> List[Tuple[str, float]]:
        """
        Score candidates using multi-dimensional analysis.
        
        Returns:
            List of (model_id, composite_score) tuples
        """
        scored = []
        
        for model_id, profile in candidates.items():
            # Compute dimensional scores
            quality_score = await self._score_quality(profile, request)
            speed_score = self._score_speed(profile, request)
            cost_score = self._score_cost(profile, request)
            safety_score = self._score_safety(profile, request)
            
            # Weighted composite based on request preferences
            composite_score = (
                quality_score * request.weight_quality +
                speed_score * request.weight_speed +
                cost_score * request.weight_cost +
                safety_score * request.weight_safety
            )
            
            scored.append((model_id, composite_score))
        
        # Sort by composite score (descending)
        scored.sort(key=lambda x: x[1], reverse=True)
        
        return scored
    
    async def _score_quality(
        self,
        profile: ModelProfile,
        request: SelectionRequest,
    ) -> float:
        """Score quality dimension (0-1, higher is better)."""
        # Base on task affinity
        affinity = self._task_affinity_engine.compute_affinity(profile, request.task_type)
        affinity_score = affinity.affinity_score
        
        # Adjust for reasoning capability
        reasoning_score = self._scoring_engine.score_reasoning(profile.dimensions)
        
        # Adjust for reliability
        reliability_score = self._scoring_engine.score_reliability(profile.dimensions)
        
        # Composite quality score
        quality = (
            affinity_score * 0.50 +
            reasoning_score * 0.30 +
            reliability_score * 0.20
        )
        
        return min(1.0, quality)
    
    def _score_speed(
        self,
        profile: ModelProfile,
        request: SelectionRequest,
    ) -> float:
        """Score speed dimension (0-1, higher is better/faster)."""
        return self._scoring_engine.score_latency(profile.dimensions, normalize=True)
    
    def _score_cost(
        self,
        profile: ModelProfile,
        request: SelectionRequest,
    ) -> float:
        """Score cost dimension (0-1, higher is better/cheaper)."""
        return self._scoring_engine.score_cost(profile.dimensions, normalize=True)
    
    def _score_safety(
        self,
        profile: ModelProfile,
        request: SelectionRequest,
    ) -> float:
        """Score safety dimension (0-1, higher is better/safer)."""
        # Base safety score
        safety_score = self._scoring_engine.score_safety(profile.dimensions)
        
        # Penalize risk
        composite_risk_level, risk_score = self._risk_model.assess_composite_risk(
            profile.risk_profile
        )
        risk_penalty = risk_score * 0.3
        
        final_safety = safety_score - risk_penalty
        
        return max(0.0, min(1.0, final_safety))
    
    async def _build_selection_result(
        self,
        request: SelectionRequest,
        selected_model_id: str,
        selected_profile: ModelProfile,
        selection_score: float,
        all_scored: List[Tuple[str, float]],
    ) -> SelectionResult:
        """Build detailed selection result."""
        # Compute score breakdown
        quality_score = await self._score_quality(selected_profile, request)
        speed_score = self._score_speed(selected_profile, request)
        cost_score = self._score_cost(selected_profile, request)
        safety_score = self._score_safety(selected_profile, request)
        
        # Get task affinity for reasoning
        affinity = self._task_affinity_engine.compute_affinity(
            selected_profile,
            request.task_type
        )
        
        # Build reasoning
        reasoning_parts = [
            f"Task: {request.task_type.value}",
            f"Quality: {quality_score:.2f} (affinity={affinity.affinity_score:.2f})",
            f"Speed: {speed_score:.2f} (P95={selected_profile.dimensions.latency_p95_ms:.0f}ms)",
            f"Cost: {cost_score:.2f}",
            f"Safety: {safety_score:.2f}",
            affinity.reasoning,
        ]
        reasoning = " | ".join(reasoning_parts)
        
        # Estimate performance
        expected_latency = affinity.expected_latency_ms
        expected_cost = affinity.expected_cost_usd
        expected_quality = affinity.expected_quality
        
        # Get alternatives (top 5 excluding selected)
        alternatives = [
            (model_id, score)
            for model_id, score in all_scored
            if model_id != selected_model_id
        ][:5]
        
        # Compute confidence
        if len(all_scored) == 1:
            confidence = 0.8  # Only one option
        else:
            # Confidence based on score gap to second-best
            if len(all_scored) > 1:
                second_best_score = all_scored[1][1]
                score_gap = selection_score - second_best_score
                confidence = min(1.0, 0.7 + score_gap * 2)
            else:
                confidence = 0.9
        
        return SelectionResult(
            selected_model_id=selected_model_id,
            selected_provider=selected_profile.provider,
            selection_score=selection_score,
            reasoning=reasoning,
            quality_score=quality_score,
            speed_score=speed_score,
            cost_score=cost_score,
            safety_score=safety_score,
            expected_latency_ms=expected_latency,
            expected_cost_usd=expected_cost,
            expected_quality=expected_quality,
            alternative_models=alternatives,
            selection_timestamp=datetime.utcnow(),
            confidence=confidence,
        )
    
    def _record_selection(
        self,
        request: SelectionRequest,
        result: SelectionResult,
    ) -> None:
        """Record selection for future learning."""
        self._selection_history.append({
            'timestamp': datetime.utcnow(),
            'task_type': request.task_type,
            'selected_model': result.selected_model_id,
            'selection_score': result.selection_score,
            'weights': {
                'quality': request.weight_quality,
                'speed': request.weight_speed,
                'cost': request.weight_cost,
                'safety': request.weight_safety,
            },
        })
        
        # Keep last 1000 selections
        if len(self._selection_history) > 1000:
            self._selection_history = self._selection_history[-1000:]
    
    def get_selection_statistics(self) -> Dict[str, any]:
        """Get selection statistics for analysis."""
        if not self._selection_history:
            return {
                'total_selections': 0,
                'by_task_type': {},
                'by_model': {},
            }
        
        by_task = {}
        by_model = {}
        
        for record in self._selection_history:
            task = record['task_type'].value
            model = record['selected_model']
            
            by_task[task] = by_task.get(task, 0) + 1
            by_model[model] = by_model.get(model, 0) + 1
        
        return {
            'total_selections': len(self._selection_history),
            'by_task_type': by_task,
            'by_model': by_model,
        }


__all__ = ["IntelligentSelector"]
