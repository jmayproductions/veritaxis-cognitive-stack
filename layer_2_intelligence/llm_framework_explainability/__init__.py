"""
explainability - Human Trust Interface & Explainability Layer
===============================================================

GAP 5: Epistemic Legibility, Not UX Sugar

Trust is not accuracy.
Trust is the ability to understand why a system believes something
and how fragile that belief is.

This layer never alters decisions — it reveals them.

Modules:
    reasoning_trace        - What actually happened (forensic)
    decision_summary       - Executive-level explanation
    confidence_explainer   - Why the number is what it is
    sensitivity_analysis   - What would change the answer
    counterfactual_explainer - Strongest alternative world
    disagreement_view      - When agents didn't agree
    escalation_report      - Why a human was needed
    trust_policy           - What can be shown to whom

NON-NEGOTIABLE TRUST LAWS:
    1. Never fabricate certainty
    2. Never hide disagreement
    3. Never expose raw chain-of-thought
    4. Always show fragility
    5. Abstention must feel intelligent
"""

# Reasoning trace
from .reasoning_trace import (
    ReasoningTrace,
    ReasoningTracer,
    TraceNode,
    TraceNodeType,
    RejectedPath,
    PolicyBlock,
    PathStatus,
    create_tracer,
)

# Decision summary
from .decision_summary import (
    DecisionSummary,
    DecisionSummarizer,
    Factor,
    Risk,
    SystemStance,
    RiskLevel,
    create_summarizer,
)

# Confidence explainer
from .confidence_explainer import (
    ConfidenceExplainer,
    ConfidenceExplanation,
    ComponentExplanation,
    UncertaintyType,
    TrendDirection,
    create_explainer,
)

# Sensitivity analysis
from .sensitivity_analysis import (
    SensitivityAnalyzer,
    SensitivityReport,
    SensitivityPoint,
    ChangeDirection,
    ImpactMagnitude,
    create_analyzer,
)

# Counterfactual explainer
from .counterfactual_explainer import (
    CounterfactualExplainer,
    CounterfactualExplanation,
    CounterfactualReport,
    RequiredChange,
    PlausibilityLevel,
    create_counterfactual_explainer,
)

# Disagreement view
from .disagreement_view import (
    DisagreementAnalyzer,
    DisagreementReport,
    Disagreement,
    AgentPosition,
    DisagreementAxis,
    ResolutionMethod,
    create_disagreement_analyzer,
)

# Escalation report
from .escalation_report import (
    EscalationReporter,
    EscalationReport,
    EscalationTrigger,
    EscalationUrgency,
    FailedThreshold,
    UnresolvedConflict,
    HumanFocusArea,
    create_escalation_reporter,
)

# Trust policy
from .trust_policy import (
    TrustPolicy,
    TrustView,
    AudiencePolicy,
    Audience,
    DetailDepth,
    RedactionRule,
    create_trust_policy,
)


# Convenience factory for full explainability system
def create_explainability_system() -> dict:
    """Create a complete explainability system."""
    return {
        "tracer": create_tracer(),
        "summarizer": create_summarizer(),
        "confidence_explainer": create_explainer(),
        "sensitivity_analyzer": create_analyzer(),
        "counterfactual_explainer": create_counterfactual_explainer(),
        "disagreement_analyzer": create_disagreement_analyzer(),
        "escalation_reporter": create_escalation_reporter(),
        "trust_policy": create_trust_policy(),
    }


__all__ = [
    # Trace
    "ReasoningTrace",
    "ReasoningTracer",
    "TraceNode",
    "TraceNodeType",
    "RejectedPath",
    "PolicyBlock",
    "PathStatus",
    "create_tracer",
    # Summary
    "DecisionSummary",
    "DecisionSummarizer",
    "Factor",
    "Risk",
    "SystemStance",
    "RiskLevel",
    "create_summarizer",
    # Confidence
    "ConfidenceExplainer",
    "ConfidenceExplanation",
    "ComponentExplanation",
    "UncertaintyType",
    "TrendDirection",
    "create_explainer",
    # Sensitivity
    "SensitivityAnalyzer",
    "SensitivityReport",
    "SensitivityPoint",
    "ChangeDirection",
    "ImpactMagnitude",
    "create_analyzer",
    # Counterfactual
    "CounterfactualExplainer",
    "CounterfactualExplanation",
    "CounterfactualReport",
    "RequiredChange",
    "PlausibilityLevel",
    "create_counterfactual_explainer",
    # Disagreement
    "DisagreementAnalyzer",
    "DisagreementReport",
    "Disagreement",
    "AgentPosition",
    "DisagreementAxis",
    "ResolutionMethod",
    "create_disagreement_analyzer",
    # Escalation
    "EscalationReporter",
    "EscalationReport",
    "EscalationTrigger",
    "EscalationUrgency",
    "FailedThreshold",
    "UnresolvedConflict",
    "HumanFocusArea",
    "create_escalation_reporter",
    # Trust
    "TrustPolicy",
    "TrustView",
    "AudiencePolicy",
    "Audience",
    "DetailDepth",
    "RedactionRule",
    "create_trust_policy",
    # System
    "create_explainability_system",
]

__version__ = "1.0.0"
