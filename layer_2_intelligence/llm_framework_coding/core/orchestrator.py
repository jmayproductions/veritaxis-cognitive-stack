"""Multi-agent orchestrator for complex cross-domain workflows."""

import asyncio
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Any, Dict, List, Optional

from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn

from .base_agent import (
    AgentDomain,
    AgentRegistry,
    BaseAgent,
    CodeGenerationRequest,
    GenerationResult,
    ValidationLevel,
)

console = Console()


class WorkflowStage(Enum):
    """Stages in a coding workflow."""

    PLANNING = "planning"
    GENERATION = "generation"
    VALIDATION = "validation"
    TESTING = "testing"
    OPTIMIZATION = "optimization"
    DEPLOYMENT = "deployment"


@dataclass
class WorkflowTask:
    """A task within a workflow."""

    stage: WorkflowStage
    domain: AgentDomain
    description: str
    dependencies: List[str] = field(default_factory=list)
    completed: bool = False
    result: Any = None
    error: Optional[str] = None


@dataclass
class Workflow:
    """Multi-stage, multi-agent workflow."""

    name: str
    description: str
    tasks: List[WorkflowTask]
    context: Dict[str, Any] = field(default_factory=dict)


class CodingOrchestrator:
    """
    Orchestrates multiple domain agents to complete complex workflows.

    Capabilities:
    - Route tasks to appropriate domain agents
    - Coordinate multi-agent workflows
    - Manage dependencies between tasks
    - Aggregate results across agents
    - Handle cross-domain integration
    """

    def __init__(self, registry: Optional[AgentRegistry] = None) -> None:
        """
        Initialize orchestrator.

        Args:
            registry: Agent registry (creates default if None)
        """
        self.registry = registry or AgentRegistry()
        self.active_agents: Dict[AgentDomain, BaseAgent] = {}
        self.workflows: Dict[str, Workflow] = {}

    async def initialize(self) -> None:
        """Initialize orchestrator and load agents."""
        console.print("[INFO] Initializing coding orchestrator...", style="cyan")

        # Auto-discover and register agents
        await self._discover_agents()

        console.print(
            f"[OK] Orchestrator ready with {len(self.registry.list_domains())} domains",
            style="green",
        )

    async def _discover_agents(self) -> None:
        """Discover and register available agents."""
        # TODO: Auto-discover agents from domains/ directory
        # For now, agents must be manually registered
        pass

    async def get_or_create_agent(
        self, domain: AgentDomain, config_path: Optional[Path] = None
    ) -> BaseAgent:
        """Get existing agent or create new one."""
        if domain not in self.active_agents:
            agent = self.registry.get_agent(domain, config_path)
            await agent.initialize()
            self.active_agents[domain] = agent

        return self.active_agents[domain]

    async def route_request(
        self, description: str, preferred_domain: Optional[AgentDomain] = None
    ) -> GenerationResult:
        """
        Route a generation request to the appropriate agent.

        Args:
            description: Natural language description
            preferred_domain: Optional domain hint

        Returns:
            Generation result
        """
        # Determine domain from description if not specified
        if preferred_domain is None:
            preferred_domain = self._infer_domain(description)

        console.print(f"[INFO] Routing to {preferred_domain.value} agent", style="cyan")

        agent = await self.get_or_create_agent(preferred_domain)

        request = CodeGenerationRequest(description=description)

        return await agent.generate_code(request)

    def _infer_domain(self, description: str) -> AgentDomain:
        """Infer domain from description keywords."""
        desc_lower = description.lower()

        # Keyword mapping
        domain_keywords = {
            AgentDomain.VST_AUDIO: ["vst", "plugin", "audio", "juce", "dsp", "synth", "effect"],
            AgentDomain.UNITY: ["unity", "c#", "monobehaviour", "gameobject"],
            AgentDomain.UNREAL: ["unreal", "ue4", "ue5", "blueprint", "actor"],
            AgentDomain.GODOT: ["godot", "gdscript", "node"],
            AgentDomain.WEB_FRONTEND: ["react", "vue", "angular", "frontend", "ui", "component"],
            AgentDomain.WEB_BACKEND: ["api", "server", "backend", "rest", "graphql", "database"],
            AgentDomain.SHADER: ["shader", "glsl", "hlsl", "fragment", "vertex"],
        }

        # Score each domain
        scores = {}
        for domain, keywords in domain_keywords.items():
            score = sum(1 for keyword in keywords if keyword in desc_lower)
            if score > 0:
                scores[domain] = score

        # Return highest scoring domain or default to general dev
        if scores:
            return max(scores, key=scores.get)

        return AgentDomain.GENERAL_DEV

    async def execute_workflow(self, workflow: Workflow) -> Dict[str, Any]:
        """
        Execute a multi-stage workflow.

        Args:
            workflow: Workflow definition

        Returns:
            Workflow results
        """
        console.print(f"\n[INFO] Executing workflow: {workflow.name}", style="bold cyan")
        console.print(f"Description: {workflow.description}", style="dim")
        console.print(f"Tasks: {len(workflow.tasks)}", style="dim")

        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console,
        ) as progress:
            task_tracker = progress.add_task("Starting workflow...", total=len(workflow.tasks))

            for task in workflow.tasks:
                # Check dependencies
                if not self._check_dependencies(task, workflow.tasks):
                    task.error = "Dependencies not met"
                    continue

                progress.update(
                    task_tracker,
                    description=f"[cyan]{task.stage.value}: {task.description}",
                )

                try:
                    # Execute task with appropriate agent
                    agent = await self.get_or_create_agent(task.domain)

                    if task.stage == WorkflowStage.GENERATION:
                        request = CodeGenerationRequest(description=task.description)
                        task.result = await agent.generate_code(request)
                    elif task.stage == WorkflowStage.VALIDATION:
                        # Validation logic
                        pass
                    # Add other stages as needed

                    task.completed = True

                except Exception as e:
                    task.error = str(e)
                    console.print(f"[ERROR] Task failed: {e}", style="red")

                progress.advance(task_tracker)

        # Aggregate results
        results = {
            "workflow": workflow.name,
            "tasks_completed": sum(1 for t in workflow.tasks if t.completed),
            "tasks_failed": sum(1 for t in workflow.tasks if t.error),
            "results": [
                {"stage": t.stage.value, "completed": t.completed, "result": t.result}
                for t in workflow.tasks
            ],
        }

        return results

    def _check_dependencies(
        self, task: WorkflowTask, all_tasks: List[WorkflowTask]
    ) -> bool:
        """Check if task dependencies are met."""
        if not task.dependencies:
            return True

        task_map = {t.description: t for t in all_tasks}

        for dep in task.dependencies:
            if dep not in task_map or not task_map[dep].completed:
                return False

        return True

    async def create_workflow_from_description(self, description: str) -> Workflow:
        """
        Create a workflow from natural language description.

        Uses LLM to break down complex request into tasks.

        Args:
            description: High-level project description

        Returns:
            Workflow definition
        """
        # TODO: Implement LLM-based workflow planning
        raise NotImplementedError("LLM workflow planning not yet implemented")

    async def close(self) -> None:
        """Clean up all active agents."""
        for agent in self.active_agents.values():
            await agent.close()

        self.active_agents.clear()
        console.print("[INFO] Orchestrator shutdown complete", style="yellow")
