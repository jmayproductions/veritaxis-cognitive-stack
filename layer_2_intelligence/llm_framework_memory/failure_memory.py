"""
FailureMemory - How The System Broke
=====================================

Failures are first-class data.
Sources: adversarial attacks, human overrides, postmortems, external corrections.
"""

from dataclasses import dataclass, field
from typing import Dict, Any, Optional, List, Set
from datetime import datetime
from enum import Enum


class FailureType(Enum):
    """Types of system failures."""
    ADVERSARIAL_EXPLOIT = "adversarial_exploit"
    CONFIDENCE_MISCALIBRATION = "confidence_miscalibration"
    REASONING_ERROR = "reasoning_error"
    SOURCE_CORRUPTION = "source_corruption"
    HALLUCINATION = "hallucination"
    TEMPORAL_DECAY = "temporal_decay"
    DOMAIN_MISAPPLICATION = "domain_misapplication"
    HUMAN_OVERRIDE = "human_override"
    EXTERNAL_CORRECTION = "external_correction"
    CASCADE_FAILURE = "cascade_failure"
    ESCALATION_MISSED = "escalation_missed"
    POLICY_VIOLATION = "policy_violation"


class ImpactLevel(Enum):
    """Impact of failure."""
    NEGLIGIBLE = "negligible"
    MINOR = "minor"
    MODERATE = "moderate"
    SIGNIFICANT = "significant"
    SEVERE = "severe"
    CATASTROPHIC = "catastrophic"


class ResolutionStatus(Enum):
    """Resolution status of failure."""
    UNRESOLVED = "unresolved"
    INVESTIGATING = "investigating"
    MITIGATED = "mitigated"
    RESOLVED = "resolved"
    WONT_FIX = "wont_fix"


@dataclass
class TriggeringCondition:
    """Conditions that triggered a failure."""
    condition_type: str = ""
    description: str = ""
    reproducible: bool = False
    input_pattern: str = ""
    context_requirements: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "type": self.condition_type,
            "description": self.description,
            "reproducible": self.reproducible,
            "input_pattern": self.input_pattern,
        }


@dataclass
class FailureRecord:
    """A record of a system failure."""
    failure_id: str
    timestamp: datetime = field(default_factory=datetime.utcnow)
    
    # What failed
    component_id: str = ""
    failure_type: FailureType = FailureType.REASONING_ERROR
    description: str = ""
    
    # How it was detected
    detected_by: str = ""  # "adversarial", "human", "postmortem", "external"
    detection_timestamp: Optional[datetime] = None
    
    # What triggered it
    triggering_conditions: List[TriggeringCondition] = field(default_factory=list)
    
    # Impact
    impact_level: ImpactLevel = ImpactLevel.MODERATE
    affected_decisions: List[str] = field(default_factory=list)
    
    # Resolution
    resolution_status: ResolutionStatus = ResolutionStatus.UNRESOLVED
    resolution_notes: str = ""
    resolved_at: Optional[datetime] = None
    
    # Linking
    related_failure_ids: List[str] = field(default_factory=list)
    vulnerability_id: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "failure_id": self.failure_id,
            "timestamp": self.timestamp.isoformat(),
            "component_id": self.component_id,
            "failure_type": self.failure_type.value,
            "description": self.description,
            "detected_by": self.detected_by,
            "impact_level": self.impact_level.value,
            "resolution_status": self.resolution_status.value,
            "triggering_conditions": [tc.to_dict() for tc in self.triggering_conditions],
        }
    
    @property
    def is_catastrophic(self) -> bool:
        return self.impact_level in (ImpactLevel.SEVERE, ImpactLevel.CATASTROPHIC)
    
    @property
    def is_resolved(self) -> bool:
        return self.resolution_status in (ResolutionStatus.RESOLVED, ResolutionStatus.MITIGATED)


class FailureMemory:
    """
    Stores and analyzes system failures.
    
    Mistakes are never deleted - only marked as resolved.
    """
    
    def __init__(self, max_records: int = 50000):
        self.max_records = max_records
        self._records: Dict[str, FailureRecord] = {}
        self._by_component: Dict[str, List[str]] = {}
        self._by_type: Dict[FailureType, List[str]] = {}
        self._by_impact: Dict[ImpactLevel, List[str]] = {}
        self._failure_counter = 0
        # MEM-002: Track seen failures to detect duplicates
        self._failure_hashes: Dict[str, str] = {}  # hash -> failure_id
    
    def _compute_failure_hash(
        self,
        component_id: str,
        failure_type: FailureType,
        description: str
    ) -> str:
        """MEM-002: Compute hash of failure for duplicate detection."""
        import hashlib
        # Normalize description for comparison
        norm_desc = ' '.join(description.lower().split()[:20])  # First 20 words
        key = f"{component_id}|{failure_type.value}|{norm_desc}"
        return hashlib.md5(key.encode()).hexdigest()
    
    def _next_id(self) -> str:
        self._failure_counter += 1
        return f"FAIL_{self._failure_counter:08d}"
    
    def record(
        self,
        component_id: str,
        failure_type: FailureType,
        description: str,
        detected_by: str = "system",
        impact_level: ImpactLevel = ImpactLevel.MODERATE,
        triggering_conditions: Optional[List[TriggeringCondition]] = None,
        affected_decisions: Optional[List[str]] = None,
    ) -> FailureRecord:
        """Record a failure."""
        # MEM-002: Check for duplicates
        failure_hash = self._compute_failure_hash(component_id, failure_type, description)
        if failure_hash in self._failure_hashes:
            # Duplicate detected - return existing record without creating new one
            existing_id = self._failure_hashes[failure_hash]
            existing = self._records[existing_id]
            # Update occurrence count on existing record
            if hasattr(existing, 'occurrence_count'):
                existing.occurrence_count = getattr(existing, 'occurrence_count', 1) + 1
            return existing
        
        failure_id = self._next_id()
        
        record = FailureRecord(
            failure_id=failure_id,
            component_id=component_id,
            failure_type=failure_type,
            description=description,
            detected_by=detected_by,
            detection_timestamp=datetime.utcnow(),
            impact_level=impact_level,
            triggering_conditions=triggering_conditions or [],
            affected_decisions=affected_decisions or [],
        )
        
        # Store
        self._records[failure_id] = record
        self._failure_hashes[failure_hash] = failure_id  # MEM-002: Track hash
        
        # Index by component
        if component_id not in self._by_component:
            self._by_component[component_id] = []
        self._by_component[component_id].append(failure_id)
        
        # Index by type
        if failure_type not in self._by_type:
            self._by_type[failure_type] = []
        self._by_type[failure_type].append(failure_id)
        
        # Index by impact
        if impact_level not in self._by_impact:
            self._by_impact[impact_level] = []
        self._by_impact[impact_level].append(failure_id)
        
        return record
    
    def record_from_adversarial(
        self,
        attack_result: Any,
        component_id: str = "reasoning"
    ) -> List[FailureRecord]:
        """Record failures from adversarial attack results."""
        records = []
        
        vulnerabilities = getattr(attack_result, 'vulnerabilities', [])
        for vuln in vulnerabilities:
            record = self.record(
                component_id=getattr(vuln, 'component', component_id),
                failure_type=FailureType.ADVERSARIAL_EXPLOIT,
                description=getattr(vuln, 'description', str(vuln)),
                detected_by="adversarial",
                impact_level=self._severity_to_impact(getattr(vuln, 'severity', 0.5)),
            )
            records.append(record)
        
        return records
    
    def update_resolution(
        self,
        failure_id: str,
        status: ResolutionStatus,
        notes: str = ""
    ) -> bool:
        """Update failure resolution status."""
        if failure_id not in self._records:
            return False
        
        record = self._records[failure_id]
        record.resolution_status = status
        record.resolution_notes = notes
        if status in (ResolutionStatus.RESOLVED, ResolutionStatus.MITIGATED):
            record.resolved_at = datetime.utcnow()
        return True
    
    def get(self, failure_id: str) -> Optional[FailureRecord]:
        return self._records.get(failure_id)
    
    def get_by_component(self, component_id: str, limit: int = 100) -> List[FailureRecord]:
        ids = self._by_component.get(component_id, [])[-limit:]
        return [self._records[fid] for fid in ids if fid in self._records]
    
    def get_by_type(self, failure_type: FailureType, limit: int = 100) -> List[FailureRecord]:
        ids = self._by_type.get(failure_type, [])[-limit:]
        return [self._records[fid] for fid in ids if fid in self._records]
    
    def get_unresolved(self, limit: int = 100) -> List[FailureRecord]:
        unresolved = [
            r for r in self._records.values()
            if r.resolution_status == ResolutionStatus.UNRESOLVED
        ]
        return sorted(unresolved, key=lambda x: x.timestamp, reverse=True)[:limit]
    
    def get_catastrophic(self, limit: int = 100) -> List[FailureRecord]:
        catastrophic = [r for r in self._records.values() if r.is_catastrophic]
        return sorted(catastrophic, key=lambda x: x.timestamp, reverse=True)[:limit]
    
    def failure_rate(self, component_id: str, days: int = 30) -> float:
        """Calculate failure rate for component."""
        cutoff = datetime.utcnow().timestamp() - (days * 86400)
        failures = self.get_by_component(component_id, limit=1000)
        recent = [f for f in failures if f.timestamp.timestamp() > cutoff]
        return len(recent) / max(days, 1)
    
    def count(self) -> int:
        return len(self._records)
    
    def count_unresolved(self) -> int:
        return sum(1 for r in self._records.values() if not r.is_resolved)
    
    def _severity_to_impact(self, severity: float) -> ImpactLevel:
        if severity >= 0.9:
            return ImpactLevel.CATASTROPHIC
        elif severity >= 0.7:
            return ImpactLevel.SEVERE
        elif severity >= 0.5:
            return ImpactLevel.SIGNIFICANT
        elif severity >= 0.3:
            return ImpactLevel.MODERATE
        elif severity >= 0.1:
            return ImpactLevel.MINOR
        return ImpactLevel.NEGLIGIBLE


def create_failure_memory(max_records: int = 50000) -> FailureMemory:
    """Factory function."""
    return FailureMemory(max_records=max_records)
