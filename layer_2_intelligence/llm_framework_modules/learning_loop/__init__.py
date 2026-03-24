"""
Self-Critique & Learning Loop Framework
========================================

A feedback-driven framework for continuous improvement of AI systems through
self-critique, confidence assessment, error detection, and rule evolution.

Core Components:
----------------
1. Feedback Collector
   - Collect user feedback on outputs
   - Track usefulness ratings
   - Record success/failure patterns
   - Aggregate feedback metrics

2. Confidence Evaluator
   - Measure output confidence
   - Assess prediction certainty
   - Track confidence calibration
   - Identify overconfident predictions

3. Error Detector
   - Identify incorrect outputs
   - Detect hallucinations
   - Track error patterns
   - Classify error types

4. Rule Updater
   - Update rules based on feedback
   - Evolve decision logic
   - Track rule performance
   - Manage rule versions

5. Learning Loop Engine
   - Orchestrate feedback cycle
   - Trigger learning updates
   - Monitor improvement metrics
   - Generate learning reports

Integration Points:
-------------------
- LLM Agents: Critique agent outputs, improve prompts
- Recommenders: Learn from clicks, improve recommendations
- Content Generators: Evaluate content quality, refine generation

Usage:
------
    from learning_loop import LearningLoop, FeedbackType, ConfidenceLevel
    
    # Initialize learning loop
    loop = LearningLoop(name="my_agent")
    
    # Generate output
    output = agent.generate(prompt)
    
    # Evaluate confidence
    confidence = loop.evaluate_confidence(output)
    
    # Collect feedback
    loop.collect_feedback(
        output_id=output.id,
        feedback_type=FeedbackType.USEFUL,
        rating=4.5,
        comment="Good response"
    )
    
    # Check for errors
    if loop.detect_errors(output):
        loop.update_rules(output, error_info)
    
    # Get learning insights
    insights = loop.get_learning_insights()

Author: JMAY Framework
Version: 1.0.0
License: See LICENSE file
"""

__version__ = "1.0.0"
__author__ = "JMAY Framework"
__status__ = "Production"

from .feedback_collector import (
    FeedbackCollector,
    Feedback,
    FeedbackType,
    FeedbackMetrics
)

from .confidence_evaluator import (
    ConfidenceEvaluator,
    ConfidenceLevel,
    ConfidenceScore,
    CalibrationMetrics
)

from .error_detector import (
    ErrorDetector,
    ErrorType,
    Error,
    ErrorPattern
)

from .rule_updater import (
    RuleUpdater,
    Rule,
    RuleStatus,
    RuleVersion,
    RulePerformance
)

from .learning_loop import (
    LearningLoop,
    LearningCycle,
    LearningMetrics,
    ImprovementReport
)

__all__ = [
    # Feedback Collection
    "FeedbackCollector",
    "Feedback",
    "FeedbackType",
    "FeedbackMetrics",
    
    # Confidence Evaluation
    "ConfidenceEvaluator",
    "ConfidenceLevel",
    "ConfidenceScore",
    "CalibrationMetrics",
    
    # Error Detection
    "ErrorDetector",
    "ErrorType",
    "Error",
    "ErrorPattern",
    
    # Rule Management
    "RuleUpdater",
    "Rule",
    "RuleStatus",
    "RuleVersion",
    "RulePerformance",
    
    # Core Learning Loop
    "LearningLoop",
    "LearningCycle",
    "LearningMetrics",
    "ImprovementReport",
]
