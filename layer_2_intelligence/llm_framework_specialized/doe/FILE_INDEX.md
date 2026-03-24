# Veritaxis DOE Template - File Index

## Complete File Listing

### Core DOE Modules
```
veritaxis/doe/
├── __init__.py                    # Package initialization, exports
├── Directive.py                   # Directive Layer (query parsing, module selection)
├── Orchestrative.py               # Orchestrative Layer (DAG planning, agent assignment)
├── Executive.py                   # Executive Layer (execution, corrections, output)
└── DOEManager.py                  # Main coordinator for full DOE workflow
```

### Schemas (JSON Schema Definitions)
```
veritaxis/doe/schemas/
├── directive_schema.json          # Input/output schema for Directive layer
├── orchestrative_schema.json      # Plan schema for Orchestrative layer
└── executive_schema.json          # Output schema for Executive layer
```

### Test Suite
```
veritaxis/doe/tests/
├── test_directive.py              # Unit tests for Directive layer
├── test_orchestrative.py          # Unit tests for Orchestrative layer
├── test_executive.py              # Unit tests for Executive layer
└── test_end_to_end.py             # Integration tests for full workflow
```

### API Integration
```
veritaxis/api/
└── doe_api.py                     # Flask blueprint with DOE endpoints:
                                   #   POST /api/doe/analyze
                                   #   POST /api/doe/validate
                                   #   GET  /api/doe/summary/<audit_ref>
                                   #   GET  /api/doe/metrics
                                   #   GET  /api/doe/health
```

### Metrics & Logging
```
veritaxis/metrics/
└── doe_metrics.py                 # Metrics emitter for performance tracking
```

### Frontend Components
```
frontend/svelte-components/
└── DOEAnalysis.svelte             # Complete SvelteKit component with:
                                   #   - Query input
                                   #   - Mode selection
                                   #   - Advanced settings
                                   #   - Results visualization
                                   #   - Bias heatmaps
                                   #   - Contradiction display
```

### Data Directories (Created at Runtime)
```
veritaxis/cache/doe/               # Cached directives and plans
veritaxis/db/doe_results/          # Execution results and audit trails
veritaxis/db/investigations/       # Investigation logs
veritaxis/logs/                    # Execution trace logs
```

### Documentation
```
README.md                          # Complete architecture and usage documentation
QUICKSTART.md                      # Installation and quick start guide
FILE_INDEX.md                      # This file
```

### Utility Scripts
```
run_tests.ps1                      # PowerShell script to run all tests
demo.ps1                           # Interactive demo script
```

## File Purposes

### Directive.py (620 lines)
- `DirectiveLayer` class: Main directive processor
- `create_directive()`: Convenience function
- Query parsing and intent extraction
- Module selection based on keywords
- RAG-based disambiguation
- Confidence floor calculation
- Failsafe rule generation
- Result caching

**Key Classes:**
- `DirectiveLayer`: Main processor

**Key Methods:**
- `process()`: Main entry point
- `_parse_intent()`: Intent extraction
- `_identify_modules()`: Module selection
- `_resolve_ambiguities()`: RAG disambiguation

### Orchestrative.py (640 lines)
- `OrchestrativeLayer` class: Plan builder
- `DAGNode` class: DAG node representation
- DAG construction from module dependencies
- Agent assignment strategies
- Resource constraint enforcement
- Topological sorting for execution order
- Critical path calculation
- Merge operations for combining outputs
- Plan caching

**Key Classes:**
- `OrchestrativeLayer`: Main planner
- `DAGNode`: Node representation

**Key Methods:**
- `build_plan()`: Main entry point
- `_topological_sort()`: Execution ordering
- `_calculate_critical_path()`: Critical path analysis
- `merge()`: Static merge operator

### Executive.py (680 lines)
- `ExecutiveLayer` class: Execution engine
- `ModuleExecutionResult` class: Result container
- Module execution with resource monitoring
- ESA-100+ bias correction
- Politigon axis weighting
- Temporal normalization
- NPRS contradiction detection
- Explainability trace generation
- Audit trail persistence
- Failsafe enforcement

**Key Classes:**
- `ExecutiveLayer`: Main executor
- `ModuleExecutionResult`: Result container

**Key Methods:**
- `execute()`: Main entry point
- `_apply_bias_corrections()`: Bias processing
- `_detect_contradictions()`: Contradiction analysis
- `_calculate_final_score()`: Score calculation

### DOEManager.py (380 lines)
- `DOEManager` class: Main coordinator
- `run_doe_analysis()`: Convenience function
- Coordinates all three layers
- Handles failsafe escalation
- Provides result validation
- Generates human-readable summaries

**Key Classes:**
- `DOEManager`: Main coordinator

**Key Methods:**
- `analyze()`: Run complete DOE workflow
- `validate_result()`: Validate outputs
- `get_summary()`: Generate summary
- `_handle_failsafe()`: Failsafe recovery

### doe_api.py (400 lines)
- Flask blueprint with 5 endpoints
- Request validation
- Response formatting
- Error handling
- Integration with investigations DB
- Metrics emission

**Key Functions:**
- `analyze()`: POST /api/doe/analyze
- `validate()`: POST /api/doe/validate
- `get_summary()`: GET /api/doe/summary/<ref>
- `get_metrics()`: GET /api/doe/metrics
- `health_check()`: GET /api/doe/health

### doe_metrics.py (320 lines)
- `DOEMetricsEmitter` class: Metrics collector
- Tracks 10+ metrics types
- JSONL file persistence
- Summary statistics
- Report generation

**Key Classes:**
- `DOEMetricsEmitter`: Metrics collector

**Key Methods:**
- `emit_analysis_metrics()`: Emit metrics
- `get_summary()`: Get statistics
- `generate_report()`: Generate report

### DOEAnalysis.svelte (450 lines)
- Complete SvelteKit component
- Query input with validation
- Mode selection (minimal/standard/full)
- Advanced settings panel
- Real-time execution status
- Results visualization
- Bias profile heatmap
- Contradiction display
- Politigon axes visualization

**Key Features:**
- Reactive state management
- API integration
- Error handling
- Progress indicators
- Formatted output displays

## Statistics

### Total Implementation
- **Python files:** 8 (3,400+ lines)
- **Test files:** 4 (800+ lines)
- **Schema files:** 3 (JSON definitions)
- **Frontend components:** 1 (450+ lines)
- **Documentation:** 3 files
- **Total lines of code:** ~5,000+

### Test Coverage
- **Unit tests:** 30+ test cases
- **Integration tests:** 10+ scenarios
- **Test coverage areas:**
  - Low-ambiguity queries
  - High-ambiguity queries
  - Contradiction detection
  - Bias analysis
  - Timeout scenarios
  - Failsafe recovery
  - Cache functionality
  - Resource constraints

### API Endpoints
- **Total endpoints:** 5
- **POST endpoints:** 2
- **GET endpoints:** 3

### Metrics Tracked
- **Performance metrics:** 8
- **Quality metrics:** 5
- **Resource metrics:** 4

## Usage Patterns

### Python Import Patterns
```python
# Main interface
from veritaxis.doe import DOEManager, run_doe_analysis

# Individual layers
from veritaxis.doe import DirectiveLayer, OrchestrativeLayer, ExecutiveLayer

# Metrics
from veritaxis.metrics.doe_metrics import get_metrics_emitter, emit_metrics
```

### API Usage Patterns
```bash
# Analyze
POST /api/doe/analyze

# Validate
POST /api/doe/validate

# Get summary
GET /api/doe/summary/{audit_ref}

# Get metrics
GET /api/doe/metrics

# Health check
GET /api/doe/health
```

### Frontend Integration
```svelte
<script>
  import DOEAnalysis from './components/DOEAnalysis.svelte';
</script>

<DOEAnalysis />
```

## Dependencies

### Required Python Packages
- `flask` - API framework
- `psutil` - Resource monitoring
- `json` - Data serialization (built-in)
- `pathlib` - Path handling (built-in)
- `uuid` - UUID generation (built-in)
- `logging` - Logging (built-in)
- `time` - Timing (built-in)
- `datetime` - Timestamps (built-in)

### Optional Integrations
- FAISS (for RAG store)
- Neo4j (for graph operations)
- Additional Veritaxis modules

## Integration Points

### With Existing Veritaxis
1. **RAG Store:** `/veritaxis/rag_store/`
2. **Agent Pool:** `/veritaxis/agents/`
3. **Modules:** `/veritaxis/modules/`
4. **Database:** `/veritaxis/db/`
5. **Logs:** `/veritaxis/logs/`

### With Flask App
```python
from veritaxis.api.doe_api import register_doe_blueprint
register_doe_blueprint(app)
```

### With Frontend
```javascript
// API calls to DOE endpoints
fetch('/api/doe/analyze', { ... })
```

## Maintenance

### Log Files
- `veritaxis/logs/doe_trace.log` - Execution traces (JSONL format)
- Flask application logs (standard Flask logging)

### Cache Management
- Cache directory: `veritaxis/cache/doe/`
- Cache invalidation: 1 hour for directives, 24 hours for plans
- Manual cache clear: Delete files in cache directory

### Database Growth
- Audit trails: `veritaxis/db/doe_results/` (one file per analysis)
- Investigations: `veritaxis/db/investigations/doe_investigations.jsonl` (append-only)
- Recommended: Implement log rotation/archival for production

## Version Information

- **Template Version:** 1.0.0
- **Created:** December 4, 2025
- **Python Compatibility:** 3.11+
- **Flask Version:** 2.x+
- **SvelteKit Version:** 1.x+

---

**Complete file listing for Veritaxis DOE template integration.**
