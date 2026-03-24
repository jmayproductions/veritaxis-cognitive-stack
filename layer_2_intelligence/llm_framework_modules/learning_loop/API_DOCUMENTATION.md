# Learning Loop Framework - API Documentation

Complete API reference for all modules and classes.

## Table of Contents

- [FeedbackCollector](#feedbackcollector)
- [ConfidenceEvaluator](#confidenceevaluator)
- [ErrorDetector](#errordetector)
- [RuleUpdater](#ruleupdater)
- [LearningLoop](#learningloop)
- [Integrations](#integrations)

---

## FeedbackCollector

Collects and manages user feedback.

### Classes

#### Feedback
```python
@dataclass
class Feedback:
    output_id: str
    feedback_type: FeedbackType
    rating: int  # 0-5
    comment: Optional[str]
    timestamp: str
    user_id: Optional[str]
    context: Dict[str, Any]
```

#### FeedbackType
```python
class FeedbackType(Enum):
    USEFUL = "useful"
    NOT_USEFUL = "not_useful"
    PARTIALLY_USEFUL = "partially_useful"
    EXCELLENT = "excellent"
    POOR = "poor"
    INCORRECT = "incorrect"
    CORRECT = "correct"
    HELPFUL = "helpful"
    NOT_HELPFUL = "not_helpful"
```

#### FeedbackMetrics
```python
@dataclass
class FeedbackMetrics:
    total_feedback: int
    average_rating: float
    useful_count: int
    not_useful_count: int
    excellent_count: int
    poor_count: int
    satisfaction_rate: float
```

### FeedbackCollector Methods

#### `__init__(storage_path: Optional[str] = None)`
Initialize feedback collector.

#### `add_feedback(output_id: str, feedback_type: FeedbackType, rating: int, comment: Optional[str] = None, user_id: Optional[str] = None, context: Optional[Dict] = None) -> Feedback`
Add new feedback.

**Parameters:**
- `output_id`: ID of the output being rated
- `feedback_type`: Type of feedback
- `rating`: Rating 0-5
- `comment`: Optional comment
- `user_id`: Optional user ID
- `context`: Optional context data

**Returns:** Created Feedback object

#### `get_metrics() -> FeedbackMetrics`
Get aggregated feedback metrics.

#### `get_feedback_trends(days: int = 7) -> List[Dict]`
Get feedback trends over time.

**Parameters:**
- `days`: Number of days to analyze

**Returns:** List of daily metrics

#### `get_low_rated_outputs(threshold: int = 2) -> List[str]`
Get IDs of outputs with low ratings.

**Parameters:**
- `threshold`: Maximum rating to include

**Returns:** List of output IDs

#### `save(filepath: Optional[str] = None) -> None`
Save feedback to JSON file.

#### `load(filepath: Optional[str] = None) -> None`
Load feedback from JSON file.

---

## ConfidenceEvaluator

Evaluates confidence and tracks calibration.

### Classes

#### ConfidenceScore
```python
@dataclass
class ConfidenceScore:
    output_id: str
    score: float  # 0-1
    level: ConfidenceLevel
    reasoning: Optional[str]
    timestamp: str
    metadata: Dict[str, Any]
```

#### ConfidenceLevel
```python
class ConfidenceLevel(Enum):
    VERY_HIGH = "very_high"  # 90-100%
    HIGH = "high"            # 75-90%
    MEDIUM = "medium"        # 50-75%
    LOW = "low"              # 25-50%
    VERY_LOW = "very_low"    # 0-25%
    UNKNOWN = "unknown"
```

#### CalibrationMetrics
```python
@dataclass
class CalibrationMetrics:
    expected_accuracy: float
    actual_accuracy: float
    calibration_error: float
    overconfidence: float
    underconfidence: float
    brier_score: float
```

### ConfidenceEvaluator Methods

#### `__init__(storage_path: Optional[str] = None)`
Initialize confidence evaluator.

#### `evaluate(output_id: str, score: float, reasoning: Optional[str] = None, metadata: Optional[Dict] = None) -> ConfidenceScore`
Evaluate confidence for an output.

**Parameters:**
- `output_id`: Output ID
- `score`: Confidence score 0-1
- `reasoning`: Optional reasoning
- `metadata`: Optional metadata

**Returns:** ConfidenceScore object

#### `record_outcome(output_id: str, was_correct: bool) -> None`
Record actual outcome for calibration.

**Parameters:**
- `output_id`: Output ID
- `was_correct`: Whether output was correct

#### `get_calibration_metrics() -> Optional[CalibrationMetrics]`
Get calibration metrics.

**Returns:** CalibrationMetrics or None if insufficient data

#### `get_overconfident_predictions(min_confidence: float = 0.8) -> List[str]`
Get IDs of overconfident predictions.

**Parameters:**
- `min_confidence`: Minimum confidence to check

**Returns:** List of output IDs

#### `get_underconfident_predictions(max_confidence: float = 0.5) -> List[str]`
Get IDs of underconfident predictions.

**Parameters:**
- `max_confidence`: Maximum confidence to check

**Returns:** List of output IDs

---

## ErrorDetector

Detects and classifies errors.

### Classes

#### Error
```python
@dataclass
class Error:
    output_id: str
    error_type: ErrorType
    description: str
    severity: int  # 1-5
    detected_by: str
    timestamp: str
    context: Dict[str, Any]
    suggested_fix: Optional[str]
```

#### ErrorType
```python
class ErrorType(Enum):
    HALLUCINATION = "hallucination"
    FACTUAL_ERROR = "factual_error"
    LOGIC_ERROR = "logic_error"
    FORMAT_ERROR = "format_error"
    INCOMPLETE = "incomplete"
    IRRELEVANT = "irrelevant"
    UNSAFE = "unsafe"
    BIAS = "bias"
    REPETITION = "repetition"
    INCONSISTENCY = "inconsistency"
    TIMEOUT = "timeout"
    CRASH = "crash"
    UNKNOWN = "unknown"
```

#### ErrorPattern
```python
@dataclass
class ErrorPattern:
    pattern_name: str
    error_type: ErrorType
    frequency: int
    examples: List[str]
    description: str
    root_cause: Optional[str]
    mitigation: Optional[str]
```

### ErrorDetector Methods

#### `__init__(storage_path: Optional[str] = None)`
Initialize error detector.

#### `detect(output_id: str, output: str, expected: Optional[str] = None, context: Optional[Dict] = None) -> List[Error]`
Detect errors in output.

**Parameters:**
- `output_id`: Output ID
- `output`: Output text
- `expected`: Expected output (if known)
- `context`: Optional context

**Returns:** List of detected errors

#### `add_error(output_id: str, error_type: ErrorType, description: str, severity: int, detected_by: str = "system", context: Optional[Dict] = None, suggested_fix: Optional[str] = None) -> Error`
Manually add an error.

#### `check_hallucination(text: str) -> bool`
Check if text contains hallucination indicators.

**Parameters:**
- `text`: Text to check

**Returns:** True if hallucination detected

#### `check_format(text: str, expected_format: str) -> bool`
Check if text matches expected format.

**Parameters:**
- `text`: Text to check
- `expected_format`: Expected format (json, xml, etc)

**Returns:** True if format is valid

#### `get_error_patterns(min_frequency: int = 3) -> List[ErrorPattern]`
Get recurring error patterns.

**Parameters:**
- `min_frequency`: Minimum occurrences

**Returns:** List of error patterns

#### `get_common_errors(top_n: int = 10) -> List[Tuple[ErrorType, int]]`
Get most common error types.

**Parameters:**
- `top_n`: Number of top errors

**Returns:** List of (error_type, count) tuples

#### `get_critical_errors() -> List[Error]`
Get critical errors (severity 4-5).

**Returns:** List of critical errors

#### `get_error_rate() -> float`
Get overall error rate.

**Returns:** Error rate as decimal

---

## RuleUpdater

Manages and updates rules.

### Classes

#### Rule
```python
@dataclass
class Rule:
    rule_id: str
    name: str
    description: str
    rule_text: str
    condition: Optional[Callable]
    action: Optional[Callable]
    status: RuleStatus
    priority: int
    tags: List[str]
    versions: List[RuleVersion]
    performance: RulePerformance
    created_at: str
    updated_at: str
```

#### RuleStatus
```python
class RuleStatus(Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    TESTING = "testing"
    DEPRECATED = "deprecated"
    PROPOSED = "proposed"
```

#### RuleVersion
```python
@dataclass
class RuleVersion:
    version: int
    rule_text: str
    created_at: str
    reason: Optional[str]
    performance: Dict[str, float]
```

#### RulePerformance
```python
@dataclass
class RulePerformance:
    times_applied: int
    success_count: int
    failure_count: int
    success_rate: float
    average_confidence: float
    last_updated: str
```

### RuleUpdater Methods

#### `__init__(storage_path: Optional[str] = None)`
Initialize rule updater.

#### `add_rule(rule_id: str, name: str, description: str, rule_text: str, condition: Optional[Callable] = None, action: Optional[Callable] = None, priority: int = 5, tags: Optional[List[str]] = None) -> Rule`
Add a new rule.

#### `update_rule(rule_id: str, new_rule_text: str, reason: str, new_priority: Optional[int] = None) -> Rule`
Update existing rule.

#### `record_application(rule_id: str, success: bool, confidence: Optional[float] = None) -> None`
Record rule application outcome.

#### `get_underperforming_rules(threshold: float = 0.6) -> List[Rule]`
Get rules with low success rates.

**Parameters:**
- `threshold`: Success rate threshold

**Returns:** List of underperforming rules

#### `get_top_rules(top_n: int = 10) -> List[Rule]`
Get best performing rules.

**Parameters:**
- `top_n`: Number of top rules

**Returns:** List of top rules

#### `deactivate_rule(rule_id: str, reason: str) -> None`
Deactivate a rule.

#### `activate_rule(rule_id: str) -> None`
Activate a rule.

#### `get_rules_by_tag(tag: str) -> List[Rule]`
Get rules with specific tag.

---

## LearningLoop

Orchestrates the complete learning cycle.

### Classes

#### LearningCycle
```python
@dataclass
class LearningCycle:
    cycle_id: str
    start_time: str
    end_time: Optional[str]
    feedbacks_processed: int
    errors_detected: int
    rules_updated: int
    improvement_metrics: Dict[str, float]
```

#### LearningMetrics
```python
@dataclass
class LearningMetrics:
    cycles_completed: int
    total_feedbacks: int
    total_errors: int
    total_rules_updated: int
    average_satisfaction: float
    error_reduction_rate: float
    confidence_improvement: float
    last_updated: str
```

#### ImprovementReport
```python
@dataclass
class ImprovementReport:
    report_id: str
    period_start: str
    period_end: str
    metrics: LearningMetrics
    top_improvements: List[str]
    remaining_issues: List[str]
    recommendations: List[str]
```

### LearningLoop Methods

#### `__init__(feedback_collector: Optional[FeedbackCollector] = None, confidence_evaluator: Optional[ConfidenceEvaluator] = None, error_detector: Optional[ErrorDetector] = None, rule_updater: Optional[RuleUpdater] = None, auto_update_threshold: float = 0.6, storage_path: Optional[str] = None)`
Initialize learning loop.

#### `add_feedback(output_id: str, feedback_type: FeedbackType, rating: int, comment: Optional[str] = None, user_id: Optional[str] = None) -> Feedback`
Add feedback through loop.

#### `evaluate_confidence(output_id: str, score: float, reasoning: Optional[str] = None) -> ConfidenceScore`
Evaluate confidence through loop.

#### `detect_errors(output_id: str, output: str, expected: Optional[str] = None, context: Optional[Dict] = None) -> List[Error]`
Detect errors through loop.

#### `run_cycle(since: Optional[str] = None, auto_update: bool = True) -> LearningCycle`
Run complete learning cycle.

**Parameters:**
- `since`: Process data since timestamp
- `auto_update`: Auto-update underperforming rules

**Returns:** LearningCycle object

#### `generate_report(period_days: int = 7) -> ImprovementReport`
Generate improvement report.

**Parameters:**
- `period_days`: Report period in days

**Returns:** ImprovementReport object

#### `save(filepath: Optional[str] = None) -> None`
Save learning loop data.

#### `load(filepath: Optional[str] = None) -> None`
Load learning loop data.

---

## Integrations

### LLMIntegration

Integration adapter for LLM agents.

#### `__init__(learning_loop: LearningLoop)`
Initialize LLM integration.

#### `process_response(response_id: str, response: str, prompt: str, confidence: float, model_name: Optional[str] = None, metadata: Optional[Dict] = None) -> None`
Process LLM response.

#### `add_user_feedback(response_id: str, was_helpful: bool, rating: int, comment: Optional[str] = None, user_id: Optional[str] = None) -> None`
Add user feedback for response.

#### `check_for_hallucination(response: str, known_facts: Optional[List[str]] = None) -> bool`
Check for hallucination.

#### `report_hallucination(response_id: str, description: str, severity: int = 4) -> None`
Report hallucination.

#### `report_factual_error(response_id: str, description: str, correct_info: Optional[str] = None) -> None`
Report factual error.

#### `learn(auto_update: bool = True) -> Dict[str, Any]`
Run learning cycle and return insights.

#### `get_response_quality_score(response_id: str) -> float`
Get quality score for response (0-1).

### RecommenderIntegration

Integration adapter for recommendation systems.

#### `__init__(learning_loop: LearningLoop)`
Initialize recommender integration.

#### `make_recommendation(recommendation_id: str, item_id: str, user_id: str, score: float, reasoning: Optional[str] = None, context: Optional[Dict] = None) -> None`
Record recommendation.

#### `record_click(recommendation_id: str) -> None`
Record user click.

#### `record_conversion(recommendation_id: str, value: Optional[float] = None) -> None`
Record conversion (purchase, signup, etc).

#### `record_ignore(recommendation_id: str) -> None`
Record user ignore.

#### `get_click_through_rate(user_id: Optional[str] = None) -> float`
Get CTR percentage.

#### `get_conversion_rate(user_id: Optional[str] = None) -> float`
Get conversion rate percentage.

#### `get_total_revenue(user_id: Optional[str] = None) -> float`
Get total revenue from conversions.

#### `learn(auto_update: bool = True) -> Dict[str, Any]`
Run learning cycle and return insights.

#### `get_best_performing_items(top_n: int = 10) -> List[Dict]`
Get best performing items.

### ContentIntegration

Integration adapter for content generation.

#### `__init__(learning_loop: LearningLoop)`
Initialize content integration.

#### `generate_content(content_id: str, content: str, content_type: str, confidence: float, metadata: Optional[Dict] = None) -> None`
Record generated content.

#### `record_engagement(content_id: str, engagement_type: str, value: float = 1.0) -> None`
Record user engagement.

**Engagement types:** view, click, share, comment, like, conversion

#### `add_quality_feedback(content_id: str, is_high_quality: bool, rating: int, feedback_text: Optional[str] = None) -> None`
Add quality feedback.

#### `report_quality_issue(content_id: str, issue_type: str, description: str, severity: int = 3) -> None`
Report quality issue.

**Issue types:** grammar, tone, accuracy, incomplete, repetition, inappropriate

#### `get_engagement_rate(content_type: Optional[str] = None) -> float`
Get engagement rate percentage.

#### `get_average_engagement_value(content_type: Optional[str] = None) -> float`
Get average engagement value.

#### `get_top_content(top_n: int = 10) -> List[Dict]`
Get top performing content.

#### `learn(auto_update: bool = True) -> Dict[str, Any]`
Run learning cycle and return insights.

#### `analyze_content_performance_by_type() -> Dict[str, Dict]`
Analyze performance by content type.

---

## Type Hints

All functions have full type hints. Import types:

```python
from typing import Dict, List, Optional, Any, Callable, Tuple
from dataclasses import dataclass
from enum import Enum
```

## Error Handling

All methods handle errors gracefully:
- Invalid inputs log warnings and return defaults
- Missing data returns None or empty collections
- Storage errors are logged but don't crash

## Thread Safety

The framework is NOT thread-safe by default. For concurrent use:
- Use separate instances per thread, OR
- Add locking around shared state

## Performance

- Memory: ~O(n) for n feedback items
- Feedback add: O(1)
- Metrics calculation: O(n)
- Error detection: O(m) for m error checks
- Learning cycle: O(n + m + r) for n feedbacks, m errors, r rules

---

**Version**: 1.0.0  
**Last Updated**: 2024
