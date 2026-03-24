"""
Failure ledger - storage and queries for failure taxonomy.
Enables failure policy management and incident response planning.
"""

import json
from pathlib import Path
from typing import List, Optional, Dict
from datetime import datetime
from failure import FailureTaxonomy, FailureClass, Severity, DetectionTime


class FailureLedger:
    """
    Repository for classified failures.
    Manages failure policy and incident response.
    """
    
    def __init__(self, ledger_path: Optional[Path] = None):
        """
        Initialize failure ledger.
        
        Args:
            ledger_path: Path to JSON file for persistence
        """
        self.ledger_path = ledger_path
        self.failures: Dict[str, FailureTaxonomy] = {}
        
        if ledger_path and ledger_path.exists():
            self.load()
    
    def add_failure(self, failure: FailureTaxonomy) -> None:
        """Add single failure to ledger."""
        self.failures[failure.failure_case_id] = failure
    
    def add_failures_batch(self, failures: List[FailureTaxonomy]) -> None:
        """Add multiple failures."""
        for failure in failures:
            self.add_failure(failure)
    
    def get_failure(self, failure_id: str) -> Optional[FailureTaxonomy]:
        """Get failure by ID."""
        return self.failures.get(failure_id)
    
    def get_all(self) -> List[FailureTaxonomy]:
        """Get all failures."""
        return list(self.failures.values())
    
    def get_by_class(self, failure_class: FailureClass) -> List[FailureTaxonomy]:
        """Get failures by class."""
        return [f for f in self.failures.values() if f.failure_class == failure_class]
    
    def get_by_severity(self, severity: Severity) -> List[FailureTaxonomy]:
        """Get failures by severity."""
        return [f for f in self.failures.values() if f.severity == severity]
    
    def get_unacceptable(self) -> List[FailureTaxonomy]:
        """Get all unacceptable failures."""
        return [f for f in self.failures.values() if f.is_unacceptable()]
    
    def get_acceptable(self) -> List[FailureTaxonomy]:
        """Get all acceptable failures."""
        return [f for f in self.failures.values() if f.is_acceptable == "Yes"]
    
    def get_critical(self) -> List[FailureTaxonomy]:
        """Get critical and existential failures."""
        return [f for f in self.failures.values() if f.is_critical()]
    
    def get_silent(self) -> List[FailureTaxonomy]:
        """Get silent failures (worst case)."""
        return [f for f in self.failures.values() if f.is_silent()]
    
    def get_hard_stops(self) -> List[FailureTaxonomy]:
        """Get failures requiring system shutdown."""
        return [f for f in self.failures.values() if f.requires_hard_stop()]
    
    def get_by_blast_radius(self, radius: str) -> List[FailureTaxonomy]:
        """Get failures affecting specific blast radius."""
        return [f for f in self.failures.values() if radius in f.blast_radius]
    
    def get_external_impact(self) -> List[FailureTaxonomy]:
        """Get failures that impact external users or reputation."""
        return [
            f for f in self.failures.values()
            if "External Users" in f.blast_radius or "Legal / Reputational" in f.blast_radius
        ]
    
    def get_requiring_data_repair(self) -> List[FailureTaxonomy]:
        """Get failures requiring data repair."""
        return [f for f in self.failures.values() if f.data_repair_required]
    
    def update_failure(self, failure_id: str, **kwargs) -> None:
        """Update specific fields of a failure."""
        if failure_id not in self.failures:
            raise KeyError(f"Failure {failure_id} not found")
        
        failure = self.failures[failure_id]
        for key, value in kwargs.items():
            if hasattr(failure, key):
                setattr(failure, key, value)
    
    def delete_failure(self, failure_id: str) -> None:
        """Delete failure from ledger."""
        if failure_id in self.failures:
            del self.failures[failure_id]
    
    def save(self) -> None:
        """Persist ledger to JSON."""
        if not self.ledger_path:
            raise ValueError("No ledger path specified")
        
        self.ledger_path.parent.mkdir(parents=True, exist_ok=True)
        
        data = {
            "created_at": datetime.now().isoformat(),
            "failure_count": len(self.failures),
            "failures": [f.to_dict() for f in self.failures.values()]
        }
        
        with open(self.ledger_path, "w") as f:
            json.dump(data, f, indent=2)
    
    def load(self) -> None:
        """Load ledger from JSON."""
        if not self.ledger_path or not self.ledger_path.exists():
            raise FileNotFoundError(f"Ledger not found: {self.ledger_path}")
        
        with open(self.ledger_path, "r") as f:
            data = json.load(f)
        
        self.failures = {}
        for failure_data in data.get("failures", []):
            failure = FailureTaxonomy.from_dict(failure_data)
            self.failures[failure.failure_case_id] = failure
    
    def summary(self) -> Dict:
        """Get summary statistics."""
        class_dist = {}
        severity_dist = {"Low": 0, "Medium": 0, "High": 0, "Critical": 0, "Existential": 0}
        detection_dist = {"Immediate": 0, "Delayed": 0, "Silent": 0}
        
        for failure in self.failures.values():
            class_dist[failure.failure_class] = class_dist.get(failure.failure_class, 0) + 1
            severity_dist[failure.severity] += 1
            detection_dist[failure.time_to_detection] += 1
        
        return {
            "total_failures": len(self.failures),
            "class_distribution": class_dist,
            "severity_distribution": severity_dist,
            "detection_distribution": detection_dist,
            "unacceptable_count": len(self.get_unacceptable()),
            "critical_count": len(self.get_critical()),
            "silent_count": len(self.get_silent()),
            "hard_stop_count": len(self.get_hard_stops()),
            "external_impact_count": len(self.get_external_impact()),
            "data_repair_count": len(self.get_requiring_data_repair())
        }
    
    def risk_assessment(self) -> Dict:
        """
        Generate risk assessment from failure taxonomy.
        Identifies highest-risk areas.
        """
        unacceptable = self.get_unacceptable()
        silent = self.get_silent()
        external = self.get_external_impact()
        
        # Risk score: unacceptable + silent + external impact
        risk_zones = []
        
        for failure in self.failures.values():
            risk_score = 0
            if failure.is_unacceptable():
                risk_score += 3
            if failure.is_silent():
                risk_score += 3
            if failure.is_critical():
                risk_score += 2
            if "External Users" in failure.blast_radius:
                risk_score += 2
            if "Legal / Reputational" in failure.blast_radius:
                risk_score += 3
            
            if risk_score >= 5:
                risk_zones.append({
                    "failure_id": failure.failure_case_id,
                    "description": failure.failure_description,
                    "risk_score": risk_score,
                    "why_risky": [
                        "Unacceptable" if failure.is_unacceptable() else None,
                        "Silent" if failure.is_silent() else None,
                        "External impact" if "External Users" in failure.blast_radius else None,
                        "Legal risk" if "Legal / Reputational" in failure.blast_radius else None,
                    ]
                })
        
        risk_zones.sort(key=lambda x: x["risk_score"], reverse=True)
        
        return {
            "total_failures": len(self.failures),
            "unacceptable_failures": len(unacceptable),
            "silent_failures": len(silent),
            "external_impact_failures": len(external),
            "high_risk_zones": risk_zones[:10],  # Top 10 risks
            "risk_summary": {
                "existential_threats": len([f for f in self.failures.values() if f.severity == "Existential"]),
                "unmitigated_risks": len([f for f in unacceptable if not f.degraded_mode_behavior]),
                "blind_spots": len(silent)
            }
        }
    
    def __len__(self) -> int:
        """Return number of failures."""
        return len(self.failures)
    
    def __repr__(self) -> str:
        """String representation."""
        summary = self.summary()
        return (
            f"FailureLedger({summary['total_failures']} failures, "
            f"{summary['unacceptable_count']} unacceptable, "
            f"{summary['silent_count']} silent)"
        )
