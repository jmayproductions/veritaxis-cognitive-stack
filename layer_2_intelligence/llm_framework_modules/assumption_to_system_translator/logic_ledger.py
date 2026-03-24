"""
Logic ledger and repository for compiled system logic.
Manages, queries, and tracks implementation status.
"""

import json
from pathlib import Path
from typing import List, Optional, Dict
from datetime import datetime
from logic import SystemLogic, ConfidenceLevel


class LogicLedger:
    """
    Repository for compiled system logic.
    Tracks assumptions → logic → implementation.
    """
    
    def __init__(self, ledger_path: Optional[Path] = None):
        """
        Initialize logic ledger.
        
        Args:
            ledger_path: Path to JSON file for persistence
        """
        self.ledger_path = ledger_path
        self.logic: Dict[str, SystemLogic] = {}
        
        if ledger_path and ledger_path.exists():
            self.load()
    
    def add_logic(self, logic_obj: SystemLogic) -> None:
        """Add compiled logic to ledger."""
        self.logic[logic_obj.assumption_id] = logic_obj
    
    def add_logic_batch(self, logic_objects: List[SystemLogic]) -> None:
        """Add multiple compiled logic objects."""
        for logic in logic_objects:
            self.add_logic(logic)
    
    def get_logic(self, assumption_id: str) -> Optional[SystemLogic]:
        """Get logic by assumption ID."""
        return self.logic.get(assumption_id)
    
    def get_all(self) -> List[SystemLogic]:
        """Get all logic objects."""
        return list(self.logic.values())
    
    def get_by_confidence(self, confidence: ConfidenceLevel) -> List[SystemLogic]:
        """Get logic filtered by confidence level."""
        return [l for l in self.logic.values() if l.confidence_level == confidence]
    
    def get_high_confidence(self) -> List[SystemLogic]:
        """Get high-confidence logic."""
        return self.get_by_confidence("High")
    
    def get_low_confidence(self) -> List[SystemLogic]:
        """Get low-confidence logic (requires validation)."""
        return self.get_by_confidence("Low")
    
    def get_unimplementable(self) -> List[SystemLogic]:
        """Get logic marked as unimplementable."""
        return [l for l in self.logic.values() if not l.implementation_ready]
    
    def get_implementable(self) -> List[SystemLogic]:
        """Get implementation-ready logic."""
        return [l for l in self.logic.values() if l.implementation_ready]
    
    def get_with_fallbacks(self) -> List[SystemLogic]:
        """Get all logic that has fallback strategies defined."""
        return [l for l in self.logic.values() if l.fallback_strategy]
    
    def get_critical_path(self) -> List[SystemLogic]:
        """
        Get logic that is high-confidence and implementation-ready.
        These should be built first.
        """
        return [
            l for l in self.logic.values()
            if l.implementation_ready and l.confidence_level in ["High", "Medium"]
        ]
    
    def get_risk_path(self) -> List[SystemLogic]:
        """
        Get low-confidence or unimplementable logic.
        These need validation or redesign first.
        """
        return [
            l for l in self.logic.values()
            if not l.implementation_ready or l.confidence_level == "Low"
        ]
    
    def update_logic(self, assumption_id: str, **kwargs) -> None:
        """Update specific fields of logic."""
        if assumption_id not in self.logic:
            raise KeyError(f"Logic {assumption_id} not found")
        
        logic = self.logic[assumption_id]
        for key, value in kwargs.items():
            if hasattr(logic, key):
                setattr(logic, key, value)
    
    def delete_logic(self, assumption_id: str) -> None:
        """Delete logic from ledger."""
        if assumption_id in self.logic:
            del self.logic[assumption_id]
    
    def save(self) -> None:
        """Persist logic ledger to JSON."""
        if not self.ledger_path:
            raise ValueError("No ledger path specified")
        
        self.ledger_path.parent.mkdir(parents=True, exist_ok=True)
        
        data = {
            "created_at": datetime.now().isoformat(),
            "logic_count": len(self.logic),
            "logic": [l.to_dict() for l in self.logic.values()]
        }
        
        with open(self.ledger_path, "w") as f:
            json.dump(data, f, indent=2)
    
    def load(self) -> None:
        """Load logic ledger from JSON."""
        if not self.ledger_path or not self.ledger_path.exists():
            raise FileNotFoundError(f"Logic ledger not found: {self.ledger_path}")
        
        with open(self.ledger_path, "r") as f:
            data = json.load(f)
        
        self.logic = {}
        for logic_data in data.get("logic", []):
            logic = SystemLogic.from_dict(logic_data)
            self.logic[logic.assumption_id] = logic
    
    def summary(self) -> Dict:
        """Get summary statistics."""
        confidence_dist = {"High": 0, "Medium": 0, "Low": 0}
        implementable_count = 0
        has_fallback_count = 0
        
        for logic in self.logic.values():
            confidence_dist[logic.confidence_level] += 1
            if logic.implementation_ready:
                implementable_count += 1
            if logic.fallback_strategy:
                has_fallback_count += 1
        
        return {
            "total_logic_objects": len(self.logic),
            "confidence_distribution": confidence_dist,
            "implementable_count": implementable_count,
            "unimplementable_count": len(self.logic) - implementable_count,
            "with_fallbacks": has_fallback_count,
            "critical_path_ready": len(self.get_critical_path()),
            "needs_validation": len(self.get_risk_path()),
        }
    
    def implementation_status(self) -> Dict:
        """
        Get detailed implementation status.
        Useful for project tracking.
        """
        critical = self.get_critical_path()
        risk = self.get_risk_path()
        
        return {
            "phase_1_ready": [l.assumption_id for l in critical],
            "phase_2_validate": [l.assumption_id for l in risk],
            "implementation_plan": [
                {
                    "phase": "1 - Core Logic",
                    "count": len(critical),
                    "logic_ids": [l.assumption_id for l in critical]
                },
                {
                    "phase": "2 - Validation & Redesign",
                    "count": len(risk),
                    "logic_ids": [l.assumption_id for l in risk]
                }
            ]
        }
    
    def __len__(self) -> int:
        """Return number of logic objects."""
        return len(self.logic)
    
    def __repr__(self) -> str:
        """String representation."""
        summary = self.summary()
        return (
            f"LogicLedger({summary['total_logic_objects']} objects, "
            f"{summary['implementable_count']} ready, "
            f"{summary['needs_validation']} need validation)"
        )
