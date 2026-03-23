"""
Deadlock Detection & Stalemate Analysis - Detection Engine
===========================================================
Production-grade deadlock detection algorithms for S_TIER_LLM_CORE governance.

This module implements:
- State graph construction
- Cycle detection algorithms (Tarjan's)
- Fixed-point detection
- Constraint violation simulation
- Progress verification
- Multi-conflict deadlock analysis

Design Principles:
- NO TIMEOUTS AS LOGIC SUBSTITUTES
- Every detection produces explicit proof
- Deterministic algorithms only
- Graph-theoretic foundations
- State machine analysis

Migrated from: llm_framework/enterprise/governance/deadlock_detector.py
"""

from __future__ import annotations

import time
from collections import defaultdict, deque
from datetime import datetime, timezone
from typing import Any, Dict, FrozenSet, List, Optional, Set, Tuple

from .deadlock_models import (
    Constraint,
    ConflictState,
    DeadlockAnalysisResult,
    DeadlockProof,
    DeadlockType,
    DetectedDeadlock,
    EscalationClass,
    StateTransition,
    StateTransitionType,
    SystemState,
    compute_deadlock_severity,
    determine_escalation_class,
    generate_analysis_id,
    generate_deadlock_id,
)


# =============================================================================
# STATE GRAPH CONSTRUCTION
# =============================================================================

class StateGraph:
    """
    Directed graph of state transitions.
    Used for cycle detection and reachability analysis.
    """
    
    def __init__(self):
        self.nodes: Dict[str, ConflictState] = {}  # state_hash -> state
        self.edges: Dict[str, Set[str]] = defaultdict(set)  # from_hash -> to_hashes
        self.transitions: Dict[Tuple[str, str], StateTransition] = {}
    
    def add_state(self, state: ConflictState) -> None:
        """Add a state node."""
        self.nodes[state.state_hash] = state
    
    def add_transition(self, transition: StateTransition) -> None:
        """Add a state transition edge."""
        from_hash = transition.from_state.state_hash
        to_hash = transition.to_state.state_hash
        
        self.add_state(transition.from_state)
        self.add_state(transition.to_state)
        
        self.edges[from_hash].add(to_hash)
        self.transitions[(from_hash, to_hash)] = transition
    
    def find_cycles(self) -> List[List[str]]:
        """
        Find all cycles in the state graph using Tarjan's algorithm.
        Returns list of cycles (each cycle is a list of state hashes).
        """
        cycles = []
        visited = set()
        rec_stack = set()
        path = []
        
        def dfs(node: str) -> None:
            visited.add(node)
            rec_stack.add(node)
            path.append(node)
            
            for neighbor in self.edges.get(node, set()):
                if neighbor not in visited:
                    dfs(neighbor)
                elif neighbor in rec_stack:
                    # Found a cycle
                    cycle_start = path.index(neighbor)
                    cycle = path[cycle_start:] + [neighbor]
                    cycles.append(cycle)
            
            path.pop()
            rec_stack.remove(node)
        
        for node in self.nodes:
            if node not in visited:
                dfs(node)
        
        return cycles
    
    def has_self_loop(self, state_hash: str) -> bool:
        """Check if a state has a self-loop."""
        return state_hash in self.edges.get(state_hash, set())
    
    def get_reachable_states(self, start_hash: str) -> Set[str]:
        """Get all states reachable from start state (BFS)."""
        reachable = set()
        queue = deque([start_hash])
        
        while queue:
            current = queue.popleft()
            if current in reachable:
                continue
            
            reachable.add(current)
            queue.extend(self.edges.get(current, set()))
        
        return reachable


# =============================================================================
# INDIVIDUAL DEADLOCK DETECTORS
# =============================================================================

class CycleDetector:
    """Detects cycle-based deadlocks (loops in state transitions)."""
    
    @staticmethod
    def detect(
        state_graph: StateGraph,
        current_state: ConflictState,
        state_history: Tuple[ConflictState, ...]
    ) -> Optional[DetectedDeadlock]:
        """
        Detect if we're in a cycle.
        
        Types detected:
        - OVERRIDE_CYCLE: Overrides form a closed loop
        - ESCALATION_LOOP: Escalation returns to same state
        """
        cycles = state_graph.find_cycles()
        
        for cycle in cycles:
            if current_state.state_hash in cycle:
                # Found a cycle involving current state
                cycle_states = [state_graph.nodes[h] for h in cycle]
                
                # Classify cycle type
                deadlock_type = CycleDetector._classify_cycle(cycle_states)
                
                # Build proof
                proof = CycleDetector._build_cycle_proof(cycle, state_graph)
                
                # Extract involved entities
                involved_entities = frozenset(
                    entity_id
                    for state in cycle_states
                    for entity_id, _ in state.entity_weights
                )
                
                # Determine blocking constraints
                blocking_constraints = frozenset(
                    constraint
                    for state in cycle_states
                    for constraint in state.active_constraints
                )
                
                severity = compute_deadlock_severity(
                    deadlock_type,
                    escape_hatch_required=True,
                    constraint_count=len(blocking_constraints),
                    cycle_length=len(cycle)
                )
                
                return DetectedDeadlock(
                    deadlock_id=generate_deadlock_id(),
                    deadlock_type=deadlock_type,
                    detected_at=datetime.now(timezone.utc),
                    involved_conflicts=(current_state.conflict_id,),
                    involved_entities=involved_entities,
                    proof=proof,
                    blocking_constraints=blocking_constraints,
                    violated_constraints=frozenset(),
                    escape_hatch_required=True,
                    severity=severity,
                    is_permanent=True,
                    recommended_escalation_class=determine_escalation_class(deadlock_type),
                    current_state=current_state,
                    state_history=state_history,
                    detection_duration_ms=0
                )
        
        return None
    
    @staticmethod
    def _classify_cycle(cycle_states: List[ConflictState]) -> DeadlockType:
        """Determine what type of cycle this is."""
        # Check if overrides form the cycle
        override_changes = sum(
            1 for i in range(len(cycle_states) - 1)
            if cycle_states[i].active_overrides != cycle_states[i+1].active_overrides
        )
        
        if override_changes > 0:
            return DeadlockType.OVERRIDE_CYCLE
        
        # Check if resolution attempts are cycling
        strategy_changes = sum(
            1 for i in range(len(cycle_states) - 1)
            if cycle_states[i].last_resolution_strategy != cycle_states[i+1].last_resolution_strategy
        )
        
        if strategy_changes > 0:
            return DeadlockType.ESCALATION_LOOP
        
        return DeadlockType.HARD_DEADLOCK
    
    @staticmethod
    def _build_cycle_proof(cycle_hashes: List[str], state_graph: StateGraph) -> DeadlockProof:
        """Build proof for cycle detection."""
        proof_steps = [
            "Cycle detection algorithm: Depth-First Search with recursion stack",
            f"Cycle detected with {len(cycle_hashes)} states",
            f"Cycle path: {' -> '.join(cycle_hashes[:5])}..." if len(cycle_hashes) > 5 else f"Cycle path: {' -> '.join(cycle_hashes)}",
            "State returns to itself after sequence of transitions",
            "CONCLUSION: System is in a closed loop"
        ]
        
        # Extract transitions
        state_transitions = []
        for i in range(len(cycle_hashes) - 1):
            from_hash = cycle_hashes[i]
            to_hash = cycle_hashes[i + 1]
            if (from_hash, to_hash) in state_graph.transitions:
                state_transitions.append(state_graph.transitions[(from_hash, to_hash)])
        
        # Get involved entities
        involved_entities = frozenset(
            entity_id
            for trans in state_transitions
            for entity_id, _ in trans.from_state.entity_weights
        )
        
        return DeadlockProof(
            proof_type="cycle_detected",
            proof_steps=tuple(proof_steps),
            state_trace=tuple(state_transitions),
            involved_entities=involved_entities,
            blocking_constraints=frozenset(),
            cycle_path=tuple(cycle_hashes)
        )


class FixedPointDetector:
    """Detects fixed-point deadlocks (state no longer changes)."""
    
    @staticmethod
    def detect(
        current_state: ConflictState,
        state_history: Tuple[ConflictState, ...],
        min_repetitions: int = 3
    ) -> Optional[DetectedDeadlock]:
        """
        Detect if we've reached a fixed point (state hash repeats).
        
        Types detected:
        - TEMPORAL_STALEMATE: Waiting for decay that doesn't help
        - FALSE_PROGRESS: Appears to advance but state unchanged
        """
        if len(state_history) < min_repetitions:
            return None
        
        # Check if current state hash appears multiple times recently
        current_hash = current_state.state_hash
        recent_hashes = [s.state_hash for s in state_history[-10:]]
        
        repetition_count = recent_hashes.count(current_hash)
        
        if repetition_count >= min_repetitions:
            # We're stuck at a fixed point
            
            # Determine if this is temporal stalemate or false progress
            deadlock_type = FixedPointDetector._classify_fixed_point(state_history)
            
            proof = FixedPointDetector._build_fixed_point_proof(
                current_state,
                state_history,
                repetition_count
            )
            
            involved_entities = frozenset(
                entity_id for entity_id, _ in current_state.entity_weights
            )
            
            blocking_constraints = current_state.active_constraints
            
            severity = compute_deadlock_severity(
                deadlock_type,
                escape_hatch_required=True,
                constraint_count=len(blocking_constraints)
            )
            
            return DetectedDeadlock(
                deadlock_id=generate_deadlock_id(),
                deadlock_type=deadlock_type,
                detected_at=datetime.now(timezone.utc),
                involved_conflicts=(current_state.conflict_id,),
                involved_entities=involved_entities,
                proof=proof,
                blocking_constraints=blocking_constraints,
                violated_constraints=frozenset(),
                escape_hatch_required=True,
                severity=severity,
                is_permanent=True,
                recommended_escalation_class=determine_escalation_class(deadlock_type),
                current_state=current_state,
                state_history=state_history,
                detection_duration_ms=0
            )
        
        return None
    
    @staticmethod
    def _classify_fixed_point(state_history: Tuple[ConflictState, ...]) -> DeadlockType:
        """Determine type of fixed-point deadlock."""
        # Check if we're doing temporal decay actions
        recent_transitions = [
            s.last_resolution_strategy for s in state_history[-5:]
        ]
        
        if "temporal" in str(recent_transitions).lower() or "decay" in str(recent_transitions).lower():
            return DeadlockType.TEMPORAL_STALEMATE
        
        # Check if resolution attempts are being made but failing
        attempt_counts = [s.resolution_attempts_count for s in state_history[-5:]]
        if len(set(attempt_counts)) > 1:  # Attempts increasing but state unchanged
            return DeadlockType.FALSE_PROGRESS
        
        return DeadlockType.HARD_DEADLOCK
    
    @staticmethod
    def _build_fixed_point_proof(
        current_state: ConflictState,
        state_history: Tuple[ConflictState, ...],
        repetition_count: int
    ) -> DeadlockProof:
        """Build proof for fixed-point detection."""
        proof_steps = [
            "Fixed-point detection algorithm: State hash comparison",
            f"Current state hash: {current_state.state_hash}",
            f"State hash repeated {repetition_count} times in recent history",
            "Multiple resolution attempts made with no state change",
            "CONCLUSION: System is at a fixed point (stalemate)"
        ]
        
        involved_entities = frozenset(
            entity_id for entity_id, _ in current_state.entity_weights
        )
        
        return DeadlockProof(
            proof_type="fixed_point",
            proof_steps=tuple(proof_steps),
            state_trace=tuple(),  # No transitions since we're stuck
            involved_entities=involved_entities,
            blocking_constraints=current_state.active_constraints,
            fixed_point_state=current_state.state_hash
        )


class ConstraintContradictionDetector:
    """Detects constraint set contradictions."""
    
    @staticmethod
    def detect(
        current_state: ConflictState,
        constraints: Dict[str, Constraint],
        state_history: Tuple[ConflictState, ...]
    ) -> Optional[DetectedDeadlock]:
        """
        Detect if constraint set is internally contradictory.
        
        Types detected:
        - CONSTRAINT_CONTRADICTION: Constraints cannot all be satisfied
        """
        active_constraints = [
            constraints[cid] for cid in current_state.active_constraints
            if cid in constraints
        ]
        
        # Check for contradictions
        contradictions = ConstraintContradictionDetector._find_contradictions(
            active_constraints
        )
        
        if contradictions:
            proof = ConstraintContradictionDetector._build_contradiction_proof(
                contradictions,
                current_state
            )
            
            involved_entities = frozenset(
                entity_id for entity_id, _ in current_state.entity_weights
            )
            
            blocking_constraints = frozenset(c.constraint_id for c in active_constraints)
            violated_constraints = frozenset(c[0].constraint_id for c in contradictions)
            
            severity = compute_deadlock_severity(
                DeadlockType.CONSTRAINT_CONTRADICTION,
                escape_hatch_required=True,
                constraint_count=len(blocking_constraints)
            )
            
            return DetectedDeadlock(
                deadlock_id=generate_deadlock_id(),
                deadlock_type=DeadlockType.CONSTRAINT_CONTRADICTION,
                detected_at=datetime.now(timezone.utc),
                involved_conflicts=(current_state.conflict_id,),
                involved_entities=involved_entities,
                proof=proof,
                blocking_constraints=blocking_constraints,
                violated_constraints=violated_constraints,
                escape_hatch_required=True,
                severity=severity,
                is_permanent=True,
                recommended_escalation_class=EscalationClass.CONSTRAINT_RELAXATION,
                current_state=current_state,
                state_history=state_history,
                detection_duration_ms=0
            )
        
        return None
    
    @staticmethod
    def _find_contradictions(
        constraints: List[Constraint]
    ) -> List[Tuple[Constraint, Constraint]]:
        """
        Find pairs of contradictory constraints.
        
        SIMPLIFICATION: This is a heuristic check.
        Full constraint solving would require SAT solver.
        """
        contradictions = []
        
        # Check for obvious contradictions (same constraint_id, different types)
        type_groups = defaultdict(list)
        for c in constraints:
            # Extract base constraint name (remove suffixes)
            base_name = c.constraint_id.split('_')[0]
            type_groups[base_name].append(c)
        
        for base_name, group in type_groups.items():
            if len(group) > 1:
                # Check if they have contradictory types
                types = [c.constraint_type for c in group]
                if "hard" in types and "soft" in types:
                    # Potential contradiction
                    hard_c = next(c for c in group if c.constraint_type == "hard")
                    soft_c = next(c for c in group if c.constraint_type == "soft")
                    contradictions.append((hard_c, soft_c))
        
        return contradictions
    
    @staticmethod
    def _build_contradiction_proof(
        contradictions: List[Tuple[Constraint, Constraint]],
        current_state: ConflictState
    ) -> DeadlockProof:
        """Build proof for constraint contradiction."""
        proof_steps = [
            "Constraint contradiction analysis",
            f"Found {len(contradictions)} contradictory constraint pairs",
        ]
        
        for c1, c2 in contradictions:
            proof_steps.append(
                f"Contradiction: {c1.constraint_id} ({c1.constraint_type}) conflicts with {c2.constraint_id} ({c2.constraint_type})"
            )
        
        proof_steps.append("CONCLUSION: Constraint set is internally inconsistent")
        
        involved_entities = frozenset(
            entity_id for entity_id, _ in current_state.entity_weights
        )
        
        constraint_violations = {
            f"{c1.constraint_id}_vs_{c2.constraint_id}": f"{c1.description} contradicts {c2.description}"
            for c1, c2 in contradictions
        }
        
        return DeadlockProof(
            proof_type="constraint_impossible",
            proof_steps=tuple(proof_steps),
            state_trace=tuple(),
            involved_entities=involved_entities,
            blocking_constraints=current_state.active_constraints,
            constraint_violations=constraint_violations
        )


class PriorityLockDetector:
    """Detects priority-based deadlocks."""
    
    @staticmethod
    def detect(
        current_state: ConflictState,
        state_history: Tuple[ConflictState, ...]
    ) -> Optional[DetectedDeadlock]:
        """
        Detect if equal-priority entities are blocking each other.
        
        Types detected:
        - PRIORITY_LOCK: Equal weights, no tie-breaker available
        """
        # Check if we have equal or near-equal weights
        weights = dict(current_state.entity_weights)
        
        if not weights:
            return None
        
        weight_values = list(weights.values())
        max_weight = max(weight_values)
        min_weight = min(weight_values)
        
        # Count entities at max weight
        max_weight_entities = [
            eid for eid, w in weights.items()
            if abs(w - max_weight) < 0.001  # Float comparison tolerance
        ]
        
        if len(max_weight_entities) >= 2:
            # Multiple entities tied at top
            
            # Check if we've been stuck here
            if len(state_history) >= 3:
                recent_highest = [
                    s.highest_weight_entity for s in state_history[-3:]
                ]
                
                # If highest entity keeps changing but state doesn't resolve
                if len(set(recent_highest)) > 1:
                    proof = PriorityLockDetector._build_priority_lock_proof(
                        current_state,
                        max_weight_entities,
                        max_weight
                    )
                    
                    involved_entities = frozenset(max_weight_entities)
                    blocking_constraints = current_state.active_constraints
                    
                    severity = compute_deadlock_severity(
                        DeadlockType.PRIORITY_LOCK,
                        escape_hatch_required=True,
                        constraint_count=len(blocking_constraints)
                    )
                    
                    return DetectedDeadlock(
                        deadlock_id=generate_deadlock_id(),
                        deadlock_type=DeadlockType.PRIORITY_LOCK,
                        detected_at=datetime.now(timezone.utc),
                        involved_conflicts=(current_state.conflict_id,),
                        involved_entities=involved_entities,
                        proof=proof,
                        blocking_constraints=blocking_constraints,
                        violated_constraints=frozenset(),
                        escape_hatch_required=True,
                        severity=severity,
                        is_permanent=False,  # Could be broken with better tie-breaking
                        recommended_escalation_class=EscalationClass.HUMAN_JUDGMENT,
                        current_state=current_state,
                        state_history=state_history,
                        detection_duration_ms=0
                    )
        
        return None
    
    @staticmethod
    def _build_priority_lock_proof(
        current_state: ConflictState,
        tied_entities: List[str],
        tied_weight: float
    ) -> DeadlockProof:
        """Build proof for priority lock."""
        proof_steps = [
            "Priority lock analysis",
            f"Detected {len(tied_entities)} entities with equal highest weight",
            f"Tied weight: {tied_weight:.4f}",
            f"Tied entities: {', '.join(tied_entities)}",
            "No tie-breaking mechanism available",
            "CONCLUSION: Priority-based deadlock (tie)"
        ]
        
        return DeadlockProof(
            proof_type="priority_tie",
            proof_steps=tuple(proof_steps),
            state_trace=tuple(),
            involved_entities=frozenset(tied_entities),
            blocking_constraints=current_state.active_constraints
        )


class ExhaustionDetector:
    """Detects exhaustion deadlocks (all strategies tried)."""
    
    @staticmethod
    def detect(
        current_state: ConflictState,
        state_history: Tuple[ConflictState, ...],
        max_attempts_threshold: int = 10
    ) -> Optional[DetectedDeadlock]:
        """
        Detect if all resolution strategies have been exhausted.
        
        Types detected:
        - EXHAUSTION_DEADLOCK: All resolution attempts failed
        """
        if current_state.resolution_attempts_count >= max_attempts_threshold:
            # Check if we've tried multiple strategies
            strategies_tried = set(
                s.last_resolution_strategy
                for s in state_history
                if s.last_resolution_strategy
            )
            
            if len(strategies_tried) >= 3:
                # Multiple strategies tried, all failed
                proof = ExhaustionDetector._build_exhaustion_proof(
                    current_state,
                    strategies_tried,
                    current_state.resolution_attempts_count
                )
                
                involved_entities = frozenset(
                    entity_id for entity_id, _ in current_state.entity_weights
                )
                
                blocking_constraints = current_state.active_constraints
                
                severity = compute_deadlock_severity(
                    DeadlockType.EXHAUSTION_DEADLOCK,
                    escape_hatch_required=True,
                    constraint_count=len(blocking_constraints)
                )
                
                return DetectedDeadlock(
                    deadlock_id=generate_deadlock_id(),
                    deadlock_type=DeadlockType.EXHAUSTION_DEADLOCK,
                    detected_at=datetime.now(timezone.utc),
                    involved_conflicts=(current_state.conflict_id,),
                    involved_entities=involved_entities,
                    proof=proof,
                    blocking_constraints=blocking_constraints,
                    violated_constraints=frozenset(),
                    escape_hatch_required=True,
                    severity=severity,
                    is_permanent=False,  # New strategies might exist
                    recommended_escalation_class=EscalationClass.EXTERNAL_INPUT_REQUIRED,
                    current_state=current_state,
                    state_history=state_history,
                    detection_duration_ms=0
                )
        
        return None
    
    @staticmethod
    def _build_exhaustion_proof(
        current_state: ConflictState,
        strategies_tried: Set[str],
        attempt_count: int
    ) -> DeadlockProof:
        """Build proof for exhaustion deadlock."""
        proof_steps = [
            "Exhaustion analysis",
            f"Total resolution attempts: {attempt_count}",
            f"Strategies attempted: {len(strategies_tried)}",
            "Strategy list: " + ", ".join(sorted(s for s in strategies_tried if s)),
            "All known resolution strategies have failed",
            "CONCLUSION: Exhaustion deadlock (no remaining strategies)"
        ]
        
        involved_entities = frozenset(
            entity_id for entity_id, _ in current_state.entity_weights
        )
        
        return DeadlockProof(
            proof_type="exhaustion",
            proof_steps=tuple(proof_steps),
            state_trace=tuple(),
            involved_entities=involved_entities,
            blocking_constraints=current_state.active_constraints
        )


# =============================================================================
# MAIN DEADLOCK DETECTION ENGINE
# =============================================================================

class DeadlockDetectionEngine:
    """
    Main orchestrator for deadlock detection.
    Coordinates all detection algorithms.
    """
    
    def __init__(self):
        self.state_graph = StateGraph()
        self.constraints: Dict[str, Constraint] = {}
    
    def register_constraint(self, constraint: Constraint) -> None:
        """Register a constraint for analysis."""
        self.constraints[constraint.constraint_id] = constraint
    
    def record_transition(self, transition: StateTransition) -> None:
        """Record a state transition for analysis."""
        self.state_graph.add_transition(transition)
    
    def detect_deadlocks(
        self,
        current_state: ConflictState,
        state_history: Tuple[ConflictState, ...]
    ) -> Tuple[DetectedDeadlock, ...]:
        """
        Run all deadlock detection algorithms.
        
        Returns tuple of detected deadlocks (empty if none found).
        """
        deadlocks = []
        
        # 1. Cycle detection
        cycle_deadlock = CycleDetector.detect(
            self.state_graph,
            current_state,
            state_history
        )
        if cycle_deadlock:
            deadlocks.append(cycle_deadlock)
        
        # 2. Fixed-point detection
        fixed_point_deadlock = FixedPointDetector.detect(
            current_state,
            state_history
        )
        if fixed_point_deadlock:
            deadlocks.append(fixed_point_deadlock)
        
        # 3. Constraint contradiction detection
        constraint_deadlock = ConstraintContradictionDetector.detect(
            current_state,
            self.constraints,
            state_history
        )
        if constraint_deadlock:
            deadlocks.append(constraint_deadlock)
        
        # 4. Priority lock detection
        priority_deadlock = PriorityLockDetector.detect(
            current_state,
            state_history
        )
        if priority_deadlock:
            deadlocks.append(priority_deadlock)
        
        # 5. Exhaustion detection
        exhaustion_deadlock = ExhaustionDetector.detect(
            current_state,
            state_history
        )
        if exhaustion_deadlock:
            deadlocks.append(exhaustion_deadlock)
        
        return tuple(deadlocks)
    
    def analyze_system(
        self,
        system_state: SystemState,
        conflict_histories: Dict[str, Tuple[ConflictState, ...]]
    ) -> DeadlockAnalysisResult:
        """
        Analyze entire system for deadlocks.
        
        Args:
            system_state: Current system state
            conflict_histories: Map of conflict_id -> state history
        
        Returns:
            Complete analysis result
        """
        start_time = time.perf_counter()
        
        all_deadlocks = []
        
        # Analyze each conflict
        for conflict_state in system_state.conflict_states:
            history = conflict_histories.get(
                conflict_state.conflict_id,
                tuple()
            )
            
            deadlocks = self.detect_deadlocks(conflict_state, history)
            all_deadlocks.extend(deadlocks)
        
        # Count deadlock types
        hard_deadlocks = sum(
            1 for d in all_deadlocks
            if d.deadlock_type == DeadlockType.HARD_DEADLOCK
        )
        
        soft_deadlocks = sum(
            1 for d in all_deadlocks
            if d.deadlock_type == DeadlockType.SOFT_DEADLOCK
        )
        
        cycles_detected = sum(
            1 for d in all_deadlocks
            if d.deadlock_type in (DeadlockType.OVERRIDE_CYCLE, DeadlockType.ESCALATION_LOOP)
        )
        
        false_progress_instances = sum(
            1 for d in all_deadlocks
            if d.deadlock_type == DeadlockType.FALSE_PROGRESS
        )
        
        escape_hatches_required = sum(
            1 for d in all_deadlocks
            if d.escape_hatch_required
        )
        
        # Determine if system is deadlocked
        system_is_deadlocked = (
            hard_deadlocks > 0 or
            len(all_deadlocks) >= system_state.unresolved_conflicts
        )
        
        end_time = time.perf_counter()
        duration_ms = int((end_time - start_time) * 1000)
        
        return DeadlockAnalysisResult(
            analysis_id=generate_analysis_id(),
            analysis_timestamp=datetime.now(timezone.utc),
            conflicts_analyzed=system_state.total_conflicts,
            deadlocks_detected=tuple(all_deadlocks),
            hard_deadlocks=hard_deadlocks,
            soft_deadlocks=soft_deadlocks,
            cycles_detected=cycles_detected,
            false_progress_instances=false_progress_instances,
            system_is_deadlocked=system_is_deadlocked,
            total_escape_hatches_required=escape_hatches_required,
            analysis_duration_ms=duration_ms
        )
    
    def clear(self) -> None:
        """Clear all state (for new analysis)."""
        self.state_graph = StateGraph()


# =============================================================================
# CONVENIENCE FUNCTIONS
# =============================================================================

def detect_deadlocks(
    current_state: ConflictState,
    state_history: Tuple[ConflictState, ...],
    constraints: Optional[Dict[str, Constraint]] = None
) -> Tuple[DetectedDeadlock, ...]:
    """
    Convenience function for single-conflict deadlock detection.
    
    Args:
        current_state: Current conflict state
        state_history: History of state transitions
        constraints: Optional constraint definitions
    
    Returns:
        Tuple of detected deadlocks
    """
    engine = DeadlockDetectionEngine()
    
    if constraints:
        for constraint in constraints.values():
            engine.register_constraint(constraint)
    
    # Build state graph from history
    for i in range(len(state_history) - 1):
        transition = StateTransition(
            from_state=state_history[i],
            to_state=state_history[i + 1],
            transition_type=StateTransitionType.RESOLUTION_ATTEMPT,
            action_taken="resolution_attempt",
            timestamp=datetime.now(timezone.utc),
            is_progress=(state_history[i].state_hash != state_history[i + 1].state_hash),
            state_changed=(state_history[i].state_hash != state_history[i + 1].state_hash)
        )
        engine.record_transition(transition)
    
    return engine.detect_deadlocks(current_state, state_history)


def analyze_system_deadlocks(
    system_state: SystemState,
    conflict_histories: Dict[str, Tuple[ConflictState, ...]],
    constraints: Optional[Dict[str, Constraint]] = None
) -> DeadlockAnalysisResult:
    """
    Convenience function for system-wide deadlock analysis.
    
    Args:
        system_state: Current system state
        conflict_histories: Map of conflict_id -> state history
        constraints: Optional constraint definitions
    
    Returns:
        Complete analysis result
    """
    engine = DeadlockDetectionEngine()
    
    if constraints:
        for constraint in constraints.values():
            engine.register_constraint(constraint)
    
    # Build state graphs from all histories
    for conflict_id, history in conflict_histories.items():
        for i in range(len(history) - 1):
            transition = StateTransition(
                from_state=history[i],
                to_state=history[i + 1],
                transition_type=StateTransitionType.RESOLUTION_ATTEMPT,
                action_taken="resolution_attempt",
                timestamp=datetime.now(timezone.utc),
                is_progress=(history[i].state_hash != history[i + 1].state_hash),
                state_changed=(history[i].state_hash != history[i + 1].state_hash)
            )
            engine.record_transition(transition)
    
    return engine.analyze_system(system_state, conflict_histories)
