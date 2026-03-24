#!/usr/bin/env python3
"""
CognitiveRouter - Cognitive Task Classification and Intelligence Routing
========================================================================

Transform LLM platform from "model routing" into "cognitive orchestration".

This module analyzes every request across multiple cognitive dimensions:
- Cognitive class (reflex, reasoning, creative, analytical, etc.)
- Cognitive load (reasoning, creativity, memory, planning, execution)
- Risk profile (hallucination, safety, compliance, reliability, security)
- Reasoning requirements (depth, patterns, steps)
- Memory dependencies (stateless, short_term, long_term, episodic, semantic)
- Time constraints (realtime, near_realtime, batch, async)
- Economic impact (trivial, moderate, expensive, critical)
- Safety requirements (none, low, regulated, critical)

Then routes to optimal model(s) using ModelIntelligenceCore.

## Philosophy

This is NOT API routing. This is **cognitive intelligence**.

Traditional routing: "Which API endpoint should handle this request?"
Cognitive routing: "What cognitive mode is this task? What intelligence is required?"

## Quick Start

```python
from S_TIER_LLM_CORE.cognition.cognitive_router import (
    CognitiveRoutingEngine,
    RoutingRequest,
)
from S_TIER_LLM_CORE.intelligence.model_intelligence import ModelRegistry, StaticProfiler

# Initialize
registry = ModelRegistry()
profiler = StaticProfiler()

# Build model profiles
for model_id, provider in [("gpt-4o", "openai"), ("claude-3.5-sonnet", "anthropic")]:
    profile = profiler.build_profile(model_id, provider)
    registry.register(profile)

# Create router
router = CognitiveRoutingEngine(registry)

# Route a request
request = RoutingRequest(
    messages=[{"role": "user", "content": "Explain quantum entanglement"}]
)

decision = await router.route(request)
print(f"Selected: {decision.selected_model_id}")
print(f"Reasoning: {decision.selection_reasoning}")
```

## Core Components

- **CognitiveClassifier**: Multi-dimensional task classification
- **LoadAnalyzer**: Cognitive load estimation
- **RiskAnalyzer**: Multi-dimensional risk assessment
- **ReasoningEstimator**: Reasoning depth modeling
- **MemoryDependencyAnalyzer**: Memory requirement analysis
- **TimeSensitivityAnalyzer**: Time constraint analysis
- **SafetyClassifier**: Safety and compliance classification
- **EconomicWeightAnalyzer**: Cost impact analysis
- **CognitiveRoutingEngine**: Intelligence routing engine
- **OrchestrationEngine**: Multi-model orchestration

## Integration

CognitiveRouter integrates with:
- **ModelIntelligenceCore**: For intelligent model selection
- **ProviderGateway**: For request execution
- **Fallback systems**: For intelligent failover
- **Diagnostics**: For monitoring and analysis

Version: 1.0.0
License: MIT
"""

from .schemas import (
    # Enums
    CognitiveClass,
    RiskClass,
    ReasoningDepth,
    EconomicWeight,
    SafetySensitivity,
    MemoryDependency,
    TimeSensitivity,
    OrchestrationPattern,
    
    # Structures
    CognitiveLoad,
    RiskProfile,
    ReasoningRequirements,
    MemoryRequirements,
    TimeConstraints,
    EconomicConstraints,
    SafetyRequirements,
    CognitiveClassification,
    
    # Routing
    RoutingRequest,
    RoutingDecision,
    OrchestrationPlan,
    RoutingStatistics,
)

from .cognitive_taxonomy import (
    COGNITIVE_CLASS_TAXONOMY,
    RISK_CLASS_TAXONOMY,
    REASONING_DEPTH_TAXONOMY,
    get_cognitive_class_definition,
    get_risk_class_definition,
    get_reasoning_depth_definition,
)

from .classifier import CognitiveClassifier, BatchClassifier
from .load_analyzer import LoadAnalyzer
from .risk_analyzer import RiskAnalyzer
from .reasoning_estimator import ReasoningEstimator
from .memory_dependency import MemoryDependencyAnalyzer
from .time_sensitivity import TimeSensitivityAnalyzer
from .safety_classifier import SafetyClassifier
from .economic_weight import EconomicWeightAnalyzer
from .routing_engine import CognitiveRoutingEngine
from .orchestration import OrchestrationEngine


__version__ = "1.0.0"

__all__ = [
    # Version
    "__version__",
    
    # Enums
    "CognitiveClass",
    "RiskClass",
    "ReasoningDepth",
    "EconomicWeight",
    "SafetySensitivity",
    "MemoryDependency",
    "TimeSensitivity",
    "OrchestrationPattern",
    
    # Structures
    "CognitiveLoad",
    "RiskProfile",
    "ReasoningRequirements",
    "MemoryRequirements",
    "TimeConstraints",
    "EconomicConstraints",
    "SafetyRequirements",
    "CognitiveClassification",
    "RoutingRequest",
    "RoutingDecision",
    "OrchestrationPlan",
    "RoutingStatistics",
    
    # Taxonomy
    "COGNITIVE_CLASS_TAXONOMY",
    "RISK_CLASS_TAXONOMY",
    "REASONING_DEPTH_TAXONOMY",
    "get_cognitive_class_definition",
    "get_risk_class_definition",
    "get_reasoning_depth_definition",
    
    # Core components
    "CognitiveClassifier",
    "BatchClassifier",
    "LoadAnalyzer",
    "RiskAnalyzer",
    "ReasoningEstimator",
    "MemoryDependencyAnalyzer",
    "TimeSensitivityAnalyzer",
    "SafetyClassifier",
    "EconomicWeightAnalyzer",
    "CognitiveRoutingEngine",
    "OrchestrationEngine",
]
