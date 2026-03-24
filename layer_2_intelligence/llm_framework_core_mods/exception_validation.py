"""
Exception Hierarchy Validation Framework
==========================================

CROSS-003: Verifies that all framework errors properly use the exception hierarchy.

This module provides utilities to:
1. Check if exceptions inherit from LLMFrameworkException
2. Validate exception attributes (error_code, module, context)
3. Audit module compliance with exception standards
4. Generate reports on exception usage patterns
"""

import ast
import inspect
from pathlib import Path
from typing import List, Dict, Set, Optional, Tuple
from enum import Enum


class ExceptionValidationType(Enum):
    """Types of exception validation checks."""
    INHERITS_FROM_BASE = "inherits_from_base"
    HAS_ERROR_CODE = "has_error_code"
    HAS_MODULE_FIELD = "has_module_field"
    USES_RAISE = "uses_raise"
    CATCHES_BASE = "catches_base"


class ExceptionAuditResult:
    """Result of exception hierarchy audit."""
    
    def __init__(self):
        self.total_exceptions: int = 0
        self.compliant_exceptions: int = 0
        self.non_compliant_exceptions: List[str] = []
        self.modules_with_issues: Dict[str, List[str]] = {}
        self.missing_error_codes: List[Tuple[str, str]] = []  # (module, exception)
        self.bare_raises: List[Tuple[str, int]] = []  # (file, line)
    
    def compliance_percentage(self) -> float:
        """Calculate compliance percentage."""
        if self.total_exceptions == 0:
            return 100.0
        return (self.compliant_exceptions / self.total_exceptions) * 100.0
    
    def to_dict(self) -> Dict[str, any]:
        """Convert to dictionary for reporting."""
        return {
            "total_exceptions": self.total_exceptions,
            "compliant_exceptions": self.compliant_exceptions,
            "non_compliant_exceptions": self.non_compliant_exceptions,
            "compliance_percentage": self.compliance_percentage(),
            "modules_with_issues": self.modules_with_issues,
            "missing_error_codes": self.missing_error_codes,
            "bare_raises": self.bare_raises,
        }


def validate_exception_inheritance(exception_class: type) -> bool:
    """
    CROSS-003: Check if exception inherits from LLMFrameworkException.
    
    Args:
        exception_class: Exception class to validate
    
    Returns:
        True if properly inherits from exception hierarchy
    """
    try:
        from core.exceptions import LLMFrameworkException
        return issubclass(exception_class, LLMFrameworkException)
    except (ImportError, TypeError):
        return False


def validate_exception_instance(exception: Exception) -> Dict[str, bool]:
    """
    CROSS-003: Validate exception instance has required fields.
    
    Args:
        exception: Exception instance to validate
    
    Returns:
        Dictionary with validation results
    """
    results = {
        "has_error_code": hasattr(exception, 'error_code'),
        "has_module": hasattr(exception, 'module'),
        "has_context": hasattr(exception, 'context'),
        "has_message": hasattr(exception, 'message'),
    }
    
    return results


def audit_module_exceptions(module_path: Path) -> ExceptionAuditResult:
    """
    CROSS-003: Audit all exception usage in a module.
    
    Args:
        module_path: Path to module file (.py file)
    
    Returns:
        Audit result with compliance information
    """
    result = ExceptionAuditResult()
    
    if not module_path.exists() or not module_path.suffix == '.py':
        return result
    
    try:
        with open(module_path, 'r', encoding='utf-8') as f:
            source = f.read()
        
        tree = ast.parse(source)
        
        # Find all exception class definitions
        for node in ast.walk(tree):
            if isinstance(node, ast.ClassDef):
                # Check if it's an exception class (inherits from Exception)
                is_exception = any(
                    (isinstance(base, ast.Name) and 'Error' in base.id)
                    or (isinstance(base, ast.Name) and 'Exception' in base.id)
                    for base in node.bases
                )
                
                if is_exception:
                    result.total_exceptions += 1
                    
                    # Check if inherits from LLMFrameworkException
                    has_proper_base = any(
                        (isinstance(base, ast.Name) and base.id == 'LLMFrameworkException')
                        or (isinstance(base, ast.Attribute) and base.attr == 'LLMFrameworkException')
                        for base in node.bases
                    )
                    
                    if has_proper_base:
                        result.compliant_exceptions += 1
                    else:
                        result.non_compliant_exceptions.append(node.name)
                        module_name = module_path.stem
                        if module_name not in result.modules_with_issues:
                            result.modules_with_issues[module_name] = []
                        result.modules_with_issues[module_name].append(node.name)
        
        # Find bare raises
        for node in ast.walk(tree):
            if isinstance(node, ast.Raise):
                if node.exc is None:
                    # This is a bare raise statement
                    result.bare_raises.append((str(module_path), node.lineno))
    
    except Exception:
        pass
    
    return result


def audit_framework_exceptions(framework_root: Path) -> ExceptionAuditResult:
    """
    CROSS-003: Audit all exceptions across entire framework.
    
    Args:
        framework_root: Root path of LLM framework
    
    Returns:
        Combined audit result
    """
    combined_result = ExceptionAuditResult()
    
    # Scan all Python files in framework
    for py_file in framework_root.rglob('*.py'):
        # Skip __pycache__ and test files for core audit
        if '__pycache__' in py_file.parts:
            continue
        
        module_result = audit_module_exceptions(py_file)
        
        # Combine results
        combined_result.total_exceptions += module_result.total_exceptions
        combined_result.compliant_exceptions += module_result.compliant_exceptions
        combined_result.non_compliant_exceptions.extend(module_result.non_compliant_exceptions)
        combined_result.modules_with_issues.update(module_result.modules_with_issues)
        combined_result.missing_error_codes.extend(module_result.missing_error_codes)
        combined_result.bare_raises.extend(module_result.bare_raises)
    
    return combined_result


def check_exception_usage_compliance(exception_instance: Exception) -> bool:
    """
    CROSS-003: Quick check if exception follows best practices.
    
    Args:
        exception_instance: Exception to check
    
    Returns:
        True if exception is properly structured
    """
    # Check inheritance
    from core.exceptions import LLMFrameworkException
    if not isinstance(exception_instance, LLMFrameworkException):
        return False
    
    # Check required fields
    required_fields = ['message', 'error_code', 'module']
    for field in required_fields:
        if not hasattr(exception_instance, field):
            return False
        if not getattr(exception_instance, field):
            return False  # Field is empty
    
    return True
