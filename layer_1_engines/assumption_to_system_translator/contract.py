"""
Data model for System Contract (PROMPT 6).
Canonical, machine-readable representation of the complete system.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional
from datetime import datetime
import json


@dataclass
class ContractMetadata:
    """System-level metadata for the contract."""
    system_name: str
    version: str
    purpose: str
    owner: str
    last_compiled_date: str
    assumptions_count: int = 0
    logic_blocks_count: int = 0
    failure_policies_count: int = 0
    degraded_modes_count: int = 0
    telemetry_signals_count: int = 0


@dataclass
class ContractAssumption:
    """Assumption frozen in contract."""
    assumption_id: str
    statement: str
    type: str  # User Behavior | Technical | Business | Data | Legal | Operational
    severity: str  # Low | Medium | High | Existential
    clarity: str  # Explicit | Implied
    why_exists: str
    what_breaks: str


@dataclass
class ContractInput:
    """System input frozen in contract."""
    input_id: str
    name: str
    data_type: str
    source: str
    required: bool
    validation_rules: List[str] = field(default_factory=list)
    originating_assumption_id: Optional[str] = None


@dataclass
class ContractLogicBlock:
    """Executable logic frozen in contract."""
    logic_id: str
    description: str
    originating_assumption_ids: List[str]
    inputs: List[str]
    conditions: List[str]
    decision_rules: str
    outputs: List[str]
    failure_cases: List[str]
    confidence_level: str  # Low | Medium | High


@dataclass
class ContractFailurePolicy:
    """Failure handling policy frozen in contract."""
    failure_case_id: str
    failure_class: str
    severity: str  # Low | Medium | High | Critical | Existential
    is_acceptable: bool
    detection_method: str
    time_to_detection: str  # Immediate | Delayed | Silent
    blast_radius: List[str]  # Local | System-Wide | External Users | Legal/Reputational
    immediate_action: str
    degraded_mode_id: Optional[str] = None
    hard_stop_condition: Optional[str] = None
    automatic_recovery: bool = False
    manual_recovery_required: bool = False
    data_repair_required: bool = False
    originating_logic_id: Optional[str] = None


@dataclass
class ContractDegradedMode:
    """Degradation strategy frozen in contract."""
    mode_id: str
    failure_case_id: str
    entry_conditions: List[str]
    allowed_capabilities: List[str]
    disabled_capabilities: List[str]
    user_facing_behavior: str
    data_handling_rules: str
    fallback_priority: str  # Degrade | Freeze | Rollback | Shut Down
    time_limit_minutes: Optional[int] = None
    exit_criteria_signals: List[str] = field(default_factory=list)
    manual_approval_required: bool = False


@dataclass
class ContractTelemetrySignal:
    """Telemetry signal frozen in contract."""
    signal_id: str
    domain: str  # Inputs | Logic | Outputs | Performance | Safety | Business
    signal_name: str
    data_type: str
    normal_range: str
    failure_threshold: str
    linked_failure_cases: List[str] = field(default_factory=list)
    alert_severity: str = "WARNING"  # DEBUG | INFO | WARNING | ERROR | CRITICAL


@dataclass
class ContractTelemetryEvent:
    """Log event frozen in contract."""
    event_id: str
    domain: str
    event_name: str
    trigger_condition: str
    severity_level: str  # DEBUG | INFO | WARNING | ERROR | CRITICAL
    required_fields: List[str] = field(default_factory=list)
    retention_days: int = 30


@dataclass
class ContractTelemetryMetric:
    """Aggregated metric frozen in contract."""
    metric_id: str
    domain: str
    metric_name: str
    definition: str
    aggregation_method: str  # Sum | Avg | Min | Max | Count | P50 | P95 | P99
    alert_threshold: str
    linked_failure_cases: List[str] = field(default_factory=list)


@dataclass
class SystemContract:
    """
    Complete system contract.
    
    This is the canonical, machine-readable representation of the system
    compiled from all PROMPT 1-5 outputs.
    
    Rules:
    - Everything traces back to assumptions
    - IDs are consistent across sections
    - No ambiguity, no missing fields
    - Strict schema enforcement
    """
    
    contract_id: str
    metadata: ContractMetadata
    assumptions: List[ContractAssumption] = field(default_factory=list)
    inputs: List[ContractInput] = field(default_factory=list)
    logic_blocks: List[ContractLogicBlock] = field(default_factory=list)
    failure_policies: List[ContractFailurePolicy] = field(default_factory=list)
    degraded_modes: List[ContractDegradedMode] = field(default_factory=list)
    telemetry_signals: List[ContractTelemetrySignal] = field(default_factory=list)
    telemetry_events: List[ContractTelemetryEvent] = field(default_factory=list)
    telemetry_metrics: List[ContractTelemetryMetric] = field(default_factory=list)
    
    def to_dict(self) -> Dict:
        """Convert contract to dictionary."""
        return {
            'contract_id': self.contract_id,
            'metadata': {
                'system_name': self.metadata.system_name,
                'version': self.metadata.version,
                'purpose': self.metadata.purpose,
                'owner': self.metadata.owner,
                'last_compiled_date': self.metadata.last_compiled_date,
                'assumptions_count': len(self.assumptions),
                'logic_blocks_count': len(self.logic_blocks),
                'failure_policies_count': len(self.failure_policies),
                'degraded_modes_count': len(self.degraded_modes),
                'telemetry_signals_count': len(self.telemetry_signals),
                'telemetry_events_count': len(self.telemetry_events),
                'telemetry_metrics_count': len(self.telemetry_metrics)
            },
            'assumptions': [
                {
                    'assumption_id': a.assumption_id,
                    'statement': a.statement,
                    'type': a.type,
                    'severity': a.severity,
                    'clarity': a.clarity,
                    'why_exists': a.why_exists,
                    'what_breaks': a.what_breaks
                }
                for a in self.assumptions
            ],
            'inputs': [
                {
                    'input_id': i.input_id,
                    'name': i.name,
                    'data_type': i.data_type,
                    'source': i.source,
                    'required': i.required,
                    'validation_rules': i.validation_rules,
                    'originating_assumption_id': i.originating_assumption_id
                }
                for i in self.inputs
            ],
            'logic_blocks': [
                {
                    'logic_id': lb.logic_id,
                    'description': lb.description,
                    'originating_assumption_ids': lb.originating_assumption_ids,
                    'inputs': lb.inputs,
                    'conditions': lb.conditions,
                    'decision_rules': lb.decision_rules,
                    'outputs': lb.outputs,
                    'failure_cases': lb.failure_cases,
                    'confidence_level': lb.confidence_level
                }
                for lb in self.logic_blocks
            ],
            'failure_policies': [
                {
                    'failure_case_id': fp.failure_case_id,
                    'failure_class': fp.failure_class,
                    'severity': fp.severity,
                    'is_acceptable': fp.is_acceptable,
                    'detection_method': fp.detection_method,
                    'time_to_detection': fp.time_to_detection,
                    'blast_radius': fp.blast_radius,
                    'immediate_action': fp.immediate_action,
                    'degraded_mode_id': fp.degraded_mode_id,
                    'hard_stop_condition': fp.hard_stop_condition,
                    'automatic_recovery': fp.automatic_recovery,
                    'manual_recovery_required': fp.manual_recovery_required,
                    'data_repair_required': fp.data_repair_required,
                    'originating_logic_id': fp.originating_logic_id
                }
                for fp in self.failure_policies
            ],
            'degraded_modes': [
                {
                    'mode_id': dm.mode_id,
                    'failure_case_id': dm.failure_case_id,
                    'entry_conditions': dm.entry_conditions,
                    'allowed_capabilities': dm.allowed_capabilities,
                    'disabled_capabilities': dm.disabled_capabilities,
                    'user_facing_behavior': dm.user_facing_behavior,
                    'data_handling_rules': dm.data_handling_rules,
                    'time_limit_minutes': dm.time_limit_minutes,
                    'exit_criteria_signals': dm.exit_criteria_signals,
                    'manual_approval_required': dm.manual_approval_required,
                    'fallback_priority': dm.fallback_priority
                }
                for dm in self.degraded_modes
            ],
            'telemetry_signals': [
                {
                    'signal_id': ts.signal_id,
                    'domain': ts.domain,
                    'signal_name': ts.signal_name,
                    'data_type': ts.data_type,
                    'normal_range': ts.normal_range,
                    'failure_threshold': ts.failure_threshold,
                    'linked_failure_cases': ts.linked_failure_cases,
                    'alert_severity': ts.alert_severity
                }
                for ts in self.telemetry_signals
            ],
            'telemetry_events': [
                {
                    'event_id': te.event_id,
                    'domain': te.domain,
                    'event_name': te.event_name,
                    'trigger_condition': te.trigger_condition,
                    'severity_level': te.severity_level,
                    'required_fields': te.required_fields,
                    'retention_days': te.retention_days
                }
                for te in self.telemetry_events
            ],
            'telemetry_metrics': [
                {
                    'metric_id': tm.metric_id,
                    'domain': tm.domain,
                    'metric_name': tm.metric_name,
                    'definition': tm.definition,
                    'aggregation_method': tm.aggregation_method,
                    'alert_threshold': tm.alert_threshold,
                    'linked_failure_cases': tm.linked_failure_cases
                }
                for tm in self.telemetry_metrics
            ]
        }
    
    def to_json(self) -> str:
        """Convert contract to JSON string."""
        return json.dumps(self.to_dict(), indent=2)
    
    def to_human_readable(self) -> str:
        """Convert contract to human-readable specification."""
        lines = []
        lines.append("=" * 60)
        lines.append("SYSTEM CONTRACT")
        lines.append("=" * 60)
        lines.append("")
        
        # Metadata
        lines.append("System Metadata:")
        lines.append(f"  System Name: {self.metadata.system_name}")
        lines.append(f"  Version: {self.metadata.version}")
        lines.append(f"  Purpose: {self.metadata.purpose}")
        lines.append(f"  Owner: {self.metadata.owner}")
        lines.append(f"  Last Compiled: {self.metadata.last_compiled_date}")
        lines.append(f"  Assumptions: {len(self.assumptions)}")
        lines.append(f"  Logic Blocks: {len(self.logic_blocks)}")
        lines.append(f"  Failure Policies: {len(self.failure_policies)}")
        lines.append(f"  Degraded Modes: {len(self.degraded_modes)}")
        lines.append(f"  Telemetry Signals: {len(self.telemetry_signals)}")
        lines.append("")
        
        # Assumptions
        if self.assumptions:
            lines.append("Assumptions:")
            for a in self.assumptions:
                lines.append(f"  [{a.assumption_id}] {a.severity}")
                lines.append(f"    Statement: {a.statement}")
                lines.append(f"    Type: {a.type}")
                lines.append(f"    What Breaks: {a.what_breaks}")
                lines.append("")
        
        # Logic Blocks
        if self.logic_blocks:
            lines.append("Logic Blocks:")
            for lb in self.logic_blocks:
                lines.append(f"  [{lb.logic_id}] {lb.description}")
                lines.append(f"    Assumptions: {', '.join(lb.originating_assumption_ids)}")
                lines.append(f"    Inputs: {', '.join(lb.inputs)}")
                lines.append(f"    Outputs: {', '.join(lb.outputs)}")
                lines.append(f"    Confidence: {lb.confidence_level}")
                lines.append("")
        
        # Failure Policies
        if self.failure_policies:
            lines.append("Failure Policies:")
            for fp in self.failure_policies:
                lines.append(f"  [{fp.failure_case_id}] {fp.failure_class} - {fp.severity}")
                lines.append(f"    Acceptable: {fp.is_acceptable}")
                lines.append(f"    Detection: {fp.detection_method} ({fp.time_to_detection})")
                lines.append(f"    Degraded Mode: {fp.degraded_mode_id or 'None'}")
                lines.append("")
        
        # Degraded Modes
        if self.degraded_modes:
            lines.append("Degraded Modes:")
            for dm in self.degraded_modes:
                lines.append(f"  [{dm.mode_id}] Priority: {dm.fallback_priority}")
                lines.append(f"    Failure: {dm.failure_case_id}")
                lines.append(f"    Disabled: {', '.join(dm.disabled_capabilities)}")
                lines.append(f"    Time Limit: {dm.time_limit_minutes or 'None'} minutes")
                lines.append("")
        
        # Telemetry
        if self.telemetry_signals:
            lines.append("Telemetry Signals:")
            for ts in self.telemetry_signals:
                lines.append(f"  [{ts.signal_id}] {ts.signal_name}")
                lines.append(f"    Domain: {ts.domain}")
                lines.append(f"    Threshold: {ts.failure_threshold}")
                lines.append(f"    Linked Failures: {', '.join(ts.linked_failure_cases) if ts.linked_failure_cases else 'None'}")
                lines.append("")
        
        lines.append("=" * 60)
        return "\n".join(lines)
    
    def validate_consistency(self) -> Dict:
        """
        Validate contract for ID consistency and completeness.
        
        Returns:
            Dict with is_valid (bool) and issues (list)
        """
        issues = []
        
        # Check assumption IDs referenced in logic blocks exist
        assumption_ids = {a.assumption_id for a in self.assumptions}
        for lb in self.logic_blocks:
            for aid in lb.originating_assumption_ids:
                if aid not in assumption_ids:
                    issues.append(f"Logic {lb.logic_id} references non-existent assumption {aid}")
        
        # Check failure case IDs referenced in degraded modes exist
        failure_ids = {fp.failure_case_id for fp in self.failure_policies}
        for dm in self.degraded_modes:
            if dm.failure_case_id not in failure_ids:
                issues.append(f"Degraded mode {dm.mode_id} references non-existent failure {dm.failure_case_id}")
        
        # Check degraded mode IDs referenced in failure policies exist
        mode_ids = {dm.mode_id for dm in self.degraded_modes}
        for fp in self.failure_policies:
            if fp.degraded_mode_id and fp.degraded_mode_id not in mode_ids:
                issues.append(f"Failure {fp.failure_case_id} references non-existent mode {fp.degraded_mode_id}")
        
        # Check telemetry signals reference valid failure cases
        for ts in self.telemetry_signals:
            for fid in ts.linked_failure_cases:
                if fid not in failure_ids:
                    issues.append(f"Signal {ts.signal_id} references non-existent failure {fid}")
        
        return {
            'is_valid': len(issues) == 0,
            'issues': issues
        }
