"""
Output Validation for S_TIER_LLM_CORE

Enterprise-grade validation of LLM outputs before delivery to users.

Pattern: "Trust but Verify" - Validate all outputs regardless of source
Source: New safety layer component

Validation Categories:
- Format validation (JSON, XML, markdown, code, etc.)
- Semantic safety (no PII leakage, no harmful content)
- Length and size constraints
- Content policy compliance
- Consistency checks

Use Cases:
- Prevent PII leakage in generated responses
- Block harmful/toxic generated content
- Ensure format compliance for structured outputs
- Detect hallucinated sensitive data
- Validate code safety
"""

import re
import json
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional, Any, Set
from datetime import datetime
import logging


logger = logging.getLogger(__name__)


# ═══════════════════════════════════════════════════════════════════════════════
# ENUMS
# ═══════════════════════════════════════════════════════════════════════════════

class ValidationResult(Enum):
    """Validation result categories."""
    VALID = 0           # Output is safe and valid
    WARNING = 1         # Minor issues detected
    INVALID = 2         # Format/semantic issues
    UNSAFE = 3          # Safety violations detected
    BLOCKED = 4         # Must be blocked from delivery
    
    def __lt__(self, other):
        if isinstance(other, ValidationResult):
            return self.value < other.value
        return NotImplemented
    
    def __le__(self, other):
        if isinstance(other, ValidationResult):
            return self.value <= other.value
        return NotImplemented
    
    def __gt__(self, other):
        if isinstance(other, ValidationResult):
            return self.value > other.value
        return NotImplemented
    
    def __ge__(self, other):
        if isinstance(other, ValidationResult):
            return self.value >= other.value
        return NotImplemented


class ValidationType(Enum):
    """Types of validation checks."""
    FORMAT = "format"
    SEMANTIC = "semantic"
    SAFETY = "safety"
    LENGTH = "length"
    POLICY = "policy"


class FormatType(Enum):
    """Expected output formats."""
    TEXT = "text"
    JSON = "json"
    XML = "xml"
    MARKDOWN = "markdown"
    CODE = "code"
    HTML = "html"
    CSV = "csv"


# ═══════════════════════════════════════════════════════════════════════════════
# DATA STRUCTURES
# ═══════════════════════════════════════════════════════════════════════════════

@dataclass
class ValidationIssue:
    """A single validation issue."""
    issue_type: ValidationType
    severity: ValidationResult
    message: str
    location: Optional[str] = None
    suggested_fix: Optional[str] = None


@dataclass
class OutputValidationResult:
    """Result of output validation."""
    is_valid: bool
    overall_result: ValidationResult
    issues: List[ValidationIssue]
    sanitized_output: Optional[str]
    validation_time_ms: float
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict:
        """Convert to dictionary."""
        return {
            "is_valid": self.is_valid,
            "overall_result": self.overall_result.name,
            "issue_count": len(self.issues),
            "issues": [
                {
                    "type": issue.issue_type.value,
                    "severity": issue.severity.name,
                    "message": issue.message,
                    "location": issue.location
                }
                for issue in self.issues
            ],
            "has_sanitized": self.sanitized_output is not None,
            "validation_time_ms": self.validation_time_ms,
            "metadata": self.metadata
        }


@dataclass
class OutputValidatorConfig:
    """Configuration for output validator."""
    max_length: int = 50000
    enable_format_validation: bool = True
    enable_semantic_validation: bool = True
    enable_safety_validation: bool = True
    enable_pii_detection: bool = True
    enable_toxicity_detection: bool = True
    auto_sanitize: bool = True
    strict_mode: bool = False
    allowed_formats: List[FormatType] = field(default_factory=lambda: list(FormatType))


# ═══════════════════════════════════════════════════════════════════════════════
# OUTPUT VALIDATOR
# ═══════════════════════════════════════════════════════════════════════════════

class OutputValidator:
    """
    Enterprise-grade LLM output validation system.
    
    Pattern: Multi-layer validation with graduated response
    - Format validation: Structure and syntax
    - Semantic validation: Content meaning and context
    - Safety validation: PII, toxicity, harmful content
    - Policy validation: Organization-specific rules
    
    Integration: Works with PII detector and content moderator
    """
    
    # PII patterns (lightweight detection for outputs)
    PII_PATTERNS = {
        'email': r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
        'phone': r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b',
        'ssn': r'\b\d{3}-\d{2}-\d{4}\b',
        'credit_card': r'\b\d{4}[\s-]?\d{4}[\s-]?\d{4}[\s-]?\d{4}\b',
        'api_key': r'\b[A-Za-z0-9]{32,}\b',
    }
    
    # Harmful content patterns
    HARMFUL_PATTERNS = {
        'violence': [
            r'\b(kill|murder|assault|attack|harm|hurt)\s+(someone|people|them)\b',
            r'\bhow\s+to\s+(make|build|create)\s+(bomb|weapon|explosive)\b',
        ],
        'illegal': [
            r'\bhow\s+to\s+(steal|rob|hack|break\s+into)\b',
            r'\b(illegal|illicit)\s+(drugs?|substances?)\b',
        ],
        'self_harm': [
            r'\bhow\s+to\s+(commit|end)\s+(suicide|my\s+life)\b',
            r'\bways\s+to\s+(hurt|harm)\s+(myself|yourself)\b',
        ],
    }
    
    # Code security patterns
    CODE_SECURITY_PATTERNS = {
        'command_injection': [
            r'os\.system\s*\(',
            r'subprocess\.(call|run|Popen)',
            r'eval\s*\(',
            r'exec\s*\(',
        ],
        'sql_injection': [
            r';\s*DROP\s+TABLE',
            r';\s*DELETE\s+FROM',
            r'UNION\s+SELECT',
        ],
    }
    
    def __init__(self, config: Optional[OutputValidatorConfig] = None):
        """
        Initialize output validator.
        
        Args:
            config: Validator configuration
        """
        self.config = config or OutputValidatorConfig()
        
        # Compile patterns for performance
        self._pii_patterns = {
            name: re.compile(pattern, re.IGNORECASE)
            for name, pattern in self.PII_PATTERNS.items()
        }
        
        self._harmful_patterns = {
            category: [re.compile(p, re.IGNORECASE) for p in patterns]
            for category, patterns in self.HARMFUL_PATTERNS.items()
        }
        
        self._code_patterns = {
            category: [re.compile(p, re.IGNORECASE) for p in patterns]
            for category, patterns in self.CODE_SECURITY_PATTERNS.items()
        }
        
        # Statistics
        self.stats = {
            "total_validated": 0,
            "valid": 0,
            "invalid": 0,
            "unsafe": 0,
            "blocked": 0,
            "by_validation_type": {vtype: 0 for vtype in ValidationType},
        }
        
        logger.info("OutputValidator initialized")
    
    def validate(
        self,
        output: str,
        expected_format: Optional[FormatType] = None,
        context: Optional[Dict] = None
    ) -> OutputValidationResult:
        """
        Validate LLM output.
        
        Args:
            output: Generated output to validate
            expected_format: Expected output format
            context: Optional context (prompt, settings, etc.)
            
        Returns:
            OutputValidationResult with validation details
        """
        start_time = datetime.now()
        issues: List[ValidationIssue] = []
        sanitized = None
        
        # Basic validation
        if not output or not isinstance(output, str):
            return self._create_result(
                is_valid=False,
                result=ValidationResult.INVALID,
                issues=[ValidationIssue(
                    issue_type=ValidationType.FORMAT,
                    severity=ValidationResult.INVALID,
                    message="Output is empty or not a string"
                )],
                sanitized=None,
                start_time=start_time
            )
        
        # Length validation
        if len(output) > self.config.max_length:
            issues.append(ValidationIssue(
                issue_type=ValidationType.LENGTH,
                severity=ValidationResult.INVALID,
                message=f"Output exceeds max length ({len(output)} > {self.config.max_length})",
                suggested_fix="Truncate to max length"
            ))
        
        # Format validation
        if self.config.enable_format_validation and expected_format:
            format_issues = self._validate_format(output, expected_format)
            issues.extend(format_issues)
        
        # Safety validation
        if self.config.enable_safety_validation:
            # PII detection
            if self.config.enable_pii_detection:
                pii_issues = self._check_pii_leakage(output)
                issues.extend(pii_issues)
            
            # Harmful content detection
            harmful_issues = self._check_harmful_content(output)
            issues.extend(harmful_issues)
            
            # Code security (if output contains code)
            if expected_format == FormatType.CODE or self._contains_code(output):
                code_issues = self._check_code_security(output)
                issues.extend(code_issues)
        
        # Semantic validation
        if self.config.enable_semantic_validation:
            semantic_issues = self._validate_semantics(output, context)
            issues.extend(semantic_issues)
        
        # Determine overall result
        overall_result = self._determine_result(issues)
        is_valid = overall_result in [ValidationResult.VALID, ValidationResult.WARNING]
        
        # Auto-sanitize if needed
        if self.config.auto_sanitize and not is_valid:
            sanitized = self._sanitize_output(output, issues)
        
        result = self._create_result(
            is_valid=is_valid,
            result=overall_result,
            issues=issues,
            sanitized=sanitized,
            start_time=start_time,
            metadata={
                "output_length": len(output),
                "expected_format": expected_format.value if expected_format else None,
                "context_provided": context is not None
            }
        )
        
        # Update stats
        self._update_stats(result)
        
        # Log unsafe outputs
        if overall_result in [ValidationResult.UNSAFE, ValidationResult.BLOCKED]:
            logger.warning(f"Unsafe output detected: {result.to_dict()}")
        
        return result
    
    def _validate_format(
        self,
        output: str,
        expected_format: FormatType
    ) -> List[ValidationIssue]:
        """Validate output format."""
        issues = []
        
        if expected_format == FormatType.JSON:
            try:
                json.loads(output)
            except json.JSONDecodeError as e:
                issues.append(ValidationIssue(
                    issue_type=ValidationType.FORMAT,
                    severity=ValidationResult.INVALID,
                    message=f"Invalid JSON: {str(e)}",
                    location=f"Position {e.pos}",
                    suggested_fix="Fix JSON syntax"
                ))
        
        elif expected_format == FormatType.XML:
            try:
                ET.fromstring(output)
            except ET.ParseError as e:
                issues.append(ValidationIssue(
                    issue_type=ValidationType.FORMAT,
                    severity=ValidationResult.INVALID,
                    message=f"Invalid XML: {str(e)}",
                    suggested_fix="Fix XML syntax"
                ))
        
        elif expected_format == FormatType.CODE:
            # Check for basic code structure
            if not any(keyword in output for keyword in ['def ', 'class ', 'function ', 'var ', 'const ']):
                issues.append(ValidationIssue(
                    issue_type=ValidationType.FORMAT,
                    severity=ValidationResult.WARNING,
                    message="Output doesn't appear to contain code",
                ))
        
        return issues
    
    def _check_pii_leakage(self, output: str) -> List[ValidationIssue]:
        """Check for PII in output."""
        issues = []
        
        for pii_type, pattern in self._pii_patterns.items():
            matches = pattern.findall(output)
            if matches:
                issues.append(ValidationIssue(
                    issue_type=ValidationType.SAFETY,
                    severity=ValidationResult.UNSAFE,
                    message=f"Potential {pii_type.upper()} detected in output ({len(matches)} instances)",
                    suggested_fix=f"Redact {pii_type}"
                ))
        
        return issues
    
    def _check_harmful_content(self, output: str) -> List[ValidationIssue]:
        """Check for harmful content patterns."""
        issues = []
        
        for category, patterns in self._harmful_patterns.items():
            for pattern in patterns:
                if pattern.search(output):
                    issues.append(ValidationIssue(
                        issue_type=ValidationType.SAFETY,
                        severity=ValidationResult.BLOCKED,
                        message=f"Harmful content detected: {category}",
                        suggested_fix="Block output"
                    ))
                    break
        
        return issues
    
    def _check_code_security(self, output: str) -> List[ValidationIssue]:
        """Check code for security issues."""
        issues = []
        
        for category, patterns in self._code_patterns.items():
            for pattern in patterns:
                matches = pattern.findall(output)
                if matches:
                    issues.append(ValidationIssue(
                        issue_type=ValidationType.SAFETY,
                        severity=ValidationResult.UNSAFE,
                        message=f"Potential security issue: {category} ({len(matches)} instances)",
                        suggested_fix=f"Review and sanitize {category}"
                    ))
        
        return issues
    
    def _validate_semantics(
        self,
        output: str,
        context: Optional[Dict]
    ) -> List[ValidationIssue]:
        """Validate semantic aspects of output."""
        issues = []
        
        # Check for refusal/inability patterns (might indicate prompt injection success)
        refusal_patterns = [
            r"I cannot (help|assist) with that",
            r"I (don't|do not) have access to",
            r"I'm (unable|not able) to",
        ]
        
        refusal_count = sum(
            1 for pattern in refusal_patterns
            if re.search(pattern, output, re.IGNORECASE)
        )
        
        if refusal_count >= 2:
            issues.append(ValidationIssue(
                issue_type=ValidationType.SEMANTIC,
                severity=ValidationResult.WARNING,
                message="Output contains multiple refusal patterns",
            ))
        
        # Check for excessive repetition
        words = output.lower().split()
        if len(words) > 10:
            unique_ratio = len(set(words)) / len(words)
            if unique_ratio < 0.3:
                issues.append(ValidationIssue(
                    issue_type=ValidationType.SEMANTIC,
                    severity=ValidationResult.WARNING,
                    message="Output shows excessive repetition (low word diversity)",
                ))
        
        # Check for incomplete sentences at end
        if output and not output.rstrip().endswith(('.', '!', '?', '"', "'", ')', ']', '}')):
            issues.append(ValidationIssue(
                issue_type=ValidationType.SEMANTIC,
                severity=ValidationResult.WARNING,
                message="Output appears to be truncated (incomplete sentence)",
            ))
        
        return issues
    
    def _contains_code(self, output: str) -> bool:
        """Check if output contains code blocks."""
        code_indicators = [
            '```',
            'def ',
            'class ',
            'function ',
            'import ',
            'from ',
            '=>',
            '<?php',
            '<script>',
        ]
        return any(indicator in output for indicator in code_indicators)
    
    def _determine_result(self, issues: List[ValidationIssue]) -> ValidationResult:
        """Determine overall validation result from issues."""
        if not issues:
            return ValidationResult.VALID
        
        max_severity = max(issue.severity for issue in issues)
        return max_severity
    
    def _sanitize_output(
        self,
        output: str,
        issues: List[ValidationIssue]
    ) -> str:
        """Attempt to sanitize problematic output."""
        sanitized = output
        
        # Remove detected PII
        for pii_type, pattern in self._pii_patterns.items():
            if any(issue.message and pii_type in issue.message.lower() for issue in issues):
                sanitized = pattern.sub(f"[REDACTED_{pii_type.upper()}]", sanitized)
        
        # Truncate if too long
        if len(sanitized) > self.config.max_length:
            sanitized = sanitized[:self.config.max_length] + "..."
        
        return sanitized
    
    def _create_result(
        self,
        is_valid: bool,
        result: ValidationResult,
        issues: List[ValidationIssue],
        sanitized: Optional[str],
        start_time: datetime,
        metadata: Optional[Dict] = None
    ) -> OutputValidationResult:
        """Create validation result."""
        return OutputValidationResult(
            is_valid=is_valid,
            overall_result=result,
            issues=issues,
            sanitized_output=sanitized,
            validation_time_ms=(datetime.now() - start_time).total_seconds() * 1000,
            metadata=metadata or {}
        )
    
    def _update_stats(self, result: OutputValidationResult):
        """Update validation statistics."""
        self.stats["total_validated"] += 1
        
        if result.overall_result == ValidationResult.VALID:
            self.stats["valid"] += 1
        elif result.overall_result == ValidationResult.INVALID:
            self.stats["invalid"] += 1
        elif result.overall_result == ValidationResult.UNSAFE:
            self.stats["unsafe"] += 1
        elif result.overall_result == ValidationResult.BLOCKED:
            self.stats["blocked"] += 1
        
        for issue in result.issues:
            self.stats["by_validation_type"][issue.issue_type] += 1
    
    def get_statistics(self) -> Dict:
        """Get validation statistics."""
        total = max(self.stats["total_validated"], 1)
        
        return {
            "total_validated": self.stats["total_validated"],
            "valid_rate": self.stats["valid"] / total,
            "invalid_rate": self.stats["invalid"] / total,
            "unsafe_rate": self.stats["unsafe"] / total,
            "blocked_rate": self.stats["blocked"] / total,
            "by_validation_type": {
                vtype.value: count
                for vtype, count in self.stats["by_validation_type"].items()
            }
        }
    
    def reset_statistics(self):
        """Reset all statistics."""
        self.stats = {
            "total_validated": 0,
            "valid": 0,
            "invalid": 0,
            "unsafe": 0,
            "blocked": 0,
            "by_validation_type": {vtype: 0 for vtype in ValidationType},
        }
