"""
Financial Reporting Analysis Module
===================================

Earnings quality analysis, revenue recognition testing,
accrual analysis, and financial statement manipulation detection.

Author: Veritaxis Framework
Date: November 2, 2025
"""

from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from typing import Dict, List, Optional, Any


class ManipulationType(Enum):
    """Types of financial statement manipulation"""
    REVENUE_RECOGNITION = "revenue_recognition"
    EXPENSE_CAPITALIZATION = "expense_capitalization"
    COOKIE_JAR_RESERVES = "cookie_jar_reserves"
    CHANNEL_STUFFING = "channel_stuffing"
    ROUND_TRIPPING = "round_tripping"
    BILL_AND_HOLD = "bill_and_hold"
    RELATED_PARTY = "related_party_transactions"


class EarningsQualityAnalyzer:
    """Analyze earnings quality"""
    
    def __init__(self):
        self.quality_score = 0.0
        self.flags: List[str] = []
        
    def analyze(self, financial_data: Dict[str, float]) -> Dict[str, Any]:
        """Analyze earnings quality"""
        score = 100.0
        flags = []
        
        # Accrual ratio
        if 'net_income' in financial_data and 'cash_from_operations' in financial_data:
            accrual_ratio = (
                (financial_data['net_income'] - financial_data['cash_from_operations']) /
                abs(financial_data['net_income'])
                if financial_data['net_income'] != 0 else 0
            )
            
            if abs(accrual_ratio) > 0.10:
                score -= 20
                flags.append(f"High accrual ratio: {accrual_ratio:.2%}")
        
        # Days sales outstanding trend
        if 'accounts_receivable' in financial_data and 'revenue' in financial_data:
            dso = (financial_data['accounts_receivable'] / financial_data['revenue']) * 365
            if dso > 90:
                score -= 15
                flags.append(f"High DSO: {dso:.0f} days")
        
        # Asset quality
        if 'intangible_assets' in financial_data and 'total_assets' in financial_data:
            intangible_ratio = financial_data['intangible_assets'] / financial_data['total_assets']
            if intangible_ratio > 0.30:
                score -= 10
                flags.append(f"High intangibles: {intangible_ratio:.1%}")
        
        self.quality_score = max(0, score)
        self.flags = flags
        
        return {
            "earnings_quality_score": self.quality_score,
            "quality_rating": self._get_rating(self.quality_score),
            "flags": flags
        }
    
    def _get_rating(self, score: float) -> str:
        """Convert score to rating"""
        if score >= 80:
            return "HIGH"
        elif score >= 60:
            return "MEDIUM"
        else:
            return "LOW"


class RevenueRecognitionTester:
    """Test revenue recognition practices"""
    
    def __init__(self):
        self.issues: List[Dict[str, Any]] = []
        
    def test_revenue(self, revenue_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Test revenue transactions"""
        issues = []
        
        for rev in revenue_data:
            # Test 1: Revenue without delivery
            if not rev.get('delivered', False) and rev.get('recognized', False):
                issues.append({
                    "type": "revenue_without_delivery",
                    "transaction_id": rev.get('id'),
                    "amount": rev.get('amount'),
                    "severity": "HIGH"
                })
            
            # Test 2: Revenue to related parties
            if rev.get('related_party', False):
                issues.append({
                    "type": "related_party_revenue",
                    "transaction_id": rev.get('id'),
                    "amount": rev.get('amount'),
                    "severity": "MEDIUM"
                })
            
            # Test 3: Round-trip transactions
            if rev.get('round_trip', False):
                issues.append({
                    "type": "round_trip",
                    "transaction_id": rev.get('id'),
                    "amount": rev.get('amount'),
                    "severity": "CRITICAL"
                })
        
        self.issues = issues
        
        return {
            "total_tested": len(revenue_data),
            "issues_found": len(issues),
            "total_questionable_revenue": sum(i['amount'] for i in issues),
            "issues": issues
        }


class AccrualAnalyzer:
    """Analyze accruals for manipulation"""
    
    def __init__(self):
        self.discretionary_accruals = 0.0
        
    def calculate_discretionary_accruals(
        self,
        current_accruals: float,
        prior_accruals: float,
        revenue_change: float
    ) -> Dict[str, Any]:
        """
        Calculate discretionary (abnormal) accruals using simplified Jones Model
        """
        # Expected accruals based on revenue change
        expected_accruals = prior_accruals * (1 + revenue_change)
        
        # Discretionary accruals = actual - expected
        discretionary = current_accruals - expected_accruals
        
        self.discretionary_accruals = discretionary
        
        # High discretionary accruals may indicate earnings management
        manipulation_risk = "HIGH" if abs(discretionary) > abs(expected_accruals) * 0.10 else "LOW"
        
        return {
            "current_accruals": current_accruals,
            "expected_accruals": expected_accruals,
            "discretionary_accruals": discretionary,
            "manipulation_risk": manipulation_risk
        }


class DisclosureReviewer:
    """Review financial statement disclosures"""
    
    def __init__(self):
        self.disclosure_issues: List[str] = []
        
    def review(self, disclosures: Dict[str, Any]) -> Dict[str, Any]:
        """Review disclosures for adequacy"""
        issues = []
        
        # Check required disclosures
        required = [
            'related_party_transactions',
            'contingent_liabilities',
            'significant_accounting_policies',
            'subsequent_events'
        ]
        
        for item in required:
            if item not in disclosures or not disclosures[item]:
                issues.append(f"Missing or inadequate disclosure: {item}")
        
        # Check for vague language
        for key, value in disclosures.items():
            if isinstance(value, str):
                if any(word in value.lower() for word in ['approximately', 'estimated', 'uncertain']):
                    issues.append(f"Vague disclosure in {key}: contains uncertain language")
        
        self.disclosure_issues = issues
        
        return {
            "total_disclosures": len(disclosures),
            "issues_found": len(issues),
            "issues": issues,
            "disclosure_quality": "LOW" if len(issues) > 3 else "ADEQUATE"
        }


class RestatementDetector:
    """Detect potential need for restatements"""
    
    def __init__(self):
        self.restatement_triggers: List[Dict[str, Any]] = []
        
    def analyze(
        self,
        current_financials: Dict[str, float],
        prior_financials: Dict[str, float]
    ) -> Dict[str, Any]:
        """Analyze for restatement triggers"""
        triggers = []
        
        # Compare key metrics
        for metric in ['revenue', 'net_income', 'assets']:
            if metric in current_financials and metric in prior_financials:
                change_pct = (
                    (current_financials[metric] - prior_financials[metric]) /
                    abs(prior_financials[metric])
                    if prior_financials[metric] != 0 else 0
                )
                
                # Unusual changes may indicate errors
                if abs(change_pct) > 0.50:  # >50% change
                    triggers.append({
                        "metric": metric,
                        "change_pct": change_pct * 100,
                        "reason": f"Unusual {metric} change",
                        "severity": "HIGH" if abs(change_pct) > 1.0 else "MEDIUM"
                    })
        
        self.restatement_triggers = triggers
        
        return {
            "triggers_found": len(triggers),
            "triggers": triggers,
            "restatement_likely": len(triggers) > 2
        }


class ManipulationDetector:
    """Detect financial statement manipulation"""
    
    BENEISH_M_SCORE_THRESHOLDS = {
        'manipulator': -2.22,  # Score > -2.22 suggests manipulation
        'non_manipulator': -2.22
    }
    
    def __init__(self):
        self.m_score = 0.0
        self.red_flags: List[str] = []
        
    def calculate_beneish_m_score(
        self,
        financial_ratios: Dict[str, float]
    ) -> Dict[str, Any]:
        """
        Calculate Beneish M-Score for earnings manipulation detection
        Simplified version using available ratios
        """
        # M-Score = -4.84 + 0.920*DSRI + 0.528*GMI + 0.404*AQI + 0.892*SGI + 
        #           0.115*DEPI - 0.172*SGAI + 4.679*TATA - 0.327*LVGI
        
        # For simplification, use available ratios
        dsri = financial_ratios.get('days_sales_receivable_index', 1.0)
        gmi = financial_ratios.get('gross_margin_index', 1.0)
        aqi = financial_ratios.get('asset_quality_index', 1.0)
        sgi = financial_ratios.get('sales_growth_index', 1.0)
        
        # Simplified M-Score calculation
        m_score = -4.84 + (0.920 * dsri) + (0.528 * gmi) + (0.404 * aqi) + (0.892 * sgi)
        
        self.m_score = m_score
        
        # Interpret score
        is_manipulator = m_score > self.BENEISH_M_SCORE_THRESHOLDS['manipulator']
        
        return {
            "m_score": m_score,
            "threshold": self.BENEISH_M_SCORE_THRESHOLDS['manipulator'],
            "manipulation_likely": is_manipulator,
            "risk_level": "HIGH" if is_manipulator else "LOW"
        }
    
    def detect_manipulation_patterns(
        self,
        transactions: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Detect common manipulation patterns"""
        patterns = {
            ManipulationType.CHANNEL_STUFFING: 0,
            ManipulationType.ROUND_TRIPPING: 0,
            ManipulationType.BILL_AND_HOLD: 0
        }
        
        for trans in transactions:
            # Channel stuffing: large sales near period end
            if trans.get('near_period_end', False) and trans.get('amount', 0) > 100000:
                patterns[ManipulationType.CHANNEL_STUFFING] += 1
            
            # Round-tripping
            if trans.get('round_trip', False):
                patterns[ManipulationType.ROUND_TRIPPING] += 1
            
            # Bill and hold
            if trans.get('bill_and_hold', False):
                patterns[ManipulationType.BILL_AND_HOLD] += 1
        
        detected = {k.value: v for k, v in patterns.items() if v > 0}
        
        return {
            "patterns_detected": len(detected),
            "patterns": detected,
            "manipulation_score": sum(detected.values()) * 10
        }
