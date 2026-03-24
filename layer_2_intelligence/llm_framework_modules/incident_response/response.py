"""
Response Orchestration
=====================

Automated and manual response orchestration with playbooks,
containment, remediation, and recovery.
"""

from typing import Dict, List, Optional, Any, Callable
from datetime import datetime, timedelta
from enum import Enum
from dataclasses import dataclass, field


class ContainmentStrategy(Enum):
    """Containment strategies"""
    ISOLATE = "isolate"               # Isolate affected components
    THROTTLE = "throttle"             # Rate limit/throttle
    DISABLE = "disable"               # Disable functionality
    REDIRECT = "redirect"             # Redirect traffic
    QUARANTINE = "quarantine"         # Quarantine data/users
    FAILOVER = "failover"             # Failover to backup


@dataclass
class PlaybookStep:
    """Step in response playbook"""
    step_id: str
    name: str
    description: str
    action_type: str
    required: bool = True
    automated: bool = False
    timeout_minutes: Optional[int] = None
    
    # Conditions
    preconditions: List[str] = field(default_factory=list)
    
    # Execution
    executor: Optional[Callable] = None
    parameters: Dict[str, Any] = field(default_factory=dict)
    
    # Status tracking
    executed: bool = False
    execution_time: Optional[datetime] = None
    result: Optional[Dict[str, Any]] = None
    error: Optional[str] = None


@dataclass
class ResponsePlaybook:
    """Incident response playbook"""
    playbook_id: str
    name: str
    description: str
    incident_categories: List[str]
    severity_levels: List[str]
    
    # Steps
    steps: List[PlaybookStep] = field(default_factory=list)
    
    # Metadata
    version: str = "1.0"
    author: Optional[str] = None
    last_updated: datetime = field(default_factory=datetime.now)
    
    def add_step(self, step: PlaybookStep):
        """Add step to playbook"""
        self.steps.append(step)


@dataclass
class RemediationAction:
    """Remediation action"""
    action_id: str
    action_type: str
    description: str
    target: str  # What to remediate
    method: str  # How to remediate
    automated: bool = False
    
    # Execution
    executor: Optional[Callable] = None
    parameters: Dict[str, Any] = field(default_factory=dict)
    
    # Validation
    verification_required: bool = True
    verification_method: Optional[Callable] = None


@dataclass
class RecoveryPlan:
    """Recovery plan"""
    plan_id: str
    description: str
    objectives: List[str] = field(default_factory=list)
    steps: List[Dict[str, Any]] = field(default_factory=list)
    estimated_duration_hours: Optional[float] = None
    success_criteria: List[str] = field(default_factory=list)


@dataclass
class EscalationPolicy:
    """Escalation policy"""
    policy_id: str
    name: str
    conditions: Dict[str, Any]  # When to escalate
    escalation_path: List[str]  # Who to notify
    timeout_minutes: int = 30   # Time before auto-escalation
    
    # Notification
    notification_template: Optional[str] = None
    notification_channels: List[str] = field(default_factory=list)


@dataclass
class ResponseMetrics:
    """Response performance metrics"""
    total_incidents: int = 0
    auto_contained: int = 0
    auto_remediated: int = 0
    mean_time_to_contain: float = 0.0
    mean_time_to_remediate: float = 0.0
    mean_time_to_recover: float = 0.0
    playbook_success_rate: float = 0.0
    escalation_rate: float = 0.0


class ResponseOrchestrator:
    """
    Response Orchestration Engine
    
    Automates and orchestrates incident response:
    - Playbook execution
    - Containment actions
    - Remediation steps
    - Recovery procedures
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        self.playbooks: Dict[str, ResponsePlaybook] = {}
        self.escalation_policies: Dict[str, EscalationPolicy] = {}
        
        # Execution tracking
        self.executions: List[Dict[str, Any]] = []
        self.metrics = ResponseMetrics()
        
        # Load default playbooks
        self._load_default_playbooks()
    
    def _load_default_playbooks(self):
        """Load default incident response playbooks"""
        # Prompt Injection Response
        prompt_injection_playbook = ResponsePlaybook(
            playbook_id="PLAYBOOK-PROMPT-INJECTION",
            name="Prompt Injection Response",
            description="Response to detected prompt injection attacks",
            incident_categories=["prompt_injection"],
            severity_levels=["critical", "high"]
        )
        
        prompt_injection_playbook.add_step(PlaybookStep(
            step_id="STEP-1",
            name="Isolate User Session",
            description="Immediately isolate the user session",
            action_type="containment",
            automated=True,
            timeout_minutes=1
        ))
        
        prompt_injection_playbook.add_step(PlaybookStep(
            step_id="STEP-2",
            name="Log Full Context",
            description="Log complete prompt and response context",
            action_type="evidence_collection",
            automated=True,
            timeout_minutes=1
        ))
        
        prompt_injection_playbook.add_step(PlaybookStep(
            step_id="STEP-3",
            name="Apply Input Filter",
            description="Enable enhanced input filtering",
            action_type="remediation",
            automated=True,
            timeout_minutes=5
        ))
        
        prompt_injection_playbook.add_step(PlaybookStep(
            step_id="STEP-4",
            name="Security Review",
            description="Manual security team review",
            action_type="investigation",
            automated=False,
            required=True
        ))
        
        self.add_playbook(prompt_injection_playbook)
        
        # High Error Rate Response
        error_playbook = ResponsePlaybook(
            playbook_id="PLAYBOOK-HIGH-ERROR",
            name="High Error Rate Response",
            description="Response to elevated error rates",
            incident_categories=["service_disruption", "model_failure"],
            severity_levels=["high", "medium"]
        )
        
        error_playbook.add_step(PlaybookStep(
            step_id="STEP-1",
            name="Enable Circuit Breaker",
            description="Enable circuit breaker to prevent cascading failures",
            action_type="containment",
            automated=True,
            timeout_minutes=1
        ))
        
        error_playbook.add_step(PlaybookStep(
            step_id="STEP-2",
            name="Analyze Error Patterns",
            description="Analyze error logs for patterns",
            action_type="investigation",
            automated=True,
            timeout_minutes=5
        ))
        
        error_playbook.add_step(PlaybookStep(
            step_id="STEP-3",
            name="Rollback if Recent Deploy",
            description="Rollback if errors started after deployment",
            action_type="remediation",
            automated=False,
            timeout_minutes=15
        ))
        
        self.add_playbook(error_playbook)
    
    def add_playbook(self, playbook: ResponsePlaybook):
        """Add response playbook"""
        self.playbooks[playbook.playbook_id] = playbook
    
    def add_escalation_policy(self, policy: EscalationPolicy):
        """Add escalation policy"""
        self.escalation_policies[policy.policy_id] = policy
    
    def select_playbook(
        self,
        incident_category: str,
        severity: str
    ) -> Optional[ResponsePlaybook]:
        """Select appropriate playbook for incident"""
        for playbook in self.playbooks.values():
            if (incident_category in playbook.incident_categories and
                severity in playbook.severity_levels):
                return playbook
        return None
    
    def execute_playbook(
        self,
        playbook_id: str,
        incident_id: str,
        context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Execute response playbook"""
        playbook = self.playbooks.get(playbook_id)
        if not playbook:
            raise ValueError(f"Playbook {playbook_id} not found")
        
        execution = {
            'execution_id': f"EXEC-{datetime.now().strftime('%Y%m%d%H%M%S')}",
            'playbook_id': playbook_id,
            'incident_id': incident_id,
            'started_at': datetime.now(),
            'steps_executed': [],
            'steps_failed': [],
            'completed': False,
            'success': False
        }
        
        # Execute steps in order
        for step in playbook.steps:
            step_result = self._execute_step(step, context or {})
            
            if step_result['success']:
                execution['steps_executed'].append(step.step_id)
                step.executed = True
                step.execution_time = datetime.now()
                step.result = step_result
            else:
                execution['steps_failed'].append({
                    'step_id': step.step_id,
                    'error': step_result.get('error')
                })
                step.error = step_result.get('error')
                
                if step.required:
                    # Stop if required step fails
                    break
        
        execution['completed'] = True
        execution['completed_at'] = datetime.now()
        execution['success'] = len(execution['steps_failed']) == 0
        
        self.executions.append(execution)
        self._update_metrics()
        
        return execution
    
    def _execute_step(
        self,
        step: PlaybookStep,
        context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Execute single playbook step"""
        # Check preconditions
        for condition in step.preconditions:
            if not context.get(condition, False):
                return {
                    'success': False,
                    'error': f"Precondition not met: {condition}"
                }
        
        # Execute step
        if step.executor and step.automated:
            try:
                result = step.executor(step.parameters, context)
                return {
                    'success': True,
                    'result': result
                }
            except Exception as e:
                return {
                    'success': False,
                    'error': str(e)
                }
        else:
            # Manual step - mark as pending manual action
            return {
                'success': True,
                'result': 'Manual action required',
                'manual': True
            }
    
    def contain_incident(
        self,
        incident_id: str,
        strategy: ContainmentStrategy,
        target: str,
        **params
    ) -> Dict[str, Any]:
        """Execute containment action"""
        containment = {
            'incident_id': incident_id,
            'strategy': strategy.value,
            'target': target,
            'executed_at': datetime.now(),
            'success': False
        }
        
        # Execute containment based on strategy
        if strategy == ContainmentStrategy.ISOLATE:
            # Isolate component
            containment['actions'] = [f"Isolated {target}"]
            containment['success'] = True
        
        elif strategy == ContainmentStrategy.THROTTLE:
            # Apply rate limiting
            rate_limit = params.get('rate_limit', 10)
            containment['actions'] = [f"Applied rate limit: {rate_limit} req/min to {target}"]
            containment['success'] = True
        
        elif strategy == ContainmentStrategy.DISABLE:
            # Disable feature/component
            containment['actions'] = [f"Disabled {target}"]
            containment['success'] = True
        
        elif strategy == ContainmentStrategy.FAILOVER:
            # Failover to backup
            backup = params.get('backup_target')
            containment['actions'] = [f"Failed over from {target} to {backup}"]
            containment['success'] = True
        
        self.metrics.auto_contained += 1
        return containment
    
    def remediate(
        self,
        incident_id: str,
        action: RemediationAction
    ) -> Dict[str, Any]:
        """Execute remediation action"""
        remediation = {
            'incident_id': incident_id,
            'action_id': action.action_id,
            'action_type': action.action_type,
            'target': action.target,
            'executed_at': datetime.now(),
            'success': False
        }
        
        # Execute remediation
        if action.executor and action.automated:
            try:
                result = action.executor(action.parameters)
                remediation['result'] = result
                remediation['success'] = True
                
                # Verify if required
                if action.verification_required and action.verification_method:
                    verified = action.verification_method()
                    remediation['verified'] = verified
                
                self.metrics.auto_remediated += 1
            except Exception as e:
                remediation['error'] = str(e)
        else:
            remediation['manual_action_required'] = True
            remediation['success'] = True
        
        return remediation
    
    def recover(
        self,
        incident_id: str,
        recovery_plan: RecoveryPlan
    ) -> Dict[str, Any]:
        """Execute recovery plan"""
        recovery = {
            'incident_id': incident_id,
            'plan_id': recovery_plan.plan_id,
            'started_at': datetime.now(),
            'steps_completed': [],
            'success': False
        }
        
        # Execute recovery steps
        for step in recovery_plan.steps:
            step_result = {
                'description': step.get('description'),
                'executed_at': datetime.now(),
                'success': True
            }
            recovery['steps_completed'].append(step_result)
        
        recovery['completed_at'] = datetime.now()
        recovery['success'] = True
        
        return recovery
    
    def check_escalation(
        self,
        incident: Dict[str, Any]
    ) -> Optional[EscalationPolicy]:
        """Check if incident should be escalated"""
        for policy in self.escalation_policies.values():
            conditions = policy.conditions
            
            # Check severity
            if 'severity' in conditions:
                if incident.get('severity') in conditions['severity']:
                    return policy
            
            # Check time threshold
            if 'unresolved_minutes' in conditions:
                detected_at = incident.get('detected_at')
                if detected_at:
                    duration = (datetime.now() - detected_at).total_seconds() / 60
                    if duration > conditions['unresolved_minutes']:
                        return policy
        
        return None
    
    def _update_metrics(self):
        """Update response metrics"""
        if not self.executions:
            return
        
        successful = [e for e in self.executions if e['success']]
        self.metrics.playbook_success_rate = len(successful) / len(self.executions)
    
    def get_metrics(self) -> ResponseMetrics:
        """Get response metrics"""
        return self.metrics
    
    def get_playbook_report(self, playbook_id: str) -> Dict[str, Any]:
        """Generate playbook performance report"""
        playbook = self.playbooks.get(playbook_id)
        if not playbook:
            raise ValueError(f"Playbook {playbook_id} not found")
        
        executions = [e for e in self.executions if e['playbook_id'] == playbook_id]
        
        return {
            'playbook_id': playbook_id,
            'playbook_name': playbook.name,
            'total_executions': len(executions),
            'successful_executions': len([e for e in executions if e['success']]),
            'success_rate': len([e for e in executions if e['success']]) / len(executions) if executions else 0,
            'total_steps': len(playbook.steps),
            'automated_steps': len([s for s in playbook.steps if s.automated])
        }
