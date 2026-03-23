# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AI_GOVERNANCE_CORE - Audit Forensics
# ═══════════════════════════════════════════════════════════════════════════════

"""
Audit forensics and investigation.

Deep analysis and investigation of audit data.
"""

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from typing import Any, Dict, List, Optional, Set


class InvestigationType(Enum):
    """Types of investigation."""
    INCIDENT = "incident"
    COMPLIANCE = "compliance"
    SECURITY = "security"
    FRAUD = "fraud"
    ANOMALY = "anomaly"
    PATTERN = "pattern"


class InvestigationStatus(Enum):
    """Investigation status."""
    OPEN = "open"
    IN_PROGRESS = "in_progress"
    PENDING_REVIEW = "pending_review"
    CLOSED = "closed"
    ESCALATED = "escalated"


@dataclass
class ForensicsQuery:
    """Forensics query definition."""
    id: str
    name: str
    description: str
    filters: Dict[str, Any]
    time_range: Optional[Dict[str, datetime]] = None


@dataclass
class InvestigationResult:
    """Result of forensic investigation."""
    id: str
    investigation_type: InvestigationType
    status: InvestigationStatus
    query: ForensicsQuery
    findings: List[Dict[str, Any]]
    timeline: List[Dict[str, Any]]
    anomalies: List[Dict[str, Any]]
    correlations: List[Dict[str, Any]]
    started: datetime
    completed: Optional[datetime] = None
    investigator: Optional[str] = None
    summary: Optional[str] = None


class AuditForensics:
    """
    Audit forensics engine.
    
    Deep analysis and investigation capabilities.
    """
    
    def __init__(self):
        self._queries: Dict[str, ForensicsQuery] = {}
        self._investigations: Dict[str, InvestigationResult] = {}
        self._query_counter = 0
        self._investigation_counter = 0
        
        # Pattern detection rules
        self._patterns: Dict[str, Dict[str, Any]] = {}
        
        # Initialize default patterns
        self._init_default_patterns()
        
        # Statistics
        self._stats = {
            "total_investigations": 0,
            "findings": 0,
            "anomalies_detected": 0,
        }
    
    def _init_default_patterns(self) -> None:
        """Initialize default detection patterns."""
        self._patterns = {
            "brute_force": {
                "description": "Multiple failed attempts",
                "condition": lambda entries: (
                    len([e for e in entries if e.get("outcome") == "failed"]) > 5
                ),
                "severity": "high",
            },
            "privilege_escalation": {
                "description": "Unusual privilege changes",
                "condition": lambda entries: any(
                    "privilege" in str(e.get("action", "")).lower()
                    and e.get("severity") == "warning"
                    for e in entries
                ),
                "severity": "critical",
            },
            "data_exfiltration": {
                "description": "Large data access pattern",
                "condition": lambda entries: (
                    len([e for e in entries if e.get("action") == "data_access"]) > 100
                ),
                "severity": "high",
            },
            "after_hours_activity": {
                "description": "Activity outside normal hours",
                "condition": lambda entries: any(
                    self._is_after_hours(e.get("timestamp"))
                    for e in entries
                ),
                "severity": "medium",
            },
        }
    
    def _is_after_hours(self, timestamp: Any) -> bool:
        """Check if timestamp is after hours."""
        if isinstance(timestamp, str):
            timestamp = datetime.fromisoformat(timestamp)
        if isinstance(timestamp, datetime):
            return timestamp.hour < 6 or timestamp.hour > 22
        return False
    
    def create_query(
        self,
        name: str,
        description: str,
        filters: Dict[str, Any],
        time_range: Optional[Dict[str, datetime]] = None,
    ) -> ForensicsQuery:
        """Create forensics query."""
        self._query_counter += 1
        
        query = ForensicsQuery(
            id=f"FQ-{self._query_counter:06d}",
            name=name,
            description=description,
            filters=filters,
            time_range=time_range,
        )
        
        self._queries[query.id] = query
        return query
    
    def investigate(
        self,
        entries: List[Dict[str, Any]],
        investigation_type: InvestigationType,
        query: ForensicsQuery,
        investigator: Optional[str] = None,
    ) -> InvestigationResult:
        """Run forensic investigation."""
        self._investigation_counter += 1
        self._stats["total_investigations"] += 1
        
        # Filter entries
        filtered = self._apply_filters(entries, query.filters)
        
        if query.time_range:
            filtered = self._apply_time_range(filtered, query.time_range)
        
        # Build timeline
        timeline = self._build_timeline(filtered)
        
        # Detect anomalies
        anomalies = self._detect_anomalies(filtered)
        self._stats["anomalies_detected"] += len(anomalies)
        
        # Find correlations
        correlations = self._find_correlations(filtered)
        
        # Compile findings
        findings = self._compile_findings(filtered, anomalies, correlations)
        self._stats["findings"] += len(findings)
        
        result = InvestigationResult(
            id=f"INV-{self._investigation_counter:06d}",
            investigation_type=investigation_type,
            status=InvestigationStatus.IN_PROGRESS,
            query=query,
            findings=findings,
            timeline=timeline,
            anomalies=anomalies,
            correlations=correlations,
            started=datetime.now(),
            investigator=investigator,
        )
        
        self._investigations[result.id] = result
        return result
    
    def _apply_filters(
        self,
        entries: List[Dict[str, Any]],
        filters: Dict[str, Any],
    ) -> List[Dict[str, Any]]:
        """Apply filters to entries."""
        result = entries
        
        for key, value in filters.items():
            if isinstance(value, list):
                result = [e for e in result if e.get(key) in value]
            else:
                result = [e for e in result if e.get(key) == value]
        
        return result
    
    def _apply_time_range(
        self,
        entries: List[Dict[str, Any]],
        time_range: Dict[str, datetime],
    ) -> List[Dict[str, Any]]:
        """Apply time range filter."""
        start = time_range.get("start")
        end = time_range.get("end")
        
        result = []
        for entry in entries:
            ts = entry.get("timestamp")
            if isinstance(ts, str):
                ts = datetime.fromisoformat(ts)
            
            if start and ts < start:
                continue
            if end and ts > end:
                continue
            
            result.append(entry)
        
        return result
    
    def _build_timeline(
        self,
        entries: List[Dict[str, Any]],
    ) -> List[Dict[str, Any]]:
        """Build event timeline."""
        timeline = []
        
        for entry in sorted(entries, key=lambda e: e.get("timestamp", "")):
            timeline.append({
                "timestamp": entry.get("timestamp"),
                "action": entry.get("action"),
                "actor": entry.get("actor"),
                "target": entry.get("target"),
                "outcome": entry.get("outcome"),
            })
        
        return timeline
    
    def _detect_anomalies(
        self,
        entries: List[Dict[str, Any]],
    ) -> List[Dict[str, Any]]:
        """Detect anomalies in entries."""
        anomalies = []
        
        for pattern_id, pattern in self._patterns.items():
            try:
                if pattern["condition"](entries):
                    anomalies.append({
                        "pattern": pattern_id,
                        "description": pattern["description"],
                        "severity": pattern["severity"],
                        "detected": datetime.now().isoformat(),
                    })
            except Exception:
                pass
        
        # Detect unusual actors
        actor_counts: Dict[str, int] = {}
        for entry in entries:
            actor = entry.get("actor", "unknown")
            actor_counts[actor] = actor_counts.get(actor, 0) + 1
        
        avg_count = sum(actor_counts.values()) / len(actor_counts) if actor_counts else 0
        
        for actor, count in actor_counts.items():
            if count > avg_count * 3:  # 3x average
                anomalies.append({
                    "pattern": "unusual_activity_volume",
                    "description": f"Actor {actor} has {count} entries (3x+ average)",
                    "severity": "medium",
                    "actor": actor,
                })
        
        return anomalies
    
    def _find_correlations(
        self,
        entries: List[Dict[str, Any]],
    ) -> List[Dict[str, Any]]:
        """Find correlations in entries."""
        correlations = []
        
        # Group by actor
        actors: Dict[str, List[Dict[str, Any]]] = {}
        for entry in entries:
            actor = entry.get("actor", "unknown")
            if actor not in actors:
                actors[actor] = []
            actors[actor].append(entry)
        
        # Find actors with similar patterns
        for actor1, entries1 in actors.items():
            for actor2, entries2 in actors.items():
                if actor1 >= actor2:
                    continue
                
                # Compare action patterns
                actions1 = set(e.get("action") for e in entries1)
                actions2 = set(e.get("action") for e in entries2)
                
                overlap = actions1 & actions2
                if len(overlap) > 3:
                    correlations.append({
                        "type": "similar_behavior",
                        "actors": [actor1, actor2],
                        "common_actions": list(overlap),
                    })
        
        # Find temporal correlations
        for i, entry1 in enumerate(entries):
            for entry2 in entries[i+1:i+10]:  # Check next 10
                ts1 = entry1.get("timestamp")
                ts2 = entry2.get("timestamp")
                
                if isinstance(ts1, str):
                    ts1 = datetime.fromisoformat(ts1)
                if isinstance(ts2, str):
                    ts2 = datetime.fromisoformat(ts2)
                
                if ts1 and ts2 and abs((ts2 - ts1).total_seconds()) < 5:
                    if entry1.get("actor") != entry2.get("actor"):
                        correlations.append({
                            "type": "temporal_correlation",
                            "entries": [entry1.get("id"), entry2.get("id")],
                            "time_diff_seconds": abs((ts2 - ts1).total_seconds()),
                        })
                        break
        
        return correlations[:20]  # Limit correlations
    
    def _compile_findings(
        self,
        entries: List[Dict[str, Any]],
        anomalies: List[Dict[str, Any]],
        correlations: List[Dict[str, Any]],
    ) -> List[Dict[str, Any]]:
        """Compile investigation findings."""
        findings = []
        
        # Finding from anomalies
        for anomaly in anomalies:
            if anomaly.get("severity") in ("high", "critical"):
                findings.append({
                    "type": "anomaly",
                    "severity": anomaly["severity"],
                    "description": anomaly["description"],
                    "requires_action": True,
                })
        
        # Finding from correlations
        suspicious_correlations = [
            c for c in correlations
            if c.get("type") == "similar_behavior" and len(c.get("common_actions", [])) > 5
        ]
        
        if suspicious_correlations:
            findings.append({
                "type": "correlation",
                "severity": "medium",
                "description": f"Found {len(suspicious_correlations)} suspicious behavior correlations",
                "requires_action": True,
            })
        
        # Summary findings
        failure_rate = (
            len([e for e in entries if e.get("outcome") == "failed"]) / len(entries)
            if entries else 0
        )
        
        if failure_rate > 0.3:
            findings.append({
                "type": "statistics",
                "severity": "high",
                "description": f"High failure rate: {failure_rate:.1%}",
                "requires_action": True,
            })
        
        return findings
    
    def complete_investigation(
        self,
        investigation_id: str,
        summary: str,
    ) -> Optional[InvestigationResult]:
        """Complete investigation."""
        if investigation_id not in self._investigations:
            return None
        
        investigation = self._investigations[investigation_id]
        investigation.status = InvestigationStatus.CLOSED
        investigation.completed = datetime.now()
        investigation.summary = summary
        
        return investigation
    
    def get_investigation(
        self,
        investigation_id: str,
    ) -> Optional[InvestigationResult]:
        """Get investigation by ID."""
        return self._investigations.get(investigation_id)
    
    def list_investigations(
        self,
        status: Optional[InvestigationStatus] = None,
        limit: int = 100,
    ) -> List[InvestigationResult]:
        """List investigations."""
        investigations = list(self._investigations.values())
        
        if status:
            investigations = [i for i in investigations if i.status == status]
        
        return investigations[-limit:]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get forensics statistics."""
        return {
            **self._stats,
            "open_investigations": len([
                i for i in self._investigations.values()
                if i.status in (InvestigationStatus.OPEN, InvestigationStatus.IN_PROGRESS)
            ]),
            "patterns_registered": len(self._patterns),
        }
