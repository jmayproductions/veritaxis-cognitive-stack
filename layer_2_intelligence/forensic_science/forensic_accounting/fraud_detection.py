"""
Fraud Detection Module
======================

Advanced fraud detection using statistical analysis, machine learning,
and forensic accounting techniques including Benford's Law, red flag analysis,
and anomaly detection.

Classes:
--------
- BenfordsLawAnalyzer: First digit law analysis
- RedFlagAnalyzer: Fraud red flag detection
- DuplicateDetector: Identify duplicate transactions
- RatioAnalyzer: Financial ratio analysis
- AnomalyDetector: Statistical anomaly detection
- FraudDetector: Comprehensive fraud detection

Author: Veritaxis Framework
Date: November 2, 2025
"""

import asyncio
import math
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Dict, List, Optional, Set, Any, Tuple
import statistics


class FraudScheme(Enum):
    """Common fraud schemes"""
    BILLING_SCHEME = "billing_scheme"
    PAYROLL_FRAUD = "payroll_fraud"
    EXPENSE_REIMBURSEMENT = "expense_reimbursement"
    CHECK_TAMPERING = "check_tampering"
    SKIMMING = "skimming"
    CASH_LARCENY = "cash_larceny"
    REGISTER_DISBURSEMENT = "register_disbursement"
    FINANCIAL_STATEMENT_FRAUD = "financial_statement_fraud"
    CORRUPTION = "corruption"
    ASSET_MISAPPROPRIATION = "asset_misappropriation"
    INVENTORY_FRAUD = "inventory_fraud"
    REVENUE_RECOGNITION_FRAUD = "revenue_recognition_fraud"


class FraudIndicatorType(Enum):
    """Types of fraud indicators"""
    BEHAVIORAL = "behavioral"
    FINANCIAL = "financial"
    ANALYTICAL = "analytical"
    CONTROL_WEAKNESS = "control_weakness"
    LIFESTYLE = "lifestyle"


@dataclass
class FraudIndicator:
    """Individual fraud indicator/red flag"""
    id: str
    name: str
    description: str
    indicator_type: FraudIndicatorType
    severity: int  # 1-10
    related_schemes: List[FraudScheme] = field(default_factory=list)
    detection_method: str = ""
    evidence: List[str] = field(default_factory=list)
    score: float = 0.0
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def calculate_risk_contribution(self) -> float:
        """Calculate this indicator's contribution to overall risk"""
        return self.severity * self.score * len(self.evidence)


class BenfordsLawAnalyzer:
    """
    Benford's Law analysis for fraud detection.
    
    Benford's Law states that in many naturally occurring datasets,
    the first digit follows a logarithmic distribution.
    Deviation may indicate manipulation or fraud.
    """
    
    # Expected frequencies for first digits (Benford's Law)
    EXPECTED_FREQUENCIES = {
        1: 0.301,
        2: 0.176,
        3: 0.125,
        4: 0.097,
        5: 0.079,
        6: 0.067,
        7: 0.058,
        8: 0.051,
        9: 0.046
    }
    
    def __init__(self):
        self.results: Dict[str, Any] = {}
        
    def extract_first_digit(self, number: float) -> Optional[int]:
        """Extract first non-zero digit"""
        if number == 0:
            return None
        
        # Convert to positive and get first digit
        abs_num = abs(number)
        while abs_num < 1:
            abs_num *= 10
        
        first_digit = int(str(abs_num)[0])
        return first_digit if 1 <= first_digit <= 9 else None
    
    def analyze(self, data: List[float], field_name: str = "amounts") -> Dict[str, Any]:
        """
        Perform Benford's Law analysis on dataset
        
        Args:
            data: List of numeric values to analyze
            field_name: Name of field being analyzed
            
        Returns:
            Analysis results including chi-square test
        """
        # Extract first digits
        first_digits = []
        for value in data:
            digit = self.extract_first_digit(value)
            if digit is not None:
                first_digits.append(digit)
        
        if len(first_digits) < 30:
            return {
                "field": field_name,
                "sample_size": len(first_digits),
                "warning": "Sample size too small for reliable Benford's Law analysis (< 30)",
                "conforms_to_benford": None
            }
        
        # Calculate observed frequencies
        digit_counts = Counter(first_digits)
        total = len(first_digits)
        observed_freq = {d: digit_counts.get(d, 0) / total for d in range(1, 10)}
        
        # Chi-square test
        chi_square = 0.0
        for digit in range(1, 10):
            expected_count = self.EXPECTED_FREQUENCIES[digit] * total
            observed_count = digit_counts.get(digit, 0)
            chi_square += ((observed_count - expected_count) ** 2) / expected_count
        
        # Critical value for 8 degrees of freedom at 95% confidence: 15.507
        conforms = chi_square < 15.507
        
        # Calculate Maximum Absolute Deviation (MAD)
        mad = max(abs(observed_freq[d] - self.EXPECTED_FREQUENCIES[d]) 
                 for d in range(1, 10))
        
        results = {
            "field": field_name,
            "sample_size": total,
            "observed_frequencies": observed_freq,
            "expected_frequencies": self.EXPECTED_FREQUENCIES,
            "chi_square_statistic": chi_square,
            "critical_value_95pct": 15.507,
            "conforms_to_benford": conforms,
            "max_absolute_deviation": mad,
            "conformance_level": self._get_conformance_level(chi_square),
            "suspicious_digits": self._identify_suspicious_digits(observed_freq),
            "fraud_risk": "LOW" if conforms else "HIGH"
        }
        
        self.results[field_name] = results
        return results
    
    def _get_conformance_level(self, chi_square: float) -> str:
        """Determine conformance level"""
        if chi_square < 10:
            return "EXCELLENT"
        elif chi_square < 15.507:
            return "ACCEPTABLE"
        elif chi_square < 25:
            return "MARGINAL"
        else:
            return "POOR"
    
    def _identify_suspicious_digits(self, observed_freq: Dict[int, float]) -> List[int]:
        """Identify digits with suspicious frequencies"""
        suspicious = []
        for digit in range(1, 10):
            deviation = abs(observed_freq[digit] - self.EXPECTED_FREQUENCIES[digit])
            if deviation > 0.05:  # More than 5% deviation
                suspicious.append(digit)
        return suspicious


class RedFlagAnalyzer:
    """Analyze red flags and fraud indicators"""
    
    # Common red flag patterns
    RED_FLAGS = {
        # Behavioral red flags
        "living_beyond_means": FraudIndicator(
            "RF001", "Living Beyond Means",
            "Employee exhibits lifestyle inconsistent with salary",
            FraudIndicatorType.BEHAVIORAL, 7,
            [FraudScheme.ASSET_MISAPPROPRIATION, FraudScheme.CORRUPTION]
        ),
        "financial_difficulties": FraudIndicator(
            "RF002", "Financial Difficulties",
            "Employee experiencing financial stress or debt",
            FraudIndicatorType.BEHAVIORAL, 6,
            [FraudScheme.ASSET_MISAPPROPRIATION]
        ),
        "unusual_close_vendor": FraudIndicator(
            "RF003", "Unusually Close Relationship with Vendor",
            "Employee has close relationship with supplier",
            FraudIndicatorType.BEHAVIORAL, 8,
            [FraudScheme.BILLING_SCHEME, FraudScheme.CORRUPTION]
        ),
        
        # Financial red flags
        "round_dollar_amounts": FraudIndicator(
            "RF004", "Excessive Round Dollar Amounts",
            "Unusual frequency of round dollar transactions",
            FraudIndicatorType.FINANCIAL, 6,
            [FraudScheme.BILLING_SCHEME, FraudScheme.EXPENSE_REIMBURSEMENT]
        ),
        "just_under_threshold": FraudIndicator(
            "RF005", "Transactions Just Under Approval Threshold",
            "Pattern of transactions just below authorization limit",
            FraudIndicatorType.FINANCIAL, 8,
            [FraudScheme.BILLING_SCHEME, FraudScheme.CORRUPTION]
        ),
        "duplicate_payments": FraudIndicator(
            "RF006", "Duplicate Payments",
            "Same amount paid multiple times to vendor",
            FraudIndicatorType.ANALYTICAL, 9,
            [FraudScheme.BILLING_SCHEME]
        ),
        
        # Control weaknesses
        "segregation_violation": FraudIndicator(
            "RF007", "Segregation of Duties Violation",
            "Single person controls multiple incompatible functions",
            FraudIndicatorType.CONTROL_WEAKNESS, 9,
            [FraudScheme.FINANCIAL_STATEMENT_FRAUD, FraudScheme.ASSET_MISAPPROPRIATION]
        ),
        "override_controls": FraudIndicator(
            "RF008", "Management Override of Controls",
            "Controls bypassed by management",
            FraudIndicatorType.CONTROL_WEAKNESS, 10,
            [FraudScheme.FINANCIAL_STATEMENT_FRAUD]
        )
    }
    
    def __init__(self):
        self.detected_flags: List[FraudIndicator] = []
        
    def analyze_transaction_patterns(self, transactions: List[Dict[str, Any]]) -> List[FraudIndicator]:
        """Analyze transactions for red flags"""
        flags = []
        
        # Check for round dollar amounts
        round_count = sum(1 for t in transactions 
                         if t.get('amount', 0) % 1 == 0)
        if round_count / len(transactions) > 0.3:  # >30% round amounts
            flag = self.RED_FLAGS["round_dollar_amounts"]
            flag.score = round_count / len(transactions)
            flag.evidence.append(f"{round_count} of {len(transactions)} are round amounts")
            flags.append(flag)
        
        # Check for just-under-threshold pattern
        if 'approval_limit' in transactions[0]:
            threshold_games = sum(
                1 for t in transactions
                if 0.9 * t.get('approval_limit', float('inf')) <= t.get('amount', 0) < t.get('approval_limit', float('inf'))
            )
            if threshold_games > 5:
                flag = self.RED_FLAGS["just_under_threshold"]
                flag.score = threshold_games / len(transactions)
                flag.evidence.append(f"{threshold_games} transactions just under approval limit")
                flags.append(flag)
        
        self.detected_flags.extend(flags)
        return flags
    
    def calculate_fraud_risk_score(self) -> float:
        """Calculate overall fraud risk score (0-100)"""
        if not self.detected_flags:
            return 0.0
        
        total_risk = sum(flag.calculate_risk_contribution() 
                        for flag in self.detected_flags)
        
        # Normalize to 0-100 scale
        max_possible = len(self.detected_flags) * 10 * 1.0 * 5  # max severity * max score * avg evidence
        return min(100.0, (total_risk / max_possible) * 100)


class DuplicateDetector:
    """Detect duplicate transactions and payments"""
    
    def __init__(self, tolerance: float = 0.01):
        """
        Args:
            tolerance: Amount tolerance for considering duplicates (default 1 cent)
        """
        self.tolerance = tolerance
        self.duplicates: List[Dict[str, Any]] = []
        
    def find_duplicates(
        self,
        transactions: List[Dict[str, Any]],
        match_fields: List[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Find duplicate transactions
        
        Args:
            transactions: List of transaction dicts
            match_fields: Fields to match on (default: amount, vendor, date)
            
        Returns:
            List of duplicate groups
        """
        if match_fields is None:
            match_fields = ['amount', 'vendor', 'date']
        
        # Group transactions by match criteria
        groups = defaultdict(list)
        
        for trans in transactions:
            # Create key from match fields
            key_parts = []
            for field in match_fields:
                value = trans.get(field)
                if field == 'amount' and isinstance(value, (int, float)):
                    # Round amount to tolerance
                    value = round(value / self.tolerance) * self.tolerance
                key_parts.append(str(value))
            
            key = "|".join(key_parts)
            groups[key].append(trans)
        
        # Identify duplicates (groups with > 1 transaction)
        duplicates = []
        for key, group in groups.items():
            if len(group) > 1:
                duplicates.append({
                    "key": key,
                    "count": len(group),
                    "transactions": group,
                    "total_amount": sum(t.get('amount', 0) for t in group),
                    "potential_fraud_amount": sum(t.get('amount', 0) for t in group[1:])  # All but first
                })
        
        self.duplicates = duplicates
        return duplicates
    
    def get_duplicate_summary(self) -> Dict[str, Any]:
        """Get summary of duplicate analysis"""
        return {
            "total_duplicate_groups": len(self.duplicates),
            "total_duplicate_transactions": sum(d['count'] for d in self.duplicates),
            "total_potential_fraud": sum(d['potential_fraud_amount'] for d in self.duplicates),
            "largest_duplicate_group": max((d['count'] for d in self.duplicates), default=0)
        }


class RatioAnalyzer:
    """Financial ratio analysis for fraud detection"""
    
    def __init__(self):
        self.ratios: Dict[str, float] = {}
        self.anomalies: List[Dict[str, Any]] = []
        
    def calculate_ratios(self, financial_data: Dict[str, float]) -> Dict[str, float]:
        """Calculate key financial ratios"""
        ratios = {}
        
        # Liquidity ratios
        if 'current_assets' in financial_data and 'current_liabilities' in financial_data:
            ratios['current_ratio'] = (
                financial_data['current_assets'] / financial_data['current_liabilities']
                if financial_data['current_liabilities'] != 0 else float('inf')
            )
        
        # Profitability ratios
        if 'net_income' in financial_data and 'revenue' in financial_data:
            ratios['profit_margin'] = (
                financial_data['net_income'] / financial_data['revenue']
                if financial_data['revenue'] != 0 else 0
            )
        
        # Activity ratios
        if 'cogs' in financial_data and 'inventory' in financial_data:
            ratios['inventory_turnover'] = (
                financial_data['cogs'] / financial_data['inventory']
                if financial_data['inventory'] != 0 else 0
            )
        
        if 'revenue' in financial_data and 'accounts_receivable' in financial_data:
            ratios['receivables_turnover'] = (
                financial_data['revenue'] / financial_data['accounts_receivable']
                if financial_data['accounts_receivable'] != 0 else 0
            )
        
        self.ratios = ratios
        return ratios
    
    def compare_to_industry(
        self,
        industry_benchmarks: Dict[str, Tuple[float, float]]
    ) -> List[Dict[str, Any]]:
        """
        Compare ratios to industry benchmarks
        
        Args:
            industry_benchmarks: Dict of ratio_name: (min, max) tuples
            
        Returns:
            List of anomalies found
        """
        anomalies = []
        
        for ratio_name, value in self.ratios.items():
            if ratio_name in industry_benchmarks:
                min_val, max_val = industry_benchmarks[ratio_name]
                
                if value < min_val or value > max_val:
                    deviation = min(
                        abs(value - min_val) / min_val if min_val != 0 else 0,
                        abs(value - max_val) / max_val if max_val != 0 else 0
                    )
                    
                    anomalies.append({
                        "ratio": ratio_name,
                        "value": value,
                        "benchmark_range": (min_val, max_val),
                        "deviation_pct": deviation * 100,
                        "risk_level": "HIGH" if deviation > 0.5 else "MEDIUM"
                    })
        
        self.anomalies = anomalies
        return anomalies


class AnomalyDetector:
    """Statistical anomaly detection using Z-scores and IQR"""
    
    def __init__(self, z_threshold: float = 3.0):
        """
        Args:
            z_threshold: Z-score threshold for anomalies (default: 3 standard deviations)
        """
        self.z_threshold = z_threshold
        self.anomalies: List[Dict[str, Any]] = []
        
    def detect_zscore_anomalies(
        self,
        data: List[float],
        labels: Optional[List[str]] = None
    ) -> List[Dict[str, Any]]:
        """Detect anomalies using Z-score method"""
        if len(data) < 3:
            return []
        
        mean = statistics.mean(data)
        stdev = statistics.stdev(data)
        
        if stdev == 0:
            return []
        
        anomalies = []
        for i, value in enumerate(data):
            z_score = (value - mean) / stdev
            
            if abs(z_score) > self.z_threshold:
                anomalies.append({
                    "index": i,
                    "label": labels[i] if labels else f"Item {i}",
                    "value": value,
                    "z_score": z_score,
                    "mean": mean,
                    "stdev": stdev,
                    "deviation_pct": abs((value - mean) / mean * 100) if mean != 0 else 0
                })
        
        return anomalies
    
    def detect_iqr_anomalies(
        self,
        data: List[float],
        labels: Optional[List[str]] = None
    ) -> List[Dict[str, Any]]:
        """Detect anomalies using Interquartile Range (IQR) method"""
        if len(data) < 4:
            return []
        
        sorted_data = sorted(data)
        q1_idx = len(sorted_data) // 4
        q3_idx = 3 * len(sorted_data) // 4
        
        q1 = sorted_data[q1_idx]
        q3 = sorted_data[q3_idx]
        iqr = q3 - q1
        
        lower_bound = q1 - 1.5 * iqr
        upper_bound = q3 + 1.5 * iqr
        
        anomalies = []
        for i, value in enumerate(data):
            if value < lower_bound or value > upper_bound:
                anomalies.append({
                    "index": i,
                    "label": labels[i] if labels else f"Item {i}",
                    "value": value,
                    "q1": q1,
                    "q3": q3,
                    "iqr": iqr,
                    "lower_bound": lower_bound,
                    "upper_bound": upper_bound,
                    "outlier_type": "LOW" if value < lower_bound else "HIGH"
                })
        
        return anomalies


class FraudDetector:
    """Comprehensive fraud detection orchestrator"""
    
    def __init__(self):
        self.benford = BenfordsLawAnalyzer()
        self.red_flags = RedFlagAnalyzer()
        self.duplicates = DuplicateDetector()
        self.ratios = RatioAnalyzer()
        self.anomalies = AnomalyDetector()
        
    async def comprehensive_analysis(
        self,
        transactions: List[Dict[str, Any]],
        financial_data: Optional[Dict[str, float]] = None,
        industry_benchmarks: Optional[Dict[str, Tuple[float, float]]] = None
    ) -> Dict[str, Any]:
        """
        Run comprehensive fraud detection analysis
        
        Args:
            transactions: Transaction data
            financial_data: Financial statement data
            industry_benchmarks: Industry ratio benchmarks
            
        Returns:
            Comprehensive fraud risk assessment
        """
        results = {
            "timestamp": datetime.now().isoformat(),
            "transaction_count": len(transactions),
            "tests_performed": []
        }
        
        # Benford's Law analysis
        amounts = [t.get('amount', 0) for t in transactions if t.get('amount')]
        if amounts:
            benford_results = self.benford.analyze(amounts, "transaction_amounts")
            results["benford_analysis"] = benford_results
            results["tests_performed"].append("Benford's Law")
        
        # Red flag analysis
        red_flag_results = self.red_flags.analyze_transaction_patterns(transactions)
        results["red_flags"] = {
            "count": len(red_flag_results),
            "flags": [
                {
                    "id": flag.id,
                    "name": flag.name,
                    "severity": flag.severity,
                    "score": flag.score,
                    "evidence": flag.evidence
                }
                for flag in red_flag_results
            ],
            "overall_risk_score": self.red_flags.calculate_fraud_risk_score()
        }
        results["tests_performed"].append("Red Flag Analysis")
        
        # Duplicate detection
        duplicate_results = self.duplicates.find_duplicates(transactions)
        results["duplicates"] = {
            "summary": self.duplicates.get_duplicate_summary(),
            "groups": duplicate_results[:10]  # Top 10 duplicate groups
        }
        results["tests_performed"].append("Duplicate Detection")
        
        # Anomaly detection
        if amounts:
            zscore_anomalies = self.anomalies.detect_zscore_anomalies(amounts)
            iqr_anomalies = self.anomalies.detect_iqr_anomalies(amounts)
            results["anomalies"] = {
                "zscore_method": {
                    "count": len(zscore_anomalies),
                    "anomalies": zscore_anomalies[:10]
                },
                "iqr_method": {
                    "count": len(iqr_anomalies),
                    "anomalies": iqr_anomalies[:10]
                }
            }
            results["tests_performed"].append("Statistical Anomaly Detection")
        
        # Financial ratio analysis
        if financial_data:
            calculated_ratios = self.ratios.calculate_ratios(financial_data)
            results["financial_ratios"] = calculated_ratios
            
            if industry_benchmarks:
                ratio_anomalies = self.ratios.compare_to_industry(industry_benchmarks)
                results["ratio_anomalies"] = ratio_anomalies
            
            results["tests_performed"].append("Financial Ratio Analysis")
        
        # Overall risk assessment
        risk_factors = []
        
        if benford_results.get("fraud_risk") == "HIGH":
            risk_factors.append("Benford's Law non-conformance")
        
        if results["red_flags"]["overall_risk_score"] > 50:
            risk_factors.append("High red flag score")
        
        if results["duplicates"]["summary"]["total_potential_fraud"] > 0:
            risk_factors.append("Duplicate payments detected")
        
        if len(zscore_anomalies) > len(amounts) * 0.05:  # >5% anomalies
            risk_factors.append("High statistical anomaly rate")
        
        results["overall_assessment"] = {
            "risk_level": self._calculate_risk_level(len(risk_factors)),
            "risk_factors": risk_factors,
            "recommendation": self._get_recommendation(len(risk_factors))
        }
        
        return results
    
    def _calculate_risk_level(self, risk_factor_count: int) -> str:
        """Calculate overall risk level"""
        if risk_factor_count >= 3:
            return "CRITICAL"
        elif risk_factor_count == 2:
            return "HIGH"
        elif risk_factor_count == 1:
            return "MEDIUM"
        else:
            return "LOW"
    
    def _get_recommendation(self, risk_factor_count: int) -> str:
        """Get investigation recommendation"""
        if risk_factor_count >= 3:
            return "Immediate investigation recommended. Multiple fraud indicators present."
        elif risk_factor_count == 2:
            return "Further investigation recommended. Significant fraud indicators detected."
        elif risk_factor_count == 1:
            return "Monitor closely. Some fraud indicators present."
        else:
            return "Normal. Continue standard monitoring procedures."
