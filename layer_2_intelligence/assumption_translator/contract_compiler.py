"""
Contract Compiler (PROMPT 6).
Compiles outputs from PROMPTS 1-5 into canonical system contract.
"""

import anthropic
import os
from typing import List, Optional, Dict
from datetime import datetime
import json
import re

from assumption import Assumption
from logic import SystemLogic
from failure import FailureTaxonomy
from degradation import DegradationStrategy
from telemetry import TelemetryDomain
from contract import (
    SystemContract,
    ContractMetadata,
    ContractAssumption,
    ContractInput,
    ContractLogicBlock,
    ContractFailurePolicy,
    ContractDegradedMode,
    ContractTelemetrySignal,
    ContractTelemetryEvent,
    ContractTelemetryMetric
)


class ContractCompiler:
    """
    Compiles system contract from all prior PROMPT outputs.
    
    Uses Claude Sonnet 4.5 for structured synthesis.
    
    Rules:
    - Everything traces back to assumptions
    - IDs are consistent across sections
    - No new logic, just compilation
    - Strict schema enforcement
    """
    
    def __init__(self):
        """Initialize compiler with Claude client."""
        api_key = os.getenv("ANTHROPIC_API_KEY")
        if not api_key:
            raise ValueError("ANTHROPIC_API_KEY environment variable not set")
        self.client = anthropic.Anthropic(api_key=api_key)
        self.model = "claude-sonnet-4-20250514"
    
    def compile(
        self,
        system_name: str,
        version: str,
        purpose: str,
        owner: str,
        assumptions: List[Assumption],
        logic: List[SystemLogic],
        failures: List[FailureTaxonomy],
        strategies: Optional[List[DegradationStrategy]] = None,
        domains: Optional[List[TelemetryDomain]] = None
    ) -> SystemContract:
        """
        Compile all outputs into system contract.
        
        This does NOT use Claude—it's a deterministic compilation.
        Claude would add interpretation, which violates "freeze exactly as defined."
        
        Args:
            system_name: Name of the system
            version: Version string (e.g., "1.0.0")
            purpose: Purpose statement
            owner: Owner/team name
            assumptions: List from PROMPT 1
            logic: List from PROMPT 2
            failures: List from PROMPT 3
            strategies: Optional list from PROMPT 4
            domains: Optional list from PROMPT 5
        
        Returns:
            SystemContract with all components compiled
        """
        strategies = strategies or []
        domains = domains or []
        
        # Generate contract ID
        contract_id = f"CONTRACT_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        # Compile metadata
        metadata = ContractMetadata(
            system_name=system_name,
            version=version,
            purpose=purpose,
            owner=owner,
            last_compiled_date=datetime.now().isoformat()
        )
        
        # Compile assumptions
        contract_assumptions = self._compile_assumptions(assumptions)
        
        # Compile inputs from logic
        contract_inputs = self._compile_inputs(logic, assumptions)
        
        # Compile logic blocks
        contract_logic = self._compile_logic_blocks(logic)
        
        # Compile failure policies
        contract_failures = self._compile_failure_policies(failures)
        
        # Compile degraded modes
        contract_modes = self._compile_degraded_modes(strategies)
        
        # Link degraded modes to failures
        self._link_modes_to_failures(contract_failures, contract_modes)
        
        # Compile telemetry
        contract_signals, contract_events, contract_metrics = self._compile_telemetry(domains)
        
        # Create contract
        contract = SystemContract(
            contract_id=contract_id,
            metadata=metadata,
            assumptions=contract_assumptions,
            inputs=contract_inputs,
            logic_blocks=contract_logic,
            failure_policies=contract_failures,
            degraded_modes=contract_modes,
            telemetry_signals=contract_signals,
            telemetry_events=contract_events,
            telemetry_metrics=contract_metrics
        )
        
        return contract
    
    def _compile_assumptions(self, assumptions: List[Assumption]) -> List[ContractAssumption]:
        """Compile assumptions into contract format."""
        return [
            ContractAssumption(
                assumption_id=a.assumption_id,
                statement=a.statement,
                type=a.assumption_type,
                severity=a.severity,
                clarity=a.clarity,
                why_exists=a.why_exists,
                what_breaks=a.what_breaks_if_wrong
            )
            for a in assumptions
        ]
    
    def _compile_inputs(
        self,
        logic: List[SystemLogic],
        assumptions: List[Assumption]
    ) -> List[ContractInput]:
        """Extract and compile unique inputs from logic."""
        inputs_map = {}
        
        for logic_obj in logic:
            for input_name in logic_obj.inputs:
                if input_name not in inputs_map:
                    # Generate input ID
                    input_id = f"IN{len(inputs_map) + 1:03d}"
                    
                    # Try to link to assumption
                    assumption_id = logic_obj.originating_assumption_id
                    
                    inputs_map[input_name] = ContractInput(
                        input_id=input_id,
                        name=input_name,
                        data_type="string",  # Default, could be enhanced
                        source="user_provided",  # Default
                        required=True,  # Conservative default
                        validation_rules=[],
                        originating_assumption_id=assumption_id
                    )
        
        return list(inputs_map.values())
    
    def _compile_logic_blocks(self, logic: List[SystemLogic]) -> List[ContractLogicBlock]:
        """Compile logic into contract format."""
        return [
            ContractLogicBlock(
                logic_id=l.logic_id,
                description=l.description,
                originating_assumption_ids=[l.originating_assumption_id] if l.originating_assumption_id else [],
                inputs=l.inputs,
                conditions=l.conditions,
                decision_rules=l.decision_logic,
                outputs=l.outputs,
                failure_cases=[l.failure_case] if l.failure_case else [],
                confidence_level=l.confidence_level
            )
            for l in logic
        ]
    
    def _compile_failure_policies(self, failures: List[FailureTaxonomy]) -> List[ContractFailurePolicy]:
        """Compile failures into contract format."""
        return [
            ContractFailurePolicy(
                failure_case_id=f.failure_case_id,
                failure_class=f.failure_class,
                severity=f.severity,
                is_acceptable=f.is_acceptable,
                detection_method=f.detection_method,
                time_to_detection=f.time_to_detection,
                blast_radius=f.blast_radius,
                immediate_action=f.immediate_action,
                degraded_mode_id=None,  # Will be linked later
                hard_stop_condition=f.hard_stop_condition,
                automatic_recovery=f.automatic_recovery,
                manual_recovery_required=bool(f.manual_recovery),
                data_repair_required=bool(f.data_repair_required),
                originating_logic_id=f.originating_logic_id
            )
            for f in failures
        ]
    
    def _compile_degraded_modes(self, strategies: List[DegradationStrategy]) -> List[ContractDegradedMode]:
        """Compile degradation strategies into contract format."""
        modes = []
        
        for strat in strategies:
            mode_id = strat.degradation_id
            
            # Extract entry conditions from degraded mode
            entry_conditions = []
            if strat.degraded_mode.entry_condition:
                entry_conditions.append(strat.degraded_mode.entry_condition)
            
            # Extract exit criteria signals
            exit_signals = strat.exit_criteria.signals_required if strat.exit_criteria else []
            
            modes.append(ContractDegradedMode(
                mode_id=mode_id,
                failure_case_id=strat.failure_case_id,
                entry_conditions=entry_conditions,
                allowed_capabilities=strat.degraded_mode.allowed_capabilities,
                disabled_capabilities=strat.degraded_mode.disabled_capabilities,
                user_facing_behavior=strat.degraded_mode.user_facing_behavior,
                data_handling_rules=strat.degraded_mode.data_handling_rules,
                time_limit_minutes=strat.degraded_mode.time_limit_minutes,
                exit_criteria_signals=exit_signals,
                manual_approval_required=strat.exit_criteria.manual_approval_required if strat.exit_criteria else False,
                fallback_priority=strat.fallback_priority
            ))
        
        return modes
    
    def _link_modes_to_failures(
        self,
        failures: List[ContractFailurePolicy],
        modes: List[ContractDegradedMode]
    ):
        """Link degraded mode IDs to failure policies."""
        # Create mapping from failure ID to mode ID
        failure_to_mode = {dm.failure_case_id: dm.mode_id for dm in modes}
        
        # Update failure policies
        for fp in failures:
            if fp.failure_case_id in failure_to_mode:
                fp.degraded_mode_id = failure_to_mode[fp.failure_case_id]
    
    def _compile_telemetry(
        self,
        domains: List[TelemetryDomain]
    ) -> tuple[List[ContractTelemetrySignal], List[ContractTelemetryEvent], List[ContractTelemetryMetric]]:
        """Compile telemetry domains into contract format."""
        signals = []
        events = []
        metrics = []
        
        signal_counter = 1
        event_counter = 1
        metric_counter = 1
        
        for domain in domains:
            # Compile signals
            for sig in domain.signals:
                signals.append(ContractTelemetrySignal(
                    signal_id=f"SIG{signal_counter:03d}",
                    domain=domain.domain_name,
                    signal_name=sig.signal_name,
                    data_type=sig.data_type,
                    normal_range=sig.normal_range,
                    failure_threshold=sig.failure_threshold,
                    linked_failure_cases=sig.associated_failure_ids,
                    alert_severity="ERROR"  # Default
                ))
                signal_counter += 1
            
            # Compile events
            for evt in domain.events:
                # Map severity
                severity_map = {
                    'DEBUG': 'DEBUG',
                    'INFO': 'INFO',
                    'WARNING': 'WARNING',
                    'ERROR': 'ERROR',
                    'CRITICAL': 'CRITICAL'
                }
                severity = severity_map.get(evt.severity_level, 'WARNING')
                
                events.append(ContractTelemetryEvent(
                    event_id=f"EVT{event_counter:03d}",
                    domain=domain.domain_name,
                    event_name=evt.event_name,
                    trigger_condition=evt.trigger_condition,
                    severity_level=severity,
                    required_fields=evt.required_fields,
                    retention_days=30  # Default
                ))
                event_counter += 1
            
            # Compile metrics
            for met in domain.metrics:
                metrics.append(ContractTelemetryMetric(
                    metric_id=f"MET{metric_counter:03d}",
                    domain=domain.domain_name,
                    metric_name=met.metric_name,
                    definition=met.definition,
                    aggregation_method=met.aggregation_method,
                    alert_threshold=met.alert_threshold,
                    linked_failure_cases=[]  # Not directly linked in telemetry model
                ))
                metric_counter += 1
        
        return signals, events, metrics
    
    def validate_contract(self, contract: SystemContract) -> Dict:
        """
        Validate compiled contract for consistency.
        
        Args:
            contract: Compiled contract
        
        Returns:
            Dict with is_valid (bool) and issues (list)
        """
        return contract.validate_consistency()
