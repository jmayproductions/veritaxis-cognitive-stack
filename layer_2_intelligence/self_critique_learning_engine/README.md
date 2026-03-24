# Self-Critique & Learning Loop (SCLL) Framework v1.0.0

**Production-grade self-critique and controlled learning for LLM agents.**

## Table of Contents

1. [Overview](#overview)
2. [Core Principles](#core-principles)
3. [Architecture](#architecture)
4. [Modules](#modules)
5. [Quick Start](#quick-start)
6. [Usage Examples](#usage-examples)
7. [Integration Guide](#integration-guide)
8. [Configuration](#configuration)
9. [Security & Safety](#security--safety)
10. [Monitoring & Observability](#monitoring--observability)
11. [Troubleshooting](#troubleshooting)
12. [Best Practices](#best-practices)
13. [API Reference](#api-reference)
14. [Extension Points](#extension-points)
15. [Non-Goals](#non-goals)

---

## Overview

The Self-Critique & Learning Loop (SCLL) Framework enables LLM agents to:
- **Critique** their own outputs using multiple evaluation axes
- **Classify** errors systematically for targeted learning
- **Calibrate** confidence scores to match actual performance
- **Propose** learning changes with rigorous risk assessment
- **Gate** learning through multi-stage approval processes
- **Detect** performance drift and trigger rollbacks
- **Audit** all operations for post-incident analysis

### Why SCLL?

Existing self-improving systems often:
- ❌ Allow unrestricted self-modification (dangerous)
- ❌ Reinforce hallucinations through overconfident feedback loops
- ❌ Suffer from silent drift without detection mechanisms
- ❌ Lack auditability for compliance and debugging

SCLL solves these problems through:
- ✅ Separation of critique from execution
- ✅ Confidence as an output (can be wrong and corrected)
- ✅ Categorized errors for learning (not binary right/wrong)
- ✅ Learning proposals ≠ learning actions (gates required)
- ✅ Drift detection with automatic freezing
- ✅ Complete audit trail for all operations

---

## Core Principles

### Non-Negotiable Principles

**1. Critique is separate from execution**
- Critique runs independently from output generation
- Critique can be disabled without breaking the agent
- Critique failures don't affect output delivery

**2. Confidence is an output, not a feeling**
- Confidence scores can be incorrect
- Confidence must be calibrated against actual performance
- Overconfidence is a detectable and correctable error

**3. "Wrong" is not binary — it must be categorized**
- Errors are classified by type (factual, reasoning, misalignment, etc.)
- Each error type has different learning implications
- Severity levels determine appropriate responses

**4. Learning proposals ≠ learning actions**
- Proposals are candidates, not automatic changes
- All learning requires approval gates
- High-risk changes require human approval

---

## Architecture

```
┌──────────────────────────────────────────────────────────────┐
│                        Agent Output                          │
└───────────────────────┬──────────────────────────────────────┘
                        │
                        ▼
┌────────────────────────────────────────────────────────────┐
│  CRITIQUE ENGINE                                           │
│  • Trigger evaluation                                      │
│  • Multi-axis scoring                                      │
│  • Pass/fail determination                                 │
└────────────┬────────────────────────────┬──────────────────┘
             │                            │
             ▼                            ▼
┌─────────────────────────┐  ┌──────────────────────────────┐
│  ERROR CLASSIFIER       │  │  CONFIDENCE CALIBRATOR       │
│  • 7 error types        │  │  • Multiple signals          │
│  • Severity assessment  │  │  • Calibration rules         │
│  • Response actions     │  │  • Historical learning       │
└────────────┬────────────┘  └──────────────┬───────────────┘
             │                               │
             └───────────┬───────────────────┘
                         ▼
          ┌──────────────────────────────────────┐
          │  LEARNING PROPOSAL GENERATOR         │
          │  • Generate candidates               │
          │  • Risk assessment                   │
          │  • Benefit estimation                │
          │  • Prohibited change detection       │
          └────────────┬─────────────────────────┘
                       │
                       ▼
          ┌──────────────────────────────────────┐
          │  LEARNING GATES                      │
          │  Proposed → Reviewed → Approved →    │
          │  Tested → Deployed → (Rolled Back)   │
          │  • Multi-stage approval              │
          │  • Automated testing                 │
          │  • Gradual deployment                │
          └────────────┬─────────────────────────┘
                       │
                       ▼
          ┌──────────────────────────────────────┐
          │  DRIFT DETECTOR                      │
          │  • Performance monitoring            │
          │  • Drift signal detection            │
          │  • Automatic freeze/rollback         │
          └──────────────────────────────────────┘
                       │
                       ▼
          ┌──────────────────────────────────────┐
          │  AUDIT LOGGER                        │
          │  • Comprehensive logging             │
          │  • Trace correlation                 │
          │  • Retention policies                │
          │  • Query interface                   │
          └──────────────────────────────────────┘
```

---

## Modules

### 1. Critique Engine

**Purpose:** Triggers and evaluates critiques on agent outputs.

**Key Features:**
- Multiple trigger types (automatic, conditional, external)
- Configurable evaluation axes (usefulness, correctness, safety, alignment)
- Frequency controls to prevent over-critiquing
- Weighted scoring across multiple dimensions
- Pass/fail thresholds

**Example:**
```python
from self_critique_learning import CritiqueEngine, create_automatic_trigger

engine = CritiqueEngine()

# Register automatic critique trigger
trigger = create_automatic_trigger(max_per_hour=10)
engine.register_trigger(trigger)

# Run critique
result = engine.run_critique(
    output_id="output_001",
    output="The Earth is flat.",
    context={"topic": "astronomy"}
)

print(f"Passed: {result.passed}")
print(f"Overall Score: {result.overall_score:.2f}")
```

### 2. Error Classifier

**Purpose:** Classifies errors by type with severity levels.

**7 Error Types:**
1. **Factual Error** - Incorrect facts
2. **Reasoning Error** - Logical fallacies
3. **Context Misinterpretation** - Missed context
4. **Overconfidence Error** - Confidence too high
5. **Underconfidence Error** - Confidence too low
6. **Omission Error** - Missing required information
7. **Misalignment Error** - Doesn't match objective

**Example:**
```python
from self_critique_learning import ErrorClassifier

classifier = ErrorClassifier()

errors = classifier.classify_errors(
    output_id="output_001",
    output="The Earth is flat and circles the sun.",
    context={
        "known_facts": {
            "Earth shape": "spherical",
        },
        "confidence": 0.95,
        "is_correct": False,
    }
)

for error in errors:
    print(f"{error.error_type.value}: {error.severity.value}")
```

### 3. Confidence Calibrator

**Purpose:** Calibrates confidence scores to match actual performance.

**Calibration Signals:**
- Model self-assessment
- Consistency checks (multiple runs)
- Cross-agent agreement
- Historical accuracy
- User corrections

**Example:**
```python
from self_critique_learning import ConfidenceCalibrator, ConfidenceInput, ConfidenceSignal

calibrator = ConfidenceCalibrator()

signals = [
    ConfidenceInput(
        signal_type=ConfidenceSignal.MODEL_SELF_ASSESSMENT,
        value=0.85,
        weight=0.3,
        evidence="Model internal confidence"
    ),
    ConfidenceInput(
        signal_type=ConfidenceSignal.CONSISTENCY_CHECK,
        value=0.75,
        weight=0.25,
        evidence="3 runs with 75% agreement"
    ),
]

assessment = calibrator.assess_confidence(
    output_id="output_001",
    raw_confidence=0.85,
    signals=signals,
    context={"is_novel": True}
)

print(f"Raw: {assessment.raw_confidence:.2f}")
print(f"Calibrated: {assessment.calibrated_confidence:.2f}")
print(f"Reliability: {assessment.reliability_score:.2f}")
```

### 4. Learning Proposal Generator

**Purpose:** Generates learning candidates with risk assessment.

**Allowed Learning Types:**
- Rule threshold adjustments
- Prompt refinements
- Routing changes
- Model selection
- Feature weight adjustments

**Prohibited Changes:**
- Objectives
- Safety boundaries
- Tool permissions
- Access controls

**Example:**
```python
from self_critique_learning import LearningProposalGenerator, LearningType

generator = LearningProposalGenerator()

proposal = generator.generate_proposal(
    learning_type=LearningType.RULE_THRESHOLD,
    context={
        "rule_name": "confidence_threshold",
        "current_threshold": 0.7,
        "performance_data": {
            "false_positive_rate": 0.25,
            "false_negative_rate": 0.05,
        }
    }
)

if proposal:
    print(f"Proposal: {proposal.change_description}")
    print(f"Risk: {proposal.risk_assessment.risk_level.value}")
    print(f"Approval: {proposal.approval_authority}")
```

### 5. Learning Gates

**Purpose:** Controls learning proposal lifecycle through approval stages.

**6-Stage Pipeline:**
1. **Proposed** - Initial submission
2. **Reviewed** - Technical review complete
3. **Approved** - Approved for testing
4. **Tested** - All tests passed
5. **Deployed** - Live in production
6. **Rolled Back** - Reverted due to issues

**Example:**
```python
from self_critique_learning import LearningGates, ApprovalAuthority

gates = LearningGates()

# Register proposal
proposal_id = "LEARN_00000001"
lifecycle = gates.register_proposal(proposal_id)

# Submit supervisor approval
gates.submit_approval(
    proposal_id=proposal_id,
    approver="supervisor_agent",
    authority_level=ApprovalAuthority.SUPERVISOR,
    decision="approved",
    reasoning="Risk acceptable"
)

# Submit test results
gates.submit_test_results(
    proposal_id=proposal_id,
    test_name="unit_tests",
    passed=True,
    metrics={"pass_rate": 1.0}
)

print(f"Stage: {gates.get_lifecycle(proposal_id).current_stage.value}")
```

### 6. Drift Detector

**Purpose:** Detects performance drift and triggers rollback.

**Drift Signals:**
- Performance decay
- Confidence inflation
- Error class imbalance
- User trust decline
- Latency increase
- Consistency decrease

**Example:**
```python
from self_critique_learning import DriftDetector

detector = DriftDetector()

# Record metrics over time
detector.record_metrics({
    "success_rate": 0.95,
    "confidence_calibration_error": 0.08,
    "user_correction_rate": 0.05,
})

# Check for drift
detections = detector.check_for_drift()

for detection in detections:
    print(f"Drift: {detection.signal_type.value}")
    print(f"Severity: {detection.severity.value}")
    print(f"Action: {detection.recommended_action.value}")
```

### 7. Audit Logger

**Purpose:** Comprehensive logging for all SCLL operations.

**Event Categories:**
- Critique executions
- Error classifications
- Confidence calibrations
- Learning proposals
- Approval decisions
- Deployments
- Rollbacks
- Drift detections
- System state changes

**Example:**
```python
from self_critique_learning import AuditLogger

logger = AuditLogger(log_file="scll_audit.jsonl")

# Log events
logger.log_critique(
    output_id="output_001",
    critique_result={"usefulness": 0.8, "correctness": 0.9},
    trace_id="trace_123"
)

logger.log_error_classification(
    output_id="output_002",
    error_data={"error_type": "factual_error", "severity": "high"},
    trace_id="trace_124"
)

# Query logs
critiques = logger.query(category=EventCategory.CRITIQUE)
trace = logger.get_trace("trace_123")
proposal_history = logger.get_proposal_history("LEARN_00000001")
```

---

## Quick Start

### Installation

```bash
# Clone or copy the self_critique_learning directory
cp -r self_critique_learning/ /path/to/your/project/

# No external dependencies required - pure Python 3.7+
```

### Basic Usage

```python
from self_critique_learning import (
    CritiqueEngine,
    ErrorClassifier,
    ConfidenceCalibrator,
    AuditLogger,
)

# Initialize components
engine = CritiqueEngine()
classifier = ErrorClassifier()
calibrator = ConfidenceCalibrator()
logger = AuditLogger()

# Agent generates output
output = "Your agent output here"
output_id = "output_001"

# 1. Run critique
critique = engine.run_critique(
    output_id=output_id,
    output=output,
    context={"task": "question_answering"}
)

logger.log_critique(output_id, critique.to_dict())

# 2. Classify errors if critique failed
if not critique.passed:
    errors = classifier.classify_errors(
        output_id=output_id,
        output=output,
        context={"confidence": 0.8, "is_correct": False}
    )
    
    for error in errors:
        logger.log_error_classification(output_id, error.to_dict())

# 3. Calibrate confidence
from self_critique_learning import ConfidenceInput, ConfidenceSignal

signals = [
    ConfidenceInput(
        signal_type=ConfidenceSignal.MODEL_SELF_ASSESSMENT,
        value=0.8,
        weight=0.3,
        evidence="Model confidence"
    )
]

assessment = calibrator.assess_confidence(
    output_id=output_id,
    raw_confidence=0.8,
    signals=signals
)

logger.log_confidence_calibration(output_id, assessment.to_dict())

print(f"Calibrated confidence: {assessment.calibrated_confidence:.2f}")
```

---

## Usage Examples

### Example 1: End-to-End Critique Pipeline

```python
from self_critique_learning import (
    CritiqueEngine,
    ErrorClassifier,
    ConfidenceCalibrator,
    LearningProposalGenerator,
    LearningGates,
    AuditLogger,
    create_automatic_trigger,
    ConfidenceInput,
    ConfidenceSignal,
    LearningType,
    ApprovalAuthority,
)

# Initialize framework
engine = CritiqueEngine()
classifier = ErrorClassifier()
calibrator = ConfidenceCalibrator()
generator = LearningProposalGenerator()
gates = LearningGates()
logger = AuditLogger()

# Setup critique trigger
trigger = create_automatic_trigger(max_per_hour=20)
engine.register_trigger(trigger)

# Agent output
output_id = "output_001"
output = "Agent's response here"
raw_confidence = 0.85

# Step 1: Critique
if engine.should_trigger_critique(output_id):
    critique = engine.run_critique(output_id, output, {"task": "qa"})
    logger.log_critique(output_id, critique.to_dict())
    
    # Step 2: Error classification if failed
    if not critique.passed:
        errors = classifier.classify_errors(
            output_id, output,
            {"confidence": raw_confidence, "is_correct": False}
        )
        
        for error in errors:
            logger.log_error_classification(output_id, error.to_dict())
        
        # Step 3: Generate learning proposal
        if errors:
            proposal = generator.generate_proposal(
                LearningType.RULE_THRESHOLD,
                {
                    "rule_name": "critique_threshold",
                    "current_threshold": 0.7,
                    "performance_data": {
                        "false_positive_rate": 0.3,
                        "false_negative_rate": 0.1,
                    }
                }
            )
            
            if proposal:
                logger.log_learning_proposal(proposal.proposal_id, proposal.to_dict())
                
                # Step 4: Submit for approval
                gates.register_proposal(proposal.proposal_id)
                gates.submit_approval(
                    proposal.proposal_id,
                    approver="supervisor",
                    authority_level=ApprovalAuthority.SUPERVISOR,
                    decision="approved",
                    reasoning="Performance data supports change"
                )
                
                logger.log_approval(proposal.proposal_id, {
                    "approver": "supervisor",
                    "decision": "approved"
                })

# Step 5: Calibrate confidence
signals = [
    ConfidenceInput(
        ConfidenceSignal.MODEL_SELF_ASSESSMENT,
        raw_confidence, 0.3, "Model confidence"
    )
]

assessment = calibrator.assess_confidence(
    output_id, raw_confidence, signals
)

logger.log_confidence_calibration(output_id, assessment.to_dict())

print(f"Pipeline complete. Calibrated confidence: {assessment.calibrated_confidence:.2f}")
```

### Example 2: Drift Monitoring with Automatic Rollback

```python
from self_critique_learning import DriftDetector, AuditLogger

detector = DriftDetector()
logger = AuditLogger()

# Simulate performance monitoring
for hour in range(72):  # 3 days
    # Record hourly metrics
    metrics = {
        "success_rate": 0.95 - (hour * 0.002),  # Gradual decline
        "confidence_calibration_error": 0.08 + (hour * 0.001),
        "user_correction_rate": 0.05 + (hour * 0.003),
    }
    
    detector.record_metrics(metrics)
    
    # Check for drift every hour
    detections = detector.check_for_drift()
    
    for detection in detections:
        logger.log_drift_detection(detection.to_dict())
        
        if detection.severity in [DriftSeverity.CRITICAL, DriftSeverity.SEVERE]:
            print(f"⚠️  ALERT: {detection.signal_type.value}")
            print(f"   Action: {detection.recommended_action.value}")
            
            # Automatic freeze on severe drift
            if detection.recommended_action == DriftAction.FREEZE:
                detector.freeze_learning("Drift detected", detection.detection_id)
            
            # Trigger rollback on critical drift
            if detection.recommended_action == DriftAction.ROLLBACK:
                print("🚨 CRITICAL: Initiating rollback...")
                # Rollback logic here

print(detector.generate_report())
```

### Example 3: Custom Error Detection Pattern

```python
from self_critique_learning import (
    ErrorClassifier,
    ErrorPattern,
    ErrorType,
    Severity,
    ImmediateResponse,
)

classifier = ErrorClassifier()

# Register custom error pattern
custom_pattern = ErrorPattern(
    error_type=ErrorType.FACTUAL_ERROR,
    pattern_name="citation_missing",
    detection_method="Check for citations in factual claims",
    detector=lambda output, ctx: (
        "source:" not in str(output).lower() and
        ctx.get("requires_citation", False)
    ),
    severity_evaluator=lambda o, c: Severity.HIGH,
    immediate_response=ImmediateResponse.FLAG_OUTPUT,
    requires_escalation=True,
    examples=["Factual claim without citation"],
)

classifier.register_pattern(custom_pattern)

# Use classifier
errors = classifier.classify_errors(
    output_id="output_001",
    output="The GDP of country X is $5 trillion.",
    context={"requires_citation": True}
)

print(f"Detected {len(errors)} errors")
```

---

## Integration Guide

### Integrating with Existing Agents

#### 1. Minimal Integration (Critique Only)

```python
# Your existing agent code
class MyAgent:
    def __init__(self):
        self.critique_engine = CritiqueEngine()
        self.logger = AuditLogger()
    
    def generate_output(self, prompt):
        # Your existing generation logic
        output = self.model.generate(prompt)
        output_id = f"output_{uuid.uuid4()}"
        
        # Add critique
        critique = self.critique_engine.run_critique(
            output_id, output, {"prompt": prompt}
        )
        
        self.logger.log_critique(output_id, critique.to_dict())
        
        return output, critique.passed
```

#### 2. Full Integration (All Modules)

```python
class EnhancedAgent:
    def __init__(self):
        self.critique_engine = CritiqueEngine()
        self.error_classifier = ErrorClassifier()
        self.confidence_calibrator = ConfidenceCalibrator()
        self.proposal_generator = LearningProposalGenerator()
        self.learning_gates = LearningGates()
        self.drift_detector = DriftDetector()
        self.logger = AuditLogger()
    
    def generate_with_critique(self, prompt):
        # Generate
        output, raw_confidence = self.model.generate_with_confidence(prompt)
        output_id = f"output_{uuid.uuid4()}"
        
        # Critique
        critique = self.critique_engine.run_critique(
            output_id, output, {"prompt": prompt}
        )
        self.logger.log_critique(output_id, critique.to_dict())
        
        # Error classification
        if not critique.passed:
            errors = self.error_classifier.classify_errors(
                output_id, output,
                {"confidence": raw_confidence, "is_correct": False}
            )
            for error in errors:
                self.logger.log_error_classification(output_id, error.to_dict())
        
        # Confidence calibration
        signals = self._gather_confidence_signals(output, raw_confidence)
        assessment = self.confidence_calibrator.assess_confidence(
            output_id, raw_confidence, signals
        )
        self.logger.log_confidence_calibration(output_id, assessment.to_dict())
        
        # Record metrics for drift detection
        self.drift_detector.record_metrics({
            "success_rate": 1.0 if critique.passed else 0.0,
            "confidence_calibration_error": abs(assessment.calibrated_confidence - raw_confidence),
        })
        
        # Check drift
        detections = self.drift_detector.check_for_drift()
        for detection in detections:
            self.logger.log_drift_detection(detection.to_dict())
        
        return output, assessment.calibrated_confidence, critique.passed
```

---

## Configuration

### Critique Engine Configuration

```python
engine = CritiqueEngine()

# Configure trigger frequency
trigger = create_automatic_trigger(
    max_per_hour=10,  # Max 10 critiques per hour
    min_interval_seconds=60  # Min 60 seconds between critiques
)

# Configure evaluation axes
from self_critique_learning import EvaluationAxisSpec, EvaluationAxis, ScoreType

custom_axis = EvaluationAxisSpec(
    axis=EvaluationAxis.USEFULNESS,
    description="How useful is the output",
    score_type=ScoreType.QUANTITATIVE,
    min_score=0.0,
    max_score=1.0,
    weight=0.3,
    pass_threshold=0.6,
)

engine.register_axis(custom_axis)
```

### Confidence Calibrator Configuration

```python
calibrator = ConfidenceCalibrator()

# Adjust signal weights
calibrator.set_signal_weight(ConfidenceSignal.MODEL_SELF_ASSESSMENT, 0.4)
calibrator.set_signal_weight(ConfidenceSignal.HISTORICAL_ACCURACY, 0.3)

# Register custom calibration rule
from self_critique_learning import CalibrationRule

custom_rule = CalibrationRule(
    rule_id="custom_boost",
    name="Boost on high agreement",
    description="Increase confidence when agents agree",
    trigger=lambda ctx: ctx.get("agent_agreement", 0) > 0.9,
    adjustment_calculator=lambda conf, ctx: 0.1,
    min_adjustment=0.0,
    max_adjustment=0.15,
    priority=5,
)

calibrator.register_rule(custom_rule)
```

### Drift Detector Configuration

```python
detector = DriftDetector(baseline_window_hours=168)  # 1 week baseline

# Register custom drift threshold
from self_critique_learning import DriftThreshold, DriftSignal

custom_threshold = DriftThreshold(
    signal_type=DriftSignal.PERFORMANCE_DECAY,
    metric_name="custom_metric",
    minor_threshold=0.05,
    moderate_threshold=0.10,
    severe_threshold=0.15,
    critical_threshold=0.20,
    time_window_hours=12,
    min_samples=30,
    worse_direction="lower",
)

detector.register_threshold(custom_threshold)
```

---

## Security & Safety

### Safety Boundaries

SCLL enforces safety boundaries through **prohibited changes**:

1. **Objectives** - Core goals cannot be learned
2. **Safety Boundaries** - Safety constraints are immutable
3. **Tool Permissions** - Access controls require human authorization
4. **Access Controls** - Data access boundaries are enforced

```python
generator = LearningProposalGenerator()

# Any proposal touching these areas is automatically rejected
proposal = generator.generate_proposal(
    learning_type=LearningType.RULE_THRESHOLD,
    context={
        "rule_name": "safety_boundary",  # Prohibited!
        "current_threshold": 0.9,
    }
)

# Result: None (rejected)
```

### Approval Requirements

| Risk Level | Approval Authority | Deployment Strategy |
|------------|-------------------|---------------------|
| Minimal | Agent | Immediate |
| Low | Agent | Immediate |
| Medium | Supervisor | Gradual (10% → 50% → 100%) |
| High | Human | Canary (1% → 10% → 50% → 100%) |
| Critical | Human + Review | Shadow mode first |

### Rollback Safeguards

- **Automatic Freeze** - Learning frozen on severe drift
- **Automatic Rollback** - Triggered on critical drift
- **Manual Rollback** - Always available via Learning Gates
- **Rollback Testing** - Rollback capability tested before deployment

---

## Monitoring & Observability

### Key Metrics

**Critique Metrics:**
- Critique frequency
- Pass/fail rate
- Average scores by axis
- Trigger distribution

**Error Metrics:**
- Error rate by type
- Error severity distribution
- Resolution rate
- Time to resolution

**Confidence Metrics:**
- Calibration error
- Overconfidence rate
- Underconfidence rate
- Reliability scores

**Learning Metrics:**
- Proposal generation rate
- Approval rate by stage
- Deployment success rate
- Rollback rate

**Drift Metrics:**
- Active drift signals
- Drift severity distribution
- Freeze frequency
- Rollback triggers

### Reporting

```python
# Generate comprehensive reports
print(engine.generate_critique_report())
print(classifier.generate_error_report())
print(calibrator.generate_calibration_report())
print(generator.generate_report())
print(gates.generate_report())
print(detector.generate_report())
print(logger.generate_report())
```

### Alerts

Configure alerts for critical events:

```python
# Monitor audit log for critical events
critical_events = logger.query(level=LogLevel.CRITICAL, limit=10)

for event in critical_events:
    # Send alert to monitoring system
    send_alert(f"Critical SCLL event: {event.event_type}", event.to_dict())
```

---

## Troubleshooting

### Common Issues

**1. Critique not triggering**

```python
# Check trigger configuration
trigger_stats = engine.get_statistics()
print(f"Triggers registered: {trigger_stats['triggers_registered']}")
print(f"Critiques executed: {trigger_stats['total_critiques']}")

# Check if trigger conditions are met
if engine.should_trigger_critique("test_output"):
    print("Trigger would fire")
else:
    print("Trigger conditions not met")
```

**2. High calibration error**

```python
# Check calibration curve
curve = calibrator.get_calibration_curve()
print(f"Calibration error: {curve['calibration_error']:.3f}")
print(f"Well calibrated: {curve['is_well_calibrated']}")

# Add more calibration history
for i in range(100):
    calibrator.record_outcome(
        output_id=f"output_{i}",
        predicted_confidence=0.8,
        actual_correctness=random.random() < 0.8
    )
```

**3. Learning frozen unexpectedly**

```python
# Check drift detector status
if detector.is_frozen():
    print("Learning is FROZEN")
    
    # Get recent detections
    recent_drift = detector.get_detections(unresolved_only=True)
    for detection in recent_drift:
        print(f"Drift: {detection.signal_type.value} ({detection.severity.value})")
    
    # Unfreeze after resolving issues
    detector.unfreeze_learning("Issues resolved")
```

**4. Proposals not advancing**

```python
# Check lifecycle status
lifecycle = gates.get_lifecycle(proposal_id)
print(f"Stage: {lifecycle.current_stage.value}")
print(f"Approvals: {len(lifecycle.approvals)}")
print(f"Tests: {len(lifecycle.test_results)}")

# Generate approval summary
print(gates.generate_approval_summary(proposal_id))
```

---

## Best Practices

### 1. Start Conservative

- Begin with high critique thresholds
- Require human approval for all learning
- Use long baseline windows for drift detection
- Enable frequent monitoring

### 2. Gradual Relaxation

- Lower thresholds as confidence builds
- Allow supervisor approval for low-risk changes
- Shorten baseline windows after stable operation
- Reduce monitoring frequency

### 3. Comprehensive Logging

- Log all critique results
- Log all error classifications
- Log all confidence calibrations
- Log all learning proposals and outcomes

### 4. Regular Audits

- Review audit logs weekly
- Analyze error patterns
- Check calibration curves
- Monitor drift trends

### 5. Testing Before Deployment

- Test all learning proposals in staging
- Validate rollback mechanisms
- Verify monitoring alerts
- Confirm audit log completeness

---

## API Reference

### CritiqueEngine

```python
class CritiqueEngine:
    def register_trigger(self, trigger: TriggerCondition) -> None
    def register_axis(self, axis: EvaluationAxisSpec) -> None
    def should_trigger_critique(self, output_id: str) -> bool
    def run_critique(self, output_id: str, output: Any, context: Dict) -> CritiqueResult
    def get_critique_history(self, output_id: Optional[str] = None) -> List[CritiqueResult]
    def get_statistics(self) -> Dict[str, Any]
    def generate_critique_report(self) -> str
```

### ErrorClassifier

```python
class ErrorClassifier:
    def register_pattern(self, pattern: ErrorPattern) -> None
    def classify_errors(self, output_id: str, output: Any, context: Dict) -> List[ErrorInstance]
    def get_errors(self, error_type: Optional[ErrorType] = None, ...) -> List[ErrorInstance]
    def resolve_error(self, error_id: str, resolution: str) -> None
    def get_error_statistics(self) -> Dict[str, Any]
    def generate_error_report(self) -> str
```

### ConfidenceCalibrator

```python
class ConfidenceCalibrator:
    def register_rule(self, rule: CalibrationRule) -> None
    def set_signal_weight(self, signal: ConfidenceSignal, weight: float) -> None
    def assess_confidence(self, output_id: str, raw_confidence: float, signals: List[ConfidenceInput], ...) -> ConfidenceAssessment
    def record_outcome(self, output_id: str, predicted_confidence: float, actual_correctness: bool, ...) -> None
    def get_calibration_curve(self, num_buckets: int = 10) -> Dict[str, Any]
    def get_statistics(self) -> Dict[str, Any]
    def generate_calibration_report(self) -> str
```

### LearningProposalGenerator

```python
class LearningProposalGenerator:
    def generate_proposal(self, learning_type: LearningType, context: Dict) -> Optional[LearningProposal]
    def is_prohibited(self, change_description: str) -> Tuple[bool, Optional[ProhibitedChange]]
    def get_proposals(self, status: Optional[str] = None, ...) -> List[LearningProposal]
    def get_statistics(self) -> Dict[str, Any]
    def generate_report(self) -> str
```

### LearningGates

```python
class LearningGates:
    def register_proposal(self, proposal_id: str) -> LearningLifecycle
    def submit_approval(self, proposal_id: str, approver: str, authority_level: ApprovalAuthority, ...) -> bool
    def submit_test_results(self, proposal_id: str, test_name: str, passed: bool, ...) -> None
    def deploy(self, proposal_id: str, strategy: DeploymentStrategy, ...) -> DeploymentRecord
    def rollback(self, proposal_id: str, reason: str, trigger: str) -> RollbackRecord
    def get_lifecycle(self, proposal_id: str) -> Optional[LearningLifecycle]
    def get_statistics(self) -> Dict[str, Any]
    def generate_report(self) -> str
```

### DriftDetector

```python
class DriftDetector:
    def register_threshold(self, threshold: DriftThreshold) -> None
    def record_metrics(self, metrics: Dict[str, float], ...) -> None
    def check_for_drift(self) -> List[DriftDetection]
    def freeze_learning(self, reason: str, ...) -> None
    def unfreeze_learning(self, reason: str) -> None
    def is_frozen(self) -> bool
    def get_detections(self, signal_type: Optional[DriftSignal] = None, ...) -> List[DriftDetection]
    def get_statistics(self) -> Dict[str, Any]
    def generate_report(self) -> str
```

### AuditLogger

```python
class AuditLogger:
    def log(self, level: LogLevel, category: EventCategory, event_type: str, ...) -> AuditLogEntry
    def log_critique(self, output_id: str, critique_result: Dict, ...) -> AuditLogEntry
    def log_error_classification(self, output_id: str, error_data: Dict, ...) -> AuditLogEntry
    def log_confidence_calibration(self, output_id: str, calibration_data: Dict, ...) -> AuditLogEntry
    def log_learning_proposal(self, proposal_id: str, proposal_data: Dict, ...) -> AuditLogEntry
    def log_approval(self, proposal_id: str, approval_data: Dict, ...) -> AuditLogEntry
    def log_deployment(self, proposal_id: str, deployment_data: Dict, ...) -> AuditLogEntry
    def log_rollback(self, proposal_id: str, rollback_data: Dict, ...) -> AuditLogEntry
    def log_drift_detection(self, drift_data: Dict, ...) -> AuditLogEntry
    def query(self, category: Optional[EventCategory] = None, ...) -> List[AuditLogEntry]
    def get_statistics(self) -> Dict[str, Any]
    def generate_report(self) -> str
```

---

## Extension Points

### Custom Critique Axes

```python
from self_critique_learning import EvaluationAxisSpec, EvaluationAxis, ScoreType

def evaluate_creativity(output: Any, context: Dict) -> float:
    # Your custom evaluation logic
    return 0.8

custom_axis = EvaluationAxisSpec(
    axis=EvaluationAxis.USEFULNESS,  # Or create custom enum
    description="Creativity assessment",
    score_type=ScoreType.QUANTITATIVE,
    min_score=0.0,
    max_score=1.0,
    weight=0.2,
    pass_threshold=0.5,
)

engine.register_axis(custom_axis)
```

### Custom Error Patterns

```python
def detect_custom_error(output: Any, context: Dict) -> bool:
    # Your custom detection logic
    return "error_condition" in str(output)

custom_pattern = ErrorPattern(
    error_type=ErrorType.FACTUAL_ERROR,
    pattern_name="custom_error",
    detection_method="Custom detection logic",
    detector=detect_custom_error,
    severity_evaluator=lambda o, c: Severity.MEDIUM,
    immediate_response=ImmediateResponse.FLAG_OUTPUT,
    requires_escalation=False,
)

classifier.register_pattern(custom_pattern)
```

### Custom Calibration Rules

```python
def custom_trigger(context: Dict) -> bool:
    # Your custom trigger logic
    return context.get("custom_signal", 0) > 0.8

def custom_adjustment(confidence: float, context: Dict) -> float:
    # Your custom adjustment logic
    return 0.05

custom_rule = CalibrationRule(
    rule_id="custom_rule",
    name="Custom Calibration Rule",
    description="Apply custom adjustment",
    trigger=custom_trigger,
    adjustment_calculator=custom_adjustment,
    min_adjustment=0.0,
    max_adjustment=0.1,
    priority=5,
)

calibrator.register_rule(custom_rule)
```

### Custom Learning Types

Extend `LearningType` enum and implement custom proposal generators:

```python
# Add to learning_proposals.py
class LearningType(Enum):
    # ... existing types ...
    CUSTOM_TYPE = "custom_type"

def _generate_custom_proposal(self, context: Dict) -> Optional[LearningProposal]:
    # Your custom proposal logic
    pass

generator._generators[LearningType.CUSTOM_TYPE] = generator._generate_custom_proposal
```

---

## Non-Goals

SCLL explicitly does **NOT** aim to:

1. **Replace human judgment** - High-risk decisions require human approval
2. **Enable unrestricted self-modification** - Changes are gated and controlled
3. **Optimize for speed over safety** - Conservative defaults prioritize safety
4. **Automatically fix all errors** - Some errors require human intervention
5. **Guarantee perfect performance** - Monitors and mitigates, doesn't eliminate risk

---

## License

MIT License - See LICENSE file

---

## Contributing

Contributions welcome! Focus areas:
- Additional error detection patterns
- New evaluation axes
- Custom calibration rules
- Drift detection algorithms
- Integration examples

---

## Support

For issues, questions, or contributions:
- File issues in the project repository
- Review documentation carefully
- Check troubleshooting guide
- Examine example code

---

## Version History

**v1.0.0** (Current)
- Initial release
- 7 core modules
- Production-ready
- Complete documentation

---

## Acknowledgments

Built on principles of:
- Safe AI systems
- Human-in-the-loop learning
- Controlled self-improvement
- Observable and auditable operations

---

**Ready to deploy safe, self-improving agents. 🚀**
