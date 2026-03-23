"""
Explainability Core
===================

Core explanation infrastructure and management.
"""

from typing import Dict, List, Optional, Any, Set
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime
import uuid


class ExplanationType(Enum):
    """Types of explanations"""
    FEATURE_ATTRIBUTION = "feature_attribution"  # Why features matter
    DECISION_PATH = "decision_path"  # How decision was made
    COUNTERFACTUAL = "counterfactual"  # What would change outcome
    EXAMPLE_BASED = "example_based"  # Similar examples
    RULE_BASED = "rule_based"  # Rules applied
    CAUSAL = "causal"  # Causal reasoning
    CONTRASTIVE = "contrastive"  # Why X not Y


class ExplanationLevel(Enum):
    """Explanation detail levels"""
    SIMPLE = "simple"  # High-level, non-technical
    MODERATE = "moderate"  # Some detail
    DETAILED = "detailed"  # Full technical detail
    EXPERT = "expert"  # Maximum depth for experts


@dataclass
class ExplanationRequest:
    """Request for explanation"""
    request_id: str
    
    # What to explain
    subject: str  # What decision/prediction to explain
    context: Dict[str, Any] = field(default_factory=dict)
    
    # How to explain
    explanation_type: ExplanationType = ExplanationType.FEATURE_ATTRIBUTION
    level: ExplanationLevel = ExplanationLevel.MODERATE
    
    # Constraints
    max_features: int = 10  # Max features to include
    include_examples: bool = False
    include_counterfactuals: bool = False
    
    # Audience
    target_audience: str = "general"  # general, technical, expert
    
    # Metadata
    requested_at: datetime = field(default_factory=datetime.now)


@dataclass
class Explanation:
    """
    Explanation of AI decision or prediction
    
    Contains human-understandable reasoning
    """
    explanation_id: str
    
    # What was explained
    subject: str
    decision: Any
    
    # Explanation content
    explanation_type: ExplanationType
    level: ExplanationLevel
    
    # Main explanation
    summary: str  # Brief summary
    details: List[str] = field(default_factory=list)  # Detailed points
    
    # Supporting information
    key_features: List[Dict[str, Any]] = field(default_factory=list)
    evidence: List[str] = field(default_factory=list)
    confidence: float = 1.0
    
    # Alternative explanations
    alternatives: List[str] = field(default_factory=list)
    
    # Metadata
    generated_at: datetime = field(default_factory=datetime.now)
    
    def add_detail(self, detail: str):
        """Add detail to explanation"""
        self.details.append(detail)
    
    def add_feature(self, feature_name: str, importance: float, **kwargs):
        """Add key feature"""
        self.key_features.append({
            'name': feature_name,
            'importance': importance,
            **kwargs
        })
    
    def to_text(self) -> str:
        """Convert to human-readable text"""
        text = f"Explanation for: {self.subject}\n\n"
        text += f"Summary: {self.summary}\n\n"
        
        if self.details:
            text += "Details:\n"
            for i, detail in enumerate(self.details, 1):
                text += f"{i}. {detail}\n"
            text += "\n"
        
        if self.key_features:
            text += "Key Factors:\n"
            for feature in self.key_features:
                text += f"- {feature['name']}: {feature.get('importance', 'N/A')}\n"
        
        return text


@dataclass
class ExplanationResult:
    """Result of explanation generation"""
    request_id: str
    explanation: Explanation
    
    # Generation details
    generation_time: float = 0.0  # Seconds
    method_used: str = ""
    
    # Quality metrics
    completeness: float = 0.0  # 0-1
    clarity: float = 0.0  # 0-1
    
    # Status
    success: bool = True
    errors: List[str] = field(default_factory=list)


class ExplainabilityModule:
    """
    Explainability system
    
    Generates explanations for AI decisions
    """
    
    def __init__(self):
        # Explanations
        self.explanations: Dict[str, Explanation] = {}
        
        # Requests
        self.requests: Dict[str, ExplanationRequest] = {}
        
        # Templates for different explanation types
        self.templates: Dict[ExplanationType, str] = {
            ExplanationType.FEATURE_ATTRIBUTION: (
                "The decision was primarily influenced by {top_features}."
            ),
            ExplanationType.DECISION_PATH: (
                "The decision was made by following: {path_steps}."
            ),
            ExplanationType.COUNTERFACTUAL: (
                "If {changes}, the outcome would be {alternative}."
            ),
            ExplanationType.RULE_BASED: (
                "The following rules were applied: {rules}."
            )
        }
        
        # Statistics
        self.stats = {
            'total_explanations': 0,
            'by_type': {},
            'by_level': {},
            'average_confidence': 0.0
        }
    
    def request_explanation(
        self,
        subject: str,
        decision: Any,
        explanation_type: ExplanationType = ExplanationType.FEATURE_ATTRIBUTION,
        level: ExplanationLevel = ExplanationLevel.MODERATE,
        **kwargs
    ) -> ExplanationRequest:
        """Request explanation"""
        request = ExplanationRequest(
            request_id=f"req_{uuid.uuid4().hex[:8]}",
            subject=subject,
            explanation_type=explanation_type,
            level=level,
            context={'decision': decision},
            **kwargs
        )
        
        self.requests[request.request_id] = request
        
        return request
    
    def generate_explanation(
        self,
        request: ExplanationRequest,
        features: Optional[Dict[str, float]] = None,
        path: Optional[List[str]] = None
    ) -> ExplanationResult:
        """Generate explanation"""
        import time
        start_time = time.time()
        
        # Create explanation
        explanation = Explanation(
            explanation_id=f"exp_{uuid.uuid4().hex[:8]}",
            subject=request.subject,
            decision=request.context.get('decision'),
            explanation_type=request.explanation_type,
            level=request.level,
            summary=self._generate_summary(request, features, path)
        )
        
        # Add details based on type
        if request.explanation_type == ExplanationType.FEATURE_ATTRIBUTION:
            self._add_feature_details(explanation, features, request)
        
        elif request.explanation_type == ExplanationType.DECISION_PATH:
            self._add_path_details(explanation, path, request)
        
        # Store explanation
        self.explanations[explanation.explanation_id] = explanation
        
        # Update statistics
        self._update_stats(explanation)
        
        # Create result
        result = ExplanationResult(
            request_id=request.request_id,
            explanation=explanation,
            generation_time=time.time() - start_time,
            method_used=request.explanation_type.value,
            completeness=0.8,
            clarity=0.9,
            success=True
        )
        
        return result
    
    def _generate_summary(
        self,
        request: ExplanationRequest,
        features: Optional[Dict[str, float]],
        path: Optional[List[str]]
    ) -> str:
        """Generate summary explanation"""
        template = self.templates.get(request.explanation_type, "")
        
        if request.explanation_type == ExplanationType.FEATURE_ATTRIBUTION:
            if features:
                # Top 3 features
                sorted_features = sorted(
                    features.items(),
                    key=lambda x: abs(x[1]),
                    reverse=True
                )[:3]
                
                feature_names = [f[0] for f in sorted_features]
                top_features = ", ".join(feature_names)
                
                return template.format(top_features=top_features)
        
        elif request.explanation_type == ExplanationType.DECISION_PATH:
            if path:
                path_steps = " → ".join(path[:5])
                return template.format(path_steps=path_steps)
        
        return f"Explanation for {request.subject}"
    
    def _add_feature_details(
        self,
        explanation: Explanation,
        features: Optional[Dict[str, float]],
        request: ExplanationRequest
    ):
        """Add feature attribution details"""
        if not features:
            return
        
        # Sort by importance
        sorted_features = sorted(
            features.items(),
            key=lambda x: abs(x[1]),
            reverse=True
        )[:request.max_features]
        
        # Add to explanation
        for feature_name, importance in sorted_features:
            explanation.add_feature(
                feature_name,
                importance,
                direction="positive" if importance > 0 else "negative"
            )
            
            # Add detail
            if request.level in [ExplanationLevel.DETAILED, ExplanationLevel.EXPERT]:
                detail = (
                    f"Feature '{feature_name}' has importance {importance:.3f}, "
                    f"{'increasing' if importance > 0 else 'decreasing'} the outcome."
                )
                explanation.add_detail(detail)
    
    def _add_path_details(
        self,
        explanation: Explanation,
        path: Optional[List[str]],
        request: ExplanationRequest
    ):
        """Add decision path details"""
        if not path:
            return
        
        for i, step in enumerate(path, 1):
            explanation.add_detail(f"Step {i}: {step}")
    
    def _update_stats(self, explanation: Explanation):
        """Update statistics"""
        self.stats['total_explanations'] += 1
        
        # By type
        exp_type = explanation.explanation_type.value
        self.stats['by_type'][exp_type] = (
            self.stats['by_type'].get(exp_type, 0) + 1
        )
        
        # By level
        level = explanation.level.value
        self.stats['by_level'][level] = (
            self.stats['by_level'].get(level, 0) + 1
        )
        
        # Average confidence
        total = self.stats['total_explanations']
        prev_avg = self.stats['average_confidence']
        self.stats['average_confidence'] = (
            (prev_avg * (total - 1) + explanation.confidence) / total
        )
    
    def get_explanation(self, explanation_id: str) -> Optional[Explanation]:
        """Get explanation by ID"""
        return self.explanations.get(explanation_id)
    
    def get_explanations_for_subject(self, subject: str) -> List[Explanation]:
        """Get all explanations for subject"""
        return [
            exp for exp in self.explanations.values()
            if exp.subject == subject
        ]
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get statistics"""
        return self.stats.copy()
    
    def generate_report(self) -> Dict[str, Any]:
        """Generate explainability report"""
        return {
            'total_explanations': self.stats['total_explanations'],
            'by_type': self.stats['by_type'],
            'by_level': self.stats['by_level'],
            'average_confidence': self.stats['average_confidence'],
            'total_requests': len(self.requests)
        }
