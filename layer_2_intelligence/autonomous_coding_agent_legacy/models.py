"""
Core data models for the autonomous coding agent.
"""

from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum


class StepStatus(Enum):
    """Status of a development step."""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    SUCCESS = "success"
    FAILED = "failed"
    SKIPPED = "skipped"


class ExitReason(Enum):
    """Why the agent stopped."""
    COMPLETED = "completed"
    MAX_ITERATIONS = "max_iterations"
    CONFIDENCE_THRESHOLD = "confidence_threshold"
    HUMAN_APPROVAL = "human_approval_required"
    SAFETY_VIOLATION = "safety_violation"
    ERROR_THRESHOLD = "error_threshold_exceeded"


@dataclass
class StepResult:
    """Result of executing a single development step."""
    step: str
    status: StepStatus
    code_written: str = ""
    output: str = ""
    error: str = ""
    duration_seconds: float = 0.0
    attempts: int = 1
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class ExecutionResult:
    """Result of running code."""
    stdout: str = ""
    stderr: str = ""
    exit_code: int = 0
    duration_seconds: float = 0.0
    timed_out: bool = False


@dataclass
class AgentState:
    """
    Complete state of the autonomous agent.
    
    This is the agent's working memory and execution context.
    """
    goal: str
    plan: List[str] = field(default_factory=list)
    step_index: int = 0
    last_output: str = ""
    last_error: str = ""
    done: bool = False
    exit_reason: Optional[ExitReason] = None
    
    # History tracking
    history: List[StepResult] = field(default_factory=list)
    
    # Safety counters
    iteration_count: int = 0
    max_iterations: int = 50
    consecutive_failures: int = 0
    max_consecutive_failures: int = 3
    
    # Confidence tracking
    success_rate: float = 0.0
    confidence_threshold: float = 0.95
    
    # Token budgeting
    total_tokens_used: int = 0
    max_tokens: int = 1_000_000
    
    # Workspace state
    workspace_path: str = "./workspace"
    current_files: Dict[str, str] = field(default_factory=dict)
    
    # Timestamps
    start_time: datetime = field(default_factory=datetime.now)
    end_time: Optional[datetime] = None
    
    def update_success_rate(self):
        """Calculate success rate from history."""
        if not self.history:
            self.success_rate = 0.0
            return
        
        successes = sum(1 for r in self.history if r.status == StepStatus.SUCCESS)
        self.success_rate = successes / len(self.history)
    
    def should_stop(self) -> tuple[bool, Optional[ExitReason]]:
        """
        Check if agent should stop execution.
        
        Returns:
            (should_stop, reason)
        """
        # All steps completed
        if self.step_index >= len(self.plan):
            return True, ExitReason.COMPLETED
        
        # Max iterations reached
        if self.iteration_count >= self.max_iterations:
            return True, ExitReason.MAX_ITERATIONS
        
        # Too many consecutive failures
        if self.consecutive_failures >= self.max_consecutive_failures:
            return True, ExitReason.ERROR_THRESHOLD
        
        # Token budget exhausted
        if self.total_tokens_used >= self.max_tokens:
            return True, ExitReason.SAFETY_VIOLATION
        
        # High confidence achieved
        if len(self.history) >= 5 and self.success_rate >= self.confidence_threshold:
            return True, ExitReason.CONFIDENCE_THRESHOLD
        
        return False, None
    
    def get_summary(self) -> Dict[str, Any]:
        """Get execution summary."""
        duration = (
            (self.end_time or datetime.now()) - self.start_time
        ).total_seconds()
        
        return {
            "goal": self.goal,
            "total_steps": len(self.plan),
            "completed_steps": self.step_index,
            "success_rate": self.success_rate,
            "total_iterations": self.iteration_count,
            "duration_seconds": duration,
            "exit_reason": self.exit_reason.value if self.exit_reason else None,
            "history": [
                {
                    "step": r.step,
                    "status": r.status.value,
                    "attempts": r.attempts,
                    "duration": r.duration_seconds,
                }
                for r in self.history
            ],
        }


@dataclass
class SafetyConfig:
    """Safety configuration for the agent."""
    max_iterations: int = 50
    max_consecutive_failures: int = 3
    execution_timeout: int = 30
    max_tokens: int = 1_000_000
    
    # File system sandboxing
    workspace_root: str = "./workspace"
    allowed_paths: List[str] = field(default_factory=lambda: ["./workspace"])
    
    # Command allowlists
    allowed_commands: List[str] = field(default_factory=lambda: [
        "python", "pytest", "pip", "git", "ls", "cat", "grep"
    ])
    
    # Memory limits
    max_file_size_mb: int = 10
    max_workspace_size_mb: int = 100
