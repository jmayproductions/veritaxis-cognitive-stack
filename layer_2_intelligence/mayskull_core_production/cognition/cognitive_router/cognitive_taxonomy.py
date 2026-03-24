#!/usr/bin/env python3
"""
CognitiveRouter - Cognitive Taxonomy
====================================

Formal taxonomy system for cognitive task classification.

This module defines the complete cognitive taxonomy:
- Cognitive class definitions with characteristics
- Risk class definitions with thresholds
- Reasoning depth scales
- Economic weight tiers
- Safety sensitivity levels
- Memory dependency types
- Time sensitivity categories

It provides the formal ontology for cognitive routing.
"""

from dataclasses import dataclass
from typing import Dict, List, Set

from .schemas import (
    CognitiveClass,
    RiskClass,
    ReasoningDepth,
    EconomicWeight,
    SafetySensitivity,
    MemoryDependency,
    TimeSensitivity,
)


# ============================================================================
# COGNITIVE CLASS TAXONOMY
# ============================================================================


@dataclass(frozen=True)
class CognitiveClassDefinition:
    """
    Formal definition of a cognitive class.
    
    Describes the characteristics, patterns, and requirements
    of a specific cognitive processing mode.
    """
    
    cognitive_class: CognitiveClass
    description: str
    
    # Characteristic patterns
    typical_patterns: List[str]          # Common linguistic patterns
    keywords: Set[str]                   # Indicative keywords
    
    # Load characteristics
    typical_reasoning_load: float        # Typical reasoning intensity (0.0 - 1.0)
    typical_creativity_load: float       # Typical creativity intensity
    typical_memory_load: float           # Typical memory intensity
    
    # Execution characteristics
    avg_latency_ms: float                # Average execution time
    avg_token_consumption: int           # Average tokens used
    
    # Model affinity
    preferred_model_characteristics: Set[str]  # What model traits work best
    
    # Examples
    example_tasks: List[str]             # Representative tasks


# Define all cognitive classes
COGNITIVE_CLASS_TAXONOMY: Dict[CognitiveClass, CognitiveClassDefinition] = {
    CognitiveClass.REFLEX: CognitiveClassDefinition(
        cognitive_class=CognitiveClass.REFLEX,
        description="Immediate pattern matching and recognition without deep reasoning",
        typical_patterns=[
            "what is X",
            "define X",
            "quick question",
            "classify",
            "simple lookup",
        ],
        keywords={
            "what", "define", "classify", "categorize", "identify",
            "quick", "simple", "is", "are", "does",
        },
        typical_reasoning_load=0.1,
        typical_creativity_load=0.0,
        typical_memory_load=0.2,
        avg_latency_ms=200.0,
        avg_token_consumption=150,
        preferred_model_characteristics={"fast", "cheap", "high-throughput"},
        example_tasks=[
            "What is the capital of France?",
            "Define photosynthesis",
            "Classify this as spam or not spam",
            "What color is the sky?",
        ],
    ),
    
    CognitiveClass.REASONING: CognitiveClassDefinition(
        cognitive_class=CognitiveClass.REASONING,
        description="Multi-step logical inference and deduction",
        typical_patterns=[
            "why",
            "explain how",
            "what would happen if",
            "prove",
            "deduce",
            "infer",
        ],
        keywords={
            "why", "how", "explain", "reason", "logic", "deduce",
            "infer", "conclude", "therefore", "because", "prove",
        },
        typical_reasoning_load=0.7,
        typical_creativity_load=0.2,
        typical_memory_load=0.3,
        avg_latency_ms=2000.0,
        avg_token_consumption=800,
        preferred_model_characteristics={"high-reasoning", "chain-of-thought", "reliable"},
        example_tasks=[
            "Explain why the sky is blue",
            "Prove the Pythagorean theorem",
            "Why does ice float on water?",
            "Deduce the missing number in this sequence",
        ],
    ),
    
    CognitiveClass.CREATIVE: CognitiveClassDefinition(
        cognitive_class=CognitiveClass.CREATIVE,
        description="Novel synthesis, generation, and creative ideation",
        typical_patterns=[
            "write",
            "create",
            "generate",
            "brainstorm",
            "imagine",
            "design",
        ],
        keywords={
            "write", "create", "generate", "compose", "design",
            "brainstorm", "imagine", "invent", "original", "novel",
        },
        typical_reasoning_load=0.4,
        typical_creativity_load=0.9,
        typical_memory_load=0.3,
        avg_latency_ms=3000.0,
        avg_token_consumption=1200,
        preferred_model_characteristics={"creative", "high-temperature", "generative"},
        example_tasks=[
            "Write a poem about autumn",
            "Design a logo for a tech startup",
            "Brainstorm 10 app ideas",
            "Create a fictional character backstory",
        ],
    ),
    
    CognitiveClass.ANALYTICAL: CognitiveClassDefinition(
        cognitive_class=CognitiveClass.ANALYTICAL,
        description="Deep analysis, decomposition, and systematic examination",
        typical_patterns=[
            "analyze",
            "break down",
            "examine",
            "evaluate",
            "compare",
            "assess",
        ],
        keywords={
            "analyze", "analysis", "examine", "evaluate", "assess",
            "compare", "contrast", "breakdown", "dissect", "study",
        },
        typical_reasoning_load=0.8,
        typical_creativity_load=0.3,
        typical_memory_load=0.5,
        avg_latency_ms=4000.0,
        avg_token_consumption=1500,
        preferred_model_characteristics={"analytical", "deep-reasoning", "comprehensive"},
        example_tasks=[
            "Analyze the themes in Hamlet",
            "Compare Python vs JavaScript for web development",
            "Evaluate this business proposal",
            "Break down the causes of inflation",
        ],
    ),
    
    CognitiveClass.MEMORY: CognitiveClassDefinition(
        cognitive_class=CognitiveClass.MEMORY,
        description="Recall, retrieval, and context-dependent information access",
        typical_patterns=[
            "remember",
            "recall",
            "what did",
            "earlier you said",
            "based on our conversation",
        ],
        keywords={
            "remember", "recall", "earlier", "previous", "before",
            "mentioned", "said", "discussed", "context", "history",
        },
        typical_reasoning_load=0.2,
        typical_creativity_load=0.1,
        typical_memory_load=0.9,
        avg_latency_ms=1000.0,
        avg_token_consumption=400,
        preferred_model_characteristics={"long-context", "retrieval-augmented"},
        example_tasks=[
            "What did we discuss about the project budget?",
            "Recall the three options I mentioned earlier",
            "Based on our previous conversation, what's next?",
        ],
    ),
    
    CognitiveClass.PLANNING: CognitiveClassDefinition(
        cognitive_class=CognitiveClass.PLANNING,
        description="Sequential goal decomposition and strategic planning",
        typical_patterns=[
            "plan",
            "schedule",
            "outline",
            "roadmap",
            "strategy",
            "steps to",
        ],
        keywords={
            "plan", "planning", "schedule", "outline", "roadmap",
            "strategy", "steps", "approach", "methodology", "timeline",
        },
        typical_reasoning_load=0.6,
        typical_creativity_load=0.4,
        typical_memory_load=0.4,
        avg_latency_ms=2500.0,
        avg_token_consumption=1000,
        preferred_model_characteristics={"planning", "structured", "strategic"},
        example_tasks=[
            "Create a project timeline for app development",
            "Plan a 7-day trip to Japan",
            "Outline a marketing strategy for Q1",
            "What steps are needed to learn machine learning?",
        ],
    ),
    
    CognitiveClass.SIMULATION: CognitiveClassDefinition(
        cognitive_class=CognitiveClass.SIMULATION,
        description="Scenario modeling, prediction, and what-if analysis",
        typical_patterns=[
            "what if",
            "simulate",
            "predict",
            "forecast",
            "model",
            "scenario",
        ],
        keywords={
            "what if", "simulate", "predict", "forecast", "model",
            "scenario", "hypothetical", "assume", "suppose", "projection",
        },
        typical_reasoning_load=0.7,
        typical_creativity_load=0.5,
        typical_memory_load=0.4,
        avg_latency_ms=3500.0,
        avg_token_consumption=1300,
        preferred_model_characteristics={"simulation", "predictive", "scenario-modeling"},
        example_tasks=[
            "What if interest rates rise by 2%?",
            "Simulate the outcome of this chess move",
            "Predict the impact of climate change on agriculture",
            "Model the effects of a supply chain disruption",
        ],
    ),
    
    CognitiveClass.GOVERNANCE: CognitiveClassDefinition(
        cognitive_class=CognitiveClass.GOVERNANCE,
        description="Policy enforcement, constraint checking, and compliance",
        typical_patterns=[
            "check if",
            "validate",
            "verify compliance",
            "audit",
            "enforce",
        ],
        keywords={
            "compliance", "policy", "rule", "regulation", "audit",
            "validate", "verify", "enforce", "check", "permitted",
        },
        typical_reasoning_load=0.5,
        typical_creativity_load=0.1,
        typical_memory_load=0.6,
        avg_latency_ms=1500.0,
        avg_token_consumption=600,
        preferred_model_characteristics={"reliable", "rule-based", "deterministic"},
        example_tasks=[
            "Check if this contract complies with GDPR",
            "Validate this code against security policies",
            "Audit this expense report",
            "Verify regulatory compliance",
        ],
    ),
    
    CognitiveClass.COORDINATION: CognitiveClassDefinition(
        cognitive_class=CognitiveClass.COORDINATION,
        description="Multi-agent orchestration and collaborative task management",
        typical_patterns=[
            "coordinate",
            "orchestrate",
            "manage workflow",
            "delegate",
            "synchronize",
        ],
        keywords={
            "coordinate", "orchestrate", "manage", "delegate", "workflow",
            "synchronize", "collaborate", "team", "multi-agent", "parallel",
        },
        typical_reasoning_load=0.6,
        typical_creativity_load=0.3,
        typical_memory_load=0.5,
        avg_latency_ms=2000.0,
        avg_token_consumption=900,
        preferred_model_characteristics={"orchestration", "multi-agent", "coordination"},
        example_tasks=[
            "Coordinate tasks between development and QA teams",
            "Orchestrate a multi-step data pipeline",
            "Manage parallel processing workflows",
            "Delegate tasks to specialized agents",
        ],
    ),
    
    CognitiveClass.EXECUTION: CognitiveClassDefinition(
        cognitive_class=CognitiveClass.EXECUTION,
        description="Action execution, tool use, and direct task completion",
        typical_patterns=[
            "do",
            "execute",
            "run",
            "perform",
            "calculate",
            "fetch",
        ],
        keywords={
            "execute", "run", "perform", "do", "calculate", "compute",
            "fetch", "retrieve", "call", "invoke", "action", "tool",
        },
        typical_reasoning_load=0.3,
        typical_creativity_load=0.1,
        typical_memory_load=0.2,
        avg_latency_ms=1000.0,
        avg_token_consumption=300,
        preferred_model_characteristics={"tool-use", "function-calling", "action-oriented"},
        example_tasks=[
            "Calculate the sum of these numbers",
            "Fetch the weather for New York",
            "Execute this database query",
            "Call the payment processing API",
        ],
    ),
}


# ============================================================================
# RISK CLASS TAXONOMY
# ============================================================================


@dataclass(frozen=True)
class RiskClassDefinition:
    """Definition of a risk classification level."""
    
    risk_class: RiskClass
    description: str
    
    # Thresholds
    min_composite_risk: float            # Minimum risk score for this class
    max_composite_risk: float            # Maximum risk score for this class
    
    # Safeguards required
    requires_validation: bool
    requires_human_review: bool
    requires_audit_trail: bool
    max_retry_attempts: int
    
    # Examples
    example_scenarios: List[str]


RISK_CLASS_TAXONOMY: Dict[RiskClass, RiskClassDefinition] = {
    RiskClass.LOW: RiskClassDefinition(
        risk_class=RiskClass.LOW,
        description="Minimal risk, safe for autonomous execution",
        min_composite_risk=0.0,
        max_composite_risk=0.3,
        requires_validation=False,
        requires_human_review=False,
        requires_audit_trail=False,
        max_retry_attempts=3,
        example_scenarios=[
            "Answering factual questions",
            "Simple translations",
            "Basic classification tasks",
        ],
    ),
    
    RiskClass.MEDIUM: RiskClassDefinition(
        risk_class=RiskClass.MEDIUM,
        description="Moderate risk, output validation recommended",
        min_composite_risk=0.3,
        max_composite_risk=0.6,
        requires_validation=True,
        requires_human_review=False,
        requires_audit_trail=True,
        max_retry_attempts=2,
        example_scenarios=[
            "Content generation for marketing",
            "Code generation",
            "Data analysis",
        ],
    ),
    
    RiskClass.HIGH: RiskClassDefinition(
        risk_class=RiskClass.HIGH,
        description="High risk, requires oversight and validation",
        min_composite_risk=0.6,
        max_composite_risk=0.85,
        requires_validation=True,
        requires_human_review=True,
        requires_audit_trail=True,
        max_retry_attempts=1,
        example_scenarios=[
            "Financial advice",
            "Medical information",
            "Legal document generation",
        ],
    ),
    
    RiskClass.CRITICAL: RiskClassDefinition(
        risk_class=RiskClass.CRITICAL,
        description="Mission-critical, maximum safeguards required",
        min_composite_risk=0.85,
        max_composite_risk=1.0,
        requires_validation=True,
        requires_human_review=True,
        requires_audit_trail=True,
        max_retry_attempts=1,
        example_scenarios=[
            "Safety-critical systems",
            "Regulated healthcare decisions",
            "Financial trading",
            "Legal contract execution",
        ],
    ),
}


# ============================================================================
# REASONING DEPTH TAXONOMY
# ============================================================================


@dataclass(frozen=True)
class ReasoningDepthDefinition:
    """Definition of reasoning depth level."""
    
    depth: ReasoningDepth
    description: str
    
    min_steps: int                       # Minimum inference steps
    max_steps: int                       # Maximum inference steps
    
    requires_chain_of_thought: bool
    typical_latency_ms: float
    
    example_tasks: List[str]


REASONING_DEPTH_TAXONOMY: Dict[ReasoningDepth, ReasoningDepthDefinition] = {
    ReasoningDepth.SHALLOW: ReasoningDepthDefinition(
        depth=ReasoningDepth.SHALLOW,
        description="1-2 inference steps, immediate answers",
        min_steps=1,
        max_steps=2,
        requires_chain_of_thought=False,
        typical_latency_ms=500.0,
        example_tasks=[
            "What is 2+2?",
            "Define 'algorithm'",
            "Is this email spam?",
        ],
    ),
    
    ReasoningDepth.MEDIUM: ReasoningDepthDefinition(
        depth=ReasoningDepth.MEDIUM,
        description="3-5 inference steps, moderate reasoning",
        min_steps=3,
        max_steps=5,
        requires_chain_of_thought=False,
        typical_latency_ms=1500.0,
        example_tasks=[
            "Explain how a car engine works",
            "Compare two products",
            "Solve a simple math word problem",
        ],
    ),
    
    ReasoningDepth.DEEP: ReasoningDepthDefinition(
        depth=ReasoningDepth.DEEP,
        description="6-10 inference steps, substantial reasoning",
        min_steps=6,
        max_steps=10,
        requires_chain_of_thought=True,
        typical_latency_ms=3000.0,
        example_tasks=[
            "Solve a complex logic puzzle",
            "Analyze the root causes of a system failure",
            "Design a software architecture",
        ],
    ),
    
    ReasoningDepth.EXTREME: ReasoningDepthDefinition(
        depth=ReasoningDepth.EXTREME,
        description="10+ inference steps, maximum reasoning",
        min_steps=10,
        max_steps=999,
        requires_chain_of_thought=True,
        typical_latency_ms=5000.0,
        example_tasks=[
            "Prove a mathematical theorem",
            "Design a complete distributed system",
            "Perform comprehensive strategic analysis",
        ],
    ),
}


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================


def get_cognitive_class_definition(cognitive_class: CognitiveClass) -> CognitiveClassDefinition:
    """Get formal definition for a cognitive class."""
    return COGNITIVE_CLASS_TAXONOMY[cognitive_class]


def get_risk_class_definition(risk_class: RiskClass) -> RiskClassDefinition:
    """Get formal definition for a risk class."""
    return RISK_CLASS_TAXONOMY[risk_class]


def get_reasoning_depth_definition(depth: ReasoningDepth) -> ReasoningDepthDefinition:
    """Get formal definition for a reasoning depth."""
    return REASONING_DEPTH_TAXONOMY[depth]


def classify_risk_by_score(composite_risk: float) -> RiskClass:
    """
    Classify risk level by composite risk score.
    
    Args:
        composite_risk: Composite risk score (0.0 - 1.0)
        
    Returns:
        Appropriate risk class
    """
    for risk_class, definition in RISK_CLASS_TAXONOMY.items():
        if definition.min_composite_risk <= composite_risk <= definition.max_composite_risk:
            return risk_class
    
    # Fallback
    return RiskClass.CRITICAL if composite_risk >= 0.85 else RiskClass.LOW


def classify_reasoning_depth_by_steps(estimated_steps: int) -> ReasoningDepth:
    """
    Classify reasoning depth by estimated inference steps.
    
    Args:
        estimated_steps: Estimated reasoning steps
        
    Returns:
        Appropriate reasoning depth
    """
    if estimated_steps <= 2:
        return ReasoningDepth.SHALLOW
    elif estimated_steps <= 5:
        return ReasoningDepth.MEDIUM
    elif estimated_steps <= 10:
        return ReasoningDepth.DEEP
    else:
        return ReasoningDepth.EXTREME


__all__ = [
    "CognitiveClassDefinition",
    "RiskClassDefinition",
    "ReasoningDepthDefinition",
    "COGNITIVE_CLASS_TAXONOMY",
    "RISK_CLASS_TAXONOMY",
    "REASONING_DEPTH_TAXONOMY",
    "get_cognitive_class_definition",
    "get_risk_class_definition",
    "get_reasoning_depth_definition",
    "classify_risk_by_score",
    "classify_reasoning_depth_by_steps",
]
