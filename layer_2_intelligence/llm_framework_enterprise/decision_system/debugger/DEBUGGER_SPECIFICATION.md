# DecisionOS Visual Debugger Specification
## Version 1.0.0

---

## 1. Overview

The DecisionOS Visual Debugger is a **read-only inspection layer** for the deterministic decision engine. It provides insight into conflicts, weights, deadlocks, escalations, resolutions, learning suggestions, and policy versions without any ability to mutate state or influence outcomes.

### Core Philosophy

> "A debugger that changes state is not a debugger—it's a bug creator."

The debugger exists to make DecisionOS:
- **Inspectable**: Every decision can be examined in detail
- **Debatable**: Stakeholders can question outcomes with evidence
- **Auditable**: No hidden logic or magic transformations
- **Demo-able**: Show exactly what happened without lying

---

## 2. Design Principles

### 2.1 READ-ONLY Guarantee

The debugger has **zero mutation paths**:

| Operation | Allowed? |
|-----------|----------|
| Query audit data | ✓ |
| Build visualizations | ✓ |
| Render to formats | ✓ |
| Modify decisions | ✗ |
| Apply fixes | ✗ |
| Approve changes | ✗ |
| Influence resolution | ✗ |
| Auto-apply suggestions | ✗ |

### 2.2 Determinism

Same input → Same output. Always.

- All visualizations use deterministic IDs
- Hash-linked state snapshots
- Sorted output for consistent ordering
- No random elements

### 2.3 Traceability

Every visualization element links to its source:

```
GraphNode
  ├── node_id: Deterministic identifier
  ├── source_audit_id: Link to audit record
  └── properties: Original data
```

### 2.4 Frontend Agnosticism

Output is structured for any consumer:
- Web UI
- CLI
- Static reports
- PDFs
- Graph tools (GraphViz, Mermaid)

---

## 3. Visual Modes

### 3.1 CONFLICT_GRAPH_VIEW

**Purpose**: Visualize entity relationships and conflicts

**Components**:
- **Nodes**: Signals, Rules, Agents, Constraints, Policies
- **Edges**: Conflicts, Overrides, Dependencies, Blocks, Triggers, Escalates

**Properties**:
```python
ConflictGraphView:
    nodes: Tuple[GraphNode]      # All entities
    edges: Tuple[GraphEdge]      # All relationships
    is_cyclic: bool              # Cycle detection
    connected_components: int    # Subgraph count
    max_depth: int               # Graph depth
    total_conflicts: int         # Conflict count
    resolved_conflicts: int      # Resolved count
    unresolved_conflicts: int    # Pending count
```

**Render Formats**: JSON, DOT, Mermaid, ASCII, Markdown

---

### 3.2 DECISION_TIMELINE_VIEW

**Purpose**: Show state-by-state progression with hash chain

**Components**:
- **Events**: Ordered by sequence number
- **State Hashes**: Cumulative hash at each step
- **Markers**: Deadlock, Escalation, Resolution points

**Properties**:
```python
DecisionTimelineView:
    decision_id: str
    events: Tuple[TimelineEvent]
    start_time: str
    end_time: str
    milestones: Tuple[TimelineEvent]
    deadlock_markers: Tuple[str]
    escalation_markers: Tuple[str]
    resolution_markers: Tuple[str]
    state_hashes: Tuple[str]      # Hash chain
    final_state_hash: str
```

**Time-Travel Support**:
- Step forward/backward
- Jump to milestone
- Inspect state at any point

---

### 3.3 WEIGHT_INSPECTOR

**Purpose**: Per-entity weight breakdown

**Components**:
- **Base Weight**: Initial value
- **Confidence**: Trust factor
- **Authority**: Permission level
- **Decay**: Time-based reduction
- **Penalties**: Applied reductions
- **Bonuses**: Applied increases

**Properties**:
```python
EntityWeightBreakdown:
    entity_id: str
    components: Tuple[WeightComponent]
    base_weight: float
    final_weight: float
    effective_multiplier: float
    is_penalized: bool
    primary_penalty_source: str
```

**Anomaly Detection**:
- Flags unusual weight patterns
- Identifies penalty sources
- Highlights outliers

---

### 3.4 DEADLOCK_PROOF_VIEW

**Purpose**: Visualize cycles and fixed-point detection

**Components**:
- **Cycles**: Circular wait patterns
- **Constraint Blocks**: Blocking relationships
- **Fixed-Point**: Convergence detection

**Properties**:
```python
DeadlockProofView:
    decision_id: str
    cycles: Tuple[DeadlockCycle]
    constraint_blocks: Tuple[ConstraintBlock]
    fixed_point_detected: bool
    fixed_point_hash: str
    iterations_to_fixed_point: int
    proof_hash: str
    proof_valid: bool
```

---

### 3.5 RESOLUTION_DIFF_VIEW

**Purpose**: Compare evaluated strategies

**Components**:
- **Winner**: Selected strategy
- **Losers**: Rejected strategies
- **Scores**: Base, adjusted, final
- **Reasons**: Why winner won, why losers lost

**Properties**:
```python
StrategyEvaluation:
    strategy_id: str
    base_score: float
    adjusted_score: float
    final_score: float
    is_winner: bool
    is_eligible: bool
    rejection_reason: str
    selection_reason: str
    constraints_satisfied: Tuple[str]
    constraints_violated: Tuple[str]
```

---

### 3.6 LEARNING_SUGGESTION_VIEW

**Purpose**: Show observed vs expected with suggestions

**CRITICAL**: All suggestions are READ-ONLY

```python
LearningSuggestion:
    auto_apply_blocked: bool = True  # ALWAYS TRUE
    requires_human_review: bool = True  # ALWAYS TRUE
```

**Components**:
- **Outcome Comparison**: Expected vs observed
- **Suggested Change**: What could be adjusted
- **Evidence**: Supporting and counter evidence
- **Poisoning Flag**: Data manipulation detection

---

### 3.7 POLICY_VERSION_GRAPH

**Purpose**: Show policy version lineage

**Components**:
- **Versions**: Historical policy states
- **Edges**: Supersedes, Rollback relationships
- **Active Proof**: Hash proving current version

**Properties**:
```python
PolicyVersionGraphView:
    policy_id: str
    versions: Tuple[PolicyVersion]
    edges: Tuple[PolicyVersionEdge]
    active_version_id: str
    rollback_count: int
    active_version_proof_hash: str
```

---

## 4. Data Contracts

### 4.1 Immutable Audit Linkage

All visualizations are driven by immutable audit records:

```
Audit Record → Visualization
     ↓              ↓
  source_audit_id links to original
```

### 4.2 Deterministic IDs

IDs are computed deterministically:
- Entity IDs from content hash
- Edge IDs from source+target+type
- Event IDs from sequence+timestamp

### 4.3 Hash-Linked Snapshots

State hashes form a chain:
```
Event 1 → Hash(Event1 + "genesis")
Event 2 → Hash(Event2 + Hash1)
Event 3 → Hash(Event3 + Hash2)
```

### 4.4 No Derived Data Without Traceability

Every computed value traces to source:
- Weights → WeightComponent with source_audit_id
- Scores → StrategyEvaluation with score_components
- Suggestions → OutcomeComparison with contributing_factors

---

## 5. Edge Cases

### 5.1 Partial Data Availability

When data is incomplete:
- `is_partial: true` in metadata
- Warning in response
- Best-effort visualization

### 5.2 Large Decision Graphs

When graph exceeds limits:
- Configurable max_nodes/max_edges
- Truncation with `is_partial` flag
- Priority to unresolved conflicts

### 5.3 Redacted Entities

When entities are redacted:
- `state: "REDACTED"` on nodes
- `redacted_count` in metadata
- Properties stripped

### 5.4 Multi-Conflict Timelines

When multiple conflicts active:
- All shown in timeline
- Parallel edges in graph
- Grouped by phase if configured

### 5.5 Concurrent Resolutions

When resolutions overlap:
- Sequence numbers preserve order
- Hash chain maintains integrity
- Fork detection available

### 5.6 Audit Replay Under New Code

When replaying with updated code:
- Schema version checked
- Compatibility warnings issued
- Graceful degradation

---

## 6. System Abuse Prevention

### 6.1 What the Debugger Prevents

| Abuse Pattern | Prevention |
|--------------|------------|
| Mutation via debug | No write methods exist |
| Auto-applying suggestions | `auto_apply_blocked=True` always |
| Bypassing approval | No approval endpoints |
| Hiding failures | All errors in response |
| Selective evidence | All evidence shown |

### 6.2 Audit of the Auditor

The debugger itself is auditable:
- Query parameters logged
- Response hashes recorded
- Access patterns tracked

---

## 7. API Usage

### 7.1 Basic Query

```python
from decisionos.debugger import create_debugger, ViewType, DebuggerQuery

debugger = create_debugger(audit_source)

response = debugger.query(DebuggerQuery(
    view_type=ViewType.CONFLICT_GRAPH,
    decision_id="decision-123",
))

if response.success:
    graph = response.data
```

### 7.2 Render Formats

```python
from decisionos.debugger import RenderFormat

# ASCII for terminal
response = debugger.get_conflict_graph("dec-1", RenderFormat.ASCII)
print(response.rendered)

# Mermaid for diagrams
response = debugger.get_conflict_graph("dec-1", RenderFormat.MERMAID)
```

### 7.3 Time-Travel Replay

```python
session_builder, response = debugger.create_replay_session("decision-123")

# Step through
session = session_builder.build_session()
session = session_builder.step_forward(session)
session = session_builder.step_forward(session)

# Jump to milestone
session = session_builder.jump_to_milestone(session, "forward")
```

### 7.4 Batch Reports

```python
from decisionos.debugger import BatchDebugger

batch = BatchDebugger(debugger)
report = batch.export_report("decision-123", RenderFormat.MARKDOWN)
```

---

## 8. Integration Points

### 8.1 Web UI

```javascript
// Fetch graph as JSON
const response = await fetch('/api/debug/conflict-graph?decision=123');
const data = await response.json();

// Render with visualization library
renderGraph(data.data);
```

### 8.2 CLI

```bash
# ASCII output
decisionos debug timeline decision-123 --format ascii

# Export Markdown report
decisionos debug report decision-123 --format markdown > report.md
```

### 8.3 Static Reports

```python
# Generate PDF-ready Markdown
report = batch.export_report("decision-123", RenderFormat.MARKDOWN)
with open("report.md", "w") as f:
    f.write(report)
```

---

## 9. Security Considerations

### 9.1 Access Control

- Debugger requires read access to audit data
- No write permissions ever granted
- Rate limiting recommended

### 9.2 Data Sensitivity

- Redacted entities preserve structure, hide content
- Configurable include_redacted flag
- Audit ID references preserved

### 9.3 Output Sanitization

- All output is structured data or safe strings
- No executable content
- No injection vectors

---

## 10. Performance Guidelines

### 10.1 Graph Size Limits

| Setting | Default | Max Recommended |
|---------|---------|-----------------|
| max_nodes | 1000 | 10000 |
| max_edges | 5000 | 50000 |
| max_events | 10000 | 100000 |

### 10.2 Rendering Performance

- JSON: Fastest
- ASCII: Fast
- Markdown: Fast
- DOT/Mermaid: Moderate (string building)

### 10.3 Caching Recommendations

- Visualizations are deterministic → cacheable
- Cache key: hash of query + audit snapshot
- Invalidate on new audit records

---

## 11. Future Extensions

### 11.1 Planned

- [ ] Interactive replay in web UI
- [ ] Diff between decisions
- [ ] Aggregate analytics views
- [ ] Export to graph databases

### 11.2 Not Planned (by design)

- ✗ Fix buttons
- ✗ Approval workflows
- ✗ Auto-remediation
- ✗ Mutation endpoints

---

## Appendix A: Schema Version History

| Version | Date | Changes |
|---------|------|---------|
| 1.0.0 | Initial | All 7 view types, 5 render formats |

---

## Appendix B: Error Codes

| Code | Meaning |
|------|---------|
| MISSING_DECISION_ID | decision_id required for this view |
| MISSING_POLICY_ID | policy_id required for policy views |
| VIEW_TYPE_UNSUPPORTED | Unknown view type requested |
| AUDIT_SOURCE_ERROR | Failed to read from audit source |
| RENDER_FORMAT_UNSUPPORTED | Unknown render format |

---

*This specification defines a read-only debugging layer. Any extension that adds mutation capabilities violates the core design and must be rejected.*
