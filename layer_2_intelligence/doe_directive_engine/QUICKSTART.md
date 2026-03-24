# Veritaxis DOE - Quick Start Guide

## Installation

### 1. Copy DOE Template to Veritaxis

```powershell
# Copy DOE modules
Copy-Item -Recurse ".\DOE\veritaxis\doe" "C:\path\to\veritaxis\doe"

# Copy API integration
Copy-Item ".\DOE\veritaxis\api\doe_api.py" "C:\path\to\veritaxis\api\doe_api.py"

# Copy metrics
Copy-Item ".\DOE\veritaxis\metrics\doe_metrics.py" "C:\path\to\veritaxis\metrics\doe_metrics.py"

# Copy frontend component
Copy-Item ".\DOE\frontend\svelte-components\DOEAnalysis.svelte" "C:\path\to\frontend\src\components\DOEAnalysis.svelte"
```

### 2. Install Dependencies

```powershell
pip install psutil  # For resource monitoring (if not already installed)
```

### 3. Integrate with Flask App

In your main `app.py`:

```python
from veritaxis.api.doe_api import register_doe_blueprint

# Register DOE blueprint
register_doe_blueprint(app)
```

### 4. Test Installation

```powershell
# Run unit tests
python veritaxis/doe/tests/test_directive.py
python veritaxis/doe/tests/test_orchestrative.py
python veritaxis/doe/tests/test_executive.py

# Run end-to-end test
python veritaxis/doe/tests/test_end_to_end.py
```

## Basic Usage

### Python API

```python
from veritaxis.doe import run_doe_analysis

# Simple analysis
result = run_doe_analysis("Analyze this article for propaganda")

print(f"Score: {result['doe_output']['final_score']:.3f}")
print(f"Time: {result['total_analysis_time_sec']:.3f}s")
```

### REST API

```powershell
# Start Flask server
python app.py

# Test DOE endpoint
curl -X POST http://localhost:5000/api/doe/analyze `
  -H "Content-Type: application/json" `
  -d '{\"query\": \"Analyze propaganda\"}'
```

### Frontend

Add to your SvelteKit route:

```svelte
<script>
  import DOEAnalysis from '$lib/components/DOEAnalysis.svelte';
</script>

<DOEAnalysis />
```

## Configuration

### Adjust Paths

If your Veritaxis installation has different paths, update in DOE constructors:

```python
# In DOEManager.py
manager = DOEManager(
    rag_store_path="path/to/rag_store",
    agent_pool_path="path/to/agents",
    modules_path="path/to/modules",
    cache_dir="path/to/cache",
    results_path="path/to/results",
    logs_path="path/to/logs"
)
```

### Adjust Thresholds

Modify default thresholds in `Directive.py`:

```python
DEFAULT_THRESHOLDS = {
    'contradiction_threshold': 0.18,  # Adjust as needed
    'bias_spread_limit': 0.22,        # Adjust as needed
    'max_execution_time': 9.0,        # Adjust as needed
    'fallback_mode': 'minimal'
}
```

## Running Tests

### All Tests

```powershell
cd veritaxis/doe/tests
python -m unittest discover -v
```

### Individual Test Suites

```powershell
# Directive tests
python test_directive.py -v

# Orchestrative tests
python test_orchestrative.py -v

# Executive tests
python test_executive.py -v

# Integration tests
python test_end_to_end.py -v
```

## Monitoring

### View Metrics

```python
from veritaxis.metrics.doe_metrics import get_metrics_emitter

emitter = get_metrics_emitter()
print(emitter.generate_report())
```

### View Logs

```powershell
# Execution traces
Get-Content veritaxis/logs/doe_trace.log -Tail 20

# Follow live
Get-Content veritaxis/logs/doe_trace.log -Wait
```

### Access Audit Trails

```python
import json

# Load specific audit trail
with open(f"veritaxis/db/doe_results/{audit_ref}.json") as f:
    audit = json.load(f)

print(json.dumps(audit, indent=2))
```

## Troubleshooting

### Issue: Module not found errors

**Solution:** Ensure paths are correct and Python path includes veritaxis directory:

```python
import sys
sys.path.append('/path/to/veritaxis')
```

### Issue: Cache permission errors

**Solution:** Ensure cache directory is writable:

```powershell
mkdir -Force veritaxis/cache/doe
```

### Issue: Slow execution

**Solution:** Check resource constraints and adjust:

```python
result = manager.analyze(
    query,
    resource_constraints={
        'max_cpu_per_agent': 0.60,      # Increase CPU limit
        'max_memory_per_agent_mb': 500  # Increase memory limit
    }
)
```

### Issue: High failsafe trigger rate

**Solution:** Relax thresholds or use 'standard' fallback mode:

```python
result = manager.analyze(
    query,
    risk_threshold=0.20  # Higher = more tolerant
)
```

## Examples

### Example 1: Propaganda Analysis

```python
result = run_doe_analysis(
    "Analyze propaganda techniques in political messaging",
    module_constraints={'allowed_modules': ['NPRS', 'FallaxCore']},
    risk_threshold=0.10
)
```

### Example 2: Bias Detection

```python
result = run_doe_analysis(
    "Detect bias in news coverage",
    module_constraints={'allowed_modules': ['ESA-100+', 'Politigon']},
    risk_threshold=0.15
)
```

### Example 3: Temporal Analysis

```python
result = run_doe_analysis(
    "Track narrative changes over time",
    time_bounds={'start_date': '2020-01-01', 'end_date': '2023-12-31'},
    module_constraints={'allowed_modules': ['TemporalNarrative', 'NPRS']}
)
```

### Example 4: Full Analysis

```python
result = run_doe_analysis(
    "Comprehensive analysis of disinformation campaign",
    module_constraints={'max_modules': 20},
    risk_threshold=0.05
)
```

## Performance Tuning

### Enable Caching

Caching is enabled by default. To disable:

```python
# In Orchestrative.py, modify cache_strategy
'cache_strategy': {
    'enable_caching': False  # Disable caching
}
```

### Parallel Execution

DAG layers execute in parallel automatically. To limit parallelism:

```python
# Adjust execution order in orchestrative plan
# (Advanced: modify _topological_sort method)
```

### Resource Limits

Adjust per-module resource limits:

```python
resource_constraints = {
    'max_cpu_per_agent': 0.40,        # 40% CPU per module
    'max_memory_per_agent_mb': 300,   # 300MB per module
    'timeout_per_module_sec': 2.5,    # 2.5s timeout
    'max_total_time_sec': 9.0         # 9s total
}
```

## Next Steps

1. ✅ Install and test DOE template
2. ✅ Run example analyses
3. ✅ Integrate with existing Veritaxis modules
4. ✅ Customize thresholds and constraints
5. ✅ Add frontend component
6. ✅ Monitor metrics and logs
7. ✅ Deploy to production

## Support

- Review `README.md` for architecture details
- Check test files for usage patterns
- Examine schema files for data structures
- Consult inline documentation in source files

---

**Quick Start Complete!** 🚀

Your DOE integration is ready. Start with simple queries and gradually increase complexity.
