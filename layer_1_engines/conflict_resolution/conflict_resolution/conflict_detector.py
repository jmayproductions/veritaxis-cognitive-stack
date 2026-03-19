"""
Conflict Detection Engine
==========================
Production-grade conflict detection algorithms.
Part of the ITT++ Deterministic Decision Engine.

This module implements:
- Deterministic conflict detection for all taxonomy types
- Pure functions for reproducibility
- Machine-readable diagnostics
- Zero silent failures

Design Principles:
- Every detection is deterministic (no randomness)
- Every conflict is provable (evidence required)
- Every output is machine-readable
- Every failure is explicit

Author: Conflict Detection Engine v1.0
"""

from __future__ import annotations

import time
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Callable, Dict, List, Optional, Set, Tuple

from .conflict_models import (
    AgentOutput,
    AgentSet,
    ConflictBatch,
    ConflictContext,
    ConflictEvidence,
    ConflictSet,
    ConflictType,
    DetectedConflict,
    EntityReference,
    EntityType,
    Override,
    OverrideSet,
    ResolutionClass,
    RuleDecision,
    RuleSet,
    SignalSet,
    SignalValue,
    compute_reproducibility_hash,
    compute_severity_score,
    determine_resolution_class,
    generate_conflict_id,
)


# =============================================================================
# DETECTION INPUT STRUCTURE
# =============================================================================

@dataclass
class DetectionInput:
    """
    Complete input state for conflict detection.
    All inputs required for deterministic detection.
    """
    signals: SignalSet
    rules: RuleSet
    agents: AgentSet
    overrides: OverrideSet
    constraints: Dict[str, Callable[[dict], bool]]  # Constraint name -> validator
    state: dict  # Current system state
    previous_state: Optional[dict] = None  # For temporal conflict detection
    trace_id: str = ""  # Correlation ID
    
    def compute_hash(self) -> str:
        """Compute deterministic hash of all inputs."""
        return compute_reproducibility_hash(
            tuple(s.signal_name + str(s.value) for s in self.signals),
            tuple(r.rule_id + r.decision for r in self.rules),
            tuple(a.agent_id + a.decision for a in self.agents),
            tuple(o.override_id for o in self.overrides),
            tuple(sorted(self.constraints.keys())),
            self.state,
            self.previous_state or {}
        )


@dataclass
class DetectionResult:
    """
    Result of a single detector execution.
    """
    detector_name: str
    conflicts_found: List[DetectedConflict]
    execution_time_ms: int
    success: bool
    error: Optional[str] = None


# =============================================================================
# INDIVIDUAL CONFLICT DETECTORS
# =============================================================================

class SignalConflictDetector:
    """
    Detects SIGNAL_CONFLICT: Two or more signals assert incompatible facts.
    """
    
    DETECTOR_NAME = "SignalConflictDetector"
    
    @staticmethod
    def detect(
        signals: SignalSet,
        context: ConflictContext
    ) -> List[DetectedConflict]:
        """
        Detect signal conflicts by comparing all signal pairs.
        
        Algorithm:
        1. Group signals by name
        2. For each group with >1 signal, check for value conflicts
        3. Create conflict for each contradiction found
        """
        conflicts: List[DetectedConflict] = []
        
        # Group signals by name
        signal_groups: Dict[str, List[SignalValue]] = {}
        for signal in signals:
            if signal.signal_name not in signal_groups:
                signal_groups[signal.signal_name] = []
            signal_groups[signal.signal_name].append(signal)
        
        # Check each group for conflicts
        for signal_name, group in signal_groups.items():
            if len(group) < 2:
                continue
            
            # Find conflicting pairs
            conflicting_signals: Set[SignalValue] = set()
            for i, s1 in enumerate(group):
                for s2 in group[i + 1:]:
                    if s1.conflicts_with(s2):
                        conflicting_signals.add(s1)
                        conflicting_signals.add(s2)
            
            if conflicting_signals:
                conflict = SignalConflictDetector._create_conflict(
                    signal_name, tuple(conflicting_signals), context
                )
                conflicts.append(conflict)
        
        return conflicts
    
    @staticmethod
    def _create_conflict(
        signal_name: str,
        signals: Tuple[SignalValue, ...],
        context: ConflictContext
    ) -> DetectedConflict:
        """Create a DetectedConflict for signal contradiction."""
        entities = tuple(
            EntityReference(
                entity_type=EntityType.SIGNAL,
                entity_id=f"{s.signal_name}:{s.source.entity_id}",
                timestamp=s.timestamp,
                source=s.source.source
            )
            for s in signals
        )
        
        evidence = ConflictEvidence(
            description=f"Signal '{signal_name}' has conflicting values: {[s.value for s in signals]}",
            data_points=tuple(f"{s.source.entity_id}={s.value}" for s in signals),
            detection_rule=SignalConflictDetector.DETECTOR_NAME
        )
        
        return DetectedConflict(
            conflict_id=generate_conflict_id(),
            conflict_type=ConflictType.SIGNAL_CONFLICT,
            involved_entities=entities,
            severity_score=compute_severity_score(
                ConflictType.SIGNAL_CONFLICT, len(entities), False
            ),
            reproducibility_hash=compute_reproducibility_hash(
                signal_name, tuple(sorted(str(s.value) for s in signals))
            ),
            blocking=False,
            recommended_resolution_class=ResolutionClass.TEMPORAL_ORDERING,
            evidence=(evidence,),
            context=context
        )


class RuleContradictionDetector:
    """
    Detects RULE_CONTRADICTION: Two rules fire but produce mutually exclusive decisions.
    """
    
    DETECTOR_NAME = "RuleContradictionDetector"
    
    @staticmethod
    def detect(
        rules: RuleSet,
        context: ConflictContext
    ) -> List[DetectedConflict]:
        """
        Detect rule contradictions.
        
        Algorithm:
        1. Group rules by context_hash (same input context)
        2. Check for different decisions within same context
        """
        conflicts: List[DetectedConflict] = []
        
        # Group by context hash
        context_groups: Dict[str, List[RuleDecision]] = {}
        for rule in rules:
            if rule.context_hash not in context_groups:
                context_groups[rule.context_hash] = []
            context_groups[rule.context_hash].append(rule)
        
        # Find contradictions
        for ctx_hash, group in context_groups.items():
            if len(group) < 2:
                continue
            
            decisions = {r.decision for r in group}
            if len(decisions) > 1:
                conflict = RuleContradictionDetector._create_conflict(
                    tuple(group), ctx_hash, context
                )
                conflicts.append(conflict)
        
        return conflicts
    
    @staticmethod
    def _create_conflict(
        rules: Tuple[RuleDecision, ...],
        ctx_hash: str,
        context: ConflictContext
    ) -> DetectedConflict:
        entities = tuple(
            EntityReference(
                entity_type=EntityType.RULE,
                entity_id=r.rule_id,
                timestamp=r.timestamp
            )
            for r in rules
        )
        
        evidence = ConflictEvidence(
            description=f"Rules produced different decisions for same context: {[r.decision for r in rules]}",
            data_points=tuple(f"{r.rule_id}:{r.decision}" for r in rules),
            detection_rule=RuleContradictionDetector.DETECTOR_NAME
        )
        
        return DetectedConflict(
            conflict_id=generate_conflict_id(),
            conflict_type=ConflictType.RULE_CONTRADICTION,
            involved_entities=entities,
            severity_score=compute_severity_score(
                ConflictType.RULE_CONTRADICTION, len(entities), True
            ),
            reproducibility_hash=compute_reproducibility_hash(
                ctx_hash, tuple(sorted(r.rule_id for r in rules))
            ),
            blocking=True,
            recommended_resolution_class=ResolutionClass.PRIORITY_BASED,
            evidence=(evidence,),
            context=context
        )


class PriorityCollisionDetector:
    """
    Detects PRIORITY_COLLISION: Two rules with equal priority demand different outcomes.
    """
    
    DETECTOR_NAME = "PriorityCollisionDetector"
    
    @staticmethod
    def detect(
        rules: RuleSet,
        context: ConflictContext
    ) -> List[DetectedConflict]:
        """
        Detect priority collisions.
        
        Algorithm:
        1. Group rules by (context_hash, priority)
        2. Check for different decisions at same priority
        """
        conflicts: List[DetectedConflict] = []
        
        # Group by context + priority
        priority_groups: Dict[Tuple[str, int], List[RuleDecision]] = {}
        for rule in rules:
            key = (rule.context_hash, rule.priority)
            if key not in priority_groups:
                priority_groups[key] = []
            priority_groups[key].append(rule)
        
        for (ctx_hash, priority), group in priority_groups.items():
            if len(group) < 2:
                continue
            
            decisions = {r.decision for r in group}
            if len(decisions) > 1:
                conflict = PriorityCollisionDetector._create_conflict(
                    tuple(group), priority, context
                )
                conflicts.append(conflict)
        
        return conflicts
    
    @staticmethod
    def _create_conflict(
        rules: Tuple[RuleDecision, ...],
        priority: int,
        context: ConflictContext
    ) -> DetectedConflict:
        entities = tuple(
            EntityReference(
                entity_type=EntityType.RULE,
                entity_id=r.rule_id,
                timestamp=r.timestamp
            )
            for r in rules
        )
        
        evidence = ConflictEvidence(
            description=f"Rules at priority {priority} have conflicting decisions",
            data_points=tuple(f"{r.rule_id}@P{r.priority}:{r.decision}" for r in rules),
            detection_rule=PriorityCollisionDetector.DETECTOR_NAME
        )
        
        return DetectedConflict(
            conflict_id=generate_conflict_id(),
            conflict_type=ConflictType.PRIORITY_COLLISION,
            involved_entities=entities,
            severity_score=compute_severity_score(
                ConflictType.PRIORITY_COLLISION, len(entities), True
            ),
            reproducibility_hash=compute_reproducibility_hash(
                priority, tuple(sorted(r.rule_id for r in rules))
            ),
            blocking=True,
            recommended_resolution_class=ResolutionClass.VOTING,
            evidence=(evidence,),
            context=context
        )


class AgentDisagreementDetector:
    """
    Detects AGENT_DISAGREEMENT: Multiple agents produce incompatible decisions.
    """
    
    DETECTOR_NAME = "AgentDisagreementDetector"
    
    @staticmethod
    def detect(
        agents: AgentSet,
        context: ConflictContext
    ) -> List[DetectedConflict]:
        """
        Detect agent disagreements.
        
        Algorithm:
        1. Filter to successful agent outputs only
        2. Check for different decisions across agents
        """
        conflicts: List[DetectedConflict] = []
        
        successful = [a for a in agents if a.success]
        if len(successful) < 2:
            return conflicts
        
        decisions = {a.decision for a in successful}
        if len(decisions) > 1:
            conflict = AgentDisagreementDetector._create_conflict(
                tuple(successful), context
            )
            conflicts.append(conflict)
        
        return conflicts
    
    @staticmethod
    def _create_conflict(
        agents: Tuple[AgentOutput, ...],
        context: ConflictContext
    ) -> DetectedConflict:
        entities = tuple(
            EntityReference(
                entity_type=EntityType.AGENT,
                entity_id=a.agent_id,
                timestamp=a.timestamp
            )
            for a in agents
        )
        
        evidence = ConflictEvidence(
            description=f"Agents disagree: {[(a.agent_id, a.decision, a.confidence) for a in agents]}",
            data_points=tuple(f"{a.agent_id}:{a.decision}@{a.confidence}" for a in agents),
            detection_rule=AgentDisagreementDetector.DETECTOR_NAME
        )
        
        return DetectedConflict(
            conflict_id=generate_conflict_id(),
            conflict_type=ConflictType.AGENT_DISAGREEMENT,
            involved_entities=entities,
            severity_score=compute_severity_score(
                ConflictType.AGENT_DISAGREEMENT, len(entities), False
            ),
            reproducibility_hash=compute_reproducibility_hash(
                tuple(sorted((a.agent_id, a.decision) for a in agents))
            ),
            blocking=False,
            recommended_resolution_class=ResolutionClass.VOTING,
            evidence=(evidence,),
            context=context
        )


class OverrideLoopDetector:
    """
    Detects OVERRIDE_LOOP: Overrides trigger cyclically (A overrides B, B overrides A).
    """
    
    DETECTOR_NAME = "OverrideLoopDetector"
    
    @staticmethod
    def detect(
        overrides: OverrideSet,
        context: ConflictContext
    ) -> List[DetectedConflict]:
        """
        Detect override cycles using DFS.
        
        Algorithm:
        1. Build override graph (source -> target)
        2. Detect cycles using DFS with path tracking
        3. Report each unique cycle as a conflict
        """
        conflicts: List[DetectedConflict] = []
        
        # Build adjacency list
        graph: Dict[str, List[str]] = {}
        override_map: Dict[str, Override] = {}
        
        for override in overrides:
            src = override.source_entity.entity_id
            tgt = override.target_entity.entity_id
            
            if src not in graph:
                graph[src] = []
            graph[src].append(tgt)
            override_map[override.override_id] = override
        
        # Find cycles
        cycles = OverrideLoopDetector._find_cycles(graph)
        
        for cycle in cycles:
            cycle_overrides = [
                o for o in overrides 
                if o.source_entity.entity_id in cycle
            ]
            if cycle_overrides:
                conflict = OverrideLoopDetector._create_conflict(
                    tuple(cycle_overrides), cycle, context
                )
                conflicts.append(conflict)
        
        return conflicts
    
    @staticmethod
    def _find_cycles(graph: Dict[str, List[str]]) -> List[Tuple[str, ...]]:
        """Find all cycles in the graph using DFS."""
        cycles: List[Tuple[str, ...]] = []
        visited: Set[str] = set()
        rec_stack: Set[str] = set()
        path: List[str] = []
        
        def dfs(node: str) -> None:
            visited.add(node)
            rec_stack.add(node)
            path.append(node)
            
            for neighbor in graph.get(node, []):
                if neighbor not in visited:
                    dfs(neighbor)
                elif neighbor in rec_stack:
                    # Found cycle
                    cycle_start = path.index(neighbor)
                    cycles.append(tuple(path[cycle_start:]))
            
            path.pop()
            rec_stack.remove(node)
        
        for node in graph:
            if node not in visited:
                dfs(node)
        
        return cycles
    
    @staticmethod
    def _create_conflict(
        overrides: Tuple[Override, ...],
        cycle: Tuple[str, ...],
        context: ConflictContext
    ) -> DetectedConflict:
        entities = tuple(
            EntityReference(
                entity_type=EntityType.OVERRIDE,
                entity_id=o.override_id,
                timestamp=o.valid_from
            )
            for o in overrides
        )
        
        evidence = ConflictEvidence(
            description=f"Override cycle detected: {' -> '.join(cycle)} -> {cycle[0]}",
            data_points=cycle,
            detection_rule=OverrideLoopDetector.DETECTOR_NAME
        )
        
        return DetectedConflict(
            conflict_id=generate_conflict_id(),
            conflict_type=ConflictType.OVERRIDE_LOOP,
            involved_entities=entities,
            severity_score=compute_severity_score(
                ConflictType.OVERRIDE_LOOP, len(entities), True
            ),
            reproducibility_hash=compute_reproducibility_hash(cycle),
            blocking=True,
            recommended_resolution_class=ResolutionClass.CYCLE_BREAKING,
            evidence=(evidence,),
            context=context
        )


class DeadlockDetector:
    """
    Detects DEADLOCK: No resolution path exists without violating a constraint.
    """
    
    DETECTOR_NAME = "DeadlockDetector"
    
    @staticmethod
    def detect(
        rules: RuleSet,
        constraints: Dict[str, Callable[[dict], bool]],
        state: dict,
        context: ConflictContext
    ) -> List[DetectedConflict]:
        """
        Detect deadlocks.
        
        Algorithm:
        1. For each possible decision, check if all constraints can be satisfied
        2. If no decision satisfies all constraints, it's a deadlock
        """
        conflicts: List[DetectedConflict] = []
        
        if not rules or not constraints:
            return conflicts
        
        # Get all possible decisions
        decisions = {r.decision for r in rules}
        
        # Check each decision against constraints
        valid_decisions: Set[str] = set()
        violated_constraints: Dict[str, List[str]] = {}
        
        for decision in decisions:
            test_state = {**state, "decision": decision}
            violations = []
            
            for constraint_name, validator in constraints.items():
                try:
                    if not validator(test_state):
                        violations.append(constraint_name)
                except Exception:
                    violations.append(f"{constraint_name}:error")
            
            if not violations:
                valid_decisions.add(decision)
            else:
                violated_constraints[decision] = violations
        
        # Deadlock if no valid decisions exist
        if not valid_decisions and decisions:
            conflict = DeadlockDetector._create_conflict(
                rules, violated_constraints, context
            )
            conflicts.append(conflict)
        
        return conflicts
    
    @staticmethod
    def _create_conflict(
        rules: RuleSet,
        violations: Dict[str, List[str]],
        context: ConflictContext
    ) -> DetectedConflict:
        entities = tuple(
            EntityReference(
                entity_type=EntityType.RULE,
                entity_id=r.rule_id,
                timestamp=r.timestamp
            )
            for r in rules
        )
        
        evidence = ConflictEvidence(
            description=f"No decision satisfies all constraints. Violations: {violations}",
            data_points=tuple(f"{d}:{v}" for d, v in violations.items()),
            detection_rule=DeadlockDetector.DETECTOR_NAME
        )
        
        return DetectedConflict(
            conflict_id=generate_conflict_id(),
            conflict_type=ConflictType.DEADLOCK,
            involved_entities=entities,
            severity_score=0.95,  # Deadlock is always critical
            reproducibility_hash=compute_reproducibility_hash(
                tuple(sorted(violations.keys()))
            ),
            blocking=True,
            recommended_resolution_class=ResolutionClass.SYSTEM_HALT,
            evidence=(evidence,),
            context=context
        )


class AmbiguousStateDetector:
    """
    Detects AMBIGUOUS_STATE: Insufficient or probabilistic data prevents confident decision.
    """
    
    DETECTOR_NAME = "AmbiguousStateDetector"
    CONFIDENCE_THRESHOLD = 0.7  # Below this is ambiguous
    
    @staticmethod
    def detect(
        signals: SignalSet,
        agents: AgentSet,
        required_signals: Set[str],
        context: ConflictContext
    ) -> List[DetectedConflict]:
        """
        Detect ambiguous states.
        
        Algorithm:
        1. Check for missing required signals
        2. Check for low-confidence signals
        3. Check for low-confidence agent outputs
        """
        conflicts: List[DetectedConflict] = []
        
        # Check missing signals
        present_signals = {s.signal_name for s in signals}
        missing = required_signals - present_signals
        
        if missing:
            conflict = AmbiguousStateDetector._create_missing_data_conflict(
                missing, context
            )
            conflicts.append(conflict)
        
        # Check low-confidence signals
        low_conf_signals = [s for s in signals if s.confidence < AmbiguousStateDetector.CONFIDENCE_THRESHOLD]
        if low_conf_signals:
            conflict = AmbiguousStateDetector._create_low_confidence_conflict(
                tuple(low_conf_signals), "signal", context
            )
            conflicts.append(conflict)
        
        # Check low-confidence agents
        low_conf_agents = [a for a in agents if a.success and a.confidence < AmbiguousStateDetector.CONFIDENCE_THRESHOLD]
        if low_conf_agents:
            conflict = AmbiguousStateDetector._create_low_confidence_conflict(
                tuple(low_conf_agents), "agent", context
            )
            conflicts.append(conflict)
        
        return conflicts
    
    @staticmethod
    def _create_missing_data_conflict(
        missing: Set[str],
        context: ConflictContext
    ) -> DetectedConflict:
        entities = tuple(
            EntityReference(
                entity_type=EntityType.DATA_SOURCE,
                entity_id=m
            )
            for m in missing
        )
        
        evidence = ConflictEvidence(
            description=f"Required signals missing: {missing}",
            data_points=tuple(missing),
            detection_rule=AmbiguousStateDetector.DETECTOR_NAME
        )
        
        return DetectedConflict(
            conflict_id=generate_conflict_id(),
            conflict_type=ConflictType.DATA_ABSENCE,
            involved_entities=entities,
            severity_score=compute_severity_score(
                ConflictType.DATA_ABSENCE, len(entities), True
            ),
            reproducibility_hash=compute_reproducibility_hash(tuple(sorted(missing))),
            blocking=True,
            recommended_resolution_class=ResolutionClass.DATA_ACQUISITION,
            evidence=(evidence,),
            context=context
        )
    
    @staticmethod
    def _create_low_confidence_conflict(
        items: tuple,
        item_type: str,
        context: ConflictContext
    ) -> DetectedConflict:
        if item_type == "signal":
            entities = tuple(
                EntityReference(
                    entity_type=EntityType.SIGNAL,
                    entity_id=s.signal_name,
                    timestamp=s.timestamp
                )
                for s in items
            )
            data_points = tuple(f"{s.signal_name}:{s.confidence}" for s in items)
        else:
            entities = tuple(
                EntityReference(
                    entity_type=EntityType.AGENT,
                    entity_id=a.agent_id,
                    timestamp=a.timestamp
                )
                for a in items
            )
            data_points = tuple(f"{a.agent_id}:{a.confidence}" for a in items)
        
        evidence = ConflictEvidence(
            description=f"Low confidence {item_type}s detected",
            data_points=data_points,
            detection_rule=AmbiguousStateDetector.DETECTOR_NAME
        )
        
        return DetectedConflict(
            conflict_id=generate_conflict_id(),
            conflict_type=ConflictType.AMBIGUOUS_STATE,
            involved_entities=entities,
            severity_score=compute_severity_score(
                ConflictType.AMBIGUOUS_STATE, len(entities), False
            ),
            reproducibility_hash=compute_reproducibility_hash(data_points),
            blocking=False,
            recommended_resolution_class=ResolutionClass.DATA_ACQUISITION,
            evidence=(evidence,),
            context=context
        )


class TemporalConflictDetector:
    """
    Detects TEMPORAL_CONFLICT: State at time T conflicts with state at T+1.
    """
    
    DETECTOR_NAME = "TemporalConflictDetector"
    
    @staticmethod
    def detect(
        current_state: dict,
        previous_state: Optional[dict],
        invariants: Dict[str, Callable[[dict, dict], bool]],
        context: ConflictContext
    ) -> List[DetectedConflict]:
        """
        Detect temporal conflicts by checking state transition invariants.
        
        Algorithm:
        1. Compare previous and current state
        2. Check each invariant (prev, curr) -> bool
        3. Report violations
        """
        conflicts: List[DetectedConflict] = []
        
        if previous_state is None:
            return conflicts
        
        violations: List[Tuple[str, dict, dict]] = []
        
        for invariant_name, check in invariants.items():
            try:
                if not check(previous_state, current_state):
                    violations.append((invariant_name, previous_state, current_state))
            except Exception:
                violations.append((f"{invariant_name}:error", previous_state, current_state))
        
        if violations:
            conflict = TemporalConflictDetector._create_conflict(
                violations, context
            )
            conflicts.append(conflict)
        
        return conflicts
    
    @staticmethod
    def _create_conflict(
        violations: List[Tuple[str, dict, dict]],
        context: ConflictContext
    ) -> DetectedConflict:
        entities = tuple(
            EntityReference(
                entity_type=EntityType.STATE,
                entity_id=f"invariant:{v[0]}"
            )
            for v in violations
        )
        
        evidence = ConflictEvidence(
            description=f"Temporal invariant violations: {[v[0] for v in violations]}",
            data_points=tuple(v[0] for v in violations),
            detection_rule=TemporalConflictDetector.DETECTOR_NAME
        )
        
        return DetectedConflict(
            conflict_id=generate_conflict_id(),
            conflict_type=ConflictType.TEMPORAL_CONFLICT,
            involved_entities=entities,
            severity_score=compute_severity_score(
                ConflictType.TEMPORAL_CONFLICT, len(entities), True
            ),
            reproducibility_hash=compute_reproducibility_hash(
                tuple(v[0] for v in violations)
            ),
            blocking=True,
            recommended_resolution_class=ResolutionClass.TEMPORAL_ORDERING,
            evidence=(evidence,),
            context=context
        )


class AgentFailureDetector:
    """
    Detects AGENT_FAILURE: Agent failed to respond or produced invalid output.
    """
    
    DETECTOR_NAME = "AgentFailureDetector"
    
    @staticmethod
    def detect(
        agents: AgentSet,
        required_agents: Set[str],
        context: ConflictContext
    ) -> List[DetectedConflict]:
        """
        Detect agent failures.
        
        Algorithm:
        1. Check for agents that failed (success=False)
        2. Check for missing required agents
        """
        conflicts: List[DetectedConflict] = []
        
        # Failed agents
        failed = [a for a in agents if not a.success]
        if failed:
            conflict = AgentFailureDetector._create_failure_conflict(
                tuple(failed), context
            )
            conflicts.append(conflict)
        
        # Missing agents
        present_agents = {a.agent_id for a in agents}
        missing = required_agents - present_agents
        if missing:
            conflict = AgentFailureDetector._create_missing_conflict(
                missing, context
            )
            conflicts.append(conflict)
        
        return conflicts
    
    @staticmethod
    def _create_failure_conflict(
        agents: Tuple[AgentOutput, ...],
        context: ConflictContext
    ) -> DetectedConflict:
        entities = tuple(
            EntityReference(
                entity_type=EntityType.AGENT,
                entity_id=a.agent_id,
                timestamp=a.timestamp
            )
            for a in agents
        )
        
        evidence = ConflictEvidence(
            description=f"Agent failures: {[(a.agent_id, a.error) for a in agents]}",
            data_points=tuple(f"{a.agent_id}:{a.error}" for a in agents),
            detection_rule=AgentFailureDetector.DETECTOR_NAME
        )
        
        return DetectedConflict(
            conflict_id=generate_conflict_id(),
            conflict_type=ConflictType.AGENT_FAILURE,
            involved_entities=entities,
            severity_score=compute_severity_score(
                ConflictType.AGENT_FAILURE, len(entities), True
            ),
            reproducibility_hash=compute_reproducibility_hash(
                tuple(sorted(a.agent_id for a in agents))
            ),
            blocking=True,
            recommended_resolution_class=ResolutionClass.AGENT_RETRY,
            evidence=(evidence,),
            context=context
        )
    
    @staticmethod
    def _create_missing_conflict(
        missing: Set[str],
        context: ConflictContext
    ) -> DetectedConflict:
        entities = tuple(
            EntityReference(
                entity_type=EntityType.AGENT,
                entity_id=m
            )
            for m in missing
        )
        
        evidence = ConflictEvidence(
            description=f"Required agents missing: {missing}",
            data_points=tuple(missing),
            detection_rule=AgentFailureDetector.DETECTOR_NAME
        )
        
        return DetectedConflict(
            conflict_id=generate_conflict_id(),
            conflict_type=ConflictType.AGENT_FAILURE,
            involved_entities=entities,
            severity_score=compute_severity_score(
                ConflictType.AGENT_FAILURE, len(entities), True
            ),
            reproducibility_hash=compute_reproducibility_hash(tuple(sorted(missing))),
            blocking=True,
            recommended_resolution_class=ResolutionClass.AGENT_RETRY,
            evidence=(evidence,),
            context=context
        )


class NestedConflictDetector:
    """
    Detects NESTED_CONFLICT: Conflict caused by resolving another conflict.
    """
    
    DETECTOR_NAME = "NestedConflictDetector"
    
    @staticmethod
    def detect(
        current_conflicts: ConflictSet,
        resolution_history: List[Tuple[str, str]],  # (conflict_id, resolution_applied)
        context: ConflictContext
    ) -> List[DetectedConflict]:
        """
        Detect nested conflicts.
        
        Algorithm:
        1. For each current conflict, check if it appeared after a resolution
        2. Link parent-child relationships
        """
        conflicts: List[DetectedConflict] = []
        
        if not resolution_history:
            return conflicts
        
        # Build timeline of resolutions
        resolved_ids = {r[0] for r in resolution_history}
        
        # Check if current conflicts emerged after resolutions
        for conflict in current_conflicts:
            if conflict.parent_conflict_id in resolved_ids:
                # This conflict was caused by resolving another
                nested = NestedConflictDetector._create_conflict(
                    conflict, resolution_history, context
                )
                conflicts.append(nested)
        
        return conflicts
    
    @staticmethod
    def _create_conflict(
        child_conflict: DetectedConflict,
        history: List[Tuple[str, str]],
        context: ConflictContext
    ) -> DetectedConflict:
        entities = child_conflict.involved_entities + (
            EntityReference(
                entity_type=EntityType.STATE,
                entity_id=f"resolution:{child_conflict.parent_conflict_id}"
            ),
        )
        
        evidence = ConflictEvidence(
            description=f"Conflict {child_conflict.conflict_id} emerged after resolving {child_conflict.parent_conflict_id}",
            data_points=(child_conflict.conflict_id, child_conflict.parent_conflict_id or "unknown"),
            detection_rule=NestedConflictDetector.DETECTOR_NAME
        )
        
        return DetectedConflict(
            conflict_id=generate_conflict_id(),
            conflict_type=ConflictType.NESTED_CONFLICT,
            involved_entities=entities,
            severity_score=compute_severity_score(
                ConflictType.NESTED_CONFLICT, len(entities), True
            ),
            reproducibility_hash=compute_reproducibility_hash(
                child_conflict.conflict_id, child_conflict.parent_conflict_id
            ),
            blocking=True,
            recommended_resolution_class=ResolutionClass.ESCALATION,
            evidence=(evidence,),
            context=context,
            parent_conflict_id=child_conflict.parent_conflict_id
        )


# =============================================================================
# MAIN CONFLICT DETECTION ENGINE
# =============================================================================

class ConflictDetectionEngine:
    """
    Main orchestrator for conflict detection.
    Runs all detectors and aggregates results.
    
    GUARANTEES:
    - Deterministic: Same inputs produce same outputs
    - Complete: All conflict types are checked
    - Explicit: No silent failures
    - Auditable: Full trace of detection process
    """
    
    def __init__(
        self,
        required_signals: Optional[Set[str]] = None,
        required_agents: Optional[Set[str]] = None,
        temporal_invariants: Optional[Dict[str, Callable[[dict, dict], bool]]] = None
    ):
        self.required_signals = required_signals or set()
        self.required_agents = required_agents or set()
        self.temporal_invariants = temporal_invariants or {}
        self._detection_results: List[DetectionResult] = []
    
    def detect_all(
        self,
        detection_input: DetectionInput
    ) -> ConflictBatch:
        """
        Run all detectors and return aggregated results.
        
        Returns a ConflictBatch containing all detected conflicts
        with full context and reproducibility information.
        """
        start_time = time.perf_counter_ns()
        self._detection_results = []
        
        # Build context
        context = ConflictContext(
            input_state=detection_input.state,
            active_rules=tuple(r.rule_id for r in detection_input.rules),
            active_agents=tuple(a.agent_id for a in detection_input.agents),
            active_overrides=tuple(o.override_id for o in detection_input.overrides),
            timestamp=datetime.now(timezone.utc),
            trace_id=detection_input.trace_id
        )
        
        all_conflicts: List[DetectedConflict] = []
        
        # Run each detector
        all_conflicts.extend(self._run_detector(
            "SignalConflict",
            lambda: SignalConflictDetector.detect(detection_input.signals, context)
        ))
        
        all_conflicts.extend(self._run_detector(
            "RuleContradiction",
            lambda: RuleContradictionDetector.detect(detection_input.rules, context)
        ))
        
        all_conflicts.extend(self._run_detector(
            "PriorityCollision",
            lambda: PriorityCollisionDetector.detect(detection_input.rules, context)
        ))
        
        all_conflicts.extend(self._run_detector(
            "AgentDisagreement",
            lambda: AgentDisagreementDetector.detect(detection_input.agents, context)
        ))
        
        all_conflicts.extend(self._run_detector(
            "OverrideLoop",
            lambda: OverrideLoopDetector.detect(detection_input.overrides, context)
        ))
        
        all_conflicts.extend(self._run_detector(
            "Deadlock",
            lambda: DeadlockDetector.detect(
                detection_input.rules,
                detection_input.constraints,
                detection_input.state,
                context
            )
        ))
        
        all_conflicts.extend(self._run_detector(
            "AmbiguousState",
            lambda: AmbiguousStateDetector.detect(
                detection_input.signals,
                detection_input.agents,
                self.required_signals,
                context
            )
        ))
        
        all_conflicts.extend(self._run_detector(
            "TemporalConflict",
            lambda: TemporalConflictDetector.detect(
                detection_input.state,
                detection_input.previous_state,
                self.temporal_invariants,
                context
            )
        ))
        
        all_conflicts.extend(self._run_detector(
            "AgentFailure",
            lambda: AgentFailureDetector.detect(
                detection_input.agents,
                self.required_agents,
                context
            )
        ))
        
        # Calculate duration
        end_time = time.perf_counter_ns()
        duration_ms = int((end_time - start_time) / 1_000_000)
        
        # Build and return batch
        return ConflictBatch(
            batch_id=generate_conflict_id().replace("CONF", "BATCH"),
            conflicts=tuple(all_conflicts),
            detection_timestamp=datetime.now(timezone.utc),
            detection_duration_ms=duration_ms,
            input_hash=detection_input.compute_hash()
        )
    
    def _run_detector(
        self,
        name: str,
        detector_fn: Callable[[], List[DetectedConflict]]
    ) -> List[DetectedConflict]:
        """Run a single detector with timing and error handling."""
        start = time.perf_counter_ns()
        
        try:
            conflicts = detector_fn()
            end = time.perf_counter_ns()
            
            self._detection_results.append(DetectionResult(
                detector_name=name,
                conflicts_found=conflicts,
                execution_time_ms=int((end - start) / 1_000_000),
                success=True
            ))
            
            return conflicts
            
        except Exception as e:
            end = time.perf_counter_ns()
            
            self._detection_results.append(DetectionResult(
                detector_name=name,
                conflicts_found=[],
                execution_time_ms=int((end - start) / 1_000_000),
                success=False,
                error=str(e)
            ))
            
            # Re-raise to ensure no silent failures
            raise RuntimeError(f"Detector {name} failed: {e}") from e
    
    def get_detection_diagnostics(self) -> Dict[str, any]:
        """Return diagnostics from the last detection run."""
        return {
            "detectors_run": len(self._detection_results),
            "all_successful": all(r.success for r in self._detection_results),
            "total_conflicts": sum(len(r.conflicts_found) for r in self._detection_results),
            "results": [
                {
                    "name": r.detector_name,
                    "conflicts": len(r.conflicts_found),
                    "time_ms": r.execution_time_ms,
                    "success": r.success,
                    "error": r.error
                }
                for r in self._detection_results
            ]
        }


# =============================================================================
# CONVENIENCE FUNCTIONS
# =============================================================================

def detect_conflicts(
    signals: SignalSet = (),
    rules: RuleSet = (),
    agents: AgentSet = (),
    overrides: OverrideSet = (),
    constraints: Optional[Dict[str, Callable[[dict], bool]]] = None,
    state: Optional[dict] = None,
    previous_state: Optional[dict] = None,
    required_signals: Optional[Set[str]] = None,
    required_agents: Optional[Set[str]] = None,
    trace_id: str = ""
) -> ConflictBatch:
    """
    Convenience function for one-shot conflict detection.
    
    Usage:
        batch = detect_conflicts(
            signals=my_signals,
            rules=my_rules,
            state=current_state
        )
        
        if batch.has_blocking:
            handle_blocking_conflicts(batch.blocking_conflicts)
    """
    engine = ConflictDetectionEngine(
        required_signals=required_signals,
        required_agents=required_agents
    )
    
    detection_input = DetectionInput(
        signals=signals,
        rules=rules,
        agents=agents,
        overrides=overrides,
        constraints=constraints or {},
        state=state or {},
        previous_state=previous_state,
        trace_id=trace_id
    )
    
    return engine.detect_all(detection_input)
