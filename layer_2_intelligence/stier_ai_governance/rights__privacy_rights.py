# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AI_GOVERNANCE_CORE - Privacy Rights
# ═══════════════════════════════════════════════════════════════════════════════

"""
Privacy rights management.

Manages privacy expectations and enforcement.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional


class PrivacyLevel(Enum):
    """Privacy levels."""
    PUBLIC = "public"
    INTERNAL = "internal"
    CONFIDENTIAL = "confidential"
    RESTRICTED = "restricted"
    TOP_SECRET = "top_secret"


class DataCategory(Enum):
    """Categories of data for privacy."""
    GENERAL = "general"
    SENSITIVE = "sensitive"
    SPECIAL = "special"
    BIOMETRIC = "biometric"
    GENETIC = "genetic"
    HEALTH = "health"
    FINANCIAL = "financial"
    LOCATION = "location"


@dataclass
class PrivacyRight:
    """Privacy right definition."""
    id: str
    name: str
    description: str
    data_categories: List[DataCategory]
    minimum_level: PrivacyLevel
    requirements: List[str] = field(default_factory=list)


@dataclass
class PrivacyViolation:
    """Record of privacy violation."""
    id: str
    right_id: str
    data_category: DataCategory
    severity: str
    details: Dict[str, Any]
    remediation: Optional[str] = None
    timestamp: datetime = field(default_factory=datetime.now)


class PrivacyRights:
    """
    Privacy rights management.
    
    Enforces privacy expectations and rights.
    """
    
    def __init__(self):
        self._rights: Dict[str, PrivacyRight] = {}
        self._violations: List[PrivacyViolation] = []
        self._data_classifications: Dict[str, PrivacyLevel] = {}
        self._violation_counter = 0
        
        # Initialize default privacy rights
        self._init_default_rights()
        
        # Statistics
        self._stats = {
            "total_checks": 0,
            "violations": 0,
            "by_category": {},
        }
    
    def _init_default_rights(self) -> None:
        """Initialize default privacy rights."""
        defaults = [
            PrivacyRight(
                id="notice",
                name="Right to Notice",
                description="Right to be informed about data collection",
                data_categories=[DataCategory.GENERAL],
                minimum_level=PrivacyLevel.INTERNAL,
                requirements=["privacy_notice", "purpose_specification"],
            ),
            PrivacyRight(
                id="choice",
                name="Right to Choice",
                description="Right to opt out of data collection",
                data_categories=[DataCategory.GENERAL, DataCategory.SENSITIVE],
                minimum_level=PrivacyLevel.INTERNAL,
                requirements=["opt_out_mechanism", "preference_management"],
            ),
            PrivacyRight(
                id="security",
                name="Right to Security",
                description="Right to have data securely stored",
                data_categories=[DataCategory.SENSITIVE, DataCategory.SPECIAL],
                minimum_level=PrivacyLevel.CONFIDENTIAL,
                requirements=["encryption", "access_control", "audit_trail"],
            ),
            PrivacyRight(
                id="minimization",
                name="Right to Data Minimization",
                description="Right to have only necessary data collected",
                data_categories=[DataCategory.GENERAL],
                minimum_level=PrivacyLevel.INTERNAL,
                requirements=["purpose_limitation", "retention_limits"],
            ),
            PrivacyRight(
                id="special_protection",
                name="Special Category Protection",
                description="Enhanced protection for special category data",
                data_categories=[
                    DataCategory.BIOMETRIC,
                    DataCategory.GENETIC,
                    DataCategory.HEALTH,
                ],
                minimum_level=PrivacyLevel.RESTRICTED,
                requirements=["explicit_consent", "legal_basis", "additional_safeguards"],
            ),
        ]
        
        for right in defaults:
            self._rights[right.id] = right
    
    def check_compliance(
        self,
        data_category: DataCategory,
        current_level: PrivacyLevel,
        context: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Check privacy compliance for data handling."""
        self._stats["total_checks"] += 1
        
        cat_key = data_category.value
        self._stats["by_category"][cat_key] = self._stats["by_category"].get(cat_key, 0) + 1
        
        violations: List[Dict[str, Any]] = []
        warnings: List[str] = []
        
        for right in self._rights.values():
            if data_category not in right.data_categories:
                continue
            
            # Check privacy level
            level_values = list(PrivacyLevel)
            current_idx = level_values.index(current_level)
            required_idx = level_values.index(right.minimum_level)
            
            if current_idx < required_idx:
                violations.append({
                    "right_id": right.id,
                    "issue": f"Privacy level {current_level.value} below required {right.minimum_level.value}",
                })
            
            # Check requirements
            for req in right.requirements:
                if not context.get(req):
                    warnings.append(f"Missing requirement for {right.name}: {req}")
        
        # Record violations
        for violation in violations:
            self._record_violation(
                right_id=violation["right_id"],
                data_category=data_category,
                severity="high",
                details=violation,
            )
        
        return {
            "compliant": len(violations) == 0,
            "violations": violations,
            "warnings": warnings,
            "data_category": data_category.value,
            "current_level": current_level.value,
        }
    
    def _record_violation(
        self,
        right_id: str,
        data_category: DataCategory,
        severity: str,
        details: Dict[str, Any],
    ) -> PrivacyViolation:
        """Record a privacy violation."""
        self._violation_counter += 1
        self._stats["violations"] += 1
        
        violation = PrivacyViolation(
            id=f"PV-{self._violation_counter:06d}",
            right_id=right_id,
            data_category=data_category,
            severity=severity,
            details=details,
        )
        
        self._violations.append(violation)
        return violation
    
    def classify_data(
        self,
        data_id: str,
        level: PrivacyLevel,
    ) -> None:
        """Classify data with a privacy level."""
        self._data_classifications[data_id] = level
    
    def get_classification(self, data_id: str) -> Optional[PrivacyLevel]:
        """Get privacy classification for data."""
        return self._data_classifications.get(data_id)
    
    def get_required_level(self, data_category: DataCategory) -> PrivacyLevel:
        """Get minimum required privacy level for data category."""
        max_level = PrivacyLevel.PUBLIC
        
        for right in self._rights.values():
            if data_category in right.data_categories:
                level_values = list(PrivacyLevel)
                if level_values.index(right.minimum_level) > level_values.index(max_level):
                    max_level = right.minimum_level
        
        return max_level
    
    def add_right(self, right: PrivacyRight) -> None:
        """Add a privacy right."""
        self._rights[right.id] = right
    
    def get_right(self, right_id: str) -> Optional[PrivacyRight]:
        """Get a privacy right by ID."""
        return self._rights.get(right_id)
    
    def get_violations(
        self,
        data_category: Optional[DataCategory] = None,
        limit: int = 100,
    ) -> List[PrivacyViolation]:
        """Get privacy violations."""
        results = self._violations
        
        if data_category:
            results = [v for v in results if v.data_category == data_category]
        
        return results[-limit:]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get privacy rights statistics."""
        return {
            **self._stats,
            "total_rights": len(self._rights),
            "classifications": len(self._data_classifications),
            "compliance_rate": (
                1 - self._stats["violations"] / self._stats["total_checks"]
                if self._stats["total_checks"] > 0
                else 1.0
            ),
        }
