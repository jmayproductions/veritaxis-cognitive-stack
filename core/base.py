"""
Core base classes for the Thinking Type Module System.

This module provides the foundational abstractions for implementing
various thinking paradigms that can be easily integrated into any AI system.

All thinking modules in layer_0_thinking import from this file via:
    from ..core.base import ThinkingModule, ThinkingOutput, Contradiction, BeliefState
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
            "timestamp": self.timestamp,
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
            "explanation": self.explanation,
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
            "processing_time": self.processing_time,
        }

    def to_json(self) -> str:
        """Convert to JSON string."""
        return json.dumps(self.to_dict(), indent=2)


class ThinkingModule(ABC):
    """
    Abstract base class for all thinking type modules.

    All thinking modules implement three abstract methods:
        _initialize_parameters() -> Dict[str, float]
        ingest(input_data, context) -> None
        reason() -> ThinkingOutput

    And inherit utilities for belief management, contradiction detection,
    parameter training, and state export.
    """

    def __init__(self, name: str, config: Optional[Dict[str, Any]] = None):
        self.name = name
        self.config = config or {}
        self.beliefs: Dict[str, BeliefState] = {}
        self.history: List[ThinkingOutput] = []
        self.parameters: Dict[str, float] = self._initialize_parameters()

    @abstractmethod
    def _initialize_parameters(self) -> Dict[str, float]:
        """Initialize module-specific parameters."""
        ...

    @abstractmethod
    def ingest(self, input_data: Any, context: Optional[Dict[str, Any]] = None) -> None:
        """Ingest input data and update internal state."""
        ...

    @abstractmethod
    def reason(self) -> ThinkingOutput:
        """Perform core reasoning and return structured output."""
        ...

    def think(self, input_data: Any, context: Optional[Dict[str, Any]] = None) -> ThinkingOutput:
        """
        Unified entry point: ingest → reason → return output.

        This is the primary interface used by the routing layer and AgentRegistry.
        All 32 thinking paradigms are callable via module.think(input_data).
        """
        self.ingest(input_data, context)
        output = self.reason()
        self.history.append(output)
        return output

    def train(self, feedback: Dict[str, Any]) -> None:
        """Adjust parameters based on feedback."""
        if "parameter_adjustments" in feedback:
            for param, adjustment in feedback["parameter_adjustments"].items():
                if param in self.parameters:
                    self.parameters[param] = float(
                        np.clip(self.parameters[param] + adjustment, 0.0, 1.0)
                    )

    def export(self) -> Dict[str, Any]:
        """Export module state."""
        return {
            "name": self.name,
            "beliefs": {k: v.to_dict() for k, v in self.beliefs.items()},
            "parameters": self.parameters,
            "history": [h.to_dict() for h in self.history],
            "config": self.config,
        }

    def get_belief_vector(self) -> np.ndarray:
        """Return belief confidences as a numpy vector."""
        return np.array([b.confidence for b in self.beliefs.values()])

    def update_belief(
        self,
        claim: str,
        delta_confidence: float,
        evidence: Optional[List[str]] = None,
    ) -> None:
        """Update or create a belief."""
        if claim in self.beliefs:
            self.beliefs[claim].confidence = float(
                np.clip(self.beliefs[claim].confidence + delta_confidence, 0.0, 1.0)
            )
            if evidence:
                self.beliefs[claim].evidence.extend(evidence)
        else:
            self.beliefs[claim] = BeliefState(
                claim=claim,
                confidence=float(np.clip(delta_confidence, 0.0, 1.0)),
                evidence=evidence or [],
            )

    def detect_contradiction(
        self, belief_a: str, belief_b: str
    ) -> Optional[Contradiction]:
        """Detect if two beliefs contradict each other. Override in subclasses."""
        return None

    def reset(self) -> None:
        """Reset module to initial state."""
        self.beliefs.clear()
        self.history.clear()
        self.parameters = self._initialize_parameters()


class CompositeThinkingModule(ThinkingModule):
    """
    Meta-module that combines multiple thinking modules via weighted fusion.

    Usage:
        composite = CompositeThinkingModule(
            name="Hybrid",
            modules=[CriticalThinkingModule(), BayesianThinkingModule()],
            weights={"CriticalThinking": 0.6, "Bayesian": 0.4},
        )
        output = composite.think(input_data)
    """

    def __init__(
        self,
        name: str,
        modules: List[ThinkingModule],
        weights: Optional[Dict[str, float]] = None,
    ):
        self.modules = modules
        raw_weights = weights or {m.name: 1.0 for m in modules}
        total = sum(raw_weights.values()) or 1.0
        self.weights = {k: v / total for k, v in raw_weights.items()}
        super().__init__(name)

    def _initialize_parameters(self) -> Dict[str, float]:
        return {"fusion_threshold": 0.5, "min_consensus": 0.6}

    def ingest(self, input_data: Any, context: Optional[Dict[str, Any]] = None) -> None:
        for module in self.modules:
            module.ingest(input_data, context)

    def reason(self) -> ThinkingOutput:
        import time
        start = time.time()

        outputs = [m.reason() for m in self.modules]

        # Weighted fusion of belief updates
        fused: Dict[str, List[Tuple[float, float]]] = {}
        for out in outputs:
            w = self.weights.get(out.module_name, 1.0)
            for belief, conf in out.belief_updates.items():
                fused.setdefault(belief, []).append((conf, w))

        final_beliefs = {
            belief: sum(c * w for c, w in vals) / sum(w for _, w in vals)
            for belief, vals in fused.items()
        }

        all_contradictions = [c for out in outputs for c in out.contradictions]
        all_insights = [i for out in outputs for i in out.insights]

        return ThinkingOutput(
            module_name=self.name,
            belief_updates=final_beliefs,
            contradictions=all_contradictions,
            insights=all_insights,
            metadata={"sub_modules": [m.name for m in self.modules], "weights": self.weights},
            processing_time=time.time() - start,
        )
