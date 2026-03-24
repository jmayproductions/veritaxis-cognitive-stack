"""
Configuration for the Meta Framework auditor.
Defines scoring weights, thresholds, and audit rules.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional
from pathlib import Path

from meta_framework.exceptions import ConfigurationError


@dataclass
class CategoryWeight:
    """Weights for different audit categories."""
    architecture: float = 0.30
    failure_handling: float = 0.30
    extendability: float = 0.20
    risk_exposure: float = 0.20
    
    def __post_init__(self):
        """Validate weights sum to 1.0."""
        total = self.architecture + self.failure_handling + self.extendability + self.risk_exposure
        if abs(total - 1.0) > 0.01:
            raise ConfigurationError(f"Category weights must sum to 1.0, got {total}")
        
        # Validate individual weights are in valid range
        for weight in [self.architecture, self.failure_handling, self.extendability, self.risk_exposure]:
            if weight < 0.0 or weight > 1.0:
                raise ConfigurationError(f"Category weight must be between 0.0 and 1.0, got {weight}")


@dataclass
class ScoringThresholds:
    """Thresholds for different scoring aspects."""
    # Architecture clarity
    min_documentation_coverage: float = 0.70
    max_cyclomatic_complexity: int = 15
    max_function_length: int = 100
    max_nesting_depth: int = 4
    
    # Failure handling
    min_error_handling_coverage: float = 0.80
    min_logging_coverage: float = 0.70
    required_retry_mechanisms: bool = True
    required_circuit_breakers: bool = True
    
    # Extendability
    min_modularity_score: float = 0.70
    max_coupling_score: float = 0.30
    required_interfaces: bool = True
    required_plugin_system: bool = False
    
    # Risk exposure
    max_security_vulnerabilities: int = 0
    min_test_coverage: float = 0.80
    required_input_validation: bool = True
    required_rate_limiting: bool = True


@dataclass
class AuditRules:
    """Rules for what to audit and how."""
    # File patterns to include/exclude
    include_patterns: List[str] = field(default_factory=lambda: [
        "**/*.py",
        "**/*.js",
        "**/*.ts",
        "**/*.java",
        "**/*.go",
        "**/*.rs",
    ])
    exclude_patterns: List[str] = field(default_factory=lambda: [
        "**/node_modules/**",
        "**/.venv/**",
        "**/venv/**",
        "**/__pycache__/**",
        "**/.git/**",
        "**/dist/**",
        "**/build/**",
        "**/*.min.js",
        "**/*.test.*",
        "**/*_test.*",
    ])
    
    # Architecture checks
    check_imports: bool = True
    check_circular_dependencies: bool = True
    check_dead_code: bool = True
    check_code_duplication: bool = True
    
    # Failure handling checks
    check_exception_handling: bool = True
    check_timeout_handling: bool = True
    check_resource_cleanup: bool = True
    check_graceful_degradation: bool = True
    
    # Extendability checks
    check_interface_design: bool = True
    check_dependency_injection: bool = True
    check_configuration_management: bool = True
    check_api_versioning: bool = True
    
    # Risk checks
    check_security_patterns: bool = True
    check_authentication: bool = True
    check_authorization: bool = True
    check_data_validation: bool = True
    check_secrets_management: bool = True


@dataclass
class ReportConfig:
    """Configuration for report generation."""
    include_code_snippets: bool = True
    max_snippet_lines: int = 10
    include_metrics: bool = True
    include_graphs: bool = False
    format: str = "markdown"  # markdown, html, json, pdf
    honest_mode: bool = True  # Enable "adult in the room" honesty
    
    # Tone settings
    honesty_level: str = "direct"  # gentle, direct, brutal
    include_encouragement: bool = True
    include_warnings: bool = True


@dataclass
class AuditConfig:
    """Main configuration for system auditor."""
    # Paths
    project_root: Optional[Path] = None
    output_dir: Optional[Path] = None
    
    # Components
    category_weights: CategoryWeight = field(default_factory=CategoryWeight)
    scoring_thresholds: ScoringThresholds = field(default_factory=ScoringThresholds)
    audit_rules: AuditRules = field(default_factory=AuditRules)
    report_config: ReportConfig = field(default_factory=ReportConfig)
    
    # Behavior
    stop_on_critical: bool = False
    parallel_execution: bool = True
    max_workers: int = 4
    verbose: bool = False
    
    @classmethod
    def default(cls) -> "AuditConfig":
        """Create default configuration."""
        return cls()
    
    @classmethod
    def strict(cls) -> "AuditConfig":
        """Create strict configuration for enterprise systems."""
        config = cls()
        config.scoring_thresholds.min_documentation_coverage = 0.90
        config.scoring_thresholds.min_test_coverage = 0.90
        config.scoring_thresholds.max_cyclomatic_complexity = 10
        config.report_config.honesty_level = "brutal"
        return config
    
    @classmethod
    def lenient(cls) -> "AuditConfig":
        """Create lenient configuration for early-stage projects."""
        config = cls()
        config.scoring_thresholds.min_documentation_coverage = 0.50
        config.scoring_thresholds.min_test_coverage = 0.60
        config.scoring_thresholds.max_cyclomatic_complexity = 20
        config.report_config.honesty_level = "gentle"
        return config
    
    def to_dict(self) -> Dict:
        """Convert config to dictionary."""
        return {
            "project_root": str(self.project_root) if self.project_root else None,
            "output_dir": str(self.output_dir) if self.output_dir else None,
            "category_weights": {
                "architecture": self.category_weights.architecture,
                "failure_handling": self.category_weights.failure_handling,
                "extendability": self.category_weights.extendability,
                "risk_exposure": self.category_weights.risk_exposure,
            },
            "verbose": self.verbose,
            "honesty_level": self.report_config.honesty_level,
        }
