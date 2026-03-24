#!/usr/bin/env python3
"""
CognitiveRouter - Cognitive Load Analyzer
=========================================

Estimates cognitive load and computational intensity for tasks.

Analyzes:
- Reasoning load (logical inference intensity)
- Creativity load (generative synthesis intensity)
- Memory load (context/recall intensity)
- Planning load (decomposition intensity)
- Execution load (tool use intensity)
"""

from typing import List, Dict, Any

from .schemas import CognitiveClass, CognitiveLoad
from .cognitive_taxonomy import get_cognitive_class_definition


class LoadAnalyzer:
    """
    Cognitive load estimation engine.
    
    Estimates computational and reasoning intensity across
    multiple cognitive dimensions.
    """
    
    # Load dimension weights by cognitive class
    LOAD_PROFILES = {
        CognitiveClass.REFLEX: {
            "reasoning": 0.1,
            "creativity": 0.0,
            "memory": 0.2,
            "planning": 0.0,
            "execution": 0.3,
        },
        CognitiveClass.REASONING: {
            "reasoning": 0.8,
            "creativity": 0.2,
            "memory": 0.3,
            "planning": 0.2,
            "execution": 0.1,
        },
        CognitiveClass.CREATIVE: {
            "reasoning": 0.4,
            "creativity": 0.9,
            "memory": 0.3,
            "planning": 0.3,
            "execution": 0.1,
        },
        CognitiveClass.ANALYTICAL: {
            "reasoning": 0.9,
            "creativity": 0.3,
            "memory": 0.5,
            "planning": 0.4,
            "execution": 0.2,
        },
        CognitiveClass.MEMORY: {
            "reasoning": 0.2,
            "creativity": 0.1,
            "memory": 0.9,
            "planning": 0.1,
            "execution": 0.2,
        },
        CognitiveClass.PLANNING: {
            "reasoning": 0.6,
            "creativity": 0.4,
            "memory": 0.4,
            "planning": 0.9,
            "execution": 0.3,
        },
        CognitiveClass.SIMULATION: {
            "reasoning": 0.7,
            "creativity": 0.5,
            "memory": 0.4,
            "planning": 0.6,
            "execution": 0.3,
        },
        CognitiveClass.GOVERNANCE: {
            "reasoning": 0.5,
            "creativity": 0.1,
            "memory": 0.6,
            "planning": 0.2,
            "execution": 0.4,
        },
        CognitiveClass.COORDINATION: {
            "reasoning": 0.6,
            "creativity": 0.3,
            "memory": 0.5,
            "planning": 0.7,
            "execution": 0.5,
        },
        CognitiveClass.EXECUTION: {
            "reasoning": 0.3,
            "creativity": 0.1,
            "memory": 0.2,
            "planning": 0.2,
            "execution": 0.9,
        },
    }
    
    def analyze(
        self,
        messages: List[Dict[str, Any]],
        cognitive_class: CognitiveClass,
        secondary_classes: List[CognitiveClass]
    ) -> CognitiveLoad:
        """
        Analyze cognitive load for a request.
        
        Args:
            messages: Message history
            cognitive_class: Primary cognitive class
            secondary_classes: Secondary cognitive classes
            
        Returns:
            Cognitive load estimation
        """
        # Get base load profile
        base_profile = self.LOAD_PROFILES.get(cognitive_class, {
            "reasoning": 0.5,
            "creativity": 0.3,
            "memory": 0.3,
            "planning": 0.3,
            "execution": 0.3,
        })
        
        # Adjust for secondary classes (weighted blend)
        reasoning_load = base_profile["reasoning"]
        creativity_load = base_profile["creativity"]
        memory_load = base_profile["memory"]
        planning_load = base_profile["planning"]
        execution_load = base_profile["execution"]
        
        for secondary_class in secondary_classes[:2]:  # Max 2 secondary
            secondary_profile = self.LOAD_PROFILES.get(secondary_class, {})
            weight = 0.3  # Secondary class weight
            
            reasoning_load += secondary_profile.get("reasoning", 0.0) * weight
            creativity_load += secondary_profile.get("creativity", 0.0) * weight
            memory_load += secondary_profile.get("memory", 0.0) * weight
            planning_load += secondary_profile.get("planning", 0.0) * weight
            execution_load += secondary_profile.get("execution", 0.0) * weight
        
        # Normalize to 0-1 range
        reasoning_load = min(1.0, reasoning_load)
        creativity_load = min(1.0, creativity_load)
        memory_load = min(1.0, memory_load)
        planning_load = min(1.0, planning_load)
        execution_load = min(1.0, execution_load)
        
        # Compute complexity score (token and structure analysis)
        complexity_score = self._estimate_complexity(messages)
        
        # Adjust loads by complexity
        reasoning_load *= (1.0 + complexity_score * 0.3)
        creativity_load *= (1.0 + complexity_score * 0.2)
        
        # Clamp again
        reasoning_load = min(1.0, reasoning_load)
        creativity_load = min(1.0, creativity_load)
        
        # Compute total load (weighted average)
        total_load = (
            reasoning_load * 0.30 +
            creativity_load * 0.25 +
            memory_load * 0.20 +
            planning_load * 0.15 +
            execution_load * 0.10
        )
        
        # Estimate tokens and latency
        estimated_tokens = self._estimate_tokens(messages, total_load)
        estimated_latency_ms = self._estimate_latency(total_load, cognitive_class)
        
        # Confidence based on message clarity and length
        confidence = self._compute_confidence(messages)
        
        return CognitiveLoad(
            reasoning_load=reasoning_load,
            creativity_load=creativity_load,
            memory_load=memory_load,
            planning_load=planning_load,
            execution_load=execution_load,
            total_load=total_load,
            complexity_score=complexity_score,
            estimated_tokens=estimated_tokens,
            estimated_latency_ms=estimated_latency_ms,
            confidence=confidence,
        )
    
    def _estimate_complexity(self, messages: List[Dict[str, Any]]) -> float:
        """
        Estimate task complexity from message structure.
        
        Returns:
            Complexity score (0.0 - 1.0)
        """
        if not messages:
            return 0.3
        
        # Analyze last message (primary task)
        last_message = messages[-1].get("content", "")
        
        # Factors contributing to complexity
        factors = []
        
        # Length factor
        word_count = len(last_message.split())
        length_factor = min(1.0, word_count / 500.0)  # 500 words = max complexity
        factors.append(length_factor)
        
        # Multi-part question factor
        question_marks = last_message.count("?")
        multi_part_factor = min(1.0, question_marks / 3.0)
        factors.append(multi_part_factor)
        
        # Numbered list factor (structured tasks)
        has_numbers = any(char.isdigit() for char in last_message[:100])
        if has_numbers:
            factors.append(0.6)
        
        # Code block factor
        has_code = "```" in last_message or "def " in last_message or "class " in last_message
        if has_code:
            factors.append(0.7)
        
        # Average all factors
        return sum(factors) / max(1, len(factors))
    
    def _estimate_tokens(self, messages: List[Dict[str, Any]], total_load: float) -> int:
        """
        Estimate token consumption.
        
        Returns:
            Estimated token count
        """
        # Count input tokens (rough estimate: 1.3 tokens per word)
        input_tokens = sum(
            len(msg.get("content", "").split()) * 1.3
            for msg in messages
        )
        
        # Estimate output tokens based on load
        # Higher load = more detailed response
        output_tokens = input_tokens * (1.0 + total_load * 2.0)
        
        return int(input_tokens + output_tokens)
    
    def _estimate_latency(self, total_load: float, cognitive_class: CognitiveClass) -> float:
        """
        Estimate execution latency.
        
        Returns:
            Estimated latency in milliseconds
        """
        # Get baseline latency for cognitive class
        definition = get_cognitive_class_definition(cognitive_class)
        baseline_ms = definition.avg_latency_ms
        
        # Adjust by total load
        latency_ms = baseline_ms * (1.0 + total_load * 1.5)
        
        return latency_ms
    
    def _compute_confidence(self, messages: List[Dict[str, Any]]) -> float:
        """
        Compute load estimation confidence.
        
        Returns:
            Confidence (0.0 - 1.0)
        """
        if not messages:
            return 0.5
        
        # Factors affecting confidence
        last_message = messages[-1].get("content", "")
        
        # Clear, structured messages = higher confidence
        word_count = len(last_message.split())
        
        if word_count < 5:
            # Very short = less confident
            return 0.6
        elif word_count < 20:
            # Short but reasonable
            return 0.75
        elif word_count < 100:
            # Good detail
            return 0.85
        else:
            # Very detailed
            return 0.90


__all__ = ["LoadAnalyzer"]
