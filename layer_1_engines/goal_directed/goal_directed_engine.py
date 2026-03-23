"""
Goal-Directed Intelligence Engine (GDI) v1.0
Layer 1 — M-184

BDI (Belief-Desire-Intention) architecture with:
  - Goal tree decomposition (AND/OR trees)
  - Subgoal scheduling with priority queue
  - Reactive → Goal-Directed behavior transition
  - Plan library with cost/utility scoring

Spec source: MODULE_REGISTRY.md M-184, Stack AD pipeline

Cross-hooks: M-185 meta_cognition, M-186 persistent_state, M-006 conflict_resolution
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from enum import Enum
from typing import Callable, Dict, List, Optional, Tuple


# ---------------------------------------------------------------------------
# Enumerations
# ---------------------------------------------------------------------------

class GoalStatus(str, Enum):
    PENDING    = "Pending"
    ACTIVE     = "Active"
    ACHIEVED   = "Achieved"
    FAILED     = "Failed"
    SUSPENDED  = "Suspended"
    DROPPED    = "Dropped"


class GoalType(str, Enum):
    ACHIEVEMENT  = "Achievement"   # achieve a state
    MAINTENANCE  = "Maintenance"   # keep a state
    AVOIDANCE    = "Avoidance"     # prevent a state
    QUERY        = "Query"         # gather information
    OPTIMIZE     = "Optimize"      # maximize/minimize a metric


class DecompositionOp(str, Enum):
    AND = "AND"   # all subgoals must be achieved
    OR  = "OR"    # any one subgoal suffices
    SEQ = "SEQ"   # subgoals must be achieved in sequence


# ---------------------------------------------------------------------------
# Core BDI structures
# ---------------------------------------------------------------------------

@dataclass
class Belief:
    """A proposition the agent believes, with a confidence level."""
    key: str
    value: object
    confidence: float = 1.0    # 0-1
    source: str = "internal"


class BeliefBase:
    """Agent's current belief state — key/value store with confidence."""

    def __init__(self) -> None:
        self._beliefs: Dict[str, Belief] = {}

    def assert_belief(self, key: str, value: object, confidence: float = 1.0, source: str = "internal") -> None:
        self._beliefs[key] = Belief(key, value, confidence, source)

    def retract(self, key: str) -> None:
        self._beliefs.pop(key, None)

    def query(self, key: str, default=None) -> Optional[Belief]:
        return self._beliefs.get(key)

    def confidence(self, key: str) -> float:
        b = self._beliefs.get(key)
        return b.confidence if b else 0.0

    def consistent(self) -> bool:
        """Check for contradiction: no key has both high and negated-key high confidence."""
        for k, b in self._beliefs.items():
            neg = f"NOT_{k}"
            if neg in self._beliefs and b.confidence > 0.5 and self._beliefs[neg].confidence > 0.5:
                return False
        return True

    def snapshot(self) -> Dict[str, object]:
        return {k: b.value for k, b in self._beliefs.items()}


@dataclass
class Goal:
    """A single goal node in the goal tree."""
    goal_id: str
    description: str
    goal_type: GoalType
    priority: float = 1.0           # higher = more urgent
    utility: float = 1.0            # expected value if achieved
    cost: float = 0.0               # estimated effort
    preconditions: List[str] = field(default_factory=list)   # belief keys that must be true
    postconditions: List[str] = field(default_factory=list)  # belief keys set upon achievement
    status: GoalStatus = GoalStatus.PENDING
    parent_id: Optional[str] = None
    children: List["Goal"] = field(default_factory=list)
    decomposition: DecompositionOp = DecompositionOp.AND

    @property
    def roi(self) -> float:
        """Return on investment: utility / (cost + 0.01)."""
        return self.utility / (self.cost + 0.01)

    def is_terminal(self) -> bool:
        return len(self.children) == 0

    def is_achievable(self, beliefs: BeliefBase) -> bool:
        return all(beliefs.confidence(p) >= 0.6 for p in self.preconditions)


class GoalTreeDecomposer:
    """
    Decomposes high-level goals into subgoal trees.
    Supports AND/OR/SEQ decomposition.
    """

    def decompose(
        self,
        root: Goal,
        subgoals: List[Goal],
        op: DecompositionOp = DecompositionOp.AND,
    ) -> Goal:
        root.children = subgoals
        root.decomposition = op
        for child in subgoals:
            child.parent_id = root.goal_id
        return root

    def leaves(self, root: Goal) -> List[Goal]:
        """Return all terminal (primitive) goals."""
        if root.is_terminal():
            return [root]
        result: List[Goal] = []
        for child in root.children:
            result.extend(self.leaves(child))
        return result

    def evaluate_status(self, root: Goal) -> GoalStatus:
        """Propagate child statuses up through AND/OR/SEQ logic."""
        if root.is_terminal():
            return root.status

        child_statuses = [self.evaluate_status(c) for c in root.children]

        if root.decomposition == DecompositionOp.AND:
            if all(s == GoalStatus.ACHIEVED for s in child_statuses):
                return GoalStatus.ACHIEVED
            if any(s == GoalStatus.FAILED for s in child_statuses):
                return GoalStatus.FAILED
            if any(s == GoalStatus.ACTIVE for s in child_statuses):
                return GoalStatus.ACTIVE
            return GoalStatus.PENDING

        elif root.decomposition == DecompositionOp.OR:
            if any(s == GoalStatus.ACHIEVED for s in child_statuses):
                return GoalStatus.ACHIEVED
            if all(s == GoalStatus.FAILED for s in child_statuses):
                return GoalStatus.FAILED
            return GoalStatus.PENDING

        else:  # SEQ
            for s in child_statuses:
                if s != GoalStatus.ACHIEVED:
                    return s
            return GoalStatus.ACHIEVED


# ---------------------------------------------------------------------------
# Desires and Intentions
# ---------------------------------------------------------------------------

class DesireSet:
    """
    Agent's desires — ordered set of goals sorted by priority × utility.
    """

    def __init__(self) -> None:
        self._goals: Dict[str, Goal] = {}

    def add(self, goal: Goal) -> None:
        self._goals[goal.goal_id] = goal

    def remove(self, goal_id: str) -> None:
        self._goals.pop(goal_id, None)

    def drop(self, goal_id: str) -> None:
        if goal_id in self._goals:
            self._goals[goal_id].status = GoalStatus.DROPPED

    def prioritized(self) -> List[Goal]:
        return sorted(
            [g for g in self._goals.values() if g.status == GoalStatus.PENDING],
            key=lambda g: g.priority * g.utility,
            reverse=True,
        )

    def all_goals(self) -> List[Goal]:
        return list(self._goals.values())


@dataclass
class Plan:
    """An executable plan for achieving a goal."""
    plan_id: str
    goal_id: str
    steps: List[str]              # ordered action strings
    preconditions: List[str]      # belief keys
    expected_cost: float = 1.0
    expected_utility: float = 1.0
    success_probability: float = 0.8


class IntentionStack:
    """
    Agent's committed intentions — stack of (goal, plan) pairs.
    Follows LIFO semantics for focus / interruption.
    """

    def __init__(self) -> None:
        self._stack: List[Tuple[Goal, Plan]] = []

    def push(self, goal: Goal, plan: Plan) -> None:
        goal.status = GoalStatus.ACTIVE
        self._stack.append((goal, plan))

    def pop(self) -> Optional[Tuple[Goal, Plan]]:
        return self._stack.pop() if self._stack else None

    def peek(self) -> Optional[Tuple[Goal, Plan]]:
        return self._stack[-1] if self._stack else None

    def drop_failed(self) -> None:
        self._stack = [(g, p) for g, p in self._stack if g.status != GoalStatus.FAILED]

    @property
    def depth(self) -> int:
        return len(self._stack)

    @property
    def current_goal(self) -> Optional[Goal]:
        return self._stack[-1][0] if self._stack else None


# ---------------------------------------------------------------------------
# Plan Library
# ---------------------------------------------------------------------------

class PlanLibrary:
    """
    Repository of plans indexed by goal_id.
    Selects best plan by ROI = utility × success_prob / cost.
    """

    def __init__(self) -> None:
        self._plans: Dict[str, List[Plan]] = {}

    def register(self, plan: Plan) -> None:
        self._plans.setdefault(plan.goal_id, []).append(plan)

    def best_plan(self, goal: Goal, beliefs: BeliefBase) -> Optional[Plan]:
        candidates = [
            p for p in self._plans.get(goal.goal_id, [])
            if all(beliefs.confidence(pre) >= 0.6 for pre in p.preconditions)
        ]
        if not candidates:
            return None
        return max(candidates, key=lambda p: p.expected_utility * p.success_probability / max(p.expected_cost, 0.01))

    def available_plans(self, goal_id: str) -> List[Plan]:
        return self._plans.get(goal_id, [])


# ---------------------------------------------------------------------------
# Reactive → Goal-Directed Transition
# ---------------------------------------------------------------------------

@dataclass
class ReactiveBehavior:
    """A stimulus-response rule: if condition(beliefs) → trigger action."""
    name: str
    condition: Callable[[BeliefBase], bool]
    action: str
    priority: float = 1.0


class ReactiveToGoalTransition:
    """
    Manages the transition from pure reactive behavior to goal-directed reasoning.
    When reactive triggers exceed threshold, promotes to a goal.
    """

    def __init__(self, promotion_threshold: int = 3) -> None:
        self._behaviors: List[ReactiveBehavior] = []
        self._trigger_counts: Dict[str, int] = {}
        self._threshold = promotion_threshold

    def register_behavior(self, behavior: ReactiveBehavior) -> None:
        self._behaviors.append(behavior)

    def evaluate(self, beliefs: BeliefBase) -> List[str]:
        """Return list of triggered action names."""
        triggered: List[str] = []
        for b in sorted(self._behaviors, key=lambda x: x.priority, reverse=True):
            if b.condition(beliefs):
                triggered.append(b.action)
                self._trigger_counts[b.name] = self._trigger_counts.get(b.name, 0) + 1
        return triggered

    def promotion_candidates(self) -> List[str]:
        """Return behaviors that have triggered ≥ threshold times — candidates for goal creation."""
        return [name for name, count in self._trigger_counts.items() if count >= self._threshold]

    def promote_to_goal(
        self, behavior_name: str, goal_id: str, description: str
    ) -> Goal:
        """Create a formal Goal from a repeatedly triggered reactive behavior."""
        self._trigger_counts[behavior_name] = 0
        return Goal(
            goal_id=goal_id,
            description=description,
            goal_type=GoalType.ACHIEVEMENT,
            priority=2.0,
            utility=3.0,
        )


# ---------------------------------------------------------------------------
# BDI Agent
# ---------------------------------------------------------------------------

@dataclass
class AgentCycleResult:
    """Output of one BDI deliberation cycle."""
    selected_goal: Optional[str]
    selected_plan: Optional[str]
    plan_steps: List[str]
    reactive_actions: List[str]
    intention_depth: int
    belief_consistent: bool
    notes: List[str]


class GoalDirectedAgent:
    """
    Full BDI agent with:
    - Belief revision
    - Goal selection (desire → intention)
    - Plan selection from library
    - Reactive fallback
    - Metacognitive trace output

    BDI deliberation cycle:
    1. Perceive → update beliefs
    2. Evaluate reactive behaviors
    3. Generate options (desires)
    4. Filter (achievability, priority)
    5. Select intention (highest ROI)
    6. Select plan
    7. Execute next step
    """

    def __init__(self, agent_id: str) -> None:
        self.agent_id      = agent_id
        self.beliefs       = BeliefBase()
        self.desires       = DesireSet()
        self.intentions    = IntentionStack()
        self.plan_library  = PlanLibrary()
        self.reactive      = ReactiveToGoalTransition()
        self.decomposer    = GoalTreeDecomposer()
        self._cycle_count  = 0

    def perceive(self, observations: Dict[str, object]) -> None:
        """Update beliefs from environment observations."""
        for k, v in observations.items():
            self.beliefs.assert_belief(k, v, confidence=0.95, source="perception")

    def deliberate(self) -> AgentCycleResult:
        """Run one full BDI cycle. Returns structured result."""
        self._cycle_count += 1
        notes: List[str] = []

        # 1. Reactive pass
        reactive_actions = self.reactive.evaluate(self.beliefs)

        # Promote repeated reactive triggers to goals
        for candidate in self.reactive.promotion_candidates():
            new_goal = self.reactive.promote_to_goal(
                candidate, f"goal_{candidate}_{self._cycle_count}",
                f"Address recurrent condition: {candidate}"
            )
            self.desires.add(new_goal)
            notes.append(f"Promoted reactive '{candidate}' to goal {new_goal.goal_id}")

        # 2. Drop failed intentions
        self.intentions.drop_failed()

        # 3. Select next goal if intention stack is empty
        if self.intentions.depth == 0:
            achievable = [
                g for g in self.desires.prioritized()
                if g.is_achievable(self.beliefs)
            ]
            if achievable:
                target = achievable[0]
                plan = self.plan_library.best_plan(target, self.beliefs)
                if plan:
                    self.intentions.push(target, plan)
                    notes.append(f"Committed to goal '{target.goal_id}' with plan '{plan.plan_id}'")
                else:
                    notes.append(f"No plan found for goal '{target.goal_id}'")
                    target.status = GoalStatus.FAILED

        # 4. Execute current intention
        current = self.intentions.peek()
        if current:
            goal, plan = current
            steps = plan.steps
            return AgentCycleResult(
                selected_goal=goal.goal_id,
                selected_plan=plan.plan_id,
                plan_steps=steps,
                reactive_actions=reactive_actions,
                intention_depth=self.intentions.depth,
                belief_consistent=self.beliefs.consistent(),
                notes=notes,
            )

        return AgentCycleResult(
            selected_goal=None,
            selected_plan=None,
            plan_steps=[],
            reactive_actions=reactive_actions,
            intention_depth=0,
            belief_consistent=self.beliefs.consistent(),
            notes=notes or ["No active goals"],
        )

    def mark_achieved(self, goal_id: str) -> None:
        for g in self.desires.all_goals():
            if g.goal_id == goal_id:
                g.status = GoalStatus.ACHIEVED
                for post in g.postconditions:
                    self.beliefs.assert_belief(post, True, confidence=1.0, source="effect")
        self.intentions.pop()

    def mark_failed(self, goal_id: str) -> None:
        for g in self.desires.all_goals():
            if g.goal_id == goal_id:
                g.status = GoalStatus.FAILED
        self.intentions.drop_failed()


# ---------------------------------------------------------------------------
# Factory
# ---------------------------------------------------------------------------

def create_bdi_agent(agent_id: str = "veritaxis_bdi") -> GoalDirectedAgent:
    return GoalDirectedAgent(agent_id)
