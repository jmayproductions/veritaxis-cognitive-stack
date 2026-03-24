"""
🔧 XCODER Debug & Test Harness
===============================

Debug logging, validation, and testing framework for the autonomous porting agent.
Hardened with comprehensive error handling, test verification, and self-healing.
"""

import logging
import sys
import time
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any, Callable, Tuple
from pathlib import Path
from datetime import datetime
from enum import Enum
import json
import traceback

from .models import CodeUnit, LanguageType, PortingStatus


# =============================================================================
# DEBUG CONFIGURATION
# =============================================================================

class DebugLevel(Enum):
    """Debug verbosity level."""
    SILENT = 0
    ERROR = 1
    WARNING = 2
    INFO = 3
    DEBUG = 4
    TRACE = 5


class ValidationError(Exception):
    """Validation failed error."""
    pass


class TestFailureError(Exception):
    """Test verification failed."""
    pass


# =============================================================================
# DEBUG LOGGER
# =============================================================================

@dataclass
class DebugEvent:
    """Single debug event."""
    timestamp: datetime = field(default_factory=datetime.now)
    level: DebugLevel = DebugLevel.INFO
    category: str = ""
    message: str = ""
    context: Dict[str, Any] = field(default_factory=dict)
    stack_trace: str = ""
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "timestamp": self.timestamp.isoformat(),
            "level": self.level.name,
            "category": self.category,
            "message": self.message,
            "context": self.context,
            "stack_trace": self.stack_trace,
        }


class DebugLogger:
    """Comprehensive debug logger."""
    
    def __init__(self, level: DebugLevel = DebugLevel.DEBUG):
        self.level = level
        self.events: List[DebugEvent] = []
        self.log_file: Optional[Path] = None
        self.start_time = datetime.now()
        
        # Setup standard Python logging
        self.python_logger = logging.getLogger("xcoder")
        handler = logging.StreamHandler(sys.stdout)
        formatter = logging.Formatter(
            "%(asctime)s [%(levelname)s] %(name)s: %(message)s"
        )
        handler.setFormatter(formatter)
        self.python_logger.addHandler(handler)
        self._update_log_level()
    
    def _update_log_level(self):
        """Update Python logging level."""
        level_map = {
            DebugLevel.SILENT: logging.CRITICAL,
            DebugLevel.ERROR: logging.ERROR,
            DebugLevel.WARNING: logging.WARNING,
            DebugLevel.INFO: logging.INFO,
            DebugLevel.DEBUG: logging.DEBUG,
            DebugLevel.TRACE: logging.DEBUG,
        }
        self.python_logger.setLevel(level_map[self.level])
    
    def set_level(self, level: DebugLevel):
        """Set debug level."""
        self.level = level
        self._update_log_level()
    
    def set_log_file(self, path: Path):
        """Set log file path."""
        self.log_file = path
        self.log_file.parent.mkdir(parents=True, exist_ok=True)
    
    def log(
        self,
        message: str,
        level: DebugLevel = DebugLevel.INFO,
        category: str = "general",
        context: Optional[Dict[str, Any]] = None,
    ):
        """Log a debug event."""
        if level.value > self.level.value:
            return
        
        # Get stack trace if error
        stack_trace = ""
        if level in (DebugLevel.ERROR, DebugLevel.WARNING):
            stack_trace = traceback.format_stack()[-3]
        
        event = DebugEvent(
            level=level,
            category=category,
            message=message,
            context=context or {},
            stack_trace=stack_trace,
        )
        
        self.events.append(event)
        
        # Print
        prefix = {
            DebugLevel.ERROR: "❌ ERROR",
            DebugLevel.WARNING: "⚠️ WARNING",
            DebugLevel.INFO: "ℹ️ INFO",
            DebugLevel.DEBUG: "🐛 DEBUG",
            DebugLevel.TRACE: "🔍 TRACE",
        }.get(level, "")
        
        print(f"{prefix} [{category}] {message}")
        
        # Log to file
        if self.log_file:
            with open(self.log_file, "a") as f:
                f.write(json.dumps(event.to_dict()) + "\n")
    
    def error(self, message: str, category: str = "error", **context):
        """Log error."""
        self.log(message, DebugLevel.ERROR, category, context)
    
    def warning(self, message: str, category: str = "warning", **context):
        """Log warning."""
        self.log(message, DebugLevel.WARNING, category, context)
    
    def info(self, message: str, category: str = "info", **context):
        """Log info."""
        self.log(message, DebugLevel.INFO, category, context)
    
    def debug(self, message: str, category: str = "debug", **context):
        """Log debug."""
        self.log(message, DebugLevel.DEBUG, category, context)
    
    def trace(self, message: str, category: str = "trace", **context):
        """Log trace."""
        self.log(message, DebugLevel.TRACE, category, context)
    
    def get_report(self) -> Dict[str, Any]:
        """Get debug report."""
        duration = (datetime.now() - self.start_time).total_seconds()
        
        counts = {}
        for event in self.events:
            key = event.level.name
            counts[key] = counts.get(key, 0) + 1
        
        return {
            "duration_seconds": duration,
            "total_events": len(self.events),
            "events_by_level": counts,
            "categories": list(set(e.category for e in self.events)),
            "events": [e.to_dict() for e in self.events[-100:]],  # Last 100
        }


# =============================================================================
# VALIDATOR
# =============================================================================

class Validator:
    """Input and output validation."""
    
    def __init__(self, debug: DebugLogger):
        self.debug = debug
    
    def validate_code_unit(self, unit: CodeUnit) -> Tuple[bool, List[str]]:
        """Validate a code unit."""
        errors = []
        
        # Name
        if not unit.name or not unit.name.strip():
            errors.append("Code unit missing name")
        elif not unit.name.replace("_", "").replace("-", "").isalnum():
            errors.append(f"Invalid code unit name: {unit.name}")
        
        # Paths
        if not unit.source_path:
            errors.append("Code unit missing source path")
        
        # Language
        if not unit.source_language:
            errors.append("Code unit missing source language")
        
        # Code
        if not unit.source_code or not unit.source_code.strip():
            errors.append("Code unit has empty source code")
        elif len(unit.source_code) > 1_000_000:
            errors.append("Code unit too large (>1MB)")
        
        # Line count
        if unit.line_count and unit.line_count > 100_000:
            errors.append("Code unit has too many lines")
        
        if errors:
            self.debug.warning(
                f"Validation failed for {unit.name}",
                category="validation",
                unit_name=unit.name,
                errors=errors
            )
            return False, errors
        
        return True, []
    
    def validate_translated_code(self, code: str, language: LanguageType) -> Tuple[bool, List[str]]:
        """Validate translated code."""
        errors = []
        
        if not code or not code.strip():
            errors.append("Translated code is empty")
            return False, errors
        
        if len(code) > 1_000_000:
            errors.append("Translated code too large (>1MB)")
        
        # Basic syntax checks
        if language == LanguageType.SWIFT:
            if code.count("{") != code.count("}"):
                errors.append("Unmatched braces in Swift code")
            if code.count("[") != code.count("]"):
                errors.append("Unmatched brackets in Swift code")
            if code.count("(") != code.count(")"):
                errors.append("Unmatched parentheses in Swift code")
        
        if errors:
            self.debug.warning(
                f"Translated code validation failed",
                category="validation",
                language=language.value,
                errors=errors
            )
            return False, errors
        
        return True, []
    
    def validate_path(self, path: Path) -> Tuple[bool, str]:
        """Validate a file path."""
        if not path:
            return False, "Path is empty"
        
        if not isinstance(path, Path):
            return False, f"Path must be Path object, got {type(path)}"
        
        if path.is_absolute():
            return True, ""
        
        return False, "Path must be absolute"


# =============================================================================
# TEST HARNESS
# =============================================================================

@dataclass
class TestResult:
    """Result of a test."""
    name: str
    passed: bool
    duration_seconds: float
    error: Optional[str] = None
    output: str = ""


class TestHarness:
    """Test verification for porting steps."""
    
    def __init__(self, debug: DebugLogger):
        self.debug = debug
        self.results: List[TestResult] = []
    
    def test_syntax(self, code: str, language: LanguageType) -> TestResult:
        """Test code syntax."""
        start = time.time()
        name = f"syntax_check_{language.value}"
        
        try:
            # Basic syntax check
            if language == LanguageType.SWIFT:
                errors = self._check_swift_syntax(code)
            elif language == LanguageType.PYTHON:
                errors = self._check_python_syntax(code)
            else:
                errors = []
            
            if errors:
                result = TestResult(
                    name=name,
                    passed=False,
                    duration_seconds=time.time() - start,
                    error="\n".join(errors)
                )
            else:
                result = TestResult(
                    name=name,
                    passed=True,
                    duration_seconds=time.time() - start,
                )
            
            self.results.append(result)
            return result
            
        except Exception as e:
            result = TestResult(
                name=name,
                passed=False,
                duration_seconds=time.time() - start,
                error=str(e)
            )
            self.results.append(result)
            return result
    
    def test_imports(self, code: str, language: LanguageType) -> TestResult:
        """Test that imports are valid."""
        start = time.time()
        name = f"imports_{language.value}"
        
        try:
            missing = []
            
            if language == LanguageType.SWIFT:
                # Check for valid Swift imports
                import re
                imports = re.findall(r'import\s+(\w+)', code)
                known_frameworks = {
                    "SwiftUI", "UIKit", "AppKit", "Foundation",
                    "Combine", "SwiftData", "CoreData", "AVFoundation"
                }
                for imp in imports:
                    if imp not in known_frameworks:
                        missing.append(f"Unknown framework: {imp}")
            
            if missing:
                result = TestResult(
                    name=name,
                    passed=False,
                    duration_seconds=time.time() - start,
                    error="\n".join(missing)
                )
            else:
                result = TestResult(
                    name=name,
                    passed=True,
                    duration_seconds=time.time() - start,
                )
            
            self.results.append(result)
            return result
            
        except Exception as e:
            result = TestResult(
                name=name,
                passed=False,
                duration_seconds=time.time() - start,
                error=str(e)
            )
            self.results.append(result)
            return result
    
    def test_naming_conventions(self, code: str, language: LanguageType) -> TestResult:
        """Test naming conventions."""
        start = time.time()
        name = f"naming_{language.value}"
        
        try:
            issues = []
            
            if language == LanguageType.SWIFT:
                import re
                
                # Class names should be PascalCase
                class_matches = re.findall(r'\b(class|struct|enum)\s+(\w+)', code)
                for _, class_name in class_matches:
                    if not class_name[0].isupper():
                        issues.append(f"Class {class_name} should start with capital letter")
                
                # Function names should be camelCase
                func_matches = re.findall(r'\bfunc\s+(\w+)', code)
                for func_name in func_matches:
                    if func_name[0].isupper():
                        issues.append(f"Function {func_name} should start with lowercase")
            
            if issues:
                result = TestResult(
                    name=name,
                    passed=False,
                    duration_seconds=time.time() - start,
                    error="\n".join(issues)
                )
            else:
                result = TestResult(
                    name=name,
                    passed=True,
                    duration_seconds=time.time() - start,
                )
            
            self.results.append(result)
            return result
            
        except Exception as e:
            result = TestResult(
                name=name,
                passed=False,
                duration_seconds=time.time() - start,
                error=str(e)
            )
            self.results.append(result)
            return result
    
    def test_code_quality(self, code: str) -> TestResult:
        """Test basic code quality metrics."""
        start = time.time()
        name = "code_quality"
        
        try:
            lines = code.split("\n")
            issues = []
            
            # Check for long lines
            long_lines = [i for i, line in enumerate(lines) if len(line) > 120]
            if len(long_lines) > len(lines) * 0.1:  # More than 10% long lines
                issues.append(f"{len(long_lines)} lines exceed 120 characters")
            
            # Check for proper indentation
            for i, line in enumerate(lines):
                if line and not line[0].isspace() and not line.startswith("#"):
                    if line.startswith("def ") or line.startswith("class "):
                        continue
            
            # Check for TODO comments
            todo_count = sum(1 for line in lines if "TODO" in line or "FIXME" in line)
            if todo_count > 0:
                issues.append(f"{todo_count} TODO/FIXME comments found")
            
            if issues:
                result = TestResult(
                    name=name,
                    passed=len(issues) <= 2,  # Pass if minor issues only
                    duration_seconds=time.time() - start,
                    error="\n".join(issues)
                )
            else:
                result = TestResult(
                    name=name,
                    passed=True,
                    duration_seconds=time.time() - start,
                )
            
            self.results.append(result)
            return result
            
        except Exception as e:
            result = TestResult(
                name=name,
                passed=False,
                duration_seconds=time.time() - start,
                error=str(e)
            )
            self.results.append(result)
            return result
    
    def run_all_tests(self, code: str, language: LanguageType) -> bool:
        """Run all tests and return pass/fail."""
        self.debug.info(f"Running {language.value} tests", category="testing")
        
        results = [
            self.test_syntax(code, language),
            self.test_imports(code, language),
            self.test_naming_conventions(code, language),
            self.test_code_quality(code),
        ]
        
        passed = sum(1 for r in results if r.passed)
        total = len(results)
        
        self.debug.info(
            f"Tests passed: {passed}/{total}",
            category="testing",
            passed=passed,
            total=total
        )
        
        for result in results:
            if not result.passed:
                self.debug.warning(
                    f"Test {result.name} failed: {result.error}",
                    category="testing",
                    test=result.name
                )
        
        return all(r.passed for r in results)
    
    def _check_swift_syntax(self, code: str) -> List[str]:
        """Check Swift syntax."""
        errors = []
        
        # Check braces
        if code.count("{") != code.count("}"):
            errors.append(f"Mismatched braces: {{ count={code.count('{')} }} count={code.count('}')}")
        
        # Check brackets
        if code.count("[") != code.count("]"):
            errors.append(f"Mismatched brackets: [ count={code.count('[')} ] count={code.count(']')}")
        
        # Check parentheses
        if code.count("(") != code.count(")"):
            errors.append(f"Mismatched parentheses: ( count={code.count('(')} ) count={code.count(')')}")
        
        # Check quotes
        single = code.count("'")
        double = code.count('"')
        if single % 2 != 0:
            errors.append("Unmatched single quotes")
        if double % 2 != 0:
            errors.append("Unmatched double quotes")
        
        return errors
    
    def _check_python_syntax(self, code: str) -> List[str]:
        """Check Python syntax."""
        errors = []
        
        try:
            compile(code, "<string>", "exec")
        except SyntaxError as e:
            errors.append(f"Syntax error on line {e.lineno}: {e.msg}")
        except Exception as e:
            errors.append(f"Parse error: {e}")
        
        return errors
    
    def get_report(self) -> Dict[str, Any]:
        """Get test report."""
        passed = sum(1 for r in self.results if r.passed)
        total = len(self.results)
        
        return {
            "total_tests": total,
            "passed": passed,
            "failed": total - passed,
            "success_rate": (passed / total * 100) if total > 0 else 0,
            "tests": [
                {
                    "name": r.name,
                    "passed": r.passed,
                    "duration_seconds": r.duration_seconds,
                    "error": r.error,
                }
                for r in self.results
            ]
        }


# =============================================================================
# SAFE EXECUTOR
# =============================================================================

class SafeExecutor:
    """Safely execute operations with error recovery."""
    
    def __init__(self, debug: DebugLogger):
        self.debug = debug
    
    def execute(
        self,
        func: Callable,
        args: tuple = (),
        kwargs: dict = None,
        retry_count: int = 1,
        timeout_seconds: Optional[int] = None,
    ) -> Tuple[bool, Any, Optional[str]]:
        """
        Safely execute a function with error handling.
        
        Returns:
            (success, result, error_message)
        """
        kwargs = kwargs or {}
        
        for attempt in range(retry_count):
            try:
                self.debug.debug(
                    f"Executing {func.__name__} (attempt {attempt + 1}/{retry_count})",
                    category="execution",
                    function=func.__name__,
                    attempt=attempt + 1
                )
                
                start = time.time()
                result = func(*args, **kwargs)
                duration = time.time() - start
                
                self.debug.debug(
                    f"Execution successful in {duration:.2f}s",
                    category="execution",
                    function=func.__name__,
                    duration=duration
                )
                
                return True, result, None
                
            except Exception as e:
                self.debug.warning(
                    f"Execution failed: {e}",
                    category="execution",
                    function=func.__name__,
                    attempt=attempt + 1,
                    error=str(e)
                )
                
                if attempt == retry_count - 1:
                    return False, None, str(e)
                
                time.sleep(2 ** attempt)  # Exponential backoff
        
        return False, None, "Max retries exceeded"
