"""
PatternExtractor - Learning Without Training
=============================================

Extracts patterns from memory, not weights from gradients.
Outputs rules that modify runtime policies, confidence aggregation,
and adversarial aggressiveness.
"""

from dataclasses import dataclass, field
from typing import Dict, Any, Optional, List, Set, TYPE_CHECKING
from datetime import datetime
from enum import Enum
import statistics

if TYPE_CHECKING:
    from .decision_memory import DecisionMemory
    from .failure_memory import FailureMemory
    from .confidence_outcomes import ConfidenceOutcomeStore
    from .override_log import OverrideLog
    from .vulnerability_registry import VulnerabilityRegistry


class PatternType(Enum):
    """Types of extracted patterns."""
    OVERCONFIDENCE = "overconfidence"
    REPEATED_FAILURE = "repeated_failure"
    ESCALATION_BLINDSPOT = "escalation_blindspot"
    DOMAIN_WEAKNESS = "domain_weakness"
    TEMPORAL_DECAY_MISS = "temporal_decay_miss"
    OVERRIDE_CLUSTER = "override_cluster"
    VULNERABILITY_PATTERN = "vulnerability_pattern"


class PatternSeverity(Enum):
    """Pattern severity."""
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"


@dataclass
class Pattern:
    """An extracted pattern."""
    pattern_id: str
    pattern_type: PatternType
    description: str
    
    # Evidence
    evidence_count: int = 0
    confidence: float = 0.0  # How confident we are in the pattern
    first_observed: datetime = field(default_factory=datetime.utcnow)
    last_observed: datetime = field(default_factory=datetime.utcnow)
    
    # Scope
    affected_domains: Set[str] = field(default_factory=set)
    affected_modes: Set[str] = field(default_factory=set)
    
    # Severity
    severity: PatternSeverity = PatternSeverity.WARNING
    
    # Action
    recommended_action: str = ""
    policy_adjustment: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "pattern_id": self.pattern_id,
            "pattern_type": self.pattern_type.value,
            "description": self.description,
            "evidence_count": self.evidence_count,
            "confidence": self.confidence,
            "severity": self.severity.value,
            "recommended_action": self.recommended_action,
            "policy_adjustment": self.policy_adjustment,
        }
    
    @property
    def is_actionable(self) -> bool:
        return self.confidence > 0.6 and self.evidence_count >= 3


@dataclass
class ExtractionResult:
    """Result of pattern extraction."""
    patterns: List[Pattern] = field(default_factory=list)
    extraction_time: datetime = field(default_factory=datetime.utcnow)
    sources_analyzed: int = 0
    
    # Summary
    critical_patterns: int = 0
    actionable_patterns: int = 0
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "patterns_found": len(self.patterns),
            "critical_patterns": self.critical_patterns,
            "actionable_patterns": self.actionable_patterns,
            "patterns": [p.to_dict() for p in self.patterns],
        }


class PatternExtractor:
    """
    Extracts patterns from memory stores.
    
    Outputs rules, not weights.
    
    Modifies:
    - Runtime policies
    - Confidence aggregation
    - Adversarial aggressiveness
    """
    
    def __init__(self):
        self._pattern_counter = 0
        self._extracted_patterns: Dict[str, Pattern] = {}
    
    def _next_id(self) -> str:
        self._pattern_counter += 1
        return f"PAT_{self._pattern_counter:06d}"
    
    def extract(
        self,
        decision_memory: Optional["DecisionMemory"] = None,
        failure_memory: Optional["FailureMemory"] = None,
        outcome_store: Optional["ConfidenceOutcomeStore"] = None,
        override_log: Optional["OverrideLog"] = None,
        vulnerability_registry: Optional["VulnerabilityRegistry"] = None,
    ) -> ExtractionResult:
        """Extract patterns from all memory sources."""
        patterns = []
        sources = 0
        
        # MEM-005: Handle empty dataset gracefully
        has_data = bool(
            (decision_memory and len(decision_memory._records) > 0) or
            (failure_memory and len(failure_memory._records) > 0) or
            (outcome_store and len(outcome_store._outcomes) > 0) or
            (override_log and len(override_log._log) > 0) or
            (vulnerability_registry and len(vulnerability_registry._vulnerabilities) > 0)
        )
        
        # Return empty result if no data to analyze
        if not has_data:
            return ExtractionResult(
                patterns=[],
                sources_analyzed=0,
                critical_patterns=0,
                actionable_patterns=0,
            )
        
        # Extract overconfidence patterns
        if outcome_store and len(outcome_store._outcomes) > 0:
            sources += 1
            patterns.extend(self._extract_overconfidence(outcome_store))
        
        # Extract repeated failure patterns
        if failure_memory and len(failure_memory._failures) > 0:
            sources += 1
            patterns.extend(self._extract_repeated_failures(failure_memory))
        
        # Extract override clusters
        if override_log and len(override_log._log) > 0:
            sources += 1
            patterns.extend(self._extract_override_clusters(override_log))
        
        # Extract domain weaknesses
        if failure_memory and len(failure_memory._failures) > 0 and outcome_store and len(outcome_store._outcomes) > 0:
            patterns.extend(self._extract_domain_weaknesses(failure_memory, outcome_store))
        
        # Store extracted patterns
        for pattern in patterns:
            self._extracted_patterns[pattern.pattern_id] = pattern
        
        critical = sum(1 for p in patterns if p.severity == PatternSeverity.CRITICAL)
        actionable = sum(1 for p in patterns if p.is_actionable)
        
        return ExtractionResult(
            patterns=patterns,
            sources_analyzed=sources,
            critical_patterns=critical,
            actionable_patterns=actionable,
        )
    
    def get_policy_adjustments(self) -> Dict[str, Any]:
        """Get all policy adjustments from extracted patterns."""
        adjustments = {
            "confidence_floors": {},
            "domain_restrictions": {},
            "adversarial_triggers": {},
            "escalation_overrides": {},
        }
        
        for pattern in self._extracted_patterns.values():
            if pattern.is_actionable and pattern.policy_adjustment:
                for key, value in pattern.policy_adjustment.items():
                    if key in adjustments:
                        if isinstance(adjustments[key], dict) and isinstance(value, dict):
                            adjustments[key].update(value)
                        else:
                            adjustments[key] = value
        
        return adjustments
    
    def get_actionable_patterns(self) -> List[Pattern]:
        """Get all actionable patterns."""
        return [p for p in self._extracted_patterns.values() if p.is_actionable]
    
    def _extract_overconfidence(self, outcome_store: "ConfidenceOutcomeStore") -> List[Pattern]:
        """Extract overconfidence patterns from outcome store."""
        patterns = []
        
        overconfident_domains = outcome_store.overconfidence_domains(threshold=0.15)
        
        for domain, bias in overconfident_domains:
            pattern = Pattern(
                pattern_id=self._next_id(),
                pattern_type=PatternType.OVERCONFIDENCE,
                description=f"System is overconfident in domain '{domain}' by {bias:.2%}",
                confidence=min(0.5 + bias, 1.0),
                affected_domains={domain},
                severity=PatternSeverity.ERROR if bias > 0.25 else PatternSeverity.WARNING,
                recommended_action=f"Lower confidence floor in '{domain}' domain",
                policy_adjustment={
                    "confidence_floors": {domain: max(0.3, 0.5 - bias)},
                },
            )
            patterns.append(pattern)
        
        return patterns
    
    def _extract_repeated_failures(self, failure_memory: "FailureMemory") -> List[Pattern]:
        """Extract repeated failure patterns."""
        patterns = []
        
        # Group failures by component
        from .failure_memory import FailureType
        
        for failure_type in FailureType:
            failures = failure_memory.get_by_type(failure_type, limit=100)
            
            if len(failures) >= 5:
                # Group by component
                by_component: Dict[str, int] = {}
                for f in failures:
                    by_component[f.component_id] = by_component.get(f.component_id, 0) + 1
                
                for component, count in by_component.items():
                    if count >= 3:
                        pattern = Pattern(
                            pattern_id=self._next_id(),
                            pattern_type=PatternType.REPEATED_FAILURE,
                            description=f"Component '{component}' has {count} {failure_type.value} failures",
                            evidence_count=count,
                            confidence=min(0.5 + count * 0.1, 0.95),
                            severity=PatternSeverity.ERROR if count >= 5 else PatternSeverity.WARNING,
                            recommended_action=f"Review and harden component '{component}'",
                            policy_adjustment={
                                "adversarial_triggers": {component: 0.3},  # Lower threshold
                            },
                        )
                        patterns.append(pattern)
        
        return patterns
    
    def _extract_override_clusters(self, override_log: "OverrideLog") -> List[Pattern]:
        """Extract patterns from override clusters."""
        patterns = []
        
        from .override_log import OverrideType
        
        # Check correction clusters by domain
        for domain in list(override_log._by_domain.keys())[:20]:  # Limit domains
            overrides = override_log.get_by_domain(domain, limit=50)
            
            if len(overrides) >= 5:
                overconfident = [o for o in overrides if o.was_overconfident]
                
                if len(overconfident) >= 3:
                    pattern = Pattern(
                        pattern_id=self._next_id(),
                        pattern_type=PatternType.OVERRIDE_CLUSTER,
                        description=f"Domain '{domain}' has {len(overconfident)} overconfident overrides",
                        evidence_count=len(overconfident),
                        confidence=min(0.5 + len(overconfident) * 0.1, 0.9),
                        affected_domains={domain},
                        severity=PatternSeverity.ERROR,
                        recommended_action=f"Increase human oversight for '{domain}'",
                        policy_adjustment={
                            "escalation_overrides": {domain: True},
                            "confidence_floors": {domain: 0.3},
                        },
                    )
                    patterns.append(pattern)
        
        return patterns
    
    def _extract_domain_weaknesses(
        self,
        failure_memory: "FailureMemory",
        outcome_store: "ConfidenceOutcomeStore"
    ) -> List[Pattern]:
        """Extract domain-specific weaknesses."""
        patterns = []
        
        # Find domains with both failures and calibration issues
        failure_domains = set(failure_memory._by_component.keys())
        outcome_domains = set(outcome_store._by_domain.keys())
        
        common_domains = failure_domains & outcome_domains
        
        for domain in list(common_domains)[:10]:
            failures = failure_memory.get_by_component(domain, limit=50)
            bias = outcome_store.confidence_bias(domain)
            
            if len(failures) >= 3 and bias > 0.1:
                pattern = Pattern(
                    pattern_id=self._next_id(),
                    pattern_type=PatternType.DOMAIN_WEAKNESS,
                    description=f"Domain '{domain}' shows combined failure ({len(failures)}) and overconfidence ({bias:.2%}) pattern",
                    evidence_count=len(failures),
                    confidence=0.8,
                    affected_domains={domain},
                    severity=PatternSeverity.CRITICAL,
                    recommended_action=f"Restrict high-confidence outputs in '{domain}' pending review",
                    policy_adjustment={
                        "domain_restrictions": {domain: "require_human_review"},
                        "confidence_floors": {domain: 0.2},
                        "adversarial_triggers": {domain: 0.5},
                    },
                )
                patterns.append(pattern)
        
        return patterns


def create_pattern_extractor() -> PatternExtractor:
    """Factory function."""
    return PatternExtractor()
