# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AI_GOVERNANCE_CORE - Open System Governance Model
# ═══════════════════════════════════════════════════════════════════════════════

"""
Open system governance model.

Community-driven and open source governance.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Set


class ConsensusMechanism(Enum):
    """Consensus mechanisms."""
    SIMPLE_MAJORITY = "simple_majority"
    SUPERMAJORITY = "supermajority"
    UNANIMOUS = "unanimous"
    ROUGH_CONSENSUS = "rough_consensus"
    LAZY_CONSENSUS = "lazy_consensus"
    BENEVOLENT_DICTATOR = "benevolent_dictator"


class ContributorRole(Enum):
    """Contributor roles."""
    OBSERVER = "observer"
    CONTRIBUTOR = "contributor"
    COMMITTER = "committer"
    MAINTAINER = "maintainer"
    CORE_TEAM = "core_team"
    BDFL = "bdfl"


@dataclass
class CommunityGovernance:
    """Community governance definition."""
    id: str
    name: str
    consensus: ConsensusMechanism
    roles: List[ContributorRole]
    voting_threshold: float
    decision_timeout_days: int


@dataclass
class Proposal:
    """Community proposal."""
    id: str
    title: str
    description: str
    proposer: str
    category: str
    status: str
    votes_for: Set[str] = field(default_factory=set)
    votes_against: Set[str] = field(default_factory=set)
    created: datetime = field(default_factory=datetime.now)
    deadline: Optional[datetime] = None


class OpenSystemGovernance:
    """
    Open system governance model.
    
    Implements community-driven governance.
    """
    
    def __init__(self):
        self._governance: Optional[CommunityGovernance] = None
        self._members: Dict[str, Dict[str, Any]] = {}
        self._proposals: Dict[str, Proposal] = {}
        self._decisions: List[Dict[str, Any]] = []
        
        # Initialize default governance
        self._init_defaults()
        
        # Statistics
        self._stats = {
            "members": 0,
            "proposals": 0,
            "passed": 0,
            "rejected": 0,
        }
    
    def _init_defaults(self) -> None:
        """Initialize default open governance."""
        self._governance = CommunityGovernance(
            id="default",
            name="Community Governance",
            consensus=ConsensusMechanism.ROUGH_CONSENSUS,
            roles=list(ContributorRole),
            voting_threshold=0.66,
            decision_timeout_days=14,
        )
    
    def set_governance(self, governance: CommunityGovernance) -> None:
        """Set governance model."""
        self._governance = governance
    
    def add_member(
        self,
        member_id: str,
        name: str,
        role: ContributorRole,
        joined: Optional[datetime] = None,
    ) -> None:
        """Add community member."""
        self._members[member_id] = {
            "name": name,
            "role": role,
            "joined": (joined or datetime.now()).isoformat(),
            "contributions": 0,
            "votes_cast": 0,
        }
        self._stats["members"] += 1
    
    def update_role(
        self,
        member_id: str,
        new_role: ContributorRole,
        reason: str,
    ) -> bool:
        """Update member role."""
        if member_id not in self._members:
            return False
        
        self._members[member_id]["role"] = new_role
        self._members[member_id]["role_updated"] = datetime.now().isoformat()
        
        return True
    
    def create_proposal(
        self,
        title: str,
        description: str,
        proposer: str,
        category: str = "general",
    ) -> Proposal:
        """Create community proposal."""
        from datetime import timedelta
        
        proposal_id = f"PROP-{len(self._proposals) + 1:06d}"
        deadline = datetime.now() + timedelta(days=self._governance.decision_timeout_days)
        
        proposal = Proposal(
            id=proposal_id,
            title=title,
            description=description,
            proposer=proposer,
            category=category,
            status="open",
            deadline=deadline,
        )
        
        self._proposals[proposal_id] = proposal
        self._stats["proposals"] += 1
        
        return proposal
    
    def vote(
        self,
        proposal_id: str,
        voter: str,
        in_favor: bool,
    ) -> Dict[str, Any]:
        """Cast vote on proposal."""
        if proposal_id not in self._proposals:
            return {"error": "Proposal not found"}
        
        proposal = self._proposals[proposal_id]
        
        if proposal.status != "open":
            return {"error": "Voting closed"}
        
        # Check voter eligibility
        if voter not in self._members:
            return {"error": "Not a member"}
        
        member = self._members[voter]
        role = member["role"]
        
        if role == ContributorRole.OBSERVER:
            return {"error": "Observers cannot vote"}
        
        # Remove any existing vote
        proposal.votes_for.discard(voter)
        proposal.votes_against.discard(voter)
        
        # Cast vote
        if in_favor:
            proposal.votes_for.add(voter)
        else:
            proposal.votes_against.add(voter)
        
        member["votes_cast"] += 1
        
        return {
            "voted": True,
            "proposal_id": proposal_id,
            "vote": "for" if in_favor else "against",
            "current_tally": {
                "for": len(proposal.votes_for),
                "against": len(proposal.votes_against),
            },
        }
    
    def check_consensus(
        self,
        proposal_id: str,
    ) -> Dict[str, Any]:
        """Check if consensus is reached."""
        if proposal_id not in self._proposals:
            return {"error": "Proposal not found"}
        
        proposal = self._proposals[proposal_id]
        mechanism = self._governance.consensus
        threshold = self._governance.voting_threshold
        
        eligible_voters = len([
            m for m in self._members.values()
            if m["role"] != ContributorRole.OBSERVER
        ])
        
        votes_for = len(proposal.votes_for)
        votes_against = len(proposal.votes_against)
        total_votes = votes_for + votes_against
        
        result = {
            "proposal_id": proposal_id,
            "mechanism": mechanism.value,
            "votes_for": votes_for,
            "votes_against": votes_against,
            "eligible_voters": eligible_voters,
            "participation": total_votes / eligible_voters if eligible_voters else 0,
        }
        
        # Apply consensus mechanism
        if mechanism == ConsensusMechanism.SIMPLE_MAJORITY:
            result["passed"] = votes_for > votes_against
            result["threshold_met"] = True
            
        elif mechanism == ConsensusMechanism.SUPERMAJORITY:
            result["passed"] = votes_for / total_votes >= threshold if total_votes else False
            result["threshold_met"] = result["passed"]
            
        elif mechanism == ConsensusMechanism.UNANIMOUS:
            result["passed"] = votes_against == 0 and votes_for > 0
            result["threshold_met"] = result["passed"]
            
        elif mechanism == ConsensusMechanism.ROUGH_CONSENSUS:
            # Strong majority with no significant opposition
            result["passed"] = (
                votes_for / total_votes >= 0.7 if total_votes else False
            ) and votes_against <= 3
            result["threshold_met"] = result["passed"]
            
        elif mechanism == ConsensusMechanism.LAZY_CONSENSUS:
            # Passes if no objections after timeout
            if proposal.deadline and datetime.now() > proposal.deadline:
                result["passed"] = votes_against == 0
            else:
                result["passed"] = False
                result["pending_deadline"] = proposal.deadline.isoformat() if proposal.deadline else None
            result["threshold_met"] = result["passed"]
            
        elif mechanism == ConsensusMechanism.BENEVOLENT_DICTATOR:
            # BDFL makes final call
            bdfl_members = [
                m_id for m_id, m in self._members.items()
                if m["role"] == ContributorRole.BDFL
            ]
            result["passed"] = any(
                m_id in proposal.votes_for for m_id in bdfl_members
            )
            result["threshold_met"] = True
        
        return result
    
    def finalize_proposal(
        self,
        proposal_id: str,
    ) -> Dict[str, Any]:
        """Finalize proposal decision."""
        consensus = self.check_consensus(proposal_id)
        
        if "error" in consensus:
            return consensus
        
        proposal = self._proposals[proposal_id]
        
        if consensus.get("passed"):
            proposal.status = "passed"
            self._stats["passed"] += 1
        else:
            proposal.status = "rejected"
            self._stats["rejected"] += 1
        
        decision = {
            "proposal_id": proposal_id,
            "title": proposal.title,
            "outcome": proposal.status,
            "finalized": datetime.now().isoformat(),
            "consensus": consensus,
        }
        
        self._decisions.append(decision)
        
        return decision
    
    def get_member(self, member_id: str) -> Optional[Dict[str, Any]]:
        """Get member info."""
        return self._members.get(member_id)
    
    def get_open_proposals(self) -> List[Proposal]:
        """Get open proposals."""
        return [p for p in self._proposals.values() if p.status == "open"]
    
    def get_decisions(self, limit: int = 100) -> List[Dict[str, Any]]:
        """Get finalized decisions."""
        return self._decisions[-limit:]
    
    def get_governance_summary(self) -> Dict[str, Any]:
        """Get governance summary."""
        return {
            "model": self._governance.name if self._governance else None,
            "consensus": self._governance.consensus.value if self._governance else None,
            "threshold": self._governance.voting_threshold if self._governance else None,
            "roles": {
                r.value: len([
                    m for m in self._members.values()
                    if m["role"] == r
                ])
                for r in ContributorRole
            },
        }
    
    def get_stats(self) -> Dict[str, Any]:
        """Get open system governance statistics."""
        return {
            **self._stats,
            "pass_rate": (
                self._stats["passed"] / (self._stats["passed"] + self._stats["rejected"])
                if self._stats["passed"] + self._stats["rejected"] > 0
                else 0
            ),
            "open_proposals": len(self.get_open_proposals()),
        }
