# 🔧 XCODER Quick Debug Reference

## One-Liner Examples

### Enable Full Debugging
```python
from xcoder import XcoderAgent, DebugLevel
agent = XcoderAgent(debug_level=DebugLevel.DEBUG, auto_fix=True)
```

### Check Code Validity
```python
from xcoder import Validator, DebugLogger
validator = Validator(DebugLogger())
valid, errors = validator.validate_code_unit(unit)
```

### Test Translated Code
```python
from xcoder import TestHarness
tests = TestHarness(debug)
passed = tests.run_all_tests(code, LanguageType.SWIFT)
```

### Safe Execution with Retry
```python
from xcoder import SafeExecutor
executor = SafeExecutor(debug)
success, result, error = executor.execute(func, retry_count=3)
```

### Get Debug Reports
```python
debug_report = agent.debug.get_report()
test_report = agent.tests.get_report()
print(f"Tests: {test_report['success_rate']}%")
print(f"Events: {debug_report['total_events']}")
```

## Debug Level Cheat Sheet

| Level | Use Case | Shows |
|-------|----------|-------|
| `SILENT` | Silent mode | Nothing |
| `ERROR` | Production | Only critical errors |
| `WARNING` | Cautious | Errors + warnings |
| `INFO` | Default | Errors + warnings + info |
| `DEBUG` | Development | + debug messages |
| `TRACE` | Deep debug | All + tracing |

## Pipeline with Testing

```
INPUT → VALIDATE ✓
  ↓
TRANSLATE → TEST SYNTAX ✓
  ↓
TEST IMPORTS ✓
  ↓
TEST NAMING ✓
  ↓
TEST QUALITY → GENERATE
  ↓
BUILD → RUN TESTS ✓
  ↓
REFINE (if needed) → TEST FIXES ✓
  ↓
COMPLETE
```

## Common Patterns

### Pattern 1: Validate Then Translate
```python
is_valid, errors = validator.validate_code_unit(unit)
if is_valid:
    translated = translator.translate(unit)
else:
    debug.warning(f"Validation failed: {errors}")
```

### Pattern 2: Translate Then Test
```python
translated = translator.translate(unit)
passed = tests.run_all_tests(translated.code, LanguageType.SWIFT)
if not passed:
    debug.warning("Tests failed", category="quality")
```

### Pattern 3: Safe Execution
```python
success, result, error = executor.execute(
    operation,
    retry_count=3
)
if success:
    use(result)
else:
    debug.error(f"Failed: {error}")
```

### Pattern 4: Debug Report Dump
```python
report = agent.debug.get_report()
print(f"✓ {report['events_by_level'].get('INFO', 0)} info events")
print(f"⚠️  {report['events_by_level'].get('WARNING', 0)} warnings")
print(f"❌ {report['events_by_level'].get('ERROR', 0)} errors")
print(f"Duration: {report['duration_seconds']:.1f}s")
```

## Auto-Loop Features

### What's Automatic Now
✅ Validation before operations
✅ Testing after translation
✅ Retry on failures
✅ Auto-fix on build errors
✅ Test fixes before applying
✅ Comprehensive logging
✅ Error recovery

### Configuration
```python
XcoderAgent(
    auto_build=True,      # Build automatically
    auto_fix=True,        # Fix errors automatically
    debug_level=DebugLevel.DEBUG,  # Full logging
)
```

## Monitoring During Porting

```python
# Start port
result = agent.port(source, output)

# Check progress
while agent.state.phase != AgentPhase.COMPLETED:
    print(f"Phase: {agent.state.phase.name}")
    print(f"Debug events: {len(agent.debug.events)}")
    print(f"Translated: {len(agent.state.translated_units)}")
    time.sleep(1)

# Final status
print(f"Success: {result.success}")
print(f"Duration: {result.duration_seconds}s")
print(f"Files: {result.files_translated}")
```

## Troubleshooting Checklist

- [ ] Run with `DebugLevel.DEBUG`
- [ ] Check `debug.get_report()` for categories
- [ ] Review `test.get_report()` for failures
- [ ] Validate source: `validator.validate_code_unit(unit)`
- [ ] Validate output: `validator.validate_translated_code(code, lang)`
- [ ] Check `result.errors` list
- [ ] Enable file logging: `debug.set_log_file(Path("debug.log"))`

## When Things Go Wrong

**Translation fails**
→ Check validator errors, review debug logs

**Tests fail**
→ Check which test failed, inspect code syntax

**Build fails**
→ Enable auto-fix, check build error details

**Auto-fix doesn't work**
→ May need manual review, increase iterations

**Want to see everything**
→ Use `DebugLevel.TRACE` and save logs to file

## Save Debug Info
```python
import json

# Save all debug events
with open("debug.json", "w") as f:
    json.dump(agent.debug.get_report(), f, indent=2)

# Save all test results
with open("tests.json", "w") as f:
    json.dump(agent.tests.get_report(), f, indent=2)
```

---

**Key Insight**: The auto-loop now includes validation, testing, and error recovery at every stage. This means safer, more reliable porting with automatic error detection and fixing.
