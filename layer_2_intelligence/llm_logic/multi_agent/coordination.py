"""
Agent Coordination
==================

Coordination mechanisms: voting, consensus, delegation.
"""

from typing import Dict, List, Optional, Any, Set, Callable
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime
import uuid


class VoteType(Enum):
    """Types of voting"""
    MAJORITY = "majority"  # Simple majority
    PLURALITY = "plurality"  # Most votes wins
    UNANIMOUS = "unanimous"  # All agree
    WEIGHTED = "weighted"  # Weighted by importance
    RANKED_CHOICE = "ranked_choice"  # Ranked preferences


class ConsensusAlgorithm(Enum):
    """Consensus algorithms"""
    RAFT = "raft"  # Leader-based
    PAXOS = "paxos"  # Proposal-based
    PBFT = "pbft"  # Byzantine fault tolerant
    POW = "pow"  # Proof of work
    POS = "pos"  # Proof of stake


class TaskStatus(Enum):
    """Task status"""
    PENDING = "pending"
    ASSIGNED = "assigned"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


@dataclass
class Task:
    """Task to be allocated"""
    task_id: str
    name: str
    description: str
    
    # Requirements
    required_capabilities: List[str] = field(default_factory=list)
    estimated_effort: float = 1.0
    
    # Priority
    priority: float = 1.0
    
    # Deadline
    deadline: Optional[datetime] = None
    
    # Dependencies
    depends_on: List[str] = field(default_factory=list)
    
    # Assignment
    assigned_to: Optional[str] = None
    assigned_at: Optional[datetime] = None
    
    # Status
    status: TaskStatus = TaskStatus.PENDING
    progress: float = 0.0
    
    # Results
    result: Optional[Dict[str, Any]] = None
    
    # Metadata
    created_at: datetime = field(default_factory=datetime.now)
    
    def assign(self, agent_id: str):
        """Assign task to agent"""
        self.assigned_to = agent_id
        self.assigned_at = datetime.now()
        self.status = TaskStatus.ASSIGNED
    
    def start(self):
        """Start task execution"""
        self.status = TaskStatus.IN_PROGRESS
    
    def complete(self, result: Dict[str, Any]):
        """Complete task"""
        self.status = TaskStatus.COMPLETED
        self.progress = 1.0
        self.result = result
    
    def fail(self, reason: str):
        """Mark task as failed"""
        self.status = TaskStatus.FAILED
        self.result = {'error': reason}


class VotingSystem:
    """
    Voting system for multi-agent decisions
    
    Supports multiple voting types
    """
    
    def __init__(self, vote_type: VoteType = VoteType.MAJORITY):
        self.vote_type = vote_type
        
        # Polls
        self.polls: Dict[str, Dict[str, Any]] = {}
        
        # Statistics
        self.total_polls = 0
    
    def create_poll(
        self,
        poll_id: str,
        question: str,
        options: List[str],
        eligible_voters: Set[str]
    ) -> Dict[str, Any]:
        """Create voting poll"""
        poll = {
            'poll_id': poll_id,
            'question': question,
            'options': options,
            'eligible_voters': eligible_voters,
            'votes': {},  # {agent_id: vote}
            'weights': {},  # {agent_id: weight} for weighted voting
            'created_at': datetime.now(),
            'is_open': True
        }
        
        self.polls[poll_id] = poll
        self.total_polls += 1
        
        return poll
    
    def cast_vote(
        self,
        poll_id: str,
        agent_id: str,
        vote: Any,  # Can be option, ranking, etc.
        weight: float = 1.0
    ) -> bool:
        """Cast vote in poll"""
        if poll_id not in self.polls:
            return False
        
        poll = self.polls[poll_id]
        
        # Check if poll is open
        if not poll['is_open']:
            return False
        
        # Check if agent is eligible
        if agent_id not in poll['eligible_voters']:
            return False
        
        # Record vote
        poll['votes'][agent_id] = vote
        poll['weights'][agent_id] = weight
        
        return True
    
    def close_poll(self, poll_id: str):
        """Close poll"""
        if poll_id in self.polls:
            self.polls[poll_id]['is_open'] = False
    
    def get_result(self, poll_id: str) -> Optional[Dict[str, Any]]:
        """Get poll result"""
        if poll_id not in self.polls:
            return None
        
        poll = self.polls[poll_id]
        votes = poll['votes']
        
        if not votes:
            return {'winner': None, 'reason': 'No votes cast'}
        
        # Calculate result based on vote type
        if self.vote_type == VoteType.MAJORITY:
            return self._majority_vote(poll)
        elif self.vote_type == VoteType.PLURALITY:
            return self._plurality_vote(poll)
        elif self.vote_type == VoteType.UNANIMOUS:
            return self._unanimous_vote(poll)
        elif self.vote_type == VoteType.WEIGHTED:
            return self._weighted_vote(poll)
        
        return None
    
    def _majority_vote(self, poll: Dict[str, Any]) -> Dict[str, Any]:
        """Simple majority (>50%)"""
        votes = poll['votes']
        total_votes = len(votes)
        
        # Count votes per option
        counts = {}
        for vote in votes.values():
            counts[vote] = counts.get(vote, 0) + 1
        
        # Find winner
        max_count = max(counts.values())
        
        if max_count > total_votes / 2:
            winner = max(counts, key=counts.get)
            return {
                'winner': winner,
                'votes': max_count,
                'percentage': max_count / total_votes,
                'counts': counts
            }
        
        return {
            'winner': None,
            'reason': 'No majority',
            'counts': counts
        }
    
    def _plurality_vote(self, poll: Dict[str, Any]) -> Dict[str, Any]:
        """Most votes wins"""
        votes = poll['votes']
        
        # Count votes
        counts = {}
        for vote in votes.values():
            counts[vote] = counts.get(vote, 0) + 1
        
        winner = max(counts, key=counts.get)
        
        return {
            'winner': winner,
            'votes': counts[winner],
            'counts': counts
        }
    
    def _unanimous_vote(self, poll: Dict[str, Any]) -> Dict[str, Any]:
        """All votes must agree"""
        votes = poll['votes']
        
        unique_votes = set(votes.values())
        
        if len(unique_votes) == 1:
            winner = list(unique_votes)[0]
            return {
                'winner': winner,
                'unanimous': True
            }
        
        return {
            'winner': None,
            'reason': 'Not unanimous',
            'unique_votes': len(unique_votes)
        }
    
    def _weighted_vote(self, poll: Dict[str, Any]) -> Dict[str, Any]:
        """Weighted voting"""
        votes = poll['votes']
        weights = poll['weights']
        
        # Calculate weighted counts
        weighted_counts = {}
        for agent_id, vote in votes.items():
            weight = weights.get(agent_id, 1.0)
            weighted_counts[vote] = weighted_counts.get(vote, 0.0) + weight
        
        winner = max(weighted_counts, key=weighted_counts.get)
        
        return {
            'winner': winner,
            'weighted_score': weighted_counts[winner],
            'weighted_counts': weighted_counts
        }


class ConsensusBuilder:
    """
    Consensus building for multi-agent agreement
    
    Uses consensus algorithms
    """
    
    def __init__(self, algorithm: ConsensusAlgorithm = ConsensusAlgorithm.RAFT):
        self.algorithm = algorithm
        
        # Proposals
        self.proposals: Dict[str, Dict[str, Any]] = {}
        
        # Leader (for leader-based algorithms)
        self.leader: Optional[str] = None
        
        # Statistics
        self.total_proposals = 0
        self.consensus_reached = 0
    
    def propose(
        self,
        proposal_id: str,
        proposer: str,
        proposal: Dict[str, Any],
        participants: Set[str]
    ) -> Dict[str, Any]:
        """Submit proposal for consensus"""
        proposal_data = {
            'proposal_id': proposal_id,
            'proposer': proposer,
            'proposal': proposal,
            'participants': participants,
            'approvals': set(),
            'rejections': set(),
            'status': 'pending',
            'created_at': datetime.now()
        }
        
        self.proposals[proposal_id] = proposal_data
        self.total_proposals += 1
        
        return proposal_data
    
    def approve(self, proposal_id: str, agent_id: str):
        """Approve proposal"""
        if proposal_id in self.proposals:
            self.proposals[proposal_id]['approvals'].add(agent_id)
            self._check_consensus(proposal_id)
    
    def reject(self, proposal_id: str, agent_id: str):
        """Reject proposal"""
        if proposal_id in self.proposals:
            self.proposals[proposal_id]['rejections'].add(agent_id)
            self._check_consensus(proposal_id)
    
    def _check_consensus(self, proposal_id: str):
        """Check if consensus is reached"""
        proposal = self.proposals[proposal_id]
        
        participants = proposal['participants']
        approvals = proposal['approvals']
        rejections = proposal['rejections']
        
        # Simple majority for now
        if len(approvals) > len(participants) / 2:
            proposal['status'] = 'accepted'
            self.consensus_reached += 1
        elif len(rejections) > len(participants) / 2:
            proposal['status'] = 'rejected'
    
    def get_status(self, proposal_id: str) -> Optional[str]:
        """Get proposal status"""
        if proposal_id in self.proposals:
            return self.proposals[proposal_id]['status']
        return None


class DelegationManager:
    """
    Manage task delegation between agents
    
    Hierarchical and peer delegation
    """
    
    def __init__(self):
        # Delegations
        self.delegations: Dict[str, Dict[str, Any]] = {}
        
        # Authority levels
        self.authority: Dict[str, int] = {}  # {agent_id: level}
        
        # Statistics
        self.total_delegations = 0
    
    def set_authority(self, agent_id: str, level: int):
        """Set authority level for agent"""
        self.authority[agent_id] = level
    
    def can_delegate_to(
        self,
        delegator: str,
        delegate: str
    ) -> bool:
        """Check if delegator can delegate to delegate"""
        delegator_level = self.authority.get(delegator, 0)
        delegate_level = self.authority.get(delegate, 0)
        
        # Can delegate to equal or lower authority
        return delegator_level >= delegate_level
    
    def delegate_task(
        self,
        task: Task,
        delegator: str,
        delegate: str,
        instructions: Optional[str] = None
    ) -> Optional[str]:
        """Delegate task"""
        if not self.can_delegate_to(delegator, delegate):
            return None
        
        delegation_id = f"delegation_{uuid.uuid4().hex[:8]}"
        
        delegation = {
            'delegation_id': delegation_id,
            'task': task,
            'delegator': delegator,
            'delegate': delegate,
            'instructions': instructions,
            'delegated_at': datetime.now(),
            'status': 'active'
        }
        
        self.delegations[delegation_id] = delegation
        self.total_delegations += 1
        
        # Assign task
        task.assign(delegate)
        
        return delegation_id
    
    def complete_delegation(self, delegation_id: str, result: Dict[str, Any]):
        """Complete delegated task"""
        if delegation_id in self.delegations:
            delegation = self.delegations[delegation_id]
            delegation['status'] = 'completed'
            delegation['result'] = result
            delegation['completed_at'] = datetime.now()
            
            # Mark task as complete
            delegation['task'].complete(result)


class CoordinationMechanism:
    """
    Multi-agent coordination system
    
    Combines voting, consensus, and delegation
    """
    
    def __init__(self):
        self.voting = VotingSystem()
        self.consensus = ConsensusBuilder()
        self.delegation = DelegationManager()
        
        # Statistics
        self.stats = {
            'total_votes': 0,
            'total_proposals': 0,
            'total_delegations': 0
        }
    
    def vote(
        self,
        poll_id: str,
        question: str,
        options: List[str],
        voters: Set[str]
    ) -> str:
        """Create voting poll"""
        self.voting.create_poll(poll_id, question, options, voters)
        self.stats['total_votes'] += 1
        return poll_id
    
    def build_consensus(
        self,
        proposal_id: str,
        proposer: str,
        proposal: Dict[str, Any],
        participants: Set[str]
    ) -> str:
        """Build consensus on proposal"""
        self.consensus.propose(proposal_id, proposer, proposal, participants)
        self.stats['total_proposals'] += 1
        return proposal_id
    
    def delegate(
        self,
        task: Task,
        from_agent: str,
        to_agent: str,
        **kwargs
    ) -> Optional[str]:
        """Delegate task"""
        delegation_id = self.delegation.delegate_task(
            task, from_agent, to_agent, **kwargs
        )
        
        if delegation_id:
            self.stats['total_delegations'] += 1
        
        return delegation_id
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get coordination statistics"""
        return {
            **self.stats,
            'voting': {
                'total_polls': self.voting.total_polls
            },
            'consensus': {
                'total_proposals': self.consensus.total_proposals,
                'consensus_reached': self.consensus.consensus_reached
            },
            'delegation': {
                'total_delegations': self.delegation.total_delegations
            }
        }
