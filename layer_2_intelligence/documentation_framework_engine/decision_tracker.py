"""
Decision Tracker Module
=======================

Tracks architectural decisions, assumptions, and decision rationale.
Maintains decision history and change impact analysis.

Author: JMAY Framework
Version: 1.0.0
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional, Any, Tuple
from pathlib import Path
from datetime import datetime
import json
import logging

logger = logging.getLogger(__name__)


class DecisionStatus(str, Enum):
    """Status of a decision."""
    PROPOSED = "proposed"
    ACCEPTED = "accepted"
    IMPLEMENTED = "implemented"
    SUPERSEDED = "superseded"
    REJECTED = "rejected"


class ImpactArea(str, Enum):
    """Areas affected by a decision."""
    ARCHITECTURE = "architecture"
    PERFORMANCE = "performance"
    SCALABILITY = "scalability"
    SECURITY = "security"
    MAINTAINABILITY = "maintainability"
    COST = "cost"
    TEAM = "team"


@dataclass
class Assumption:
    """An assumption about the system."""
    name: str
    description: str
    validation_method: str = ""
    verified: bool = False
    verified_date: Optional[str] = None
    risk_if_false: str = ""
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "description": self.description,
            "validation_method": self.validation_method,
            "verified": self.verified,
            "verified_date": self.verified_date,
            "risk_if_false": self.risk_if_false
        }


@dataclass
class Decision:
    """An architectural decision record (ADR)."""
    id: str  # e.g., "ADR-001"
    title: str
    status: DecisionStatus
    date: str
    context: str  # Why this decision needed
    decision: str  # What decision was made
    rationale: str  # Why this decision
    consequences: List[str] = field(default_factory=list)
    alternatives: List[str] = field(default_factory=list)
    assumptions: List[Assumption] = field(default_factory=list)
    impacted_areas: List[ImpactArea] = field(default_factory=list)
    supersedes: Optional[str] = None  # ADR it replaces
    superseded_by: Optional[str] = None  # ADR that replaces it
    implementation_date: Optional[str] = None
    owner: str = ""
    
    def __post_init__(self):
        """Validate decision."""
        if not self.id or len(self.id) > 20:
            raise ValueError(f"Invalid decision ID: {self.id}")
        if not self.title or len(self.title) > 200:
            raise ValueError(f"Invalid title: {self.title}")
        if not self.context or len(self.context) < 10:
            raise ValueError(f"Context too short: must describe why decision is needed")
        if not self.decision or len(self.decision) < 10:
            raise ValueError(f"Decision too short: must clearly state decision")
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "title": self.title,
            "status": self.status.value,
            "date": self.date,
            "context": self.context,
            "decision": self.decision,
            "rationale": self.rationale,
            "consequences": self.consequences,
            "alternatives": self.alternatives,
            "assumptions": [a.to_dict() for a in self.assumptions],
            "impacted_areas": [a.value for a in self.impacted_areas],
            "supersedes": self.supersedes,
            "superseded_by": self.superseded_by,
            "implementation_date": self.implementation_date,
            "owner": self.owner
        }


class DecisionTracker:
    """
    Tracks and documents architectural decisions.
    
    Example:
        tracker = DecisionTracker()
        
        decision = Decision(
            id="ADR-001",
            title="Use async/await for I/O operations",
            status=DecisionStatus.ACCEPTED,
            date="2024-01-10",
            context="System has high I/O load from multiple sources",
            decision="Adopt async/await pattern with asyncio",
            rationale="Better resource utilization and responsiveness",
            consequences=[
                "Code is more complex with async/await",
                "Requires careful error handling"
            ],
            assumptions=[
                Assumption("Python has mature async ecosystem", verified=True),
                Assumption("Team is familiar with async patterns", verified=False)
            ]
        )
        
        tracker.add_decision(decision)
        tracker.save("decisions.json")
    """
    
    def __init__(self, decisions_file: str = ""):
        """Initialize decision tracker."""
        self.decisions_file = Path(decisions_file) if decisions_file else Path("decisions.json")
        self.decisions: Dict[str, Decision] = {}
        
        # Load existing decisions if file exists
        if self.decisions_file.exists():
            self.load(str(self.decisions_file))
        
        logger.info(f"[OK] Decision tracker initialized ({len(self.decisions)} decisions)")
    
    def add_decision(self, decision: Decision):
        """
        Add a new decision.
        
        Args:
            decision: Decision instance
        """
        if not isinstance(decision, Decision):
            raise TypeError(f"Expected Decision, got {type(decision)}")
        
        if decision.id in self.decisions:
            logger.warning(f"[WARN] Decision {decision.id} already exists, updating")
        
        self.decisions[decision.id] = decision
        logger.info(f"[OK] Added decision: {decision.id} - {decision.title}")
    
    def get_decision(self, decision_id: str) -> Optional[Decision]:
        """Get a decision by ID."""
        return self.decisions.get(decision_id)
    
    def get_all_decisions(self) -> List[Decision]:
        """Get all decisions sorted by ID."""
        return sorted(self.decisions.values(), key=lambda d: d.id)
    
    def get_decisions_by_status(self, status: DecisionStatus) -> List[Decision]:
        """Get decisions by status."""
        return [d for d in self.decisions.values() if d.status == status]
    
    def get_decisions_by_area(self, area: ImpactArea) -> List[Decision]:
        """Get decisions affecting a particular area."""
        return [d for d in self.decisions.values() if area in d.impacted_areas]
    
    def get_active_decisions(self) -> List[Decision]:
        """Get all active decisions (not superseded or rejected)."""
        return [
            d for d in self.decisions.values() 
            if d.status not in [DecisionStatus.SUPERSEDED, DecisionStatus.REJECTED]
        ]
    
    def get_decision_chain(self, decision_id: str) -> List[Decision]:
        """
        Get chain of decisions (including superseding decisions).
        
        Args:
            decision_id: Starting decision ID
            
        Returns:
            Chain of decisions from original to latest
        """
        chain = []
        current_id = decision_id
        
        while current_id:
            decision = self.get_decision(current_id)
            if not decision:
                break
            
            chain.append(decision)
            current_id = decision.superseded_by
        
        return chain
    
    def get_unverified_assumptions(self) -> List[Tuple[str, Assumption]]:
        """
        Get all unverified assumptions across decisions.
        
        Returns:
            List of (decision_id, assumption) tuples
        """
        unverified = []
        
        for decision in self.decisions.values():
            for assumption in decision.assumptions:
                if not assumption.verified:
                    unverified.append((decision.id, assumption))
        
        return unverified
    
    def verify_assumption(self, decision_id: str, assumption_name: str) -> bool:
        """
        Mark an assumption as verified.
        
        Args:
            decision_id: ID of decision
            assumption_name: Name of assumption
            
        Returns:
            True if verified, False if not found
        """
        decision = self.get_decision(decision_id)
        if not decision:
            return False
        
        for assumption in decision.assumptions:
            if assumption.name == assumption_name:
                assumption.verified = True
                assumption.verified_date = datetime.utcnow().isoformat()
                logger.info(f"[OK] Verified assumption: {assumption_name}")
                return True
        
        return False
    
    def get_risk_analysis(self) -> Dict[str, Any]:
        """
        Analyze risks across all decisions.
        
        Returns:
            Risk analysis report
        """
        unverified_assumptions = self.get_unverified_assumptions()
        high_impact_decisions = [
            d for d in self.get_active_decisions()
            if len(d.impacted_areas) >= 2
        ]
        
        risks = []
        for decision_id, assumption in unverified_assumptions:
            if assumption.risk_if_false:
                risks.append({
                    "decision": decision_id,
                    "assumption": assumption.name,
                    "risk": assumption.risk_if_false,
                    "severity": "high" if len(assumption.risk_if_false) > 50 else "medium"
                })
        
        return {
            "total_decisions": len(self.decisions),
            "active_decisions": len(self.get_active_decisions()),
            "unverified_assumptions": len(unverified_assumptions),
            "high_impact_decisions": len(high_impact_decisions),
            "identified_risks": risks,
            "risk_count": len(risks)
        }
    
    def save(self, file_path: str = ""):
        """Save decisions to JSON file."""
        path = Path(file_path) if file_path else self.decisions_file
        
        data = {
            "decisions": [d.to_dict() for d in self.get_all_decisions()],
            "metadata": {
                "total": len(self.decisions),
                "saved": datetime.utcnow().isoformat(),
                "active": len(self.get_active_decisions())
            }
        }
        
        try:
            with open(path, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2)
            logger.info(f"[OK] Saved {len(self.decisions)} decisions to {path}")
        except Exception as e:
            logger.error(f"[ERROR] Failed to save decisions: {e}")
            raise
    
    def load(self, file_path: str) -> int:
        """
        Load decisions from JSON file.
        
        Args:
            file_path: Path to decisions JSON file
            
        Returns:
            Number of decisions loaded
        """
        path = Path(file_path)
        
        if not path.exists():
            logger.warning(f"[WARN] Decisions file not found: {file_path}")
            return 0
        
        try:
            with open(path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            decisions_data = data.get('decisions', [])
            
            for d_data in decisions_data:
                # Reconstruct assumptions
                assumptions = [
                    Assumption(**a) for a in d_data.get('assumptions', [])
                ]
                
                # Reconstruct impact areas
                impacted_areas = [
                    ImpactArea(a) for a in d_data.get('impacted_areas', [])
                ]
                
                decision = Decision(
                    id=d_data['id'],
                    title=d_data['title'],
                    status=DecisionStatus(d_data['status']),
                    date=d_data['date'],
                    context=d_data['context'],
                    decision=d_data['decision'],
                    rationale=d_data['rationale'],
                    consequences=d_data.get('consequences', []),
                    alternatives=d_data.get('alternatives', []),
                    assumptions=assumptions,
                    impacted_areas=impacted_areas,
                    supersedes=d_data.get('supersedes'),
                    superseded_by=d_data.get('superseded_by'),
                    implementation_date=d_data.get('implementation_date'),
                    owner=d_data.get('owner', '')
                )
                self.decisions[decision.id] = decision
            
            logger.info(f"[OK] Loaded {len(self.decisions)} decisions from {path.name}")
            return len(self.decisions)
        except Exception as e:
            logger.error(f"[ERROR] Failed to load decisions: {e}")
            raise
