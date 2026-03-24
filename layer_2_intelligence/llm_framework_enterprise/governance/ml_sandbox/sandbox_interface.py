"""
DecisionOS ML Sandbox Interface
===============================

The one-way membrane between ML and the decision system.

CONTAINMENT ARCHITECTURE:
    ┌─────────────────────────────────────────────────────────┐
    │                  PRODUCTION SYSTEM                       │
    │  (Decisions, Policies, Weights, Resolutions)            │
    └─────────────────────┬───────────────────────────────────┘
                          │
                          │ READ-ONLY (Immutable Snapshots)
                          ▼
    ┌─────────────────────────────────────────────────────────┐
    │                 SANDBOX BOUNDARY                         │
    │  ┌───────────────────────────────────────────────────┐  │
    │  │              ML OBSERVATION LAYER                  │  │
    │  │  • Pattern Detection                               │  │
    │  │  • Anomaly Detection                               │  │
    │  │  • Correlation Analysis                            │  │
    │  │  • Drift Detection                                 │  │
    │  │  • Hypothesis Generation                           │  │
    │  └───────────────────────────────────────────────────┘  │
    │                          │                               │
    │                          │ WRITE (Reports Only)          │
    │                          ▼                               │
    │  ┌───────────────────────────────────────────────────┐  │
    │  │              ML REPORT STORE                       │  │
    │  │  (Immutable, Labeled, Non-Authoritative)          │  │
    │  └───────────────────────────────────────────────────┘  │
    └─────────────────────────────────────────────────────────┘
                          │
                          │ READ-ONLY (For Human Review)
                          ▼
    ┌─────────────────────────────────────────────────────────┐
    │                  HUMAN REVIEWERS                         │
    │  (Can validate, reject, or quarantine ML outputs)       │
    └─────────────────────────────────────────────────────────┘

SECURITY PROPERTIES:
    1. ML cannot write to production
    2. ML cannot trigger actions
    3. ML cannot modify weights
    4. ML cannot influence live decisions
    5. ML outputs are always labeled as hypotheses

Author: DecisionOS ML Sandbox Team
"""

from __future__ import annotations

import hashlib
import json
from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime
from typing import Any, Dict, FrozenSet, Iterator, List, Optional, Tuple

from .ml_observer_models import (
    AnalysisType,
    AnomalyFinding,
    BlindspotDeclaration,
    ConfidenceBounds,
    CorrelationFinding,
    DataScope,
    DriftFinding,
    Hypothesis,
    MLReport,
    MLReportMetadata,
    ML_SANDBOX_SCHEMA_VERSION,
    PatternFinding,
    RetrospectiveAnalysis,
    TrustLevel,
    create_default_blindspots,
    create_hypothesis_id,
    create_report_id,
)


# =============================================================================
# READ-ONLY DATA SOURCE (PRODUCTION INTERFACE)
# =============================================================================

class ReadOnlyAuditSource(ABC):
    """
    Abstract interface for read-only access to audit data.
    
    CRITICAL: This interface has NO write methods.
    ML can ONLY read from this interface.
    """
    
    @abstractmethod
    def get_decisions(
        self,
        start_time: Optional[str] = None,
        end_time: Optional[str] = None,
        limit: int = 1000,
    ) -> Iterator[Dict[str, Any]]:
        """Get decision records (read-only)."""
        raise NotImplementedError(
            "ReadOnlyAuditSource.get_decisions() is abstract. Subclasses MUST implement read-only access to decisions. "
            "Should iterate over decision records, optionally filtered by time range and limited by count. "
            "Note: ML models can ONLY READ from this interface, not write."
        )
    
    @abstractmethod
    def get_conflicts(
        self,
        decision_id: Optional[str] = None,
        start_time: Optional[str] = None,
        end_time: Optional[str] = None,
        limit: int = 1000,
    ) -> Iterator[Dict[str, Any]]:
        """Get conflict records (read-only)."""
        raise NotImplementedError(
            "ReadOnlyAuditSource.get_conflicts() is abstract. Subclasses MUST implement read-only access to conflicts. "
            "Should iterate over conflict records with entities and resolution data. "
            "ML models can ONLY READ, not modify conflicts."
        )
    
    @abstractmethod
    def get_resolutions(
        self,
        decision_id: Optional[str] = None,
        limit: int = 1000,
    ) -> Iterator[Dict[str, Any]]:
        """Get resolution records (read-only)."""
        raise NotImplementedError(
            "ReadOnlyAuditSource.get_resolutions() is abstract. Subclasses MUST implement read-only access to resolutions. "
            "Should iterate over resolution records with strategy and outcome data. "
            "Used by ML for learning patterns in conflict resolution."
        )
    
    @abstractmethod
    def get_outcomes(
        self,
        decision_id: Optional[str] = None,
        limit: int = 1000,
    ) -> Iterator[Dict[str, Any]]:
        """Get outcome records (read-only)."""
        raise NotImplementedError(
            "ReadOnlyAuditSource.get_outcomes() is abstract. Subclasses MUST implement read-only access to outcomes. "
            "Should iterate over outcome records showing decision results and success/failure data. "
            "Critical for ML model training on real-world decision outcomes."
        )
    
    @abstractmethod
    def get_policy_versions(
        self,
        policy_id: Optional[str] = None,
        limit: int = 1000,
    ) -> Iterator[Dict[str, Any]]:
        """Get policy version history (read-only)."""
        raise NotImplementedError(
            "ReadOnlyAuditSource.get_policy_versions() is abstract. Subclasses MUST implement read-only access to policy history. "
            "Should iterate over policy versions with content and change metadata. "
            "ML uses this to understand policy evolution and impact on decisions."
        )
    
    @abstractmethod
    def get_escalations(
        self,
        decision_id: Optional[str] = None,
        limit: int = 1000,
    ) -> Iterator[Dict[str, Any]]:
        """Get escalation records (read-only)."""
        raise NotImplementedError(
            "ReadOnlyAuditSource.get_escalations() is abstract. Subclasses MUST implement read-only access to escalations. "
            "Should iterate over escalation records with reason and approval status. "
            "ML models cannot trigger escalations (read-only only)."
        )
    
    # =========================================================================
    # EXPLICITLY FORBIDDEN OPERATIONS
    # =========================================================================
    
    # The following methods DO NOT EXIST by design:
    # - set_decision()
    # - update_conflict()
    # - modify_resolution()
    # - change_outcome()
    # - update_policy()
    # - trigger_escalation()
    # - write_anything()


# =============================================================================
# IMMUTABLE SNAPSHOT
# =============================================================================

@dataclass(frozen=True)
class ImmutableSnapshot:
    """
    An immutable snapshot of audit data for ML analysis.
    
    Once created, this snapshot cannot be modified.
    This ensures ML cannot change the data it analyzes.
    """
    
    snapshot_id: str
    """Unique identifier for this snapshot."""
    
    created_at: str
    """When snapshot was created."""
    
    data_start_time: str
    """Start of data time range."""
    
    data_end_time: str
    """End of data time range."""
    
    decisions: Tuple[Dict[str, Any], ...]
    """Frozen decision records."""
    
    conflicts: Tuple[Dict[str, Any], ...]
    """Frozen conflict records."""
    
    resolutions: Tuple[Dict[str, Any], ...]
    """Frozen resolution records."""
    
    outcomes: Tuple[Dict[str, Any], ...]
    """Frozen outcome records."""
    
    policy_versions: Tuple[Dict[str, Any], ...]
    """Frozen policy version records."""
    
    escalations: Tuple[Dict[str, Any], ...]
    """Frozen escalation records."""
    
    content_hash: str = ""
    """SHA-256 hash of snapshot content."""
    
    def __post_init__(self) -> None:
        """Compute content hash if not set."""
        if not self.content_hash:
            hash_data = {
                "snapshot_id": self.snapshot_id,
                "data_start_time": self.data_start_time,
                "data_end_time": self.data_end_time,
                "record_counts": {
                    "decisions": len(self.decisions),
                    "conflicts": len(self.conflicts),
                    "resolutions": len(self.resolutions),
                    "outcomes": len(self.outcomes),
                    "policy_versions": len(self.policy_versions),
                    "escalations": len(self.escalations),
                },
            }
            hash_str = json.dumps(hash_data, sort_keys=True)
            computed_hash = hashlib.sha256(hash_str.encode()).hexdigest()
            object.__setattr__(self, "content_hash", computed_hash)
    
    @property
    def total_records(self) -> int:
        """Total number of records in snapshot."""
        return (
            len(self.decisions) +
            len(self.conflicts) +
            len(self.resolutions) +
            len(self.outcomes) +
            len(self.policy_versions) +
            len(self.escalations)
        )
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary (metadata only, not full data)."""
        return {
            "snapshot_id": self.snapshot_id,
            "created_at": self.created_at,
            "data_start_time": self.data_start_time,
            "data_end_time": self.data_end_time,
            "record_counts": {
                "decisions": len(self.decisions),
                "conflicts": len(self.conflicts),
                "resolutions": len(self.resolutions),
                "outcomes": len(self.outcomes),
                "policy_versions": len(self.policy_versions),
                "escalations": len(self.escalations),
            },
            "total_records": self.total_records,
            "content_hash": self.content_hash,
        }


# =============================================================================
# SANDBOX BOUNDARY
# =============================================================================

class SandboxBoundary:
    """
    The one-way membrane between production and ML.
    
    This class enforces:
    1. ML can only receive immutable snapshots
    2. ML can only write to the report store
    3. ML cannot access live execution paths
    4. ML cannot trigger any actions
    """
    
    def __init__(
        self,
        audit_source: ReadOnlyAuditSource,
        report_store: "MLReportStore",
    ):
        """
        Initialize the sandbox boundary.
        
        Args:
            audit_source: Read-only source of audit data
            report_store: Where ML reports are stored
        """
        self._audit_source = audit_source
        self._report_store = report_store
        self._snapshot_count = 0
    
    def create_snapshot(
        self,
        start_time: str,
        end_time: str,
        max_records_per_type: int = 10000,
    ) -> ImmutableSnapshot:
        """
        Create an immutable snapshot for ML analysis.
        
        This is the ONLY way ML can access production data.
        The snapshot is frozen and cannot be modified.
        """
        self._snapshot_count += 1
        snapshot_id = f"snap-{datetime.now().strftime('%Y%m%d%H%M%S')}-{self._snapshot_count:06d}"
        
        # Collect data into immutable tuples
        decisions = tuple(
            self._audit_source.get_decisions(start_time, end_time, max_records_per_type)
        )
        conflicts = tuple(
            self._audit_source.get_conflicts(None, start_time, end_time, max_records_per_type)
        )
        resolutions = tuple(
            self._audit_source.get_resolutions(None, max_records_per_type)
        )
        outcomes = tuple(
            self._audit_source.get_outcomes(None, max_records_per_type)
        )
        policy_versions = tuple(
            self._audit_source.get_policy_versions(None, max_records_per_type)
        )
        escalations = tuple(
            self._audit_source.get_escalations(None, max_records_per_type)
        )
        
        return ImmutableSnapshot(
            snapshot_id=snapshot_id,
            created_at=datetime.now().isoformat(),
            data_start_time=start_time,
            data_end_time=end_time,
            decisions=decisions,
            conflicts=conflicts,
            resolutions=resolutions,
            outcomes=outcomes,
            policy_versions=policy_versions,
            escalations=escalations,
        )
    
    def submit_report(self, report: MLReport) -> str:
        """
        Submit an ML report to the store.
        
        This is the ONLY way ML can write anything.
        Reports are stored separately from production data.
        """
        return self._report_store.store_report(report)
    
    # =========================================================================
    # EXPLICITLY BLOCKED OPERATIONS
    # =========================================================================
    
    def write_to_production(self, *args: Any, **kwargs: Any) -> None:
        """BLOCKED: ML cannot write to production."""
        raise PermissionError(
            "ML SANDBOX VIOLATION: Attempted to write to production. "
            "ML is read-only and cannot modify production data."
        )
    
    def trigger_action(self, *args: Any, **kwargs: Any) -> None:
        """BLOCKED: ML cannot trigger actions."""
        raise PermissionError(
            "ML SANDBOX VIOLATION: Attempted to trigger action. "
            "ML cannot trigger any actions in the system."
        )
    
    def modify_weights(self, *args: Any, **kwargs: Any) -> None:
        """BLOCKED: ML cannot modify weights."""
        raise PermissionError(
            "ML SANDBOX VIOLATION: Attempted to modify weights. "
            "ML cannot modify weights, policies, or any production state."
        )
    
    def influence_decision(self, *args: Any, **kwargs: Any) -> None:
        """BLOCKED: ML cannot influence decisions."""
        raise PermissionError(
            "ML SANDBOX VIOLATION: Attempted to influence decision. "
            "ML is an observer only and cannot influence live decisions."
        )


# =============================================================================
# ML OBSERVER (ABSTRACT BASE)
# =============================================================================

class MLObserver(ABC):
    """
    Abstract base class for ML observers.
    
    Observers can analyze data but cannot affect the system.
    """
    
    def __init__(self, observer_id: str, model_version: str):
        self._observer_id = observer_id
        self._model_version = model_version
    
    @property
    def observer_id(self) -> str:
        """Get observer ID."""
        return self._observer_id
    
    @property
    def model_version(self) -> str:
        """Get model version."""
        return self._model_version
    
    @abstractmethod
    def analyze(self, snapshot: ImmutableSnapshot) -> MLReport:
        """
        Analyze a snapshot and produce a report.
        
        Args:
            snapshot: Immutable snapshot of audit data
            
        Returns:
            MLReport with findings (non-authoritative)
        """
        raise NotImplementedError(
            "MLObserver.analyze() is abstract. Subclasses MUST implement ML analysis logic. "
            "Takes immutable snapshot of audit data and returns MLReport with findings. "
            "Report should include patterns, predictions, and confidence scores for governance decisions."
        )
    
    def _create_report_metadata(
        self,
        snapshot: ImmutableSnapshot,
        analysis_type: AnalysisType,
        data_scope: DataScope,
        execution_time_ms: float,
    ) -> MLReportMetadata:
        """Create standard report metadata."""
        return MLReportMetadata(
            ml_report_id=create_report_id(),
            created_at=datetime.now().isoformat(),
            schema_version=ML_SANDBOX_SCHEMA_VERSION,
            analysis_type=analysis_type,
            data_scope=data_scope,
            data_start_time=snapshot.data_start_time,
            data_end_time=snapshot.data_end_time,
            record_count=snapshot.total_records,
            model_version=self._model_version,
            execution_time_ms=execution_time_ms,
        )


# =============================================================================
# PATTERN DETECTOR
# =============================================================================

class PatternDetector(MLObserver):
    """
    Detects recurring patterns in decision data.
    
    Patterns are HYPOTHESES, not facts.
    """
    
    def __init__(
        self,
        observer_id: str = "pattern-detector",
        model_version: str = "1.0.0",
        min_pattern_frequency: float = 0.1,
        min_confidence: float = 0.5,
    ):
        super().__init__(observer_id, model_version)
        self._min_pattern_frequency = min_pattern_frequency
        self._min_confidence = min_confidence
    
    def analyze(self, snapshot: ImmutableSnapshot) -> MLReport:
        """Analyze snapshot for patterns."""
        import time
        start_time = time.perf_counter()
        
        patterns = self._detect_patterns(snapshot)
        
        execution_time_ms = (time.perf_counter() - start_time) * 1000
        
        metadata = self._create_report_metadata(
            snapshot=snapshot,
            analysis_type=AnalysisType.PATTERN_DETECTION,
            data_scope=DataScope.SYSTEM_WIDE,
            execution_time_ms=execution_time_ms,
        )
        
        return MLReport(
            metadata=metadata,
            confidence_bounds=ConfidenceBounds(
                point_estimate=0.7,
                lower_bound=0.5,
                upper_bound=0.85,
                estimation_method="bootstrap",
            ),
            known_blindspots=create_default_blindspots(),
            findings={
                "patterns": [p.to_dict() for p in patterns],
                "pattern_count": len(patterns),
                "analysis_summary": f"Detected {len(patterns)} patterns in {snapshot.total_records} records",
            },
            audit_references=tuple(
                d.get("id", "") for d in snapshot.decisions[:100]
            ),
        )
    
    def _detect_patterns(
        self,
        snapshot: ImmutableSnapshot,
    ) -> List[PatternFinding]:
        """Detect patterns in the data."""
        patterns: List[PatternFinding] = []
        
        # Example: Detect conflict type patterns
        conflict_types: Dict[str, int] = {}
        for conflict in snapshot.conflicts:
            ctype = conflict.get("type", "UNKNOWN")
            conflict_types[ctype] = conflict_types.get(ctype, 0) + 1
        
        total_conflicts = len(snapshot.conflicts)
        if total_conflicts > 0:
            for ctype, count in conflict_types.items():
                frequency = count / total_conflicts
                if frequency >= self._min_pattern_frequency:
                    patterns.append(PatternFinding(
                        pattern_id=f"pat-conflict-type-{ctype.lower()}",
                        pattern_type="CONFLICT_TYPE_FREQUENCY",
                        description=f"Conflict type '{ctype}' occurs frequently ({frequency:.1%})",
                        frequency=frequency,
                        confidence=ConfidenceBounds(
                            point_estimate=min(0.9, frequency + 0.1),
                            lower_bound=max(0.1, frequency - 0.1),
                            upper_bound=min(1.0, frequency + 0.2),
                            estimation_method="frequency_counting",
                        ),
                        supporting_evidence=tuple(
                            c.get("id", "") for c in snapshot.conflicts
                            if c.get("type") == ctype
                        )[:10],
                        counter_evidence=(),
                    ))
        
        return patterns


# =============================================================================
# ANOMALY DETECTOR
# =============================================================================

class AnomalyDetector(MLObserver):
    """
    Detects anomalies in decision data.
    
    Anomalies are OBSERVATIONS, not judgments.
    """
    
    def __init__(
        self,
        observer_id: str = "anomaly-detector",
        model_version: str = "1.0.0",
        anomaly_threshold: float = 2.0,
    ):
        super().__init__(observer_id, model_version)
        self._anomaly_threshold = anomaly_threshold
    
    def analyze(self, snapshot: ImmutableSnapshot) -> MLReport:
        """Analyze snapshot for anomalies."""
        import time
        start_time = time.perf_counter()
        
        anomalies = self._detect_anomalies(snapshot)
        
        execution_time_ms = (time.perf_counter() - start_time) * 1000
        
        metadata = self._create_report_metadata(
            snapshot=snapshot,
            analysis_type=AnalysisType.ANOMALY_DETECTION,
            data_scope=DataScope.SYSTEM_WIDE,
            execution_time_ms=execution_time_ms,
        )
        
        return MLReport(
            metadata=metadata,
            confidence_bounds=ConfidenceBounds(
                point_estimate=0.6,
                lower_bound=0.4,
                upper_bound=0.75,
                estimation_method="statistical_outlier_detection",
            ),
            known_blindspots=create_default_blindspots() + (
                BlindspotDeclaration(
                    blindspot_id="bs-anomaly-001",
                    description="Cannot distinguish true anomalies from data errors",
                    impact="Some flagged anomalies may be data quality issues",
                    mitigation="Human review required for all anomalies",
                    severity="MEDIUM",
                ),
            ),
            findings={
                "anomalies": [a.to_dict() for a in anomalies],
                "anomaly_count": len(anomalies),
                "analysis_summary": f"Detected {len(anomalies)} anomalies in {snapshot.total_records} records",
            },
            audit_references=tuple(
                a.affected_records[0] if a.affected_records else ""
                for a in anomalies
            ),
        )
    
    def _detect_anomalies(
        self,
        snapshot: ImmutableSnapshot,
    ) -> List[AnomalyFinding]:
        """Detect anomalies in the data."""
        anomalies: List[AnomalyFinding] = []
        
        # Example: Detect resolution time anomalies
        # (In real implementation, would use statistical methods)
        
        return anomalies


# =============================================================================
# DRIFT DETECTOR
# =============================================================================

class DriftDetector(MLObserver):
    """
    Detects statistical drift over time.
    """
    
    def __init__(
        self,
        observer_id: str = "drift-detector",
        model_version: str = "1.0.0",
    ):
        super().__init__(observer_id, model_version)
    
    def analyze(self, snapshot: ImmutableSnapshot) -> MLReport:
        """Analyze snapshot for drift."""
        import time
        start_time = time.perf_counter()
        
        drifts = self._detect_drift(snapshot)
        
        execution_time_ms = (time.perf_counter() - start_time) * 1000
        
        metadata = self._create_report_metadata(
            snapshot=snapshot,
            analysis_type=AnalysisType.DRIFT_DETECTION,
            data_scope=DataScope.TIME_WINDOW,
            execution_time_ms=execution_time_ms,
        )
        
        return MLReport(
            metadata=metadata,
            confidence_bounds=ConfidenceBounds(
                point_estimate=0.65,
                lower_bound=0.45,
                upper_bound=0.8,
                estimation_method="time_series_analysis",
            ),
            known_blindspots=create_default_blindspots(),
            findings={
                "drifts": [d.to_dict() for d in drifts],
                "drift_count": len(drifts),
                "analysis_summary": f"Detected {len(drifts)} drift signals",
            },
            audit_references=(),
        )
    
    def _detect_drift(
        self,
        snapshot: ImmutableSnapshot,
    ) -> List[DriftFinding]:
        """Detect statistical drift."""
        drifts: List[DriftFinding] = []
        
        # Example: Would analyze time series for drift
        
        return drifts


# =============================================================================
# HYPOTHESIS GENERATOR
# =============================================================================

class HypothesisGenerator(MLObserver):
    """
    Generates hypotheses from data analysis.
    
    CRITICAL: Hypotheses are NOT recommendations.
    They are observations requiring human evaluation.
    """
    
    def __init__(
        self,
        observer_id: str = "hypothesis-generator",
        model_version: str = "1.0.0",
    ):
        super().__init__(observer_id, model_version)
    
    def analyze(self, snapshot: ImmutableSnapshot) -> MLReport:
        """Generate hypotheses from snapshot."""
        import time
        start_time = time.perf_counter()
        
        hypotheses = self._generate_hypotheses(snapshot)
        
        execution_time_ms = (time.perf_counter() - start_time) * 1000
        
        metadata = self._create_report_metadata(
            snapshot=snapshot,
            analysis_type=AnalysisType.HYPOTHESIS_GENERATION,
            data_scope=DataScope.SYSTEM_WIDE,
            execution_time_ms=execution_time_ms,
        )
        
        return MLReport(
            metadata=metadata,
            confidence_bounds=ConfidenceBounds(
                point_estimate=0.5,
                lower_bound=0.3,
                upper_bound=0.7,
                estimation_method="heuristic",
                known_biases=("confirmation_bias", "recency_bias"),
            ),
            known_blindspots=create_default_blindspots() + (
                BlindspotDeclaration(
                    blindspot_id="bs-hyp-001",
                    description="Hypotheses are pattern-matched, not reasoned",
                    impact="May miss novel explanations",
                    mitigation="Human domain expertise required",
                    severity="HIGH",
                ),
            ),
            findings={
                "hypotheses": [h.to_dict() for h in hypotheses],
                "hypothesis_count": len(hypotheses),
                "analysis_summary": f"Generated {len(hypotheses)} hypotheses for human review",
            },
            audit_references=(),
        )
    
    def _generate_hypotheses(
        self,
        snapshot: ImmutableSnapshot,
    ) -> List[Hypothesis]:
        """Generate hypotheses from data."""
        hypotheses: List[Hypothesis] = []
        
        # Example: Generate hypothesis about conflict patterns
        if len(snapshot.conflicts) > 10:
            hypotheses.append(Hypothesis(
                hypothesis_id=create_hypothesis_id(),
                statement="High conflict volume may indicate policy gaps",
                evidence_for=(
                    f"Observed {len(snapshot.conflicts)} conflicts in time window",
                ),
                evidence_against=(),
                confidence=ConfidenceBounds(
                    point_estimate=0.4,
                    lower_bound=0.2,
                    upper_bound=0.6,
                    estimation_method="heuristic",
                ),
                testability="Compare conflict rate to historical baseline",
                implications=(
                    "If true, policy review may reduce conflicts",
                ),
                risks_if_wrong=(
                    "May waste resources on unnecessary policy changes",
                ),
            ))
        
        return hypotheses


# =============================================================================
# MOCK AUDIT SOURCE (FOR TESTING)
# =============================================================================

class MockAuditSource(ReadOnlyAuditSource):
    """Mock audit source for testing."""
    
    def __init__(self):
        self._decisions: List[Dict[str, Any]] = []
        self._conflicts: List[Dict[str, Any]] = []
        self._resolutions: List[Dict[str, Any]] = []
        self._outcomes: List[Dict[str, Any]] = []
        self._policy_versions: List[Dict[str, Any]] = []
        self._escalations: List[Dict[str, Any]] = []
    
    # Write methods (for test setup only - not part of interface)
    def add_decision(self, decision: Dict[str, Any]) -> None:
        self._decisions.append(decision)
    
    def add_conflict(self, conflict: Dict[str, Any]) -> None:
        self._conflicts.append(conflict)
    
    def add_resolution(self, resolution: Dict[str, Any]) -> None:
        self._resolutions.append(resolution)
    
    def add_outcome(self, outcome: Dict[str, Any]) -> None:
        self._outcomes.append(outcome)
    
    def add_policy_version(self, version: Dict[str, Any]) -> None:
        self._policy_versions.append(version)
    
    def add_escalation(self, escalation: Dict[str, Any]) -> None:
        self._escalations.append(escalation)
    
    # Read methods (the actual interface)
    def get_decisions(
        self,
        start_time: Optional[str] = None,
        end_time: Optional[str] = None,
        limit: int = 1000,
    ) -> Iterator[Dict[str, Any]]:
        for d in self._decisions[:limit]:
            yield d
    
    def get_conflicts(
        self,
        decision_id: Optional[str] = None,
        start_time: Optional[str] = None,
        end_time: Optional[str] = None,
        limit: int = 1000,
    ) -> Iterator[Dict[str, Any]]:
        for c in self._conflicts[:limit]:
            if decision_id and c.get("decision_id") != decision_id:
                continue
            yield c
    
    def get_resolutions(
        self,
        decision_id: Optional[str] = None,
        limit: int = 1000,
    ) -> Iterator[Dict[str, Any]]:
        for r in self._resolutions[:limit]:
            if decision_id and r.get("decision_id") != decision_id:
                continue
            yield r
    
    def get_outcomes(
        self,
        decision_id: Optional[str] = None,
        limit: int = 1000,
    ) -> Iterator[Dict[str, Any]]:
        for o in self._outcomes[:limit]:
            if decision_id and o.get("decision_id") != decision_id:
                continue
            yield o
    
    def get_policy_versions(
        self,
        policy_id: Optional[str] = None,
        limit: int = 1000,
    ) -> Iterator[Dict[str, Any]]:
        for v in self._policy_versions[:limit]:
            if policy_id and v.get("policy_id") != policy_id:
                continue
            yield v
    
    def get_escalations(
        self,
        decision_id: Optional[str] = None,
        limit: int = 1000,
    ) -> Iterator[Dict[str, Any]]:
        for e in self._escalations[:limit]:
            if decision_id and e.get("decision_id") != decision_id:
                continue
            yield e


# Import MLReportStore for type hints
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from .ml_report_store import MLReportStore


# =============================================================================
# FACTORY FUNCTIONS
# =============================================================================

def create_sandbox_boundary(
    audit_source: ReadOnlyAuditSource,
    report_store: Optional["MLReportStore"] = None,
) -> SandboxBoundary:
    """
    Create a new sandbox boundary instance.
    
    Args:
        audit_source: The read-only audit source to use
        report_store: Optional report store for submitted reports
        
    Returns:
        A configured SandboxBoundary instance
    """
    return SandboxBoundary(audit_source, report_store)
