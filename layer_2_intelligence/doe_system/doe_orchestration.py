"""
DOE Orchestration Planner
==========================

Builds execution DAG (Directed Acyclic Graph) from DOE directive with:
- Task node creation (engines, agents, reasoners)
- Dependency resolution
- Parallelization optimization
- Merge strategy selection
- Runtime estimation

Integrates with:
- doe_directive.py (directive parsing)
- core/ethic_router.py (Big Seven coordination)
- multi_agent_coordinator.py (agent orchestration)
- reasoning_strategies.py (reasoning modes)

Usage:
    directive = await DOEDirective.from_query(query, context)
    plan = DOEOrchestrationPlan.from_directive(directive)
    plan.optimize_parallelization()
    plan.visualize_dag("execution_plan.png")
"""

import asyncio
import logging
import json
import uuid
from typing import Dict, List, Any, Optional, Set, Tuple, Callable
from dataclasses import dataclass, field, asdict
from datetime import datetime
from enum import Enum
from pathlib import Path
import sys

# NetworkX for DAG construction
try:
    import networkx as nx
    NETWORKX_AVAILABLE = True
except ImportError:
    NETWORKX_AVAILABLE = False
    logger.warning("NetworkX not available - DAG visualization disabled")

# Import DOE directive
from doe_directive import (
    DOEDirective, AnalyticalEngine, AgentRole, ReasoningStrategy,
    InvestigationType, PriorityLevel
)

logger = logging.getLogger(__name__)


# ============================================================================
# ENUMS & TYPES
# ============================================================================

class TaskType(Enum):
    """Execution task types"""
    ENGINE = "engine"                    # Analytical engine (ESA, NPRS, etc.)
    AGENT_TEAM = "agent_team"            # Multi-agent investigation
    REASONING = "reasoning"              # Reasoning strategy application
    RAG_RETRIEVAL = "rag_retrieval"      # RAG document retrieval
    MERGE = "merge"                      # Result merging
    VALIDATION = "validation"            # Contradiction/bias checking
    SYNTHESIS = "synthesis"              # Final synthesis
    # Extended module types (89-module toolchain)
    ANALYSIS_MODULE = "analysis_module"          # Analysis modules (anomaly, causal, etc.)
    KNOWLEDGE_MODULE = "knowledge_module"        # Knowledge graph modules
    RAG_MODULE = "rag_module"                    # RAG intelligence modules
    LLM_LOGIC_MODULE = "llm_logic_module"        # LLM logic/reasoning modules
    SAFETY_MODULE = "safety_module"              # Safety/compliance modules
    OPTIMIZATION_MODULE = "optimization_module"  # Optimization modules
    LEARNING_MODULE = "learning_module"          # Learning/meta-learning modules
    DATA_MODULE = "data_module"                  # Data processing modules
    SPECIALIZED_MODULE = "specialized_module"    # Specialized utility modules
    # Phase 2: Extended task types (15 new categories - 243 total modules)
    COMPUTER_VISION_MODULE = "computer_vision_module"
    CULTURAXIS_MODULE = "culturaxis_module"
    DATA_SCIENCE_MODULE = "data_science_module"
    DEEP_LEARNING_MODULE = "deep_learning_module"
    DEPLOYMENT_MODULE = "deployment_module"
    ETHICS_MODULE = "ethics_module"
    FORENSICS_MODULE = "forensics_module"
    GEOPOLITICS_MODULE = "geopolitics_module"
    NARRATIVE_MODULE = "narrative_module"
    NEURAL_MODULE = "neural_module"
    NLP_MODULE = "nlp_module"
    REINFORCEMENT_LEARNING_MODULE = "reinforcement_learning_module"
    CORE_MODULE = "core_module"
    TEMPORAL_MODULE = "temporal_module"
    VISUALIZATION_MODULE = "visualization_module"


class MergeStrategy(Enum):
    """Result merging strategies"""
    WEIGHTED_AVERAGE = "weighted_average"      # Weighted by confidence
    CONSENSUS = "consensus"                    # Agent consensus
    PRIORITY = "priority"                      # Priority-based selection
    UNION = "union"                            # Union of all findings
    INTERSECTION = "intersection"              # Only overlapping findings
    BEST_CONFIDENCE = "best_confidence"        # Highest confidence wins


# ============================================================================
# DATA MODELS
# ============================================================================

@dataclass
class ExecutionTask:
    """Single execution task in DAG"""
    task_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    task_type: TaskType = TaskType.ENGINE
    name: str = ""
    description: str = ""
    
    # Task specification
    engine: Optional[AnalyticalEngine] = None
    agents: List[AgentRole] = field(default_factory=list)
    reasoning_mode: Optional[ReasoningStrategy] = None
    
    # Dependencies
    depends_on: List[str] = field(default_factory=list)  # Task IDs
    provides_to: List[str] = field(default_factory=list)  # Task IDs
    
    # Execution parameters
    estimated_runtime: float = 10.0      # Seconds
    priority: int = 1                    # 1-10 (higher = more important)
    can_parallelize: bool = True
    
    # Merging
    merge_strategy: MergeStrategy = MergeStrategy.WEIGHTED_AVERAGE
    
    # Metadata
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dict"""
        return {
            "task_id": self.task_id,
            "task_type": self.task_type.value,
            "name": self.name,
            "description": self.description,
            "engine": self.engine.value if self.engine else None,
            "agents": [a.value for a in self.agents],
            "reasoning_mode": self.reasoning_mode.value if self.reasoning_mode else None,
            "depends_on": self.depends_on,
            "provides_to": self.provides_to,
            "estimated_runtime": self.estimated_runtime,
            "priority": self.priority,
            "can_parallelize": self.can_parallelize,
            "merge_strategy": self.merge_strategy.value,
            "metadata": self.metadata
        }


@dataclass
class ParallelGroup:
    """Group of tasks that can execute in parallel"""
    group_id: int
    tasks: List[ExecutionTask] = field(default_factory=list)
    estimated_runtime: float = 0.0       # Max runtime in group
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "group_id": self.group_id,
            "tasks": [t.to_dict() for t in self.tasks],
            "estimated_runtime": self.estimated_runtime
        }


@dataclass
class DOEOrchestrationPlan:
    """
    Complete orchestration plan with execution DAG
    
    Creates dependency graph of tasks with:
    - Topological ordering for execution
    - Parallel groups for optimization
    - Merge strategies for result combination
    - Runtime estimation
    """
    
    # Core identification
    plan_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    directive_id: str = ""
    created_at: datetime = field(default_factory=datetime.now)
    
    # Directive reference
    directive: Optional[DOEDirective] = None
    
    # Execution graph
    tasks: Dict[str, ExecutionTask] = field(default_factory=dict)  # task_id -> task
    execution_graph: Optional['nx.DiGraph'] = None
    topological_order: List[str] = field(default_factory=list)     # Ordered task IDs
    parallel_groups: List[ParallelGroup] = field(default_factory=list)
    
    # Runtime estimation
    estimated_total_runtime: float = 0.0
    estimated_parallel_runtime: float = 0.0
    parallelization_speedup: float = 1.0
    
    # Metadata
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    @classmethod
    def from_directive(cls, directive: DOEDirective) -> 'DOEOrchestrationPlan':
        """
        Build orchestration plan from DOE directive
        
        Creates execution DAG with:
        1. RAG retrieval (if enabled)
        2. Analytical engines (parallel)
        3. Multi-agent investigation (if enabled)
        4. Reasoning strategies (if specified)
        5. Validation tasks (contradiction/bias checking)
        6. Synthesis task (final merging)
        
        Args:
            directive: DOE directive with module selection
            
        Returns:
            Complete orchestration plan with DAG
        """
        plan = cls()
        plan.directive_id = directive.directive_id
        plan.directive = directive
        
        logger.info(f"Building orchestration plan for directive {directive.directive_id}")
        
        # Initialize graph
        if NETWORKX_AVAILABLE:
            plan.execution_graph = nx.DiGraph()
        
        # Build task nodes
        plan._build_tasks(directive)
        
        # Resolve dependencies
        plan._resolve_dependencies()
        
        # Topological sort
        plan._compute_topological_order()
        
        # Identify parallel groups
        plan._identify_parallel_groups()
        
        # Estimate runtime
        plan._estimate_runtime()
        
        logger.info(f"Orchestration plan created: {len(plan.tasks)} tasks, {len(plan.parallel_groups)} parallel groups")
        logger.info(f"Estimated runtime: {plan.estimated_parallel_runtime:.1f}s (speedup: {plan.parallelization_speedup:.2f}x)")
        
        return plan
    
    def _build_tasks(self, directive: DOEDirective):
        """Build task nodes from directive"""
        
        # Task 1: RAG retrieval (if enabled)
        if directive.enable_rag:
            rag_task = ExecutionTask(
                task_type=TaskType.RAG_RETRIEVAL,
                name="RAG Document Retrieval",
                description="Retrieve relevant documents from 1.8M chunk vectorstore",
                estimated_runtime=5.0,
                priority=10,  # High priority - needed by other tasks
                can_parallelize=False,  # Must run first
                metadata={"chunk_limit": 10}
            )
            self.tasks[rag_task.task_id] = rag_task
            if self.execution_graph:
                self.execution_graph.add_node(rag_task.task_id, task=rag_task)
        
        # Task 2: Analytical engines (parallel)
        engine_tasks = []
        for engine in directive.required_engines:
            task = ExecutionTask(
                task_type=TaskType.ENGINE,
                name=f"{engine.value.upper()} Analysis",
                description=self._get_engine_description(engine),
                engine=engine,
                estimated_runtime=self._estimate_engine_runtime(engine),
                priority=self._get_engine_priority(engine),
                can_parallelize=True,
                metadata={"engine": engine.value}
            )
            
            # Engines depend on RAG if enabled
            if directive.enable_rag:
                rag_task_id = list(self.tasks.keys())[0]  # RAG is first task
                task.depends_on.append(rag_task_id)
            
            self.tasks[task.task_id] = task
            engine_tasks.append(task.task_id)
            
            if self.execution_graph:
                self.execution_graph.add_node(task.task_id, task=task)
                if directive.enable_rag:
                    self.execution_graph.add_edge(rag_task_id, task.task_id)
        
        # Task 3: Multi-agent investigation (if enabled)
        agent_task_id = None
        if directive.enable_multi_agent and directive.agents:
            agent_task = ExecutionTask(
                task_type=TaskType.AGENT_TEAM,
                name="7-Agent Deep Investigation",
                description=f"Deploy {len(directive.agents)} specialized agents for collaborative analysis",
                agents=directive.agents,
                estimated_runtime=60.0,  # Multi-agent is slower but thorough
                priority=8,
                can_parallelize=True,  # Can run parallel with engines
                merge_strategy=MergeStrategy.CONSENSUS,
                metadata={"agent_count": len(directive.agents)}
            )
            
            # Agents depend on RAG if enabled
            if directive.enable_rag:
                rag_task_id = list(self.tasks.keys())[0]
                agent_task.depends_on.append(rag_task_id)
            
            self.tasks[agent_task.task_id] = agent_task
            agent_task_id = agent_task.task_id
            
            if self.execution_graph:
                self.execution_graph.add_node(agent_task.task_id, task=agent_task)
                if directive.enable_rag:
                    self.execution_graph.add_edge(rag_task_id, agent_task.task_id)
        
        # Task 4: Reasoning strategies (sequential or parallel)
        reasoning_tasks = []
        for reasoning_mode in directive.reasoning_modes:
            # Skip MULTI_AGENT reasoning if already using agent team
            if reasoning_mode == ReasoningStrategy.MULTI_AGENT and agent_task_id:
                continue
            
            task = ExecutionTask(
                task_type=TaskType.REASONING,
                name=f"{reasoning_mode.value.replace('_', ' ').title()} Reasoning",
                description=self._get_reasoning_description(reasoning_mode),
                reasoning_mode=reasoning_mode,
                estimated_runtime=self._estimate_reasoning_runtime(reasoning_mode),
                priority=7,
                can_parallelize=True,  # Most reasoning modes can parallelize
                metadata={"reasoning_mode": reasoning_mode.value}
            )
            
            # Reasoning depends on engines + RAG
            if engine_tasks:
                task.depends_on.extend(engine_tasks[:2])  # Depend on first 2 engines
            if directive.enable_rag:
                rag_task_id = list(self.tasks.keys())[0]
                if rag_task_id not in task.depends_on:
                    task.depends_on.append(rag_task_id)
            
            self.tasks[task.task_id] = task
            reasoning_tasks.append(task.task_id)
            
            if self.execution_graph:
                self.execution_graph.add_node(task.task_id, task=task)
                for dep_id in task.depends_on:
                    self.execution_graph.add_edge(dep_id, task.task_id)
        
        # EXTENDED: Analysis module tasks
        analysis_tasks = []
        for module in directive.analysis_modules:
            task = ExecutionTask(
                task_type=TaskType.ANALYSIS_MODULE,
                name=f"{module.value.replace('_', ' ').title()} Analysis",
                description=f"Execute {module.value} analysis module",
                estimated_runtime=15.0,
                priority=7,
                can_parallelize=True,
                metadata={"analysis_module": module.value}
            )
            if directive.enable_rag:
                task.depends_on.append(list(self.tasks.keys())[0])
            self.tasks[task.task_id] = task
            analysis_tasks.append(task.task_id)
            if self.execution_graph:
                self.execution_graph.add_node(task.task_id, task=task)
                for dep_id in task.depends_on:
                    self.execution_graph.add_edge(dep_id, task.task_id)
        
        # EXTENDED: Knowledge module tasks
        knowledge_tasks = []
        for module in directive.knowledge_modules:
            task = ExecutionTask(
                task_type=TaskType.KNOWLEDGE_MODULE,
                name=f"{module.value.replace('_', ' ').title()}",
                description=f"Execute {module.value} knowledge module",
                estimated_runtime=12.0,
                priority=8,
                can_parallelize=True,
                metadata={"knowledge_module": module.value}
            )
            if directive.enable_rag:
                task.depends_on.append(list(self.tasks.keys())[0])
            self.tasks[task.task_id] = task
            knowledge_tasks.append(task.task_id)
            if self.execution_graph:
                self.execution_graph.add_node(task.task_id, task=task)
                for dep_id in task.depends_on:
                    self.execution_graph.add_edge(dep_id, task.task_id)
        
        # EXTENDED: RAG module tasks
        rag_module_tasks = []
        for module in directive.rag_modules:
            task = ExecutionTask(
                task_type=TaskType.RAG_MODULE,
                name=f"{module.value.replace('_', ' ').title()}",
                description=f"Execute {module.value} RAG module",
                estimated_runtime=10.0,
                priority=8,
                can_parallelize=True,
                metadata={"rag_module": module.value}
            )
            if directive.enable_rag:
                task.depends_on.append(list(self.tasks.keys())[0])
            self.tasks[task.task_id] = task
            rag_module_tasks.append(task.task_id)
            if self.execution_graph:
                self.execution_graph.add_node(task.task_id, task=task)
                for dep_id in task.depends_on:
                    self.execution_graph.add_edge(dep_id, task.task_id)
        
        # EXTENDED: LLM logic module tasks
        llm_tasks = []
        for module in directive.llm_logic_modules:
            task = ExecutionTask(
                task_type=TaskType.LLM_LOGIC_MODULE,
                name=f"{module.value.replace('_', ' ').title()}",
                description=f"Execute {module.value} LLM logic module",
                estimated_runtime=20.0,
                priority=7,
                can_parallelize=True,
                metadata={"llm_logic_module": module.value}
            )
            if directive.enable_rag:
                task.depends_on.append(list(self.tasks.keys())[0])
            self.tasks[task.task_id] = task
            llm_tasks.append(task.task_id)
            if self.execution_graph:
                self.execution_graph.add_node(task.task_id, task=task)
                for dep_id in task.depends_on:
                    self.execution_graph.add_edge(dep_id, task.task_id)
        
        # EXTENDED: Safety module tasks
        safety_tasks = []
        for module in directive.safety_modules:
            task = ExecutionTask(
                task_type=TaskType.SAFETY_MODULE,
                name=f"{module.value.replace('_', ' ').title()}",
                description=f"Execute {module.value} safety module",
                estimated_runtime=8.0,
                priority=9,
                can_parallelize=True,
                metadata={"safety_module": module.value}
            )
            if directive.enable_rag:
                task.depends_on.append(list(self.tasks.keys())[0])
            self.tasks[task.task_id] = task
            safety_tasks.append(task.task_id)
            if self.execution_graph:
                self.execution_graph.add_node(task.task_id, task=task)
                for dep_id in task.depends_on:
                    self.execution_graph.add_edge(dep_id, task.task_id)
        
        # EXTENDED: Optimization module tasks
        optimization_tasks = []
        for module in directive.optimization_modules:
            task = ExecutionTask(
                task_type=TaskType.OPTIMIZATION_MODULE,
                name=f"{module.value.replace('_', ' ').title()}",
                description=f"Execute {module.value} optimization module",
                estimated_runtime=10.0,
                priority=6,
                can_parallelize=True,
                metadata={"optimization_module": module.value}
            )
            if directive.enable_rag:
                task.depends_on.append(list(self.tasks.keys())[0])
            self.tasks[task.task_id] = task
            optimization_tasks.append(task.task_id)
            if self.execution_graph:
                self.execution_graph.add_node(task.task_id, task=task)
                for dep_id in task.depends_on:
                    self.execution_graph.add_edge(dep_id, task.task_id)
        
        # EXTENDED: Learning module tasks
        learning_tasks = []
        for module in directive.learning_modules:
            task = ExecutionTask(
                task_type=TaskType.LEARNING_MODULE,
                name=f"{module.value.replace('_', ' ').title()}",
                description=f"Execute {module.value} learning module",
                estimated_runtime=15.0,
                priority=6,
                can_parallelize=True,
                metadata={"learning_module": module.value}
            )
            if directive.enable_rag:
                task.depends_on.append(list(self.tasks.keys())[0])
            self.tasks[task.task_id] = task
            learning_tasks.append(task.task_id)
            if self.execution_graph:
                self.execution_graph.add_node(task.task_id, task=task)
                for dep_id in task.depends_on:
                    self.execution_graph.add_edge(dep_id, task.task_id)
        
        # EXTENDED: Data module tasks
        data_tasks = []
        for module in directive.data_modules:
            task = ExecutionTask(
                task_type=TaskType.DATA_MODULE,
                name=f"{module.value.replace('_', ' ').title()}",
                description=f"Execute {module.value} data module",
                estimated_runtime=10.0,
                priority=7,
                can_parallelize=True,
                metadata={"data_module": module.value}
            )
            if directive.enable_rag:
                task.depends_on.append(list(self.tasks.keys())[0])
            self.tasks[task.task_id] = task
            data_tasks.append(task.task_id)
            if self.execution_graph:
                self.execution_graph.add_node(task.task_id, task=task)
                for dep_id in task.depends_on:
                    self.execution_graph.add_edge(dep_id, task.task_id)
        
        # EXTENDED: Specialized module tasks
        specialized_tasks = []
        for module in directive.specialized_modules:
            task = ExecutionTask(
                task_type=TaskType.SPECIALIZED_MODULE,
                name=f"{module.value.replace('_', ' ').title()}",
                description=f"Execute {module.value} specialized module",
                estimated_runtime=12.0,
                priority=6,
                can_parallelize=True,
                metadata={"specialized_module": module.value}
            )
            if directive.enable_rag:
                task.depends_on.append(list(self.tasks.keys())[0])
            self.tasks[task.task_id] = task
            specialized_tasks.append(task.task_id)
            if self.execution_graph:
                self.execution_graph.add_node(task.task_id, task=task)
                for dep_id in task.depends_on:
                    self.execution_graph.add_edge(dep_id, task.task_id)
        
        # PHASE 2: Computer Vision module tasks
        computer_vision_tasks = []
        for module in directive.computer_vision_modules:
            task = ExecutionTask(
                task_type=TaskType.COMPUTER_VISION_MODULE,
                name=f"{module.value.replace('_', ' ').title()}",
                description=f"Execute {module.value} computer vision",
                estimated_runtime=15.0, priority=7, can_parallelize=True,
                metadata={"computer_vision_module": module.value}
            )
            if directive.enable_rag: task.depends_on.append(list(self.tasks.keys())[0])
            self.tasks[task.task_id] = task
            computer_vision_tasks.append(task.task_id)
            if self.execution_graph:
                self.execution_graph.add_node(task.task_id, task=task)
                for dep_id in task.depends_on: self.execution_graph.add_edge(dep_id, task.task_id)
        
        # PHASE 2: Culturaxis module tasks
        culturaxis_tasks = []
        for module in directive.culturaxis_modules:
            task = ExecutionTask(
                task_type=TaskType.CULTURAXIS_MODULE,
                name=f"{module.value.replace('_', ' ').title()}",
                description=f"Execute CulturAxis v5.70 - 580 fallacy detection engine for cultural forensics and narrative analysis",
                estimated_runtime=20.0, priority=8, can_parallelize=True,
                metadata={"culturaxis_module": module.value}
            )
            if directive.enable_rag: task.depends_on.append(list(self.tasks.keys())[0])
            self.tasks[task.task_id] = task
            culturaxis_tasks.append(task.task_id)
            if self.execution_graph:
                self.execution_graph.add_node(task.task_id, task=task)
                for dep_id in task.depends_on: self.execution_graph.add_edge(dep_id, task.task_id)
        
        # PHASE 2: Data Science module tasks
        data_science_tasks = []
        for module in directive.data_science_modules:
            task = ExecutionTask(
                task_type=TaskType.DATA_SCIENCE_MODULE,
                name=f"{module.value.replace('_', ' ').title()}",
                description=f"Execute {module.value} data science",
                estimated_runtime=15.0, priority=7, can_parallelize=True,
                metadata={"data_science_module": module.value}
            )
            if directive.enable_rag: task.depends_on.append(list(self.tasks.keys())[0])
            self.tasks[task.task_id] = task
            data_science_tasks.append(task.task_id)
            if self.execution_graph:
                self.execution_graph.add_node(task.task_id, task=task)
                for dep_id in task.depends_on: self.execution_graph.add_edge(dep_id, task.task_id)
        
        # PHASE 2: Deep Learning module tasks
        deep_learning_tasks = []
        for module in directive.deep_learning_modules:
            task = ExecutionTask(
                task_type=TaskType.DEEP_LEARNING_MODULE,
                name=f"{module.value.replace('_', ' ').title()}",
                description=f"Execute {module.value} deep learning",
                estimated_runtime=15.0, priority=7, can_parallelize=True,
                metadata={"deep_learning_module": module.value}
            )
            if directive.enable_rag: task.depends_on.append(list(self.tasks.keys())[0])
            self.tasks[task.task_id] = task
            deep_learning_tasks.append(task.task_id)
            if self.execution_graph:
                self.execution_graph.add_node(task.task_id, task=task)
                for dep_id in task.depends_on: self.execution_graph.add_edge(dep_id, task.task_id)
        
        # PHASE 2: Deployment module tasks
        deployment_tasks = []
        for module in directive.deployment_modules:
            task = ExecutionTask(
                task_type=TaskType.DEPLOYMENT_MODULE,
                name=f"{module.value.replace('_', ' ').title()}",
                description=f"Execute {module.value} deployment",
                estimated_runtime=15.0, priority=7, can_parallelize=True,
                metadata={"deployment_module": module.value}
            )
            if directive.enable_rag: task.depends_on.append(list(self.tasks.keys())[0])
            self.tasks[task.task_id] = task
            deployment_tasks.append(task.task_id)
            if self.execution_graph:
                self.execution_graph.add_node(task.task_id, task=task)
                for dep_id in task.depends_on: self.execution_graph.add_edge(dep_id, task.task_id)
        
        # PHASE 2: Ethics module tasks
        ethics_tasks = []
        for module in directive.ethics_modules:
            task = ExecutionTask(
                task_type=TaskType.ETHICS_MODULE,
                name=f"{module.value.replace('_', ' ').title()}",
                description=f"Execute {module.value} ethics",
                estimated_runtime=15.0, priority=7, can_parallelize=True,
                metadata={"ethics_module": module.value}
            )
            if directive.enable_rag: task.depends_on.append(list(self.tasks.keys())[0])
            self.tasks[task.task_id] = task
            ethics_tasks.append(task.task_id)
            if self.execution_graph:
                self.execution_graph.add_node(task.task_id, task=task)
                for dep_id in task.depends_on: self.execution_graph.add_edge(dep_id, task.task_id)
        
        # PHASE 2: Forensics module tasks
        forensics_tasks = []
        for module in directive.forensics_modules:
            task = ExecutionTask(
                task_type=TaskType.FORENSICS_MODULE,
                name=f"{module.value.replace('_', ' ').title()}",
                description=f"Execute {module.value} forensics",
                estimated_runtime=15.0, priority=7, can_parallelize=True,
                metadata={"forensics_module": module.value}
            )
            if directive.enable_rag: task.depends_on.append(list(self.tasks.keys())[0])
            self.tasks[task.task_id] = task
            forensics_tasks.append(task.task_id)
            if self.execution_graph:
                self.execution_graph.add_node(task.task_id, task=task)
                for dep_id in task.depends_on: self.execution_graph.add_edge(dep_id, task.task_id)
        
        # PHASE 2: Geopolitics module tasks
        geopolitics_tasks = []
        for module in directive.geopolitics_modules:
            task = ExecutionTask(
                task_type=TaskType.GEOPOLITICS_MODULE,
                name=f"{module.value.replace('_', ' ').title()}",
                description=f"Execute {module.value} geopolitics",
                estimated_runtime=15.0, priority=7, can_parallelize=True,
                metadata={"geopolitics_module": module.value}
            )
            if directive.enable_rag: task.depends_on.append(list(self.tasks.keys())[0])
            self.tasks[task.task_id] = task
            geopolitics_tasks.append(task.task_id)
            if self.execution_graph:
                self.execution_graph.add_node(task.task_id, task=task)
                for dep_id in task.depends_on: self.execution_graph.add_edge(dep_id, task.task_id)
        
        # PHASE 2: Narrative module tasks
        narrative_tasks = []
        for module in directive.narrative_modules:
            task = ExecutionTask(
                task_type=TaskType.NARRATIVE_MODULE,
                name=f"{module.value.replace('_', ' ').title()}",
                description=f"Execute {module.value} narrative",
                estimated_runtime=15.0, priority=7, can_parallelize=True,
                metadata={"narrative_module": module.value}
            )
            if directive.enable_rag: task.depends_on.append(list(self.tasks.keys())[0])
            self.tasks[task.task_id] = task
            narrative_tasks.append(task.task_id)
            if self.execution_graph:
                self.execution_graph.add_node(task.task_id, task=task)
                for dep_id in task.depends_on: self.execution_graph.add_edge(dep_id, task.task_id)
        
        # PHASE 2: Neural module tasks
        neural_tasks = []
        for module in directive.neural_modules:
            task = ExecutionTask(
                task_type=TaskType.NEURAL_MODULE,
                name=f"{module.value.replace('_', ' ').title()}",
                description=f"Execute {module.value} neural",
                estimated_runtime=15.0, priority=7, can_parallelize=True,
                metadata={"neural_module": module.value}
            )
            if directive.enable_rag: task.depends_on.append(list(self.tasks.keys())[0])
            self.tasks[task.task_id] = task
            neural_tasks.append(task.task_id)
            if self.execution_graph:
                self.execution_graph.add_node(task.task_id, task=task)
                for dep_id in task.depends_on: self.execution_graph.add_edge(dep_id, task.task_id)
        
        # PHASE 2: NLP module tasks
        nlp_tasks = []
        for module in directive.nlp_modules:
            task = ExecutionTask(
                task_type=TaskType.NLP_MODULE,
                name=f"{module.value.replace('_', ' ').title()}",
                description=f"Execute {module.value} nlp",
                estimated_runtime=15.0, priority=7, can_parallelize=True,
                metadata={"nlp_module": module.value}
            )
            if directive.enable_rag: task.depends_on.append(list(self.tasks.keys())[0])
            self.tasks[task.task_id] = task
            nlp_tasks.append(task.task_id)
            if self.execution_graph:
                self.execution_graph.add_node(task.task_id, task=task)
                for dep_id in task.depends_on: self.execution_graph.add_edge(dep_id, task.task_id)
        
        # PHASE 2: Reinforcement Learning module tasks
        reinforcement_learning_tasks = []
        for module in directive.reinforcement_learning_modules:
            task = ExecutionTask(
                task_type=TaskType.REINFORCEMENT_LEARNING_MODULE,
                name=f"{module.value.replace('_', ' ').title()}",
                description=f"Execute {module.value} rl",
                estimated_runtime=15.0, priority=7, can_parallelize=True,
                metadata={"reinforcement_learning_module": module.value}
            )
            if directive.enable_rag: task.depends_on.append(list(self.tasks.keys())[0])
            self.tasks[task.task_id] = task
            reinforcement_learning_tasks.append(task.task_id)
            if self.execution_graph:
                self.execution_graph.add_node(task.task_id, task=task)
                for dep_id in task.depends_on: self.execution_graph.add_edge(dep_id, task.task_id)
        
        # PHASE 2: Core module tasks
        core_tasks = []
        for module in directive.core_modules:
            task = ExecutionTask(
                task_type=TaskType.CORE_MODULE,
                name=f"{module.value.replace('_', ' ').title()}",
                description=f"Execute {module.value} core",
                estimated_runtime=15.0, priority=7, can_parallelize=True,
                metadata={"core_module": module.value}
            )
            if directive.enable_rag: task.depends_on.append(list(self.tasks.keys())[0])
            self.tasks[task.task_id] = task
            core_tasks.append(task.task_id)
            if self.execution_graph:
                self.execution_graph.add_node(task.task_id, task=task)
                for dep_id in task.depends_on: self.execution_graph.add_edge(dep_id, task.task_id)
        
        # PHASE 2: Temporal module tasks
        temporal_tasks = []
        for module in directive.temporal_modules:
            task = ExecutionTask(
                task_type=TaskType.TEMPORAL_MODULE,
                name=f"{module.value.replace('_', ' ').title()}",
                description=f"Execute {module.value} temporal",
                estimated_runtime=15.0, priority=7, can_parallelize=True,
                metadata={"temporal_module": module.value}
            )
            if directive.enable_rag: task.depends_on.append(list(self.tasks.keys())[0])
            self.tasks[task.task_id] = task
            temporal_tasks.append(task.task_id)
            if self.execution_graph:
                self.execution_graph.add_node(task.task_id, task=task)
                for dep_id in task.depends_on: self.execution_graph.add_edge(dep_id, task.task_id)
        
        # PHASE 2: Visualization module tasks
        visualization_tasks = []
        for module in directive.visualization_modules:
            task = ExecutionTask(
                task_type=TaskType.VISUALIZATION_MODULE,
                name=f"{module.value.replace('_', ' ').title()}",
                description=f"Execute {module.value} visualization",
                estimated_runtime=15.0, priority=7, can_parallelize=True,
                metadata={"visualization_module": module.value}
            )
            if directive.enable_rag: task.depends_on.append(list(self.tasks.keys())[0])
            self.tasks[task.task_id] = task
            visualization_tasks.append(task.task_id)
            if self.execution_graph:
                self.execution_graph.add_node(task.task_id, task=task)
                for dep_id in task.depends_on: self.execution_graph.add_edge(dep_id, task.task_id)
        
        # Task 5: Validation (contradiction/bias checking)
        validation_task = ExecutionTask(
            task_type=TaskType.VALIDATION,
            name="Result Validation",
            description="Check for contradictions and bias in results",
            estimated_runtime=5.0,
            priority=6,
            can_parallelize=False,  # Must wait for all engines
            metadata={"validation_types": ["contradiction", "bias"]}
        )
        
        # Validation depends on all engines, agents, and extended modules
        validation_task.depends_on.extend(engine_tasks)
        if agent_task_id:
            validation_task.depends_on.append(agent_task_id)
        validation_task.depends_on.extend(reasoning_tasks)
        validation_task.depends_on.extend(analysis_tasks)
        validation_task.depends_on.extend(knowledge_tasks)
        validation_task.depends_on.extend(rag_module_tasks)
        validation_task.depends_on.extend(llm_tasks)
        validation_task.depends_on.extend(safety_tasks)
        validation_task.depends_on.extend(optimization_tasks)
        validation_task.depends_on.extend(learning_tasks)
        validation_task.depends_on.extend(data_tasks)
        validation_task.depends_on.extend(specialized_tasks)
        # Phase 2: Add dependencies for 14 new module categories
        validation_task.depends_on.extend(computer_vision_tasks)
        validation_task.depends_on.extend(data_science_tasks)
        validation_task.depends_on.extend(deep_learning_tasks)
        validation_task.depends_on.extend(deployment_tasks)
        validation_task.depends_on.extend(ethics_tasks)
        validation_task.depends_on.extend(forensics_tasks)
        validation_task.depends_on.extend(geopolitics_tasks)
        validation_task.depends_on.extend(narrative_tasks)
        validation_task.depends_on.extend(neural_tasks)
        validation_task.depends_on.extend(nlp_tasks)
        validation_task.depends_on.extend(reinforcement_learning_tasks)
        validation_task.depends_on.extend(core_tasks)
        validation_task.depends_on.extend(temporal_tasks)
        validation_task.depends_on.extend(visualization_tasks)
        
        self.tasks[validation_task.task_id] = validation_task
        
        if self.execution_graph:
            self.execution_graph.add_node(validation_task.task_id, task=validation_task)
            for dep_id in validation_task.depends_on:
                self.execution_graph.add_edge(dep_id, validation_task.task_id)
        
        # Task 6: Final synthesis
        synthesis_task = ExecutionTask(
            task_type=TaskType.SYNTHESIS,
            name="Executive Synthesis",
            description="Merge all results with contradiction penalties and bias correction",
            estimated_runtime=10.0,
            priority=1,  # Lowest priority - runs last
            can_parallelize=False,
            merge_strategy=MergeStrategy.WEIGHTED_AVERAGE,
            metadata={"synthesis_type": "executive"}
        )
        
        # Synthesis depends on validation
        synthesis_task.depends_on.append(validation_task.task_id)
        
        self.tasks[synthesis_task.task_id] = synthesis_task
        
        if self.execution_graph:
            self.execution_graph.add_node(synthesis_task.task_id, task=synthesis_task)
            self.execution_graph.add_edge(validation_task.task_id, synthesis_task.task_id)
    
    def _resolve_dependencies(self):
        """Resolve task dependencies and populate provides_to"""
        for task_id, task in self.tasks.items():
            for dep_id in task.depends_on:
                if dep_id in self.tasks:
                    self.tasks[dep_id].provides_to.append(task_id)
    
    def _compute_topological_order(self):
        """Compute topological ordering of tasks"""
        if self.execution_graph and NETWORKX_AVAILABLE:
            try:
                self.topological_order = list(nx.topological_sort(self.execution_graph))
                logger.info(f"Topological order computed: {len(self.topological_order)} tasks")
            except nx.NetworkXError as e:
                logger.error(f"Failed to compute topological order: {e}")
                # Fallback: manual ordering by priority
                self.topological_order = sorted(
                    self.tasks.keys(),
                    key=lambda tid: (-self.tasks[tid].priority, tid)
                )
        else:
            # Fallback: priority-based ordering
            self.topological_order = sorted(
                self.tasks.keys(),
                key=lambda tid: (-self.tasks[tid].priority, tid)
            )
    
    def _identify_parallel_groups(self):
        """Identify tasks that can execute in parallel"""
        if not self.topological_order:
            return
        
        # Group tasks by dependency level
        levels: Dict[int, List[str]] = {}
        task_levels: Dict[str, int] = {}
        
        for task_id in self.topological_order:
            task = self.tasks[task_id]
            
            # Compute level (max dependency level + 1)
            if not task.depends_on:
                level = 0
            else:
                dep_levels = [task_levels.get(dep_id, 0) for dep_id in task.depends_on]
                level = max(dep_levels) + 1
            
            task_levels[task_id] = level
            
            if level not in levels:
                levels[level] = []
            levels[level].append(task_id)
        
        # Create parallel groups
        for level_num, task_ids in sorted(levels.items()):
            # Filter to only tasks that can parallelize
            parallel_task_ids = [
                tid for tid in task_ids
                if self.tasks[tid].can_parallelize
            ]
            
            if parallel_task_ids:
                group = ParallelGroup(group_id=level_num)
                for tid in parallel_task_ids:
                    task = self.tasks[tid]
                    group.tasks.append(task)
                    group.estimated_runtime = max(group.estimated_runtime, task.estimated_runtime)
                
                self.parallel_groups.append(group)
            
            # Handle non-parallelizable tasks separately
            non_parallel_task_ids = [
                tid for tid in task_ids
                if not self.tasks[tid].can_parallelize
            ]
            
            for tid in non_parallel_task_ids:
                task = self.tasks[tid]
                group = ParallelGroup(group_id=level_num + 100)  # Offset to avoid conflicts
                group.tasks.append(task)
                group.estimated_runtime = task.estimated_runtime
                self.parallel_groups.append(group)
        
        logger.info(f"Identified {len(self.parallel_groups)} parallel groups")
    
    def _estimate_runtime(self):
        """Estimate total and parallel runtime"""
        # Sequential runtime: sum of all tasks
        self.estimated_total_runtime = sum(
            task.estimated_runtime for task in self.tasks.values()
        )
        
        # Parallel runtime: sum of max runtime per parallel group
        self.estimated_parallel_runtime = sum(
            group.estimated_runtime for group in self.parallel_groups
        )
        
        # Speedup factor
        if self.estimated_parallel_runtime > 0:
            self.parallelization_speedup = self.estimated_total_runtime / self.estimated_parallel_runtime
        else:
            self.parallelization_speedup = 1.0
    
    def optimize_parallelization(self):
        """Optimize parallel execution (placeholder for future enhancements)"""
        # Future optimizations:
        # - Resource-aware scheduling
        # - Dynamic load balancing
        # - Critical path analysis
        pass
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert plan to dict"""
        return {
            "plan_id": self.plan_id,
            "directive_id": self.directive_id,
            "created_at": self.created_at.isoformat(),
            "tasks": {tid: task.to_dict() for tid, task in self.tasks.items()},
            "topological_order": self.topological_order,
            "parallel_groups": [g.to_dict() for g in self.parallel_groups],
            "estimated_total_runtime": self.estimated_total_runtime,
            "estimated_parallel_runtime": self.estimated_parallel_runtime,
            "parallelization_speedup": self.parallelization_speedup,
            "metadata": self.metadata
        }
    
    def to_json(self, indent: int = 2) -> str:
        """Convert to JSON string"""
        return json.dumps(self.to_dict(), indent=indent)
    
    def visualize_dag(self, output_path: str = "execution_plan.png"):
        """Visualize execution DAG (requires matplotlib)"""
        if not NETWORKX_AVAILABLE or not self.execution_graph:
            logger.warning("DAG visualization requires NetworkX and execution graph")
            return
        
        try:
            import matplotlib.pyplot as plt
            
            plt.figure(figsize=(16, 10))
            pos = nx.spring_layout(self.execution_graph, k=2, iterations=50)
            
            # Color nodes by task type
            color_map = {
                TaskType.RAG_RETRIEVAL: "#3498db",
                TaskType.ENGINE: "#e74c3c",
                TaskType.AGENT_TEAM: "#2ecc71",
                TaskType.REASONING: "#f39c12",
                TaskType.VALIDATION: "#9b59b6",
                TaskType.SYNTHESIS: "#1abc9c"
            }
            
            node_colors = [
                color_map.get(self.tasks[node].task_type, "#95a5a6")
                for node in self.execution_graph.nodes()
            ]
            
            nx.draw(
                self.execution_graph,
                pos,
                node_color=node_colors,
                node_size=3000,
                font_size=8,
                font_weight="bold",
                arrows=True,
                arrowsize=20,
                edge_color="#34495e",
                linewidths=2,
                with_labels=False
            )
            
            # Add labels
            labels = {
                node: self.tasks[node].name[:20]
                for node in self.execution_graph.nodes()
            }
            nx.draw_networkx_labels(self.execution_graph, pos, labels, font_size=7)
            
            plt.title(f"DOE Orchestration Plan: {self.plan_id}", fontsize=14, fontweight="bold")
            plt.tight_layout()
            plt.savefig(output_path, dpi=300, bbox_inches="tight")
            logger.info(f"DAG visualization saved to {output_path}")
            
        except ImportError:
            logger.warning("DAG visualization requires matplotlib")
    
    # Helper methods
    
    @staticmethod
    def _get_engine_description(engine: AnalyticalEngine) -> str:
        """Get engine description"""
        descriptions = {
            AnalyticalEngine.ESA: "Ethics System Audit - Bias profile, cultural context",
            AnalyticalEngine.NPRS: "Narrative Plausibility Rating - FLX entropy, POSE, GSPI",
            AnalyticalEngine.POLITIGON: "Ideological Topology - Faction alignment, power dynamics",
            AnalyticalEngine.FALLAXCORE: "Logical Fallacy Detection - 24+ fallacy types",
            AnalyticalEngine.DARKPSYCH: "Dark Psychology Detection - Manipulation techniques",
            AnalyticalEngine.BIASCORE: "Unified Bias Detection - Framing, partisan lean",
            AnalyticalEngine.ASPI: "Source Prioritization - Credibility, bot detection"
        }
        return descriptions.get(engine, f"{engine.value} analysis")
    
    @staticmethod
    def _estimate_engine_runtime(engine: AnalyticalEngine) -> float:
        """Estimate engine runtime"""
        runtimes = {
            AnalyticalEngine.ESA: 15.0,
            AnalyticalEngine.NPRS: 20.0,
            AnalyticalEngine.POLITIGON: 12.0,
            AnalyticalEngine.FALLAXCORE: 10.0,
            AnalyticalEngine.DARKPSYCH: 8.0,
            AnalyticalEngine.BIASCORE: 7.0,
            AnalyticalEngine.ASPI: 10.0
        }
        return runtimes.get(engine, 10.0)
    
    @staticmethod
    def _get_engine_priority(engine: AnalyticalEngine) -> int:
        """Get engine priority (1-10, higher = more important)"""
        priorities = {
            AnalyticalEngine.ESA: 9,
            AnalyticalEngine.NPRS: 10,  # Highest priority
            AnalyticalEngine.POLITIGON: 7,
            AnalyticalEngine.FALLAXCORE: 8,
            AnalyticalEngine.DARKPSYCH: 6,
            AnalyticalEngine.BIASCORE: 8,
            AnalyticalEngine.ASPI: 7
        }
        return priorities.get(engine, 5)
    
    @staticmethod
    def _get_reasoning_description(mode: ReasoningStrategy) -> str:
        """Get reasoning mode description"""
        descriptions = {
            ReasoningStrategy.CHAIN_OF_THOUGHT: "Step-by-step logical reasoning",
            ReasoningStrategy.CAUSAL: "Cause-effect relationship analysis",
            ReasoningStrategy.TEMPORAL: "Timeline and chronological analysis",
            ReasoningStrategy.GAME_THEORY: "Strategic forecasting",
            ReasoningStrategy.FORENSIC: "Evidence-based reasoning",
            ReasoningStrategy.MULTI_AGENT: "7-agent collaborative investigation",
            ReasoningStrategy.NETWORK_FORENSICS: "Bot detection & propaganda analysis",
            ReasoningStrategy.TEMPORAL_GRAPH: "Narrative evolution tracking",
            ReasoningStrategy.OSINT_INTELLIGENCE: "Threat intelligence aggregation",
            ReasoningStrategy.VISUAL_INTELLIGENCE: "Visual/meme/deepfake forensics"
        }
        return descriptions.get(mode, f"{mode.value} reasoning")
    
    @staticmethod
    def _estimate_reasoning_runtime(mode: ReasoningStrategy) -> float:
        """Estimate reasoning mode runtime"""
        runtimes = {
            ReasoningStrategy.CHAIN_OF_THOUGHT: 5.0,
            ReasoningStrategy.CAUSAL: 8.0,
            ReasoningStrategy.TEMPORAL: 12.0,
            ReasoningStrategy.GAME_THEORY: 10.0,
            ReasoningStrategy.FORENSIC: 15.0,
            ReasoningStrategy.MULTI_AGENT: 60.0,
            ReasoningStrategy.NETWORK_FORENSICS: 20.0,
            ReasoningStrategy.TEMPORAL_GRAPH: 15.0,
            ReasoningStrategy.OSINT_INTELLIGENCE: 25.0,
            ReasoningStrategy.VISUAL_INTELLIGENCE: 30.0
        }
        return runtimes.get(mode, 10.0)


# ============================================================================
# EXAMPLE USAGE
# ============================================================================

async def main():
    """Example orchestration planning"""
    
    # Create directive
    directive = await DOEDirective.from_query(
        query="Analyze this propaganda campaign for bias and manipulation",
        context={"source_type": "social_media", "urgency": "high"}
    )
    
    print("=== DOE Directive ===")
    print(directive.get_summary())
    print("\n" + "="*80 + "\n")
    
    # Build orchestration plan
    plan = DOEOrchestrationPlan.from_directive(directive)
    
    print("=== Orchestration Plan ===")
    print(f"Plan ID: {plan.plan_id}")
    print(f"Total Tasks: {len(plan.tasks)}")
    print(f"Parallel Groups: {len(plan.parallel_groups)}")
    print(f"Estimated Sequential Runtime: {plan.estimated_total_runtime:.1f}s")
    print(f"Estimated Parallel Runtime: {plan.estimated_parallel_runtime:.1f}s")
    print(f"Parallelization Speedup: {plan.parallelization_speedup:.2f}x")
    print()
    
    # Show execution order
    print("=== Execution Order ===")
    for i, task_id in enumerate(plan.topological_order, 1):
        task = plan.tasks[task_id]
        deps = f" (depends on {len(task.depends_on)})" if task.depends_on else ""
        print(f"{i}. {task.name} [{task.task_type.value}]{deps}")
    print()
    
    # Show parallel groups
    print("=== Parallel Groups ===")
    for group in plan.parallel_groups:
        print(f"\nGroup {group.group_id} ({group.estimated_runtime:.1f}s):")
        for task in group.tasks:
            print(f"  - {task.name}")
    print()
    
    # Export to JSON
    print("=== JSON Export ===")
    print(plan.to_json())
    
    # Visualize DAG
    if NETWORKX_AVAILABLE:
        print("\n" + "="*80 + "\n")
        print("Generating DAG visualization...")
        plan.visualize_dag("doe_execution_plan.png")


if __name__ == "__main__":
    asyncio.run(main())
