"""
Core base classes for the Thinking Type Module System.

This module provides the foundational abstractions for implementing
various thinking paradigms that can be easily integrated into any AI system.
"""

from abc import ABC, abstractmethod
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass, field
import json
from datetime import datetime
import numpy as np


@dataclass
class BeliefState:
    """Represents a belief or hypothesis with associated confidence."""
    claim: str
    confidence: float  # 0.0 to 1.0
    evidence: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary format."""
        return {
            "claim": self.claim,
            "confidence": self.confidence,
            "evidence": self.evidence,
            "metadata": self.metadata,
            "timestamp": self.timestamp
        }


@dataclass
class Contradiction:
    """Represents a contradiction between two beliefs."""
    belief_a: str
    belief_b: str
    severity: float  # 0.0 to 1.0
    explanation: str = ""
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary format."""
        return {
            "belief_a": self.belief_a,
            "belief_b": self.belief_b,
            "severity": self.severity,
            "explanation": self.explanation
        }


@dataclass
class ThinkingOutput:
    """Standard output format for all thinking modules."""
    module_name: str
    belief_updates: Dict[str, float]
    contradictions: List[Contradiction]
    insights: List[str]
    metadata: Dict[str, Any] = field(default_factory=dict)
    processing_time: float = 0.0
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary format."""
        return {
            "module_name": self.module_name,
            "belief_updates": self.belief_updates,
            "contradictions": [c.to_dict() for c in self.contradictions],
            "insights": self.insights,
            "metadata": self.metadata,
            "processing_time": self.processing_time
        }
    
    def to_json(self) -> str:
        """Convert to JSON string."""
        return json.dumps(self.to_dict(), indent=2)


class ThinkingModule(ABC):
    """
    Abstract base class for all thinking type modules.
    
    All thinking modules must implement this interface to be compatible
    with the Thinking Mesh Engine.
    """
    
    def __init__(self, name: str, config: Optional[Dict[str, Any]] = None):
        """
        Initialize the thinking module.
        
        Args:
            name: Name of the thinking module
            config: Configuration dictionary for the module
        """
        self.name = name
        self.config = config or {}
        self.beliefs: Dict[str, BeliefState] = {}
        self.history: List[ThinkingOutput] = []
        self.parameters: Dict[str, float] = self._initialize_parameters()
        
    @abstractmethod
    def _initialize_parameters(self) -> Dict[str, float]:
        """
        Initialize module-specific parameters.
        
        Returns:
            Dictionary of parameter names to initial values
        """
        pass
    
    @abstractmethod
    def ingest(self, input_data: Any, context: Optional[Dict[str, Any]] = None) -> None:
        """
        Ingest input data and context.
        
        Args:
            input_data: The input to process (text, data, beliefs, etc.)
            context: Additional context information
        """
        pass
    
    @abstractmethod
    def reason(self) -> ThinkingOutput:
        """
        Perform the core reasoning logic of this thinking type.
        
        Returns:
            ThinkingOutput containing belief updates, contradictions, and insights
        """
        pass
    
    def train(self, feedback: Dict[str, Any]) -> None:
        """
        Adjust module parameters based on feedback.
        
        Args:
            feedback: Feedback data for parameter adjustment
        """
        # Default implementation - can be overridden by subclasses
        if "parameter_adjustments" in feedback:
            for param, adjustment in feedback["parameter_adjustments"].items():
                if param in self.parameters:
                    self.parameters[param] += adjustment
                    # Clip to reasonable bounds
                    self.parameters[param] = np.clip(self.parameters[param], 0.0, 1.0)
    
    def export(self) -> Dict[str, Any]:
        """
        Export module state and results.
        
        Returns:
            Dictionary containing module state
        """
        return {
            "name": self.name,
            "beliefs": {k: v.to_dict() for k, v in self.beliefs.items()},
            "parameters": self.parameters,
            "history": [h.to_dict() for h in self.history],
            "config": self.config
        }
    
    def get_belief_vector(self) -> np.ndarray:
        """
        Get belief state as a numpy vector for mathematical operations.
        
        Returns:
            Numpy array of belief confidences
        """
        return np.array([b.confidence for b in self.beliefs.values()])
    
    def update_belief(self, claim: str, delta_confidence: float, 
                     evidence: Optional[List[str]] = None) -> None:
        """
        Update or create a belief.
        
        Args:
            claim: The claim/belief statement
            delta_confidence: Change in confidence
            evidence: Supporting evidence
        """
        if claim in self.beliefs:
            self.beliefs[claim].confidence = np.clip(
                self.beliefs[claim].confidence + delta_confidence, 0.0, 1.0
            )
            if evidence:
                self.beliefs[claim].evidence.extend(evidence)
        else:
            self.beliefs[claim] = BeliefState(
                claim=claim,
                confidence=np.clip(delta_confidence, 0.0, 1.0),
                evidence=evidence or []
            )
    
    def detect_contradiction(self, belief_a: str, belief_b: str) -> Optional[Contradiction]:
        """
        Detect if two beliefs contradict each other.
        
        Args:
            belief_a: First belief
            belief_b: Second belief
            
        Returns:
            Contradiction object if contradiction detected, None otherwise
        """
        if belief_a not in self.beliefs or belief_b not in self.beliefs:
            return None
        
        # Simple heuristic: high confidence in both but semantically opposite
        # This should be overridden by specific modules with better logic
        return None
    
    def reset(self) -> None:
        """Reset the module to initial state."""
        self.beliefs.clear()
        self.history.clear()
        self.parameters = self._initialize_parameters()


class CompositeThinkingModule(ThinkingModule):
    """
    A meta-module that combines multiple thinking modules.
    
    This allows for hybrid thinking approaches by fusing outputs
    from multiple thinking types.
    """
    
    def __init__(self, name: str, modules: List[ThinkingModule], 
                 weights: Optional[Dict[str, float]] = None):
        """
        Initialize composite module.
        
        Args:
            name: Name of the composite module
            modules: List of thinking modules to combine
            weights: Optional weights for each module (by name)
        """
        super().__init__(name)
        self.modules = modules
        self.weights = weights or {m.name: 1.0 for m in modules}
        # Normalize weights
        total = sum(self.weights.values())
        self.weights = {k: v/total for k, v in self.weights.items()}
    
    def _initialize_parameters(self) -> Dict[str, float]:
        """Initialize composite parameters."""
        return {
            "fusion_threshold": 0.5,
            "min_consensus": 0.6
        }
    
    def ingest(self, input_data: Any, context: Optional[Dict[str, Any]] = None) -> None:
        """Ingest data into all sub-modules."""
        for module in self.modules:
            module.ingest(input_data, context)
    
    def reason(self) -> ThinkingOutput:
        """
        Reason by combining outputs from all sub-modules.
        
        Returns:
            Fused ThinkingOutput
        """
        import time
        start_time = time.time()
        
        # Get outputs from all modules
        outputs = [module.reason() for module in self.modules]
        
        # Fuse belief updates using weighted average
        fused_beliefs: Dict[str, List[Tuple[float, float]]] = {}
        for output in outputs:
            weight = self.weights.get(output.module_name, 1.0)
            for belief, confidence in output.belief_updates.items():
                if belief not in fused_beliefs:
                    fused_beliefs[belief] = []
                fused_beliefs[belief].append((confidence, weight))
        
        # Calculate weighted averages
        final_beliefs = {}
        for belief, values in fused_beliefs.items():
            weighted_sum = sum(conf * weight for conf, weight in values)
            total_weight = sum(weight for _, weight in values)
            final_beliefs[belief] = weighted_sum / total_weight if total_weight > 0 else 0.0
        
        # Collect all contradictions
        all_contradictions = []
        for output in outputs:
            all_contradictions.extend(output.contradictions)
        
        # Collect all insights
        all_insights = []
        for output in outputs:
            all_insights.extend(output.insights)
        
        processing_time = time.time() - start_time
        
        result = ThinkingOutput(
            module_name=self.name,
            belief_updates=final_beliefs,
            contradictions=all_contradictions,
            insights=all_insights,
            metadata={
                "sub_modules": [m.name for m in self.modules],
                "weights": self.weights
            },
            processing_time=processing_time
        )
        
        self.history.append(result)
        return result
