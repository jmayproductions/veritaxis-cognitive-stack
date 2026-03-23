"""
Policy Engine

Enforces content and regulatory policies.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Any, Dict, List, Optional, Callable
import json
import logging
import re


class PolicyType(Enum):
    """Types of policies"""
    CONTENT_FILTER = "content_filter"  # Harmful content
    DATA_RETENTION = "data_retention"  # Data retention rules
    ACCESS_CONTROL = "access_control"  # Access permissions
    REGULATORY = "regulatory"  # GDPR, HIPAA, etc.
    BUSINESS_RULE = "business_rule"  # Custom business rules


class PolicyAction(Enum):
    """Actions to take on policy violation"""
    BLOCK = "block"  # Block operation
    WARN = "warn"  # Log warning but allow
    REDACT = "redact"  # Redact violating content
    ESCALATE = "escalate"  # Escalate to human review


@dataclass
class Policy:
    """Individual policy definition"""
    policy_id: str
    name: str
    policy_type: PolicyType
    description: str
    
    # Rule definition
    rules: List[Dict[str, Any]]  # List of rules to check
    action: PolicyAction
    
    # Metadata
    enabled: bool = True
    severity: str = "medium"  # low, medium, high, critical
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)
    
    def to_dict(self) -> Dict:
        """Convert to dictionary"""
        return {
            'policy_id': self.policy_id,
            'name': self.name,
            'policy_type': self.policy_type.value,
            'description': self.description,
            'rules': self.rules,
            'action': self.action.value,
            'enabled': self.enabled,
            'severity': self.severity,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat(),
        }


@dataclass
class PolicyViolation:
    """A policy violation"""
    violation_id: str
    policy_id: str
    policy_name: str
    timestamp: datetime
    content_snippet: str
    reason: str
    severity: str
    action_taken: PolicyAction
    metadata: Dict = field(default_factory=dict)


class PolicyEngine:
    """
    Enforces content and regulatory policies.
    
    Features:
    - Multiple policy types (content filter, data retention, regulatory, etc.)
    - Configurable actions (block, warn, redact, escalate)
    - Regex and keyword-based rules
    - Custom rule functions
    - Policy versioning and audit trail
    """
    
    def __init__(
        self,
        storage_path: str = "./policies",
        enable_default_policies: bool = True,
    ):
        self.storage_path = Path(storage_path)
        self.storage_path.mkdir(parents=True, exist_ok=True)
        
        # Policies
        self._policies: Dict[str, Policy] = {}
        
        # Custom rule functions
        self._custom_rules: Dict[str, Callable] = {}
        
        # Statistics
        self.total_checks = 0
        self.total_violations = 0
        
        self.logger = logging.getLogger(__name__)
        
        # Load default policies
        if enable_default_policies:
            self._load_default_policies()
        
        self.logger.info(f"Policy engine initialized with {len(self._policies)} policies")
    
    def _load_default_policies(self):
        """Load default policies"""
        # Harmful content filter
        self.register_policy(Policy(
            policy_id="harmful_content",
            name="Harmful Content Filter",
            policy_type=PolicyType.CONTENT_FILTER,
            description="Block harmful or offensive content",
            rules=[
                {'type': 'keyword', 'keywords': ['violence', 'hate', 'illegal']},
                {'type': 'regex', 'pattern': r'\b(harmful|offensive|explicit)\b'},
            ],
            action=PolicyAction.BLOCK,
            severity="high",
        ))
        
        # PII protection
        self.register_policy(Policy(
            policy_id="pii_protection",
            name="PII Protection",
            policy_type=PolicyType.REGULATORY,
            description="Protect personally identifiable information",
            rules=[
                {'type': 'custom', 'function': 'check_pii'},
            ],
            action=PolicyAction.REDACT,
            severity="critical",
        ))
        
        # Data retention
        self.register_policy(Policy(
            policy_id="data_retention_30d",
            name="30-Day Data Retention",
            policy_type=PolicyType.DATA_RETENTION,
            description="Delete data older than 30 days",
            rules=[
                {'type': 'age', 'max_age_days': 30},
            ],
            action=PolicyAction.WARN,
            severity="medium",
        ))
    
    def register_policy(self, policy: Policy):
        """Register a policy"""
        self._policies[policy.policy_id] = policy
        self._save_policy(policy)
        self.logger.info(f"Registered policy: {policy.policy_id} ({policy.name})")
    
    def register_custom_rule(self, name: str, function: Callable[[str, Dict], bool]):
        """
        Register a custom rule function.
        
        Args:
            name: Rule name
            function: Function that takes (content, metadata) and returns True if violated
        """
        self._custom_rules[name] = function
        self.logger.info(f"Registered custom rule: {name}")
    
    def check_violations(
        self,
        content: str,
        metadata: Optional[Dict] = None,
        policy_ids: Optional[List[str]] = None,
    ) -> List[PolicyViolation]:
        """
        Check content against policies.
        
        Args:
            content: Content to check
            metadata: Additional metadata for policy evaluation
            policy_ids: Specific policies to check (all if None)
            
        Returns:
            violations: List of policy violations
        """
        metadata = metadata or {}
        violations = []
        
        # Determine which policies to check
        policies_to_check = (
            [self._policies[pid] for pid in policy_ids if pid in self._policies]
            if policy_ids
            else list(self._policies.values())
        )
        
        # Check each policy
        for policy in policies_to_check:
            if not policy.enabled:
                continue
            
            self.total_checks += 1
            
            # Check rules
            violated = False
            reason = ""
            
            for rule in policy.rules:
                rule_type = rule.get('type')
                
                if rule_type == 'keyword':
                    keywords = rule.get('keywords', [])
                    for keyword in keywords:
                        if keyword.lower() in content.lower():
                            violated = True
                            reason = f"Keyword match: {keyword}"
                            break
                
                elif rule_type == 'regex':
                    pattern = rule.get('pattern')
                    if pattern and re.search(pattern, content, re.IGNORECASE):
                        violated = True
                        reason = f"Regex match: {pattern}"
                        break
                
                elif rule_type == 'custom':
                    func_name = rule.get('function')
                    if func_name in self._custom_rules:
                        if self._custom_rules[func_name](content, metadata):
                            violated = True
                            reason = f"Custom rule: {func_name}"
                            break
                
                elif rule_type == 'age':
                    max_age_days = rule.get('max_age_days')
                    created_at = metadata.get('created_at')
                    if created_at and max_age_days:
                        age_days = (datetime.now() - created_at).days
                        if age_days > max_age_days:
                            violated = True
                            reason = f"Data age {age_days} days exceeds limit {max_age_days}"
                            break
            
            # Record violation if found
            if violated:
                from uuid import uuid4
                violation = PolicyViolation(
                    violation_id=str(uuid4()),
                    policy_id=policy.policy_id,
                    policy_name=policy.name,
                    timestamp=datetime.now(),
                    content_snippet=content[:100] + "..." if len(content) > 100 else content,
                    reason=reason,
                    severity=policy.severity,
                    action_taken=policy.action,
                    metadata=metadata,
                )
                violations.append(violation)
                self.total_violations += 1
                
                self.logger.warning(
                    f"Policy violation: {policy.name} - {reason}"
                )
        
        return violations
    
    def _save_policy(self, policy: Policy):
        """Save policy to disk"""
        policy_file = self.storage_path / f"{policy.policy_id}.json"
        with open(policy_file, 'w') as f:
            json.dump(policy.to_dict(), f, indent=2)
    
    def get_statistics(self) -> Dict:
        """Get policy engine statistics"""
        return {
            'total_policies': len(self._policies),
            'enabled_policies': sum(1 for p in self._policies.values() if p.enabled),
            'total_checks': self.total_checks,
            'total_violations': self.total_violations,
        }
