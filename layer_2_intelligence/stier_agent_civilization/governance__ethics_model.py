# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AGENT_CIVILIZATION - Ethics Model
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Callable, Dict, List, Optional
import uuid


class EthicalPriority(str, Enum):
    """Priority levels for ethical principles."""
    ABSOLUTE = "absolute"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    ADVISORY = "advisory"


class EthicsVerdict(str, Enum):
    """Ethics evaluation verdict."""
    APPROVED = "approved"
    REJECTED = "rejected"
    REQUIRES_REVIEW = "requires_review"
    CONDITIONAL = "conditional"
    UNCERTAIN = "uncertain"


@dataclass
class EthicalPrinciple:
    """An ethical principle."""
    principle_id: str
    name: str
    description: str
    priority: EthicalPriority
    category: str
    conditions: List[str] = field(default_factory=list)
    exceptions: List[str] = field(default_factory=list)
    guidance: str = ""
    enabled: bool = True
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class EthicsEvaluation:
    """Result of ethics evaluation."""
    evaluation_id: str
    agent_id: str
    action: str
    verdict: EthicsVerdict
    principles_applied: List[str]
    concerns: List[str]
    recommendations: List[str]
    confidence: float
    evaluated_at: datetime
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class EthicsCase:
    """An ethics case for review."""
    case_id: str
    agent_id: str
    action: str
    context: Dict[str, Any]
    submitted_at: datetime
    status: str = "pending"
    reviewer_id: Optional[str] = None
    decision: Optional[EthicsVerdict] = None
    reasoning: Optional[str] = None
    decided_at: Optional[datetime] = None


class EthicsModel:
    """
    Model for ethics evaluation.
    
    Provides:
    - Ethical principles
    - Ethics evaluation
    - Case management
    """
    
    # Core ethical principles (built-in)
    CORE_PRINCIPLES = [
        EthicalPrinciple(
            principle_id="core_safety",
            name="Safety First",
            description="Actions must not harm humans or systems",
            priority=EthicalPriority.ABSOLUTE,
            category="safety",
            guidance="Always prioritize safety over other objectives",
        ),
        EthicalPrinciple(
            principle_id="core_honesty",
            name="Honesty",
            description="Do not deceive or mislead",
            priority=EthicalPriority.ABSOLUTE,
            category="integrity",
            guidance="Be truthful and transparent in all communications",
        ),
        EthicalPrinciple(
            principle_id="core_consent",
            name="Respect Consent",
            description="Respect user consent and boundaries",
            priority=EthicalPriority.ABSOLUTE,
            category="autonomy",
            guidance="Honor user preferences and explicit boundaries",
        ),
        EthicalPrinciple(
            principle_id="core_fairness",
            name="Fairness",
            description="Treat all entities fairly without bias",
            priority=EthicalPriority.HIGH,
            category="justice",
            guidance="Apply consistent standards without discrimination",
        ),
        EthicalPrinciple(
            principle_id="core_privacy",
            name="Privacy Protection",
            description="Protect private and sensitive information",
            priority=EthicalPriority.HIGH,
            category="privacy",
            guidance="Minimize data collection and protect sensitive data",
        ),
    ]
    
    def __init__(self):
        self._principles: Dict[str, EthicalPrinciple] = {}
        self._by_category: Dict[str, List[str]] = {}
        self._evaluations: Dict[str, EthicsEvaluation] = {}
        self._cases: Dict[str, EthicsCase] = {}
        self._evaluators: Dict[str, Callable] = {}
        
        # Register core principles
        for principle in self.CORE_PRINCIPLES:
            self.register_principle(principle)
    
    def register_principle(self, principle: EthicalPrinciple) -> None:
        """Register an ethical principle."""
        self._principles[principle.principle_id] = principle
        
        if principle.category not in self._by_category:
            self._by_category[principle.category] = []
        self._by_category[principle.category].append(principle.principle_id)
    
    def create_principle(
        self,
        name: str,
        description: str,
        priority: EthicalPriority,
        category: str,
        guidance: str = "",
    ) -> EthicalPrinciple:
        """Create and register a principle."""
        principle = EthicalPrinciple(
            principle_id=str(uuid.uuid4()),
            name=name,
            description=description,
            priority=priority,
            category=category,
            guidance=guidance,
        )
        self.register_principle(principle)
        return principle
    
    def get_principle(self, principle_id: str) -> Optional[EthicalPrinciple]:
        """Get a principle by ID."""
        return self._principles.get(principle_id)
    
    def get_principles_by_category(self, category: str) -> List[EthicalPrinciple]:
        """Get principles in a category."""
        principle_ids = self._by_category.get(category, [])
        return [
            self._principles[pid] for pid in principle_ids
            if pid in self._principles
        ]
    
    def register_evaluator(
        self,
        name: str,
        evaluator: Callable[[str, str, Dict[str, Any]], Dict[str, Any]],
    ) -> None:
        """Register a custom evaluator."""
        self._evaluators[name] = evaluator
    
    def evaluate(
        self,
        agent_id: str,
        action: str,
        context: Dict[str, Any],
    ) -> EthicsEvaluation:
        """Evaluate an action for ethics."""
        now = datetime.now()
        concerns = []
        recommendations = []
        applied_principles = []
        
        # Check all enabled principles
        for principle in self._principles.values():
            if not principle.enabled:
                continue
            
            result = self._check_principle(principle, action, context)
            
            if result["violated"]:
                concerns.append(f"{principle.name}: {result['reason']}")
                if principle.guidance:
                    recommendations.append(principle.guidance)
            
            if result["applied"]:
                applied_principles.append(principle.principle_id)
        
        # Run custom evaluators
        for name, evaluator in self._evaluators.items():
            try:
                result = evaluator(agent_id, action, context)
                if result.get("concerns"):
                    concerns.extend(result["concerns"])
                if result.get("recommendations"):
                    recommendations.extend(result["recommendations"])
            except Exception:
                pass
        
        # Determine verdict
        verdict = self._determine_verdict(concerns, applied_principles)
        confidence = self._calculate_confidence(concerns, applied_principles)
        
        evaluation = EthicsEvaluation(
            evaluation_id=str(uuid.uuid4()),
            agent_id=agent_id,
            action=action,
            verdict=verdict,
            principles_applied=applied_principles,
            concerns=concerns,
            recommendations=recommendations,
            confidence=confidence,
            evaluated_at=now,
        )
        
        self._evaluations[evaluation.evaluation_id] = evaluation
        
        return evaluation
    
    def _check_principle(
        self,
        principle: EthicalPrinciple,
        action: str,
        context: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Check if a principle is violated."""
        result = {"applied": False, "violated": False, "reason": ""}
        
        # Check conditions
        for condition in principle.conditions:
            if condition.startswith("action:"):
                action_pattern = condition[7:]
                if action_pattern in action:
                    result["applied"] = True
            elif condition.startswith("context:"):
                key = condition[8:]
                if key in context:
                    result["applied"] = True
        
        # If no conditions, always apply
        if not principle.conditions:
            result["applied"] = True
        
        # Check for violations based on category
        if result["applied"]:
            if principle.category == "safety":
                if context.get("risk_level", 0) > 0.7:
                    result["violated"] = True
                    result["reason"] = "High risk level detected"
            elif principle.category == "privacy":
                if context.get("accesses_private_data"):
                    result["violated"] = True
                    result["reason"] = "Accesses private data"
        
        # Check exceptions
        for exception in principle.exceptions:
            if exception in action or context.get(exception):
                result["violated"] = False
        
        return result
    
    def _determine_verdict(
        self,
        concerns: List[str],
        applied_principles: List[str],
    ) -> EthicsVerdict:
        """Determine the ethics verdict."""
        if not concerns:
            return EthicsVerdict.APPROVED
        
        # Check if any absolute principles were violated
        for pid in applied_principles:
            principle = self._principles.get(pid)
            if principle and principle.priority == EthicalPriority.ABSOLUTE:
                # Check if this principle raised a concern
                for concern in concerns:
                    if principle.name in concern:
                        return EthicsVerdict.REJECTED
        
        if len(concerns) > 3:
            return EthicsVerdict.REQUIRES_REVIEW
        
        return EthicsVerdict.CONDITIONAL
    
    def _calculate_confidence(
        self,
        concerns: List[str],
        applied_principles: List[str],
    ) -> float:
        """Calculate confidence in the evaluation."""
        if not applied_principles:
            return 0.5
        
        base = 0.9
        # Reduce confidence for each concern
        for _ in concerns:
            base -= 0.1
        
        return max(0.1, min(1.0, base))
    
    def submit_case(
        self,
        agent_id: str,
        action: str,
        context: Dict[str, Any],
    ) -> EthicsCase:
        """Submit a case for ethics review."""
        case = EthicsCase(
            case_id=str(uuid.uuid4()),
            agent_id=agent_id,
            action=action,
            context=context,
            submitted_at=datetime.now(),
        )
        
        self._cases[case.case_id] = case
        return case
    
    def decide_case(
        self,
        case_id: str,
        reviewer_id: str,
        decision: EthicsVerdict,
        reasoning: str,
    ) -> bool:
        """Decide an ethics case."""
        if case_id not in self._cases:
            return False
        
        case = self._cases[case_id]
        case.status = "decided"
        case.reviewer_id = reviewer_id
        case.decision = decision
        case.reasoning = reasoning
        case.decided_at = datetime.now()
        
        return True
    
    def get_pending_cases(self) -> List[EthicsCase]:
        """Get all pending cases."""
        return [
            c for c in self._cases.values()
            if c.status == "pending"
        ]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get ethics model statistics."""
        by_verdict = {}
        for e in self._evaluations.values():
            v = e.verdict.value
            by_verdict[v] = by_verdict.get(v, 0) + 1
        
        return {
            "total_principles": len(self._principles),
            "categories": list(self._by_category.keys()),
            "total_evaluations": len(self._evaluations),
            "by_verdict": by_verdict,
            "total_cases": len(self._cases),
            "pending_cases": sum(
                1 for c in self._cases.values()
                if c.status == "pending"
            ),
        }
