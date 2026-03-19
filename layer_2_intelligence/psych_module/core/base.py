"""
Core base classes for the PSYCH_MODULE.

Provides foundational abstractions for psychological models.
"""

from abc import ABC, abstractmethod
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import json


class AnalysisDomain(Enum):
    """Domains of psychological analysis."""
    COGNITIVE = "cognitive"
    EMOTIONAL = "emotional"
    BEHAVIORAL = "behavioral"
    SOCIAL = "social"
    IDENTITY = "identity"
    FINANCIAL = "financial"
    TRAUMA = "trauma"


class RiskLevel(Enum):
    """Risk level classifications."""
    MINIMAL = "minimal"
    LOW = "low"
    MODERATE = "moderate"
    HIGH = "high"
    CRITICAL = "critical"


@dataclass
class AnalysisResult:
    """Standard result format for psychological analysis."""
    domain: AnalysisDomain
    findings: Dict[str, Any]
    confidence: float
    risk_level: RiskLevel
    recommendations: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "domain": self.domain.value,
            "findings": self.findings,
            "confidence": self.confidence,
            "risk_level": self.risk_level.value,
            "recommendations": self.recommendations,
            "metadata": self.metadata,
            "timestamp": self.timestamp,
        }
    
    def to_json(self) -> str:
        """Convert to JSON string."""
        return json.dumps(self.to_dict(), indent=2)


@dataclass
class PsychOutput:
    """Comprehensive output from psychological analysis."""
    # Detected patterns
    biases: List[Dict[str, Any]] = field(default_factory=list)
    emotions: Dict[str, float] = field(default_factory=dict)
    behaviors: List[Dict[str, Any]] = field(default_factory=list)
    identity_markers: List[Dict[str, Any]] = field(default_factory=list)
    
    # Risk assessment
    risk_factors: Dict[str, float] = field(default_factory=dict)
    overall_risk: RiskLevel = RiskLevel.LOW
    
    # Recommendations
    interventions: List[str] = field(default_factory=list)
    insights: List[str] = field(default_factory=list)
    
    # Metadata
    confidence: float = 0.0
    processing_time: float = 0.0
    model_used: str = ""
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "biases": self.biases,
            "emotions": self.emotions,
            "behaviors": self.behaviors,
            "identity_markers": self.identity_markers,
            "risk_factors": self.risk_factors,
            "overall_risk": self.overall_risk.value,
            "interventions": self.interventions,
            "insights": self.insights,
            "confidence": self.confidence,
            "processing_time": self.processing_time,
            "model_used": self.model_used,
        }
    
    def to_json(self) -> str:
        """Convert to JSON string."""
        return json.dumps(self.to_dict(), indent=2)
    
    def merge(self, other: 'PsychOutput') -> 'PsychOutput':
        """Merge with another PsychOutput."""
        return PsychOutput(
            biases=self.biases + other.biases,
            emotions={**self.emotions, **other.emotions},
            behaviors=self.behaviors + other.behaviors,
            identity_markers=self.identity_markers + other.identity_markers,
            risk_factors={**self.risk_factors, **other.risk_factors},
            overall_risk=max(self.overall_risk, other.overall_risk, key=lambda x: list(RiskLevel).index(x)),
            interventions=list(set(self.interventions + other.interventions)),
            insights=self.insights + other.insights,
            confidence=(self.confidence + other.confidence) / 2,
        )


class PsychModel(ABC):
    """
    Abstract base class for all psychological models.
    
    All psychological analysis models should inherit from this class
    to ensure compatibility with the framework.
    """
    
    def __init__(self, name: str, domain: AnalysisDomain, config: Optional[Dict[str, Any]] = None):
        """
        Initialize the psychological model.
        
        Args:
            name: Name of the model
            domain: Analysis domain
            config: Configuration dictionary
        """
        self.name = name
        self.domain = domain
        self.config = config or {}
        self.parameters: Dict[str, float] = self._initialize_parameters()
        self.history: List[AnalysisResult] = []
    
    @abstractmethod
    def _initialize_parameters(self) -> Dict[str, float]:
        """Initialize model-specific parameters."""
        pass
    
    @abstractmethod
    def analyze(self, input_data: Any, context: Optional[Dict[str, Any]] = None) -> AnalysisResult:
        """
        Perform psychological analysis.
        
        Args:
            input_data: Data to analyze (text, behavior data, etc.)
            context: Additional context
            
        Returns:
            AnalysisResult with findings
        """
        pass
    
    def train(self, feedback: Dict[str, Any]) -> None:
        """
        Adjust model parameters based on feedback.
        
        Args:
            feedback: Feedback data for parameter adjustment
        """
        if "parameter_adjustments" in feedback:
            for param, adjustment in feedback["parameter_adjustments"].items():
                if param in self.parameters:
                    self.parameters[param] += adjustment
                    # Clip to valid range
                    self.parameters[param] = max(0.0, min(1.0, self.parameters[param]))
    
    def export(self) -> Dict[str, Any]:
        """Export model state."""
        return {
            "name": self.name,
            "domain": self.domain.value,
            "parameters": self.parameters,
            "config": self.config,
            "history_size": len(self.history),
        }
    
    def reset(self) -> None:
        """Reset model to initial state."""
        self.parameters = self._initialize_parameters()
        self.history.clear()


class CompositeModel(PsychModel):
    """
    A model that combines multiple psychological models.
    """
    
    def __init__(
        self,
        name: str,
        models: List[PsychModel],
        config: Optional[Dict[str, Any]] = None
    ):
        """
        Initialize composite model.
        
        Args:
            name: Name of the composite model
            models: List of sub-models
            config: Configuration
        """
        super().__init__(name, AnalysisDomain.COGNITIVE, config)
        self.models = models
        self.model_weights: Dict[str, float] = {
            m.name: 1.0 / len(models) for m in models
        }
    
    def _initialize_parameters(self) -> Dict[str, float]:
        return {
            "fusion_threshold": 0.5,
            "confidence_minimum": 0.3,
        }
    
    def analyze(self, input_data: Any, context: Optional[Dict[str, Any]] = None) -> AnalysisResult:
        """Run all sub-models and fuse results."""
        all_results = []
        
        for model in self.models:
            result = model.analyze(input_data, context)
            all_results.append(result)
        
        # Fuse results
        return self._fuse_results(all_results)
    
    def _fuse_results(self, results: List[AnalysisResult]) -> AnalysisResult:
        """Fuse multiple analysis results."""
        combined_findings = {}
        all_recommendations = []
        total_confidence = 0.0
        
        for result in results:
            weight = self.model_weights.get(result.domain.value, 1.0)
            
            for key, value in result.findings.items():
                if key not in combined_findings:
                    combined_findings[key] = []
                combined_findings[key].append((value, weight))
            
            all_recommendations.extend(result.recommendations)
            total_confidence += result.confidence * weight
        
        # Average weighted findings
        averaged_findings = {}
        for key, values in combined_findings.items():
            if all(isinstance(v[0], (int, float)) for v in values):
                total_weight = sum(w for _, w in values)
                averaged_findings[key] = sum(v * w for v, w in values) / total_weight
            else:
                averaged_findings[key] = values[0][0]  # Take first
        
        # Determine overall risk
        risk_levels = [r.risk_level for r in results]
        max_risk = max(risk_levels, key=lambda x: list(RiskLevel).index(x))
        
        return AnalysisResult(
            domain=AnalysisDomain.COGNITIVE,
            findings=averaged_findings,
            confidence=total_confidence / len(results),
            risk_level=max_risk,
            recommendations=list(set(all_recommendations)),
            metadata={"source_models": [m.name for m in self.models]},
        )
    
    def add_model(self, model: PsychModel, weight: float = 1.0) -> None:
        """Add a model to the composite."""
        self.models.append(model)
        self.model_weights[model.name] = weight
        self._normalize_weights()
    
    def _normalize_weights(self) -> None:
        """Normalize model weights to sum to 1."""
        total = sum(self.model_weights.values())
        if total > 0:
            self.model_weights = {k: v/total for k, v in self.model_weights.items()}
