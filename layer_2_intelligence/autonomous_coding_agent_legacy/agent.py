"""
🔁 THE AUTONOMOUS LOOP - Main Agent Control System

This is the core loop that makes the agent autonomous:
GOAL → PLAN → WRITE → EXECUTE → EVALUATE → DEBUG → REFACTOR → DECIDE

Software engineering as a control system.
"""

import time
from datetime import datetime
from typing import Callable, Optional

from .models import (
    AgentState, StepResult, StepStatus, ExecutionResult, 
    ExitReason, SafetyConfig
)
from .planner import plan_tasks, replan_from_failure
from .coder import write_code
from .executor import run_code, run_tests, check_syntax
from .evaluator import evaluate, evaluate_tests
from .debugger import debug_code, analyze_error
from .refactor import refactor_code
from .memory import Memory, summarize_history, truncate_context
from .tools import (
    Sandbox, CommandFilter, ResourceMonitor, DiffWriter,
    estimate_tokens, truncate_output, SafetyViolation
)
from .security_hardening import SecurityManager


class AutonomousAgent:
    """
    🧠 Autonomous Python Coding Agent
    
    A self-directed agent that writes, tests, and refines code autonomously.
    """
    
    def __init__(
        self,
        llm_func: Callable[[str], str],
        workspace_path: str = "./workspace",
        safety_config: Optional[SafetyConfig] = None,
        verbose: bool = True
    ):
        """
        Initialize the autonomous agent.
        
        Args:
            llm_func: Function that takes prompt string and returns LLM response
            workspace_path: Path to code workspace
            safety_config: Safety configuration
            verbose: Print progress messages
        """
        self.llm = llm_func
        self.verbose = verbose
        
        # Safety configuration
        self.config = safety_config or SafetyConfig()
        
        # Core components
        self.sandbox = Sandbox(
            workspace_path, 
            self.config.allowed_paths
        )
        self.command_filter = CommandFilter(self.config.allowed_commands)
        self.resource_monitor = ResourceMonitor(
            max_iterations=self.config.max_iterations,
            max_tokens=self.config.max_tokens,
            execution_timeout=self.config.execution_timeout
        )
        self.diff_writer = DiffWriter(workspace_path)
        self.memory = Memory(f"{workspace_path}/.agent_memory")
        
        # Security hardening
        self.security = SecurityManager(workspace_path)
        
        self.state: Optional[AgentState] = None
    
    def run(self, goal: str) -> AgentState:
        """
        Run the autonomous loop to achieve a goal.
        
        Args:
            goal: High-level goal description
            
        Returns:
            Final agent state
        """
        # Security: Validate goal
        try:
            self.security.validate_all(task=goal)
            self.security.check_operation_allowed('agent_run')
        except Exception as e:
            self._log(f"❌ Security check failed: {e}\n")
            raise
        
        self._log(f"🎯 GOAL: {goal}\n")
        
        # Initialize state
        self.state = AgentState(
            goal=goal,
            workspace_path=str(self.sandbox.workspace_root),
            max_iterations=self.config.max_iterations,
            max_tokens=self.config.max_tokens
        )
        
        # Start resource monitoring
        self.resource_monitor.start()
        
        try:
            # Phase 1: Planning
            self._log("📋 Planning tasks...")
            self.state.plan = plan_tasks(goal, self.llm)
            self._log(f"✓ Created {len(self.state.plan)} steps\n")
            
            for i, step in enumerate(self.state.plan, 1):
                self._log(f"  {i}. {step}")
            self._log("")
            
            # Phase 2: Main Loop
            while not self.state.done:
                self._autonomous_cycle()
            
            # Phase 3: Finalization
            self.state.end_time = datetime.now()
            self.memory.save_state(self.state)
            
            self._log_summary()
            
        except SafetyViolation as e:
            self._log(f"🛑 SAFETY VIOLATION: {e}")
            self.state.done = True
            self.state.exit_reason = ExitReason.SAFETY_VIOLATION
            self.state.end_time = datetime.now()
        
        except KeyboardInterrupt:
            self._log("\n⏸️  Interrupted by user")
            self.state.done = True
            self.state.exit_reason = ExitReason.HUMAN_APPROVAL
            self.state.end_time = datetime.now()
        
        except Exception as e:
            self._log(f"❌ FATAL ERROR: {e}")
            self.state.done = True
            self.state.exit_reason = ExitReason.ERROR_THRESHOLD
            self.state.end_time = datetime.now()
        
        return self.state
    
    def _autonomous_cycle(self):
        """
        Execute one cycle of the autonomous loop.
        
        PLAN → WRITE → EXECUTE → EVALUATE → DEBUG/REFACTOR → DECIDE
        """
        state = self.state
        
        # Safety check
        self.resource_monitor.check_all()
        
        # Check exit conditions
        should_stop, reason = state.should_stop()
        if should_stop:
            state.done = True
            state.exit_reason = reason
            return
        
        state.iteration_count += 1
        current_step = state.plan[state.step_index]
        
        self._log(f"\n{'='*70}")
        self._log(f"🔄 ITERATION {state.iteration_count} | STEP {state.step_index + 1}/{len(state.plan)}")
        self._log(f"{'='*70}")
        self._log(f"📝 Task: {current_step}\n")
        
        step_result = StepResult(
            step=current_step,
            status=StepStatus.IN_PROGRESS
        )
        
        start_time = time.time()
        max_attempts = 3
        
        for attempt in range(1, max_attempts + 1):
            self._log(f"🔨 Attempt {attempt}/{max_attempts}")
            
            try:
                # WRITE CODE
                workspace_snapshot = self.sandbox.get_workspace_snapshot()
                context = self._build_context(step_result)
                
                self._log("  ✏️  Writing code...")
                new_files = write_code(
                    current_step,
                    workspace_snapshot,
                    context,
                    self.llm
                )
                
                if not new_files:
                    self._log("  ⚠️  No code generated")
                    continue
                
                # Write files to workspace
                for filename, content in new_files.items():
                    self._log(f"  📄 Writing {filename}")
                    filepath = self.sandbox.workspace_root / filename
                    self.sandbox.safe_write(filepath, content)
                    step_result.code_written = content  # Store last written code
                
                # Syntax check
                for filename in new_files.keys():
                    filepath = self.sandbox.workspace_root / filename
                    is_valid, syntax_error = check_syntax(filepath)
                    if not is_valid:
                        self._log(f"  ❌ Syntax error in {filename}: {syntax_error}")
                        step_result.error = syntax_error
                        continue
                
                # EXECUTE
                self._log("  ▶️  Executing code...")
                execution = run_code(
                    entry_point="main.py",
                    workspace_path=str(self.sandbox.workspace_root),
                    timeout=self.config.execution_timeout
                )
                
                step_result.output = execution.stdout
                step_result.error = execution.stderr
                
                if execution.stdout:
                    self._log(f"  📤 Output:\n{truncate_output(execution.stdout, 20)}")
                if execution.stderr:
                    self._log(f"  ⚠️  Stderr:\n{truncate_output(execution.stderr, 10)}")
                
                # EVALUATE
                self._log("  🔍 Evaluating...")
                success, explanation = evaluate(
                    current_step,
                    execution,
                    self.llm
                )
                
                if success:
                    self._log(f"  ✅ SUCCESS: {explanation}")
                    
                    # REFACTOR
                    self._log("  🧹 Refactoring...")
                    for filename, content in new_files.items():
                        refactored = refactor_code(content, self.llm, focus="all")
                        filepath = self.sandbox.workspace_root / filename
                        self.sandbox.safe_write(filepath, refactored)
                    
                    step_result.status = StepStatus.SUCCESS
                    step_result.attempts = attempt
                    step_result.duration_seconds = time.time() - start_time
                    
                    state.history.append(step_result)
                    state.step_index += 1
                    state.consecutive_failures = 0
                    state.update_success_rate()
                    
                    self.memory.save_result(step_result)
                    
                    return
                else:
                    self._log(f"  ❌ FAILED: {explanation}")
                    
                    # DEBUG
                    if attempt < max_attempts:
                        self._log("  🐛 Debugging...")
                        error_msg = execution.stderr or explanation
                        
                        # Check if we've seen similar error before
                        similar_fix = self.memory.recall_similar_error(error_msg)
                        if similar_fix:
                            self._log("  💡 Found similar error in memory")
                        
                        # Debug the code
                        fixed = debug_code(
                            current_step,
                            error_msg,
                            step_result.code_written,
                            self.llm,
                            attempt
                        )
                        
                        # Write fixed code
                        for filename in new_files.keys():
                            filepath = self.sandbox.workspace_root / filename
                            self.sandbox.safe_write(filepath, fixed)
                        
                        step_result.error = error_msg
                        continue
            
            except Exception as e:
                self._log(f"  💥 Exception: {e}")
                step_result.error = str(e)
                continue
        
        # All attempts failed
        self._log(f"\n❌ Step failed after {max_attempts} attempts")
        step_result.status = StepStatus.FAILED
        step_result.duration_seconds = time.time() - start_time
        
        state.history.append(step_result)
        state.consecutive_failures += 1
        state.update_success_rate()
        
        self.memory.save_result(step_result)
        
        # Consider replanning
        if state.consecutive_failures >= 2:
            self._log("  🔄 Replanning due to consecutive failures...")
            new_plan = replan_from_failure(
                state.goal,
                current_step,
                step_result.error,
                self.llm
            )
            if new_plan:
                state.plan = new_plan
                state.step_index = 0
                state.consecutive_failures = 0
    
    def _build_context(self, step_result: StepResult) -> str:
        """Build context for code generation."""
        parts = []
        
        # Add recent history
        if self.state.history:
            parts.append("Recent History:")
            parts.append(summarize_history(self.state.history, self.llm))
        
        # Add previous errors if debugging
        if step_result.error:
            parts.append(f"\nPrevious Error:\n{step_result.error}")
        
        # Add learned patterns
        similar_errors = self.memory.recall_similar_error(step_result.error or "")
        if similar_errors:
            parts.append(f"\nSimilar Fix from Memory:\n{similar_errors}")
        
        context = "\n\n".join(parts)
        return truncate_context(context, max_tokens=2000)
    
    def _log(self, message: str):
        """Log message if verbose."""
        if self.verbose:
            print(message)
    
    def _log_summary(self):
        """Log execution summary."""
        if not self.verbose:
            return
        
        summary = self.state.get_summary()
        
        self._log(f"\n{'='*70}")
        self._log("📊 EXECUTION SUMMARY")
        self._log(f"{'='*70}")
        self._log(f"Goal: {summary['goal']}")
        self._log(f"Status: {summary['exit_reason']}")
        self._log(f"Completed: {summary['completed_steps']}/{summary['total_steps']} steps")
        self._log(f"Success Rate: {summary['success_rate']:.1%}")
        self._log(f"Iterations: {summary['total_iterations']}")
        self._log(f"Duration: {summary['duration_seconds']:.1f}s")
        self._log(f"{'='*70}\n")


def autonomous_loop(
    goal: str,
    llm_func: Callable[[str], str],
    workspace_path: str = "./workspace",
    safety_config: Optional[SafetyConfig] = None,
    verbose: bool = True
) -> AgentState:
    """
    Run the autonomous coding loop (convenience function).
    
    Args:
        goal: High-level goal
        llm_func: LLM interface function
        workspace_path: Workspace directory
        safety_config: Safety configuration
        verbose: Print progress
        
    Returns:
        Final agent state
    """
    agent = AutonomousAgent(
        llm_func=llm_func,
        workspace_path=workspace_path,
        safety_config=safety_config,
        verbose=verbose
    )
    
    return agent.run(goal)
