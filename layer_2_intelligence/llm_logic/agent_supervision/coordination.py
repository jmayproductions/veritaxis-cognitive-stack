"""
Coordination Engine

Agent coordination patterns and collaboration protocols.
"""

from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum


class CoordinationPattern(Enum):
    """Coordination patterns"""
    SEQUENTIAL = "sequential"
    PARALLEL = "parallel"
    HIERARCHICAL = "hierarchical"
    PIPELINE = "pipeline"
    CONSENSUS = "consensus"


class HandoffReason(Enum):
    """Reasons for agent handoff"""
    CAPABILITY_LIMIT = "capability_limit"
    WORKLOAD = "workload"
    SPECIALIZATION = "specialization"
    ERROR = "error"
    ESCALATION = "escalation"


@dataclass
class AgentHandoff:
    """Agent handoff record"""
    from_agent: str
    to_agent: str
    task_id: str
    reason: HandoffReason
    context: Dict[str, Any]
    timestamp: datetime = field(default_factory=datetime.now)
    success: bool = True


@dataclass
class CollaborationSession:
    """Multi-agent collaboration session"""
    session_id: str
    participating_agents: List[str]
    pattern: CoordinationPattern
    started_at: datetime = field(default_factory=datetime.now)
    ended_at: Optional[datetime] = None
    results: List[Any] = field(default_factory=list)


class CollaborationProtocol:
    """
    Protocol for multi-agent collaboration.
    
    Features:
    - Define collaboration patterns
    - Manage agent interactions
    - Synchronize execution
    """
    
    def __init__(self, pattern: CoordinationPattern = CoordinationPattern.SEQUENTIAL):
        self.pattern = pattern
        self.active_sessions: Dict[str, CollaborationSession] = {}
    
    def start_collaboration(
        self,
        session_id: str,
        agents: List[str],
        pattern: Optional[CoordinationPattern] = None
    ) -> CollaborationSession:
        """Start collaboration session"""
        pattern = pattern or self.pattern
        
        session = CollaborationSession(
            session_id=session_id,
            participating_agents=agents,
            pattern=pattern
        )
        
        self.active_sessions[session_id] = session
        return session
    
    def execute_pattern(
        self,
        session_id: str,
        task: Dict[str, Any],
        agent_executors: Dict[str, callable]
    ) -> List[Any]:
        """Execute collaboration pattern"""
        session = self.active_sessions.get(session_id)
        
        if not session:
            return []
        
        if session.pattern == CoordinationPattern.SEQUENTIAL:
            return self._execute_sequential(session, task, agent_executors)
        elif session.pattern == CoordinationPattern.PARALLEL:
            return self._execute_parallel(session, task, agent_executors)
        elif session.pattern == CoordinationPattern.PIPELINE:
            return self._execute_pipeline(session, task, agent_executors)
        else:
            return []
    
    def _execute_sequential(
        self,
        session: CollaborationSession,
        task: Dict[str, Any],
        executors: Dict[str, callable]
    ) -> List[Any]:
        """Execute agents sequentially"""
        results = []
        current_input = task
        
        for agent_id in session.participating_agents:
            if agent_id in executors:
                result = executors[agent_id](current_input)
                results.append(result)
                # Next agent receives previous result
                current_input = {'input': result, 'previous': current_input}
        
        session.results = results
        return results
    
    def _execute_parallel(
        self,
        session: CollaborationSession,
        task: Dict[str, Any],
        executors: Dict[str, callable]
    ) -> List[Any]:
        """Execute agents in parallel"""
        results = []
        
        # Each agent processes same task
        for agent_id in session.participating_agents:
            if agent_id in executors:
                result = executors[agent_id](task)
                results.append(result)
        
        session.results = results
        return results
    
    def _execute_pipeline(
        self,
        session: CollaborationSession,
        task: Dict[str, Any],
        executors: Dict[str, callable]
    ) -> List[Any]:
        """Execute agents as pipeline"""
        # Similar to sequential but with explicit pipeline stages
        return self._execute_sequential(session, task, executors)
    
    def end_collaboration(self, session_id: str) -> Optional[CollaborationSession]:
        """End collaboration session"""
        if session_id in self.active_sessions:
            session = self.active_sessions[session_id]
            session.ended_at = datetime.now()
            return session
        return None


class ConflictResolver:
    """
    Resolve conflicts in multi-agent coordination.
    
    Features:
    - Detect conflicts
    - Resolution strategies
    - Consensus building
    """
    
    def __init__(self, resolution_strategy: str = "majority_vote"):
        self.resolution_strategy = resolution_strategy
        self.conflict_history: List[Dict[str, Any]] = []
    
    def detect_conflict(
        self,
        agent_outputs: Dict[str, Any]
    ) -> bool:
        """Detect if agent outputs conflict"""
        if len(agent_outputs) < 2:
            return False
        
        # Simple conflict detection: check if outputs differ
        values = list(agent_outputs.values())
        first_value = values[0]
        
        return not all(v == first_value for v in values)
    
    def resolve(
        self,
        agent_outputs: Dict[str, Any],
        agent_confidence: Optional[Dict[str, float]] = None
    ) -> Any:
        """Resolve conflicting outputs"""
        if not agent_outputs:
            return None
        
        if self.resolution_strategy == "majority_vote":
            return self._majority_vote(agent_outputs)
        elif self.resolution_strategy == "highest_confidence":
            return self._highest_confidence(agent_outputs, agent_confidence or {})
        elif self.resolution_strategy == "consensus":
            return self._build_consensus(agent_outputs)
        else:
            # Default: first output
            return list(agent_outputs.values())[0]
    
    def _majority_vote(self, outputs: Dict[str, Any]) -> Any:
        """Resolve by majority vote"""
        from collections import Counter
        
        # Count occurrences
        values = list(outputs.values())
        counts = Counter(str(v) for v in values)
        
        # Return most common
        most_common = counts.most_common(1)[0][0]
        
        # Find original value
        for value in values:
            if str(value) == most_common:
                return value
        
        return values[0]
    
    def _highest_confidence(
        self,
        outputs: Dict[str, Any],
        confidence: Dict[str, float]
    ) -> Any:
        """Resolve by highest confidence"""
        if not confidence:
            return list(outputs.values())[0]
        
        # Find agent with highest confidence
        best_agent = max(confidence.keys(), key=lambda k: confidence[k])
        return outputs.get(best_agent, list(outputs.values())[0])
    
    def _build_consensus(self, outputs: Dict[str, Any]) -> Any:
        """Build consensus from outputs"""
        # Simple consensus: if all agree, return value
        # Otherwise, aggregate or return most common
        values = list(outputs.values())
        
        if all(v == values[0] for v in values):
            return values[0]
        
        # Fall back to majority vote
        return self._majority_vote(outputs)
    
    def record_conflict(
        self,
        outputs: Dict[str, Any],
        resolution: Any
    ) -> None:
        """Record conflict for analysis"""
        self.conflict_history.append({
            'timestamp': datetime.now(),
            'agent_count': len(outputs),
            'outputs': outputs,
            'resolution': resolution,
            'strategy': self.resolution_strategy
        })


class CoordinationEngine:
    """
    Comprehensive coordination engine.
    
    Features:
    - Multiple coordination patterns
    - Agent handoffs
    - Conflict resolution
    - Collaboration protocols
    """
    
    def __init__(
        self,
        default_pattern: CoordinationPattern = CoordinationPattern.SEQUENTIAL
    ):
        self.default_pattern = default_pattern
        self.protocol = CollaborationProtocol(default_pattern)
        self.conflict_resolver = ConflictResolver()
        
        # Handoff tracking
        self.handoff_history: List[AgentHandoff] = []
    
    def coordinate(
        self,
        agents: List[str],
        task: Dict[str, Any],
        pattern: Optional[CoordinationPattern] = None,
        agent_executors: Optional[Dict[str, callable]] = None
    ) -> Dict[str, Any]:
        """Coordinate multi-agent execution"""
        pattern = pattern or self.default_pattern
        session_id = f"coord_{datetime.now().timestamp()}"
        
        # Start collaboration
        session = self.protocol.start_collaboration(session_id, agents, pattern)
        
        # Execute pattern
        if agent_executors:
            results = self.protocol.execute_pattern(session_id, task, agent_executors)
        else:
            results = []
        
        # End collaboration
        self.protocol.end_collaboration(session_id)
        
        return {
            'session_id': session_id,
            'pattern': pattern.value,
            'results': results,
            'agents': agents
        }
    
    def handoff_task(
        self,
        from_agent: str,
        to_agent: str,
        task_id: str,
        reason: HandoffReason,
        context: Optional[Dict[str, Any]] = None
    ) -> AgentHandoff:
        """Handoff task from one agent to another"""
        handoff = AgentHandoff(
            from_agent=from_agent,
            to_agent=to_agent,
            task_id=task_id,
            reason=reason,
            context=context or {}
        )
        
        self.handoff_history.append(handoff)
        return handoff
    
    def resolve_conflicts(
        self,
        agent_outputs: Dict[str, Any],
        confidence_scores: Optional[Dict[str, float]] = None
    ) -> Any:
        """Resolve conflicting agent outputs"""
        has_conflict = self.conflict_resolver.detect_conflict(agent_outputs)
        
        if has_conflict:
            resolution = self.conflict_resolver.resolve(agent_outputs, confidence_scores)
            self.conflict_resolver.record_conflict(agent_outputs, resolution)
            return resolution
        
        # No conflict - return first output
        return list(agent_outputs.values())[0] if agent_outputs else None
    
    def get_coordination_stats(self) -> Dict[str, Any]:
        """Get coordination statistics"""
        return {
            'active_sessions': len(self.protocol.active_sessions),
            'total_handoffs': len(self.handoff_history),
            'handoffs_by_reason': self._count_handoffs_by_reason(),
            'conflicts_detected': len(self.conflict_resolver.conflict_history)
        }
    
    def _count_handoffs_by_reason(self) -> Dict[str, int]:
        """Count handoffs by reason"""
        counts = {}
        
        for handoff in self.handoff_history:
            reason = handoff.reason.value
            counts[reason] = counts.get(reason, 0) + 1
        
        return counts
