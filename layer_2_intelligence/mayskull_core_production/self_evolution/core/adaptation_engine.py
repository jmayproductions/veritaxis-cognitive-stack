# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_SELF_EVOLUTION - Adaptation Engine
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Callable, Dict, List, Optional
import uuid


class AdaptationType(str, Enum):
    """Types of adaptation."""
    REACTIVE = "reactive"          # Response to immediate stimulus
    PROACTIVE = "proactive"        # Anticipatory adaptation
    CORRECTIVE = "corrective"      # Fix existing issues
    PREVENTIVE = "preventive"      # Prevent future issues
    EVOLUTIONARY = "evolutionary"  # Gradual improvement


class AdaptationStrategy(str, Enum):
    """Strategies for adaptation."""
    INCREMENTAL = "incremental"    # Small gradual changes
    TRANSFORMATIVE = "transformative"  # Large structural changes
    COMPENSATORY = "compensatory"  # Work around limitations
    REGENERATIVE = "regenerative"  # Rebuild affected components
    EMERGENT = "emergent"          # Allow organic adaptation


class AdaptationPriority(str, Enum):
    """Priority levels for adaptations."""
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    DEFERRED = "deferred"


@dataclass
class AdaptationTrigger:
    """A trigger that initiates adaptation."""
    trigger_id: str
    trigger_type: str
    source: str
    severity: float
    context: Dict[str, Any]
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class AdaptationPlan:
    """A plan for adaptation."""
    plan_id: str
    adaptation_type: AdaptationType
    strategy: AdaptationStrategy
    priority: AdaptationPriority
    steps: List[Dict[str, Any]]
    estimated_impact: float
    risk_level: float
    created_at: datetime = field(default_factory=datetime.now)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class AdaptationResult:
    """Result of an adaptation."""
    result_id: str
    plan_id: str
    success: bool
    steps_completed: int
    steps_total: int
    impact_achieved: float
    duration_seconds: float
    timestamp: datetime = field(default_factory=datetime.now)


class AdaptationEngine:
    """
    Engine for managing system adaptations.
    
    Adaptations are controlled responses to environmental
    changes, feedback, or performance requirements.
    """
    
    def __init__(self):
        self._triggers: Dict[str, AdaptationTrigger] = {}
        self._plans: Dict[str, AdaptationPlan] = {}
        self._results: List[AdaptationResult] = []
        self._adapters: Dict[AdaptationType, Callable] = {}
        self._strategy_handlers: Dict[AdaptationStrategy, Callable] = {}
        self._adaptation_count = 0
    
    def register_trigger(
        self,
        trigger_type: str,
        source: str,
        severity: float,
        context: Optional[Dict[str, Any]] = None,
    ) -> AdaptationTrigger:
        """Register an adaptation trigger."""
        trigger = AdaptationTrigger(
            trigger_id=str(uuid.uuid4()),
            trigger_type=trigger_type,
            source=source,
            severity=min(max(severity, 0.0), 1.0),
            context=context or {},
        )
        
        self._triggers[trigger.trigger_id] = trigger
        return trigger
    
    def create_plan(
        self,
        trigger: AdaptationTrigger,
        adaptation_type: AdaptationType,
        strategy: AdaptationStrategy,
    ) -> AdaptationPlan:
        """Create an adaptation plan for a trigger."""
        # Determine priority based on severity
        if trigger.severity >= 0.9:
            priority = AdaptationPriority.CRITICAL
        elif trigger.severity >= 0.7:
            priority = AdaptationPriority.HIGH
        elif trigger.severity >= 0.5:
            priority = AdaptationPriority.MEDIUM
        elif trigger.severity >= 0.3:
            priority = AdaptationPriority.LOW
        else:
            priority = AdaptationPriority.DEFERRED
        
        # Generate steps based on strategy
        steps = self._generate_steps(trigger, adaptation_type, strategy)
        
        plan = AdaptationPlan(
            plan_id=str(uuid.uuid4()),
            adaptation_type=adaptation_type,
            strategy=strategy,
            priority=priority,
            steps=steps,
            estimated_impact=trigger.severity * 0.8,
            risk_level=self._calculate_risk(strategy, trigger.severity),
        )
        
        self._plans[plan.plan_id] = plan
        return plan
    
    def _generate_steps(
        self,
        trigger: AdaptationTrigger,
        adaptation_type: AdaptationType,
        strategy: AdaptationStrategy,
    ) -> List[Dict[str, Any]]:
        """Generate adaptation steps."""
        steps = []
        
        # Analysis step
        steps.append({
            "order": 1,
            "action": "analyze",
            "description": f"Analyze {trigger.trigger_type} from {trigger.source}",
            "required": True,
        })
        
        # Planning step
        steps.append({
            "order": 2,
            "action": "plan",
            "description": f"Plan {adaptation_type.value} adaptation",
            "required": True,
        })
        
        # Strategy-specific steps
        if strategy == AdaptationStrategy.INCREMENTAL:
            steps.append({
                "order": 3,
                "action": "small_change",
                "description": "Apply incremental change",
                "required": True,
            })
        elif strategy == AdaptationStrategy.TRANSFORMATIVE:
            steps.append({
                "order": 3,
                "action": "backup",
                "description": "Create backup before transformation",
                "required": True,
            })
            steps.append({
                "order": 4,
                "action": "transform",
                "description": "Apply transformative change",
                "required": True,
            })
        elif strategy == AdaptationStrategy.REGENERATIVE:
            steps.append({
                "order": 3,
                "action": "isolate",
                "description": "Isolate affected component",
                "required": True,
            })
            steps.append({
                "order": 4,
                "action": "regenerate",
                "description": "Regenerate component",
                "required": True,
            })
        
        # Verification step
        steps.append({
            "order": len(steps) + 1,
            "action": "verify",
            "description": "Verify adaptation success",
            "required": True,
        })
        
        return steps
    
    def _calculate_risk(
        self,
        strategy: AdaptationStrategy,
        severity: float,
    ) -> float:
        """Calculate risk level for adaptation."""
        base_risk = {
            AdaptationStrategy.INCREMENTAL: 0.1,
            AdaptationStrategy.TRANSFORMATIVE: 0.6,
            AdaptationStrategy.COMPENSATORY: 0.3,
            AdaptationStrategy.REGENERATIVE: 0.5,
            AdaptationStrategy.EMERGENT: 0.4,
        }.get(strategy, 0.3)
        
        # Higher severity reduces risk tolerance but increases need
        return base_risk * (1 + severity * 0.2)
    
    def execute_plan(
        self,
        plan_id: str,
    ) -> Optional[AdaptationResult]:
        """Execute an adaptation plan."""
        if plan_id not in self._plans:
            return None
        
        plan = self._plans[plan_id]
        start_time = datetime.now()
        steps_completed = 0
        
        # Execute each step
        for step in plan.steps:
            success = self._execute_step(step, plan)
            if success:
                steps_completed += 1
            elif step.get("required", False):
                break
        
        duration = (datetime.now() - start_time).total_seconds()
        
        result = AdaptationResult(
            result_id=str(uuid.uuid4()),
            plan_id=plan_id,
            success=steps_completed == len(plan.steps),
            steps_completed=steps_completed,
            steps_total=len(plan.steps),
            impact_achieved=plan.estimated_impact * (steps_completed / len(plan.steps)),
            duration_seconds=duration,
        )
        
        self._results.append(result)
        
        if result.success:
            self._adaptation_count += 1
        
        return result
    
    def _execute_step(
        self,
        step: Dict[str, Any],
        plan: AdaptationPlan,
    ) -> bool:
        """Execute a single adaptation step."""
        action = step.get("action")
        
        # Check for custom handler
        if plan.strategy in self._strategy_handlers:
            handler = self._strategy_handlers[plan.strategy]
            return handler(step, plan)
        
        # Default: simulate success
        return True
    
    def register_adapter(
        self,
        adaptation_type: AdaptationType,
        adapter: Callable,
    ) -> None:
        """Register a custom adapter for an adaptation type."""
        self._adapters[adaptation_type] = adapter
    
    def register_strategy_handler(
        self,
        strategy: AdaptationStrategy,
        handler: Callable,
    ) -> None:
        """Register a handler for a strategy."""
        self._strategy_handlers[strategy] = handler
    
    def get_pending_triggers(self) -> List[AdaptationTrigger]:
        """Get triggers without plans."""
        planned_triggers = set()
        for plan in self._plans.values():
            if "trigger_id" in plan.metadata:
                planned_triggers.add(plan.metadata["trigger_id"])
        
        return [t for t in self._triggers.values() if t.trigger_id not in planned_triggers]
    
    def get_plans_by_priority(
        self,
        priority: Optional[AdaptationPriority] = None,
    ) -> List[AdaptationPlan]:
        """Get plans filtered by priority."""
        if priority:
            return [p for p in self._plans.values() if p.priority == priority]
        return list(self._plans.values())
    
    def get_stats(self) -> Dict[str, Any]:
        """Get adaptation statistics."""
        by_type = {}
        by_strategy = {}
        
        for plan in self._plans.values():
            by_type[plan.adaptation_type.value] = by_type.get(plan.adaptation_type.value, 0) + 1
            by_strategy[plan.strategy.value] = by_strategy.get(plan.strategy.value, 0) + 1
        
        successful = sum(1 for r in self._results if r.success)
        
        return {
            "total_triggers": len(self._triggers),
            "total_plans": len(self._plans),
            "total_adaptations": self._adaptation_count,
            "success_rate": successful / len(self._results) if self._results else 0,
            "by_type": by_type,
            "by_strategy": by_strategy,
        }
