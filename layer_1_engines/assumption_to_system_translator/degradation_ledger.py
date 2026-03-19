"""
Ledger for storing and querying degradation strategies (PROMPT 4).
Manages survival postures for system failures.
"""

import json
from pathlib import Path
from typing import List, Optional
from degradation import DegradationStrategy, FallbackPriority


class DegradationLedger:
    """
    Persistent storage and querying for degradation strategies.
    
    Stores how the system degrades gracefully under stress.
    """
    
    def __init__(self, ledger_path: Path = None):
        """
        Initialize degradation ledger.
        
        Args:
            ledger_path: Path to JSON ledger file
        """
        self.ledger_path = ledger_path or Path("degradation_ledger.json")
        self.strategies: List[DegradationStrategy] = []
        
        if self.ledger_path.exists():
            self.load()
    
    def add_strategy(self, strategy: DegradationStrategy):
        """Add a degradation strategy."""
        self.strategies.append(strategy)
    
    def add_strategies_batch(self, strategies: List[DegradationStrategy]):
        """Add multiple strategies."""
        self.strategies.extend(strategies)
    
    def get_all(self) -> List[DegradationStrategy]:
        """Get all strategies."""
        return self.strategies
    
    def get_strategy(self, degradation_id: str) -> Optional[DegradationStrategy]:
        """Get strategy by ID."""
        for strategy in self.strategies:
            if strategy.degradation_id == degradation_id:
                return strategy
        return None
    
    def get_by_failure_id(self, failure_case_id: str) -> Optional[DegradationStrategy]:
        """Get strategy for a specific failure case."""
        for strategy in self.strategies:
            if strategy.failure_case_id == failure_case_id:
                return strategy
        return None
    
    def get_by_priority(self, priority: FallbackPriority) -> List[DegradationStrategy]:
        """Get strategies by fallback priority."""
        return [s for s in self.strategies if s.fallback_priority == priority]
    
    def get_shutdown_required(self) -> List[DegradationStrategy]:
        """Get strategies requiring complete shutdown."""
        return self.get_by_priority(FallbackPriority.SHUT_DOWN)
    
    def get_time_limited(self) -> List[DegradationStrategy]:
        """Get strategies with time limits on degraded mode."""
        return [s for s in self.strategies if s.is_time_limited()]
    
    def get_manual_recovery(self) -> List[DegradationStrategy]:
        """Get strategies requiring manual approval for recovery."""
        return [s for s in self.strategies if s.requires_manual_recovery()]
    
    def get_by_severity(self, severity: str) -> List[DegradationStrategy]:
        """Get strategies by failure severity."""
        return [s for s in self.strategies if s.severity == severity]
    
    def get_data_critical(self) -> List[DegradationStrategy]:
        """Get strategies with high data preservation priority."""
        return [s for s in self.strategies if s.preserves_data()]
    
    def get_trust_critical(self) -> List[DegradationStrategy]:
        """Get strategies with high trust preservation priority."""
        return [s for s in self.strategies if s.preserves_trust()]
    
    def get_cascading_prevention(self) -> List[DegradationStrategy]:
        """Get strategies that prevent cascading failures."""
        return [s for s in self.strategies if s.prevents_cascading_to]
    
    def degradation_matrix(self) -> dict:
        """
        Generate degradation decision matrix.
        
        Returns:
            Matrix showing priority distribution and recovery requirements
        """
        matrix = {
            "total_strategies": len(self.strategies),
            "by_priority": {},
            "by_severity": {},
            "time_limited_count": len(self.get_time_limited()),
            "manual_recovery_count": len(self.get_manual_recovery()),
            "shutdown_count": len(self.get_shutdown_required()),
            "data_critical_count": len(self.get_data_critical()),
            "trust_critical_count": len(self.get_trust_critical()),
            "cascading_prevention_count": len(self.get_cascading_prevention())
        }
        
        # Count by priority
        for priority in FallbackPriority:
            count = len(self.get_by_priority(priority))
            matrix["by_priority"][priority.value] = count
        
        # Count by severity
        severities = ["Low", "Medium", "High", "Critical", "Existential"]
        for severity in severities:
            count = len(self.get_by_severity(severity))
            if count > 0:
                matrix["by_severity"][severity] = count
        
        return matrix
    
    def recovery_complexity_score(self) -> dict:
        """
        Calculate recovery complexity.
        
        Returns:
            Complexity scores based on manual steps and verification
        """
        manual_count = len(self.get_manual_recovery())
        shutdown_count = len(self.get_shutdown_required())
        
        # Calculate complexity
        total = len(self.strategies)
        if total == 0:
            return {"score": 0, "level": "N/A"}
        
        manual_ratio = manual_count / total
        shutdown_ratio = shutdown_count / total
        
        complexity_score = (manual_ratio * 50) + (shutdown_ratio * 50)
        
        if complexity_score > 40:
            level = "High - Many manual interventions required"
        elif complexity_score > 20:
            level = "Medium - Some manual steps needed"
        else:
            level = "Low - Mostly automatic recovery"
        
        return {
            "score": round(complexity_score, 1),
            "level": level,
            "manual_count": manual_count,
            "shutdown_count": shutdown_count,
            "total_strategies": total
        }
    
    def save(self):
        """Save ledger to JSON file."""
        data = {
            "strategies": [s.to_dict() for s in self.strategies],
            "metadata": {
                "total_strategies": len(self.strategies),
                "matrix": self.degradation_matrix(),
                "recovery_complexity": self.recovery_complexity_score()
            }
        }
        
        self.ledger_path.write_text(json.dumps(data, indent=2))
    
    def load(self):
        """Load ledger from JSON file."""
        data = json.loads(self.ledger_path.read_text())
        self.strategies = [
            DegradationStrategy.from_dict(s) 
            for s in data["strategies"]
        ]
    
    def summary(self) -> dict:
        """Get ledger summary."""
        matrix = self.degradation_matrix()
        complexity = self.recovery_complexity_score()
        
        return {
            "total_strategies": len(self.strategies),
            "by_priority": matrix["by_priority"],
            "by_severity": matrix["by_severity"],
            "time_limited": matrix["time_limited_count"],
            "manual_recovery": matrix["manual_recovery_count"],
            "shutdown_required": matrix["shutdown_count"],
            "data_critical": matrix["data_critical_count"],
            "trust_critical": matrix["trust_critical_count"],
            "recovery_complexity": complexity["level"]
        }
