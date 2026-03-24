# 🔒 XCODER Hardening & Debug Guide

## Overview

The XCODER framework has been hardened with comprehensive error handling, debug logging, testing, and self-healing capabilities. The autonomous porting pipeline now includes validation and testing at every step.

## 🛡️ Hardening Features

### 1. Debug Logging System

**DebugLogger** provides multi-level debug output with persistent logging:

```python
from xcoder import DebugLogger, DebugLevel

debug = DebugLogger(level=DebugLevel.DEBUG)
debug.info("Starting process", category="main")
debug.warning("Potential issue", category="validation", issue="long_lines")
debug.error("Critical failure", category="build", error="syntax_error")

# Get report
report = debug.get_report()
print(f"Duration: {report['duration_seconds']}s")
print(f"Events: {report['total_events']}")
```

**Log Levels:**
- `SILENT` - No output
- `ERROR` - Only errors
- `WARNING` - Errors and warnings
- `INFO` - Errors, warnings, and info (default)
- `DEBUG` - All including debug messages
- `TRACE` - Ultra-verbose tracing

### 2. Input Validation

**Validator** catches errors before they cause problems:

```python
from xcoder import Validator

validator = Validator(debug)

# Validate code unit
is_valid, errors = validator.validate_code_unit(unit)
if not is_valid:
    for error in errors:
        print(f"  ❌ {error}")

# Validate translated code
is_valid, errors = validator.validate_translated_code(code, LanguageType.SWIFT)
if not is_valid:
    print(f"Syntax issues: {errors}")

# Validate paths
is_valid, msg = validator.validate_path(Path("/absolute/path"))
```

**Validations:**
- Code unit has required fields (name, path, language, source)
- Code size limits (max 1MB)
- Syntax correctness (braces, brackets, quotes)
- Import validity
- File paths are absolute and accessible

### 3. Automatic Testing

**TestHarness** runs comprehensive tests on translated code:

```python
from xcoder import TestHarness

tests = TestHarness(debug)

# Run syntax check
result = tests.test_syntax(code, LanguageType.SWIFT)
print(f"Syntax: {result.passed} ({result.duration_seconds}s)")

# Run all tests
all_passed = tests.run_all_tests(code, LanguageType.SWIFT)

# Get report
report = tests.get_report()
print(f"Success rate: {report['success_rate']}%")
```

**Available Tests:**
- `test_syntax()` - Check code compiles
- `test_imports()` - Verify framework imports
- `test_naming_conventions()` - Check PascalCase/camelCase
- `test_code_quality()` - Check line length, TODO comments
- `run_all_tests()` - Run all tests at once

### 4. Safe Execution with Retry

**SafeExecutor** wraps operations with error recovery:

```python
from xcoder import SafeExecutor

executor = SafeExecutor(debug)

# Safe execution with retries
success, result, error = executor.execute(
    some_function,
    args=(arg1, arg2),
    kwargs={"key": "value"},
    retry_count=3,
    timeout_seconds=30
)

if success:
    print(f"Result: {result}")
else:
    print(f"Failed: {error}")
```

## 🔄 Enhanced Pipeline Flow

```
ANALYZE
  └─ Debug: Log project structure
  └─ Validate: Check source code

PLAN
  └─ Debug: Log porting strategy
  └─ Validate: Plan feasibility

TRANSLATE
  └─ Validate: Source code unit
  └─ Execute: Translation with retry
  └─ Test: Syntax, imports, naming
  └─ Debug: Log each file status

GENERATE
  └─ Debug: Log project creation
  └─ Validate: Xcode project structure

BUILD
  └─ Execute: Build with retry
  └─ Test: Run unit tests
  └─ Debug: Log build output

REFINE (if errors)
  └─ Debug: Log error analysis
  └─ Test: Validate fix before applying
  └─ Execute: Apply fixes
  └─ Repeat: Until fixed or max iterations
```

## 📊 Usage Examples

### Basic Hardened Porting

```python
from pathlib import Path
from xcoder import (
    XcoderAgent, PortingConfig, DebugLevel, 
    PlatformType, UIFramework
)

agent = XcoderAgent(
    config=PortingConfig(
        target_platform=PlatformType.IOS,
        target_ui=UIFramework.SWIFTUI,
    ),
    debug_level=DebugLevel.DEBUG,  # Full debug output
    auto_build=True,  # Build automatically
    auto_fix=True,    # Fix errors automatically
)

result = agent.port(
    source_path=Path("./windows_app"),
    output_path=Path("./ios_app")
)

# Get debug report
debug_report = agent.debug.get_report()
print(f"Debug events: {debug_report['total_events']}")
print(f"Event categories: {debug_report['categories']}")

# Get test report
test_report = agent.tests.get_report()
print(f"Tests passed: {test_report['passed']}/{test_report['total_tests']}")

print(f"\nResult: {result.status}")
print(f"Files: {result.files_translated}")
print(f"Lines: {result.lines_translated}")
```

### Manual Step-by-Step with Testing

```python
from xcoder import (
    SourceAnalyzer, CodeTranslator, Validator, 
    TestHarness, SafeExecutor, DebugLogger, DebugLevel
)

debug = DebugLogger(DebugLevel.DEBUG)
validator = Validator(debug)
tests = TestHarness(debug)
executor = SafeExecutor(debug)

# 1. Analyze
analyzer = SourceAnalyzer(Path("./source"))
project = analyzer.analyze()
debug.info(f"Found {project.total_files} files", category="analyze")

# 2. Validate
for unit in project.code_units:
    is_valid, errors = validator.validate_code_unit(unit)
    if not is_valid:
        debug.warning(f"Invalid unit: {unit.name}", category="validate")
        continue
    
    # 3. Translate with retry
    translator = CodeTranslator()
    success, translated, error = executor.execute(
        translator.translate,
        args=(unit,),
        retry_count=2
    )
    
    if not success:
        debug.error(f"Translation failed", category="translate", error=error)
        continue
    
    # 4. Test translated code
    passed = tests.run_all_tests(translated.translated_code, LanguageType.SWIFT)
    if passed:
        debug.info(f"All tests passed for {unit.name}", category="test")
    else:
        debug.warning(f"Tests failed for {unit.name}", category="test")
```

### Viewing Debug Reports

```python
import json

# Get comprehensive debug report
debug_report = agent.debug.get_report()

# Print last 20 events
for event in debug_report['events'][-20:]:
    print(f"{event['timestamp']} [{event['level']}] {event['message']}")

# Save to file
with open("debug_report.json", "w") as f:
    json.dump(debug_report, f, indent=2)

# Get test summary
test_report = agent.tests.get_report()
print(f"Success rate: {test_report['success_rate']:.1f}%")
for test in test_report['tests']:
    status = "✓" if test['passed'] else "✗"
    print(f"  {status} {test['name']}: {test['duration_seconds']:.2f}s")
```

## 🚨 Error Handling

### Translation Errors
When a code unit fails to translate:
1. ❌ Error is logged with details
2. ✅ Unit is skipped (doesn't stop pipeline)
3. 📋 Error is recorded in translation_errors list
4. 🔧 Can be manually reviewed and re-translated

### Build Errors
When the build fails:
1. ❌ Build error is analyzed
2. 🤖 LLM suggests fixes (if available)
3. ✅ Fixes are tested before applying
4. 🔄 Project is rebuilt
5. 📊 Process repeats up to max_iterations

### Validation Failures
When validation fails:
1. 📋 Specific validation errors are recorded
2. ⚠️ Warning is logged with context
3. 🛑 Operation is prevented (hard error)
4. 🔍 Can inspect debug logs for details

## 📈 Metrics & Reporting

### Debug Report Fields
```json
{
  "duration_seconds": 45.3,
  "total_events": 127,
  "events_by_level": {
    "INFO": 82,
    "WARNING": 23,
    "ERROR": 5,
    "DEBUG": 17
  },
  "categories": ["analyze", "translate", "build", "test"],
  "events": [/* last 100 events */]
}
```

### Test Report Fields
```json
{
  "total_tests": 124,
  "passed": 119,
  "failed": 5,
  "success_rate": 95.97,
  "tests": [
    {
      "name": "syntax_check_swift",
      "passed": true,
      "duration_seconds": 0.023,
      "error": null
    }
  ]
}
```

## 🎯 Best Practices

### 1. Always Use Debug Levels Appropriately
```python
# Development
agent = XcoderAgent(debug_level=DebugLevel.DEBUG)

# Production
agent = XcoderAgent(debug_level=DebugLevel.INFO)
```

### 2. Validate Early and Often
```python
# Check input before processing
is_valid, errors = validator.validate_code_unit(unit)
if not is_valid:
    debug.error(f"Invalid input: {errors}", category="input")
    return False
```

### 3. Test Critical Paths
```python
# Always test translated code
passed = tests.run_all_tests(code, language)
if not passed:
    debug.warning("Tests failed, skipping", category="quality")
```

### 4. Use Safe Execution for Risky Operations
```python
# Wrap operations that might fail
success, result, error = executor.execute(
    dangerous_operation,
    retry_count=3
)
```

### 5. Monitor Reports Regularly
```python
# Check health periodically
debug_report = agent.debug.get_report()
test_report = agent.tests.get_report()

if test_report['success_rate'] < 90:
    print("⚠️  Test success rate below 90%")
```

## 🔗 Integration with CLI

```bash
# Use debug levels from CLI
xcoder port ./source ./output --debug-level DEBUG

# Enable all testing
xcoder port ./source ./output --run-tests --validate-all

# Save debug report
xcoder port ./source ./output --debug-log debug.json
```

## 📚 API Reference

### DebugLogger
- `set_level(level: DebugLevel)` - Change debug level
- `set_log_file(path: Path)` - Enable file logging
- `log(message, level, category, context)` - Log event
- `get_report() -> Dict` - Get debug report

### Validator
- `validate_code_unit(unit) -> (bool, List[str])` - Validate source unit
- `validate_translated_code(code, lang) -> (bool, List[str])` - Validate output
- `validate_path(path) -> (bool, str)` - Validate file path

### TestHarness
- `test_syntax(code, lang) -> TestResult` - Check syntax
- `test_imports(code, lang) -> TestResult` - Verify imports
- `test_naming_conventions(code, lang) -> TestResult` - Check naming
- `test_code_quality(code) -> TestResult` - Check quality
- `run_all_tests(code, lang) -> bool` - Run all tests
- `get_report() -> Dict` - Get test report

### SafeExecutor
- `execute(func, args, kwargs, retry_count) -> (bool, Any, Optional[str])` - Execute with retry

## 🆘 Troubleshooting

### "Validation failed for code unit"
→ Check that the code unit has all required fields (name, path, language, code)

### "All tests failed"
→ Review test report, check syntax and imports in the translated code

### "Build failed with many errors"
→ Increase debug level to DEBUG, review translation quality

### "Auto-fix didn't work"
→ May need LLM integration, or errors are too complex for automatic fixing

## 📞 Support

For issues or questions about hardening and testing:
1. Review the debug logs: `agent.debug.get_report()`
2. Check test results: `agent.tests.get_report()`
3. Enable TRACE logging for maximum detail
4. Review the error messages in validation errors list
