#!/usr/bin/env python3
"""
CognitiveRouter - Request Classifier
====================================

Primary cognitive task classification engine.

This module analyzes incoming requests and classifies them across
multiple cognitive dimensions:
- Primary and secondary cognitive classes
- Cognitive load estimation
- Risk profiling
- Reasoning requirements
- Memory dependencies
- Time constraints
- Economic impact
- Safety requirements

It orchestrates all sub-classifiers and produces a complete
CognitiveClassification.
"""

import hashlib
from datetime import datetime
from typing import List, Dict, Any

from .schemas import (
    CognitiveClass,
    CognitiveClassification,
    RoutingRequest,
)
from .cognitive_taxonomy import (
    COGNITIVE_CLASS_TAXONOMY,
    get_cognitive_class_definition,
)
from .load_analyzer import LoadAnalyzer
from .risk_analyzer import RiskAnalyzer
from .reasoning_estimator import ReasoningEstimator
from .memory_dependency import MemoryDependencyAnalyzer
from .time_sensitivity import TimeSensitivityAnalyzer
from .safety_classifier import SafetyClassifier
from .economic_weight import EconomicWeightAnalyzer


class CognitiveClassifier:
    """
    Primary cognitive task classifier.
    
    Orchestrates all analysis components to produce complete
    cognitive classification of requests.
    """
    
    def __init__(self):
        """Initialize all sub-classifiers."""
        self.load_analyzer = LoadAnalyzer()
        self.risk_analyzer = RiskAnalyzer()
        self.reasoning_estimator = ReasoningEstimator()
        self.memory_analyzer = MemoryDependencyAnalyzer()
        self.time_analyzer = TimeSensitivityAnalyzer()
        self.safety_classifier = SafetyClassifier()
        self.economic_analyzer = EconomicWeightAnalyzer()
    
    def classify(self, request: RoutingRequest) -> CognitiveClassification:
        """
        Classify a routing request across all cognitive dimensions.
        
        Args:
            request: Routing request to classify
            
        Returns:
            Complete cognitive classification
        """
        # Extract request content
        messages = request.messages
        task_hint = request.task_description
        
        # Step 1: Classify primary and secondary cognitive classes
        cognitive_class, secondary_classes = self._classify_cognitive_class(messages, task_hint)
        
        # Step 2: Estimate cognitive load
        cognitive_load = self.load_analyzer.analyze(
            messages,
            cognitive_class,
            secondary_classes
        )
        
        # Step 3: Analyze risk profile
        risk_profile = self.risk_analyzer.analyze(
            messages,
            cognitive_class,
            task_hint
        )
        
        # Step 4: Estimate reasoning requirements
        reasoning_requirements = self.reasoning_estimator.estimate(
            messages,
            cognitive_class,
            cognitive_load
        )
        
        # Step 5: Analyze memory dependencies
        memory_requirements = self.memory_analyzer.analyze(
            messages,
            cognitive_class
        )
        
        # Step 6: Analyze time constraints
        time_constraints = self.time_analyzer.analyze(
            messages,
            cognitive_class,
            request.max_latency_ms
        )
        
        # Step 7: Classify safety requirements
        safety_requirements = self.safety_classifier.classify(
            messages,
            risk_profile
        )
        
        # Step 8: Analyze economic constraints
        economic_constraints = self.economic_analyzer.analyze(
            messages,
            cognitive_load,
            request.max_cost_usd
        )
        
        # Compute overall classification confidence
        classification_confidence = self._compute_confidence(
            cognitive_load.confidence,
            risk_profile.confidence,
            reasoning_requirements.confidence,
            memory_requirements.confidence,
            time_constraints.confidence,
            safety_requirements.confidence,
            economic_constraints.confidence,
        )
        
        # Generate request hash
        request_hash = self._hash_request(messages)
        
        # Count request tokens (simplified)
        request_tokens = sum(
            len(msg.get("content", "").split())
            for msg in messages
        ) * 1.3  # Rough token estimate
        
        return CognitiveClassification(
            cognitive_class=cognitive_class,
            secondary_classes=secondary_classes,
            cognitive_load=cognitive_load,
            risk_profile=risk_profile,
            reasoning_requirements=reasoning_requirements,
            memory_requirements=memory_requirements,
            time_constraints=time_constraints,
            economic_constraints=economic_constraints,
            safety_requirements=safety_requirements,
            classification_confidence=classification_confidence,
            classification_method="heuristic_multi_dimensional",
            timestamp=datetime.now(),
            request_hash=request_hash,
            request_tokens=int(request_tokens),
        )
    
    def _classify_cognitive_class(
        self,
        messages: List[Dict[str, Any]],
        task_hint: str | None
    ) -> tuple[CognitiveClass, List[CognitiveClass]]:
        """
        Classify primary and secondary cognitive classes.
        
        Uses keyword matching and pattern recognition against
        cognitive taxonomy.
        
        Args:
            messages: Message history
            task_hint: Optional task description hint
            
        Returns:
            (primary_class, [secondary_classes])
        """
        # Combine all text content
        text_content = " ".join(
            msg.get("content", "")
            for msg in messages
        ).lower()
        
        if task_hint:
            text_content += " " + task_hint.lower()
        
        # Score each cognitive class
        class_scores: Dict[CognitiveClass, float] = {}
        
        for cognitive_class, definition in COGNITIVE_CLASS_TAXONOMY.items():
            score = 0.0
            
            # Keyword matching (40% weight)
            keyword_matches = sum(
                1 for keyword in definition.keywords
                if keyword in text_content
            )
            keyword_score = min(1.0, keyword_matches / 3.0)  # Normalize
            score += keyword_score * 0.4
            
            # Pattern matching (60% weight)
            pattern_matches = sum(
                1 for pattern in definition.typical_patterns
                if pattern in text_content
            )
            pattern_score = min(1.0, pattern_matches / 2.0)  # Normalize
            score += pattern_score * 0.6
            
            class_scores[cognitive_class] = score
        
        # Sort by score
        sorted_classes = sorted(
            class_scores.items(),
            key=lambda x: x[1],
            reverse=True
        )
        
        # Primary class is highest scoring
        primary_class = sorted_classes[0][0]
        
        # Secondary classes are those scoring > 0.3
        secondary_classes = [
            cls for cls, score in sorted_classes[1:4]
            if score > 0.3
        ]
        
        return primary_class, secondary_classes
    
    def _compute_confidence(self, *confidences: float) -> float:
        """
        Compute overall classification confidence.
        
        Uses geometric mean to ensure all components contribute.
        
        Args:
            *confidences: Individual component confidences
            
        Returns:
            Overall confidence (0.0 - 1.0)
        """
        if not confidences:
            return 0.0
        
        # Geometric mean
        product = 1.0
        for conf in confidences:
            product *= conf
        
        return product ** (1.0 / len(confidences))
    
    def _hash_request(self, messages: List[Dict[str, Any]]) -> str:
        """
        Generate hash fingerprint for request.
        
        Args:
            messages: Message history
            
        Returns:
            SHA256 hash hex string
        """
        content = "".join(
            msg.get("content", "")
            for msg in messages
        )
        
        return hashlib.sha256(content.encode()).hexdigest()[:16]


class BatchClassifier:
    """
    Batch cognitive classification for multiple requests.
    
    Optimizes classification of many requests simultaneously.
    """
    
    def __init__(self):
        self.classifier = CognitiveClassifier()
    
    def classify_batch(
        self,
        requests: List[RoutingRequest]
    ) -> List[CognitiveClassification]:
        """
        Classify multiple requests.
        
        Args:
            requests: List of routing requests
            
        Returns:
            List of cognitive classifications
        """
        return [
            self.classifier.classify(request)
            for request in requests
        ]


__all__ = [
    "CognitiveClassifier",
    "BatchClassifier",
]
