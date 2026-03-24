#!/usr/bin/env python3
"""
CognitiveRouter - Reasoning Estimator
=====================================

Estimates reasoning depth and patterns required for tasks.

Analyzes:
- Reasoning depth (shallow, medium, deep, extreme)
- Required reasoning patterns (chain-of-thought, multi-step, etc.)
- Estimated reasoning steps
- Confidence thresholds
"""

from typing import List, Dict, Any

from .schemas import (
    CognitiveClass,
    CognitiveLoad,
    ReasoningRequirements,
    ReasoningDepth,
)
from .cognitive_taxonomy import classify_reasoning_depth_by_steps


class ReasoningEstimator:
    """
    Reasoning depth and pattern estimation engine.
    
    Estimates the reasoning complexity required for task completion.
    """
    
    # Reasoning patterns by cognitive class
    REASONING_PROFILES = {
        CognitiveClass.REFLEX: {
            "avg_steps": 1,
            "chain_of_thought": False,
            "multi_step": False,
            "abstraction": False,
            "analogy": False,
            "counterfactual": False,
        },
        CognitiveClass.REASONING: {
            "avg_steps": 7,
            "chain_of_thought": True,
            "multi_step": True,
            "abstraction": True,
            "analogy": False,
            "counterfactual": False,
        },
        CognitiveClass.CREATIVE: {
            "avg_steps": 5,
            "chain_of_thought": False,
            "multi_step": True,
            "abstraction": True,
            "analogy": True,
            "counterfactual": False,
        },
        CognitiveClass.ANALYTICAL: {
            "avg_steps": 9,
            "chain_of_thought": True,
            "multi_step": True,
            "abstraction": True,
            "analogy": True,
            "counterfactual": False,
        },
        CognitiveClass.MEMORY: {
            "avg_steps": 2,
            "chain_of_thought": False,
            "multi_step": False,
            "abstraction": False,
            "analogy": False,
            "counterfactual": False,
        },
        CognitiveClass.PLANNING: {
            "avg_steps": 6,
            "chain_of_thought": True,
            "multi_step": True,
            "abstraction": False,
            "analogy": False,
            "counterfactual": False,
        },
        CognitiveClass.SIMULATION: {
            "avg_steps": 8,
            "chain_of_thought": True,
            "multi_step": True,
            "abstraction": True,
            "analogy": True,
            "counterfactual": True,
        },
        CognitiveClass.GOVERNANCE: {
            "avg_steps": 4,
            "chain_of_thought": False,
            "multi_step": True,
            "abstraction": False,
            "analogy": False,
            "counterfactual": False,
        },
        CognitiveClass.COORDINATION: {
            "avg_steps": 6,
            "chain_of_thought": True,
            "multi_step": True,
            "abstraction": False,
            "analogy": False,
            "counterfactual": False,
        },
        CognitiveClass.EXECUTION: {
            "avg_steps": 2,
            "chain_of_thought": False,
            "multi_step": False,
            "abstraction": False,
            "analogy": False,
            "counterfactual": False,
        },
    }
    
    def estimate(
        self,
        messages: List[Dict[str, Any]],
        cognitive_class: CognitiveClass,
        cognitive_load: CognitiveLoad
    ) -> ReasoningRequirements:
        """
        Estimate reasoning requirements for a request.
        
        Args:
            messages: Message history
            cognitive_class: Cognitive classification
            cognitive_load: Cognitive load profile
            
        Returns:
            Reasoning requirements estimation
        """
        # Get base reasoning profile
        profile = self.REASONING_PROFILES.get(cognitive_class, {
            "avg_steps": 5,
            "chain_of_thought": True,
            "multi_step": True,
            "abstraction": False,
            "analogy": False,
            "counterfactual": False,
        })
        
        # Adjust steps by reasoning load
        estimated_steps = int(
            profile["avg_steps"] * (1.0 + cognitive_load.reasoning_load * 0.5)
        )
        
        # Classify reasoning depth
        depth = classify_reasoning_depth_by_steps(estimated_steps)
        
        # Determine reasoning patterns
        requires_chain_of_thought = profile["chain_of_thought"]
        requires_multi_step = profile["multi_step"]
        requires_abstraction = profile["abstraction"]
        requires_analogy = profile["analogy"]
        requires_counterfactual = profile["counterfactual"]
        
        # Analyze text for explicit reasoning signals
        text_content = " ".join(
            msg.get("content", "")
            for msg in messages
        ).lower()
        
        # Override based on explicit keywords
        if any(kw in text_content for kw in ["step by step", "explain how", "walk me through"]):
            requires_chain_of_thought = True
            requires_multi_step = True
        
        if any(kw in text_content for kw in ["what if", "hypothetical", "suppose"]):
            requires_counterfactual = True
        
        if any(kw in text_content for kw in ["like", "similar to", "analogous"]):
            requires_analogy = True
        
        # Determine max steps
        max_steps = estimated_steps * 2 if depth in [ReasoningDepth.DEEP, ReasoningDepth.EXTREME] else None
        
        # Min confidence for answers
        min_confidence = self._determine_min_confidence(depth, cognitive_load.total_load)
        
        # Estimation confidence
        confidence = self._compute_confidence(messages, cognitive_load)
        
        return ReasoningRequirements(
            depth=depth,
            requires_chain_of_thought=requires_chain_of_thought,
            requires_multi_step=requires_multi_step,
            requires_abstraction=requires_abstraction,
            requires_analogy=requires_analogy,
            requires_counterfactual=requires_counterfactual,
            max_steps=max_steps,
            min_confidence=min_confidence,
            estimated_steps=estimated_steps,
            confidence=confidence,
        )
    
    def _determine_min_confidence(self, depth: ReasoningDepth, total_load: float) -> float:
        """
        Determine minimum acceptable confidence for answers.
        
        Returns:
            Minimum confidence (0.0 - 1.0)
        """
        # Base confidence by depth
        base_confidences = {
            ReasoningDepth.SHALLOW: 0.70,
            ReasoningDepth.MEDIUM: 0.75,
            ReasoningDepth.DEEP: 0.80,
            ReasoningDepth.EXTREME: 0.85,
        }
        
        base = base_confidences.get(depth, 0.75)
        
        # Adjust by load (higher load = higher confidence needed)
        adjusted = base + (total_load * 0.1)
        
        return min(0.95, adjusted)
    
    def _compute_confidence(
        self,
        messages: List[Dict[str, Any]],
        cognitive_load: CognitiveLoad
    ) -> float:
        """
        Compute reasoning estimation confidence.
        
        Returns:
            Confidence (0.0 - 1.0)
        """
        # Base confidence from load analyzer
        base_confidence = cognitive_load.confidence
        
        # Adjust based on clarity of reasoning signals
        text_content = " ".join(
            msg.get("content", "")
            for msg in messages
        ).lower()
        
        reasoning_keywords = [
            "why", "how", "explain", "prove", "reason", "deduce",
            "step", "logic", "analyze", "think",
        ]
        
        keyword_matches = sum(
            1 for kw in reasoning_keywords
            if kw in text_content
        )
        
        # More explicit reasoning keywords = higher confidence
        clarity_boost = min(0.1, keyword_matches * 0.02)
        
        return min(0.95, base_confidence + clarity_boost)


__all__ = ["ReasoningEstimator"]
