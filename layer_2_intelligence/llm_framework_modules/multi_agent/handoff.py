"""
🔁 Agent-to-Agent Handoff Patterns

This module implements structured handoff workflows inspired by Taulli's playbook,
covering baton-passing between specialized agents. It complements existing
AutoGen and CrewAI patterns and can be layered atop the GroupChatOrchestrator.

Features:
- HandoffSession abstraction for multi-step collaborative flows
- Flexible routing rules (round robin, capability-based, escalation on failure)
- Rich handoff payload with context, artifacts, and critique data
- Hooks for validation, red-team checks, and human-in-the-loop approvals
- Metrics for continuity, turnaround time, and failure analysis
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Callable, Dict, List, Optional
from datetime import datetime

try:
    from core.base_module import BaseModule
except ImportError:
    class BaseModule:
        def __init__(self, config=None):
            self.config = config or {}


class HandoffStatus(Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    ESCALATED = "escalated"
    FAILED = "failed"


@dataclass
class HandoffPayload:
    task_id: str
    context: Dict[str, Any]
    artifacts: Dict[str, Any] = field(default_factory=dict)
    critique: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class HandoffRecord:
    from_agent: str
    to_agent: str
    payload: HandoffPayload
    status: HandoffStatus
    timestamp: datetime = field(default_factory=datetime.utcnow)
    message: Optional[str] = None


@dataclass
class AgentRoute:
    name: str
    capability_tags: List[str]
    handler: Callable[[HandoffPayload], HandoffPayload]
    validator: Optional[Callable[[HandoffPayload], bool]] = None


class RoutingStrategy(Enum):
    CAPABILITY = "capability"
    ROUND_ROBIN = "round_robin"
    CUSTOM = "custom"


class HandoffSession(BaseModule):
    def __init__(
        self,
        routes: List[AgentRoute],
        routing_strategy: RoutingStrategy = RoutingStrategy.CAPABILITY,
        escalation_route: Optional[AgentRoute] = None,
        on_error: Optional[Callable[[Exception, HandoffPayload], None]] = None,
        custom_router: Optional[
            Callable[[HandoffPayload, List[AgentRoute]], AgentRoute]
        ] = None,
        config: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(config)
        if not routes:
            raise ValueError("At least one route is required")
        self.routes = routes
        self.routing_strategy = routing_strategy
        self.escalation_route = escalation_route
        self.on_error = on_error
        self.custom_router = custom_router
        self.records: List[HandoffRecord] = []
        self._rr_index = 0

    def execute(self, payload: HandoffPayload) -> HandoffPayload:
        current_payload = payload
        visited_agents = []

        for _ in range(self.config.get("max_steps", 12)):
            route = self._select_route(current_payload)
            if not route:
                raise RuntimeError("No eligible route found for payload")

            visited_agents.append(route.name)
            record = HandoffRecord(
                from_agent=visited_agents[-2] if len(visited_agents) > 1 else "origin",
                to_agent=route.name,
                payload=current_payload,
                status=HandoffStatus.IN_PROGRESS,
            )
            self.records.append(record)

            try:
                updated_payload = route.handler(current_payload)
                if route.validator and not route.validator(updated_payload):
                    raise ValueError(f"Validation failed for {route.name}")

                record.status = HandoffStatus.COMPLETED
                record.message = "Step completed"
                current_payload = updated_payload

                if self._is_complete(current_payload):
                    break
            except Exception as exc:  # noqa: broad-except for orchestrator
                record.status = HandoffStatus.FAILED
                record.message = str(exc)
                if self.on_error:
                    self.on_error(exc, current_payload)
                if self.escalation_route:
                    current_payload = self._escalate(current_payload)
                    continue
                raise

        return current_payload

    def _select_route(self, payload: HandoffPayload) -> Optional[AgentRoute]:
        if self.routing_strategy == RoutingStrategy.CAPABILITY:
            required = payload.metadata.get("required_capability")
            for route in self.routes:
                if required in route.capability_tags:
                    return route
            return None

        if self.routing_strategy == RoutingStrategy.ROUND_ROBIN:
            route = self.routes[self._rr_index % len(self.routes)]
            self._rr_index += 1
            return route

        if self.routing_strategy == RoutingStrategy.CUSTOM and self.custom_router:
            return self.custom_router(payload, self.routes)

        return None

    def _is_complete(self, payload: HandoffPayload) -> bool:
        return payload.metadata.get("status") == "complete"

    def _escalate(self, payload: HandoffPayload) -> HandoffPayload:
        if not self.escalation_route:
            return payload
        record = HandoffRecord(
            from_agent=self.records[-1].to_agent if self.records else "origin",
            to_agent=self.escalation_route.name,
            payload=payload,
            status=HandoffStatus.ESCALATED,
        )
        self.records.append(record)
        return self.escalation_route.handler(payload)


def default_review_validator(payload: HandoffPayload) -> bool:
    return bool(payload.artifacts.get("review"))


def continuity_score(records: List[HandoffRecord]) -> float:
    if not records:
        return 0.0
    successes = sum(1 for rec in records if rec.status == HandoffStatus.COMPLETED)
    return round(successes / len(records), 2)


# Simple demonstration
if __name__ == "__main__":
    def planner(payload: HandoffPayload) -> HandoffPayload:
        payload.artifacts["plan"] = "Step 1: Research, Step 2: Implement"
        payload.metadata["required_capability"] = "implementation"
        return payload

    def developer(payload: HandoffPayload) -> HandoffPayload:
        payload.artifacts["code"] = "def solve(): pass"
        payload.metadata["required_capability"] = "review"
        return payload

    def reviewer(payload: HandoffPayload) -> HandoffPayload:
        payload.artifacts["review"] = "Looks good"
        payload.metadata["status"] = "complete"
        return payload

    session = HandoffSession(
        routes=[
            AgentRoute("planner", ["planning"], planner),
            AgentRoute("developer", ["implementation"], developer),
            AgentRoute("reviewer", ["review"], reviewer, validator=default_review_validator),
        ],
        routing_strategy=RoutingStrategy.CAPABILITY,
    )

    final_payload = session.execute(
        HandoffPayload(task_id="demo", context={"topic": "demo"}, metadata={"required_capability": "planning"})
    )
    print("Handoff completed", final_payload.metadata)
