#!/usr/bin/env python3
"""
CognitiveRouter - Routing Engine
=================================

Core cognitive intelligence routing engine.

Integrates with ModelIntelligenceCore to perform intelligent
model selection based on cognitive classification.

This is NOT API routing - this is cognitive orchestration.
"""

import sys
from pathlib import Path
from datetime import datetime
from typing import Optional

# Add parent to path for ModelIntelligenceCore import
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from S_TIER_LLM_CORE.intelligence.model_intelligence import (
    IntelligentSelector,
    ModelRegistry,
    SelectionRequest as ModelSelectionRequest,
    TaskType,
)

from .schemas import (
    RoutingRequest,
    RoutingDecision,
    CognitiveClassification,
    CognitiveClass,
    RoutingStatistics,
)
from .classifier import CognitiveClassifier


class CognitiveRoutingEngine:
    """
    Cognitive intelligence routing engine.
    
    Performs multi-dimensional cognitive classification and
    intelligent model selection using ModelIntelligenceCore.
    
    This transforms simple model routing into cognitive orchestration.
    """
    
    def __init__(
        self,
        model_registry: ModelRegistry,
        enable_classification: bool = True
    ):
        """
        Initialize cognitive routing engine.
        
        Args:
            model_registry: ModelIntelligenceCore registry
            enable_classification: Enable cognitive classification (vs direct routing)
        """
        self.registry = model_registry
        self.model_selector = IntelligentSelector(model_registry)
        self.classifier = CognitiveClassifier()
        self.enable_classification = enable_classification
        
        # Statistics
        self.stats = RoutingStatistics()
    
    async def route(self, request: RoutingRequest) -> RoutingDecision:
        """
        Perform cognitive routing for a request.
        
        Args:
            request: Routing request
            
        Returns:
            Routing decision with model selection
        """
        self.stats.total_requests += 1
        
        try:
            # Step 1: Cognitive classification (if not provided)
            if request.classification is None and self.enable_classification:
                classification = self.classifier.classify(request)
            else:
                classification = request.classification
            
            # Step 2: Convert cognitive classification to model selection request
            model_request = self._build_model_selection_request(
                request,
                classification
            )
            
            # Step 3: Intelligent model selection
            selection_result = await self.model_selector.select(model_request)
            
            if not selection_result:
                self.stats.failed_routes += 1
                raise ValueError("No suitable model found")
            
            # Step 4: Build routing decision
            routing_decision = self._build_routing_decision(
                selection_result,
                classification,
                request
            )
            
            # Update statistics
            self.stats.successful_routes += 1
            self.stats.model_usage_counts[routing_decision.selected_model_id] = \
                self.stats.model_usage_counts.get(routing_decision.selected_model_id, 0) + 1
            
            if classification:
                cognitive_class_str = classification.cognitive_class.value
                self.stats.cognitive_class_counts[cognitive_class_str] = \
                    self.stats.cognitive_class_counts.get(cognitive_class_str, 0) + 1
            
            return routing_decision
        
        except Exception as e:
            self.stats.failed_routes += 1
            raise
    
    def _build_model_selection_request(
        self,
        routing_request: RoutingRequest,
        classification: Optional[CognitiveClassification]
    ) -> ModelSelectionRequest:
        """
        Convert cognitive classification to model selection request.
        
        This is the bridge between cognitive analysis and model intelligence.
        """
        # Map cognitive class to task type
        task_type = self._map_cognitive_to_task_type(
            classification.cognitive_class if classification else CognitiveClass.REASONING
        )
        
        # Use routing request weights or defaults
        weight_quality = routing_request.weight_quality
        weight_speed = routing_request.weight_speed
        weight_cost = routing_request.weight_cost
        weight_safety = routing_request.weight_safety
        
        # Apply cognitive adjustments
        if classification:
            weight_quality, weight_speed, weight_cost, weight_safety = \
                self._adjust_weights_for_cognition(
                    classification,
                    weight_quality,
                    weight_speed,
                    weight_cost,
                    weight_safety
                )
        
        # Build selection request
        return ModelSelectionRequest(
            task_type=task_type,
            weight_quality=weight_quality,
            weight_speed=weight_speed,
            weight_cost=weight_cost,
            weight_safety=weight_safety,
            max_latency_ms=routing_request.max_latency_ms or \
                (classification.time_constraints.max_latency_ms if classification else None),
            max_cost_usd=routing_request.max_cost_usd or \
                (classification.economic_constraints.max_cost_usd if classification else None),
            min_reasoning_depth=classification.reasoning_requirements.depth.value if classification else None,
            required_capabilities=routing_request.required_capabilities,
            excluded_models=routing_request.excluded_models,
            preferred_providers=routing_request.preferred_providers,
        )
    
    def _map_cognitive_to_task_type(self, cognitive_class: CognitiveClass) -> TaskType:
        """
        Map cognitive class to ModelIntelligenceCore task type.
        
        This semantic mapping connects cognitive analysis to model capabilities.
        """
        mapping = {
            CognitiveClass.REFLEX: TaskType.CLASSIFICATION,
            CognitiveClass.REASONING: TaskType.REASONING,
            CognitiveClass.CREATIVE: TaskType.CREATIVE_WRITING,
            CognitiveClass.ANALYTICAL: TaskType.ANALYSIS,
            CognitiveClass.MEMORY: TaskType.SUMMARIZATION,  # Context-heavy
            CognitiveClass.PLANNING: TaskType.TASK_PLANNING,
            CognitiveClass.SIMULATION: TaskType.SIMULATION,
            CognitiveClass.GOVERNANCE: TaskType.CLASSIFICATION,  # Rule-based
            CognitiveClass.COORDINATION: TaskType.MULTI_STEP,
            CognitiveClass.EXECUTION: TaskType.TOOL_USE,
        }
        
        return mapping.get(cognitive_class, TaskType.REASONING)
    
    def _adjust_weights_for_cognition(
        self,
        classification: CognitiveClassification,
        weight_quality: float,
        weight_speed: float,
        weight_cost: float,
        weight_safety: float
    ) -> tuple[float, float, float, float]:
        """
        Adjust selection weights based on cognitive requirements.
        
        This implements cognitive intelligence - adapting priorities
        based on task characteristics.
        """
        # Create mutable copies
        wq, ws, wc, wf = weight_quality, weight_speed, weight_cost, weight_safety
        
        # Boost quality for high reasoning depth
        if classification.reasoning_requirements.depth.value in ["deep", "extreme"]:
            wq += 0.15
        
        # Boost speed for realtime tasks
        if classification.time_constraints.sensitivity.value == "realtime":
            ws += 0.20
        
        # Boost cost for cost-sensitive tasks
        if classification.economic_constraints.cost_sensitivity > 0.7:
            wc += 0.15
        
        # Boost safety for high-risk tasks
        if classification.risk_profile.risk_class.value in ["high", "critical"]:
            wf += 0.20
        
        # Normalize to sum to 1.0
        total = wq + ws + wc + wf
        if total > 0:
            wq, ws, wc, wf = wq/total, ws/total, wc/total, wf/total
        
        return wq, ws, wc, wf
    
    def _build_routing_decision(
        self,
        selection_result,
        classification: Optional[CognitiveClassification],
        routing_request: RoutingRequest
    ) -> RoutingDecision:
        """
        Build final routing decision from selection result.
        """
        # Check if orchestration is needed
        requires_orchestration = self._should_orchestrate(classification)
        
        # Determine execution parameters from cognitive profile
        temperature = self._determine_temperature(classification)
        max_tokens = self._determine_max_tokens(classification)
        streaming_enabled = classification.time_constraints.is_streaming if classification else True
        
        return RoutingDecision(
            selected_model_id=selection_result.selected_model_id,
            selection_score=selection_result.selection_score,
            selection_reasoning=selection_result.reasoning,
            alternative_models=selection_result.alternative_models[:3],
            fallback_chain=selection_result.alternative_models[:5],
            requires_orchestration=requires_orchestration,
            orchestration_pattern="single",  # Default, orchestration module will override
            participating_models=[selection_result.selected_model_id],
            temperature=temperature,
            max_tokens=max_tokens,
            streaming_enabled=streaming_enabled,
            quality_score=selection_result.score_breakdown.get("quality", 0.0),
            speed_score=selection_result.score_breakdown.get("speed", 0.0),
            cost_score=selection_result.score_breakdown.get("cost", 0.0),
            safety_score=selection_result.score_breakdown.get("safety", 0.0),
            composite_score=selection_result.selection_score,
            routing_confidence=classification.classification_confidence if classification else 0.80,
            routing_method="cognitive_intelligence",
            timestamp=datetime.now(),
        )
    
    def _should_orchestrate(self, classification: Optional[CognitiveClassification]) -> bool:
        """
        Determine if multi-model orchestration is beneficial.
        """
        if not classification:
            return False
        
        # High complexity or high risk benefits from orchestration
        if classification.cognitive_load.total_load > 0.8:
            return True
        
        if classification.risk_profile.risk_class.value in ["high", "critical"]:
            return True
        
        if classification.reasoning_requirements.depth.value == "extreme":
            return True
        
        return False
    
    def _determine_temperature(self, classification: Optional[CognitiveClassification]) -> float:
        """
        Determine optimal temperature from cognitive profile.
        """
        if not classification:
            return 0.7
        
        # Creative tasks need higher temperature
        if classification.cognitive_class == CognitiveClass.CREATIVE:
            return 0.9
        
        # Analytical and reasoning tasks need lower temperature
        if classification.cognitive_class in [CognitiveClass.ANALYTICAL, CognitiveClass.REASONING]:
            return 0.3
        
        # Reflex tasks need very low temperature (deterministic)
        if classification.cognitive_class == CognitiveClass.REFLEX:
            return 0.1
        
        # Default moderate
        return 0.7
    
    def _determine_max_tokens(self, classification: Optional[CognitiveClassification]) -> Optional[int]:
        """
        Determine max tokens from cognitive profile.
        """
        if not classification:
            return None
        
        # Use estimated tokens from load analyzer
        estimated = classification.cognitive_load.estimated_tokens
        
        # Add buffer (50%)
        return int(estimated * 1.5)
    
    def get_statistics(self) -> RoutingStatistics:
        """Get routing engine statistics."""
        return self.stats


__all__ = ["CognitiveRoutingEngine"]
