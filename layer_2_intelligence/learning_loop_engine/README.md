# Learning Loop Framework 🔄

**Self-Critique & Continuous Improvement System**

A production-ready framework for building systems that learn from feedback, evaluate confidence, detect errors, and continuously improve through rule evolution.

## 🎯 What It Does

The Learning Loop Framework answers four critical questions about any system's outputs:

1. **Was it useful?** → Feedback collection and satisfaction tracking
2. **Was it confident?** → Confidence evaluation and calibration
3. **Was it wrong?** → Error detection and pattern recognition
4. **Should rules update?** → Rule evolution and performance tracking

## ✨ Features

- **Feedback Collection**: Multi-dimensional user feedback with trends
- **Confidence Evaluation**: Self-assessment with calibration tracking
- **Error Detection**: 13 error types with pattern recognition
- **Rule Updates**: Automated rule evolution based on performance
- **Learning Cycles**: Complete feedback loops with improvement reports
- **Integration Adapters**: Ready-made adapters for LLMs, recommenders, content generators
- **Zero Dependencies**: Pure Python stdlib implementation
- **Type Safety**: Full type hints throughout
- **Production Ready**: Comprehensive tests, examples, and documentation

## 🚀 Quick Start

### Basic Usage

```python
from learning_loop import LearningLoop
from learning_loop.feedback_collector import FeedbackType

# Initialize
loop = LearningLoop()

# Process an output
output_id = "output_123"

# 1. Was it useful?
loop.add_feedback(
    output_id=output_id,
    feedback_type=FeedbackType.USEFUL,
    rating=5,
    comment="Very helpful!"
)

# 2. Was it confident?
loop.evaluate_confidence(
    output_id=output_id,
    score=0.9,
    reasoning="High confidence based on training data"
)

# 3. Was it wrong?
errors = loop.detect_errors(
    output_id=output_id,
    output="The actual output text",
    expected="Expected output (if known)"
)

# 4. Run learning cycle
cycle = loop.run_cycle()

print(f"Processed {cycle.feedbacks_processed} feedbacks")
print(f"Detected {cycle.errors_detected} errors")
print(f"Updated {cycle.rules_updated} rules")

# Generate improvement report
report = loop.generate_report(period_days=7)
print("Top Improvements:", report.top_improvements)
print("Remaining Issues:", report.remaining_issues)
print("Recommendations:", report.recommendations)
```

### LLM Agent Integration

```python
from learning_loop import LearningLoop
from learning_loop.integrations import LLMIntegration

loop = LearningLoop()
llm = LLMIntegration(loop)

# Process LLM response
llm.process_response(
    response_id="resp_1",
    response="Python was created by Guido van Rossum in 1991.",
    prompt="Who created Python?",
    confidence=0.95
)

# Add user feedback
llm.add_user_feedback(
    response_id="resp_1",
    was_helpful=True,
    rating=5
)

# Check for issues
if llm.check_for_hallucination(response):
    llm.report_hallucination(response_id, "Detected uncertain language")

# Learn and improve
insights = llm.learn()
```

### Recommender System Integration

```python
from learning_loop import LearningLoop
from learning_loop.integrations import RecommenderIntegration

loop = LearningLoop()
recommender = RecommenderIntegration(loop)

# Make recommendation
recommender.make_recommendation(
    recommendation_id="rec_1",
    item_id="product_123",
    user_id="user_456",
    score=0.85
)

# Track user behavior
recommender.record_click("rec_1")
recommender.record_conversion("rec_1", value=49.99)

# Or: recommender.record_ignore("rec_1")

# Get metrics
print(f"CTR: {recommender.get_click_through_rate():.1f}%")
print(f"Conversion: {recommender.get_conversion_rate():.1f}%")

# Learn and improve
insights = recommender.learn()
```

### Content Generator Integration

```python
from learning_loop import LearningLoop
from learning_loop.integrations import ContentIntegration

loop = LearningLoop()
content = ContentIntegration(loop)

# Generate content
content.generate_content(
    content_id="content_1",
    content="Summer sale starts now!",
    content_type="marketing_email",
    confidence=0.9
)

# Track engagement
content.record_engagement("content_1", "view", value=1.0)
content.record_engagement("content_1", "click", value=2.0)
content.record_engagement("content_1", "conversion", value=5.0)

# Quality feedback
content.add_quality_feedback(
    content_id="content_1",
    is_high_quality=True,
    rating=5
)

# Learn and improve
insights = content.learn()
```

## 📦 Installation

```bash
# Clone or copy the learning_loop directory
cp -r learning_loop /your/project/

# No dependencies needed!
```

## 🏗️ Architecture

```
Learning Loop Cycle:
┌─────────────────────────────────────────────────┐
│                                                 │
│  1. Collect Feedback                            │
│     ↓                                           │
│  2. Evaluate Confidence                         │
│     ↓                                           │
│  3. Detect Errors                               │
│     ↓                                           │
│  4. Update Rules                                │
│     ↓                                           │
│  5. Generate Insights                           │
│     ↓                                           │
│  └──────────→ Continuous Improvement            │
│                                                 │
└─────────────────────────────────────────────────┘
```

## 📚 Core Modules

### FeedbackCollector
Collects and aggregates user feedback:
- 9 feedback types (USEFUL, EXCELLENT, POOR, etc.)
- Rating scale 0-5
- Trend analysis over time
- Satisfaction rate calculation
- Low-rated output identification

### ConfidenceEvaluator
Evaluates and tracks confidence:
- 5 confidence levels (VERY_HIGH to VERY_LOW)
- Calibration metrics (expected vs actual accuracy)
- Overconfidence detection
- Underconfidence detection
- Brier score calculation

### ErrorDetector
Detects and classifies errors:
- 13 error types (hallucination, factual, format, etc.)
- Severity levels 1-5
- Pattern recognition
- Root cause inference
- Suggested fixes

### RuleUpdater
Manages rule evolution:
- Rule versioning
- Performance tracking
- Auto-update underperforming rules
- Rule activation/deactivation
- Success rate monitoring

### LearningLoop
Orchestrates the complete cycle:
- Runs full learning cycles
- Calculates improvement metrics
- Generates reports
- Tracks error reduction
- Monitors satisfaction trends

## 🔌 Integration Adapters

### LLMIntegration
- Response processing with confidence
- Hallucination detection
- Factual error reporting
- Quality scoring
- User feedback collection

### RecommenderIntegration
- Recommendation tracking
- Click-through rate (CTR)
- Conversion rate (CVR)
- Revenue tracking
- Item performance analysis

### ContentIntegration
- Content generation tracking
- Engagement metrics (views, clicks, shares)
- Quality assessment
- Issue reporting (grammar, tone, etc.)
- Performance by content type

## 🧪 Testing

```bash
# Run all tests
python -m pytest test_learning_loop.py -v

# Or with unittest
python test_learning_loop.py
```

Tests cover:
- ✅ Feedback collection and metrics
- ✅ Confidence evaluation and calibration
- ✅ Error detection and patterns
- ✅ Rule updates and versioning
- ✅ Complete learning cycles
- ✅ Report generation

## 📖 Examples

See the `examples/` directory for complete working examples:

1. **example1_llm_agent.py** - LLM agent with learning loop
2. **example2_recommender.py** - Recommendation system
3. **example3_content_generator.py** - Content generation

Run any example:
```bash
python examples/example1_llm_agent.py
```

## 🎓 Key Concepts

### Learning Cycle
A complete iteration through:
1. Analyze feedback
2. Check confidence calibration
3. Detect error patterns
4. Update underperforming rules
5. Calculate improvement metrics

### Calibration
Measuring if confidence matches reality:
- **Well-calibrated**: 90% confidence = 90% accuracy
- **Overconfident**: 90% confidence but only 70% accuracy
- **Underconfident**: 60% confidence but 85% accuracy

### Rule Performance
Tracks how well rules work:
- Times applied
- Success rate
- Average confidence
- Auto-update when below threshold

### Improvement Report
Comprehensive overview showing:
- Top improvements made
- Remaining issues
- Actionable recommendations
- Trend metrics

## 🔧 Configuration

```python
loop = LearningLoop(
    feedback_collector=custom_collector,  # Optional custom collector
    confidence_evaluator=custom_evaluator,  # Optional custom evaluator
    error_detector=custom_detector,  # Optional custom detector
    rule_updater=custom_updater,  # Optional custom updater
    auto_update_threshold=0.6,  # Rules below 60% success get updated
    storage_path="learning_data.json"  # Optional persistence
)
```

## 💾 Persistence

```python
# Save state
loop.save("learning_loop_data.json")
loop.feedback_collector.save("feedback.json")
loop.rule_updater.save("rules.json")

# Load state
loop.load("learning_loop_data.json")
loop.feedback_collector.load("feedback.json")
loop.rule_updater.load("rules.json")
```

## 📊 Metrics

### Feedback Metrics
- Total feedback count
- Average rating
- Satisfaction rate
- Useful vs not useful count

### Calibration Metrics
- Expected accuracy
- Actual accuracy
- Calibration error
- Overconfidence count
- Brier score

### Learning Metrics
- Cycles completed
- Total feedbacks
- Total errors detected
- Rules updated
- Error reduction rate
- Confidence improvement

## 🚀 Production Deployment

### Best Practices

1. **Start Simple**: Begin with basic feedback collection
2. **Add Rules Gradually**: Don't over-engineer initially
3. **Monitor Trends**: Watch for improving/declining metrics
4. **Regular Cycles**: Run learning cycles periodically (daily/weekly)
5. **Review Reports**: Act on recommendations
6. **Tune Thresholds**: Adjust auto-update threshold based on domain

### Performance

- **Memory**: ~1MB per 10K feedback items
- **Speed**: ~100ms per learning cycle (10K items)
- **Storage**: JSON-based, ~10KB per 1K items

### Scaling

For high-volume systems:
- Use database instead of JSON
- Implement async feedback collection
- Batch rule updates
- Cache metrics calculations
- Distribute learning cycles

## 🤝 Integration Patterns

### Pattern 1: Post-Output Learning
```python
# Generate output
output = system.generate()

# Immediate evaluation
loop.evaluate_confidence(output.id, output.confidence)

# Later: user feedback
loop.add_feedback(output.id, FeedbackType.USEFUL, rating=5)

# Periodic: run cycle
loop.run_cycle()
```

### Pattern 2: Continuous Learning
```python
# Run in background thread
def continuous_learning():
    while True:
        time.sleep(3600)  # Every hour
        loop.run_cycle()
        report = loop.generate_report()
        notify_team(report)
```

### Pattern 3: A/B Testing
```python
# Version A rule
rule_a = updater.add_rule("rule_a", ...)

# Version B rule
rule_b = updater.add_rule("rule_b", ...)

# Track performance
updater.record_application("rule_a", success=True)
updater.record_application("rule_b", success=False)

# Best performer wins
top_rules = updater.get_top_rules(top_n=1)
winner = top_rules[0]
```

## 📝 License

See LICENSE file.

## 🙏 Credits

Part of the Stack Template Frameworks collection.

Built with ❤️ for systems that learn and improve.

---

**Version**: 1.0.0  
**Status**: Production Ready  
**Dependencies**: None (stdlib only)  
**Python**: 3.8+
