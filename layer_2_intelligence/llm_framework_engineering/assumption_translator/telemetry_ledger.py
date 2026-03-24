"""
Ledger for storing and querying telemetry specifications (PROMPT 5).
Manages observability requirements for production systems.
"""

import json
from pathlib import Path
from typing import List, Optional, Dict
from telemetry import TelemetryDomain, SeverityLevel, AuditImportance


class TelemetryLedger:
    """
    Persistent storage and querying for telemetry specifications.
    
    Stores what the system must observe to detect failures early.
    """
    
    def __init__(self, ledger_path: Path = None):
        """
        Initialize telemetry ledger.
        
        Args:
            ledger_path: Path to JSON ledger file
        """
        self.ledger_path = ledger_path or Path("telemetry_ledger.json")
        self.domains: List[TelemetryDomain] = []
        
        if self.ledger_path.exists():
            self.load()
    
    def add_domain(self, domain: TelemetryDomain):
        """Add a telemetry domain."""
        self.domains.append(domain)
    
    def add_domains_batch(self, domains: List[TelemetryDomain]):
        """Add multiple domains."""
        self.domains.extend(domains)
    
    def get_all(self) -> List[TelemetryDomain]:
        """Get all domains."""
        return self.domains
    
    def get_domain(self, telemetry_id: str) -> Optional[TelemetryDomain]:
        """Get domain by ID."""
        for domain in self.domains:
            if domain.telemetry_id == telemetry_id:
                return domain
        return None
    
    def get_by_domain_name(self, name: str) -> Optional[TelemetryDomain]:
        """Get domain by name."""
        for domain in self.domains:
            if domain.domain_name.lower() == name.lower():
                return domain
        return None
    
    def get_covering_failure(self, failure_id: str) -> List[TelemetryDomain]:
        """Get domains that monitor a specific failure."""
        return [d for d in self.domains if failure_id in d.covers_failure_ids]
    
    def get_critical_logging(self) -> List[TelemetryDomain]:
        """Get domains with critical event logging."""
        return [d for d in self.domains if d.has_critical_logging()]
    
    def get_long_retention(self) -> List[TelemetryDomain]:
        """Get domains requiring long-term retention."""
        return [d for d in self.domains if d.requires_long_retention()]
    
    def get_high_audit(self) -> List[TelemetryDomain]:
        """Get domains with high audit importance."""
        return [
            d for d in self.domains
            if any(r.audit_importance == AuditImportance.HIGH for r in d.retention_requirements)
        ]
    
    def coverage_analysis(self) -> Dict:
        """
        Analyze failure coverage.
        
        Returns:
            Coverage statistics
        """
        all_covered_failures = set()
        for domain in self.domains:
            all_covered_failures.update(domain.covers_failure_ids)
        
        total_signals = sum(len(d.signals) for d in self.domains)
        total_events = sum(len(d.events) for d in self.domains)
        total_metrics = sum(len(d.metrics) for d in self.domains)
        
        # Calculate average signal-to-noise
        ratios = [d.signal_to_noise_ratio() for d in self.domains if d.signal_to_noise_ratio() != float('inf')]
        avg_ratio = sum(ratios) / len(ratios) if ratios else 0
        
        return {
            "total_domains": len(self.domains),
            "failures_covered": len(all_covered_failures),
            "total_signals": total_signals,
            "total_events": total_events,
            "total_metrics": total_metrics,
            "total_observability_points": total_signals + total_events + total_metrics,
            "avg_signal_to_noise": round(avg_ratio, 2),
            "critical_logging_domains": len(self.get_critical_logging()),
            "long_retention_domains": len(self.get_long_retention()),
            "high_audit_domains": len(self.get_high_audit())
        }
    
    def silent_failures(self, all_failure_ids: List[str]) -> List[str]:
        """
        Identify failures with no telemetry coverage.
        
        Args:
            all_failure_ids: All failure IDs from PROMPT 3
            
        Returns:
            List of failure IDs with no coverage
        """
        covered = set()
        for domain in self.domains:
            covered.update(domain.covers_failure_ids)
        
        return [fid for fid in all_failure_ids if fid not in covered]
    
    def observability_complexity(self) -> Dict:
        """
        Calculate observability complexity score.
        
        Returns:
            Complexity metrics
        """
        analysis = self.coverage_analysis()
        
        # High complexity = many observability points, high signal-to-noise
        total_points = analysis["total_observability_points"]
        ratio = analysis["avg_signal_to_noise"]
        
        if total_points == 0:
            return {"score": 0, "level": "N/A", "total_points": 0}
        
        # Score based on ratio (lower is better)
        if ratio < 3:
            level = "Excellent - High signal, low noise"
        elif ratio < 6:
            level = "Good - Balanced observability"
        elif ratio < 10:
            level = "Moderate - Some redundancy"
        else:
            level = "High - Too many signals, review for redundancy"
        
        return {
            "score": round(ratio, 2),
            "level": level,
            "total_points": total_points,
            "failures_covered": analysis["failures_covered"]
        }
    
    def retention_summary(self) -> Dict:
        """
        Summarize retention requirements.
        
        Returns:
            Retention statistics
        """
        all_requirements = []
        for domain in self.domains:
            all_requirements.extend(domain.retention_requirements)
        
        if not all_requirements:
            return {"total": 0, "by_importance": {}, "max_days": 0, "min_days": 0}
        
        by_importance = {}
        for importance in AuditImportance:
            count = sum(1 for r in all_requirements if r.audit_importance == importance)
            if count > 0:
                by_importance[importance.value] = count
        
        days = [r.minimum_retention_days for r in all_requirements]
        
        return {
            "total": len(all_requirements),
            "by_importance": by_importance,
            "max_days": max(days),
            "min_days": min(days),
            "avg_days": round(sum(days) / len(days), 1)
        }
    
    def save(self):
        """Save ledger to JSON file."""
        data = {
            "domains": [d.to_dict() for d in self.domains],
            "metadata": {
                "total_domains": len(self.domains),
                "coverage": self.coverage_analysis(),
                "complexity": self.observability_complexity(),
                "retention": self.retention_summary()
            }
        }
        
        self.ledger_path.write_text(json.dumps(data, indent=2))
    
    def load(self):
        """Load ledger from JSON file."""
        data = json.loads(self.ledger_path.read_text())
        self.domains = [
            TelemetryDomain.from_dict(d) 
            for d in data["domains"]
        ]
    
    def summary(self) -> Dict:
        """Get ledger summary."""
        coverage = self.coverage_analysis()
        complexity = self.observability_complexity()
        retention = self.retention_summary()
        
        return {
            "total_domains": len(self.domains),
            "failures_covered": coverage["failures_covered"],
            "total_signals": coverage["total_signals"],
            "total_events": coverage["total_events"],
            "total_metrics": coverage["total_metrics"],
            "observability_complexity": complexity["level"],
            "signal_to_noise": complexity["score"],
            "retention_summary": retention
        }
