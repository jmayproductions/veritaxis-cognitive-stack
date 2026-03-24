"""
Price Anomaly Detector

Based on techniques from "The Medici Conspiracy" investigation.

Analyzes pricing patterns to detect:
- Statistical price anomalies
- Value inflation/deflation schemes
- Market manipulation patterns
- Comparable sales analysis
- Provenance premium fraud
- Auction rigging indicators
- Tax evasion through undervaluation
- Money laundering through overvaluation

Applications:
- Art market fraud detection
- Money laundering investigation
- Tax fraud prosecution
- Insurance fraud detection
- Market manipulation enforcement
- Antiques trafficking analysis
"""

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional, Set, Tuple
from enum import Enum
import statistics
import math


class ItemCategory(Enum):
    """Categories of items"""
    ANCIENT_ART = "ancient_art"
    PAINTING = "painting"
    SCULPTURE = "sculpture"
    CERAMICS = "ceramics"
    JEWELRY = "jewelry"
    FURNITURE = "furniture"
    MANUSCRIPT = "manuscript"
    COIN = "coin"
    OTHER = "other"


class TransactionContext(Enum):
    """Context of transaction"""
    PRIVATE_SALE = "private_sale"
    AUCTION_HOUSE = "auction_house"
    DEALER = "dealer"
    INHERITANCE = "inheritance"
    GIFT = "gift"
    THEFT_RECOVERY = "theft_recovery"
    CUSTOMS_DECLARATION = "customs_declaration"
    INSURANCE_CLAIM = "insurance_claim"


class AnomalyType(Enum):
    """Types of price anomalies"""
    OVERVALUATION = "overvaluation"
    UNDERVALUATION = "undervaluation"
    SUDDEN_APPRECIATION = "sudden_appreciation"
    PROVENANCE_PREMIUM_FRAUD = "provenance_premium_fraud"
    COMPARATIVE_OUTLIER = "comparative_outlier"
    AUCTION_RIGGING = "auction_rigging"
    TAX_EVASION = "tax_evasion"
    MONEY_LAUNDERING = "money_laundering"
    ROUND_TRIPPING = "round_tripping"  # Sell low, buy back high


class RiskLevel(Enum):
    """Risk levels for anomalies"""
    LOW = "low"
    MODERATE = "moderate"
    HIGH = "high"
    CRITICAL = "critical"


@dataclass
class Item:
    """Item being valued/sold"""
    item_id: str
    description: str
    category: ItemCategory
    
    # Characteristics
    period: Optional[str] = None  # e.g., "Etruscan 5th century BC"
    artist_attribution: Optional[str] = None
    material: Optional[str] = None
    dimensions: Optional[str] = None
    
    # Provenance
    has_provenance: bool = False
    provenance_quality: float = 0.0  # 0-1
    provenance_gaps: bool = False
    
    # Authenticity
    authenticated: bool = False
    authentication_source: Optional[str] = None
    
    # Condition
    condition_rating: float = 0.5  # 0-1
    
    # Comparable characteristics
    comparable_features: Dict[str, Any] = field(default_factory=dict)


@dataclass
class Transaction:
    """Individual transaction/valuation"""
    transaction_id: str
    item_id: str
    
    # Parties
    seller_id: Optional[str] = None
    buyer_id: Optional[str] = None
    
    # Price
    price: float = 0.0
    currency: str = "USD"
    
    # Context
    transaction_date: datetime = field(default_factory=datetime.now)
    transaction_context: TransactionContext = TransactionContext.PRIVATE_SALE
    
    # Market context
    market_estimate_low: Optional[float] = None
    market_estimate_high: Optional[float] = None
    expert_appraisal: Optional[float] = None
    
    # Auction details (if applicable)
    auction_house: Optional[str] = None
    lot_number: Optional[str] = None
    reserve_price: Optional[float] = None
    number_of_bidders: Optional[int] = None
    
    # Documentation
    invoice_exists: bool = False
    appraisal_exists: bool = False
    
    # Red flags
    suspicious_indicators: List[str] = field(default_factory=list)
    
    def __post_init__(self):
        if isinstance(self.transaction_date, str):
            self.transaction_date = datetime.fromisoformat(self.transaction_date)


@dataclass
class PriceComparison:
    """Comparison with similar items"""
    comparison_id: str
    target_transaction_id: str
    
    # Comparable transactions
    comparable_transaction_ids: List[str] = field(default_factory=list)
    
    # Statistical analysis
    comparable_mean: float = 0.0
    comparable_median: float = 0.0
    comparable_std_dev: float = 0.0
    
    # Deviation
    price_deviation: float = 0.0  # Percent deviation from mean
    z_score: float = 0.0  # Standard deviations from mean
    
    # Assessment
    is_outlier: bool = False
    outlier_direction: Optional[str] = None  # "high" or "low"


@dataclass
class PriceAnomaly:
    """Detected price anomaly"""
    anomaly_id: str
    anomaly_type: AnomalyType
    transaction_id: str
    
    # Description
    description: str = ""
    
    # Metrics
    expected_price_low: float = 0.0
    expected_price_high: float = 0.0
    actual_price: float = 0.0
    deviation_percent: float = 0.0
    
    # Risk
    risk_level: RiskLevel = RiskLevel.LOW
    severity: float = 0.0  # 0-1
    
    # Evidence
    supporting_evidence: List[str] = field(default_factory=list)
    
    # Investigation notes
    notes: str = ""


@dataclass
class MarketTrend:
    """Market trend for category/period"""
    trend_id: str
    category: ItemCategory
    period: str
    
    # Time range
    start_date: datetime
    end_date: datetime
    
    # Pricing
    average_price: float = 0.0
    median_price: float = 0.0
    price_range_low: float = 0.0
    price_range_high: float = 0.0
    
    # Sample size
    transaction_count: int = 0
    
    # Trend
    trend_direction: Optional[str] = None  # "rising", "falling", "stable"
    annual_appreciation: float = 0.0  # Percent per year


@dataclass
class PriceAnomalyAnalysis:
    """Complete price anomaly analysis results"""
    analysis_id: str
    analysis_date: datetime
    
    # Transactions analyzed
    total_transactions: int = 0
    total_items: int = 0
    
    # Anomalies detected
    anomalies_detected: List[PriceAnomaly] = field(default_factory=list)
    overvaluation_cases: int = 0
    undervaluation_cases: int = 0
    
    # Statistical outliers
    statistical_outliers: List[str] = field(default_factory=list)  # Transaction IDs
    
    # Fraud indicators
    laundering_indicators: List[Tuple[str, str]] = field(default_factory=list)  # (txn_id, indicator)
    tax_evasion_indicators: List[Tuple[str, str]] = field(default_factory=list)
    auction_rigging_indicators: List[Tuple[str, str]] = field(default_factory=list)
    
    # Price comparisons
    comparisons_performed: List[PriceComparison] = field(default_factory=list)
    
    # Market trends
    market_trends: List[MarketTrend] = field(default_factory=list)
    
    # Round-tripping detection
    round_trip_schemes: List[Dict[str, Any]] = field(default_factory=list)
    
    # Risk assessment
    high_risk_transactions: List[str] = field(default_factory=list)
    critical_risk_transactions: List[str] = field(default_factory=list)
    overall_fraud_risk: float = 0.0  # 0-1
    
    # Recommendations
    recommendations: List[str] = field(default_factory=list)
    investigation_priorities: List[str] = field(default_factory=list)
    
    # Detailed findings
    findings: Dict[str, Any] = field(default_factory=dict)


class PriceAnomalyDetector:
    """
    Price Anomaly Detector
    
    Implements pricing analysis from Medici investigation:
    - Undervaluation at import (declare $5k, worth $500k)
    - Overvaluation for laundering (buy "restored" piece at inflated price)
    - Provenance premium fraud (Swiss origin commands premium, but fake)
    - Comparative analysis (similar vases sold for 10x less)
    - Round-tripping (sell cheap to accomplice, buy back expensive)
    - Auction manipulation (shill bidding, reserve manipulation)
    - Statistical outlier detection (z-score analysis)
    """
    
    # Z-score threshold for outliers
    OUTLIER_Z_THRESHOLD = 2.0  # 2 standard deviations
    
    # Deviation threshold for flags
    SIGNIFICANT_DEVIATION = 50  # 50% deviation is significant
    
    # Provenance premium (legitimate)
    LEGITIMATE_PROVENANCE_PREMIUM = 1.5  # 1.5x for documented provenance
    
    # Suspicious appreciation threshold
    SUSPICIOUS_APPRECIATION_ANNUAL = 100  # 100% per year is suspicious
    
    def __init__(self):
        self.items: Dict[str, Item] = {}
        self.transactions: Dict[str, Transaction] = {}
        self.analysis_count = 0
    
    def add_item(self, item: Item) -> None:
        """Add item to detector"""
        self.items[item.item_id] = item
    
    def add_transaction(self, transaction: Transaction) -> None:
        """Add transaction"""
        self.transactions[transaction.transaction_id] = transaction
    
    def analyze_prices(self, analysis_id: str = "price_analysis_001") -> PriceAnomalyAnalysis:
        """
        Perform comprehensive price anomaly analysis.
        
        Returns:
            PriceAnomalyAnalysis with detected fraud indicators
        """
        self.analysis_count += 1
        
        # Initialize analysis
        analysis = PriceAnomalyAnalysis(
            analysis_id=analysis_id,
            analysis_date=datetime.now(),
            total_transactions=len(self.transactions),
            total_items=len(self.items)
        )
        
        # Build market trends
        self._build_market_trends(analysis)
        
        # Detect statistical outliers
        self._detect_statistical_outliers(analysis)
        
        # Detect undervaluation (tax evasion)
        self._detect_undervaluation(analysis)
        
        # Detect overvaluation (laundering)
        self._detect_overvaluation(analysis)
        
        # Detect provenance fraud
        self._detect_provenance_fraud(analysis)
        
        # Detect round-tripping
        self._detect_round_tripping(analysis)
        
        # Detect auction manipulation
        self._detect_auction_manipulation(analysis)
        
        # Detect sudden appreciation
        self._detect_sudden_appreciation(analysis)
        
        # Calculate overall risk
        analysis.overall_fraud_risk = self._calculate_fraud_risk(analysis)
        
        # Generate recommendations
        self._generate_recommendations(analysis)
        
        return analysis
    
    def _build_market_trends(self, analysis: PriceAnomalyAnalysis) -> None:
        """Build market trends by category"""
        # Group transactions by category
        from collections import defaultdict
        category_txns = defaultdict(list)
        
        for txn_id, txn in self.transactions.items():
            if txn.item_id in self.items:
                item = self.items[txn.item_id]
                key = (item.category, item.period or "unknown")
                category_txns[key].append(txn)
        
        # Calculate trends
        for (category, period), txns in category_txns.items():
            if len(txns) < 2:
                continue
            
            prices = [t.price for t in txns]
            dates = [t.transaction_date for t in txns]
            
            trend = MarketTrend(
                trend_id=f"trend_{category.value}_{period}",
                category=category,
                period=period,
                start_date=min(dates),
                end_date=max(dates),
                average_price=statistics.mean(prices),
                median_price=statistics.median(prices),
                price_range_low=min(prices),
                price_range_high=max(prices),
                transaction_count=len(txns)
            )
            
            # Calculate appreciation rate
            if len(txns) >= 2:
                sorted_txns = sorted(txns, key=lambda t: t.transaction_date)
                first_price = sorted_txns[0].price
                last_price = sorted_txns[-1].price
                years = (sorted_txns[-1].transaction_date - sorted_txns[0].transaction_date).days / 365.25
                
                if years > 0 and first_price > 0:
                    trend.annual_appreciation = ((last_price / first_price) ** (1 / years) - 1) * 100
            
            analysis.market_trends.append(trend)
    
    def _detect_statistical_outliers(self, analysis: PriceAnomalyAnalysis) -> None:
        """Detect statistical outliers using z-scores"""
        # Group similar items
        from collections import defaultdict
        category_prices = defaultdict(list)
        
        for txn_id, txn in self.transactions.items():
            if txn.item_id in self.items:
                item = self.items[txn.item_id]
                key = (item.category, item.period or "unknown")
                category_prices[key].append((txn_id, txn.price))
        
        # Calculate z-scores
        for key, price_list in category_prices.items():
            if len(price_list) < 3:  # Need at least 3 for meaningful stats
                continue
            
            prices = [p for _, p in price_list]
            mean_price = statistics.mean(prices)
            
            try:
                std_dev = statistics.stdev(prices)
            except statistics.StatisticsError:
                continue
            
            if std_dev == 0:
                continue
            
            # Check each transaction
            for txn_id, price in price_list:
                z_score = (price - mean_price) / std_dev
                
                if abs(z_score) > self.OUTLIER_Z_THRESHOLD:
                    analysis.statistical_outliers.append(txn_id)
                    
                    # Create comparison
                    comparison = PriceComparison(
                        comparison_id=f"comp_{txn_id}",
                        target_transaction_id=txn_id,
                        comparable_transaction_ids=[t for t, _ in price_list if t != txn_id],
                        comparable_mean=mean_price,
                        comparable_median=statistics.median(prices),
                        comparable_std_dev=std_dev,
                        price_deviation=((price - mean_price) / mean_price) * 100,
                        z_score=z_score,
                        is_outlier=True,
                        outlier_direction="high" if z_score > 0 else "low"
                    )
                    analysis.comparisons_performed.append(comparison)
                    
                    # Create anomaly
                    anomaly = PriceAnomaly(
                        anomaly_id=f"outlier_{txn_id}",
                        anomaly_type=AnomalyType.COMPARATIVE_OUTLIER,
                        transaction_id=txn_id,
                        description=f"Price is {abs(z_score):.1f} standard deviations from comparable items",
                        expected_price_low=mean_price - std_dev,
                        expected_price_high=mean_price + std_dev,
                        actual_price=price,
                        deviation_percent=comparison.price_deviation,
                        severity=min(1.0, abs(z_score) / 5.0)
                    )
                    
                    if abs(comparison.price_deviation) > self.SIGNIFICANT_DEVIATION:
                        anomaly.risk_level = RiskLevel.HIGH
                    
                    analysis.anomalies_detected.append(anomaly)
    
    def _detect_undervaluation(self, analysis: PriceAnomalyAnalysis) -> None:
        """Detect undervaluation (customs fraud, tax evasion)"""
        for txn_id, txn in self.transactions.items():
            # Check if there's an expert appraisal or market estimate
            if txn.expert_appraisal and txn.expert_appraisal > 0:
                deviation_pct = ((txn.price - txn.expert_appraisal) / txn.expert_appraisal) * 100
                
                # Significant undervaluation (50%+ below appraisal)
                if deviation_pct < -50:
                    anomaly = PriceAnomaly(
                        anomaly_id=f"under_{txn_id}",
                        anomaly_type=AnomalyType.UNDERVALUATION,
                        transaction_id=txn_id,
                        description="Transaction price significantly below expert appraisal",
                        expected_price_low=txn.expert_appraisal * 0.8,
                        expected_price_high=txn.expert_appraisal * 1.2,
                        actual_price=txn.price,
                        deviation_percent=deviation_pct,
                        severity=min(1.0, abs(deviation_pct) / 100)
                    )
                    
                    # Customs declarations are especially suspicious
                    if txn.transaction_context == TransactionContext.CUSTOMS_DECLARATION:
                        anomaly.risk_level = RiskLevel.CRITICAL
                        anomaly.supporting_evidence.append("Customs declaration with severe undervaluation")
                        analysis.tax_evasion_indicators.append((
                            txn_id,
                            f"Declared ${txn.price:,.0f} vs appraised ${txn.expert_appraisal:,.0f} ({abs(deviation_pct):.0f}% under)"
                        ))
                    else:
                        anomaly.risk_level = RiskLevel.HIGH
                    
                    analysis.anomalies_detected.append(anomaly)
                    analysis.undervaluation_cases += 1
    
    def _detect_overvaluation(self, analysis: PriceAnomalyAnalysis) -> None:
        """Detect overvaluation (money laundering)"""
        for txn_id, txn in self.transactions.items():
            # Check against market estimates
            if txn.market_estimate_high and txn.market_estimate_high > 0:
                if txn.price > txn.market_estimate_high * 2:  # 2x+ over estimate
                    deviation_pct = ((txn.price - txn.market_estimate_high) / txn.market_estimate_high) * 100
                    
                    anomaly = PriceAnomaly(
                        anomaly_id=f"over_{txn_id}",
                        anomaly_type=AnomalyType.OVERVALUATION,
                        transaction_id=txn_id,
                        description="Transaction price significantly above market estimate",
                        expected_price_low=txn.market_estimate_low or txn.market_estimate_high * 0.5,
                        expected_price_high=txn.market_estimate_high,
                        actual_price=txn.price,
                        deviation_percent=deviation_pct,
                        risk_level=RiskLevel.HIGH,
                        severity=min(1.0, deviation_pct / 200)
                    )
                    
                    anomaly.supporting_evidence.append("Price exceeds market estimate by 2x or more")
                    
                    # Private sales are more suspicious (easier to fake)
                    if txn.transaction_context == TransactionContext.PRIVATE_SALE:
                        anomaly.supporting_evidence.append("Private sale (no market verification)")
                        analysis.laundering_indicators.append((
                            txn_id,
                            f"Private sale at ${txn.price:,.0f} vs market estimate ${txn.market_estimate_high:,.0f} ({deviation_pct:.0f}% over)"
                        ))
                    
                    analysis.anomalies_detected.append(anomaly)
                    analysis.overvaluation_cases += 1
    
    def _detect_provenance_fraud(self, analysis: PriceAnomalyAnalysis) -> None:
        """Detect fraudulent provenance premiums"""
        for txn_id, txn in self.transactions.items():
            if txn.item_id not in self.items:
                continue
            
            item = self.items[txn.item_id]
            
            # Check if price includes suspicious provenance premium
            if item.has_provenance and item.provenance_gaps:
                # Has provenance claim but with gaps - suspicious
                if txn.expert_appraisal and txn.expert_appraisal > 0:
                    premium = txn.price / txn.expert_appraisal
                    
                    if premium > self.LEGITIMATE_PROVENANCE_PREMIUM * 1.5:
                        anomaly = PriceAnomaly(
                            anomaly_id=f"prov_{txn_id}",
                            anomaly_type=AnomalyType.PROVENANCE_PREMIUM_FRAUD,
                            transaction_id=txn_id,
                            description="Excessive provenance premium for incomplete documentation",
                            expected_price_high=txn.expert_appraisal * self.LEGITIMATE_PROVENANCE_PREMIUM,
                            actual_price=txn.price,
                            deviation_percent=((premium - self.LEGITIMATE_PROVENANCE_PREMIUM) / self.LEGITIMATE_PROVENANCE_PREMIUM) * 100,
                            risk_level=RiskLevel.HIGH,
                            severity=0.7
                        )
                        
                        anomaly.supporting_evidence.append(f"Provenance has gaps but commands {premium:.1f}x premium")
                        analysis.anomalies_detected.append(anomaly)
    
    def _detect_round_tripping(self, analysis: PriceAnomalyAnalysis) -> None:
        """Detect round-tripping schemes (sell low, buy back high)"""
        # Group transactions by item
        from collections import defaultdict
        item_txns = defaultdict(list)
        
        for txn_id, txn in self.transactions.items():
            item_txns[txn.item_id].append((txn_id, txn))
        
        # Check for buy-sell-buy patterns
        for item_id, txns in item_txns.items():
            if len(txns) < 2:
                continue
            
            # Sort chronologically
            sorted_txns = sorted(txns, key=lambda x: x[1].transaction_date)
            
            # Look for price jumps
            for i in range(len(sorted_txns) - 1):
                txn_id1, txn1 = sorted_txns[i]
                txn_id2, txn2 = sorted_txns[i + 1]
                
                time_diff_days = (txn2.transaction_date - txn1.transaction_date).days
                
                # Check for rapid appreciation (less than 2 years, 2x+ price)
                if time_diff_days < 730 and txn1.price > 0:  # 2 years
                    price_ratio = txn2.price / txn1.price
                    
                    if price_ratio >= 2.0:
                        annual_appreciation = ((price_ratio ** (365.25 / time_diff_days)) - 1) * 100
                        
                        if annual_appreciation > self.SUSPICIOUS_APPRECIATION_ANNUAL:
                            # Check if buyer/seller might be related
                            potentially_related = False
                            if txn1.seller_id and txn2.buyer_id:
                                if txn1.seller_id == txn2.buyer_id:
                                    potentially_related = True
                            
                            scheme = {
                                'item_id': item_id,
                                'first_transaction': txn_id1,
                                'second_transaction': txn_id2,
                                'first_price': txn1.price,
                                'second_price': txn2.price,
                                'time_diff_days': time_diff_days,
                                'appreciation_pct': ((price_ratio - 1) * 100),
                                'annual_appreciation': annual_appreciation,
                                'potentially_related_parties': potentially_related
                            }
                            
                            analysis.round_trip_schemes.append(scheme)
                            
                            anomaly = PriceAnomaly(
                                anomaly_id=f"round_{txn_id2}",
                                anomaly_type=AnomalyType.ROUND_TRIPPING,
                                transaction_id=txn_id2,
                                description=f"Suspicious rapid appreciation: {price_ratio:.1f}x in {time_diff_days} days",
                                expected_price_low=txn1.price,
                                expected_price_high=txn1.price * 1.5,
                                actual_price=txn2.price,
                                deviation_percent=((price_ratio - 1) * 100),
                                risk_level=RiskLevel.CRITICAL if potentially_related else RiskLevel.HIGH,
                                severity=0.8
                            )
                            
                            if potentially_related:
                                anomaly.supporting_evidence.append("Same party involved in both transactions")
                            
                            analysis.anomalies_detected.append(anomaly)
                            analysis.laundering_indicators.append((
                                txn_id2,
                                f"Round-trip: ${txn1.price:,.0f} → ${txn2.price:,.0f} in {time_diff_days} days ({annual_appreciation:.0f}%/year)"
                            ))
    
    def _detect_auction_manipulation(self, analysis: PriceAnomalyAnalysis) -> None:
        """Detect auction manipulation indicators"""
        for txn_id, txn in self.transactions.items():
            if txn.transaction_context != TransactionContext.AUCTION_HOUSE:
                continue
            
            # Low bidder count suggests possible shill bidding
            if txn.number_of_bidders is not None and txn.number_of_bidders <= 2:
                if txn.reserve_price and txn.price > txn.reserve_price * 1.5:
                    # Few bidders but high price - suspicious
                    analysis.auction_rigging_indicators.append((
                        txn_id,
                        f"Only {txn.number_of_bidders} bidders but price 1.5x+ reserve (possible shill bidding)"
                    ))
                    
                    anomaly = PriceAnomaly(
                        anomaly_id=f"auction_{txn_id}",
                        anomaly_type=AnomalyType.AUCTION_RIGGING,
                        transaction_id=txn_id,
                        description="Few bidders with high final price suggests manipulation",
                        risk_level=RiskLevel.MODERATE,
                        severity=0.5
                    )
                    analysis.anomalies_detected.append(anomaly)
    
    def _detect_sudden_appreciation(self, analysis: PriceAnomalyAnalysis) -> None:
        """Detect sudden appreciation (laundering indicator)"""
        # Already covered in round-tripping detection
        pass
    
    def _calculate_fraud_risk(self, analysis: PriceAnomalyAnalysis) -> float:
        """Calculate overall fraud risk score"""
        score = 0.0
        
        # Weight different indicators
        if analysis.anomalies_detected:
            # High severity anomalies
            high_severity = sum(1 for a in analysis.anomalies_detected if a.severity >= 0.7)
            score += min(0.40, high_severity * 0.10)
        
        # Laundering indicators
        if analysis.laundering_indicators:
            score += min(0.30, len(analysis.laundering_indicators) * 0.10)
        
        # Tax evasion indicators
        if analysis.tax_evasion_indicators:
            score += min(0.20, len(analysis.tax_evasion_indicators) * 0.08)
        
        # Round-tripping schemes
        if analysis.round_trip_schemes:
            score += min(0.25, len(analysis.round_trip_schemes) * 0.12)
        
        # Auction rigging
        if analysis.auction_rigging_indicators:
            score += min(0.15, len(analysis.auction_rigging_indicators) * 0.05)
        
        return min(1.0, score)
    
    def _generate_recommendations(self, analysis: PriceAnomalyAnalysis) -> None:
        """Generate actionable recommendations"""
        # Classify transactions by risk
        for anomaly in analysis.anomalies_detected:
            if anomaly.risk_level == RiskLevel.CRITICAL:
                if anomaly.transaction_id not in analysis.critical_risk_transactions:
                    analysis.critical_risk_transactions.append(anomaly.transaction_id)
            elif anomaly.risk_level == RiskLevel.HIGH:
                if anomaly.transaction_id not in analysis.high_risk_transactions:
                    analysis.high_risk_transactions.append(anomaly.transaction_id)
        
        # Critical risk transactions
        if analysis.critical_risk_transactions:
            analysis.recommendations.append(
                f"URGENT: Investigate {len(analysis.critical_risk_transactions)} critical-risk transactions immediately"
            )
            analysis.investigation_priorities.extend(analysis.critical_risk_transactions)
        
        # Laundering indicators
        if analysis.laundering_indicators:
            analysis.recommendations.append(
                f"Refer {len(analysis.laundering_indicators)} money laundering indicators to financial crimes unit"
            )
        
        # Tax evasion
        if analysis.tax_evasion_indicators:
            analysis.recommendations.append(
                f"Coordinate with tax authorities on {len(analysis.tax_evasion_indicators)} undervaluation cases"
            )
        
        # Round-tripping
        if analysis.round_trip_schemes:
            analysis.recommendations.append(
                f"Investigate {len(analysis.round_trip_schemes)} round-trip schemes for beneficial ownership connections"
            )
        
        # Auction rigging
        if analysis.auction_rigging_indicators:
            analysis.recommendations.append(
                f"Subpoena auction house records for {len(analysis.auction_rigging_indicators)} suspicious lots"
            )
        
        # Statistical outliers
        if analysis.statistical_outliers:
            analysis.recommendations.append(
                f"Expert appraisal required for {len(analysis.statistical_outliers)} statistical price outliers"
            )
        
        # Overall risk
        if analysis.overall_fraud_risk >= 0.7:
            analysis.recommendations.append("HIGH FRAUD RISK - Recommend criminal investigation")
        elif analysis.overall_fraud_risk >= 0.4:
            analysis.recommendations.append("Moderate fraud risk - Enhanced due diligence recommended")
    
    def get_item(self, item_id: str) -> Optional[Item]:
        """Get item by ID"""
        return self.items.get(item_id)
    
    def get_transaction(self, transaction_id: str) -> Optional[Transaction]:
        """Get transaction by ID"""
        return self.transactions.get(transaction_id)
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get detector statistics"""
        return {
            "total_items": len(self.items),
            "total_transactions": len(self.transactions),
            "analyses_performed": self.analysis_count,
            "average_transaction_value": statistics.mean([t.price for t in self.transactions.values()]) if self.transactions else 0,
            "total_transaction_volume": sum(t.price for t in self.transactions.values())
        }


# Test and demonstration
if __name__ == "__main__":
    print("=" * 80)
    print("PRICE ANOMALY DETECTOR - Test Case: Art Trafficking Price Manipulation")
    print("Based on Medici Conspiracy Pricing Patterns")
    print("=" * 80)
    
    detector = PriceAnomalyDetector()
    
    # Add items
    # 1. Etruscan kylix (looted)
    detector.add_item(Item(
        item_id="item_kylix",
        description="Etruscan red-figure kylix, 5th century BC",
        category=ItemCategory.CERAMICS,
        period="Etruscan 5th century BC",
        has_provenance=True,
        provenance_quality=0.3,  # Fake Swiss provenance
        provenance_gaps=True,
        authenticated=False,
        condition_rating=0.9
    ))
    
    # 2. Similar kylix (comparable)
    for i in range(5):
        detector.add_item(Item(
            item_id=f"item_comp_{i}",
            description=f"Etruscan kylix comparable {i}",
            category=ItemCategory.CERAMICS,
            period="Etruscan 5th century BC",
            has_provenance=True,
            provenance_quality=0.8,
            condition_rating=0.85
        ))
    
    # Add transactions
    # 1. Customs declaration (severe undervaluation)
    detector.add_transaction(Transaction(
        transaction_id="txn_customs",
        item_id="item_kylix",
        price=5000,  # Declared value
        currency="USD",
        transaction_date=datetime(2000, 3, 15),
        transaction_context=TransactionContext.CUSTOMS_DECLARATION,
        expert_appraisal=500000,  # True value!
        invoice_exists=True,
        suspicious_indicators=["undervalued", "fake provenance"]
    ))
    
    # 2. Private sale (overvaluation for laundering)
    detector.add_transaction(Transaction(
        transaction_id="txn_gallery",
        item_id="item_kylix",
        seller_id="shell_company_geneva",
        buyer_id="gallery_ny",
        price=800000,  # NOW overvalued
        currency="USD",
        transaction_date=datetime(2000, 6, 10),
        transaction_context=TransactionContext.PRIVATE_SALE,
        market_estimate_low=300000,
        market_estimate_high=400000,
        invoice_exists=True
    ))
    
    # 3. Museum purchase (final laundering)
    detector.add_transaction(Transaction(
        transaction_id="txn_museum",
        item_id="item_kylix",
        seller_id="gallery_ny",
        buyer_id="museum_met",
        price=1200000,  # Even higher!
        currency="USD",
        transaction_date=datetime(2001, 2, 10),
        transaction_context=TransactionContext.DEALER,
        market_estimate_low=400000,
        market_estimate_high=500000
    ))
    
    # 4. Comparable sales (legitimate pricing)
    for i in range(5):
        detector.add_transaction(Transaction(
            transaction_id=f"txn_comp_{i}",
            item_id=f"item_comp_{i}",
            price=450000 + (i * 20000),  # $450k-$530k range
            currency="USD",
            transaction_date=datetime(2000, 1 + i, 1),
            transaction_context=TransactionContext.AUCTION_HOUSE,
            market_estimate_low=400000,
            market_estimate_high=500000,
            auction_house="Sotheby's",
            number_of_bidders=12 + i
        ))
    
    # 5. Auction manipulation example
    detector.add_transaction(Transaction(
        transaction_id="txn_rigged",
        item_id="item_comp_0",
        price=900000,  # Way over comparable
        currency="USD",
        transaction_date=datetime(2002, 5, 15),
        transaction_context=TransactionContext.AUCTION_HOUSE,
        auction_house="Small Auction House",
        reserve_price=400000,
        number_of_bidders=2,  # Only 2 bidders!
        suspicious_indicators=["shill bidding suspected"]
    ))
    
    # Analyze
    print("\n" + "=" * 80)
    print("PRICE ANOMALY ANALYSIS")
    print("=" * 80)
    
    analysis = detector.analyze_prices("medici_price_analysis")
    
    print(f"\nTransactions Analyzed: {analysis.total_transactions}")
    print(f"Items Analyzed: {analysis.total_items}")
    
    print(f"\nMarket Trends Identified: {len(analysis.market_trends)}")
    for trend in analysis.market_trends:
        print(f"  • {trend.category.value} ({trend.period})")
        print(f"    Sample size: {trend.transaction_count} transactions")
        print(f"    Price range: ${trend.price_range_low:,.0f} - ${trend.price_range_high:,.0f}")
        print(f"    Median: ${trend.median_price:,.0f}")
        if trend.annual_appreciation != 0:
            print(f"    Appreciation: {trend.annual_appreciation:.1f}%/year")
    
    print(f"\nAnomalies Detected: {len(analysis.anomalies_detected)}")
    print(f"  Undervaluation Cases: {analysis.undervaluation_cases}")
    print(f"  Overvaluation Cases: {analysis.overvaluation_cases}")
    print(f"  Statistical Outliers: {len(analysis.statistical_outliers)}")
    
    for anomaly in analysis.anomalies_detected:
        print(f"\n  • [{anomaly.anomaly_type.value}] {anomaly.description}")
        print(f"    Transaction: {anomaly.transaction_id}")
        if anomaly.expected_price_high > 0:
            print(f"    Expected: ${anomaly.expected_price_low:,.0f} - ${anomaly.expected_price_high:,.0f}")
        print(f"    Actual: ${anomaly.actual_price:,.0f}")
        if anomaly.deviation_percent != 0:
            print(f"    Deviation: {anomaly.deviation_percent:.0f}%")
        print(f"    Risk Level: {anomaly.risk_level.value}")
        print(f"    Severity: {anomaly.severity:.2f}")
        if anomaly.supporting_evidence:
            print(f"    Evidence: {', '.join(anomaly.supporting_evidence)}")
    
    print(f"\nFraud Indicators:")
    print(f"  Money Laundering: {len(analysis.laundering_indicators)}")
    for txn_id, indicator in analysis.laundering_indicators:
        print(f"    • {txn_id}: {indicator}")
    
    print(f"  Tax Evasion: {len(analysis.tax_evasion_indicators)}")
    for txn_id, indicator in analysis.tax_evasion_indicators:
        print(f"    • {txn_id}: {indicator}")
    
    print(f"  Auction Rigging: {len(analysis.auction_rigging_indicators)}")
    for txn_id, indicator in analysis.auction_rigging_indicators:
        print(f"    • {txn_id}: {indicator}")
    
    print(f"\nRound-Trip Schemes: {len(analysis.round_trip_schemes)}")
    for scheme in analysis.round_trip_schemes:
        print(f"  • Item {scheme['item_id']}")
        print(f"    ${scheme['first_price']:,.0f} → ${scheme['second_price']:,.0f} in {scheme['time_diff_days']} days")
        print(f"    Appreciation: {scheme['appreciation_pct']:.0f}% ({scheme['annual_appreciation']:.0f}%/year)")
        if scheme['potentially_related_parties']:
            print(f"    ⚠ Same parties involved")
    
    print(f"\nRisk Assessment:")
    print(f"  High-Risk Transactions: {len(analysis.high_risk_transactions)}")
    print(f"  Critical-Risk Transactions: {len(analysis.critical_risk_transactions)}")
    print(f"  Overall Fraud Risk: {analysis.overall_fraud_risk:.2f}/1.00")
    print(f"  Risk Level: {'CRITICAL' if analysis.overall_fraud_risk >= 0.7 else 'HIGH' if analysis.overall_fraud_risk >= 0.4 else 'MODERATE'}")
    
    print(f"\nRecommendations:")
    for i, rec in enumerate(analysis.recommendations, 1):
        print(f"  {i}. {rec}")
    
    if analysis.investigation_priorities:
        print(f"\nInvestigation Priorities:")
        for txn_id in analysis.investigation_priorities:
            print(f"  • {txn_id}")
    
    print("\n" + "=" * 80)
    print("DETECTOR STATISTICS")
    print("=" * 80)
    stats = detector.get_statistics()
    for key, value in stats.items():
        if "value" in key or "volume" in key:
            print(f"{key.replace('_', ' ').title()}: ${value:,.2f}")
        else:
            print(f"{key.replace('_', ' ').title()}: {value}")
    
    print("\n✅ Price Anomaly Detector: OPERATIONAL")
