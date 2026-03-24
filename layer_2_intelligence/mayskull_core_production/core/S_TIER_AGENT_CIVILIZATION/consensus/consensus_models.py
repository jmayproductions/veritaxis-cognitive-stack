# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AGENT_CIVILIZATION - Consensus Models
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Set
import uuid


class ConsensusPhase(str, Enum):
    """Phases of consensus process."""
    PROPOSAL = "proposal"
    DISCUSSION = "discussion"
    VOTING = "voting"
    TALLYING = "tallying"
    RATIFICATION = "ratification"
    COMPLETED = "completed"
    FAILED = "failed"
    EXPIRED = "expired"


class ConsensusType(str, Enum):
    """Types of consensus processes."""
    ADVISORY = "advisory"
    BINDING = "binding"
    OPERATIONAL = "operational"
    CONSTITUTIONAL = "constitutional"
    EMERGENCY = "emergency"


@dataclass
class ConsensusState:
    """State of a consensus process."""
    state_id: str
    phase: ConsensusPhase
    participants: Set[str]
    votes: Dict[str, str]  # participant_id -> vote
    proposal: str
    discussion_log: List[Dict[str, Any]]
    started_at: datetime
    updated_at: datetime
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ConsensusProcess:
    """A consensus process."""
    process_id: str
    title: str
    description: str
    consensus_type: ConsensusType
    proposer: str
    state: ConsensusState
    eligible_participants: Set[str]
    rule_id: Optional[str] = None
    deadline: Optional[datetime] = None
    result: Optional[str] = None
    created_at: datetime = field(default_factory=datetime.now)
    metadata: Dict[str, Any] = field(default_factory=dict)


class ConsensusModel:
    """
    Consensus process model.
    
    Provides:
    - Process lifecycle
    - State management
    - Phase transitions
    """
    
    def __init__(self):
        self._processes: Dict[str, ConsensusProcess] = {}
        self._phase_transitions: Dict[ConsensusPhase, List[ConsensusPhase]] = {
            ConsensusPhase.PROPOSAL: [ConsensusPhase.DISCUSSION, ConsensusPhase.VOTING, ConsensusPhase.FAILED],
            ConsensusPhase.DISCUSSION: [ConsensusPhase.VOTING, ConsensusPhase.FAILED],
            ConsensusPhase.VOTING: [ConsensusPhase.TALLYING, ConsensusPhase.FAILED, ConsensusPhase.EXPIRED],
            ConsensusPhase.TALLYING: [ConsensusPhase.RATIFICATION, ConsensusPhase.FAILED],
            ConsensusPhase.RATIFICATION: [ConsensusPhase.COMPLETED, ConsensusPhase.FAILED],
        }
    
    def create_process(
        self,
        title: str,
        description: str,
        proposer: str,
        eligible_participants: List[str],
        consensus_type: ConsensusType = ConsensusType.BINDING,
        deadline: Optional[datetime] = None,
        rule_id: Optional[str] = None,
    ) -> ConsensusProcess:
        """Create a consensus process."""
        now = datetime.now()
        
        state = ConsensusState(
            state_id=str(uuid.uuid4()),
            phase=ConsensusPhase.PROPOSAL,
            participants=set(),
            votes={},
            proposal=description,
            discussion_log=[],
            started_at=now,
            updated_at=now,
        )
        
        process = ConsensusProcess(
            process_id=str(uuid.uuid4()),
            title=title,
            description=description,
            consensus_type=consensus_type,
            proposer=proposer,
            state=state,
            eligible_participants=set(eligible_participants),
            rule_id=rule_id,
            deadline=deadline,
        )
        
        self._processes[process.process_id] = process
        return process
    
    def transition_phase(
        self,
        process_id: str,
        new_phase: ConsensusPhase,
    ) -> bool:
        """Transition to a new phase."""
        if process_id not in self._processes:
            return False
        
        process = self._processes[process_id]
        current_phase = process.state.phase
        
        # Check valid transition
        valid_transitions = self._phase_transitions.get(current_phase, [])
        if new_phase not in valid_transitions:
            return False
        
        process.state.phase = new_phase
        process.state.updated_at = datetime.now()
        
        return True
    
    def add_participant(
        self,
        process_id: str,
        participant_id: str,
    ) -> bool:
        """Add a participant to the process."""
        if process_id not in self._processes:
            return False
        
        process = self._processes[process_id]
        
        if participant_id not in process.eligible_participants:
            return False
        
        process.state.participants.add(participant_id)
        process.state.updated_at = datetime.now()
        
        return True
    
    def add_discussion(
        self,
        process_id: str,
        participant_id: str,
        content: str,
    ) -> bool:
        """Add a discussion entry."""
        if process_id not in self._processes:
            return False
        
        process = self._processes[process_id]
        
        if process.state.phase != ConsensusPhase.DISCUSSION:
            return False
        
        entry = {
            "participant_id": participant_id,
            "content": content,
            "timestamp": datetime.now().isoformat(),
        }
        
        process.state.discussion_log.append(entry)
        process.state.updated_at = datetime.now()
        
        return True
    
    def cast_vote(
        self,
        process_id: str,
        participant_id: str,
        vote: str,
    ) -> bool:
        """Cast a vote in the process."""
        if process_id not in self._processes:
            return False
        
        process = self._processes[process_id]
        
        if process.state.phase != ConsensusPhase.VOTING:
            return False
        
        if participant_id not in process.eligible_participants:
            return False
        
        process.state.votes[participant_id] = vote
        process.state.participants.add(participant_id)
        process.state.updated_at = datetime.now()
        
        return True
    
    def finalize(
        self,
        process_id: str,
        result: str,
    ) -> bool:
        """Finalize the consensus process."""
        if process_id not in self._processes:
            return False
        
        process = self._processes[process_id]
        process.result = result
        
        if result == "PASSED":
            process.state.phase = ConsensusPhase.COMPLETED
        else:
            process.state.phase = ConsensusPhase.FAILED
        
        process.state.updated_at = datetime.now()
        
        return True
    
    def get_vote_counts(self, process_id: str) -> Dict[str, int]:
        """Get vote counts for a process."""
        if process_id not in self._processes:
            return {}
        
        process = self._processes[process_id]
        counts: Dict[str, int] = {}
        
        for vote in process.state.votes.values():
            counts[vote] = counts.get(vote, 0) + 1
        
        return counts
    
    def get_process(self, process_id: str) -> Optional[ConsensusProcess]:
        """Get a process by ID."""
        return self._processes.get(process_id)
    
    def get_active_processes(self) -> List[ConsensusProcess]:
        """Get all active processes."""
        terminal_phases = {ConsensusPhase.COMPLETED, ConsensusPhase.FAILED, ConsensusPhase.EXPIRED}
        return [
            p for p in self._processes.values()
            if p.state.phase not in terminal_phases
        ]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get consensus model statistics."""
        by_phase = {}
        by_type = {}
        
        for process in self._processes.values():
            by_phase[process.state.phase.value] = by_phase.get(process.state.phase.value, 0) + 1
            by_type[process.consensus_type.value] = by_type.get(process.consensus_type.value, 0) + 1
        
        return {
            "total_processes": len(self._processes),
            "active": len(self.get_active_processes()),
            "by_phase": by_phase,
            "by_type": by_type,
        }
