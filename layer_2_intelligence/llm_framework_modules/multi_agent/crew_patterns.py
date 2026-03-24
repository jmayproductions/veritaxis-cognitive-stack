"""
👥 Crew-Based Agent Collaboration Patterns
Role-driven workflows inspired by CrewAI (Taulli 2025)

CrewAI emphasizes structured agent teams:
- Defined roles (researcher, writer, reviewer, etc.)
- Task delegation and coordination
- Sequential and hierarchical processes
- Shared memory and knowledge transfer

Key capabilities implemented here:
1. Role-based agent definitions with expertise tags
2. Crew memory for knowledge sharing across tasks
3. Sequential workflow (conveyor-belt task execution)
4. Hierarchical workflow (manager delegates to specialists, collects results)
5. Parallel task assignment with aggregation step
6. Task dependency management and status tracking
7. Lightweight evaluation loop (peer review + revisions)
8. Human-in-the-loop checkpoints for critical stages

Integration points:
- agent_orchestration.py (high-level orchestration)
- reflection_refinement/ (post-task reflection)
- conversation_memory/ (store crew conversations)
- advanced_memory.py (longer-term storage)

Reference: Taulli, T. "Building Generative AI Agents" (2025), CrewAI chapters (pp. 133-181)
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Callable, Tuple
from collections import defaultdict
import itertools
import textwrap

try:
    from core.base_module import BaseModule
except ImportError:
    class BaseModule:
        def __init__(self, config=None):
            self.config = config or {}


class CrewRole(Enum):
    """Crew roles as described in CrewAI patterns"""
    MANAGER = "manager"
    RESEARCHER = "researcher"
    ANALYST = "analyst"
    DESIGNER = "designer"
    WRITER = "writer"
    REVIEWER = "reviewer"
    ENGINEER = "engineer"
    QA = "qa"
    SCRIBE = "scribe"


class CrewProcessType(Enum):
    """Supported collaboration processes"""
    SEQUENTIAL = "sequential"  # Conveyor-belt flow
    HIERARCHICAL = "hierarchical"  # Manager -> specialists
    PARALLEL = "parallel"  # Parallel tasks aggregated later


@dataclass
class CrewAgent:
    """Definition of a crew agent"""
    name: str
    role: CrewRole
    system_message: str
    tools: List[str] = field(default_factory=list)
    expertise: List[str] = field(default_factory=list)
    llm_callable: Optional[Callable[[str], str]] = None  # Async or sync callable
    metadata: Dict[str, Any] = field(default_factory=dict)

    async def run(self, task: "CrewTask", memory: "CrewMemory") -> "CrewTaskResult":
        """Execute the task with optional LLM assistance"""
        prompt = self._build_prompt(task, memory)
        if self.llm_callable:
            if callable(getattr(self.llm_callable, "__await__", None)):
                output = await self.llm_callable(prompt)
            else:
                output = await _run_in_executor(self.llm_callable, prompt)
        else:
            output = self._simulate_response(task)
        return CrewTaskResult(
            task_id=task.task_id,
            agent_name=self.name,
            role=self.role,
            output=output,
            quality_score=self._estimate_quality(output),
            metadata={
                "timestamp": datetime.utcnow().isoformat(),
                "tools_used": self.tools,
                "expertise": self.expertise,
            },
        )

    def _build_prompt(self, task: "CrewTask", memory: "CrewMemory") -> str:
        """Construct prompt with role context and memory snapshots"""
        context_blocks = [
            f"Role: {self.role.value}",
            f"Agent: {self.name}",
            f"Task Objective: {task.objective}",
            "\n" + task.instructions,
        ]

        if task.dependencies:
            deps = memory.fetch(task.dependencies)
            if deps:
                summarized = "\n".join(
                    f"• {item.task_id}: {item.output[:200]}" for item in deps
                )
                context_blocks.append("Previous Outputs:\n" + summarized)

        if memory.shared_notes:
            context_blocks.append("Shared Notes:\n" + memory.shared_notes)

        return "\n\n".join(context_blocks)

    def _simulate_response(self, task: "CrewTask") -> str:
        """Simple deterministic fallback for tests"""
        template = textwrap.dedent(
            """
            Agent {name} ({role}) Completed Task:
            Objective: {objective}
            Key Points:
            {bullet_points}
            Next Steps: {next_step}
            """
        )
        bullets = "\n".join(
            f"- {point.strip()}" for point in task.instructions.split('.') if point.strip()
        )
        return template.format(
            name=self.name,
            role=self.role.value,
            objective=task.objective,
            bullet_points=bullets or "- (auto-generated result)",
            next_step="Review and iterate if needed.",
        )

    def _estimate_quality(self, output: str) -> float:
        """Rudimentary quality estimator"""
        length_score = min(len(output) / 500, 1.0)
        structure_score = 1.0 if "-" in output else 0.6
        return round((0.5 * length_score + 0.5 * structure_score), 2)


async def _run_in_executor(func: Callable, prompt: str) -> str:
    """Run blocking callable in thread executor (placeholder)"""
    return func(prompt)


@dataclass
class CrewTask:
    """Task assigned to crew agent"""
    task_id: str
    objective: str
    instructions: str
    assignee: CrewRole
    dependencies: List[str] = field(default_factory=list)
    reviewers: List[CrewRole] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class CrewTaskResult:
    """Result produced by crew agent"""
    task_id: str
    agent_name: str
    role: CrewRole
    output: str
    quality_score: float
    metadata: Dict[str, Any]


@dataclass
class ReviewFeedback:
    """Feedback from review cycles"""
    task_id: str
    reviewer: str
    comments: str
    severity: str  # info, minor, major
    accepted: bool


class CrewMemory:
    """Shared knowledge base for crew"""

    def __init__(self):
        self.completed_tasks: Dict[str, CrewTaskResult] = {}
        self.feedback_log: List[ReviewFeedback] = []
        self.shared_notes: str = ""

    def record(self, result: CrewTaskResult):
        self.completed_tasks[result.task_id] = result

    def fetch(self, task_ids: List[str]) -> List[CrewTaskResult]:
        return [self.completed_tasks[tid] for tid in task_ids if tid in self.completed_tasks]

    def add_feedback(self, feedback: ReviewFeedback):
        self.feedback_log.append(feedback)

    def append_notes(self, note: str):
        timestamp = datetime.utcnow().isoformat(timespec="seconds")
        self.shared_notes += f"\n[{timestamp}] {note}"


class CrewWorkflowEngine(BaseModule):
    """Main engine orchestrating crew workflows"""

    def __init__(
        self,
        agents: List[CrewAgent],
        process_type: CrewProcessType = CrewProcessType.SEQUENTIAL,
        config: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(config)
        self.agents: Dict[CrewRole, List[CrewAgent]] = defaultdict(list)
        for agent in agents:
            self.agents[agent.role].append(agent)
        self.process_type = process_type
        self.memory = CrewMemory()
        self.history: List[CrewTaskResult] = []
        self.human_callbacks: Dict[str, Callable[[CrewTaskResult], bool]] = {}

    def register_human_checkpoint(
        self,
        task_id: str,
        callback: Callable[[CrewTaskResult], bool],
    ):
        """Register human-in-the-loop approval callback"""
        self.human_callbacks[task_id] = callback

    async def execute(self, tasks: List[CrewTask]) -> List[CrewTaskResult]:
        if self.process_type == CrewProcessType.SEQUENTIAL:
            return await self._execute_sequential(tasks)
        if self.process_type == CrewProcessType.HIERARCHICAL:
            return await self._execute_hierarchical(tasks)
        if self.process_type == CrewProcessType.PARALLEL:
            return await self._execute_parallel(tasks)
        raise ValueError(f"Unsupported process type {self.process_type}")

    async def _execute_sequential(self, tasks: List[CrewTask]) -> List[CrewTaskResult]:
        results: List[CrewTaskResult] = []
        for task in tasks:
            result = await self._assign_and_run(task)
            results.append(result)
            await self._run_review_cycle(task, result)
        return results

    async def _execute_hierarchical(self, tasks: List[CrewTask]) -> List[CrewTaskResult]:
        managers = self.agents.get(CrewRole.MANAGER, [])
        if not managers:
            raise ValueError("Hierarchical workflow requires manager role")
        primary_manager = managers[0]
        self.memory.append_notes(f"Manager {primary_manager.name} coordinating crew")

        results: List[CrewTaskResult] = []
        for task in tasks:
            self.memory.append_notes(f"Delegating task {task.task_id} to {task.assignee.value}")
            result = await self._assign_and_run(task)
            results.append(result)
            await self._run_review_cycle(task, result)
            await self._manager_summarize(primary_manager, result)
        return results

    async def _execute_parallel(self, tasks: List[CrewTask]) -> List[CrewTaskResult]:
        # Simple simulation: run sequentially but mark metadata as parallel
        results: List[CrewTaskResult] = []
        for task in tasks:
            result = await self._assign_and_run(task)
            result.metadata["parallel_batch"] = task.metadata.get("batch_id")
            results.append(result)
        # Aggregation step
        aggregator = self.agents.get(CrewRole.MANAGER) or self.agents.get(CrewRole.ANALYST)
        if aggregator:
            await self._aggregate_parallel_results(aggregator[0], results)
        return results

    async def _assign_and_run(self, task: CrewTask) -> CrewTaskResult:
        candidates = self.agents.get(task.assignee)
        if not candidates:
            raise ValueError(f"No agents available for role {task.assignee}")
        agent = self._select_agent(candidates, task)
        result = await agent.run(task, self.memory)
        self.memory.record(result)
        self.history.append(result)
        await self._handle_human_checkpoint(task, result)
        return result

    async def _run_review_cycle(self, task: CrewTask, result: CrewTaskResult):
        if not task.reviewers:
            return
        for reviewer_role in task.reviewers:
            reviewer_agents = self.agents.get(reviewer_role, [])
            if not reviewer_agents:
                continue
            reviewer = reviewer_agents[0]
            feedback = await self._simulate_review(reviewer, result)
            self.memory.add_feedback(feedback)
            if not feedback.accepted:
                self.memory.append_notes(
                    f"Revision requested by {reviewer.name} on task {task.task_id}"
                )
                revised_task = CrewTask(
                    task_id=f"{task.task_id}_rev",
                    objective=f"Revision of {task.objective}",
                    instructions="Address feedback and improve output.",
                    assignee=task.assignee,
                    dependencies=[task.task_id],
                    reviewers=[],
                )
                revision = await self._assign_and_run(revised_task)
                self.memory.append_notes(
                    f"Revision complete for {task.task_id} with quality {revision.quality_score}"
                )

    async def _simulate_review(
        self,
        reviewer: CrewAgent,
        result: CrewTaskResult,
    ) -> ReviewFeedback:
        acceptance = result.quality_score >= 0.65
        severity = "info" if acceptance else "minor"
        comments = (
            f"{reviewer.name} reviewed {result.task_id}: "
            + ("Looks good overall." if acceptance else "Needs a quick revision.")
        )
        return ReviewFeedback(
            task_id=result.task_id,
            reviewer=reviewer.name,
            comments=comments,
            severity=severity,
            accepted=acceptance,
        )

    async def _handle_human_checkpoint(self, task: CrewTask, result: CrewTaskResult):
        callback = self.human_callbacks.get(task.task_id)
        if callback:
            approved = callback(result)
            result.metadata["human_approved"] = approved
            self.memory.append_notes(
                f"Human approval {'granted' if approved else 'denied'} for {task.task_id}"
            )

    async def _manager_summarize(self, manager: CrewAgent, result: CrewTaskResult):
        summary_task = CrewTask(
            task_id=f"summary_{result.task_id}",
            objective="Summarize team output",
            instructions="Create concise summary for stakeholders.",
            assignee=manager.role,
            dependencies=[result.task_id],
        )
        summary_result = await manager.run(summary_task, self.memory)
        self.memory.record(summary_result)

    async def _aggregate_parallel_results(
        self,
        aggregator: CrewAgent,
        results: List[CrewTaskResult],
    ):
        aggregate_task = CrewTask(
            task_id="aggregate_parallel",
            objective="Aggregate parallel outputs",
            instructions="Combine all batch outputs into unified deliverable.",
            assignee=aggregator.role,
            dependencies=[r.task_id for r in results],
        )
        aggregate_result = await aggregator.run(aggregate_task, self.memory)
        self.memory.record(aggregate_result)

    def _select_agent(self, candidates: List[CrewAgent], task: CrewTask) -> CrewAgent:
        # Simple round-robin selection based on task hash
        idx = hash(task.task_id) % len(candidates)
        return candidates[idx]


# Example usage & tests
if __name__ == "__main__":
    import asyncio

    async def demo_sequential_workflow():
        print("\n" + "=" * 80)
        print("CREWAI PATTERN TEST 1 - SEQUENTIAL WORKFLOW")
        print("=" * 80 + "\n")
        
        agents = [
            CrewAgent(
                name="Alice",
                role=CrewRole.RESEARCHER,
                system_message="You gather information and produce bullet summaries.",
                expertise=["market research", "analysis"],
            ),
            CrewAgent(
                name="Bob",
                role=CrewRole.WRITER,
                system_message="You transform research into compelling narratives.",
                expertise=["technical writing"],
            ),
            CrewAgent(
                name="Carol",
                role=CrewRole.REVIEWER,
                system_message="You ensure accuracy and coherence.",
                expertise=["editing"],
            ),
        ]
        
        workflow = CrewWorkflowEngine(
            agents=agents,
            process_type=CrewProcessType.SEQUENTIAL,
        )
        
        tasks = [
            CrewTask(
                task_id="research_phase",
                objective="Research latest LLM evaluation techniques",
                instructions="Gather key methods; highlight metrics and datasets.",
                assignee=CrewRole.RESEARCHER,
                reviewers=[CrewRole.REVIEWER],
            ),
            CrewTask(
                task_id="writing_phase",
                objective="Draft a summary report",
                instructions="Use research insights to craft a 3-paragraph report.",
                assignee=CrewRole.WRITER,
                dependencies=["research_phase"],
                reviewers=[CrewRole.REVIEWER],
            ),
        ]
        
        # Register human checkpoint for final deliverable
        workflow.register_human_checkpoint(
            "writing_phase",
            lambda result: result.quality_score >= 0.7,
        )
        
        results = await workflow.execute(tasks)
        
        for res in results:
            print(f"Task {res.task_id} completed by {res.agent_name} ({res.role.value})")
            print(f"Quality: {res.quality_score}")
            print(f"Output snippet:\n{textwrap.indent(res.output[:250], '    ')}\n")
        
        print("Crew memory shared notes:")
        print(textwrap.indent(workflow.memory.shared_notes.strip(), "    "))

    async def demo_hierarchical_workflow():
        print("\n" + "=" * 80)
        print("CREWAI PATTERN TEST 2 - HIERARCHICAL WORKFLOW")
        print("=" * 80 + "\n")
        
        agents = [
            CrewAgent(
                name="Dana",
                role=CrewRole.MANAGER,
                system_message="You coordinate specialists and summarize outputs.",
            ),
            CrewAgent(
                name="Eli",
                role=CrewRole.ENGINEER,
                system_message="You design technical architectures.",
            ),
            CrewAgent(
                name="Faye",
                role=CrewRole.DESIGNER,
                system_message="You create user experience specifications.",
            ),
            CrewAgent(
                name="Gina",
                role=CrewRole.QA,
                system_message="You evaluate for testability and risks.",
            ),
        ]
        
        workflow = CrewWorkflowEngine(
            agents=agents,
            process_type=CrewProcessType.HIERARCHICAL,
        )
        
        tasks = [
            CrewTask(
                task_id="architecture",
                objective="Design microservice architecture for recommendation system",
                instructions="Detail services, data flow, and scaling strategy.",
                assignee=CrewRole.ENGINEER,
                reviewers=[CrewRole.QA],
            ),
            CrewTask(
                task_id="ux_spec",
                objective="Draft UX requirements",
                instructions="Create user journeys and UI guidelines.",
                assignee=CrewRole.DESIGNER,
                dependencies=["architecture"],
                reviewers=[CrewRole.QA],
            ),
        ]
        
        results = await workflow.execute(tasks)
        
        for res in results:
            print(f"Task {res.task_id} -> {res.agent_name} ({res.role.value}) quality={res.quality_score}")
            print(textwrap.indent(res.output[:220], "    "))
            print()
        
        print("Feedback log:")
        for fb in workflow.memory.feedback_log:
            print(f"  - {fb.reviewer}: {fb.comments} (accepted={fb.accepted})")

    async def main():
        await demo_sequential_workflow()
        await demo_hierarchical_workflow()
        print("\n" + "=" * 80)
        print("✅ CrewAI pattern demonstrations complete!")
        print("=" * 80)

    asyncio.run(main())
