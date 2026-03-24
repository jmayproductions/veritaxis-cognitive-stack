# System Telemetry Standard (STS-001)
# Python Implementation v1.0.0

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)

**Universal telemetry schema for distributed systems, APIs, LLM agents, and AI workflows.**

## 🎯 Overview

STS-001 is a comprehensive telemetry standard designed for modern AI-native systems. It provides:

- **Backend-Agnostic**: Works with Python, JavaScript, Go, Rust, and any JSON-compatible system
- **AI-Native**: Built-in support for LLM agents, model invocations, and AI decision tracking
- **Workflow-Aware**: Tracks multi-step processes with step-by-step decision paths
- **Explainability First**: Human-readable reasoning at every decision point
- **Reliability Quantification**: Confidence scoring and uncertainty tracking throughout

## 📦 Installation

```bash
pip install sts001
```

Or install from source:

```bash
git clone https://github.com/your-org/sts001-python
cd sts001-python
pip install -e .
```

## 🚀 Quick Start

### Basic Event Emission

```python
from sts001 import (
    EventBuilder,
    EventType,
    Latency,
    UserImpact,
    ImpactSeverity,
    QuickPath,
    create_console_emitter,
)

# Create emitter
emitter = create_console_emitter()

# Build decision path
path = QuickPath.simple_classification(
    input_data="user query",
    classification="data_retrieval",
    confidence=0.92
)

# Build and emit event
event = EventBuilder(EventType.API_REQUEST) \
    .with_confidence(0.92) \
    .with_decision_path(path.to_dict()) \
    .with_latency(Latency(total_ms=125.5)) \
    .with_user_impact(UserImpact(severity=ImpactSeverity.NONE, affected_users=0)) \
    .build()

emitter.emit(event)
```

### Using Decorators

```python
from sts001 import telemetry, EventType, create_console_emitter

emitter = create_console_emitter()

@telemetry(emitter, EventType.INFERENCE_GENERATION)
def generate_response(prompt: str) -> str:
    # Your LLM call here
    return f"Response to: {prompt}"

result = generate_response("Hello, world!")
# Telemetry automatically emitted!
```

### Context Manager for Complex Workflows

```python
from sts001 import TelemetryContext, EventType, StepType, create_console_emitter

emitter = create_console_emitter()

with TelemetryContext(emitter, EventType.WORKFLOW_START) as ctx:
    ctx.add_step("Validating input", StepType.INPUT_ANALYSIS, confidence=0.95)
    
    # Do some work
    data = process_data()
    
    ctx.add_step("Processing complete", StepType.OUTPUT_GENERATION, confidence=0.92)
    ctx.set_confidence(0.92)

# Event automatically emitted at context exit
```

## 📚 Core Concepts

### Event Types (50+ Built-in)

Events are categorized into 9 primary groups:

- **decision.***: Autonomous decision making (classification, routing, approval, etc.)
- **inference.***: AI/ML model invocations (generation, prediction, classification)
- **validation.***: Input/output validation (schema, business rules, security)
- **fallback.***: Graceful degradation (service, algorithm, data source)
- **failure.***: System failures (timeout, resource, dependency)
- **override.***: Human interventions (admin, emergency, policy)
- **api.***: External interfaces (request, response, webhook)
- **workflow.***: Process orchestration (start, step, branch, complete)
- **data.***: Data processing (ingestion, transformation, storage)

### Decision Paths

Every event includes a decision path that explains **how** the system arrived at its result:

```python
from sts001 import DecisionPathBuilder, ExecutionMode, StepType

builder = DecisionPathBuilder(ExecutionMode.PROBABILISTIC)

builder.add_step(
    step_type=StepType.INPUT_ANALYSIS,
    reasoning="Validated user query and extracted intent",
    confidence_after=0.85,
)

builder.add_step(
    step_type=StepType.CLASSIFICATION,
    reasoning="Classified query type as 'data_retrieval'",
    confidence_after=0.92,
)

path = builder.build()
```

### Confidence & Uncertainty

Track confidence levels and uncertainty throughout processing:

```python
from sts001 import ConfidenceFactor, ConfidenceFactorType, Uncertainty, UncertaintyType

# Confidence factors
factors = [
    ConfidenceFactor(
        factor_type=ConfidenceFactorType.INPUT_QUALITY,
        contribution=0.8,
        explanation="Well-formed query"
    ),
    ConfidenceFactor(
        factor_type=ConfidenceFactorType.MODEL_CERTAINTY,
        contribution=0.9,
        explanation="High model confidence"
    ),
]

# Uncertainty tracking
uncertainty = Uncertainty(
    uncertainty_type=UncertaintyType.EPISTEMIC,
    magnitude=0.15,
    alternatives_considered=3,
)
```

## 🔧 Advanced Features

### Multiple Backends

Emit events to multiple destinations simultaneously:

```python
from sts001 import create_multi_emitter, ConsoleBackend, FileBackend, HTTPBackend

emitter = create_multi_emitter(
    ConsoleBackend(pretty=True),
    FileBackend("telemetry.log"),
    HTTPBackend("https://api.example.com/telemetry"),
)

emitter.emit(event)
```

### Batch Collection

Collect events and emit in batches for efficiency:

```python
from sts001 import BatchCollector, create_file_emitter

emitter = create_file_emitter("batch-telemetry.log")

with BatchCollector(emitter, batch_size=100) as collector:
    for item in process_items():
        event = build_event(item)
        collector.collect(event)  # Auto-flushes at batch_size

# Final flush happens automatically
```

### Async Emission

Non-blocking event emission for high-throughput scenarios:

```python
from sts001 import AsyncEventEmitter, ConsoleBackend
import asyncio

async def main():
    emitter = AsyncEventEmitter(backends=[ConsoleBackend()])
    
    await emitter.emit(event1)
    await emitter.emit(event2)

asyncio.run(main())
```

### Custom Backends

Implement your own backend:

```python
from sts001 import EventBackend

class MyCustomBackend:
    def emit(self, event: dict) -> None:
        # Send to your custom destination
        send_to_database(event)
    
    def emit_batch(self, events: list) -> None:
        # Batch send
        send_batch_to_database(events)

emitter = EventEmitter(backends=[MyCustomBackend()])
```

## 📖 Complete Examples

### LLM Inference Tracking

```python
from sts001 import (
    EventBuilder,
    EventType,
    Latency,
    UserImpact,
    ImpactSeverity,
    DecisionPathBuilder,
    ExecutionMode,
    StepType,
    ModelInfo,
    create_console_emitter,
)

emitter = create_console_emitter()

# Build decision path with model info
path_builder = DecisionPathBuilder(ExecutionMode.PROBABILISTIC)

path_builder.add_step(
    step_type=StepType.INPUT_ANALYSIS,
    reasoning="Validated and prepared prompt",
    confidence_after=1.0,
)

path_builder.add_step(
    step_type=StepType.MODEL_INVOCATION,
    reasoning="Invoked GPT-4 for generation",
    confidence_after=0.88,
    model_info=ModelInfo(
        model_id="gpt-4",
        model_type="llm",
        provider="openai",
        tokens_input=150,
        tokens_output=420,
        temperature=0.7,
    ),
)

path = path_builder.build()

# Build event
event = EventBuilder(EventType.INFERENCE_GENERATION) \
    .with_confidence(0.88) \
    .with_decision_path(path.to_dict()) \
    .with_latency(Latency(total_ms=1250.3, processing_ms=1200.0, wait_ms=50.3)) \
    .with_user_impact(UserImpact(severity=ImpactSeverity.NONE, affected_users=0)) \
    .build()

emitter.emit(event)
```

### Fallback Chain Tracking

```python
from sts001 import QuickPath, EventBuilder, EventType, ErrorClass

# Build fallback decision path
path = QuickPath.fallback_chain(
    primary_service="primary-model-api",
    fallback_service="cached-response",
    reason="Primary service timeout after 5000ms",
)

# Emit fallback event
event = EventBuilder(EventType.FALLBACK_SERVICE) \
    .with_confidence(0.70) \
    .with_decision_path(path.to_dict()) \
    .with_latency(Latency(total_ms=5200.0)) \
    .with_error_class(ErrorClass.TRANSIENT) \
    .with_user_impact(UserImpact(severity=ImpactSeverity.LOW, affected_users=1)) \
    .build()

emitter.emit(event)
```

### Workflow Tracking

```python
from sts001 import track_workflow, create_console_emitter

emitter = create_console_emitter()

@track_workflow(emitter, "data_processing_pipeline")
def process_pipeline(data):
    validate(data)
    transform(data)
    store(data)
    return result

# Automatically emits workflow.start and workflow.complete events
result = process_pipeline(my_data)
```

## ✅ Validation

All events are automatically validated against the STS-001 schema:

```python
from sts001 import STSValidator, validate_event_json

# Validate Python dict
validator = STSValidator()
result = validator.validate_event(event_dict)

if result.is_valid:
    print("Event is valid!")
else:
    print(f"Validation errors: {result.error_count}")
    for error in result.errors:
        print(f"  - {error}")

# Validate JSON string
result = validate_event_json(json_string)
```

## 🏗️ Architecture

```
sts001/
├── __init__.py           # Public API
├── event_builder.py      # Core event construction
├── decision_path.py      # Decision path encoding
├── validator.py          # Schema validation
├── emitter.py            # Event emission & backends
└── integrations.py       # Decorators & helpers
```

## 🔑 Required Fields

Every STS-001 event must include:

1. **sts_version**: Schema version (e.g., "1.0.0")
2. **timestamp**: ISO 8601 UTC timestamp
3. **event_id**: Unique event identifier (8-64 chars)
4. **event_type**: Event classification (50+ types)
5. **confidence**: System confidence (0.0-1.0)
6. **decision_path**: Decision chain with reasoning
7. **latency**: Performance metrics (total_ms required)
8. **error_class**: Error classification (11 types)
9. **user_impact**: Impact assessment (severity + affected_users)

## 🎨 Optional Fields

- **context**: Session, user, trace IDs for distributed tracing
- **metadata**: Source system, version, tags, custom fields
- **payload**: Event-specific data (input, output, error_details)

## 📊 Event Categories

### Decision Events
- `decision.classification` - Classification decisions
- `decision.routing` - Request routing
- `decision.approval` - Approval workflows
- `decision.escalation` - Escalation triggers
- `decision.resource_allocation` - Resource allocation

### Inference Events
- `inference.generation` - Text/content generation
- `inference.prediction` - Predictions
- `inference.classification` - AI classification
- `inference.embedding` - Embedding generation
- `inference.reasoning` - AI reasoning

### Validation Events
- `validation.input` - Input validation
- `validation.schema` - Schema validation
- `validation.business_rules` - Business rule checks
- `validation.security` - Security validation
- `validation.data_quality` - Data quality checks

### Fallback Events
- `fallback.service` - Service fallback
- `fallback.algorithm` - Algorithm fallback
- `fallback.data_source` - Data source fallback
- `fallback.cache` - Cache fallback
- `fallback.default` - Default value fallback

### Failure Events
- `failure.timeout` - Timeout failures
- `failure.resource` - Resource exhaustion
- `failure.dependency` - Dependency failures
- `failure.validation` - Validation failures
- `failure.authentication` - Auth failures
- `failure.authorization` - Authz failures

### Override Events
- `override.human` - Human override
- `override.admin` - Admin override
- `override.emergency` - Emergency override
- `override.policy` - Policy override
- `override.escalation` - Escalation override

### API Events
- `api.request` - API requests
- `api.response` - API responses
- `api.webhook` - Webhook events

### Workflow Events
- `workflow.start` - Workflow start
- `workflow.step` - Workflow step
- `workflow.branch` - Branch decision
- `workflow.merge` - Branch merge
- `workflow.complete` - Workflow completion
- `workflow.abort` - Workflow abort

### Data Events
- `data.ingestion` - Data ingestion
- `data.transformation` - Data transformation
- `data.validation` - Data validation
- `data.storage` - Data storage
- `data.retrieval` - Data retrieval

## 🤝 Contributing

Contributions welcome! Please see [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

## 📄 License

MIT License - see [LICENSE](LICENSE) for details.

## 🔗 Related Documentation

- [STS-001 Canonical Schema](STS-001-CANONICAL-SCHEMA.json)
- [Event Taxonomy](EVENT-TAXONOMY.md)
- [Decision Path Encoding](DECISION-PATH-ENCODING.md)
- [Field Requirements](FIELD-REQUIREMENTS.md)
- [Examples](EXAMPLES.md)

## 💬 Support

- **Issues**: [GitHub Issues](https://github.com/your-org/sts001-python/issues)
- **Discussions**: [GitHub Discussions](https://github.com/your-org/sts001-python/discussions)
- **Documentation**: [Full Documentation](https://docs.sts001.org)

## 🎯 Design Principles

1. **Explainability First**: Every decision includes human-readable reasoning
2. **Reliability Quantification**: Confidence scores track system certainty
3. **User Impact Focus**: Track real-world impact on users
4. **Backend Agnostic**: Works with any JSON-compatible system
5. **Privacy Conscious**: Supports redaction and data sanitization

---

**Made with ❤️ for transparent, explainable AI systems**
