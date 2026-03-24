"""
Forensic Trace Reconstructor

Reconstructs complete AI operation timelines from lineage and audit data.
Enables forensic analysis and decision replay.
"""

from datetime import datetime
from typing import Dict, Any, Optional, List
import asyncio

from .schemas import ForensicTrace, LineageGraph
from .lineage import LineageTracker
from .audit_trail import AuditTrailManager


class TraceReconstructor:
    """
    Forensic reconstruction engine for AI operations.
    
    Features:
    - Timeline reconstruction from lineage
    - Decision replay capability
    - State snapshot restoration
    - Tamper detection
    - Evidence chain verification
    - Gap identification
    """
    
    def __init__(
        self,
        lineage_tracker: Optional[LineageTracker] = None,
        audit_manager: Optional[AuditTrailManager] = None,
        reconstruction_depth: int = 100
    ):
        """
        Initialize trace reconstructor.
        
        Args:
            lineage_tracker: LineageTracker instance for lineage data
            audit_manager: AuditTrailManager instance for audit data
            reconstruction_depth: Maximum depth for reconstruction
        """
        self._lineage_tracker = lineage_tracker or LineageTracker()
        self._audit_manager = audit_manager or AuditTrailManager()
        self._reconstruction_depth = reconstruction_depth
        self._lock = asyncio.Lock()
    
    async def reconstruct_request_timeline(
        self,
        request_id: str,
        include_lineage: bool = True,
        include_audit: bool = True,
        include_decisions: bool = True
    ) -> ForensicTrace:
        """
        Reconstruct complete timeline for a request.
        
        Args:
            request_id: Request ID to reconstruct
            include_lineage: Include lineage data
            include_audit: Include audit trail
            include_decisions: Include governance decisions
            
        Returns:
            ForensicTrace with reconstructed timeline
        """
        async with self._lock:
            trace_id = f"trace-{request_id}-{datetime.utcnow().strftime('%Y%m%d%H%M%S')}"
            
            # Reconstruct timeline
            timeline = []
            
            # Get lineage data
            lineage_graph = None
            if include_lineage:
                lineage_graph = await self._lineage_tracker.get_lineage(request_id)
                if lineage_graph:
                    timeline.extend(self._extract_timeline_from_lineage(lineage_graph))
            
            # Get audit data
            if include_audit:
                audit_entries = await self._audit_manager.query(
                    request_id=request_id,
                    limit=self._reconstruction_depth
                )
                timeline.extend(self._extract_timeline_from_audit(audit_entries))
            
            # Get decision data
            decisions = []
            if include_decisions:
                decision_entries = await self._audit_manager.query(
                    request_id=request_id,
                    event_types=["DECISION"],
                    limit=self._reconstruction_depth
                )
                decisions = self._extract_decisions(decision_entries)
                timeline.extend(self._extract_timeline_from_decisions(decisions))
            
            # Sort timeline by timestamp
            timeline.sort(key=lambda x: x.get("timestamp", ""))
            
            # Identify gaps
            gaps = self._identify_gaps(timeline)
            
            # Check for tampering
            tamper_checks = await self._check_tampering(request_id)
            
            # Assess reconstruction confidence
            confidence = self._assess_reconstruction_confidence(
                timeline,
                gaps,
                tamper_checks
            )
            
            # Build evidence chain
            evidence_chain = self._build_evidence_chain(timeline)
            
            return ForensicTrace(
                trace_id=trace_id,
                created_at=datetime.utcnow(),
                request_id=request_id,
                reconstruction_type="request_timeline",
                timeline=timeline,
                lineage_graph=lineage_graph,
                decisions=decisions,
                state_snapshots=[],  # Could be extended to include state snapshots
                reconstruction_confidence=confidence,
                gaps_identified=gaps,
                assumptions_made=[],
                evidence_sources=self._get_evidence_sources(
                    include_lineage, include_audit, include_decisions
                ),
                evidence_chain=evidence_chain,
                tamper_checks=tamper_checks,
                integrity_verified=len(tamper_checks.get("violations", [])) == 0
            )
    
    def _extract_timeline_from_lineage(
        self,
        lineage_graph: LineageGraph
    ) -> List[Dict[str, Any]]:
        """
        Extract timeline events from lineage graph.
        
        Args:
            lineage_graph: LineageGraph to extract from
            
        Returns:
            List of timeline events
        """
        timeline = []
        
        if lineage_graph and lineage_graph.nodes:
            for node in lineage_graph.nodes.values():
                timeline.append({
                    "timestamp": node.timestamp.isoformat(),
                    "source": "lineage",
                    "event_type": node.entity_type,
                    "lineage_type": node.lineage_type.value,
                    "entity_id": node.entity_id,
                    "operation": node.operation,
                    "metadata": node.metadata,
                    "node_id": node.node_id
                })
        
        return timeline
    
    def _extract_timeline_from_audit(
        self,
        audit_entries: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """
        Extract timeline events from audit entries.
        
        Args:
            audit_entries: Audit entries to extract from
            
        Returns:
            List of timeline events
        """
        timeline = []
        
        for entry in audit_entries:
            timeline.append({
                "timestamp": entry.get("timestamp", ""),
                "source": "audit",
                "event_type": entry.get("event_type", "UNKNOWN"),
                "action": entry.get("action", ""),
                "resource": entry.get("resource", ""),
                "outcome": entry.get("outcome", ""),
                "user_id": entry.get("user_id"),
                "metadata": entry.get("metadata", {}),
                "entry_id": entry.get("entry_id")
            })
        
        return timeline
    
    def _extract_decisions(
        self,
        decision_entries: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """
        Extract decision data from audit entries.
        
        Args:
            decision_entries: Decision audit entries
            
        Returns:
            List of decisions
        """
        decisions = []
        
        for entry in decision_entries:
            metadata = entry.get("metadata", {})
            decisions.append({
                "timestamp": entry.get("timestamp", ""),
                "decision_id": entry.get("entry_id", ""),
                "decision_type": metadata.get("decision_type", "UNKNOWN"),
                "policy_decision": entry.get("policy_decision"),
                "risk_level": entry.get("risk_level"),
                "outcome": entry.get("outcome", ""),
                "metadata": metadata
            })
        
        return decisions
    
    def _extract_timeline_from_decisions(
        self,
        decisions: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """
        Extract timeline events from decisions.
        
        Args:
            decisions: Decision data
            
        Returns:
            List of timeline events
        """
        timeline = []
        
        for decision in decisions:
            timeline.append({
                "timestamp": decision.get("timestamp", ""),
                "source": "decision",
                "event_type": "GOVERNANCE_DECISION",
                "decision_type": decision.get("decision_type"),
                "outcome": decision.get("outcome"),
                "metadata": decision.get("metadata", {})
            })
        
        return timeline
    
    def _identify_gaps(
        self,
        timeline: List[Dict[str, Any]]
    ) -> List[str]:
        """
        Identify gaps in the timeline.
        
        Args:
            timeline: Timeline to analyze
            
        Returns:
            List of identified gaps
        """
        gaps = []
        
        if not timeline:
            gaps.append("Empty timeline - no data available")
            return gaps
        
        # Check for large time gaps between events
        for i in range(1, len(timeline)):
            prev_time = datetime.fromisoformat(timeline[i-1]["timestamp"])
            curr_time = datetime.fromisoformat(timeline[i]["timestamp"])
            
            time_diff = (curr_time - prev_time).total_seconds()
            
            # Flag gaps > 60 seconds
            if time_diff > 60:
                gaps.append(
                    f"Large time gap ({time_diff:.0f}s) between "
                    f"{timeline[i-1]['event_type']} and {timeline[i]['event_type']}"
                )
        
        # Check for missing expected stages
        event_types = {event["event_type"] for event in timeline}
        
        expected_stages = ["request_received", "request_validated", "request_processed"]
        missing_stages = [stage for stage in expected_stages if stage not in event_types]
        
        if missing_stages:
            gaps.append(f"Missing expected stages: {', '.join(missing_stages)}")
        
        return gaps
    
    async def _check_tampering(
        self,
        request_id: str
    ) -> Dict[str, Any]:
        """
        Check for evidence of tampering.
        
        Args:
            request_id: Request ID to check
            
        Returns:
            Dictionary with tampering check results
        """
        tamper_checks = {
            "checks_performed": [],
            "violations": [],
            "warnings": []
        }
        
        # Check audit chain integrity
        tamper_checks["checks_performed"].append("audit_chain_integrity")
        verification = await self._audit_manager.verify_chain()
        
        if not verification.get("verified", False):
            tamper_checks["violations"].extend([
                f"Audit chain integrity violation: {error}"
                for error in verification.get("errors", [])
            ])
        
        # Check lineage checksums
        tamper_checks["checks_performed"].append("lineage_checksums")
        lineage_check = await self._lineage_tracker.verify_integrity()
        
        if not lineage_check.get("verified", False):
            tamper_checks["violations"].extend([
                f"Lineage integrity violation: {error}"
                for error in lineage_check.get("errors", [])
            ])
        
        return tamper_checks
    
    def _assess_reconstruction_confidence(
        self,
        timeline: List[Dict[str, Any]],
        gaps: List[str],
        tamper_checks: Dict[str, Any]
    ) -> float:
        """
        Assess confidence in reconstruction.
        
        Args:
            timeline: Reconstructed timeline
            gaps: Identified gaps
            tamper_checks: Tampering check results
            
        Returns:
            Confidence score (0.0-1.0)
        """
        confidence = 1.0
        
        # Reduce confidence for gaps
        confidence -= len(gaps) * 0.1
        
        # Reduce confidence for tampering violations
        confidence -= len(tamper_checks.get("violations", [])) * 0.2
        
        # Reduce confidence for warnings
        confidence -= len(tamper_checks.get("warnings", [])) * 0.05
        
        # Reduce confidence for sparse timeline
        if len(timeline) < 5:
            confidence -= 0.1
        
        # Ensure confidence stays in valid range
        return max(0.0, min(1.0, confidence))
    
    def _build_evidence_chain(
        self,
        timeline: List[Dict[str, Any]]
    ) -> List[str]:
        """
        Build evidence chain from timeline.
        
        Args:
            timeline: Timeline events
            
        Returns:
            List of evidence items
        """
        evidence_chain = []
        
        for event in timeline:
            source = event.get("source", "unknown")
            event_type = event.get("event_type", "unknown")
            timestamp = event.get("timestamp", "unknown")
            
            evidence_chain.append(
                f"[{timestamp}] {source.upper()}: {event_type}"
            )
        
        return evidence_chain
    
    def _get_evidence_sources(
        self,
        include_lineage: bool,
        include_audit: bool,
        include_decisions: bool
    ) -> List[str]:
        """
        Get list of evidence sources used.
        
        Args:
            include_lineage: Whether lineage was included
            include_audit: Whether audit was included
            include_decisions: Whether decisions were included
            
        Returns:
            List of evidence source names
        """
        sources = []
        
        if include_lineage:
            sources.append("lineage_tracker")
        if include_audit:
            sources.append("audit_trail")
        if include_decisions:
            sources.append("governance_decisions")
        
        return sources
    
    async def replay_decision(
        self,
        decision_id: str
    ) -> Dict[str, Any]:
        """
        Replay a governance decision.
        
        Args:
            decision_id: Decision ID to replay
            
        Returns:
            Dictionary with replay results
        """
        async with self._lock:
            # Get decision from audit
            entries = await self._audit_manager.query(
                request_id=decision_id,
                event_types=["DECISION"],
                limit=1
            )
            
            if not entries:
                return {
                    "success": False,
                    "error": "Decision not found"
                }
            
            decision_entry = entries[0]
            
            # Extract decision context
            context = {
                "original_decision": decision_entry.get("policy_decision"),
                "risk_level": decision_entry.get("risk_level"),
                "timestamp": decision_entry.get("timestamp"),
                "metadata": decision_entry.get("metadata", {})
            }
            
            return {
                "success": True,
                "decision_id": decision_id,
                "original_context": context,
                "replay_note": "Decision replay would re-evaluate with same context"
            }
    
    def get_statistics(self) -> Dict[str, Any]:
        """
        Get forensic reconstructor statistics.
        
        Returns:
            Dictionary with statistics
        """
        return {
            "reconstruction_depth": self._reconstruction_depth,
            "evidence_sources_available": ["lineage", "audit", "decisions"]
        }
