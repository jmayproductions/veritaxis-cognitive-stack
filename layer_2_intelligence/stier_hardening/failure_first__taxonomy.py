"""
Failure Taxonomy
================

Machine-readable ontology for deterministic failure classification.

Provides standardized failure categories, severity levels, and
blast radius classification for systematic failure handling.
"""

from dataclasses import dataclass
from typing import Dict, List, Optional
from enum import Enum


class FailureClass(Enum):
    """Top-level failure classes (mutually exclusive)."""
    INFRA = "infra"  # Infrastructure/network/hardware
    DEPENDENCY = "dependency"  # External service/API
    DATA = "data"  # Data quality/format/corruption
    LOGIC = "logic"  # Business logic/algorithm
    AGENT = "agent"  # Agent behavior/reasoning
    SECURITY = "security"  # Security/auth/injection
    HUMAN = "human"  # Human-in-loop/approval timeout


class Severity(Enum):
    """Standardized severity levels."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"
    EXISTENTIAL = "existential"


class BlastRadius(Enum):
    """Scope of failure impact."""
    LOCAL = "local"  # Single operation/request
    SYSTEM = "system"  # Single service/component
    MULTI_SYSTEM = "multi_system"  # Multiple services
    ORGANIZATION = "organization"  # Entire organization
    LEGAL = "legal"  # Legal/regulatory impact
    USER = "user"  # User-facing impact


class Detectability(Enum):
    """How easily a failure can be detected."""
    HIGH = "high"  # Immediately obvious
    MEDIUM = "medium"  # Detectable with monitoring
    LOW = "low"  # Silent failures


@dataclass
class TaxonomyEntry:
    """Single failure type in the taxonomy.
    
    Captures all required metadata for systematic failure handling.
    """
    name: str
    failure_class: FailureClass
    type: str
    severity: Severity
    blast_radius: BlastRadius
    reversibility: bool
    detectability: Detectability
    default_response: str
    owner: str
    detection_signals: List[str]
    recovery_strategies: List[str]
    escalation_threshold: str
    
    def to_dict(self) -> Dict:
        """Serialize to dictionary."""
        return {
            "name": self.name,
            "class": self.failure_class.value,
            "type": self.type,
            "severity": self.severity.value,
            "blast_radius": self.blast_radius.value,
            "reversibility": self.reversibility,
            "detectability": self.detectability.value,
            "default_response": self.default_response,
            "owner": self.owner,
            "detection_signals": self.detection_signals,
            "recovery_strategies": self.recovery_strategies,
            "escalation_threshold": self.escalation_threshold,
        }
    
    def risk_score(self) -> int:
        """Calculate risk score (1-25) based on severity, detectability, reversibility.
        
        Returns:
            Risk score (higher = riskier)
        """
        severity_scores = {
            Severity.LOW: 1,
            Severity.MEDIUM: 2,
            Severity.HIGH: 3,
            Severity.CRITICAL: 4,
            Severity.EXISTENTIAL: 5,
        }
        
        detectability_penalty = {
            Detectability.HIGH: 0,
            Detectability.MEDIUM: 1,
            Detectability.LOW: 2,
        }
        
        base_score = severity_scores[self.severity]
        detection_penalty = detectability_penalty[self.detectability]
        reversibility_penalty = 0 if self.reversibility else 2
        
        return base_score + detection_penalty + reversibility_penalty


class FailureTaxonomy:
    """Registry of failure types organized by class.
    
    Example:
        ```python
        taxonomy = FailureTaxonomy()
        
        # Register failure types
        taxonomy.register(TaxonomyEntry(
            name="provider_timeout",
            failure_class=FailureClass.DEPENDENCY,
            type="timeout",
            severity=Severity.MEDIUM,
            blast_radius=BlastRadius.LOCAL,
            reversibility=True,
            detectability=Detectability.HIGH,
            default_response="retry_with_backoff",
            owner="infrastructure",
            detection_signals=["timeout_error", "http_504"],
            recovery_strategies=["retry", "failover"],
            escalation_threshold="3_failures",
        ))
        
        # Lookup
        entry = taxonomy.get("provider_timeout")
        ```
    """
    
    def __init__(self):
        """Initialize empty taxonomy."""
        self.entries: Dict[str, TaxonomyEntry] = {}
        self.by_class: Dict[FailureClass, List[TaxonomyEntry]] = {
            fc: [] for fc in FailureClass
        }
    
    def register(self, entry: TaxonomyEntry) -> None:
        """Register a failure type.
        
        Args:
            entry: Taxonomy entry to register
        """
        self.entries[entry.name] = entry
        self.by_class[entry.failure_class].append(entry)
    
    def get(self, name: str) -> Optional[TaxonomyEntry]:
        """Get failure entry by name.
        
        Args:
            name: Failure type name
        
        Returns:
            TaxonomyEntry if found, None otherwise
        """
        return self.entries.get(name)
    
    def get_by_class(self, failure_class: FailureClass) -> List[TaxonomyEntry]:
        """Get all failures in a class.
        
        Args:
            failure_class: Failure class to filter by
        
        Returns:
            List of entries in that class
        """
        return self.by_class[failure_class]
    
    def get_by_severity(self, severity: Severity) -> List[TaxonomyEntry]:
        """Get all failures of a severity level.
        
        Args:
            severity: Severity to filter by
        
        Returns:
            List of entries with that severity
        """
        return [e for e in self.entries.values() if e.severity == severity]
    
    def get_critical_failures(self) -> List[TaxonomyEntry]:
        """Get all critical and existential failures.
        
        Returns:
            List of high-severity entries
        """
        return [
            e for e in self.entries.values() 
            if e.severity in (Severity.CRITICAL, Severity.EXISTENTIAL)
        ]


# Default taxonomy entries
DEFAULT_TAXONOMY = FailureTaxonomy()

# Infrastructure failures
DEFAULT_TAXONOMY.register(TaxonomyEntry(
    name="provider_timeout",
    failure_class=FailureClass.INFRA,
    type="timeout",
    severity=Severity.MEDIUM,
    blast_radius=BlastRadius.LOCAL,
    reversibility=True,
    detectability=Detectability.HIGH,
    default_response="retry_with_backoff",
    owner="infrastructure",
    detection_signals=["timeout_error", "http_504"],
    recovery_strategies=["retry", "failover"],
    escalation_threshold="3_failures",
))

DEFAULT_TAXONOMY.register(TaxonomyEntry(
    name="rate_limit_exceeded",
    failure_class=FailureClass.DEPENDENCY,
    type="rate_limit",
    severity=Severity.MEDIUM,
    blast_radius=BlastRadius.SYSTEM,
    reversibility=True,
    detectability=Detectability.HIGH,
    default_response="exponential_backoff",
    owner="provider_integration",
    detection_signals=["http_429", "rate_limit_error"],
    recovery_strategies=["backoff", "queue", "failover"],
    escalation_threshold="sustained_5min",
))

# Data failures
DEFAULT_TAXONOMY.register(TaxonomyEntry(
    name="hallucination_detected",
    failure_class=FailureClass.AGENT,
    type="output_quality",
    severity=Severity.HIGH,
    blast_radius=BlastRadius.USER,
    reversibility=True,
    detectability=Detectability.MEDIUM,
    default_response="abstain",
    owner="agent_supervision",
    detection_signals=["low_grounding_score", "contradiction_detected"],
    recovery_strategies=["abstain", "retry_with_grounding", "escalate"],
    escalation_threshold="immediate",
))

# Security failures
DEFAULT_TAXONOMY.register(TaxonomyEntry(
    name="prompt_injection_detected",
    failure_class=FailureClass.SECURITY,
    type="attack",
    severity=Severity.CRITICAL,
    blast_radius=BlastRadius.ORGANIZATION,
    reversibility=False,
    detectability=Detectability.HIGH,
    default_response="block",
    owner="security",
    detection_signals=["injection_pattern", "malicious_input"],
    recovery_strategies=["block", "sanitize", "alert_security"],
    escalation_threshold="immediate",
))


__all__ = [
    'FailureClass',
    'Severity',
    'BlastRadius',
    'Detectability',
    'TaxonomyEntry',
    'FailureTaxonomy',
    'DEFAULT_TAXONOMY',
]
