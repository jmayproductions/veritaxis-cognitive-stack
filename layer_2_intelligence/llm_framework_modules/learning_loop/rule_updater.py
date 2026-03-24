"""
Rule Updater Module
===================

Updates and evolves system rules based on learning.

Manages:
- Should rules update?
- Rule performance tracking
- Rule versioning
- Rule activation/deactivation
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional, Any, Callable
from datetime import datetime
import json
import logging
from pathlib import Path

logger = logging.getLogger(__name__)


class RuleStatus(str, Enum):
    """Rule status."""
    ACTIVE = "active"
    INACTIVE = "inactive"
    TESTING = "testing"
    DEPRECATED = "deprecated"
    PROPOSED = "proposed"


@dataclass
class RuleVersion:
    """
    Single version of a rule.
    
    Attributes:
        version: Version number
        rule_text: The rule content
        created_at: When created
        reason: Why this version was created
        performance: Performance metrics
    """
    version: int
    rule_text: str
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    reason: Optional[str] = None
    performance: Dict[str, float] = field(default_factory=dict)


@dataclass
class RulePerformance:
    """
    Performance metrics for a rule.
    
    Attributes:
        times_applied: How many times used
        success_count: Successful applications
        failure_count: Failed applications
        success_rate: Success percentage
        average_confidence: Average confidence when applied
        last_updated: Last performance update
    """
    times_applied: int = 0
    success_count: int = 0
    failure_count: int = 0
    success_rate: float = 0.0
    average_confidence: float = 0.0
    last_updated: str = field(default_factory=lambda: datetime.now().isoformat())
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "times_applied": self.times_applied,
            "success_count": self.success_count,
            "failure_count": self.failure_count,
            "success_rate": self.success_rate,
            "average_confidence": self.average_confidence,
            "last_updated": self.last_updated
        }


@dataclass
class Rule:
    """
    System rule that can be learned and evolved.
    
    Attributes:
        rule_id: Unique ID
        name: Rule name
        description: What the rule does
        rule_text: The rule content
        condition: When to apply (optional function)
        action: What to do (optional function)
        status: Current status
        priority: Priority (higher = more important)
        tags: Categorization tags
        versions: Historical versions
        performance: Performance metrics
        created_at: When created
        updated_at: Last update time
    """
    rule_id: str
    name: str
    description: str
    rule_text: str
    condition: Optional[Callable] = None
    action: Optional[Callable] = None
    status: RuleStatus = RuleStatus.ACTIVE
    priority: int = 5
    tags: List[str] = field(default_factory=list)
    versions: List[RuleVersion] = field(default_factory=list)
    performance: RulePerformance = field(default_factory=RulePerformance)
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    updated_at: str = field(default_factory=lambda: datetime.now().isoformat())
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary (without callables)."""
        return {
            "rule_id": self.rule_id,
            "name": self.name,
            "description": self.description,
            "rule_text": self.rule_text,
            "status": self.status.value,
            "priority": self.priority,
            "tags": self.tags,
            "versions": [
                {
                    "version": v.version,
                    "rule_text": v.rule_text,
                    "created_at": v.created_at,
                    "reason": v.reason,
                    "performance": v.performance
                }
                for v in self.versions
            ],
            "performance": self.performance.to_dict(),
            "created_at": self.created_at,
            "updated_at": self.updated_at
        }


class RuleUpdater:
    """
    Manages and updates system rules based on learning.
    
    Example:
        updater = RuleUpdater()
        
        # Add rule
        rule = updater.add_rule(
            rule_id="rule_001",
            name="Summer Recommendations",
            description="Recommend summer items in summer",
            rule_text="IF season == 'summer' THEN recommend(summer_items)"
        )
        
        # Record outcome
        updater.record_application(
            rule_id="rule_001",
            success=True,
            confidence=0.9
        )
        
        # Update based on feedback
        if rule.performance.success_rate < 0.7:
            updater.update_rule(
                rule_id="rule_001",
                new_rule_text="IF season == 'summer' AND temp > 70 THEN...",
                reason="Added temperature check for better accuracy"
            )
    """
    
    def __init__(self, storage_path: Optional[str] = None):
        """
        Initialize rule updater.
        
        Args:
            storage_path: Optional path to store rules
        """
        self.rules: Dict[str, Rule] = {}
        self.storage_path = Path(storage_path) if storage_path else None
        
        # Load existing rules if storage path provided
        if self.storage_path and self.storage_path.exists():
            self.load()
        
        logger.info("[OK] Initialized RuleUpdater")
    
    def add_rule(
        self,
        rule_id: str,
        name: str,
        description: str,
        rule_text: str,
        condition: Optional[Callable] = None,
        action: Optional[Callable] = None,
        priority: int = 5,
        tags: Optional[List[str]] = None
    ) -> Rule:
        """
        Add a new rule.
        
        Args:
            rule_id: Unique ID
            name: Rule name
            description: What it does
            rule_text: Rule content
            condition: Optional condition function
            action: Optional action function
            priority: Priority level
            tags: Category tags
            
        Returns:
            Created Rule object
            
        Example:
            rule = updater.add_rule(
                rule_id="factcheck_001",
                name="Fact Check Claims",
                description="Verify factual claims before output",
                rule_text="Always check facts against sources",
                priority=8,
                tags=["accuracy", "safety"]
            )
        """
        if rule_id in self.rules:
            raise ValueError(f"Rule {rule_id} already exists")
        
        rule = Rule(
            rule_id=rule_id,
            name=name,
            description=description,
            rule_text=rule_text,
            condition=condition,
            action=action,
            priority=priority,
            tags=tags or []
        )
        
        # Add initial version
        rule.versions.append(RuleVersion(
            version=1,
            rule_text=rule_text,
            reason="Initial version"
        ))
        
        self.rules[rule_id] = rule
        logger.info(f"[OK] Added rule: {rule_id} - {name}")
        
        # Auto-save if storage path set
        if self.storage_path:
            self.save()
        
        return rule
    
    def update_rule(
        self,
        rule_id: str,
        new_rule_text: str,
        reason: str,
        new_priority: Optional[int] = None
    ) -> Rule:
        """
        Update an existing rule.
        
        Args:
            rule_id: ID of rule to update
            new_rule_text: New rule content
            reason: Why updating
            new_priority: Optional new priority
            
        Returns:
            Updated Rule object
            
        Example:
            updated = updater.update_rule(
                rule_id="rule_001",
                new_rule_text="IF season == 'summer' AND temp > 75 THEN...",
                reason="Improved accuracy by adding temp threshold"
            )
        """
        if rule_id not in self.rules:
            raise ValueError(f"Rule {rule_id} not found")
        
        rule = self.rules[rule_id]
        
        # Add new version
        new_version = RuleVersion(
            version=len(rule.versions) + 1,
            rule_text=new_rule_text,
            reason=reason
        )
        rule.versions.append(new_version)
        
        # Update rule
        rule.rule_text = new_rule_text
        rule.updated_at = datetime.now().isoformat()
        
        if new_priority is not None:
            rule.priority = new_priority
        
        logger.info(f"[OK] Updated rule {rule_id} (v{new_version.version}): {reason}")
        
        # Auto-save
        if self.storage_path:
            self.save()
        
        return rule
    
    def record_application(
        self,
        rule_id: str,
        success: bool,
        confidence: Optional[float] = None
    ) -> None:
        """
        Record application outcome for a rule.
        
        Args:
            rule_id: ID of rule applied
            success: Whether application succeeded
            confidence: Optional confidence score
            
        Example:
            # Rule was applied successfully
            updater.record_application(
                rule_id="rule_001",
                success=True,
                confidence=0.85
            )
            
            # Rule failed
            updater.record_application(
                rule_id="rule_002",
                success=False
            )
        """
        if rule_id not in self.rules:
            logger.warning(f"[WARN] Rule {rule_id} not found")
            return
        
        rule = self.rules[rule_id]
        perf = rule.performance
        
        perf.times_applied += 1
        if success:
            perf.success_count += 1
        else:
            perf.failure_count += 1
        
        perf.success_rate = perf.success_count / perf.times_applied if perf.times_applied > 0 else 0.0
        
        if confidence is not None:
            # Update running average
            old_avg = perf.average_confidence
            n = perf.times_applied
            perf.average_confidence = (old_avg * (n - 1) + confidence) / n
        
        perf.last_updated = datetime.now().isoformat()
        
        logger.debug(f"[OK] Recorded application for {rule_id}: success={success}")
    
    def get_underperforming_rules(self, threshold: float = 0.6) -> List[Rule]:
        """
        Get rules with low success rates.
        
        Args:
            threshold: Success rate threshold
            
        Returns:
            List of underperforming rules
            
        Example:
            bad_rules = updater.get_underperforming_rules(threshold=0.7)
            
            for rule in bad_rules:
                print(f"{rule.name}: {rule.performance.success_rate:.1%}")
                print(f"  Suggest updating or deactivating")
        """
        underperforming = []
        
        for rule in self.rules.values():
            if rule.status == RuleStatus.ACTIVE:
                if rule.performance.times_applied >= 10:  # Minimum sample size
                    if rule.performance.success_rate < threshold:
                        underperforming.append(rule)
        
        return sorted(underperforming, key=lambda r: r.performance.success_rate)
    
    def get_top_rules(self, top_n: int = 10) -> List[Rule]:
        """
        Get best performing rules.
        
        Args:
            top_n: Number of top rules
            
        Returns:
            List of top rules
        """
        active_rules = [r for r in self.rules.values() if r.status == RuleStatus.ACTIVE]
        
        # Filter to rules with enough data
        tested_rules = [r for r in active_rules if r.performance.times_applied >= 10]
        
        return sorted(
            tested_rules,
            key=lambda r: r.performance.success_rate,
            reverse=True
        )[:top_n]
    
    def deactivate_rule(self, rule_id: str, reason: str) -> None:
        """Deactivate a rule."""
        if rule_id in self.rules:
            self.rules[rule_id].status = RuleStatus.INACTIVE
            self.rules[rule_id].updated_at = datetime.now().isoformat()
            logger.info(f"[OK] Deactivated rule {rule_id}: {reason}")
            
            if self.storage_path:
                self.save()
    
    def activate_rule(self, rule_id: str) -> None:
        """Activate a rule."""
        if rule_id in self.rules:
            self.rules[rule_id].status = RuleStatus.ACTIVE
            self.rules[rule_id].updated_at = datetime.now().isoformat()
            logger.info(f"[OK] Activated rule {rule_id}")
            
            if self.storage_path:
                self.save()
    
    def get_rules_by_tag(self, tag: str) -> List[Rule]:
        """Get all rules with specific tag."""
        return [r for r in self.rules.values() if tag in r.tags]
    
    def save(self, filepath: Optional[str] = None) -> None:
        """Save rules to JSON file."""
        path = Path(filepath) if filepath else self.storage_path
        
        if not path:
            raise ValueError("No storage path specified")
        
        path.parent.mkdir(parents=True, exist_ok=True)
        
        data = {
            "rules": {
                rule_id: rule.to_dict()
                for rule_id, rule in self.rules.items()
            },
            "saved_at": datetime.now().isoformat()
        }
        
        with open(path, 'w') as f:
            json.dump(data, f, indent=2)
        
        logger.info(f"[OK] Saved {len(self.rules)} rules to {path}")
    
    def load(self, filepath: Optional[str] = None) -> None:
        """Load rules from JSON file."""
        path = Path(filepath) if filepath else self.storage_path
        
        if not path or not path.exists():
            logger.warning(f"[WARN] Rules file not found: {path}")
            return
        
        with open(path, 'r') as f:
            data = json.load(f)
        
        for rule_id, rule_data in data.get("rules", {}).items():
            rule = Rule(
                rule_id=rule_data["rule_id"],
                name=rule_data["name"],
                description=rule_data["description"],
                rule_text=rule_data["rule_text"],
                status=RuleStatus(rule_data["status"]),
                priority=rule_data["priority"],
                tags=rule_data["tags"],
                created_at=rule_data["created_at"],
                updated_at=rule_data["updated_at"]
            )
            
            # Restore versions
            rule.versions = [
                RuleVersion(
                    version=v["version"],
                    rule_text=v["rule_text"],
                    created_at=v["created_at"],
                    reason=v.get("reason"),
                    performance=v.get("performance", {})
                )
                for v in rule_data.get("versions", [])
            ]
            
            # Restore performance
            perf_data = rule_data.get("performance", {})
            rule.performance = RulePerformance(
                times_applied=perf_data.get("times_applied", 0),
                success_count=perf_data.get("success_count", 0),
                failure_count=perf_data.get("failure_count", 0),
                success_rate=perf_data.get("success_rate", 0.0),
                average_confidence=perf_data.get("average_confidence", 0.0),
                last_updated=perf_data.get("last_updated", datetime.now().isoformat())
            )
            
            self.rules[rule_id] = rule
        
        logger.info(f"[OK] Loaded {len(self.rules)} rules from {path}")
