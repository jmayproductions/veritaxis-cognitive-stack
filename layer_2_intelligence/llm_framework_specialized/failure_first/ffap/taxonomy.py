"""
Failure Taxonomy System
Section 1 - Machine-readable ontology for deterministic failure classification.
"""

import yaml
from typing import Dict, Any, Optional, List
from pathlib import Path
from dataclasses import dataclass
from enum import Enum


class FailureClass(Enum):
    """Top-level failure classes (mutually exclusive)."""

    INFRA = "infra"
    DEPENDENCY = "dependency"
    DATA = "data"
    LOGIC = "logic"
    AGENT = "agent"
    SECURITY = "security"
    HUMAN = "human"


class Severity(Enum):
    """Standardized severity levels."""

    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"
    EXISTENTIAL = "existential"


class BlastRadius(Enum):
    """Scope of failure impact."""

    LOCAL = "local"
    SYSTEM = "system"
    MULTI_SYSTEM = "multi_system"
    ORGANIZATION = "organization"
    LEGAL = "legal"
    USER = "user"


class Detectability(Enum):
    """How easily a failure can be detected."""

    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


@dataclass
class TaxonomyEntry:
    """
    Single failure type in the taxonomy.
    All required fields per Section 1.2.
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

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary representation."""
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
        """
        Calculate risk score (1-25) based on severity, detectability, and reversibility.
        Higher score = higher risk.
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


class TaxonomyLoader:
    """
    Loads failure taxonomy from YAML files.
    Validates completeness and consistency.
    """

    def __init__(self, taxonomy_path: Optional[str] = None):
        if taxonomy_path:
            self.taxonomy_path = Path(taxonomy_path)
        else:
            # Default to package location
            self.taxonomy_path = Path(__file__).parent.parent / "failure_taxonomy.yaml"

        self.taxonomy: Dict[str, Dict[str, TaxonomyEntry]] = {}
        self.severity_scale: Dict[str, Any] = {}
        self.ownership_map: Dict[str, Any] = {}

    def load(self) -> None:
        """Load all taxonomy files."""
        self._load_taxonomy()
        self._load_severity_scale()
        self._load_ownership_map()

    def _load_taxonomy(self) -> None:
        """Load failure taxonomy from YAML."""
        with open(self.taxonomy_path, "r") as f:
            data = yaml.safe_load(f)

        # Parse each failure class
        for failure_class in FailureClass:
            class_name = failure_class.value
            if class_name not in data:
                continue

            class_failures = data[class_name]
            self.taxonomy[class_name] = {}

            for failure_name, failure_data in class_failures.items():
                entry = TaxonomyEntry(
                    name=failure_name,
                    failure_class=failure_class,
                    type=failure_data.get("type", ""),
                    severity=Severity(failure_data.get("severity", "medium")),
                    blast_radius=BlastRadius(failure_data.get("blast_radius", "local")),
                    reversibility=failure_data.get("reversibility", True),
                    detectability=Detectability(failure_data.get("detectability", "medium")),
                    default_response=failure_data.get("default_response", "soft_fail"),
                    owner=failure_data.get("owner", "engineering_team"),
                    detection_signals=failure_data.get("detection_signals", []),
                    recovery_strategies=failure_data.get("recovery_strategies", []),
                    escalation_threshold=failure_data.get("escalation_threshold", "immediate"),
                )

                self.taxonomy[class_name][failure_name] = entry

    def _load_severity_scale(self) -> None:
        """Load severity scale definitions."""
        severity_path = self.taxonomy_path.parent / "severity_scale.yaml"
        with open(severity_path, "r") as f:
            self.severity_scale = yaml.safe_load(f)

    def _load_ownership_map(self) -> None:
        """Load team ownership map."""
        ownership_path = self.taxonomy_path.parent / "ownership_map.yaml"
        with open(ownership_path, "r") as f:
            self.ownership_map = yaml.safe_load(f)

    def get_failure(self, failure_class: str, failure_name: str) -> Optional[TaxonomyEntry]:
        """
        Retrieve specific failure from taxonomy.

        Args:
            failure_class: Class of failure (e.g., 'infra', 'agent')
            failure_name: Specific failure name (e.g., 'cpu_exhaustion')

        Returns:
            TaxonomyEntry or None if not found
        """
        class_failures = self.taxonomy.get(failure_class, {})
        return class_failures.get(failure_name)

    def find_failures_by_owner(self, owner: str) -> List[TaxonomyEntry]:
        """Find all failures owned by a specific team."""
        results = []
        for class_failures in self.taxonomy.values():
            for entry in class_failures.values():
                if entry.owner == owner:
                    results.append(entry)
        return results

    def find_failures_by_severity(self, severity: Severity) -> List[TaxonomyEntry]:
        """Find all failures of a specific severity."""
        results = []
        for class_failures in self.taxonomy.values():
            for entry in class_failures.values():
                if entry.severity == severity:
                    results.append(entry)
        return results

    def get_all_failures(self) -> List[TaxonomyEntry]:
        """Get all failures in taxonomy."""
        results = []
        for class_failures in self.taxonomy.values():
            results.extend(class_failures.values())
        return results

    def get_team_contact(self, team_name: str) -> Optional[Dict[str, Any]]:
        """Get contact information for a team."""
        teams = self.ownership_map.get("teams", {})
        return teams.get(team_name)


class TaxonomyValidator:
    """
    Validates taxonomy entries against schema requirements.
    Enforces Section 1.2 rules.
    """

    REQUIRED_FIELDS = [
        "class",
        "type",
        "severity",
        "blast_radius",
        "reversibility",
        "detectability",
        "default_response",
        "owner",
    ]

    def __init__(self, loader: TaxonomyLoader):
        self.loader = loader

    def validate_entry(self, entry: TaxonomyEntry) -> tuple[bool, List[str]]:
        """
        Validate a single taxonomy entry.

        Returns:
            (is_valid, list_of_errors)
        """
        errors = []

        # Check completeness
        if not entry.name:
            errors.append("Missing failure name")
        if not entry.type:
            errors.append("Missing type")
        if not entry.owner:
            errors.append("Missing owner")

        # Check consistency: severity vs blast_radius
        if entry.blast_radius in [BlastRadius.ORGANIZATION, BlastRadius.LEGAL]:
            if entry.severity not in [Severity.CRITICAL, Severity.EXISTENTIAL]:
                errors.append(
                    f"Blast radius '{entry.blast_radius.value}' requires CRITICAL or EXISTENTIAL severity"
                )

        if entry.severity == Severity.EXISTENTIAL:
            if entry.blast_radius not in [BlastRadius.ORGANIZATION, BlastRadius.LEGAL]:
                errors.append("EXISTENTIAL severity requires ORGANIZATION or LEGAL blast radius")

        # Check response appropriateness
        if entry.severity == Severity.EXISTENTIAL:
            if entry.default_response not in ["immediate_isolation", "immediate_escalation"]:
                errors.append("EXISTENTIAL severity requires immediate isolation or escalation")

        if not entry.reversibility:
            if entry.default_response == "soft_fail":
                errors.append("Non-reversible failures should not use soft_fail response")

        # Check security special handling
        if entry.failure_class == FailureClass.SECURITY:
            if entry.default_response not in ["immediate_isolation", "immediate_escalation", "reject_and_log"]:
                errors.append("Security failures require immediate response")

        # Check owner exists in ownership map
        teams = self.loader.ownership_map.get("teams", {})
        if entry.owner not in teams:
            errors.append(f"Owner '{entry.owner}' not found in ownership_map.yaml")

        # Quality checks (warnings, not blockers)
        if entry.severity in [Severity.HIGH, Severity.CRITICAL, Severity.EXISTENTIAL]:
            if len(entry.recovery_strategies) < 2:
                errors.append(f"WARNING: {entry.severity.value} severity should have multiple recovery strategies")

        if not entry.detection_signals:
            errors.append("WARNING: No detection signals defined")

        return len(errors) == 0, errors

    def validate_all(self) -> tuple[bool, Dict[str, List[str]]]:
        """
        Validate entire taxonomy.

        Returns:
            (is_valid, dict of errors by failure name)
        """
        all_errors = {}
        all_valid = True

        for entry in self.loader.get_all_failures():
            is_valid, errors = self.validate_entry(entry)
            if not is_valid or errors:
                all_errors[entry.name] = errors
                if not is_valid:
                    all_valid = False

        return all_valid, all_errors


class FailureClassifier:
    """
    Classifies runtime failures into taxonomy entries.
    Enables deterministic routing and recovery.
    """

    def __init__(self, loader: TaxonomyLoader):
        self.loader = loader

    def classify(self, error: Exception, context: Optional[Dict[str, Any]] = None) -> Optional[TaxonomyEntry]:
        """
        Classify an exception into a taxonomy entry.

        Args:
            error: The exception to classify
            context: Additional context (metrics, signals, etc.)

        Returns:
            Matching TaxonomyEntry or None
        """
        context = context or {}

        # Try to match by exception type first
        error_type = type(error).__name__

        # Common Python exceptions to taxonomy mapping
        mappings = {
            "MemoryError": ("infra", "memory_leak"),
            "OSError": ("infra", "disk_full"),
            "TimeoutError": ("dependency", "api_timeout"),
            "ConnectionError": ("dependency", "service_unavailable"),
            "PermissionError": ("security", "privilege_escalation"),
            "ValueError": ("logic", "invalid_state_transition"),
            "ZeroDivisionError": ("logic", "division_by_zero"),
            "RecursionError": ("agent", "runaway_recursion"),
        }

        if error_type in mappings:
            failure_class, failure_name = mappings[error_type]
            entry = self.loader.get_failure(failure_class, failure_name)
            if entry:
                return entry

        # Try to match by context signals
        if context:
            entry = self._classify_by_signals(context)
            if entry:
                return entry

        # Unknown failure
        return None

    def _classify_by_signals(self, context: Dict[str, Any]) -> Optional[TaxonomyEntry]:
        """
        Classify by matching detection signals in context.
        This is a simplified version - real implementation would be more sophisticated.
        """
        for entry in self.loader.get_all_failures():
            # Check if any detection signal matches context
            for signal in entry.detection_signals:
                # Simple keyword matching - real implementation would parse expressions
                if any(keyword in signal.lower() for keyword in context.keys()):
                    return entry

        return None

    def classify_by_name(self, failure_class: str, failure_name: str) -> Optional[TaxonomyEntry]:
        """
        Direct classification by known failure class and name.
        Use this when failure is explicitly identified.
        """
        return self.loader.get_failure(failure_class, failure_name)


# Global taxonomy instance (lazy loaded)
_taxonomy_loader: Optional[TaxonomyLoader] = None


def get_taxonomy() -> TaxonomyLoader:
    """Get global taxonomy loader instance."""
    global _taxonomy_loader
    if _taxonomy_loader is None:
        _taxonomy_loader = TaxonomyLoader()
        _taxonomy_loader.load()
    return _taxonomy_loader
