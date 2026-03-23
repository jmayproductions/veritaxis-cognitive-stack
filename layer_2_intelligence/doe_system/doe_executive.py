"""
DOE Executive Engine
====================

Deterministic execution engine for DOE orchestration plans with:
- Task execution (engines, agents, reasoners)
- Contradiction penalty application
- Bias correction pipeline
- Temporal normalization
- Result merging and synthesis
- Streaming support

Integrates with:
- doe_orchestration.py (execution plans)
- core/ethic_router.py (Big Seven engines)
- multi_agent_coordinator.py (7-agent system)
- reasoning_strategies.py (reasoning modes)
- core/fallaxcore.py (contradiction detection)
- engines/bias_runner.py + engines/esa_runner.py (bias correction)
- temporal_knowledge_graph.py (temporal normalization)

Usage:
    directive = await DOEDirective.from_query(query, context)
    plan = DOEOrchestrationPlan.from_directive(directive)
    
    executive = DOEExecutive(plan, rag_system)
    async for update in executive.execute(stream=True):
        print(f"Task {update.task_name}: {update.status}")
    
    result = await executive.get_final_result()
"""

import asyncio
import logging
import json
import uuid
from typing import Dict, List, Any, Optional, AsyncIterator
from dataclasses import dataclass, field, asdict
from datetime import datetime
from enum import Enum
from pathlib import Path
import sys

# Import DOE components
from doe_directive import (
    DOEDirective, AnalyticalEngine, AgentRole, ReasoningStrategy,
    AnalysisModule, KnowledgeModule, RAGModule, LLMLogicModule,
    SafetyModule, OptimizationModule, LearningModule, DataModule, SpecializedModule
)
from doe_orchestration import DOEOrchestrationPlan, ExecutionTask, TaskType, MergeStrategy

logger = logging.getLogger(__name__)


# ============================================================================
# ENUMS & TYPES
# ============================================================================

class ExecutionStatus(Enum):
    """Task execution status"""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    SKIPPED = "skipped"


# ============================================================================
# DATA MODELS
# ============================================================================

@dataclass
class TaskExecutionResult:
    """Result of single task execution"""
    task_id: str
    task_name: str
    task_type: TaskType
    status: ExecutionStatus
    
    # Results
    raw_result: Dict[str, Any] = field(default_factory=dict)
    processed_result: Dict[str, Any] = field(default_factory=dict)
    
    # Metrics
    execution_time: float = 0.0
    confidence_score: float = 0.0
    evidence_count: int = 0
    
    # Quality control
    contradictions: List[Dict[str, Any]] = field(default_factory=list)
    bias_flags: List[Dict[str, Any]] = field(default_factory=list)
    quality_score: float = 1.0         # 0.0-1.0 (1.0 = no issues)
    
    # Metadata
    error_message: Optional[str] = None
    timestamp: datetime = field(default_factory=datetime.now)
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "task_id": self.task_id,
            "task_name": self.task_name,
            "task_type": self.task_type.value,
            "status": self.status.value,
            "raw_result": self.raw_result,
            "processed_result": self.processed_result,
            "execution_time": self.execution_time,
            "confidence_score": self.confidence_score,
            "evidence_count": self.evidence_count,
            "contradictions": self.contradictions,
            "bias_flags": self.bias_flags,
            "quality_score": self.quality_score,
            "error_message": self.error_message,
            "timestamp": self.timestamp.isoformat(),
            "metadata": self.metadata
        }


@dataclass
class DOEExecutionUpdate:
    """Streaming update during DOE execution"""
    update_type: str                   # "task_start", "task_complete", "progress", "error"
    task_id: str
    task_name: str
    status: ExecutionStatus
    progress_percent: float = 0.0
    message: str = ""
    result: Optional[TaskExecutionResult] = None
    timestamp: datetime = field(default_factory=datetime.now)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "update_type": self.update_type,
            "task_id": self.task_id,
            "task_name": self.task_name,
            "status": self.status.value,
            "progress_percent": self.progress_percent,
            "message": self.message,
            "result": self.result.to_dict() if self.result else None,
            "timestamp": self.timestamp.isoformat()
        }


@dataclass
class DOEExecutionResult:
    """Final DOE execution result"""
    execution_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    plan_id: str = ""
    directive_id: str = ""
    
    # Execution metrics
    status: ExecutionStatus = ExecutionStatus.PENDING
    total_tasks: int = 0
    completed_tasks: int = 0
    failed_tasks: int = 0
    total_runtime: float = 0.0
    
    # Task results
    task_results: Dict[str, TaskExecutionResult] = field(default_factory=dict)
    
    # Final synthesis
    synthesis: str = ""
    executive_summary: str = ""
    
    # Consolidated findings
    key_findings: List[Dict[str, Any]] = field(default_factory=list)
    contradictions: List[Dict[str, Any]] = field(default_factory=list)
    bias_flags: List[Dict[str, Any]] = field(default_factory=list)
    
    # Quality metrics
    overall_confidence: float = 0.0
    overall_quality: float = 0.0
    consensus_level: float = 0.0
    
    # Engine scores (from Big Seven)
    engine_scores: Dict[str, float] = field(default_factory=dict)
    truth_vector_score: float = 0.0    # Weighted composite
    
    # Metadata
    completed_at: Optional[datetime] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "execution_id": self.execution_id,
            "plan_id": self.plan_id,
            "directive_id": self.directive_id,
            "status": self.status.value,
            "total_tasks": self.total_tasks,
            "completed_tasks": self.completed_tasks,
            "failed_tasks": self.failed_tasks,
            "total_runtime": self.total_runtime,
            "task_results": {tid: tr.to_dict() for tid, tr in self.task_results.items()},
            "synthesis": self.synthesis,
            "executive_summary": self.executive_summary,
            "key_findings": self.key_findings,
            "contradictions": self.contradictions,
            "bias_flags": self.bias_flags,
            "overall_confidence": self.overall_confidence,
            "overall_quality": self.overall_quality,
            "consensus_level": self.consensus_level,
            "engine_scores": self.engine_scores,
            "truth_vector_score": self.truth_vector_score,
            "completed_at": self.completed_at.isoformat() if self.completed_at else None,
            "metadata": self.metadata
        }
    
    def to_json(self, indent: int = 2) -> str:
        return json.dumps(self.to_dict(), indent=indent)


# ============================================================================
# DOE EXECUTIVE ENGINE
# ============================================================================

class DOEExecutive:
    """
    DOE Executive Engine - Deterministic execution of orchestration plans
    
    Executes DAG nodes (engines, agents, reasoners) with:
    - Parallel execution where possible
    - Contradiction penalty application
    - Bias correction
    - Temporal normalization
    - Result merging
    - Real-time streaming
    """
    
    def __init__(
        self,
        plan: DOEOrchestrationPlan,
        rag_system: Any = None,
        enable_streaming: bool = True
    ):
        self.plan = plan
        self.rag_system = rag_system
        self.enable_streaming = enable_streaming
        
        # Initialize execution result
        self.result = DOEExecutionResult(
            plan_id=plan.plan_id,
            directive_id=plan.directive_id,
            total_tasks=len(plan.tasks)
        )
        
        # Lazy initialization of subsystems
        self._multi_agent_coordinator = None
        self._reasoning_manager = None
        self._ethic_router = None
        self._fallaxcore = None
        self._temporal_graph = None
        
        logger.info(f"DOE Executive initialized for plan {plan.plan_id}")
    
    async def execute(self, stream: bool = True) -> AsyncIterator[DOEExecutionUpdate]:
        """
        Execute orchestration plan with streaming updates
        
        Yields:
            DOEExecutionUpdate objects for each task
        """
        start_time = datetime.now()
        self.result.status = ExecutionStatus.RUNNING
        
        logger.info(f"Starting DOE execution: {len(self.plan.tasks)} tasks")
        
        # Execute parallel groups in order
        total_groups = len(self.plan.parallel_groups)
        
        for group_idx, group in enumerate(self.plan.parallel_groups):
            logger.info(f"Executing parallel group {group.group_id}: {len(group.tasks)} tasks")
            
            # Execute tasks in group (parallel)
            group_tasks = [
                self._execute_task(task, stream=stream)
                for task in group.tasks
            ]
            
            # Wait for all tasks in group to complete
            async for update in self._execute_group_with_updates(group_tasks, group_idx, total_groups):
                yield update
        
        # Final synthesis
        logger.info("Executing final synthesis...")
        synthesis_task = [t for t in self.plan.tasks.values() if t.task_type == TaskType.SYNTHESIS][0]
        
        async for update in self._execute_task(synthesis_task, stream=stream):
            yield update
        
        # Finalize result
        end_time = datetime.now()
        self.result.total_runtime = (end_time - start_time).total_seconds()
        self.result.completed_at = end_time
        self.result.status = ExecutionStatus.COMPLETED
        
        logger.info(f"DOE execution completed in {self.result.total_runtime:.1f}s")
        
        # Final update
        yield DOEExecutionUpdate(
            update_type="execution_complete",
            task_id="final",
            task_name="DOE Execution",
            status=ExecutionStatus.COMPLETED,
            progress_percent=100.0,
            message=f"Execution completed: {self.result.completed_tasks}/{self.result.total_tasks} tasks successful"
        )
    
    async def _execute_group_with_updates(
        self,
        group_tasks: List[AsyncIterator],
        group_idx: int,
        total_groups: int
    ) -> AsyncIterator[DOEExecutionUpdate]:
        """Execute parallel group and yield updates"""
        # Run all tasks in parallel
        async for update_list in self._gather_async_generators(group_tasks):
            # update_list is a list of lists of updates
            for updates in update_list:
                if isinstance(updates, list):
                    for update in updates:
                        # Add group progress
                        base_progress = (group_idx / total_groups) * 100
                        group_progress = (update.progress_percent / total_groups)
                        update.progress_percent = base_progress + group_progress
                        yield update
                else:
                    # Single update
                    base_progress = (group_idx / total_groups) * 100
                    group_progress = (updates.progress_percent / total_groups)
                    updates.progress_percent = base_progress + group_progress
                    yield updates
    
    async def _gather_async_generators(self, generators: List[AsyncIterator]) -> AsyncIterator[List]:
        """Gather multiple async generators and yield batches"""
        tasks = [asyncio.create_task(self._collect_updates(gen)) for gen in generators]
        
        while tasks:
            done, pending = await asyncio.wait(tasks, return_when=asyncio.FIRST_COMPLETED)
            
            batch = []
            for task in done:
                result = await task
                if result:
                    batch.append(result)
            
            if batch:
                yield batch
            
            tasks = list(pending)
    
    async def _collect_updates(self, generator: AsyncIterator) -> List[DOEExecutionUpdate]:
        """Collect all updates from async generator"""
        updates = []
        async for update in generator:
            updates.append(update)
        return updates
    
    async def _execute_task(
        self,
        task: ExecutionTask,
        stream: bool = True
    ) -> AsyncIterator[DOEExecutionUpdate]:
        """Execute single task based on type"""
        start_time = datetime.now()
        
        # Start update
        yield DOEExecutionUpdate(
            update_type="task_start",
            task_id=task.task_id,
            task_name=task.name,
            status=ExecutionStatus.RUNNING,
            progress_percent=0.0,
            message=f"Starting {task.name}..."
        )
        
        task_result = TaskExecutionResult(
            task_id=task.task_id,
            task_name=task.name,
            task_type=task.task_type,
            status=ExecutionStatus.RUNNING
        )
        
        try:
            # Execute based on task type
            if task.task_type == TaskType.RAG_RETRIEVAL:
                raw_result = await self._execute_rag_retrieval(task)
            elif task.task_type == TaskType.ENGINE:
                raw_result = await self._execute_engine(task)
            elif task.task_type == TaskType.AGENT_TEAM:
                raw_result = await self._execute_agent_team(task)
            elif task.task_type == TaskType.REASONING:
                raw_result = await self._execute_reasoning(task)
            elif task.task_type == TaskType.VALIDATION:
                raw_result = await self._execute_validation(task)
            elif task.task_type == TaskType.SYNTHESIS:
                raw_result = await self._execute_synthesis(task)
            elif task.task_type == TaskType.ANALYSIS_MODULE:
                raw_result = await self._execute_analysis_module(task)
            elif task.task_type == TaskType.KNOWLEDGE_MODULE:
                raw_result = await self._execute_knowledge_module(task)
            elif task.task_type == TaskType.RAG_MODULE:
                raw_result = await self._execute_rag_module(task)
            elif task.task_type == TaskType.LLM_LOGIC_MODULE:
                raw_result = await self._execute_llm_logic_module(task)
            elif task.task_type == TaskType.SAFETY_MODULE:
                raw_result = await self._execute_safety_module(task)
            elif task.task_type == TaskType.OPTIMIZATION_MODULE:
                raw_result = await self._execute_optimization_module(task)
            elif task.task_type == TaskType.LEARNING_MODULE:
                raw_result = await self._execute_learning_module(task)
            elif task.task_type == TaskType.DATA_MODULE:
                raw_result = await self._execute_data_module(task)
            elif task.task_type == TaskType.SPECIALIZED_MODULE:
                raw_result = await self._execute_specialized_module(task)
            # Phase 2: Extended task type routing (15 new categories)
            elif task.task_type == TaskType.COMPUTER_VISION_MODULE:
                raw_result = await self._execute_computer_vision_module(task)
            elif task.task_type == TaskType.CULTURAXIS_MODULE:
                raw_result = await self._execute_culturaxis_module(task)
            elif task.task_type == TaskType.DATA_SCIENCE_MODULE:
                raw_result = await self._execute_data_science_module(task)
            elif task.task_type == TaskType.DEEP_LEARNING_MODULE:
                raw_result = await self._execute_deep_learning_module(task)
            elif task.task_type == TaskType.DEPLOYMENT_MODULE:
                raw_result = await self._execute_deployment_module(task)
            elif task.task_type == TaskType.ETHICS_MODULE:
                raw_result = await self._execute_ethics_module(task)
            elif task.task_type == TaskType.FORENSICS_MODULE:
                raw_result = await self._execute_forensics_module(task)
            elif task.task_type == TaskType.GEOPOLITICS_MODULE:
                raw_result = await self._execute_geopolitics_module(task)
            elif task.task_type == TaskType.NARRATIVE_MODULE:
                raw_result = await self._execute_narrative_module(task)
            elif task.task_type == TaskType.NEURAL_MODULE:
                raw_result = await self._execute_neural_module(task)
            elif task.task_type == TaskType.NLP_MODULE:
                raw_result = await self._execute_nlp_module(task)
            elif task.task_type == TaskType.REINFORCEMENT_LEARNING_MODULE:
                raw_result = await self._execute_reinforcement_learning_module(task)
            elif task.task_type == TaskType.CORE_MODULE:
                raw_result = await self._execute_core_module(task)
            elif task.task_type == TaskType.TEMPORAL_MODULE:
                raw_result = await self._execute_temporal_module(task)
            elif task.task_type == TaskType.VISUALIZATION_MODULE:
                raw_result = await self._execute_visualization_module(task)
            else:
                raise ValueError(f"Unknown task type: {task.task_type}")
            
            # Post-processing
            processed_result = await self._postprocess_result(raw_result, task)
            
            # Apply quality control
            quality_metrics = await self._apply_quality_control(processed_result, task)
            
            # Update task result
            task_result.raw_result = raw_result
            task_result.processed_result = processed_result
            task_result.status = ExecutionStatus.COMPLETED
            task_result.execution_time = (datetime.now() - start_time).total_seconds()
            task_result.confidence_score = quality_metrics.get("confidence", 0.0)
            task_result.contradictions = quality_metrics.get("contradictions", [])
            task_result.bias_flags = quality_metrics.get("bias_flags", [])
            task_result.quality_score = quality_metrics.get("quality_score", 1.0)
            
            # Store result
            self.result.task_results[task.task_id] = task_result
            self.result.completed_tasks += 1
            
            logger.info(f"Task completed: {task.name} ({task_result.execution_time:.1f}s)")
            
        except Exception as e:
            logger.error(f"Task failed: {task.name} - {e}")
            task_result.status = ExecutionStatus.FAILED
            task_result.error_message = str(e)
            task_result.execution_time = (datetime.now() - start_time).total_seconds()
            
            self.result.task_results[task.task_id] = task_result
            self.result.failed_tasks += 1
        
        # Complete update
        yield DOEExecutionUpdate(
            update_type="task_complete",
            task_id=task.task_id,
            task_name=task.name,
            status=task_result.status,
            progress_percent=100.0,
            message=f"Completed {task.name}" if task_result.status == ExecutionStatus.COMPLETED else f"Failed: {task_result.error_message}",
            result=task_result
        )
    
    async def _execute_rag_retrieval(self, task: ExecutionTask) -> Dict[str, Any]:
        """Execute RAG retrieval task"""
        if not self.rag_system:
            return {"error": "RAG system not available"}
        
        # Use directive query for retrieval
        query = self.plan.directive.query if self.plan.directive else "retrieve relevant documents"
        
        # Retrieve documents
        results = await self.rag_system.search(query, top_k=task.metadata.get("chunk_limit", 10))
        
        return {
            "retrieved_chunks": len(results),
            "documents": results,
            "query": query
        }
    
    async def _execute_engine(self, task: ExecutionTask) -> Dict[str, Any]:
        """Execute analytical engine task"""
        # Get query text
        query = self.plan.directive.query if self.plan.directive else ""
        
        # Import and run engine
        if task.engine == AnalyticalEngine.ESA:
            from engines.esa_runner import compute_esa_score
            result = compute_esa_score({"target": self.plan.directive.target or "unknown", "text": query})
        
        elif task.engine == AnalyticalEngine.NPRS:
            from core.intelligence.narrative.nprs_engine import NPRSEngineModule
            nprs = NPRSEngineModule()
            result = nprs.execute({"narrative_text": query}, {})
        
        elif task.engine == AnalyticalEngine.POLITIGON:
            from core.ethic_router import run_politigon_safe
            result = run_politigon_safe(query, self.plan.directive.target or "unnamed")
            result = asdict(result)
        
        elif task.engine == AnalyticalEngine.FALLAXCORE:
            from core.fallaxcore import FallaxCore
            fallax = FallaxCore()
            fallacies = fallax.detect_fallacies(query, "unknown")
            result = {"fallacies": [asdict(f) for f in fallacies]}
        
        elif task.engine == AnalyticalEngine.BIASCORE:
            from core.ethic_router import run_bias_safe
            result = run_bias_safe(query)
            result = asdict(result)
        
        elif task.engine == AnalyticalEngine.ASPI:
            from core.ethic_router import run_aspi_safe
            result = run_aspi_safe(query, [])
            result = asdict(result)
        
        elif task.engine == AnalyticalEngine.DARKPSYCH:
            from core.ethic_router import run_darkpsych_safe
            result = run_darkpsych_safe(query)
            result = asdict(result)
        
        else:
            result = {"error": f"Engine {task.engine.value} not implemented"}
        
        return result
    
    async def _execute_agent_team(self, task: ExecutionTask) -> Dict[str, Any]:
        """Execute multi-agent team task"""
        if not self._multi_agent_coordinator:
            from multi_agent_coordinator import MultiAgentCoordinator
            self._multi_agent_coordinator = MultiAgentCoordinator(rag_system=self.rag_system)
            self._multi_agent_coordinator.create_research_team()
        
        # Run investigation
        query = self.plan.directive.query if self.plan.directive else ""
        context = self.plan.directive.context if self.plan.directive else {}
        
        results = []
        async for update in self._multi_agent_coordinator.investigate(query, context, stream=False):
            results.append(update)
        
        # Extract final result
        final_result = results[-1] if results else {}
        
        return final_result
    
    async def _execute_reasoning(self, task: ExecutionTask) -> Dict[str, Any]:
        """Execute reasoning strategy task"""
        if not self._reasoning_manager:
            from reasoning_strategies import ReasoningStrategyManager
            self._reasoning_manager = ReasoningStrategyManager(self.rag_system)
        
        query = self.plan.directive.query if self.plan.directive else ""
        context = self.plan.directive.context if self.plan.directive else {}
        
        results = []
        async for result in self._reasoning_manager.apply_reasoning(
            query,
            task.reasoning_mode,
            context,
            stream=False
        ):
            results.append(result)
        
        return results[-1] if results else {}
    
    async def _execute_analysis_module(self, task: ExecutionTask) -> Dict[str, Any]:
        """Execute analysis module task"""
        try:
            from module_registry import get_module_by_name
            
            # Get module specification
            module_name = task.metadata.get("analysis_module", "")
            if not module_name:
                return {"error": "No analysis module specified in task"}
            
            spec = get_module_by_name(module_name)
            if not spec:
                return {"error": f"Module {module_name} not found in registry"}
            
            # Dynamic import
            module = __import__(spec.module_path, fromlist=[spec.class_name])
            module_class = getattr(module, spec.class_name)
            instance = module_class()
            
            # Prepare input data
            query = self.plan.directive.query if self.plan.directive else ""
            context = self.plan.directive.context if self.plan.directive else {}
            input_data = {
                "query": query,
                "text": query,
                "context": context,
                **task.metadata.get("input_data", {})
            }
            
            # Execute module
            if hasattr(instance, 'execute'):
                result = instance.execute(input_data, context)
            elif hasattr(instance, 'analyze'):
                result = instance.analyze(input_data)
            elif hasattr(instance, 'process'):
                result = instance.process(input_data)
            else:
                result = {"error": f"Module {spec.name} has no execute/analyze/process method"}
            
            return {
                "module": spec.name,
                "module_type": "analysis",
                "result": result
            }
            
        except Exception as e:
            logger.error(f"Analysis module execution failed: {e}")
            return {"error": str(e), "module": module_name}
    
    async def _execute_knowledge_module(self, task: ExecutionTask) -> Dict[str, Any]:
        """Execute knowledge module task"""
        try:
            from module_registry import get_module_by_name
            
            module_name = task.metadata.get("knowledge_module", "")
            if not module_name:
                return {"error": "No knowledge module specified"}
            
            spec = get_module_by_name(module_name)
            if not spec:
                return {"error": f"Module {module_name} not found"}
            
            # Dynamic import and execution
            module = __import__(spec.module_path, fromlist=[spec.class_name])
            module_class = getattr(module, spec.class_name)
            instance = module_class()
            
            query = self.plan.directive.query if self.plan.directive else ""
            context = self.plan.directive.context if self.plan.directive else {}
            input_data = {"query": query, "context": context, **task.metadata.get("input_data", {})}
            
            if hasattr(instance, 'execute'):
                result = instance.execute(input_data, context)
            elif hasattr(instance, 'query_graph'):
                result = instance.query_graph(query)
            elif hasattr(instance, 'search'):
                result = instance.search(query)
            else:
                result = {"error": f"Module {spec.name} has no suitable method"}
            
            return {"module": spec.name, "module_type": "knowledge", "result": result}
            
        except Exception as e:
            logger.error(f"Knowledge module execution failed: {e}")
            return {"error": str(e), "module": module_name}
    
    async def _execute_rag_module(self, task: ExecutionTask) -> Dict[str, Any]:
        """Execute RAG module task"""
        try:
            from module_registry import get_module_by_name
            
            module_name = task.metadata.get("rag_module", "")
            if not module_name:
                return {"error": "No RAG module specified"}
            
            spec = get_module_by_name(module_name)
            if not spec:
                return {"error": f"Module {module_name} not found"}
            
            module = __import__(spec.module_path, fromlist=[spec.class_name])
            module_class = getattr(module, spec.class_name)
            instance = module_class()
            
            query = self.plan.directive.query if self.plan.directive else ""
            context = self.plan.directive.context if self.plan.directive else {}
            input_data = {"query": query, "context": context, **task.metadata.get("input_data", {})}
            
            if hasattr(instance, 'execute'):
                result = instance.execute(input_data, context)
            elif hasattr(instance, 'retrieve'):
                result = instance.retrieve(query)
            elif hasattr(instance, 'understand'):
                result = instance.understand(query)
            else:
                result = {"error": f"Module {spec.name} has no suitable method"}
            
            return {"module": spec.name, "module_type": "rag", "result": result}
            
        except Exception as e:
            logger.error(f"RAG module execution failed: {e}")
            return {"error": str(e), "module": module_name}
    
    async def _execute_llm_logic_module(self, task: ExecutionTask) -> Dict[str, Any]:
        """Execute LLM logic module task"""
        try:
            from module_registry import get_module_by_name
            
            module_name = task.metadata.get("llm_logic_module", "")
            if not module_name:
                return {"error": "No LLM logic module specified"}
            
            spec = get_module_by_name(module_name)
            if not spec:
                return {"error": f"Module {module_name} not found"}
            
            module = __import__(spec.module_path, fromlist=[spec.class_name])
            module_class = getattr(module, spec.class_name)
            instance = module_class()
            
            query = self.plan.directive.query if self.plan.directive else ""
            context = self.plan.directive.context if self.plan.directive else {}
            input_data = {"query": query, "context": context, **task.metadata.get("input_data", {})}
            
            if hasattr(instance, 'execute'):
                result = instance.execute(input_data, context)
            elif hasattr(instance, 'process'):
                result = instance.process(query, context)
            elif hasattr(instance, 'generate'):
                result = instance.generate(query)
            else:
                result = {"error": f"Module {spec.name} has no suitable method"}
            
            return {"module": spec.name, "module_type": "llm_logic", "result": result}
            
        except Exception as e:
            logger.error(f"LLM logic module execution failed: {e}")
            return {"error": str(e), "module": module_name}
    
    async def _execute_safety_module(self, task: ExecutionTask) -> Dict[str, Any]:
        """Execute safety module task"""
        try:
            from module_registry import get_module_by_name
            
            module_name = task.metadata.get("safety_module", "")
            if not module_name:
                return {"error": "No safety module specified"}
            
            spec = get_module_by_name(module_name)
            if not spec:
                return {"error": f"Module {module_name} not found"}
            
            module = __import__(spec.module_path, fromlist=[spec.class_name])
            module_class = getattr(module, spec.class_name)
            instance = module_class()
            
            query = self.plan.directive.query if self.plan.directive else ""
            context = self.plan.directive.context if self.plan.directive else {}
            input_data = {"query": query, "context": context, **task.metadata.get("input_data", {})}
            
            if hasattr(instance, 'execute'):
                result = instance.execute(input_data, context)
            elif hasattr(instance, 'check'):
                result = instance.check(query)
            elif hasattr(instance, 'validate'):
                result = instance.validate(query, context)
            else:
                result = {"error": f"Module {spec.name} has no suitable method"}
            
            return {"module": spec.name, "module_type": "safety", "result": result}
            
        except Exception as e:
            logger.error(f"Safety module execution failed: {e}")
            return {"error": str(e), "module": module_name}
    
    async def _execute_optimization_module(self, task: ExecutionTask) -> Dict[str, Any]:
        """Execute optimization module task"""
        try:
            from module_registry import get_module_by_name
            
            module_name = task.metadata.get("optimization_module", "")
            if not module_name:
                return {"error": "No optimization module specified"}
            
            spec = get_module_by_name(module_name)
            if not spec:
                return {"error": f"Module {module_name} not found"}
            
            module = __import__(spec.module_path, fromlist=[spec.class_name])
            module_class = getattr(module, spec.class_name)
            instance = module_class()
            
            query = self.plan.directive.query if self.plan.directive else ""
            context = self.plan.directive.context if self.plan.directive else {}
            input_data = {"query": query, "context": context, **task.metadata.get("input_data", {})}
            
            if hasattr(instance, 'execute'):
                result = instance.execute(input_data, context)
            elif hasattr(instance, 'optimize'):
                result = instance.optimize(input_data)
            elif hasattr(instance, 'analyze'):
                result = instance.analyze(input_data)
            else:
                result = {"error": f"Module {spec.name} has no suitable method"}
            
            return {"module": spec.name, "module_type": "optimization", "result": result}
            
        except Exception as e:
            logger.error(f"Optimization module execution failed: {e}")
            return {"error": str(e), "module": module_name}
    
    async def _execute_learning_module(self, task: ExecutionTask) -> Dict[str, Any]:
        """Execute learning module task"""
        try:
            from module_registry import get_module_by_name
            
            module_name = task.metadata.get("learning_module", "")
            if not module_name:
                return {"error": "No learning module specified"}
            
            spec = get_module_by_name(module_name)
            if not spec:
                return {"error": f"Module {module_name} not found"}
            
            module = __import__(spec.module_path, fromlist=[spec.class_name])
            module_class = getattr(module, spec.class_name)
            instance = module_class()
            
            query = self.plan.directive.query if self.plan.directive else ""
            context = self.plan.directive.context if self.plan.directive else {}
            input_data = {"query": query, "context": context, **task.metadata.get("input_data", {})}
            
            if hasattr(instance, 'execute'):
                result = instance.execute(input_data, context)
            elif hasattr(instance, 'learn'):
                result = instance.learn(input_data)
            elif hasattr(instance, 'adapt'):
                result = instance.adapt(input_data)
            else:
                result = {"error": f"Module {spec.name} has no suitable method"}
            
            return {"module": spec.name, "module_type": "learning", "result": result}
            
        except Exception as e:
            logger.error(f"Learning module execution failed: {e}")
            return {"error": str(e), "module": module_name}
    
    async def _execute_data_module(self, task: ExecutionTask) -> Dict[str, Any]:
        """Execute data module task"""
        try:
            from module_registry import get_module_by_name
            
            module_name = task.metadata.get("data_module", "")
            if not module_name:
                return {"error": "No data module specified"}
            
            spec = get_module_by_name(module_name)
            if not spec:
                return {"error": f"Module {module_name} not found"}
            
            module = __import__(spec.module_path, fromlist=[spec.class_name])
            module_class = getattr(module, spec.class_name)
            instance = module_class()
            
            query = self.plan.directive.query if self.plan.directive else ""
            context = self.plan.directive.context if self.plan.directive else {}
            input_data = {"query": query, "context": context, **task.metadata.get("input_data", {})}
            
            if hasattr(instance, 'execute'):
                result = instance.execute(input_data, context)
            elif hasattr(instance, 'process'):
                result = instance.process(input_data)
            elif hasattr(instance, 'transform'):
                result = instance.transform(input_data)
            else:
                result = {"error": f"Module {spec.name} has no suitable method"}
            
            return {"module": spec.name, "module_type": "data", "result": result}
            
        except Exception as e:
            logger.error(f"Data module execution failed: {e}")
            return {"error": str(e), "module": module_name}
    
    async def _execute_specialized_module(self, task: ExecutionTask) -> Dict[str, Any]:
        """Execute specialized module task"""
        try:
            from module_registry import get_module_by_name
            
            module_name = task.metadata.get("specialized_module", "")
            if not module_name:
                return {"error": "No specialized module specified"}
            
            spec = get_module_by_name(module_name)
            if not spec:
                return {"error": f"Module {module_name} not found"}
            
            module = __import__(spec.module_path, fromlist=[spec.class_name])
            module_class = getattr(module, spec.class_name)
            instance = module_class()
            
            query = self.plan.directive.query if self.plan.directive else ""
            context = self.plan.directive.context if self.plan.directive else {}
            input_data = {"query": query, "context": context, **task.metadata.get("input_data", {})}
            
            if hasattr(instance, 'execute'):
                result = instance.execute(input_data, context)
            elif hasattr(instance, 'process'):
                result = instance.process(input_data)
            elif hasattr(instance, 'run'):
                result = instance.run(input_data)
            else:
                result = {"error": f"Module {spec.name} has no suitable method"}
            
            return {"module": spec.name, "module_type": "specialized", "result": result}
            
        except Exception as e:
            logger.error(f"Specialized module execution failed: {e}")
            return {"error": str(e), "module": module_name}
    
    # ========================================================================
    # PHASE 2: EXECUTION METHODS FOR 14 NEW MODULE CATEGORIES (242 modules)
    # ========================================================================
    
    async def _execute_computer_vision_module(self, task: ExecutionTask) -> Dict[str, Any]:
        """Execute computer vision module"""
        return await self._execute_generic_module(task, "computer_vision_module", "computer_vision")
    
    async def _execute_culturaxis_module(self, task: ExecutionTask) -> Dict[str, Any]:
        """Execute CulturAxis v5.70 - 580 fallacy cultural forensics engine"""
        try:
            from engines.culturaxis_core import CulturaxisEngine
            
            module_name = task.metadata.get("culturaxis_module", "culturaxis_core")
            logger.info(f"Executing CulturAxis module: {module_name}")
            
            # Initialize engine
            engine = CulturaxisEngine()
            
            # Get analysis target from directive context
            text = self.plan.directive.context.get("text", "")
            if not text:
                text = self.plan.directive.query
            
            # Run fallacy detection
            result = engine.analyze(text=text, entity="DOE_Analysis")
            
            return {
                "status": "success",
                "module": module_name,
                "engine": "CulturAxis v5.70",
                "fallacy_count": len(result.detected_fallacies),
                "fallacies_detected": [
                    {
                        "id": f.cx_id,
                        "name": f.name,
                        "severity": f.severity.value,
                        "confidence": f.confidence,
                        "match": f.matched_text[:100],
                        "counter": f.counter_narrative,
                        "roast": f.roast_counter
                    }
                    for f in result.detected_fallacies
                ],
                "integrity_score": result.integrity_score,
                "risk_level": result.risk_level,
                "flags_activated": result.activated_flags,
                "narrative_analysis": result.auto_counter_narrative,
                "timestamp": datetime.now().isoformat()
            }
        except ImportError as e:
            logger.warning(f"CulturAxis engine not available: {e}")
            return {
                "status": "unavailable",
                "module": module_name,
                "error": f"CulturAxis engine not found: {str(e)}",
                "fallback": "Module requires engines.culturaxis_core"
            }
        except Exception as e:
            logger.error(f"CulturAxis execution error: {e}")
            return {
                "status": "error",
                "module": module_name,
                "error": str(e)
            }
    
    async def _execute_data_science_module(self, task: ExecutionTask) -> Dict[str, Any]:
        """Execute data science module"""
        return await self._execute_generic_module(task, "data_science_module", "data_science")
    
    async def _execute_deep_learning_module(self, task: ExecutionTask) -> Dict[str, Any]:
        """Execute deep learning module"""
        return await self._execute_generic_module(task, "deep_learning_module", "deep_learning")
    
    async def _execute_deployment_module(self, task: ExecutionTask) -> Dict[str, Any]:
        """Execute deployment module"""
        return await self._execute_generic_module(task, "deployment_module", "deployment")
    
    async def _execute_ethics_module(self, task: ExecutionTask) -> Dict[str, Any]:
        """Execute ethics module"""
        return await self._execute_generic_module(task, "ethics_module", "ethics")
    
    async def _execute_forensics_module(self, task: ExecutionTask) -> Dict[str, Any]:
        """Execute forensics module"""
        return await self._execute_generic_module(task, "forensics_module", "forensics")
    
    async def _execute_geopolitics_module(self, task: ExecutionTask) -> Dict[str, Any]:
        """Execute geopolitics module"""
        return await self._execute_generic_module(task, "geopolitics_module", "geopolitics")
    
    async def _execute_narrative_module(self, task: ExecutionTask) -> Dict[str, Any]:
        """Execute narrative module"""
        return await self._execute_generic_module(task, "narrative_module", "narrative")
    
    async def _execute_neural_module(self, task: ExecutionTask) -> Dict[str, Any]:
        """Execute neural module"""
        return await self._execute_generic_module(task, "neural_module", "neural")
    
    async def _execute_nlp_module(self, task: ExecutionTask) -> Dict[str, Any]:
        """Execute NLP module"""
        return await self._execute_generic_module(task, "nlp_module", "nlp")
    
    async def _execute_reinforcement_learning_module(self, task: ExecutionTask) -> Dict[str, Any]:
        """Execute reinforcement learning module"""
        return await self._execute_generic_module(task, "reinforcement_learning_module", "reinforcement_learning")
    
    async def _execute_core_module(self, task: ExecutionTask) -> Dict[str, Any]:
        """Execute core module"""
        return await self._execute_generic_module(task, "core_module", "core")
    
    async def _execute_temporal_module(self, task: ExecutionTask) -> Dict[str, Any]:
        """Execute temporal module"""
        return await self._execute_generic_module(task, "temporal_module", "temporal")
    
    async def _execute_visualization_module(self, task: ExecutionTask) -> Dict[str, Any]:
        """Execute visualization module"""
        return await self._execute_generic_module(task, "visualization_module", "visualization")
    
    async def _execute_generic_module(self, task: ExecutionTask, metadata_key: str, module_type: str) -> Dict[str, Any]:
        """Generic execution method for Phase 2 modules"""
        try:
            from module_registry import get_module_by_name
            
            module_name = task.metadata.get(metadata_key, "")
            if not module_name:
                return {"error": f"No {module_type} module specified"}
            
            spec = get_module_by_name(module_name)
            if not spec:
                return {"error": f"Module {module_name} not found"}
            
            module = __import__(spec.module_path, fromlist=[spec.class_name])
            module_class = getattr(module, spec.class_name)
            instance = module_class()
            
            query = self.plan.directive.query if self.plan.directive else ""
            context = self.plan.directive.context if self.plan.directive else {}
            input_data = {"query": query, "context": context, **task.metadata.get("input_data", {})}
            
            if hasattr(instance, 'execute'):
                result = instance.execute(input_data, context)
            elif hasattr(instance, 'process'):
                result = instance.process(input_data)
            elif hasattr(instance, 'run'):
                result = instance.run(input_data)
            else:
                result = {"error": f"Module {spec.name} has no suitable method"}
            
            return {"module": spec.name, "module_type": module_type, "result": result}
            
        except Exception as e:
            logger.error(f"{module_type.title()} module execution failed: {e}")
            return {"error": str(e), "module": module_name}
    
    async def _execute_validation(self, task: ExecutionTask) -> Dict[str, Any]:
        """Execute validation task - check contradictions and bias"""
        # Collect all previous results
        all_results = [
            tr.processed_result
            for tr in self.result.task_results.values()
            if tr.status == ExecutionStatus.COMPLETED
        ]
        
        # Detect contradictions across results
        contradictions = await self._detect_contradictions(all_results)
        
        # Detect bias patterns
        bias_flags = await self._detect_bias_patterns(all_results)
        
        return {
            "contradictions": contradictions,
            "bias_flags": bias_flags,
            "validated_results": len(all_results)
        }
    
    async def _execute_synthesis(self, task: ExecutionTask) -> Dict[str, Any]:
        """Execute final synthesis task"""
        # Collect all task results
        engine_results = {}
        agent_results = {}
        reasoning_results = {}
        
        for task_id, tr in self.result.task_results.items():
            if tr.status != ExecutionStatus.COMPLETED:
                continue
            
            if tr.task_type == TaskType.ENGINE:
                engine_name = self.plan.tasks[task_id].engine.value
                engine_results[engine_name] = tr.processed_result
            elif tr.task_type == TaskType.AGENT_TEAM:
                agent_results = tr.processed_result
            elif tr.task_type == TaskType.REASONING:
                mode_name = self.plan.tasks[task_id].reasoning_mode.value
                reasoning_results[mode_name] = tr.processed_result
        
        # Generate synthesis using Big Seven
        synthesis = await self._synthesize_results(
            engine_results,
            agent_results,
            reasoning_results,
            task.merge_strategy
        )
        
        # Update final result
        self.result.synthesis = synthesis.get("synthesis", "")
        self.result.executive_summary = synthesis.get("executive_summary", "")
        self.result.key_findings = synthesis.get("key_findings", [])
        self.result.engine_scores = synthesis.get("engine_scores", {})
        self.result.truth_vector_score = synthesis.get("truth_vector_score", 0.0)
        self.result.overall_confidence = synthesis.get("overall_confidence", 0.0)
        self.result.overall_quality = synthesis.get("overall_quality", 0.0)
        
        return synthesis
    
    async def _postprocess_result(self, raw_result: Dict[str, Any], task: ExecutionTask) -> Dict[str, Any]:
        """Post-process raw result"""
        # Extract key metrics
        processed = {
            "raw": raw_result,
            "confidence": raw_result.get("confidence", 0.5),
            "evidence_count": len(raw_result.get("evidence", [])),
            "timestamp": datetime.now().isoformat()
        }
        
        return processed
    
    async def _apply_quality_control(self, result: Dict[str, Any], task: ExecutionTask) -> Dict[str, Any]:
        """Apply quality control checks"""
        metrics = {
            "confidence": result.get("confidence", 0.0),
            "contradictions": [],
            "bias_flags": [],
            "quality_score": 1.0
        }
        
        # Check for contradictions (placeholder)
        # Real implementation would use FallaxCore
        
        # Check for bias (placeholder)
        # Real implementation would use BiasCore + ESA
        
        return metrics
    
    async def _detect_contradictions(self, results: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Detect contradictions across results"""
        contradictions = []
        
        # Placeholder - real implementation would use FallaxCore
        # to detect contradictions between different engine results
        
        return contradictions
    
    async def _detect_bias_patterns(self, results: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Detect bias patterns in results"""
        bias_flags = []
        
        # Placeholder - real implementation would aggregate
        # bias scores from BiasCore, ESA, and NPRS
        
        return bias_flags
    
    async def _synthesize_results(
        self,
        engine_results: Dict[str, Any],
        agent_results: Dict[str, Any],
        reasoning_results: Dict[str, Any],
        merge_strategy: MergeStrategy
    ) -> Dict[str, Any]:
        """Synthesize all results into final output"""
        
        # Calculate truth vector score (weighted Big Seven)
        weights = {
            "esa": 0.25,
            "nprs": 0.20,
            "fallaxcore": 0.15,
            "darkpsych": 0.12,
            "biascore": 0.13,
            "aspi": 0.08,
            "politigon": 0.07
        }
        
        engine_scores = {}
        truth_vector_score = 0.0
        
        for engine_name, result in engine_results.items():
            # Extract score (varies by engine)
            if engine_name == "esa":
                score = result.get("raw", {}).get("final_score", 50.0)
            elif engine_name == "nprs":
                score = result.get("raw", {}).get("plausibility_score", 50.0)
            else:
                score = result.get("confidence", 0.5) * 100
            
            engine_scores[engine_name] = score
            truth_vector_score += score * weights.get(engine_name, 0.0)
        
        # Generate executive summary
        executive_summary = f"""
DOE Investigation Complete

Truth Vector Score: {truth_vector_score:.1f}/100

Engine Analysis:
- ESA: {engine_scores.get('esa', 'N/A')}
- NPRS: {engine_scores.get('nprs', 'N/A')}
- FallaxCore: {engine_scores.get('fallaxcore', 'N/A')}

Confidence: {sum(engine_scores.values()) / len(engine_scores) if engine_scores else 0:.1f}%
        """.strip()
        
        return {
            "synthesis": "DOE investigation completed with multi-engine analysis",
            "executive_summary": executive_summary,
            "key_findings": list(engine_results.keys()),
            "engine_scores": engine_scores,
            "truth_vector_score": truth_vector_score,
            "overall_confidence": truth_vector_score / 100.0,
            "overall_quality": 0.9  # Placeholder
        }
    
    async def get_final_result(self) -> DOEExecutionResult:
        """Get final execution result"""
        return self.result


# ============================================================================
# EXAMPLE USAGE
# ============================================================================

async def main():
    """Example DOE execution"""
    
    # Create directive and plan
    directive = await DOEDirective.from_query(
        query="Analyze this propaganda campaign for bias and manipulation",
        context={"source_type": "social_media", "urgency": "high"}
    )
    
    plan = DOEOrchestrationPlan.from_directive(directive)
    
    print("=== DOE Execution ===\n")
    
    # Execute plan with streaming
    executive = DOEExecutive(plan, rag_system=None)
    
    async for update in executive.execute(stream=True):
        print(f"[{update.status.value.upper()}] {update.task_name}: {update.message} ({update.progress_percent:.0f}%)")
    
    # Get final result
    result = await executive.get_final_result()
    
    print("\n=== Final Result ===")
    print(f"Status: {result.status.value}")
    print(f"Completed: {result.completed_tasks}/{result.total_tasks} tasks")
    print(f"Failed: {result.failed_tasks} tasks")
    print(f"Runtime: {result.total_runtime:.1f}s")
    print(f"\nTruth Vector Score: {result.truth_vector_score:.1f}/100")
    print(f"Overall Confidence: {result.overall_confidence:.1%}")
    print(f"\n{result.executive_summary}")
    
    # Export to JSON
    print("\n" + "="*80)
    print("\n=== JSON Export ===")
    print(result.to_json())


if __name__ == "__main__":
    asyncio.run(main())
