"""
Core base classes for the Thinking Mesh Engine.
Ported from Parmenion/Agents/thinking_module/core/base.py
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
        return {
            "module_name": self.module_name,
            "belief_updates": self.belief_updates,
            "contradictions": [c.to_dict() for c in self.contradictions],
            "insights": self.insights,
            "metadata": self.metadata,
            "processing_time": self.processing_time,
        }

    def to_json(self) -> str:
        return json.dumps(self.to_dict(), indent=2)


class ThinkingModule(ABC):
    """
    Abstract base class for all thinking type modules.
    All thinking modules must implement this interface to be compatible
    with the ThinkingMeshEngine.
    """

    def __init__(self, name: str, config: Optional[Dict[str, Any]] = None):
        self.name = name
        self.config = config or {}
        self.beliefs: Dict[str, BeliefState] = {}
        self.history: List[ThinkingOutput] = []
        self.parameters: Dict[str, float] = self._initialize_parameters()

    @abstractmethod
    def _initialize_parameters(self) -> Dict[str, float]:
        pass

    @abstractmethod
    def ingest(self, input_data: Any, context: Optional[Dict[str, Any]] = None) -> None:
        pass

    @abstractmethod
    def reason(self) -> ThinkingOutput:
        pass

    def train(self, feedback: Dict[str, Any]) -> None:
        if "parameter_adjustments" in feedback:
            for param, adjustment in feedback["parameter_adjustments"].items():
                if param in self.parameters:
                    self.parameters[param] += adjustment
                    self.parameters[param] = float(np.clip(self.parameters[param], 0.0, 1.0))

    def export(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "beliefs": {k: v.to_dict() for k, v in self.beliefs.items()},
            "parameters": self.parameters,
            "history": [h.to_dict() for h in self.history],
            "config": self.config,
        }

    def get_belief_vector(self) -> np.ndarray:
        return np.array([b.confidence for b in self.beliefs.values()])

    def update_belief(self, claim: str, delta_confidence: float,
                      evidence: Optional[List[str]] = None) -> None:
        if claim in self.beliefs:
            self.beliefs[claim].confidence = float(np.clip(
                self.beliefs[claim].confidence + delta_confidence, 0.0, 1.0
            ))
            if evidence:
                self.beliefs[claim].evidence.extend(evidence)
        else:
            self.beliefs[claim] = BeliefState(
                claim=claim,
                confidence=float(np.clip(delta_confidence, 0.0, 1.0)),
                evidence=evidence or [],
            )

    def detect_contradiction(self, belief_a: str, belief_b: str) -> Optional[Contradiction]:
        if belief_a not in self.beliefs or belief_b not in self.beliefs:
            return None
        return None

    def reset(self) -> None:
        self.beliefs.clear()
        self.history.clear()
        self.parameters = self._initialize_parameters()


class CompositeThinkingModule(ThinkingModule):
    """Combines multiple thinking modules via weighted fusion."""

    def __init__(self, name: str, modules: List[ThinkingModule],
                 weights: Optional[Dict[str, float]] = None):
        super().__init__(name)
        self.modules = modules
        self.weights = weights or {m.name: 1.0 for m in modules}
        total = sum(self.weights.values())
        self.weights = {k: v / total for k, v in self.weights.items()}

    def _initialize_parameters(self) -> Dict[str, float]:
        return {"fusion_threshold": 0.5, "min_consensus": 0.6}

    def ingest(self, input_data: Any, context: Optional[Dict[str, Any]] = None) -> None:
        for module in self.modules:
            module.ingest(input_data, context)

    def reason(self) -> ThinkingOutput:
        import time
        start_time = time.time()
        outputs = [module.reason() for module in self.modules]

        fused_beliefs: Dict[str, List[Tuple[float, float]]] = {}
        for output in outputs:
            weight = self.weights.get(output.module_name, 1.0)
            for belief, confidence in output.belief_updates.items():
                if belief not in fused_beliefs:
                    fused_beliefs[belief] = []
                fused_beliefs[belief].append((confidence, weight))

        final_beliefs = {}
        for belief, values in fused_beliefs.items():
            weighted_sum = sum(conf * weight for conf, weight in values)
            total_weight = sum(weight for _, weight in values)
            final_beliefs[belief] = weighted_sum / total_weight if total_weight > 0 else 0.0

        all_contradictions = []
        all_insights = []
        for output in outputs:
            all_contradictions.extend(output.contradictions)
            all_insights.extend(output.insights)

        result = ThinkingOutput(
            module_name=self.name,
            belief_updates=final_beliefs,
            contradictions=all_contradictions,
            insights=all_insights,
            metadata={"sub_modules": [m.name for m in self.modules], "weights": self.weights},
            processing_time=time.time() - start_time,
        )
        self.history.append(result)
        return result
