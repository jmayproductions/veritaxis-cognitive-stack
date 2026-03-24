"""
Procedural Memory - Learned Behaviors and Workflows

Stores learned procedures, workflows, strategies, and behavioral patterns.
Enables skill acquisition and process optimization.
"""

import asyncio
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Callable
from collections import defaultdict
import logging

from .schemas import (
    ProceduralMemoryEntry,
    MemoryType,
    MemoryMetadata,
    MemoryStatus,
    AccessLevel,
)


class ProceduralMemory:
    """
    Procedural memory for behaviors, workflows, and learned strategies.
    
    Features:
    - Procedure storage and retrieval
    - Execution tracking and statistics
    - Success rate monitoring
    - Performance optimization
    - Version control for procedures
    - Automatic procedure refinement
    
    Memory Types:
    - Workflows: Multi-step processes
    - Strategies: Decision-making patterns
    - Behaviors: Learned responses
    - Skills: Acquired capabilities
    - Heuristics: Problem-solving rules
    
    Integration:
    - Reinforcement learning from execution outcomes
    - Version tracking with lineage
    - Performance metrics for optimization
    - Consolidation of successful patterns
    """
    
    def __init__(
        self,
        enable_optimization: bool = True,
        success_threshold: float = 0.8,
        min_executions_for_optimization: int = 10,
    ):
        """
        Initialize procedural memory.
        
        Args:
            enable_optimization: Enable automatic procedure optimization
            success_threshold: Success rate threshold for optimization
            min_executions_for_optimization: Min executions before optimizing
        """
        self._enable_optimization = enable_optimization
        self._success_threshold = success_threshold
        self._min_executions = min_executions_for_optimization
        
        # Storage
        self._procedures: Dict[str, ProceduralMemoryEntry] = {}
        self._procedure_versions: Dict[str, List[ProceduralMemoryEntry]] = defaultdict(list)
        
        # Execution tracking
        self._execution_history: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
        
        # Performance metrics
        self._metrics: Dict[str, Dict[str, Any]] = {}
        
        # Locks
        self._lock = asyncio.Lock()
        
        # Background tasks
        self._optimization_task: Optional[asyncio.Task] = None
        
        # Statistics
        self._stats = {
            "total_procedures": 0,
            "total_executions": 0,
            "successful_executions": 0,
            "failed_executions": 0,
            "optimizations": 0,
        }
        
        self._logger = logging.getLogger(__name__)
    
    async def start(self) -> None:
        """Start background tasks."""
        if self._enable_optimization:
            self._optimization_task = asyncio.create_task(self._optimization_loop())
        
        self._logger.info("ProceduralMemory started")
    
    async def stop(self) -> None:
        """Stop background tasks."""
        if self._optimization_task:
            self._optimization_task.cancel()
            try:
                await self._optimization_task
            except asyncio.CancelledError:
                pass
        
        self._logger.info("ProceduralMemory stopped")
    
    async def store_procedure(
        self,
        procedure_name: str,
        steps: List[Dict[str, Any]],
        description: Optional[str] = None,
        category: Optional[str] = None,
        tags: Optional[List[str]] = None,
    ) -> ProceduralMemoryEntry:
        """
        Store a procedure.
        
        Args:
            procedure_name: Unique procedure name
            steps: List of procedure steps
            description: Optional description
            category: Optional category
            tags: Optional tags
            
        Returns:
            Stored procedure entry
        """
        async with self._lock:
            # Check if procedure exists
            if procedure_name in self._procedures:
                # Create new version
                old_procedure = self._procedures[procedure_name]
                self._procedure_versions[procedure_name].append(old_procedure)
            
            # Create procedure entry
            metadata = MemoryMetadata(
                tags=tags or [],
            )
            
            content = {
                "description": description or "",
                "category": category or "general",
            }
            
            procedure = ProceduralMemoryEntry(
                memory_type=MemoryType.PROCEDURAL,
                procedure_name=procedure_name,
                steps=steps,
                content=content,
                metadata=metadata,
                status=MemoryStatus.ACTIVE,
                access_level=AccessLevel.SYSTEM,
            )
            
            # Store procedure
            self._procedures[procedure_name] = procedure
            
            # Initialize metrics
            self._metrics[procedure_name] = {
                "total_executions": 0,
                "successful_executions": 0,
                "failed_executions": 0,
                "average_duration": 0.0,
                "last_executed": None,
            }
            
            self._stats["total_procedures"] += 1
        
        self._logger.info(f"Stored procedure: {procedure_name} with {len(steps)} steps")
        
        return procedure
    
    async def get_procedure(
        self,
        procedure_name: str,
        version: Optional[int] = None,
    ) -> Optional[ProceduralMemoryEntry]:
        """
        Retrieve a procedure.
        
        Args:
            procedure_name: Procedure name
            version: Optional specific version
            
        Returns:
            Procedure entry or None
        """
        async with self._lock:
            if version is not None:
                versions = self._procedure_versions.get(procedure_name, [])
                return versions[version] if version < len(versions) else None
            
            return self._procedures.get(procedure_name)
    
    async def execute_procedure(
        self,
        procedure_name: str,
        context: Dict[str, Any],
        executor: Optional[Callable] = None,
    ) -> Dict[str, Any]:
        """
        Execute a procedure and track results.
        
        Args:
            procedure_name: Procedure to execute
            context: Execution context
            executor: Optional custom executor function
            
        Returns:
            Execution result
        """
        procedure = await self.get_procedure(procedure_name)
        
        if not procedure:
            raise ValueError(f"Procedure not found: {procedure_name}")
        
        start_time = datetime.utcnow()
        
        # Execute procedure
        try:
            if executor:
                result = await executor(procedure.steps, context)
            else:
                result = await self._default_executor(procedure.steps, context)
            
            success = True
            error = None
        except Exception as e:
            self._logger.error(f"Procedure {procedure_name} failed: {e}")
            success = False
            error = str(e)
            result = {"error": error}
        
        duration = (datetime.utcnow() - start_time).total_seconds()
        
        # Track execution
        await self._track_execution(
            procedure_name=procedure_name,
            success=success,
            duration=duration,
            context=context,
            result=result,
            error=error,
        )
        
        return result
    
    async def _default_executor(
        self,
        steps: List[Dict[str, Any]],
        context: Dict[str, Any],
    ) -> Dict[str, Any]:
        """
        Default procedure executor.
        
        Args:
            steps: Procedure steps
            context: Execution context
            
        Returns:
            Execution result
        """
        results = []
        
        for i, step in enumerate(steps):
            step_result = {
                "step_index": i,
                "step_name": step.get("name", f"step_{i}"),
                "action": step.get("action"),
                "status": "completed",
            }
            
            # Simple step execution (override with custom executor)
            if "action" in step:
                # Placeholder for actual execution logic
                step_result["output"] = f"Executed: {step['action']}"
            
            results.append(step_result)
        
        return {
            "status": "completed",
            "steps_executed": len(results),
            "step_results": results,
        }
    
    async def _track_execution(
        self,
        procedure_name: str,
        success: bool,
        duration: float,
        context: Dict[str, Any],
        result: Dict[str, Any],
        error: Optional[str],
    ) -> None:
        """Track procedure execution."""
        async with self._lock:
            procedure = self._procedures.get(procedure_name)
            
            if not procedure:
                return
            
            # Update procedure stats
            procedure.execution_count += 1
            if success:
                procedure.success_rate = (
                    (procedure.success_rate * (procedure.execution_count - 1) + 1.0)
                    / procedure.execution_count
                )
            else:
                procedure.success_rate = (
                    (procedure.success_rate * (procedure.execution_count - 1))
                    / procedure.execution_count
                )
            
            # Update average duration
            if procedure.average_duration:
                procedure.average_duration = (
                    (procedure.average_duration * (procedure.execution_count - 1) + duration)
                    / procedure.execution_count
                )
            else:
                procedure.average_duration = duration
            
            # Track execution history
            execution_record = {
                "timestamp": datetime.utcnow().isoformat(),
                "success": success,
                "duration": duration,
                "context_summary": {k: str(v)[:100] for k, v in context.items()},
                "error": error,
            }
            
            self._execution_history[procedure_name].append(execution_record)
            
            # Keep only last 100 executions
            if len(self._execution_history[procedure_name]) > 100:
                self._execution_history[procedure_name] = self._execution_history[procedure_name][-100:]
            
            # Update metrics
            metrics = self._metrics[procedure_name]
            metrics["total_executions"] += 1
            metrics["last_executed"] = datetime.utcnow().isoformat()
            
            if success:
                metrics["successful_executions"] += 1
                self._stats["successful_executions"] += 1
            else:
                metrics["failed_executions"] += 1
                self._stats["failed_executions"] += 1
            
            metrics["average_duration"] = (
                (metrics["average_duration"] * (metrics["total_executions"] - 1) + duration)
                / metrics["total_executions"]
            )
            
            self._stats["total_executions"] += 1
            
            # Update metadata
            procedure.metadata.accessed_at = datetime.utcnow()
            procedure.metadata.access_count += 1
    
    async def get_procedure_metrics(
        self,
        procedure_name: str,
    ) -> Optional[Dict[str, Any]]:
        """
        Get metrics for a procedure.
        
        Args:
            procedure_name: Procedure name
            
        Returns:
            Metrics dictionary
        """
        async with self._lock:
            procedure = self._procedures.get(procedure_name)
            if not procedure:
                return None
            
            metrics = self._metrics.get(procedure_name, {})
            history = self._execution_history.get(procedure_name, [])
            
            return {
                "procedure_name": procedure_name,
                "success_rate": procedure.success_rate,
                "execution_count": procedure.execution_count,
                "average_duration": procedure.average_duration,
                "metrics": metrics,
                "recent_history": history[-10:],  # Last 10 executions
            }
    
    async def optimize_procedure(
        self,
        procedure_name: str,
        optimization_strategy: str = "remove_slow_steps",
    ) -> Optional[ProceduralMemoryEntry]:
        """
        Optimize a procedure based on execution history.
        
        Args:
            procedure_name: Procedure to optimize
            optimization_strategy: Strategy to use
            
        Returns:
            Optimized procedure or None
        """
        async with self._lock:
            procedure = self._procedures.get(procedure_name)
            
            if not procedure:
                return None
            
            # Check if optimization is warranted
            if procedure.execution_count < self._min_executions:
                return None
            
            if procedure.success_rate >= self._success_threshold:
                return None  # Already performing well
            
            # Apply optimization strategy
            optimized_steps = list(procedure.steps)
            
            if optimization_strategy == "remove_slow_steps":
                # Placeholder: Remove steps that consistently take too long
                # In real implementation, would analyze step-level timing
                pass
            elif optimization_strategy == "reorder_steps":
                # Placeholder: Reorder steps for better performance
                pass
            
            # Create optimized version
            new_procedure = await self.store_procedure(
                procedure_name=procedure_name,
                steps=optimized_steps,
                description=procedure.content.get("description", ""),
                category=procedure.content.get("category", "general"),
                tags=procedure.metadata.tags,
            )
            
            self._stats["optimizations"] += 1
            
            self._logger.info(f"Optimized procedure: {procedure_name}")
            
            return new_procedure
    
    async def list_procedures(
        self,
        category: Optional[str] = None,
        min_success_rate: Optional[float] = None,
    ) -> List[Dict[str, Any]]:
        """
        List all procedures.
        
        Args:
            category: Filter by category
            min_success_rate: Filter by success rate
            
        Returns:
            List of procedure summaries
        """
        async with self._lock:
            procedures = []
            
            for name, procedure in self._procedures.items():
                if category and procedure.content.get("category") != category:
                    continue
                
                if min_success_rate and procedure.success_rate < min_success_rate:
                    continue
                
                procedures.append({
                    "procedure_name": name,
                    "steps_count": len(procedure.steps),
                    "category": procedure.content.get("category"),
                    "success_rate": procedure.success_rate,
                    "execution_count": procedure.execution_count,
                    "average_duration": procedure.average_duration,
                    "tags": procedure.metadata.tags,
                })
            
            return procedures
    
    async def get_stats(self) -> Dict[str, Any]:
        """Get procedural memory statistics."""
        async with self._lock:
            return {
                **self._stats,
                "procedures": len(self._procedures),
            }
    
    async def _optimization_loop(self) -> None:
        """Background task for automatic optimization."""
        while True:
            try:
                await asyncio.sleep(3600)  # Every hour
                await self._auto_optimize()
            except asyncio.CancelledError:
                break
            except Exception as e:
                self._logger.error(f"Optimization error: {e}")
    
    async def _auto_optimize(self) -> None:
        """Automatically optimize underperforming procedures."""
        procedure_names = list(self._procedures.keys())
        
        for name in procedure_names:
            try:
                await self.optimize_procedure(name)
            except Exception as e:
                self._logger.error(f"Failed to optimize procedure {name}: {e}")
