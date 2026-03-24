"""
Agent Collaboration System

Multi-agent coordination and collaboration protocols.
"""

import asyncio
from datetime import datetime
from typing import Dict, List, Optional, Any, Set
from collections import defaultdict
import logging

from .schemas import (
    CollaborationSession,
    CollaborationMode,
    AgentMessage,
    ConsensusProposal,
)


class AgentCollaborationSystem:
    """
    Multi-agent coordination and collaboration.
    
    Features:
    - Collaboration sessions
    - Multiple modes (INDEPENDENT/COOPERATIVE/COMPETITIVE/HIERARCHICAL/CONSENSUS/SWARM)
    - Inter-agent messaging
    - Consensus protocols
    - Task delegation
    - Resource sharing
    - Conflict resolution
    - Coordination patterns
    
    Collaboration Modes:
    - INDEPENDENT: No coordination
    - COOPERATIVE: Agents help each other
    - COMPETITIVE: Agents compete for resources
    - HIERARCHICAL: Parent-child relationships
    - CONSENSUS: Democratic decision-making
    - SWARM: Emergent collective behavior
    
    Usage:
        collaboration = AgentCollaborationSystem()
        
        # Create session
        session = await collaboration.create_session(
            session_name="task_123_team",
            mode=CollaborationMode.COOPERATIVE,
            participants=["agent_1", "agent_2", "agent_3"],
        )
        
        # Send message
        await collaboration.send_message(
            session_id=session["session_id"],
            sender_id="agent_1",
            content={"type": "request", "task": "analyze_data"},
        )
        
        # Propose consensus
        await collaboration.propose_consensus(
            session_id=session["session_id"],
            proposer_id="agent_1",
            proposal={"decision": "use_model_gpt4"},
        )
    """
    
    def __init__(self):
        """Initialize collaboration system."""
        # Collaboration sessions
        self._sessions: Dict[str, CollaborationSession] = {}
        
        # Agent sessions mapping
        self._agent_sessions: Dict[str, Set[str]] = defaultdict(set)
        
        # Message queues
        self._message_queues: Dict[str, List[AgentMessage]] = defaultdict(list)
        
        # Consensus proposals
        self._consensus_proposals: Dict[str, ConsensusProposal] = {}
        
        # Statistics
        self._stats = {
            "total_sessions": 0,
            "active_sessions": 0,
            "messages_sent": 0,
            "consensus_proposals": 0,
            "consensus_reached": 0,
        }
        
        self._lock = asyncio.Lock()
        self._logger = logging.getLogger(__name__)
    
    async def create_session(
        self,
        session_name: str,
        mode: CollaborationMode,
        participants: List[str],
        leader_id: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Create collaboration session.
        
        Args:
            session_name: Session name
            mode: Collaboration mode
            participants: Agent IDs
            leader_id: Optional leader for hierarchical mode
            metadata: Optional metadata
            
        Returns:
            Session creation result
        """
        session_id = f"session_{len(self._sessions)}"
        
        session = CollaborationSession(
            session_id=session_id,
            session_name=session_name,
            mode=mode,
            participants=participants,
            leader_id=leader_id,
            created_at=datetime.utcnow(),
            active=True,
            metadata=metadata or {},
        )
        
        async with self._lock:
            self._sessions[session_id] = session
            
            # Add to agent sessions
            for agent_id in participants:
                self._agent_sessions[agent_id].add(session_id)
            
            # Update statistics
            self._stats["total_sessions"] += 1
            self._stats["active_sessions"] += 1
        
        self._logger.info(
            f"Created {mode.value} session {session_name} with "
            f"{len(participants)} participants"
        )
        
        return {
            "success": True,
            "session_id": session_id,
            "mode": mode.value,
            "participants": participants,
        }
    
    async def send_message(
        self,
        session_id: str,
        sender_id: str,
        content: Dict[str, Any],
        recipient_ids: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        """
        Send message in session.
        
        Args:
            session_id: Session identifier
            sender_id: Sender agent ID
            content: Message content
            recipient_ids: Optional specific recipients (None = broadcast)
            
        Returns:
            Send result
        """
        # Check session exists
        if session_id not in self._sessions:
            return {
                "success": False,
                "reason": "Session not found",
            }
        
        session = self._sessions[session_id]
        
        # Check sender is participant
        if sender_id not in session.participants:
            return {
                "success": False,
                "reason": "Sender not in session",
            }
        
        # Create message
        message_id = f"msg_{session_id}_{len(self._message_queues[session_id])}"
        message = AgentMessage(
            message_id=message_id,
            session_id=session_id,
            sender_id=sender_id,
            recipient_ids=recipient_ids or session.participants,
            content=content,
            timestamp=datetime.utcnow(),
        )
        
        async with self._lock:
            self._message_queues[session_id].append(message)
            self._stats["messages_sent"] += 1
        
        return {
            "success": True,
            "message_id": message_id,
        }
    
    async def receive_messages(
        self,
        session_id: str,
        agent_id: str,
        since: Optional[datetime] = None,
    ) -> List[AgentMessage]:
        """
        Receive messages for agent.
        
        Args:
            session_id: Session identifier
            agent_id: Agent identifier
            since: Optional timestamp filter
            
        Returns:
            List of messages
        """
        messages = self._message_queues.get(session_id, [])
        
        # Filter for this agent
        agent_messages = [
            msg for msg in messages
            if agent_id in msg.recipient_ids
        ]
        
        # Filter by timestamp
        if since:
            agent_messages = [
                msg for msg in agent_messages
                if msg.timestamp > since
            ]
        
        return agent_messages
    
    async def propose_consensus(
        self,
        session_id: str,
        proposer_id: str,
        proposal: Dict[str, Any],
        required_votes: Optional[int] = None,
    ) -> Dict[str, Any]:
        """
        Propose consensus decision.
        
        Args:
            session_id: Session identifier
            proposer_id: Proposer agent ID
            proposal: Proposal content
            required_votes: Required votes (default: majority)
            
        Returns:
            Proposal result
        """
        # Check session exists
        if session_id not in self._sessions:
            return {
                "success": False,
                "reason": "Session not found",
            }
        
        session = self._sessions[session_id]
        
        # Check mode supports consensus
        if session.mode not in [CollaborationMode.CONSENSUS, CollaborationMode.COOPERATIVE]:
            return {
                "success": False,
                "reason": "Session mode does not support consensus",
            }
        
        # Calculate required votes
        if required_votes is None:
            required_votes = (len(session.participants) // 2) + 1
        
        proposal_id = f"prop_{session_id}_{len(self._consensus_proposals)}"
        
        consensus_proposal = ConsensusProposal(
            proposal_id=proposal_id,
            session_id=session_id,
            proposer_id=proposer_id,
            proposal=proposal,
            votes_for=[],
            votes_against=[],
            required_votes=required_votes,
            status="pending",
            created_at=datetime.utcnow(),
        )
        
        async with self._lock:
            self._consensus_proposals[proposal_id] = consensus_proposal
            self._stats["consensus_proposals"] += 1
        
        self._logger.info(
            f"Consensus proposal created: {proposal_id} by {proposer_id}"
        )
        
        return {
            "success": True,
            "proposal_id": proposal_id,
            "required_votes": required_votes,
        }
    
    async def vote(
        self,
        proposal_id: str,
        voter_id: str,
        vote: bool,
    ) -> Dict[str, Any]:
        """
        Vote on consensus proposal.
        
        Args:
            proposal_id: Proposal identifier
            voter_id: Voter agent ID
            vote: True for yes, False for no
            
        Returns:
            Vote result
        """
        # Check proposal exists
        if proposal_id not in self._consensus_proposals:
            return {
                "success": False,
                "reason": "Proposal not found",
            }
        
        proposal = self._consensus_proposals[proposal_id]
        
        # Check voter is participant
        session = self._sessions[proposal.session_id]
        if voter_id not in session.participants:
            return {
                "success": False,
                "reason": "Voter not in session",
            }
        
        # Check not already voted
        if voter_id in proposal.votes_for or voter_id in proposal.votes_against:
            return {
                "success": False,
                "reason": "Already voted",
            }
        
        async with self._lock:
            # Record vote
            if vote:
                proposal.votes_for.append(voter_id)
            else:
                proposal.votes_against.append(voter_id)
            
            # Check if consensus reached
            if len(proposal.votes_for) >= proposal.required_votes:
                proposal.status = "approved"
                self._stats["consensus_reached"] += 1
            elif len(proposal.votes_against) > (len(session.participants) - proposal.required_votes):
                proposal.status = "rejected"
        
        return {
            "success": True,
            "proposal_id": proposal_id,
            "status": proposal.status,
            "votes_for": len(proposal.votes_for),
            "votes_against": len(proposal.votes_against),
        }
    
    async def delegate_task(
        self,
        session_id: str,
        from_agent: str,
        to_agent: str,
        task: Dict[str, Any],
    ) -> Dict[str, Any]:
        """
        Delegate task to another agent.
        
        Args:
            session_id: Session identifier
            from_agent: Delegating agent ID
            to_agent: Receiving agent ID
            task: Task description
            
        Returns:
            Delegation result
        """
        # Send task as message
        result = await self.send_message(
            session_id=session_id,
            sender_id=from_agent,
            content={
                "type": "task_delegation",
                "task": task,
            },
            recipient_ids=[to_agent],
        )
        
        if result["success"]:
            self._logger.info(
                f"Task delegated from {from_agent} to {to_agent} in {session_id}"
            )
        
        return result
    
    async def close_session(
        self,
        session_id: str,
    ) -> Dict[str, Any]:
        """
        Close collaboration session.
        
        Args:
            session_id: Session identifier
            
        Returns:
            Close result
        """
        if session_id not in self._sessions:
            return {
                "success": False,
                "reason": "Session not found",
            }
        
        session = self._sessions[session_id]
        
        async with self._lock:
            session.active = False
            
            # Remove from agent sessions
            for agent_id in session.participants:
                self._agent_sessions[agent_id].discard(session_id)
            
            # Update statistics
            self._stats["active_sessions"] -= 1
        
        self._logger.info(f"Closed session {session_id}")
        
        return {
            "success": True,
            "session_id": session_id,
        }
    
    async def get_session(
        self,
        session_id: str,
    ) -> Optional[CollaborationSession]:
        """
        Get collaboration session.
        
        Args:
            session_id: Session identifier
            
        Returns:
            Session or None
        """
        return self._sessions.get(session_id)
    
    async def get_agent_sessions(
        self,
        agent_id: str,
    ) -> List[CollaborationSession]:
        """
        Get sessions for agent.
        
        Args:
            agent_id: Agent identifier
            
        Returns:
            List of sessions
        """
        session_ids = self._agent_sessions.get(agent_id, set())
        return [self._sessions[sid] for sid in session_ids if sid in self._sessions]
    
    async def get_statistics(self) -> Dict[str, Any]:
        """Get collaboration statistics."""
        async with self._lock:
            stats = dict(self._stats)
            
            # Add consensus success rate
            if stats["consensus_proposals"] > 0:
                stats["consensus_success_rate"] = (
                    stats["consensus_reached"] / stats["consensus_proposals"]
                )
            
            return stats
