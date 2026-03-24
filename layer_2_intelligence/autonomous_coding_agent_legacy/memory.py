"""
Memory module - maintains state and history across agent cycles.
"""

import json
from pathlib import Path
from typing import List, Dict, Any
from datetime import datetime
from .models import AgentState, StepResult, StepStatus


class Memory:
    """
    Persistent memory for the autonomous agent.
    
    Stores execution history, learned patterns, and state.
    """
    
    def __init__(self, memory_path: str = "./workspace/.agent_memory"):
        self.memory_path = Path(memory_path)
        self.memory_path.parent.mkdir(parents=True, exist_ok=True)
        
        self.state_history: List[Dict[str, Any]] = []
        self.error_patterns: Dict[str, List[str]] = {}
        self.successful_patterns: Dict[str, List[str]] = {}
        self.learned_fixes: Dict[str, str] = {}
        
        self._load()
    
    def save_state(self, state: AgentState):
        """Save current agent state."""
        self.state_history.append({
            "timestamp": datetime.now().isoformat(),
            "goal": state.goal,
            "step_index": state.step_index,
            "iteration_count": state.iteration_count,
            "success_rate": state.success_rate,
            "done": state.done,
            "exit_reason": state.exit_reason.value if state.exit_reason else None
        })
        self._save()
    
    def save_result(self, result: StepResult):
        """Save step execution result."""
        if result.status == StepStatus.FAILED and result.error:
            # Remember failure patterns
            error_key = self._extract_error_type(result.error)
            if error_key not in self.error_patterns:
                self.error_patterns[error_key] = []
            self.error_patterns[error_key].append(result.step)
        
        elif result.status == StepStatus.SUCCESS:
            # Remember successful approaches
            step_type = self._categorize_step(result.step)
            if step_type not in self.successful_patterns:
                self.successful_patterns[step_type] = []
            self.successful_patterns[step_type].append(result.code_written)
        
        self._save()
    
    def remember_fix(self, error: str, fix: str):
        """Remember a successful fix for an error."""
        error_key = self._extract_error_type(error)
        self.learned_fixes[error_key] = fix
        self._save()
    
    def recall_similar_error(self, error: str) -> str | None:
        """Recall if we've seen a similar error before."""
        error_key = self._extract_error_type(error)
        return self.learned_fixes.get(error_key)
    
    def get_success_patterns(self, step_type: str) -> List[str]:
        """Get successful code patterns for a step type."""
        return self.successful_patterns.get(step_type, [])
    
    def get_failure_rate(self, step_description: str) -> float:
        """Get historical failure rate for similar steps."""
        step_type = self._categorize_step(step_description)
        
        failures = len(self.error_patterns.get(step_type, []))
        successes = len(self.successful_patterns.get(step_type, []))
        total = failures + successes
        
        return failures / total if total > 0 else 0.0
    
    def get_execution_summary(self) -> Dict[str, Any]:
        """Get summary of all executions."""
        return {
            "total_executions": len(self.state_history),
            "unique_errors": len(self.error_patterns),
            "learned_fixes": len(self.learned_fixes),
            "successful_patterns": sum(
                len(v) for v in self.successful_patterns.values()
            ),
            "last_execution": (
                self.state_history[-1] if self.state_history else None
            )
        }
    
    def clear(self):
        """Clear all memory."""
        self.state_history.clear()
        self.error_patterns.clear()
        self.successful_patterns.clear()
        self.learned_fixes.clear()
        self._save()
    
    def _extract_error_type(self, error: str) -> str:
        """Extract error type from error message."""
        # Look for common Python exceptions
        import re
        
        match = re.search(r'(\w+Error):', error)
        if match:
            return match.group(1)
        
        # Use first line as key
        first_line = error.split('\n')[0].strip()
        return first_line[:100]  # Limit length
    
    def _categorize_step(self, step: str) -> str:
        """Categorize a step by its type."""
        step_lower = step.lower()
        
        categories = {
            "setup": ["setup", "install", "initialize", "create project"],
            "model": ["model", "class", "data structure", "schema"],
            "api": ["api", "endpoint", "route", "http"],
            "database": ["database", "db", "sql", "query"],
            "test": ["test", "unit test", "integration"],
            "validation": ["validate", "validation", "check"],
            "error_handling": ["error", "exception", "handle"],
            "optimization": ["optimize", "performance", "speed"],
            "refactor": ["refactor", "clean", "improve"],
        }
        
        for category, keywords in categories.items():
            if any(kw in step_lower for kw in keywords):
                return category
        
        return "general"
    
    def _save(self):
        """Save memory to disk."""
        data = {
            "state_history": self.state_history,
            "error_patterns": self.error_patterns,
            "successful_patterns": self.successful_patterns,
            "learned_fixes": self.learned_fixes,
        }
        
        with open(self.memory_path, 'w') as f:
            json.dump(data, f, indent=2)
    
    def _load(self):
        """Load memory from disk."""
        if not self.memory_path.exists():
            return
        
        try:
            with open(self.memory_path, 'r') as f:
                data = json.load(f)
            
            self.state_history = data.get("state_history", [])
            self.error_patterns = data.get("error_patterns", {})
            self.successful_patterns = data.get("successful_patterns", {})
            self.learned_fixes = data.get("learned_fixes", {})
        except Exception:
            # If memory is corrupted, start fresh
            pass


def truncate_context(text: str, max_tokens: int = 4000) -> str:
    """
    Truncate text to fit within token budget.
    
    Args:
        text: Text to truncate
        max_tokens: Maximum tokens (rough estimate: 4 chars per token)
        
    Returns:
        Truncated text
    """
    max_chars = max_tokens * 4  # Rough estimate
    
    if len(text) <= max_chars:
        return text
    
    # Keep start and end, truncate middle
    keep_chars = max_chars // 2
    
    return (
        text[:keep_chars] + 
        "\n\n... [truncated] ...\n\n" +
        text[-keep_chars:]
    )


def summarize_history(history: List[StepResult], llm_func) -> str:
    """
    Summarize execution history for context.
    
    Args:
        history: List of step results
        llm_func: LLM interface
        
    Returns:
        Summary text
    """
    if not history:
        return "No history yet."
    
    # Build summary
    summary_parts = []
    
    for i, result in enumerate(history[-5:], 1):  # Last 5 steps
        status_emoji = {
            StepStatus.SUCCESS: "✅",
            StepStatus.FAILED: "❌",
            StepStatus.SKIPPED: "⏭️",
        }.get(result.status, "⏸️")
        
        summary_parts.append(
            f"{status_emoji} Step {i}: {result.step} "
            f"({result.status.value}, {result.attempts} attempt(s))"
        )
    
    return "\n".join(summary_parts)
