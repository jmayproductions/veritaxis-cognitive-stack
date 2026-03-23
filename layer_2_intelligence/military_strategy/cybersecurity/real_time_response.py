"""
Real-Time Response
==================

Automated threat mitigation and incident response.
Implements concepts from "AI for Military Applications with Blockchain" (Ch. 10, pages 350-360)

Key capabilities:
- Automated threat mitigation
- Incident response orchestration
- Containment strategies
- Recovery procedures
- Response playbooks
- Action prioritization

Usage:
    from core.intelligence.military.cybersecurity import RealTimeResponse, IncidentSeverity

    responder = RealTimeResponse()
    incident = responder.create_incident(
        threat_type="ransomware",
        severity=IncidentSeverity.CRITICAL,
        affected_systems=["server-01", "server-02"]
    )
    actions = responder.respond_to_incident(incident.incident_id)
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from typing import Any, Dict, List, Optional, Set, Tuple
import hashlib

try:
    from ...base_module import BaseModule
except ImportError:
    class BaseModule:
        def __init__(self, config=None):
            self.config = config or {}


class IncidentSeverity(Enum):
    """Incident severity levels."""
    INFO = 1
    LOW = 2
    MODERATE = 3
    HIGH = 4
    CRITICAL = 5


class ResponseActionType(Enum):
    """Types of response actions."""
    BLOCK_IP = "block_ip"
    BLOCK_DOMAIN = "block_domain"
    ISOLATE_SYSTEM = "isolate_system"
    KILL_PROCESS = "kill_process"
    QUARANTINE_FILE = "quarantine_file"
    DISABLE_ACCOUNT = "disable_account"
    RESET_PASSWORD = "reset_password"
    ENABLE_LOGGING = "enable_logging"
    ALERT_ADMIN = "alert_admin"
    SNAPSHOT_SYSTEM = "snapshot_system"
    RESTORE_BACKUP = "restore_backup"
    NETWORK_SEGMENTATION = "network_segmentation"
    TRAFFIC_FILTERING = "traffic_filtering"
    PATCH_SYSTEM = "patch_system"
    FORENSIC_CAPTURE = "forensic_capture"


class IncidentStatus(Enum):
    """Incident lifecycle status."""
    DETECTED = "detected"
    ANALYZING = "analyzing"
    CONTAINING = "containing"
    ERADICATING = "eradicating"
    RECOVERING = "recovering"
    RESOLVED = "resolved"
    CLOSED = "closed"


class MitigationStrategy(Enum):
    """Mitigation strategies."""
    IMMEDIATE_ISOLATION = "immediate_isolation"
    GRADUAL_CONTAINMENT = "gradual_containment"
    MONITOR_ONLY = "monitor_only"
    BLOCK_AND_ALERT = "block_and_alert"
    SURGICAL_REMOVAL = "surgical_removal"
    FULL_RECOVERY = "full_recovery"


@dataclass
class ResponseAction:
    """Individual response action."""
    action_id: str
    action_type: ResponseActionType
    priority: int  # 1-5, 5 is highest
    target: str
    description: str
    automated: bool = True
    status: str = "pending"  # pending, executing, completed, failed
    timestamp: datetime = field(default_factory=datetime.utcnow)
    execution_time: Optional[float] = None
    result: Optional[str] = None


@dataclass
class IncidentReport:
    """Incident report."""
    incident_id: str
    threat_type: str
    severity: IncidentSeverity
    affected_systems: List[str]
    indicators: List[str]
    timeline: List[Tuple[datetime, str]]
    actions_taken: List[ResponseAction]
    status: IncidentStatus
    detected_at: datetime
    resolved_at: Optional[datetime] = None
    impact_assessment: str = ""
    root_cause: str = ""
    lessons_learned: List[str] = field(default_factory=list)


class RealTimeResponse(BaseModule):
    """
    Real-time automated response system.
    
    Features from book (Chapter 10, pages 350-360):
    1. Automated Mitigation - Immediate threat response
    2. Incident Orchestration - Multi-step response workflows
    3. Containment Strategies - Isolation and segmentation
    4. Recovery Procedures - System restoration
    5. Playbook Execution - Pre-defined response plans
    6. Action Prioritization - Risk-based ordering
    """

    # Response time targets (seconds)
    CRITICAL_RESPONSE_TIME = 10
    HIGH_RESPONSE_TIME = 60
    MODERATE_RESPONSE_TIME = 300
    
    # Playbooks: threat_type → list of actions
    RESPONSE_PLAYBOOKS = {
        "ransomware": [
            (ResponseActionType.ISOLATE_SYSTEM, 5),
            (ResponseActionType.SNAPSHOT_SYSTEM, 5),
            (ResponseActionType.KILL_PROCESS, 4),
            (ResponseActionType.BLOCK_IP, 4),
            (ResponseActionType.FORENSIC_CAPTURE, 3),
            (ResponseActionType.ALERT_ADMIN, 3),
            (ResponseActionType.RESTORE_BACKUP, 2),
        ],
        "malware": [
            (ResponseActionType.QUARANTINE_FILE, 5),
            (ResponseActionType.KILL_PROCESS, 4),
            (ResponseActionType.ISOLATE_SYSTEM, 4),
            (ResponseActionType.ENABLE_LOGGING, 3),
            (ResponseActionType.FORENSIC_CAPTURE, 3),
            (ResponseActionType.PATCH_SYSTEM, 2),
        ],
        "dos": [
            (ResponseActionType.BLOCK_IP, 5),
            (ResponseActionType.TRAFFIC_FILTERING, 5),
            (ResponseActionType.NETWORK_SEGMENTATION, 4),
            (ResponseActionType.ALERT_ADMIN, 3),
        ],
        "apt": [
            (ResponseActionType.SNAPSHOT_SYSTEM, 5),
            (ResponseActionType.FORENSIC_CAPTURE, 5),
            (ResponseActionType.ENABLE_LOGGING, 4),
            (ResponseActionType.ISOLATE_SYSTEM, 4),
            (ResponseActionType.DISABLE_ACCOUNT, 3),
            (ResponseActionType.RESET_PASSWORD, 3),
            (ResponseActionType.ALERT_ADMIN, 3),
        ],
        "credential_theft": [
            (ResponseActionType.DISABLE_ACCOUNT, 5),
            (ResponseActionType.RESET_PASSWORD, 5),
            (ResponseActionType.ENABLE_LOGGING, 4),
            (ResponseActionType.FORENSIC_CAPTURE, 3),
            (ResponseActionType.ALERT_ADMIN, 3),
        ],
        "data_exfiltration": [
            (ResponseActionType.BLOCK_IP, 5),
            (ResponseActionType.ISOLATE_SYSTEM, 5),
            (ResponseActionType.NETWORK_SEGMENTATION, 4),
            (ResponseActionType.FORENSIC_CAPTURE, 4),
            (ResponseActionType.ALERT_ADMIN, 3),
        ],
    }

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        
        # Incident tracking
        self.incidents: Dict[str, IncidentReport] = {}
        self.active_incidents: Set[str] = set()
        
        # Response actions
        self.pending_actions: List[ResponseAction] = []
        self.completed_actions: List[ResponseAction] = []
        
        # Blocked entities
        self.blocked_ips: Set[str] = set()
        self.blocked_domains: Set[str] = set()
        self.isolated_systems: Set[str] = set()
        
        # Statistics
        self.total_incidents: int = 0
        self.incidents_resolved: int = 0
        self.actions_executed: int = 0
        self.avg_response_time: float = 0.0

    def create_incident(
        self,
        threat_type: str,
        severity: IncidentSeverity,
        affected_systems: List[str],
        indicators: Optional[List[str]] = None,
    ) -> IncidentReport:
        """Create new security incident."""
        incident_id = self._generate_incident_id(threat_type)
        
        incident = IncidentReport(
            incident_id=incident_id,
            threat_type=threat_type,
            severity=severity,
            affected_systems=affected_systems,
            indicators=indicators or [],
            timeline=[(datetime.utcnow(), "Incident detected")],
            actions_taken=[],
            status=IncidentStatus.DETECTED,
            detected_at=datetime.utcnow(),
        )
        
        self.incidents[incident_id] = incident
        self.active_incidents.add(incident_id)
        self.total_incidents += 1
        
        return incident

    def respond_to_incident(self, incident_id: str) -> List[ResponseAction]:
        """
        Execute automated response to incident.
        
        Process:
        1. Assess severity
        2. Select mitigation strategy
        3. Execute playbook
        4. Monitor and adjust
        """
        if incident_id not in self.incidents:
            raise ValueError(f"Unknown incident: {incident_id}")
        
        incident = self.incidents[incident_id]
        
        # Update status
        self._update_incident_status(incident, IncidentStatus.ANALYZING)
        
        # Select mitigation strategy
        strategy = self._select_strategy(incident)
        
        # Generate response actions from playbook
        actions = self._generate_response_actions(incident, strategy)
        
        # Execute actions
        self._update_incident_status(incident, IncidentStatus.CONTAINING)
        executed_actions = self._execute_actions(incident, actions)
        
        # Update incident
        incident.actions_taken.extend(executed_actions)
        
        return executed_actions

    def _select_strategy(self, incident: IncidentReport) -> MitigationStrategy:
        """Select mitigation strategy based on incident characteristics."""
        # Critical severity → immediate isolation
        if incident.severity == IncidentSeverity.CRITICAL:
            return MitigationStrategy.IMMEDIATE_ISOLATION
        
        # Ransomware/malware → immediate isolation
        if incident.threat_type in ["ransomware", "malware"]:
            return MitigationStrategy.IMMEDIATE_ISOLATION
        
        # APT → surgical removal (avoid alerting attacker)
        if incident.threat_type == "apt":
            return MitigationStrategy.SURGICAL_REMOVAL
        
        # DoS → block and alert
        if incident.threat_type in ["dos", "ddos"]:
            return MitigationStrategy.BLOCK_AND_ALERT
        
        # High severity → gradual containment
        if incident.severity == IncidentSeverity.HIGH:
            return MitigationStrategy.GRADUAL_CONTAINMENT
        
        # Default → monitor
        return MitigationStrategy.MONITOR_ONLY

    def _generate_response_actions(
        self,
        incident: IncidentReport,
        strategy: MitigationStrategy,
    ) -> List[ResponseAction]:
        """Generate response actions from playbook."""
        actions = []
        
        # Get playbook for threat type
        playbook = self.RESPONSE_PLAYBOOKS.get(
            incident.threat_type,
            [(ResponseActionType.ALERT_ADMIN, 5)]
        )
        
        # Adjust actions based on strategy
        if strategy == MitigationStrategy.MONITOR_ONLY:
            # Only monitoring actions
            playbook = [
                (ResponseActionType.ENABLE_LOGGING, 5),
                (ResponseActionType.ALERT_ADMIN, 4),
            ]
        elif strategy == MitigationStrategy.SURGICAL_REMOVAL:
            # Careful, stealthy actions
            playbook = [a for a in playbook if a[0] not in {
                ResponseActionType.ALERT_ADMIN,  # Might alert attacker
            }]
        
        # Create action objects
        for i, (action_type, priority) in enumerate(playbook):
            # Determine target
            if action_type in {ResponseActionType.ISOLATE_SYSTEM, ResponseActionType.SNAPSHOT_SYSTEM}:
                targets = incident.affected_systems
            elif action_type == ResponseActionType.BLOCK_IP:
                targets = [ind for ind in incident.indicators if self._is_ip(ind)]
            elif action_type == ResponseActionType.BLOCK_DOMAIN:
                targets = [ind for ind in incident.indicators if self._is_domain(ind)]
            else:
                targets = incident.affected_systems[:1]  # First system
            
            # Create action for each target
            for target in targets:
                action = ResponseAction(
                    action_id=f"{incident.incident_id}_ACT_{len(actions):03d}",
                    action_type=action_type,
                    priority=priority,
                    target=target,
                    description=self._describe_action(action_type, target),
                    automated=self._is_automated(action_type),
                )
                actions.append(action)
        
        # Sort by priority
        actions.sort(key=lambda a: a.priority, reverse=True)
        
        return actions

    def _execute_actions(
        self,
        incident: IncidentReport,
        actions: List[ResponseAction],
    ) -> List[ResponseAction]:
        """Execute response actions."""
        executed = []
        start_time = datetime.utcnow()
        
        for action in actions:
            if action.automated:
                # Execute automated action
                success = self._execute_action(action)
                
                action.status = "completed" if success else "failed"
                action.execution_time = (datetime.utcnow() - action.timestamp).total_seconds()
                
                executed.append(action)
                self.completed_actions.append(action)
                self.actions_executed += 1
                
                # Add to timeline
                incident.timeline.append((
                    datetime.utcnow(),
                    f"Action: {action.action_type.value} on {action.target}"
                ))
            else:
                # Queue for manual execution
                self.pending_actions.append(action)
        
        # Update average response time
        total_time = (datetime.utcnow() - start_time).total_seconds()
        self.avg_response_time = (
            (self.avg_response_time * (self.incidents_resolved) + total_time) /
            (self.incidents_resolved + 1)
        )
        
        return executed

    def _execute_action(self, action: ResponseAction) -> bool:
        """Execute individual action (simulation)."""
        # In real system, would execute actual security actions
        
        if action.action_type == ResponseActionType.BLOCK_IP:
            self.blocked_ips.add(action.target)
            action.result = f"IP {action.target} blocked"
            return True
        
        elif action.action_type == ResponseActionType.BLOCK_DOMAIN:
            self.blocked_domains.add(action.target)
            action.result = f"Domain {action.target} blocked"
            return True
        
        elif action.action_type == ResponseActionType.ISOLATE_SYSTEM:
            self.isolated_systems.add(action.target)
            action.result = f"System {action.target} isolated"
            return True
        
        elif action.action_type == ResponseActionType.KILL_PROCESS:
            action.result = f"Process killed on {action.target}"
            return True
        
        elif action.action_type == ResponseActionType.QUARANTINE_FILE:
            action.result = f"File quarantined on {action.target}"
            return True
        
        elif action.action_type == ResponseActionType.DISABLE_ACCOUNT:
            action.result = f"Account disabled: {action.target}"
            return True
        
        elif action.action_type == ResponseActionType.SNAPSHOT_SYSTEM:
            action.result = f"Snapshot created for {action.target}"
            return True
        
        elif action.action_type == ResponseActionType.FORENSIC_CAPTURE:
            action.result = f"Forensic data captured from {action.target}"
            return True
        
        elif action.action_type == ResponseActionType.ENABLE_LOGGING:
            action.result = f"Enhanced logging enabled on {action.target}"
            return True
        
        elif action.action_type == ResponseActionType.ALERT_ADMIN:
            action.result = f"Administrator alerted about {action.target}"
            return True
        
        else:
            action.result = f"Action {action.action_type.value} simulated"
            return True

    def resolve_incident(self, incident_id: str, root_cause: str = "", lessons_learned: Optional[List[str]] = None):
        """Mark incident as resolved."""
        if incident_id not in self.incidents:
            raise ValueError(f"Unknown incident: {incident_id}")
        
        incident = self.incidents[incident_id]
        
        # Update status
        self._update_incident_status(incident, IncidentStatus.RESOLVED)
        
        incident.resolved_at = datetime.utcnow()
        incident.root_cause = root_cause
        incident.lessons_learned = lessons_learned or []
        
        # Remove from active
        if incident_id in self.active_incidents:
            self.active_incidents.remove(incident_id)
        
        self.incidents_resolved += 1

    def _update_incident_status(self, incident: IncidentReport, status: IncidentStatus):
        """Update incident status."""
        incident.status = status
        incident.timeline.append((datetime.utcnow(), f"Status: {status.value}"))

    def _describe_action(self, action_type: ResponseActionType, target: str) -> str:
        """Generate action description."""
        descriptions = {
            ResponseActionType.BLOCK_IP: f"Block IP address {target}",
            ResponseActionType.BLOCK_DOMAIN: f"Block domain {target}",
            ResponseActionType.ISOLATE_SYSTEM: f"Isolate system {target} from network",
            ResponseActionType.KILL_PROCESS: f"Terminate malicious process on {target}",
            ResponseActionType.QUARANTINE_FILE: f"Quarantine suspicious file on {target}",
            ResponseActionType.DISABLE_ACCOUNT: f"Disable user account {target}",
            ResponseActionType.SNAPSHOT_SYSTEM: f"Create forensic snapshot of {target}",
            ResponseActionType.FORENSIC_CAPTURE: f"Capture forensic evidence from {target}",
            ResponseActionType.ENABLE_LOGGING: f"Enable enhanced logging on {target}",
            ResponseActionType.ALERT_ADMIN: f"Send alert to administrators about {target}",
        }
        return descriptions.get(action_type, f"Execute {action_type.value} on {target}")

    def _is_automated(self, action_type: ResponseActionType) -> bool:
        """Check if action can be automated."""
        # Some actions require manual approval
        manual_actions = {
            ResponseActionType.RESTORE_BACKUP,
            ResponseActionType.PATCH_SYSTEM,
        }
        return action_type not in manual_actions

    def _is_ip(self, indicator: str) -> bool:
        """Check if indicator is IP address."""
        parts = indicator.split(".")
        return len(parts) == 4 and all(p.isdigit() and 0 <= int(p) <= 255 for p in parts)

    def _is_domain(self, indicator: str) -> bool:
        """Check if indicator is domain."""
        return "." in indicator and not self._is_ip(indicator)

    def _generate_incident_id(self, threat_type: str) -> str:
        """Generate unique incident ID."""
        data = f"{threat_type}_{datetime.utcnow().isoformat()}_{self.total_incidents}"
        return f"INC_{hashlib.md5(data.encode()).hexdigest()[:12].upper()}"

    def get_incident_report(self, incident_id: str) -> Optional[IncidentReport]:
        """Get detailed incident report."""
        return self.incidents.get(incident_id)

    def get_active_incidents(self) -> List[IncidentReport]:
        """Get all active incidents."""
        return [self.incidents[iid] for iid in self.active_incidents]

    def get_statistics(self) -> Dict[str, Any]:
        """Get response statistics."""
        # Calculate resolution rate
        if self.total_incidents > 0:
            resolution_rate = self.incidents_resolved / self.total_incidents
        else:
            resolution_rate = 0.0
        
        # Count by severity
        severity_counts = {sev: 0 for sev in IncidentSeverity}
        for incident in self.incidents.values():
            severity_counts[incident.severity] += 1
        
        return {
            "total_incidents": self.total_incidents,
            "active_incidents": len(self.active_incidents),
            "resolved_incidents": self.incidents_resolved,
            "resolution_rate": resolution_rate,
            "actions_executed": self.actions_executed,
            "avg_response_time": self.avg_response_time,
            "blocked_ips": len(self.blocked_ips),
            "isolated_systems": len(self.isolated_systems),
            "critical_incidents": severity_counts[IncidentSeverity.CRITICAL],
        }


# Example usage
if __name__ == "__main__":
    print("=== REAL-TIME RESPONSE DEMO ===\n")
    
    responder = RealTimeResponse()
    
    print("=== INCIDENT 1: Ransomware Attack ===")
    
    incident1 = responder.create_incident(
        threat_type="ransomware",
        severity=IncidentSeverity.CRITICAL,
        affected_systems=["server-01", "server-02", "workstation-10"],
        indicators=["192.168.1.100", "malware.evil.com"],
    )
    
    print(f"Incident ID: {incident1.incident_id}")
    print(f"Severity: {incident1.severity.name}")
    print(f"Affected: {', '.join(incident1.affected_systems)}")
    
    print("\nExecuting automated response...")
    actions = responder.respond_to_incident(incident1.incident_id)
    
    print(f"\nActions executed: {len(actions)}")
    for action in actions[:5]:  # Show first 5
        print(f"  [{action.priority}] {action.description}")
        print(f"      Status: {action.status}, Result: {action.result}")
    
    print("\n=== INCIDENT 2: APT Detection ===")
    
    incident2 = responder.create_incident(
        threat_type="apt",
        severity=IncidentSeverity.HIGH,
        affected_systems=["database-server"],
        indicators=["attacker@evil.com", "203.0.113.50"],
    )
    
    print(f"Incident ID: {incident2.incident_id}")
    print(f"Severity: {incident2.severity.name}")
    
    print("\nExecuting surgical response...")
    actions2 = responder.respond_to_incident(incident2.incident_id)
    
    print(f"\nActions executed: {len(actions2)}")
    for action in actions2[:5]:
        print(f"  [{action.priority}] {action.description}")
        print(f"      Status: {action.status}")
    
    print("\n=== INCIDENT 3: DoS Attack ===")
    
    incident3 = responder.create_incident(
        threat_type="dos",
        severity=IncidentSeverity.HIGH,
        affected_systems=["web-server"],
        indicators=["198.51.100.75", "198.51.100.76"],
    )
    
    print(f"Incident ID: {incident3.incident_id}")
    
    actions3 = responder.respond_to_incident(incident3.incident_id)
    print(f"Actions executed: {len(actions3)}")
    
    # Resolve incident
    responder.resolve_incident(
        incident3.incident_id,
        root_cause="Botnet attack from compromised IoT devices",
        lessons_learned=[
            "Implement rate limiting",
            "Update firewall rules",
            "Deploy DDoS mitigation"
        ]
    )
    print(f"Status: {incident3.status.value}")
    
    print("\n=== ACTIVE INCIDENTS ===")
    active = responder.get_active_incidents()
    print(f"Active incidents: {len(active)}")
    for inc in active:
        print(f"  - {inc.incident_id}: {inc.threat_type} ({inc.severity.name})")
    
    print("\n=== INCIDENT TIMELINE (Incident 1) ===")
    for timestamp, event in incident1.timeline:
        print(f"  {timestamp.strftime('%H:%M:%S')} - {event}")
    
    print("\n=== BLOCKED ENTITIES ===")
    print(f"Blocked IPs: {', '.join(list(responder.blocked_ips)[:5])}")
    print(f"Blocked domains: {', '.join(list(responder.blocked_domains)[:5])}")
    print(f"Isolated systems: {', '.join(list(responder.isolated_systems)[:5])}")
    
    print("\n=== STATISTICS ===")
    stats = responder.get_statistics()
    print(f"Total incidents: {stats['total_incidents']}")
    print(f"Active incidents: {stats['active_incidents']}")
    print(f"Resolved incidents: {stats['resolved_incidents']}")
    print(f"Resolution rate: {stats['resolution_rate']:.1%}")
    print(f"Actions executed: {stats['actions_executed']}")
    print(f"Avg response time: {stats['avg_response_time']:.2f}s")
    print(f"Blocked IPs: {stats['blocked_ips']}")
    print(f"Isolated systems: {stats['isolated_systems']}")
