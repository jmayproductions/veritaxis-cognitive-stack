# FFAP Section 2: Detection Layer

**Multi-Signal Failure Detection with Confidence Scoring**

## Philosophy

"Detection is not logging. Detection is decision-grade signal extraction."

Traditional monitoring focuses on static thresholds. FFAP Section 2 implements:
- **Rate-of-change detection** (catches gradual degradation)
- **Multi-signal aggregation** (increases confidence through agreement)
- **Semantic detection** (AI/LLM specific failures)
- **Behavioral pattern recognition** (runaway recursion, cascades)
- **Silence detection** (the most missed signal)

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                   Detection Orchestrator                     │
└─────────────────────────────────────────────────────────────┘
                            │
         ┌──────────────────┼──────────────────┐
         │                  │                  │
    ┌────▼────┐      ┌──────▼──────┐    ┌─────▼──────┐
    │ Metrics │      │  Semantic   │    │ Behavioral │
    │Detector │      │  Detector   │    │  Detector  │
    └────┬────┘      └──────┬──────┘    └─────┬──────┘
         │                  │                  │
         └──────────────────┼──────────────────┘
                            │
                   ┌────────▼─────────┐
                   │ Multi-Signal     │
                   │ Aggregation      │
                   │ (Confidence)     │
                   └────────┬─────────┘
                            │
                   ┌────────▼─────────┐
                   │ DetectionEvent   │
                   │ (Structured)     │
                   └──────────────────┘
```

## Detection Signals

### 1. Metrics Detection
**Purpose**: Catch resource exhaustion and performance collapse

**Key Feature**: Rate-of-change detection
```python
from ffap import MetricsDetector

detector = MetricsDetector()

# Simulated memory leak
for memory_mb in [1000, 1200, 1450, 1750, 2100]:
    event = detector.detect("memory_mb", memory_mb, "api_server")
    if event:
        print(f"Slope detected: {event.context['slope']}")
        # Triggered BEFORE hitting threshold!
```

**Why It Matters**: Static thresholds miss gradual degradation. Slope detection catches memory leaks, slow disk fills, and cascading latency while recovery is still cheap.

### 2. Semantic Detection
**Purpose**: Detect AI/LLM failures (hallucination, confidence decay)

**Key Feature**: Confidence decay prediction
```python
from ffap import SemanticDetector

detector = SemanticDetector()

# AI agent showing declining confidence
confidences = [0.90, 0.85, 0.78, 0.70, 0.62]
for conf in confidences:
    event = detector.detect_low_confidence(
        "chatbot", "response", conf, {"model": "gpt-4"}
    )
    if event and event.failure_type == "confidence_decay":
        # Triggered BEFORE hallucination!
        print("Early warning: Agent is degrading")
```

**Why It Matters**: Catches model degradation before it produces hallucinated outputs. This is the first framework to treat AI agent failures as first-class citizens.

### 3. Behavioral Detection
**Purpose**: Detect runaway agents and system pattern changes

**Key Feature**: Recursion guard
```python
from ffap import BehavioralDetector

detector = BehavioralDetector()

call_stack = ["process_request"] * 5
event = detector.detect_recursion("agent", "process_request", call_stack)
# Triggered: runaway_recursion detected!
```

**Why It Matters**: Stops infinite loops before stack overflow. Critical for AI agents that can enter self-perpetuating loops.

### 4. Silence Detection
**Purpose**: Detect the most missed signal: absence of signal

**Key Feature**: Expected heartbeat tracking
```python
from ffap import SilenceDetector

detector = SilenceDetector()
detector.record_signal("worker", "heartbeat")

# Time passes...
event = detector.detect_silence("worker")
# Detects: Component has gone silent
```

**Why It Matters**: "The system is fine because I don't see errors" is wrong. No errors often means monitoring stopped working.

## Multi-Signal Aggregation

Multiple weak signals become one strong signal through confidence scoring:

```python
from ffap import DetectionOrchestrator

orchestrator = DetectionOrchestrator()

# Add detections from various sources
orchestrator.add_detection(semantic_event)
orchestrator.add_detection(metrics_event)
orchestrator.add_detection(behavioral_event)

# Aggregate with confidence scoring
final_detection = orchestrator.flush_detections("component")

print(f"Confidence: {final_detection.confidence:.2%}")
print(f"Signal Count: {final_detection.signal_count}")
print(f"Agreement: {final_detection.signal_agreement:.2%}")
```

**Confidence Formula**:
```
confidence = (signal_count_factor * 0.3) +
             (signal_agreement_factor * 0.4) +
             (historical_match_factor * 0.3)
```

Where:
- **signal_count_factor**: More signals = higher confidence (capped at 3)
- **signal_agreement_factor**: Signals agreeing on failure_class increases confidence
- **historical_match_factor**: Similar past failures increase confidence

## Configuration

All detection rules are defined in YAML (machine-readable source of truth):

- **detection_signals.yaml**: Metrics, logs, heartbeats, silence config
- **semantic_detection.yaml**: AI/LLM specific detection rules
- **behavioral_detection.yaml**: Pattern recognition rules
- **detection_event.schema.yaml**: Standardized output format

Example metric configuration:
```yaml
memory_mb:
  name: "Memory usage"
  unit: "megabytes"
  static_threshold:
    max: 4096
  rate_of_change:
    enabled: true
    slope_multiplier: 2.5  # Trigger if slope > 2.5x normal
    window_sec: 60
  severity_mapping:
    threshold_breach: "critical"
    slope_critical: "high"
```

## Integration with Section 1 (Taxonomy)

Detection events feed directly into the taxonomy classifier:

```python
# 1. Detect
detection = orchestrator.flush_detections("component")

# 2. Classify
taxonomy_entry = classifier.classify_by_name(
    detection.failure_class,
    detection.failure_type
)

# 3. Route
routing_decision = router.route(taxonomy_entry)

# 4. Escalate
escalation_mgr.escalate(payload)
```

## Files

### Python Modules
- **ffap/detection.py**: Core detector classes (Metrics, Semantic, Behavioral, Silence)
- **ffap/multi_signal.py**: Multi-signal aggregation and orchestration

### YAML Schemas
- **detection_signals.yaml**: Metrics and traditional signals
- **semantic_detection.yaml**: AI/LLM detection rules
- **behavioral_detection.yaml**: Pattern recognition rules
- **detection_event.schema.yaml**: Event output format

### Examples
- **examples/detection_demo.py**: All detectors in action
- **examples/test_detection.py**: Comprehensive test suite (19 tests)
- **examples/full_integration.py**: End-to-end pipeline (Section 0 + 1 + 2)

## Running Examples

```powershell
# Run detection demo
python examples/detection_demo.py

# Run tests
pytest examples/test_detection.py -v

# Run full integration
python examples/full_integration.py
```

## Key Insights

### 1. Rate-of-Change > Static Thresholds
```
Static threshold: Triggers at 4GB memory
Rate-of-change: Triggers at 2GB when slope indicates approaching 4GB
Result: 50% more time to respond
```

### 2. Confidence Decay Predicts Hallucination
```
Confidence decay: Detects at 0.70 (5 samples showing decline)
Low confidence: Detects at 0.65
Result: Early warning before quality degrades
```

### 3. Recursion Guards Prevent Stack Overflow
```
Stack overflow: Happens at depth ~1000
Recursion guard: Triggers at depth 4
Result: Catch infinite loops before crash
```

### 4. Silence is a Signal
```
Traditional: "No errors = system healthy"
FFAP: "No signals = monitoring failed"
Result: Detect dead monitoring systems
```

### 5. Multi-Signal Aggregation
```
1 signal: confidence = 0.50 (uncertain)
3 signals agreeing: confidence = 0.85 (high confidence)
Result: Reduce false positives, increase response priority
```

## Production Deployment

1. **Start with metrics detection** (lowest friction)
2. **Add silence detection** (catches dead monitoring)
3. **Enable semantic detection** (for AI/LLM systems)
4. **Enable behavioral detection** (for complex systems)
5. **Tune confidence thresholds** based on false positive rate

## Performance

- **Metrics detection**: < 1ms per check
- **Semantic detection**: < 5ms per check
- **Behavioral detection**: < 2ms per check
- **Aggregation**: < 10ms for 10 signals

## Next Steps

Section 3 would cover:
- **Recovery Strategies**: Automated remediation
- **Circuit Breakers**: Prevent cascade failures
- **Degradation Modes**: Graceful service reduction
- **Rollback Automation**: Safe state reversion

## Philosophy Recap

> "By the time users report a failure, you've already lost."

FFAP Section 2 implements:
- ✅ Multi-signal detection
- ✅ Confidence scoring through agreement
- ✅ Rate-of-change for gradual failures
- ✅ AI/LLM specific detection
- ✅ Behavioral pattern recognition
- ✅ Silence detection
- ✅ Machine-readable configuration

**Result**: Detect failures before users notice. React while recovery is cheap.
