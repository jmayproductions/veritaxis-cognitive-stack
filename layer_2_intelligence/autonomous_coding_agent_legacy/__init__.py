"""
🧠 AUTONOMOUS PYTHON CODING AGENT

A self-directed coding agent that operates in continuous cycles:
GOAL → PLAN → WRITE → EXECUTE → EVALUATE → DEBUG → REFACTOR → DECIDE

This is software engineering as a control system.
"""

from .agent import AutonomousAgent, autonomous_loop
from .models import AgentState, StepResult, ExecutionResult
from .knowledge_base import PythonManualKnowledge, integrate_knowledge_with_agent
from .advanced_knowledge_base import AdvancedKnowledgeBase, integrate_advanced_knowledge
from .security_hardening import (
    SecurityManager,
    InputValidator,
    RateLimiter,
    AuditTrail,
    SafeSubprocess,
    APISecurityManager
)

__version__ = "1.3.0"  # Updated for security hardening
__all__ = [
    "AutonomousAgent",
    "autonomous_loop",
    "AgentState",
    "StepResult",
    "ExecutionResult",
    "PythonManualKnowledge",
    "integrate_knowledge_with_agent",
    "AdvancedKnowledgeBase",
    "integrate_advanced_knowledge",
    "SecurityManager",
    "InputValidator",
    "RateLimiter",
    "AuditTrail",
    "SafeSubprocess",
    "APISecurityManager",
]
