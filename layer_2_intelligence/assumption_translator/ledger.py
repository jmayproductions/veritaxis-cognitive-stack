"""
Assumption ledger manager for storage, retrieval, and analysis.
"""

import json
from pathlib import Path
from typing import List, Optional, Dict
from datetime import datetime
from assumption import Assumption, Severity, AssumptionType


class AssumptionLedger:
    """Manages a collection of assumptions with persistence."""
    
    def __init__(self, ledger_path: Optional[Path] = None):
        """
        Initialize ledger.
        
        Args:
            ledger_path: Path to JSON file for persistence. If None, uses in-memory only.
        """
        self.ledger_path = ledger_path
        self.assumptions: Dict[str, Assumption] = {}
        
        if ledger_path and ledger_path.exists():
            self.load()
    
    def add_assumptions(self, assumptions: List[Assumption]) -> None:
        """Add multiple assumptions to ledger."""
        for assumption in assumptions:
            self.assumptions[assumption.id] = assumption
    
    def add_assumption(self, assumption: Assumption) -> None:
        """Add single assumption to ledger."""
        self.assumptions[assumption.id] = assumption
    
    def get_assumption(self, assumption_id: str) -> Optional[Assumption]:
        """Get assumption by ID."""
        return self.assumptions.get(assumption_id)
    
    def get_all(self) -> List[Assumption]:
        """Get all assumptions."""
        return list(self.assumptions.values())
    
    def get_by_severity(self, severity: Severity) -> List[Assumption]:
        """Get assumptions filtered by severity."""
        return [a for a in self.assumptions.values() if a.severity == severity]
    
    def get_by_type(self, assumption_type: AssumptionType) -> List[Assumption]:
        """Get assumptions filtered by type."""
        return [a for a in self.assumptions.values() if a.type == assumption_type]
    
    def get_by_clarity(self, clarity: str) -> List[Assumption]:
        """Get assumptions filtered by clarity (Explicit/Implied)."""
        return [a for a in self.assumptions.values() if a.clarity == clarity]
    
    def get_critical(self) -> List[Assumption]:
        """Get all High and Existential severity assumptions."""
        return [
            a for a in self.assumptions.values()
            if a.severity in ["High", "Existential"]
        ]
    
    def get_implied(self) -> List[Assumption]:
        """Get all implied assumptions."""
        return self.get_by_clarity("Implied")
    
    def update_assumption(self, assumption_id: str, **kwargs) -> None:
        """Update specific fields of an assumption."""
        if assumption_id not in self.assumptions:
            raise KeyError(f"Assumption {assumption_id} not found")
        
        assumption = self.assumptions[assumption_id]
        for key, value in kwargs.items():
            if hasattr(assumption, key):
                setattr(assumption, key, value)
    
    def delete_assumption(self, assumption_id: str) -> None:
        """Delete assumption from ledger."""
        if assumption_id in self.assumptions:
            del self.assumptions[assumption_id]
    
    def save(self) -> None:
        """Persist ledger to JSON file."""
        if not self.ledger_path:
            raise ValueError("No ledger path specified. Set ledger_path to enable persistence.")
        
        self.ledger_path.parent.mkdir(parents=True, exist_ok=True)
        
        data = {
            "created_at": datetime.now().isoformat(),
            "assumption_count": len(self.assumptions),
            "assumptions": [a.to_dict() for a in self.assumptions.values()]
        }
        
        with open(self.ledger_path, "w") as f:
            json.dump(data, f, indent=2)
    
    def load(self) -> None:
        """Load ledger from JSON file."""
        if not self.ledger_path or not self.ledger_path.exists():
            raise FileNotFoundError(f"Ledger file not found: {self.ledger_path}")
        
        with open(self.ledger_path, "r") as f:
            data = json.load(f)
        
        self.assumptions = {}
        for assumption_data in data.get("assumptions", []):
            assumption = Assumption.from_dict(assumption_data)
            self.assumptions[assumption.id] = assumption
    
    def summary(self) -> Dict:
        """Get summary statistics of ledger."""
        severity_dist = {
            "Low": 0,
            "Medium": 0,
            "High": 0,
            "Existential": 0
        }
        type_dist = {}
        clarity_counts = {"Explicit": 0, "Implied": 0}
        
        for assumption in self.assumptions.values():
            severity_dist[assumption.severity] += 1
            type_dist[assumption.type] = type_dist.get(assumption.type, 0) + 1
            clarity_counts[assumption.clarity] += 1
        
        return {
            "total_assumptions": len(self.assumptions),
            "severity_distribution": severity_dist,
            "type_distribution": type_dist,
            "clarity_distribution": clarity_counts,
            "critical_count": severity_dist["High"] + severity_dist["Existential"],
            "implied_count": clarity_counts["Implied"],
        }
    
    def __len__(self) -> int:
        """Return number of assumptions."""
        return len(self.assumptions)
    
    def __repr__(self) -> str:
        """String representation."""
        summary = self.summary()
        return f"AssumptionLedger({summary['total_assumptions']} assumptions, {summary['critical_count']} critical)"
