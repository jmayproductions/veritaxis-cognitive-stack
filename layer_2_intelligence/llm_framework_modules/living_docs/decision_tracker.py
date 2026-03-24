"""
Decision Tracker Module

Tracks and documents architectural decisions:
- ADRs (Architecture Decision Records)
- Design choices and rationale
- Tradeoffs and alternatives considered
- Decision history and evolution
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Dict, List, Optional, Any, Set
import json


class DecisionStatus(Enum):
    """Status of a decision"""
    PROPOSED = "proposed"
    ACCEPTED = "accepted"
    REJECTED = "rejected"
    DEPRECATED = "deprecated"
    SUPERSEDED = "superseded"


class DecisionImpact(Enum):
    """Impact level of a decision"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


@dataclass
class Decision:
    """An architectural or design decision"""
    id: str
    title: str
    status: DecisionStatus
    context: str
    decision: str
    consequences: str
    impact: DecisionImpact = DecisionImpact.MEDIUM
    alternatives: List[str] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.now)
    decided_at: Optional[datetime] = None
    superseded_by: Optional[str] = None
    tags: Set[str] = field(default_factory=set)
    stakeholders: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            "id": self.id,
            "title": self.title,
            "status": self.status.value,
            "context": self.context,
            "decision": self.decision,
            "consequences": self.consequences,
            "impact": self.impact.value,
            "alternatives": self.alternatives,
            "created_at": self.created_at.isoformat(),
            "decided_at": self.decided_at.isoformat() if self.decided_at else None,
            "superseded_by": self.superseded_by,
            "tags": list(self.tags),
            "stakeholders": self.stakeholders,
            "metadata": self.metadata,
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Decision':
        """Create from dictionary"""
        return cls(
            id=data["id"],
            title=data["title"],
            status=DecisionStatus(data["status"]),
            context=data["context"],
            decision=data["decision"],
            consequences=data["consequences"],
            impact=DecisionImpact(data.get("impact", "medium")),
            alternatives=data.get("alternatives", []),
            created_at=datetime.fromisoformat(data["created_at"]),
            decided_at=datetime.fromisoformat(data["decided_at"]) if data.get("decided_at") else None,
            superseded_by=data.get("superseded_by"),
            tags=set(data.get("tags", [])),
            stakeholders=data.get("stakeholders", []),
            metadata=data.get("metadata", {}),
        )


class DecisionTracker:
    """
    Tracks architectural and design decisions
    
    Manages:
    - Decision records (ADRs)
    - Decision status and evolution
    - Impact analysis
    - Decision relationships
    
    Supports:
    - ADR format (standard Architecture Decision Record)
    - Custom decision formats
    - Decision history tracking
    - Impact assessment
    """
    
    def __init__(self):
        """Initialize decision tracker"""
        self.decisions: Dict[str, Decision] = {}
        
    def add_decision(
        self,
        id: str,
        title: str,
        context: str,
        decision: str,
        consequences: str,
        status: DecisionStatus = DecisionStatus.PROPOSED,
        impact: DecisionImpact = DecisionImpact.MEDIUM,
        alternatives: Optional[List[str]] = None,
        tags: Optional[Set[str]] = None,
    ) -> Decision:
        """
        Add a new decision
        
        Args:
            id: Unique decision identifier (e.g., "ADR-001")
            title: Short decision title
            context: Background and context for the decision
            decision: The actual decision made
            consequences: Consequences and implications
            status: Decision status
            impact: Impact level
            alternatives: Alternatives that were considered
            tags: Tags for categorization
            
        Returns:
            Created Decision object
            
        Example:
            >>> tracker = DecisionTracker()
            >>> decision = tracker.add_decision(
            ...     id="ADR-001",
            ...     title="Use PostgreSQL for primary database",
            ...     context="Need reliable ACID-compliant database",
            ...     decision="Use PostgreSQL 14+",
            ...     consequences="Strong consistency, proven reliability",
            ...     alternatives=["MongoDB", "MySQL"],
            ... )
        """
        decision_obj = Decision(
            id=id,
            title=title,
            context=context,
            decision=decision,
            consequences=consequences,
            status=status,
            impact=impact,
            alternatives=alternatives or [],
            tags=tags or set(),
        )
        
        self.decisions[id] = decision_obj
        return decision_obj
    
    def update_status(self, decision_id: str, new_status: DecisionStatus) -> None:
        """
        Update decision status
        
        Args:
            decision_id: Decision identifier
            new_status: New status
        """
        if decision_id in self.decisions:
            self.decisions[decision_id].status = new_status
            if new_status == DecisionStatus.ACCEPTED:
                self.decisions[decision_id].decided_at = datetime.now()
    
    def supersede_decision(self, old_id: str, new_id: str) -> None:
        """
        Mark a decision as superseded by another
        
        Args:
            old_id: ID of decision being superseded
            new_id: ID of decision that supersedes it
        """
        if old_id in self.decisions:
            self.decisions[old_id].status = DecisionStatus.SUPERSEDED
            self.decisions[old_id].superseded_by = new_id
    
    def get_decision(self, decision_id: str) -> Optional[Decision]:
        """Get a specific decision"""
        return self.decisions.get(decision_id)
    
    def get_decisions_by_status(self, status: DecisionStatus) -> List[Decision]:
        """Get all decisions with a specific status"""
        return [d for d in self.decisions.values() if d.status == status]
    
    def get_decisions_by_tag(self, tag: str) -> List[Decision]:
        """Get all decisions with a specific tag"""
        return [d for d in self.decisions.values() if tag in d.tags]
    
    def get_active_decisions(self) -> List[Decision]:
        """Get all active (accepted) decisions"""
        return self.get_decisions_by_status(DecisionStatus.ACCEPTED)
    
    def extract_assumptions(self) -> List[str]:
        """
        Extract assumptions from decisions
        
        Returns:
            List of assumption statements from decision contexts
        """
        assumptions = []
        
        for decision in self.get_active_decisions():
            # Extract assumptions from context
            if "assume" in decision.context.lower():
                assumptions.append(
                    f"[{decision.id}] {decision.title}: " +
                    self._extract_assumption_text(decision.context)
                )
            
            # Extract assumptions from consequences
            if "require" in decision.consequences.lower():
                assumptions.append(
                    f"[{decision.id}] Requires: " +
                    self._extract_requirement_text(decision.consequences)
                )
        
        return assumptions
    
    def extract_failure_modes(self) -> List[Dict[str, str]]:
        """
        Extract potential failure modes from decisions
        
        Returns:
            List of failure mode descriptions
        """
        failures = []
        
        for decision in self.get_active_decisions():
            # Look for negative consequences or risks
            if any(word in decision.consequences.lower() 
                   for word in ['risk', 'fail', 'issue', 'problem', 'limitation']):
                failures.append({
                    "name": f"Decision Risk: {decision.title}",
                    "description": f"[{decision.id}] {self._extract_risk_text(decision.consequences)}",
                })
            
            # Check metadata for known issues
            if "known_issues" in decision.metadata:
                for issue in decision.metadata["known_issues"]:
                    failures.append({
                        "name": f"Known Issue: {decision.title}",
                        "description": f"[{decision.id}] {issue}",
                    })
        
        return failures
    
    def extract_extension_points(self) -> List[Dict[str, str]]:
        """
        Extract extension points from decisions
        
        Returns:
            List of extension point descriptions
        """
        extensions = []
        
        for decision in self.get_active_decisions():
            # Look for extensibility mentions
            if any(word in decision.decision.lower() 
                   for word in ['extend', 'plugin', 'hook', 'custom', 'override']):
                extensions.append({
                    "name": f"Extension: {decision.title}",
                    "description": f"[{decision.id}] {self._extract_extension_text(decision.decision)}",
                })
            
            # Check alternatives for extension ideas
            if decision.alternatives:
                extensions.append({
                    "name": f"Alternative Approaches: {decision.title}",
                    "description": f"[{decision.id}] Considered: {', '.join(decision.alternatives[:3])}",
                })
        
        return extensions
    
    def generate_decision_log(self) -> str:
        """
        Generate a formatted decision log
        
        Returns:
            Markdown-formatted decision log
        """
        lines = ["# Architectural Decision Log\n"]
        
        # Group by status
        for status in DecisionStatus:
            decisions = self.get_decisions_by_status(status)
            if not decisions:
                continue
            
            lines.append(f"\n## {status.value.title()} Decisions\n")
            
            for decision in sorted(decisions, key=lambda d: d.created_at, reverse=True):
                lines.append(f"### {decision.id}: {decision.title}\n")
                lines.append(f"**Status:** {decision.status.value}  ")
                lines.append(f"**Impact:** {decision.impact.value}  ")
                lines.append(f"**Date:** {decision.created_at.strftime('%Y-%m-%d')}\n")
                
                lines.append(f"\n**Context:**\n{decision.context}\n")
                lines.append(f"\n**Decision:**\n{decision.decision}\n")
                lines.append(f"\n**Consequences:**\n{decision.consequences}\n")
                
                if decision.alternatives:
                    lines.append(f"\n**Alternatives Considered:**\n")
                    for alt in decision.alternatives:
                        lines.append(f"- {alt}\n")
                
                if decision.superseded_by:
                    lines.append(f"\n*Superseded by: {decision.superseded_by}*\n")
                
                lines.append("\n---\n")
        
        return "".join(lines)
    
    def load_from_adr_directory(self, directory: str) -> int:
        """
        Load decisions from ADR directory
        
        Args:
            directory: Path to directory containing ADR markdown files
            
        Returns:
            Number of decisions loaded
        """
        import os
        
        count = 0
        if not os.path.exists(directory):
            return count
        
        for filename in os.listdir(directory):
            if filename.endswith('.md'):
                filepath = os.path.join(directory, filename)
                try:
                    decision = self._parse_adr_file(filepath)
                    if decision:
                        self.decisions[decision.id] = decision
                        count += 1
                except Exception:
                    continue
        
        return count
    
    def save_to_json(self, filepath: str) -> None:
        """
        Save decisions to JSON file
        
        Args:
            filepath: Path to output JSON file
        """
        data = {
            "decisions": [d.to_dict() for d in self.decisions.values()],
        }
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
    
    def load_from_json(self, filepath: str) -> None:
        """
        Load decisions from JSON file
        
        Args:
            filepath: Path to input JSON file
        """
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        for item in data.get("decisions", []):
            decision = Decision.from_dict(item)
            self.decisions[decision.id] = decision
    
    def _parse_adr_file(self, filepath: str) -> Optional[Decision]:
        """Parse an ADR markdown file"""
        import os
        import re
        
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Extract ID from filename (e.g., "001-use-postgres.md")
        filename = os.path.basename(filepath)
        id_match = re.match(r'(\d+)', filename)
        decision_id = f"ADR-{id_match.group(1)}" if id_match else filename
        
        # Extract title
        title_match = re.search(r'^#\s+(.+)$', content, re.MULTILINE)
        title = title_match.group(1) if title_match else "Untitled"
        
        # Extract sections
        context = self._extract_section(content, "Context")
        decision = self._extract_section(content, "Decision")
        consequences = self._extract_section(content, "Consequences")
        
        if not decision:
            return None
        
        return Decision(
            id=decision_id,
            title=title,
            context=context or "",
            decision=decision,
            consequences=consequences or "",
            status=DecisionStatus.ACCEPTED,
        )
    
    def _extract_section(self, content: str, section_name: str) -> Optional[str]:
        """Extract a section from ADR markdown"""
        import re
        
        pattern = rf'^##\s+{section_name}\s*$\n+(.*?)(?=^##\s|\Z)'
        match = re.search(pattern, content, re.MULTILINE | re.DOTALL)
        return match.group(1).strip() if match else None
    
    def _extract_assumption_text(self, text: str) -> str:
        """Extract assumption-related text"""
        # Simple extraction - can be enhanced with NLP
        sentences = text.split('.')
        for sentence in sentences:
            if 'assume' in sentence.lower():
                return sentence.strip() + '.'
        return text[:100] + "..."
    
    def _extract_requirement_text(self, text: str) -> str:
        """Extract requirement-related text"""
        sentences = text.split('.')
        for sentence in sentences:
            if 'require' in sentence.lower():
                return sentence.strip() + '.'
        return text[:100] + "..."
    
    def _extract_risk_text(self, text: str) -> str:
        """Extract risk-related text"""
        sentences = text.split('.')
        for sentence in sentences:
            if any(word in sentence.lower() for word in ['risk', 'fail', 'issue']):
                return sentence.strip() + '.'
        return text[:100] + "..."
    
    def _extract_extension_text(self, text: str) -> str:
        """Extract extension-related text"""
        sentences = text.split('.')
        for sentence in sentences:
            if any(word in sentence.lower() for word in ['extend', 'plugin', 'custom']):
                return sentence.strip() + '.'
        return text[:100] + "..."
