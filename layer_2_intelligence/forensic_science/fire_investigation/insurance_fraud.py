"""
Insurance Fraud Detection Module
=================================

Detection of insurance fraud indicators, claim analysis,
financial motive investigation for arson-for-profit cases.

Author: Veritaxis Framework
Date: November 2, 2025
"""

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from typing import Dict, List, Optional, Any
from uuid import uuid4


class FraudIndicatorType(Enum):
    """Types of insurance fraud indicators"""
    OVER_INSURANCE = "over_insurance"
    RECENT_INCREASE = "recent_increase"
    MULTIPLE_POLICIES = "multiple_policies"
    FINANCIAL_DISTRESS = "financial_distress"
    SUSPICIOUS_TIMING = "suspicious_timing"
    REMOVED_PROPERTY = "removed_property"
    INFLATED_CLAIM = "inflated_claim"
    PRIOR_CLAIMS = "prior_claims"
    FALSE_STATEMENTS = "false_statements"
    OWNERSHIP_CHANGES = "ownership_changes"


class ClaimStatus(Enum):
    """Insurance claim status"""
    FILED = "filed"
    UNDER_INVESTIGATION = "under_investigation"
    APPROVED = "approved"
    DENIED = "denied"
    PENDING = "pending"
    WITHDRAWN = "withdrawn"


@dataclass
class InsurancePolicy:
    """Insurance policy information"""
    policy_id: str = field(default_factory=lambda: str(uuid4()))
    policy_number: str = ""
    carrier: str = ""
    policy_type: str = ""  # Property, contents, business interruption
    
    # Coverage
    coverage_amount: float = 0.0
    deductible: float = 0.0
    effective_date: Optional[datetime] = None
    expiration_date: Optional[datetime] = None
    
    # History
    issue_date: Optional[datetime] = None
    recent_changes: List[Dict[str, Any]] = field(default_factory=list)
    
    # Premium
    annual_premium: float = 0.0
    payment_status: str = ""
    
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class InsuranceClaim:
    """Insurance claim"""
    claim_id: str = field(default_factory=lambda: str(uuid4()))
    policy_id: str = ""
    claim_number: str = ""
    
    # Claim details
    loss_date: datetime = field(default_factory=datetime.now)
    claim_date: Optional[datetime] = None
    claimed_amount: float = 0.0
    
    # Categories
    structure_loss: float = 0.0
    contents_loss: float = 0.0
    additional_living_expenses: float = 0.0
    business_interruption: float = 0.0
    
    # Status
    status: ClaimStatus = ClaimStatus.FILED
    adjuster: str = ""
    
    # Investigation
    investigation_opened: bool = False
    investigation_findings: List[str] = field(default_factory=list)
    
    # Documentation
    supporting_docs: List[str] = field(default_factory=list)
    inventory_provided: bool = False
    
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class FraudIndicator:
    """Insurance fraud indicator"""
    indicator_type: FraudIndicatorType
    description: str
    severity: str = "MEDIUM"  # LOW, MEDIUM, HIGH
    evidence: List[str] = field(default_factory=list)
    weight: float = 1.0  # 0-10 scale


class InsuranceFraudDetector:
    """Detect insurance fraud indicators"""
    
    def __init__(self, case_number: str):
        self.case_number = case_number
        self.policies: Dict[str, InsurancePolicy] = {}
        self.claims: Dict[str, InsuranceClaim] = {}
        self.fraud_indicators: List[FraudIndicator] = []
        self.total_fraud_score = 0.0
        
    def add_policy(
        self,
        policy_number: str,
        carrier: str,
        policy_type: str,
        coverage_amount: float
    ) -> InsurancePolicy:
        """Add insurance policy"""
        policy = InsurancePolicy(
            policy_number=policy_number,
            carrier=carrier,
            policy_type=policy_type,
            coverage_amount=coverage_amount
        )
        
        self.policies[policy.policy_id] = policy
        return policy
    
    def add_claim(
        self,
        policy_id: str,
        claim_number: str,
        loss_date: datetime,
        claimed_amount: float
    ) -> Optional[InsuranceClaim]:
        """Add insurance claim"""
        if policy_id not in self.policies:
            return None
        
        claim = InsuranceClaim(
            policy_id=policy_id,
            claim_number=claim_number,
            loss_date=loss_date,
            claim_date=datetime.now(),
            claimed_amount=claimed_amount
        )
        
        self.claims[claim.claim_id] = claim
        return claim
    
    def check_over_insurance(
        self,
        policy_id: str,
        actual_property_value: float
    ) -> Optional[FraudIndicator]:
        """Check for over-insurance"""
        if policy_id not in self.policies:
            return None
        
        policy = self.policies[policy_id]
        coverage = policy.coverage_amount
        
        if coverage <= actual_property_value:
            return None
        
        over_insurance_ratio = coverage / actual_property_value
        
        if over_insurance_ratio < 1.2:  # Less than 20% over
            return None
        
        # Determine severity
        if over_insurance_ratio >= 2.0:
            severity = "HIGH"
            weight = 8.0
        elif over_insurance_ratio >= 1.5:
            severity = "HIGH"
            weight = 6.0
        else:
            severity = "MEDIUM"
            weight = 4.0
        
        indicator = FraudIndicator(
            indicator_type=FraudIndicatorType.OVER_INSURANCE,
            description=f"Property insured for {over_insurance_ratio:.1f}x actual value",
            severity=severity,
            weight=weight,
            evidence=[
                f"Coverage: ${coverage:,.2f}",
                f"Actual value: ${actual_property_value:,.2f}",
                f"Ratio: {over_insurance_ratio:.2f}"
            ]
        )
        
        self.fraud_indicators.append(indicator)
        self.total_fraud_score += weight
        
        return indicator
    
    def check_recent_coverage_increase(
        self,
        policy_id: str,
        days_before_fire: int = 180
    ) -> Optional[FraudIndicator]:
        """Check for recent coverage increase"""
        if policy_id not in self.policies:
            return None
        
        policy = self.policies[policy_id]
        
        if not policy.recent_changes:
            return None
        
        # Check for increases within timeframe
        recent_increases = [
            change for change in policy.recent_changes
            if change.get("type") == "coverage_increase"
            and change.get("days_before_loss", 999) <= days_before_fire
        ]
        
        if not recent_increases:
            return None
        
        # Most recent increase
        latest = recent_increases[0]
        days_before = latest.get("days_before_loss", 0)
        increase_amount = latest.get("increase_amount", 0)
        
        # Determine severity
        if days_before <= 30:
            severity = "HIGH"
            weight = 7.0
        elif days_before <= 90:
            severity = "HIGH"
            weight = 5.0
        else:
            severity = "MEDIUM"
            weight = 3.0
        
        indicator = FraudIndicator(
            indicator_type=FraudIndicatorType.RECENT_INCREASE,
            description=f"Coverage increased ${increase_amount:,.2f} just {days_before} days before fire",
            severity=severity,
            weight=weight,
            evidence=[f"Increase date: {days_before} days before loss"]
        )
        
        self.fraud_indicators.append(indicator)
        self.total_fraud_score += weight
        
        return indicator
    
    def check_financial_distress(
        self,
        bankruptcy_filed: bool = False,
        foreclosure_pending: bool = False,
        business_failing: bool = False,
        recent_liens: int = 0
    ) -> Optional[FraudIndicator]:
        """Check for financial distress"""
        distress_factors = []
        score = 0
        
        if bankruptcy_filed:
            distress_factors.append("Bankruptcy filed")
            score += 3
        
        if foreclosure_pending:
            distress_factors.append("Foreclosure pending")
            score += 3
        
        if business_failing:
            distress_factors.append("Business experiencing financial difficulties")
            score += 2
        
        if recent_liens > 0:
            distress_factors.append(f"{recent_liens} recent lien(s)")
            score += min(recent_liens, 3)
        
        if not distress_factors:
            return None
        
        severity = "HIGH" if score >= 5 else "MEDIUM"
        weight = min(score * 1.5, 10)
        
        indicator = FraudIndicator(
            indicator_type=FraudIndicatorType.FINANCIAL_DISTRESS,
            description="Owner experiencing significant financial distress",
            severity=severity,
            weight=weight,
            evidence=distress_factors
        )
        
        self.fraud_indicators.append(indicator)
        self.total_fraud_score += weight
        
        return indicator
    
    def check_removed_property(
        self,
        high_value_items_removed: List[str],
        removal_timing: str = "before_fire"
    ) -> Optional[FraudIndicator]:
        """Check for suspicious property removal"""
        if not high_value_items_removed:
            return None
        
        if removal_timing != "before_fire":
            return None
        
        severity = "HIGH" if len(high_value_items_removed) >= 3 else "MEDIUM"
        weight = min(len(high_value_items_removed) * 2, 10)
        
        indicator = FraudIndicator(
            indicator_type=FraudIndicatorType.REMOVED_PROPERTY,
            description=f"{len(high_value_items_removed)} valuable items removed before fire",
            severity=severity,
            weight=weight,
            evidence=high_value_items_removed
        )
        
        self.fraud_indicators.append(indicator)
        self.total_fraud_score += weight
        
        return indicator
    
    def check_prior_claims(
        self,
        prior_fire_claims: int,
        years_period: int = 10
    ) -> Optional[FraudIndicator]:
        """Check for prior fire claims"""
        if prior_fire_claims == 0:
            return None
        
        severity = "HIGH" if prior_fire_claims >= 2 else "MEDIUM"
        weight = min(prior_fire_claims * 3, 10)
        
        indicator = FraudIndicator(
            indicator_type=FraudIndicatorType.PRIOR_CLAIMS,
            description=f"{prior_fire_claims} prior fire claim(s) in {years_period} years",
            severity=severity,
            weight=weight,
            evidence=[f"Claims in {years_period} year period: {prior_fire_claims}"]
        )
        
        self.fraud_indicators.append(indicator)
        self.total_fraud_score += weight
        
        return indicator
    
    def assess_fraud_likelihood(self) -> Dict[str, Any]:
        """Assess overall fraud likelihood"""
        if not self.fraud_indicators:
            return {
                "likelihood": "LOW",
                "confidence": 0.0,
                "total_score": 0,
                "indicator_count": 0
            }
        
        high_severity = sum(1 for i in self.fraud_indicators if i.severity == "HIGH")
        
        # Classify likelihood
        if self.total_fraud_score >= 20 and high_severity >= 3:
            likelihood = "VERY HIGH"
            confidence = 0.9
        elif self.total_fraud_score >= 15:
            likelihood = "HIGH"
            confidence = 0.75
        elif self.total_fraud_score >= 8:
            likelihood = "MODERATE"
            confidence = 0.5
        else:
            likelihood = "LOW"
            confidence = 0.25
        
        return {
            "likelihood": likelihood,
            "confidence": confidence,
            "total_score": self.total_fraud_score,
            "indicator_count": len(self.fraud_indicators),
            "high_severity_count": high_severity,
            "recommendation": "REFER TO SIU" if likelihood in ["HIGH", "VERY HIGH"] else "CONTINUE INVESTIGATION"
        }


class ClaimAnalyzer:
    """Analyze insurance claims"""
    
    @staticmethod
    def compare_claim_to_damage(
        claimed_amount: float,
        estimated_actual_damage: float
    ) -> Dict[str, Any]:
        """Compare claimed amount to actual damage"""
        if estimated_actual_damage == 0:
            return {"comparison": "UNABLE_TO_ASSESS"}
        
        ratio = claimed_amount / estimated_actual_damage
        
        if ratio <= 1.1:
            assessment = "REASONABLE"
            concern_level = "LOW"
        elif ratio <= 1.3:
            assessment = "SLIGHTLY_INFLATED"
            concern_level = "MODERATE"
        else:
            assessment = "SIGNIFICANTLY_INFLATED"
            concern_level = "HIGH"
        
        return {
            "claimed_amount": claimed_amount,
            "estimated_damage": estimated_actual_damage,
            "ratio": ratio,
            "assessment": assessment,
            "concern_level": concern_level,
            "difference": claimed_amount - estimated_actual_damage
        }
    
    @staticmethod
    def verify_inventory(
        claimed_items: List[Dict[str, Any]],
        purchase_receipts: List[str],
        photos_available: bool
    ) -> Dict[str, Any]:
        """Verify claimed inventory"""
        total_items = len(claimed_items)
        items_with_receipts = len(purchase_receipts)
        
        documentation_rate = items_with_receipts / total_items if total_items > 0 else 0
        
        if documentation_rate >= 0.8:
            credibility = "HIGH"
        elif documentation_rate >= 0.5:
            credibility = "MODERATE"
        else:
            credibility = "LOW"
        
        return {
            "total_items_claimed": total_items,
            "items_documented": items_with_receipts,
            "documentation_rate": documentation_rate,
            "photos_available": photos_available,
            "credibility": credibility
        }


class FinancialMotiveAnalyzer:
    """Analyze financial motive for arson"""
    
    @staticmethod
    def calculate_financial_gain(
        insurance_coverage: float,
        property_value: float,
        outstanding_mortgage: float,
        claim_expenses: float = 0
    ) -> Dict[str, Any]:
        """Calculate potential financial gain from fire"""
        # Net gain calculation
        insurance_payout = insurance_coverage
        debts_paid = outstanding_mortgage
        net_proceeds = insurance_payout - debts_paid - claim_expenses
        
        # Alternative: selling property
        sale_proceeds = property_value - outstanding_mortgage
        
        gain_from_fire = net_proceeds - sale_proceeds
        
        return {
            "insurance_payout": insurance_payout,
            "debts_paid": debts_paid,
            "net_insurance_proceeds": net_proceeds,
            "sale_proceeds_alternative": sale_proceeds,
            "financial_gain_from_fire": gain_from_fire,
            "fire_more_profitable": gain_from_fire > 0,
            "motive_strength": "STRONG" if gain_from_fire > 50000 else "MODERATE" if gain_from_fire > 10000 else "WEAK"
        }
    
    @staticmethod
    def assess_business_motive(
        business_profitable: bool,
        recent_losses: float,
        inventory_value: float,
        business_interruption_coverage: float
    ) -> Dict[str, Any]:
        """Assess business arson motive"""
        motive_factors = []
        score = 0
        
        if not business_profitable:
            motive_factors.append("Business unprofitable")
            score += 3
        
        if recent_losses > 0:
            motive_factors.append(f"Recent losses: ${recent_losses:,.2f}")
            score += 2
        
        if business_interruption_coverage > inventory_value:
            motive_factors.append("Business interruption coverage exceeds inventory")
            score += 2
        
        motive_strength = "STRONG" if score >= 5 else "MODERATE" if score >= 3 else "WEAK"
        
        return {
            "business_profitable": business_profitable,
            "recent_losses": recent_losses,
            "motive_factors": motive_factors,
            "motive_score": score,
            "motive_strength": motive_strength
        }
