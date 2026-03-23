"""
Money Laundering Detection Module
==================================

Anti-Money Laundering (AML) detection including structuring analysis,
offshore patterns, transaction monitoring, and suspicious activity reporting.

Author: Veritaxis Framework
Date: November 2, 2025
"""

from collections import defaultdict
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from typing import Dict, List, Optional, Set, Any
import re


class AMLTypology(Enum):
    """Common money laundering typologies"""
    STRUCTURING = "structuring"  # Breaking large amounts into smaller ones
    SMURFING = "smurfing"  # Using multiple people to structure
    LAYERING = "layering"  # Complex transactions to obscure origin
    INTEGRATION = "integration"  # Legitimate-appearing investments
    TRADE_BASED = "trade_based_laundering"
    CASH_INTENSIVE = "cash_intensive_business"
    SHELL_COMPANIES = "shell_companies"
    OFFSHORE = "offshore_accounts"
    WIRE_TRANSFER_CHAINS = "wire_transfer_chains"
    CRYPTOCURRENCY = "cryptocurrency_mixing"


class RiskRating(Enum):
    """Customer/transaction risk ratings"""
    LOW = 1
    MEDIUM = 2
    HIGH = 3
    CRITICAL = 4


@dataclass
class SuspiciousActivity:
    """Suspicious Activity Report (SAR) data"""
    id: str
    entity_id: str
    entity_name: str
    activity_type: AMLTypology
    risk_score: float
    total_amount: float
    transaction_count: int
    date_range: tuple
    description: str
    evidence: List[str] = field(default_factory=list)
    filed: bool = False
    filed_date: Optional[datetime] = None
    
    def generate_narrative(self) -> str:
        """Generate SAR narrative"""
        start_date, end_date = self.date_range
        return f"""
Suspicious Activity Detected - {self.activity_type.value.upper()}

Entity: {self.entity_name} (ID: {self.entity_id})
Period: {start_date.strftime('%Y-%m-%d')} to {end_date.strftime('%Y-%m-%d')}
Transaction Count: {self.transaction_count}
Total Amount: ${self.total_amount:,.2f}
Risk Score: {self.risk_score:.1f}/100

Description:
{self.description}

Evidence:
{chr(10).join(f'- {e}' for e in self.evidence)}
"""


class StructuringDetector:
    """Detect structuring (avoiding reporting thresholds)"""
    
    def __init__(self, threshold: float = 10000, lookback_days: int = 7):
        """
        Args:
            threshold: Reporting threshold (default $10,000 for CTR)
            lookback_days: Days to look back for patterns
        """
        self.threshold = threshold
        self.lookback_days = lookback_days
        self.detected_patterns: List[Dict[str, Any]] = []
        
    def detect(self, transactions: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Detect potential structuring"""
        # Group by entity and date range
        entity_groups = defaultdict(list)
        
        for trans in transactions:
            entity_id = trans.get('entity_id')
            date = trans.get('date')
            amount = trans.get('amount', 0)
            
            if entity_id and date and amount:
                entity_groups[entity_id].append({
                    'date': date,
                    'amount': amount,
                    'transaction': trans
                })
        
        patterns = []
        
        for entity_id, entity_trans in entity_groups.items():
            # Sort by date
            entity_trans.sort(key=lambda x: x['date'])
            
            # Check rolling windows
            for i, trans in enumerate(entity_trans):
                window_end = trans['date']
                window_start = window_end - timedelta(days=self.lookback_days)
                
                # Get transactions in window
                window_trans = [
                    t for t in entity_trans
                    if window_start <= t['date'] <= window_end
                ]
                
                # Check for structuring indicators
                total_amount = sum(t['amount'] for t in window_trans)
                just_under_count = sum(
                    1 for t in window_trans
                    if self.threshold * 0.80 <= t['amount'] < self.threshold
                )
                
                # Pattern detected if:
                # 1. Multiple transactions just under threshold
                # 2. Total amount exceeds threshold
                if just_under_count >= 3 and total_amount > self.threshold:
                    patterns.append({
                        'entity_id': entity_id,
                        'transaction_count': len(window_trans),
                        'just_under_threshold_count': just_under_count,
                        'total_amount': total_amount,
                        'window_start': window_start,
                        'window_end': window_end,
                        'risk_score': self._calculate_structuring_risk(
                            just_under_count, len(window_trans), total_amount
                        ),
                        'transactions': window_trans
                    })
        
        self.detected_patterns = patterns
        return patterns
    
    def _calculate_structuring_risk(
        self,
        just_under_count: int,
        total_count: int,
        total_amount: float
    ) -> float:
        """Calculate structuring risk score (0-100)"""
        # Base score on just-under percentage
        just_under_pct = just_under_count / total_count if total_count > 0 else 0
        base_score = just_under_pct * 50
        
        # Bonus for frequency
        frequency_bonus = min(25, total_count * 2)
        
        # Bonus for amount
        amount_multiplier = total_amount / self.threshold
        amount_bonus = min(25, amount_multiplier * 5)
        
        return min(100.0, base_score + frequency_bonus + amount_bonus)


class OffshorePatternAnalyzer:
    """Analyze offshore account patterns"""
    
    # Known offshore/high-risk jurisdictions
    HIGH_RISK_JURISDICTIONS = {
        'KY', 'BM', 'VG', 'PA', 'CH', 'LI', 'MC', 'IM', 'JE', 'GG'  # Cayman, Panama, Switzerland, etc.
    }
    
    def __init__(self):
        self.offshore_patterns: List[Dict[str, Any]] = []
        
    def analyze(self, transactions: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Analyze offshore transaction patterns"""
        patterns = []
        entity_offshore = defaultdict(lambda: {'count': 0, 'amount': 0, 'jurisdictions': set()})
        
        for trans in transactions:
            entity_id = trans.get('entity_id')
            counterparty_country = trans.get('counterparty_country', '')
            amount = trans.get('amount', 0)
            
            if counterparty_country in self.HIGH_RISK_JURISDICTIONS:
                entity_offshore[entity_id]['count'] += 1
                entity_offshore[entity_id]['amount'] += amount
                entity_offshore[entity_id]['jurisdictions'].add(counterparty_country)
        
        # Identify high-risk patterns
        for entity_id, data in entity_offshore.items():
            if data['count'] >= 3 or data['amount'] > 100000:
                patterns.append({
                    'entity_id': entity_id,
                    'offshore_transaction_count': data['count'],
                    'total_offshore_amount': data['amount'],
                    'jurisdictions': list(data['jurisdictions']),
                    'risk_score': self._calculate_offshore_risk(
                        data['count'], data['amount'], len(data['jurisdictions'])
                    )
                })
        
        self.offshore_patterns = patterns
        return patterns
    
    def _calculate_offshore_risk(
        self,
        transaction_count: int,
        total_amount: float,
        jurisdiction_count: int
    ) -> float:
        """Calculate offshore risk score"""
        count_score = min(40, transaction_count * 5)
        amount_score = min(40, (total_amount / 100000) * 10)
        jurisdiction_score = min(20, jurisdiction_count * 5)
        
        return count_score + amount_score + jurisdiction_score


class TransactionMonitor:
    """Real-time transaction monitoring"""
    
    def __init__(self):
        self.alerts: List[Dict[str, Any]] = []
        self.thresholds = {
            'large_cash': 10000,
            'wire_threshold': 3000,
            'rapid_movement': 50000  # Within 24 hours
        }
        
    def monitor(self, transaction: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Monitor single transaction for alerts"""
        alerts = []
        
        # Large cash transaction
        if transaction.get('type') == 'cash' and transaction.get('amount', 0) >= self.thresholds['large_cash']:
            alerts.append({
                'alert_type': 'LARGE_CASH',
                'severity': 'HIGH',
                'description': f"Large cash transaction: ${transaction['amount']:,.2f}"
            })
        
        # Round amount
        amount = transaction.get('amount', 0)
        if amount >= 1000 and amount % 1000 == 0:
            alerts.append({
                'alert_type': 'ROUND_AMOUNT',
                'severity': 'MEDIUM',
                'description': f"Round dollar amount: ${amount:,.2f}"
            })
        
        # High-risk country
        if transaction.get('counterparty_country') in OffshorePatternAnalyzer.HIGH_RISK_JURISDICTIONS:
            alerts.append({
                'alert_type': 'HIGH_RISK_JURISDICTION',
                'severity': 'HIGH',
                'description': f"Transaction to high-risk jurisdiction: {transaction['counterparty_country']}"
            })
        
        if alerts:
            alert_summary = {
                'transaction_id': transaction.get('id'),
                'entity_id': transaction.get('entity_id'),
                'alerts': alerts,
                'alert_count': len(alerts),
                'max_severity': max((a['severity'] for a in alerts), default='LOW')
            }
            self.alerts.append(alert_summary)
            return alert_summary
        
        return None


class RiskScorer:
    """Calculate AML risk scores for entities"""
    
    def __init__(self):
        self.risk_profiles: Dict[str, Dict[str, Any]] = {}
        
    def calculate_entity_risk(
        self,
        entity_id: str,
        factors: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Calculate comprehensive risk score for entity
        
        Args:
            entity_id: Entity identifier
            factors: Risk factors dict with keys:
                - transaction_volume: Total transaction amount
                - transaction_count: Number of transactions
                - high_risk_countries: Count of high-risk jurisdiction transactions
                - cash_intensity: Percentage of cash transactions
                - pep_status: Is politically exposed person
                - industry_risk: Industry risk level (1-5)
                - customer_age_days: Days since customer onboarding
        """
        score = 0.0
        weights = {
            'volume': 0.20,
            'frequency': 0.15,
            'geography': 0.25,
            'cash': 0.15,
            'pep': 0.10,
            'industry': 0.10,
            'tenure': 0.05
        }
        
        # Volume score (0-20)
        volume = factors.get('transaction_volume', 0)
        if volume > 10000000:  # $10M+
            score += 20 * weights['volume'] / 0.20
        elif volume > 1000000:  # $1M+
            score += 15 * weights['volume'] / 0.20
        elif volume > 100000:  # $100K+
            score += 10 * weights['volume'] / 0.20
        else:
            score += 5 * weights['volume'] / 0.20
        
        # Frequency score (0-15)
        count = factors.get('transaction_count', 0)
        frequency_score = min(15, count / 10)
        score += frequency_score * weights['frequency'] / 0.15
        
        # Geography score (0-25)
        high_risk_count = factors.get('high_risk_countries', 0)
        geo_score = min(25, high_risk_count * 8)
        score += geo_score * weights['geography'] / 0.25
        
        # Cash intensity score (0-15)
        cash_pct = factors.get('cash_intensity', 0)
        cash_score = cash_pct * 15
        score += cash_score * weights['cash'] / 0.15
        
        # PEP status (0-10)
        if factors.get('pep_status', False):
            score += 10 * weights['pep'] / 0.10
        
        # Industry risk (0-10)
        industry_risk = factors.get('industry_risk', 1)
        score += (industry_risk * 2) * weights['industry'] / 0.10
        
        # Tenure (0-5, inverse - new customers higher risk)
        tenure_days = factors.get('customer_age_days', 365)
        if tenure_days < 90:
            tenure_score = 5
        elif tenure_days < 180:
            tenure_score = 3
        else:
            tenure_score = 1
        score += tenure_score * weights['tenure'] / 0.05
        
        # Determine rating
        if score >= 75:
            rating = RiskRating.CRITICAL
        elif score >= 50:
            rating = RiskRating.HIGH
        elif score >= 25:
            rating = RiskRating.MEDIUM
        else:
            rating = RiskRating.LOW
        
        risk_profile = {
            'entity_id': entity_id,
            'risk_score': score,
            'risk_rating': rating,
            'factors': factors,
            'assessed_date': datetime.now()
        }
        
        self.risk_profiles[entity_id] = risk_profile
        return risk_profile


class TypologyMatcher:
    """Match transactions to known money laundering typologies"""
    
    def __init__(self):
        self.matched_typologies: Dict[str, List[AMLTypology]] = defaultdict(list)
        
    def match(
        self,
        entity_id: str,
        transactions: List[Dict[str, Any]]
    ) -> Dict[AMLTypology, float]:
        """Match entity's transactions to typologies"""
        typology_scores = {}
        
        # Structuring
        just_under_10k = sum(1 for t in transactions 
                            if 9000 <= t.get('amount', 0) < 10000)
        if just_under_10k >= 3:
            typology_scores[AMLTypology.STRUCTURING] = min(100, just_under_10k * 15)
        
        # Layering (complex chains)
        if len(transactions) > 10:
            rapid_count = 0
            sorted_trans = sorted(transactions, key=lambda x: x.get('date', datetime.now()))
            for i in range(len(sorted_trans) - 1):
                time_diff = (sorted_trans[i+1]['date'] - sorted_trans[i]['date']).total_seconds()
                if time_diff < 3600:  # Within 1 hour
                    rapid_count += 1
            
            if rapid_count >= 5:
                typology_scores[AMLTypology.LAYERING] = min(100, rapid_count * 10)
        
        # Offshore
        offshore_count = sum(
            1 for t in transactions
            if t.get('counterparty_country') in OffshorePatternAnalyzer.HIGH_RISK_JURISDICTIONS
        )
        if offshore_count >= 2:
            typology_scores[AMLTypology.OFFSHORE] = min(100, offshore_count * 20)
        
        # Cash intensive
        cash_trans = [t for t in transactions if t.get('type') == 'cash']
        cash_pct = len(cash_trans) / len(transactions) if transactions else 0
        if cash_pct > 0.5:
            typology_scores[AMLTypology.CASH_INTENSIVE] = cash_pct * 100
        
        return typology_scores


class SuspiciousActivityReporter:
    """Generate Suspicious Activity Reports (SARs)"""
    
    def __init__(self):
        self.sars: List[SuspiciousActivity] = []
        self.sar_counter = 1
        
    def create_sar(
        self,
        entity_id: str,
        entity_name: str,
        activity_type: AMLTypology,
        transactions: List[Dict[str, Any]],
        description: str,
        evidence: List[str]
    ) -> SuspiciousActivity:
        """Create a Suspicious Activity Report"""
        if not transactions:
            raise ValueError("Must provide transactions for SAR")
        
        dates = [t['date'] for t in transactions if 'date' in t]
        date_range = (min(dates), max(dates))
        
        total_amount = sum(t.get('amount', 0) for t in transactions)
        
        # Calculate risk score
        risk_score = self._calculate_sar_risk(activity_type, len(transactions), total_amount)
        
        sar = SuspiciousActivity(
            id=f"SAR-{datetime.now().year}-{self.sar_counter:06d}",
            entity_id=entity_id,
            entity_name=entity_name,
            activity_type=activity_type,
            risk_score=risk_score,
            total_amount=total_amount,
            transaction_count=len(transactions),
            date_range=date_range,
            description=description,
            evidence=evidence
        )
        
        self.sars.append(sar)
        self.sar_counter += 1
        
        return sar
    
    def _calculate_sar_risk(
        self,
        typology: AMLTypology,
        transaction_count: int,
        total_amount: float
    ) -> float:
        """Calculate SAR risk score"""
        # Base score by typology severity
        typology_scores = {
            AMLTypology.STRUCTURING: 75,
            AMLTypology.LAYERING: 80,
            AMLTypology.OFFSHORE: 85,
            AMLTypology.TRADE_BASED: 70,
            AMLTypology.SHELL_COMPANIES: 90,
            AMLTypology.WIRE_TRANSFER_CHAINS: 75,
            AMLTypology.SMURFING: 80,
            AMLTypology.CRYPTOCURRENCY: 70,
            AMLTypology.CASH_INTENSIVE: 65,
            AMLTypology.INTEGRATION: 60
        }
        
        base_score = typology_scores.get(typology, 50)
        
        # Adjust for volume
        if total_amount > 1000000:
            base_score += 10
        elif total_amount > 100000:
            base_score += 5
        
        # Adjust for frequency
        if transaction_count > 20:
            base_score += 10
        elif transaction_count > 10:
            base_score += 5
        
        return min(100.0, base_score)
    
    def file_sar(self, sar_id: str) -> bool:
        """Mark SAR as filed"""
        for sar in self.sars:
            if sar.id == sar_id:
                sar.filed = True
                sar.filed_date = datetime.now()
                return True
        return False


class AMLDetector:
    """Main AML detection orchestrator"""
    
    def __init__(self):
        self.structuring = StructuringDetector()
        self.offshore = OffshorePatternAnalyzer()
        self.monitor = TransactionMonitor()
        self.risk_scorer = RiskScorer()
        self.typology_matcher = TypologyMatcher()
        self.sar_reporter = SuspiciousActivityReporter()
        
    async def comprehensive_aml_analysis(
        self,
        entity_id: str,
        entity_name: str,
        transactions: List[Dict[str, Any]],
        entity_profile: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Run comprehensive AML analysis"""
        results = {
            'entity_id': entity_id,
            'entity_name': entity_name,
            'analysis_timestamp': datetime.now().isoformat(),
            'transaction_count': len(transactions)
        }
        
        # Structuring detection
        structuring_patterns = self.structuring.detect(transactions)
        results['structuring'] = {
            'patterns_detected': len(structuring_patterns),
            'patterns': structuring_patterns
        }
        
        # Offshore analysis
        offshore_patterns = self.offshore.analyze(transactions)
        results['offshore'] = {
            'patterns_detected': len(offshore_patterns),
            'patterns': offshore_patterns
        }
        
        # Risk scoring
        if entity_profile:
            risk_profile = self.risk_scorer.calculate_entity_risk(entity_id, entity_profile)
            results['risk_assessment'] = {
                'score': risk_profile['risk_score'],
                'rating': risk_profile['risk_rating'].name
            }
        
        # Typology matching
        typologies = self.typology_matcher.match(entity_id, transactions)
        results['matched_typologies'] = {
            typology.value: score
            for typology, score in typologies.items()
        }
        
        # SAR recommendation
        sar_recommended = (
            len(structuring_patterns) > 0 or
            len(offshore_patterns) > 0 or
            any(score > 70 for score in typologies.values())
        )
        
        results['sar_recommended'] = sar_recommended
        
        if sar_recommended:
            # Determine primary typology
            primary_typology = max(typologies.items(), key=lambda x: x[1])[0] if typologies else AMLTypology.STRUCTURING
            
            # Generate evidence
            evidence = []
            if structuring_patterns:
                evidence.append(f"Structuring patterns detected: {len(structuring_patterns)} instances")
            if offshore_patterns:
                evidence.append(f"Offshore transactions detected: {len(offshore_patterns)} patterns")
            if typologies:
                evidence.append(f"Matched typologies: {', '.join(t.value for t in typologies.keys())}")
            
            results['recommended_sar'] = {
                'activity_type': primary_typology.value,
                'evidence_summary': evidence,
                'transactions_to_include': len(transactions)
            }
        
        return results
