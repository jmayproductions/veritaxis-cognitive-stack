"""
Execution Engine

Advanced tool execution strategies.
"""

from typing import Dict, List, Any, Optional, Callable
from dataclasses import dataclass
from enum import Enum
import time


class ExecutionStrategy(Enum):
    """Execution strategies"""
    SEQUENTIAL = "sequential"
    PARALLEL = "parallel"
    PRIORITY_BASED = "priority_based"
    DEPENDENCY_BASED = "dependency_based"


@dataclass
class ExecutionTask:
    """Task for execution"""
    task_id: str
    tool_name: str
    parameters: Dict[str, Any]
    priority: int = 0
    dependencies: List[str] = None
    
    def __post_init__(self):
        if self.dependencies is None:
            self.dependencies = []


class SequentialExecutor:
    """
    Execute tools sequentially in order.
    
    Simple but reliable execution strategy.
    """
    
    def __init__(self, tool_executor: Callable):
        self.tool_executor = tool_executor
        self.execution_order: List[str] = []
    
    def execute(self, tasks: List[ExecutionTask]) -> List[Any]:
        """Execute tasks in order"""
        results = []
        
        for task in tasks:
            result = self.tool_executor(task.tool_name, task.parameters)
            results.append(result)
            self.execution_order.append(task.task_id)
        
        return results


class ParallelExecutor:
    """
    Execute tools in parallel (simplified).
    
    Note: This is a simplified version. Real parallel execution
    would use threading or async/await.
    """
    
    def __init__(self, tool_executor: Callable, max_workers: int = 4):
        self.tool_executor = tool_executor
        self.max_workers = max_workers
        self.execution_groups: List[List[str]] = []
    
    def execute(self, tasks: List[ExecutionTask]) -> List[Any]:
        """Execute tasks in parallel batches"""
        results = []
        
        # Group tasks into batches
        batches = [
            tasks[i:i + self.max_workers]
            for i in range(0, len(tasks), self.max_workers)
        ]
        
        # Execute each batch
        for batch in batches:
            batch_results = []
            batch_ids = []
            
            for task in batch:
                result = self.tool_executor(task.tool_name, task.parameters)
                batch_results.append(result)
                batch_ids.append(task.task_id)
            
            results.extend(batch_results)
            self.execution_groups.append(batch_ids)
        
        return results


class ToolExecutionEngine:
    """
    Advanced tool execution engine with multiple strategies.
    
    Features:
    - Multiple execution strategies
    - Dependency resolution
    - Priority-based execution
    - Result caching
    """
    
    def __init__(self, tool_executor: Callable):
        self.tool_executor = tool_executor
        self.sequential = SequentialExecutor(tool_executor)
        self.parallel = ParallelExecutor(tool_executor)
        self.result_cache: Dict[str, Any] = {}
    
    def execute_with_strategy(
        self,
        tasks: List[ExecutionTask],
        strategy: ExecutionStrategy = ExecutionStrategy.SEQUENTIAL
    ) -> List[Any]:
        """Execute tasks with specified strategy"""
        if strategy == ExecutionStrategy.SEQUENTIAL:
            return self.sequential.execute(tasks)
        
        elif strategy == ExecutionStrategy.PARALLEL:
            return self.parallel.execute(tasks)
        
        elif strategy == ExecutionStrategy.PRIORITY_BASED:
            return self._execute_priority_based(tasks)
        
        elif strategy == ExecutionStrategy.DEPENDENCY_BASED:
            return self._execute_dependency_based(tasks)
        
        return []
    
    def _execute_priority_based(self, tasks: List[ExecutionTask]) -> List[Any]:
        """Execute tasks ordered by priority"""
        # Sort by priority (highest first)
        sorted_tasks = sorted(tasks, key=lambda t: t.priority, reverse=True)
        return self.sequential.execute(sorted_tasks)
    
    def _execute_dependency_based(self, tasks: List[ExecutionTask]) -> List[Any]:
        """Execute tasks respecting dependencies"""
        # Build dependency graph
        task_map = {task.task_id: task for task in tasks}
        completed = set()
        results = {}
        
        def can_execute(task: ExecutionTask) -> bool:
            """Check if all dependencies are completed"""
            return all(dep in completed for dep in task.dependencies)
        
        # Execute tasks
        remaining = list(tasks)
        max_iterations = len(tasks) * 2  # Prevent infinite loops
        iterations = 0
        
        while remaining and iterations < max_iterations:
            executed_any = False
            
            for task in remaining[:]:
                if can_execute(task):
                    # Execute task
                    result = self.tool_executor(task.tool_name, task.parameters)
                    results[task.task_id] = result
                    completed.add(task.task_id)
                    remaining.remove(task)
                    executed_any = True
            
            if not executed_any:
                # Circular dependency or missing dependency
                break
            
            iterations += 1
        
        # Return results in original order
        return [results.get(task.task_id) for task in tasks if task.task_id in results]
    
    def cache_result(self, task_id: str, result: Any) -> None:
        """Cache execution result"""
        self.result_cache[task_id] = result
    
    def get_cached_result(self, task_id: str) -> Optional[Any]:
        """Get cached result"""
        return self.result_cache.get(task_id)
    
    def clear_cache(self) -> None:
        """Clear result cache"""
        self.result_cache.clear()
