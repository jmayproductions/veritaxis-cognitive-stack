# DecisionOS Visual Debugger Specification

**Version**: 1.0.0  
**Schema Version**: DEBUGGER_SCHEMA_VERSION = "1.0.0"  
**Status**: Production-Ready  

---

## 1. Overview

The Visual Debugger is a **read-only visualization layer** for the DecisionOS decision engine. It provides insight into decision-making processes **without any ability to control or mutate** the system.

### 1.1 Design Philosophy

> "A debugger that can debug itself, a viewer that views without touching."

The debugger follows these core principles:

| Principle | Description |
|-----------|-------------|
| **READ-ONLY** | No mutation methods exist in the API |
| **DETERMINISTIC** | Same inputs always produce same outputs |
| **TRACEABLE** | Every view links to source audit artifacts |
| **FRONTEND-AGNOSTIC** | Returns structured data, not UI components |

### 1.2 What This Is NOT

- ❌ A control panel
- ❌ An execution engine
- ❌ A mutation interface
- ❌ A "fix it" tool
- ❌ An auto-apply system

---

## 2. Visual Modes

The debugger exposes exactly **7 visual modes**, each mapping directly to audit artifacts:

### 2.1 CONFLICT_GRAPH_VIEW

**Purpose**: Visualize conflict networks and relationships

**Data Model**:
```python
@dataclass(frozen=True)
class ConflictGraphView:
    metadata: VisualizationMetadata
    decision_id: str
    nodes: Tuple[GraphNode, ...]
    edges: Tuple[GraphEdge, ...]
    cycles: Tuple[Tuple[str, ...], ...]
    connected_components: Tuple[Tuple[str, ...], ...]
    total_conflicts: int
    active_conflicts: int
    resolved_conflicts: int
    has_cycles: bool
```

**Render Formats**: JSON, DOT (GraphViz), Mermaid, ASCII, Markdown

### 2.2 DECISION_TIMELINE_VIEW

**Purpose**: Show ordered event progression with state hashes

**Data Model**:
```python
@dataclass(frozen=True)
class DecisionTimelineView:
    metadata: VisualizationMetadata
    decision_id: str
    events: Tuple[TimelineEvent, ...]
    start_time: str
    end_time: str
    total_events: int
    milestones: Tuple[TimelineEvent, ...]
    deadlock_markers: Tuple[str, ...]
    escalation_markers: Tuple[str, ...]
    resolution_markers: Tuple[str, ...]
    state_hashes: Tuple[str, ...]
    is_complete: bool
    final_state_hash: str
```

**Features**:
- Hash-chained event verification
- Milestone detection
- Deadlock/escalation markers

### 2.3 WEIGHT_INSPECTOR

**Purpose**: Break down entity weights into components

**Data Model**:
```python
@dataclass(frozen=True)
class WeightInspectorView:
    metadata: VisualizationMetadata
    decision_id: str
    breakdowns: Tuple[EntityWeightBreakdown, ...]
    total_weight: float
    weight_range: Tuple[float, float]
    normalization_method: str
```

### 2.4 DEADLOCK_PROOF_VIEW

**Purpose**: Prove deadlock existence with cycles and blocks

**Data Model**:
```python
@dataclass(frozen=True)
class DeadlockProofView:
    metadata: VisualizationMetadata
    decision_id: str
    is_deadlocked: bool
    cycles: Tuple[DeadlockCycle, ...]
    blocking_constraints: Tuple[ConstraintBlock, ...]
    resolution_required: bool
    escalation_required: bool
    proof_hash: str
```

### 2.5 RESOLUTION_DIFF_VIEW

**Purpose**: Compare resolution strategies

**Data Model**:
```python
@dataclass(frozen=True)
class ResolutionDiffView:
    metadata: VisualizationMetadata
    conflict_id: str
    strategies_evaluated: Tuple[StrategyEvaluation, ...]
    selected_strategy_id: str
    before_state: Dict[str, Any]
    after_state: Dict[str, Any]
    state_delta: Dict[str, Any]
    decision_factors: Dict[str, float]
```

### 2.6 LEARNING_SUGGESTION_VIEW

**Purpose**: Show ML suggestions (ALL BLOCKED from auto-apply)

**Data Model**:
```python
@dataclass(frozen=True)
class LearningSuggestionView:
    metadata: VisualizationMetadata
    decision_id: str
    suggestions: Tuple[LearningSuggestion, ...]
    outcome_comparisons: Tuple[OutcomeComparison, ...]
    pattern_summary: Dict[str, int]
    improvement_metrics: Dict[str, float]
```

**CRITICAL**: Every `LearningSuggestion` has:
```python
auto_apply_blocked: bool = True  # ALWAYS True
requires_approval: bool = True   # ALWAYS True
```

### 2.7 POLICY_VERSION_GRAPH

**Purpose**: Visualize policy version lineage

**Data Model**:
```python
@dataclass(frozen=True)
class PolicyVersionGraphView:
    metadata: VisualizationMetadata
    policy_id: str
    versions: Tuple[PolicyVersion, ...]
    edges: Tuple[PolicyVersionEdge, ...]
    current_version_id: str
    rollback_history: Tuple[Tuple[str, str, str], ...]
    total_versions: int
    active_version_count: int
```

---

## 3. Data Contracts

### 3.1 Immutability Guarantee

All view models use `@dataclass(frozen=True)`:

```python
# This will raise FrozenInstanceError:
view.decision_id = "new-id"  # ❌ FORBIDDEN
```

### 3.2 Metadata Structure

Every view includes standardized metadata:

```python
@dataclass(frozen=True)
class VisualizationMetadata:
    view_type: ViewType
    generated_at: str        # ISO-8601 timestamp
    schema_version: str      # "1.0.0"
    source_audit_ids: Tuple[str, ...]
    deterministic_hash: str  # SHA-256
    is_partial: bool
    continuation_token: Optional[str]
```

### 3.3 Hash Verification

All views include a deterministic hash for verification:

```python
def compute_visualization_hash(data: Dict[str, Any]) -> str:
    """Compute SHA-256 hash of visualization data."""
    canonical = json.dumps(data, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(canonical.encode()).hexdigest()
```

---

## 4. Render Formats

| Format | Extension | Use Case |
|--------|-----------|----------|
| JSON | `.json` | API integration, data exchange |
| DOT | `.dot` | GraphViz rendering |
| MERMAID | `.mmd` | Markdown documentation |
| ASCII | `.txt` | Terminal output |
| MARKDOWN | `.md` | Documentation, reports |

---

## 5. Time-Travel Debugging

### 5.1 Replay Session

```python
@dataclass(frozen=True)
class ReplaySession:
    session_id: str
    decision_id: str
    total_steps: int
    current_step: int
    current_state: Optional[ReplayState]
    first_event_time: str
    last_event_time: str
    can_step_forward: bool
    can_step_backward: bool
```

### 5.2 Replay Operations

```python
# Create session
session, error = debugger.create_replay_session("decision-123")

# Step forward
session, _ = debugger.replay_step_forward("decision-123", session)

# Step backward
session, _ = debugger.replay_step_backward("decision-123", session)

# Jump to step
builder = ReplaySessionBuilder(timeline)
session = builder.jump_to_step(session, 50)

# Jump to milestone
session = builder.jump_to_milestone(session, "forward")
```

---

## 6. API Usage

### 6.1 Basic Usage

```python
from debugger import create_debugger, ViewType, RenderFormat

# Create debugger
debugger = create_debugger(audit_source)

# Query for a view
response = debugger.query(DebuggerQuery(
    view_type=ViewType.CONFLICT_GRAPH,
    decision_id="decision-123",
    render_format=RenderFormat.MERMAID,
))

if response.success:
    print(response.rendered)
```

### 6.2 Convenience Methods

```python
# Conflict graph
response = debugger.get_conflict_graph("decision-123")

# Timeline
response = debugger.get_timeline("decision-123")

# Weight breakdown
response = debugger.get_weight_breakdown("decision-123", entity_id="entity-1")

# Deadlock proof
response = debugger.get_deadlock_proof("decision-123")

# Resolution diff
response = debugger.get_resolution_diff("conflict-123")

# Learning suggestions (all blocked)
response = debugger.get_learning_suggestions("decision-123")

# Policy versions
response = debugger.get_policy_versions("policy-123")
```

### 6.3 Batch Operations

```python
from debugger import create_batch_debugger, RenderFormat

batch = create_batch_debugger(audit_source)

# Full report (all views)
report = batch.generate_full_report(
    "decision-123",
    render_format=RenderFormat.MARKDOWN,
)

# Summary only
summary = batch.generate_summary("decision-123")
```

---

## 7. Audit Source Interface

The debugger consumes audit data through a read-only interface:

```python
class AuditSource(ABC):
    """Read-only interface for audit data."""
    
    @abstractmethod
    def get_conflicts(self, decision_id: str) -> List[Dict[str, Any]]: ...
    
    @abstractmethod
    def get_resolutions(self, decision_id: str) -> List[Dict[str, Any]]: ...
    
    @abstractmethod
    def get_weights(self, decision_id: str) -> Dict[str, Any]: ...
    
    @abstractmethod
    def get_deadlocks(self, decision_id: str) -> List[Dict[str, Any]]: ...
    
    @abstractmethod
    def get_escalations(self, decision_id: str) -> List[Dict[str, Any]]: ...
    
    @abstractmethod
    def get_policies(self, policy_id: str) -> List[Dict[str, Any]]: ...
    
    @abstractmethod
    def get_suggestions(self, decision_id: str) -> List[Dict[str, Any]]: ...
```

**Note**: All methods are `get_*` only. No `set_*`, `update_*`, or `delete_*` methods exist.

---

## 8. Edge Cases

### 8.1 Empty Data

```python
# Returns valid view with empty collections
response = debugger.get_conflict_graph("nonexistent-decision")
assert response.success
assert response.view.total_conflicts == 0
```

### 8.2 Large Datasets

```python
# Configuration controls limits
config = GraphBuilderConfig(max_nodes=500, max_edges=2000)
builder = ConflictGraphBuilder(audit_source, config)

# Partial views marked
assert view.metadata.is_partial
```

### 8.3 Invalid Queries

```python
response = debugger.query(DebuggerQuery(
    view_type=ViewType.CONFLICT_GRAPH,
    decision_id="",  # Invalid
))
assert not response.success
assert response.error is not None
```

---

## 9. Security Considerations

1. **No Execution**: The debugger cannot execute decisions
2. **No Mutation**: The debugger cannot modify state
3. **No Approval**: The debugger cannot approve changes
4. **Audit Trail**: All queries are traceable
5. **Deterministic**: Output is reproducible

---

## 10. Testing

The debugger includes comprehensive tests for:

- Import verification
- Model immutability
- Builder correctness
- Render format validation
- Read-only enforcement
- Determinism verification
- Batch operations
- Edge cases

Run tests with:

```bash
pytest debugger/tests/ -v
```

---

## 11. File Structure

```
debugger/
├── __init__.py              # Public exports
├── debugger_models.py       # All data models
├── graph_builder.py         # Graph visualization builders
├── timeline_builder.py      # Timeline and replay builders
├── diff_renderer.py         # Diff and weight builders
├── debugger_api.py          # Unified API
├── DEBUGGER_SPECIFICATION.md  # This document
└── tests/
    └── test_debugger.py     # Comprehensive tests
```

---

## 12. Version History

| Version | Date | Changes |
|---------|------|---------|
| 1.0.0 | 2024 | Initial release |

---

*This specification is the authoritative reference for the DecisionOS Visual Debugger.*
