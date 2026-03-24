"""
Agent Framework Orchestrator
=============================

Unified orchestration layer that combines Agent Role Boundaries
with Model Cost Governance for seamless AI/Agent management.

Author: JMAY Framework
Version: 1.0.0
"""

from typing import Dict, Optional, List, Any
from datetime import datetime
import logging

from .agent_role_boundary import (
    AgentRoleBoundary,
    ActionType,
    DisagreementProtocol,
    DisagreementType,
    BoundaryViolationError
)
from .model_cost_governor import (
    ModelCostGovernor,
    ModelTier,
    ComplexityLevel,
    BudgetExceededError
)


logger = logging.getLogger(__name__)


class AgentFrameworkOrchestrator:
    """
    Unified orchestration for agent roles and model cost governance.
    
    This class seamlessly integrates:
    - Agent boundary enforcement
    - Automatic model selection
    - Cost tracking and budget management
    - Multi-agent coordination
    
    Example:
        orchestrator = AgentFrameworkOrchestrator(
            agent=my_agent_boundary,
            governor=my_cost_governor
        )
        
        result = orchestrator.execute_task(
            capability="answer_question",
            task_type="qa",
            complexity=ComplexityLevel.SIMPLE,
            context={"question": "What is AI?"}
        )
    """
    
    def __init__(
        self,
        agent: AgentRoleBoundary,
        governor: ModelCostGovernor,
        enable_auto_escalation: bool = True,
        enable_cost_warnings: bool = True
    ):
        """
        Initialize orchestrator.
        
        Args:
            agent: AgentRoleBoundary instance
            governor: ModelCostGovernor instance
            enable_auto_escalation: Auto-escalate on boundary violations
            enable_cost_warnings: Warn on high costs
        """
        # Validate agent
        if not isinstance(agent, AgentRoleBoundary):
            raise TypeError(f"agent must be AgentRoleBoundary, got {type(agent)}")
        if not agent.role or len(agent.role) == 0:
            raise ValueError("agent.role cannot be empty")
        
        # Validate governor
        if not isinstance(governor, ModelCostGovernor):
            raise TypeError(f"governor must be ModelCostGovernor, got {type(governor)}")
        
        # Validate boolean flags
        if not isinstance(enable_auto_escalation, bool):
            raise TypeError(f"enable_auto_escalation must be bool, got {type(enable_auto_escalation)}")
        if not isinstance(enable_cost_warnings, bool):
            raise TypeError(f"enable_cost_warnings must be bool, got {type(enable_cost_warnings)}")
        
        self.agent = agent
        self.governor = governor
        self.enable_auto_escalation = enable_auto_escalation
        self.enable_cost_warnings = enable_cost_warnings
        
        # Execution tracking
        self.execution_history: List[Dict[str, Any]] = []
        self.auto_escalations: int = 0
        self.cost_warnings_issued: int = 0
        
        logger.info(
            f"[OK] Orchestrator initialized for agent: {agent.role} "
            f"(auto_escalation: {enable_auto_escalation}, cost_warnings: {enable_cost_warnings})"
        )
    
    def execute_task(
        self,
        capability: str,
        task_type: str = "general",
        complexity: ComplexityLevel = ComplexityLevel.MODERATE,
        context: Optional[Dict[str, Any]] = None,
        estimated_input_tokens: int = 1000,
        estimated_output_tokens: int = 500,
        dry_run: bool = False
    ) -> Dict[str, Any]:
        """
        Execute a task with full boundary and cost governance.
        
        Args:
            capability: Agent capability to use
            task_type: Type of task
            complexity: Task complexity level
            context: Execution context
            estimated_input_tokens: Estimated input size
            estimated_output_tokens: Estimated output size
            dry_run: If True, only validate without executing
        
        Returns:
            Dict with execution results including model selection and costs
        """
        # Validate inputs
        if not isinstance(capability, str) or len(capability) == 0:
            raise ValueError(f"capability must be non-empty string")
        if len(capability) > 100:
            raise ValueError(f"capability name too long (max 100): {len(capability)}")
        
        if not isinstance(task_type, str) or len(task_type) == 0:
            raise ValueError(f"task_type must be non-empty string")
        if len(task_type) > 100:
            raise ValueError(f"task_type too long (max 100): {len(task_type)}")
        
        if not isinstance(complexity, ComplexityLevel):
            raise TypeError(f"complexity must be ComplexityLevel, got {type(complexity)}")
        
        if context is not None and not isinstance(context, dict):
            raise TypeError(f"context must be dict or None, got {type(context)}")
        
        if not isinstance(estimated_input_tokens, int) or estimated_input_tokens < 0:
            raise ValueError(f"estimated_input_tokens must be non-negative int, got {estimated_input_tokens}")
        if estimated_input_tokens > 1_000_000:
            raise ValueError(f"estimated_input_tokens exceeds limit (max 1M): {estimated_input_tokens}")
        
        if not isinstance(estimated_output_tokens, int) or estimated_output_tokens < 0:
            raise ValueError(f"estimated_output_tokens must be non-negative int, got {estimated_output_tokens}")
        if estimated_output_tokens > 1_000_000:
            raise ValueError(f"estimated_output_tokens exceeds limit (max 1M): {estimated_output_tokens}")
        
        if not isinstance(dry_run, bool):
            raise TypeError(f"dry_run must be bool, got {type(dry_run)}")
        
        execution_start = datetime.utcnow()
        
        # Step 1: Validate agent boundaries
        try:
            action_result = self.agent.execute_action(
                capability_name=capability,
                action=ActionType.EXECUTE,
                context=context,
                dry_run=dry_run
            )
        except BoundaryViolationError as e:
            logger.error(f"[ERROR] Boundary violation: {e}")
            
            # Auto-escalate if enabled
            if self.enable_auto_escalation and self.agent.parent_agent:
                self.auto_escalations += 1
                return {
                    "status": "escalated",
                    "reason": str(e),
                    "escalated_to": self.agent.parent_agent,
                    "timestamp": datetime.utcnow().isoformat()
                }
            
            raise
        
        # Step 2: Select optimal model
        try:
            model_decision = self.governor.select_model(
                task_type=task_type,
                complexity=complexity,
                estimated_input_tokens=estimated_input_tokens,
                estimated_output_tokens=estimated_output_tokens
            )
        except BudgetExceededError as e:
            logger.error(f"[ERROR] Budget exceeded: {e}")
            
            # Register disagreement
            disagreement = DisagreementProtocol(
                disagreement_type=DisagreementType.RESOURCE_CONSTRAINT,
                reason=f"Budget exceeded: ${e.current_spend:.2f} / ${e.budget_limit}",
                alternative_suggestion="Wait for next billing period or increase budget"
            )
            self.agent.register_disagreement(disagreement)
            
            return {
                "status": "budget_exceeded",
                "current_spend": e.current_spend,
                "budget_limit": e.budget_limit,
                "disagreement": disagreement.to_dict()
            }
        
        # Step 3: Cost warning check
        if self.enable_cost_warnings:
            budget_util = self.governor.cost_tracker.get_budget_utilization()
            if budget_util > 80:
                self.cost_warnings_issued += 1
                logger.warning(
                    f"[WARN] High budget utilization: {budget_util:.1f}%"
                )
        
        # Step 4: Compile execution results
        execution_result = {
            "status": "success" if not dry_run else "validated",
            "agent": {
                "role": self.agent.role,
                "capability": capability,
                "action": action_result
            },
            "model": {
                "selected": model_decision.selected_model,
                "tier": model_decision.selected_tier.value,
                "reason": model_decision.reason,
                "estimated_cost": model_decision.estimated_cost
            },
            "budget": {
                "current_spend": self.governor.cost_tracker.get_current_month_spend(),
                "remaining": self.governor.cost_tracker.get_remaining_budget(),
                "utilization_pct": self.governor.cost_tracker.get_budget_utilization()
            },
            "execution_time_ms": (datetime.utcnow() - execution_start).total_seconds() * 1000,
            "timestamp": execution_start.isoformat()
        }
        
        # Track execution
        self.execution_history.append(execution_result)
        
        logger.info(
            f"[OK] Task executed: {capability} using {model_decision.selected_model} "
            f"(${model_decision.estimated_cost:.4f})"
        )
        
        return execution_result
    
    def record_actual_usage(
        self,
        model_name: str,
        input_tokens: int,
        output_tokens: int,
        success: bool = True,
        latency_ms: Optional[float] = None
    ):
        """
        Record actual model usage after task completion.
        
        Args:
            model_name: Model that was used
            input_tokens: Actual input tokens
            output_tokens: Actual output tokens
            success: Whether task succeeded
            latency_ms: Response latency
        """
        self.governor.record_usage(
            model_name=model_name,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            success=success,
            latency_ms=latency_ms
        )
    
    def get_comprehensive_report(self) -> Dict[str, Any]:
        """
        Generate comprehensive report on agent and cost performance.
        
        Returns:
            Dict with full system status and analytics
        """
        return {
            "agent": self.agent.get_audit_report(),
            "cost_governance": self.governor.get_cost_summary(),
            "model_performance": self.governor.get_model_performance_report(),
            "orchestration": {
                "total_executions": len(self.execution_history),
                "auto_escalations": self.auto_escalations,
                "cost_warnings_issued": self.cost_warnings_issued,
                "recent_executions": self.execution_history[-10:]
            },
            "timestamp": datetime.utcnow().isoformat()
        }
    
    def export_report(self, filepath: str):
        """Export comprehensive report to JSON file."""
        import json
        from pathlib import Path
        
        report = self.get_comprehensive_report()
        
        Path(filepath).parent.mkdir(parents=True, exist_ok=True)
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2)
        
        logger.info(f"[OK] Exported report to: {filepath}")
