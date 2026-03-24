"""
Provenance Chain Analysis Engine

Based on techniques from "The Medici Conspiracy" investigation.

Analyzes ownership/custody chains to detect:
- Documentation gaps (suspicious periods)
- Forged provenance documents
- "Swiss collector" red flags
- Pre-1970 UNESCO Convention violations
- Shell company layering in ownership
- Price anomalies indicating laundering
- Transit country laundering patterns

Applications:
- Art trafficking detection
- Money laundering investigation
- Asset provenance verification
- Supply chain fraud detection
- Document authenticity verification
"""

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional, Tuple
from enum import Enum
import re


class DocumentType(Enum):
    """Types of provenance documents"""
    EXPORT_LICENSE = "export_license"
    CUSTOMS_DECLARATION = "customs_declaration"
    AUCTION_RECORD = "auction_record"
    GALLERY_INVOICE = "gallery_invoice"
    APPRAISAL = "appraisal"
    MUSEUM_ACQUISITION = "museum_acquisition"
    BILL_OF_SALE = "bill_of_sale"
    RESTORATION_RECORD = "restoration_record"
    LOAN_AGREEMENT = "loan_agreement"
    INSURANCE_POLICY = "insurance_policy"
    OWNERSHIP_CERTIFICATE = "ownership_certificate"


class RiskLevel(Enum):
    """Provenance risk levels"""
    CLEAR = "clear"
    LOW = "low"
    MODERATE = "moderate"
    HIGH = "high"
    CRITICAL = "critical"


class RedFlag(Enum):
    """Provenance red flags"""
    SWISS_COLLECTOR = "anonymous_swiss_collector"
    DOCUMENTATION_GAP = "documentation_gap_pre_1970"
    RECENT_EXPORT = "recent_export_from_origin"
    SHELL_COMPANY = "shell_company_ownership"
    PRICE_ANOMALY = "price_anomaly_undervalued"
    FAKE_RESTORATION = "restoration_concealment"
    TRANSIT_LAUNDERING = "transit_country_layering"
    MULTIPLE_JURISDICTIONS = "rapid_jurisdiction_changes"
    MISSING_EXPORT_LICENSE = "missing_origin_export_license"
    FORGED_DOCUMENTS = "suspected_forged_documentation"
    CONFLICT_ZONE_ORIGIN = "conflict_zone_emergence"
    KNOWN_TRAFFICKER = "known_trafficker_involvement"


@dataclass
class ProvenanceDocument:
    """Single provenance document in chain"""
    document_type: DocumentType
    date: datetime
    issuer: str
    recipient: Optional[str]
    location: str
    jurisdiction: str
    
    # Document details
    document_id: Optional[str] = None
    authenticity_verified: bool = False
    authenticity_score: float = 0.0  # 0-1
    
    # Transaction details
    transaction_value: Optional[float] = None
    currency: str = "USD"
    
    # Physical item details
    item_description: str = ""
    declared_value: Optional[float] = None
    
    # Forensic markers
    red_flags: List[RedFlag] = field(default_factory=list)
    notes: str = ""
    
    def __post_init__(self):
        if isinstance(self.date, str):
            self.date = datetime.fromisoformat(self.date)


@dataclass
class OwnershipPeriod:
    """Period of ownership by single entity"""
    owner_name: str
    owner_type: str  # "individual", "gallery", "museum", "collector", "company"
    start_date: datetime
    end_date: Optional[datetime]
    location: str
    jurisdiction: str
    
    # Acquisition details
    acquisition_method: str  # "purchase", "inheritance", "gift", "unknown"
    acquisition_price: Optional[float] = None
    
    # Disposition details
    disposition_method: Optional[str] = None  # "sale", "donation", "theft", "unknown"
    disposition_price: Optional[float] = None
    
    # Supporting documents
    documents: List[ProvenanceDocument] = field(default_factory=list)
    
    # Risk assessment
    risk_indicators: List[str] = field(default_factory=list)
    is_anonymous: bool = False
    is_shell_company: bool = False
    
    def __post_init__(self):
        if isinstance(self.start_date, str):
            self.start_date = datetime.fromisoformat(self.start_date)
        if isinstance(self.end_date, str):
            self.end_date = datetime.fromisoformat(self.end_date)


@dataclass
class ProvenanceChain:
    """Complete provenance chain for an item"""
    item_id: str
    item_description: str
    item_category: str  # "antiquity", "art", "asset", "commodity"
    origin_location: Optional[str] = None
    origin_date_estimate: Optional[datetime] = None
    
    # Ownership history (chronological)
    ownership_periods: List[OwnershipPeriod] = field(default_factory=list)
    
    # All supporting documents
    all_documents: List[ProvenanceDocument] = field(default_factory=list)
    
    # Current status
    current_owner: Optional[str] = None
    current_location: Optional[str] = None
    current_value_estimate: Optional[float] = None
    
    # Analysis metadata
    analysis_date: datetime = field(default_factory=datetime.now)
    analyst: Optional[str] = None
    
    def __post_init__(self):
        if isinstance(self.origin_date_estimate, str):
            self.origin_date_estimate = datetime.fromisoformat(self.origin_date_estimate)


@dataclass
class ProvenanceAnalysis:
    """Results of provenance chain analysis"""
    chain: ProvenanceChain
    overall_risk: RiskLevel
    risk_score: float  # 0-1, higher = more suspicious
    
    # Detected issues
    red_flags: List[Tuple[RedFlag, str]] = field(default_factory=list)  # (flag, explanation)
    documentation_gaps: List[Tuple[datetime, datetime]] = field(default_factory=list)  # (start, end)
    suspicious_owners: List[str] = field(default_factory=list)
    price_anomalies: List[Dict[str, Any]] = field(default_factory=list)
    jurisdiction_changes: List[Tuple[str, str, datetime]] = field(default_factory=list)  # (from, to, date)
    
    # Specific concerns
    pre_1970_documentation: bool = True
    origin_export_verified: bool = False
    recent_looting_risk: bool = False
    conflict_zone_concern: bool = False
    
    # Recommendations
    recommendations: List[str] = field(default_factory=list)
    requires_further_investigation: bool = False
    repatriation_candidate: bool = False
    
    # Detailed findings
    findings: Dict[str, Any] = field(default_factory=dict)


class ProvenanceChainAnalyzer:
    """
    Provenance Chain Analysis Engine
    
    Implements forensic techniques from Medici Conspiracy investigation:
    - 1970 UNESCO Convention baseline verification
    - Swiss collector red flag detection
    - Documentation gap identification
    - Shell company detection
    - Price anomaly analysis
    - Transit country laundering patterns
    """
    
    # Red flag patterns
    SWISS_COLLECTOR_PATTERNS = [
        r"swiss\s+collector",
        r"private\s+collection\s+switzerland",
        r"geneva\s+collector",
        r"zurich\s+collection",
        r"anonymous.*switzerland"
    ]
    
    SHELL_COMPANY_INDICATORS = [
        "nominee director",
        "bearer shares",
        "offshore",
        "panama",
        "british virgin islands",
        "cayman",
        "seychelles",
        "limited liability company",
        "holdings ltd"
    ]
    
    # UNESCO Convention baseline
    UNESCO_1970_DATE = datetime(1970, 11, 14)
    
    # Suspicious transit countries (known for art laundering)
    TRANSIT_LAUNDERING_COUNTRIES = {
        "switzerland", "luxembourg", "singapore", "belgium", 
        "liechtenstein", "panama", "british virgin islands"
    }
    
    # Suspicious documentation gaps (years)
    CRITICAL_GAP_YEARS = 50  # 50+ year gap is highly suspicious
    MODERATE_GAP_YEARS = 20  # 20+ year gap needs explanation
    
    def __init__(self):
        self.analysis_count = 0
        self.high_risk_detections = 0
    
    def analyze_chain(self, chain: ProvenanceChain) -> ProvenanceAnalysis:
        """
        Analyze complete provenance chain for red flags.
        
        Args:
            chain: ProvenanceChain object to analyze
            
        Returns:
            ProvenanceAnalysis with risk assessment and findings
        """
        self.analysis_count += 1
        
        # Initialize analysis
        analysis = ProvenanceAnalysis(
            chain=chain,
            overall_risk=RiskLevel.CLEAR,
            risk_score=0.0
        )
        
        # Run all analysis components
        self._check_pre_1970_documentation(chain, analysis)
        self._detect_documentation_gaps(chain, analysis)
        self._detect_swiss_collector(chain, analysis)
        self._detect_shell_companies(chain, analysis)
        self._analyze_price_anomalies(chain, analysis)
        self._detect_transit_laundering(chain, analysis)
        self._check_origin_export(chain, analysis)
        self._check_conflict_zone_risk(chain, analysis)
        self._analyze_jurisdiction_changes(chain, analysis)
        self._check_recent_restoration(chain, analysis)
        
        # Calculate overall risk score
        analysis.risk_score = self._calculate_risk_score(analysis)
        analysis.overall_risk = self._determine_risk_level(analysis.risk_score)
        
        # Generate recommendations
        self._generate_recommendations(analysis)
        
        # Track high-risk detections
        if analysis.overall_risk in [RiskLevel.HIGH, RiskLevel.CRITICAL]:
            self.high_risk_detections += 1
        
        return analysis
    
    def _check_pre_1970_documentation(self, chain: ProvenanceChain, 
                                     analysis: ProvenanceAnalysis) -> None:
        """Check if provenance documented before 1970 UNESCO Convention"""
        pre_1970_docs = [
            doc for doc in chain.all_documents 
            if doc.date < self.UNESCO_1970_DATE
        ]
        
        if not pre_1970_docs and chain.origin_date_estimate and \
           chain.origin_date_estimate < self.UNESCO_1970_DATE:
            analysis.pre_1970_documentation = False
            analysis.red_flags.append((
                RedFlag.DOCUMENTATION_GAP,
                f"No documentation before 1970 UNESCO Convention baseline. "
                f"Item estimated from {chain.origin_date_estimate.year}, "
                f"but earliest document is {min(doc.date for doc in chain.all_documents).year if chain.all_documents else 'unknown'}."
            ))
    
    def _detect_documentation_gaps(self, chain: ProvenanceChain,
                                   analysis: ProvenanceAnalysis) -> None:
        """Identify suspicious gaps in ownership documentation"""
        if len(chain.ownership_periods) < 2:
            return
        
        # Sort by start date
        sorted_periods = sorted(chain.ownership_periods, key=lambda p: p.start_date)
        
        for i in range(len(sorted_periods) - 1):
            current = sorted_periods[i]
            next_period = sorted_periods[i + 1]
            
            if current.end_date:
                gap = next_period.start_date - current.end_date
                gap_years = gap.days / 365.25
                
                if gap_years > self.CRITICAL_GAP_YEARS:
                    analysis.documentation_gaps.append((current.end_date, next_period.start_date))
                    analysis.red_flags.append((
                        RedFlag.DOCUMENTATION_GAP,
                        f"Critical {gap_years:.1f}-year documentation gap between "
                        f"{current.owner_name} and {next_period.owner_name}"
                    ))
                elif gap_years > self.MODERATE_GAP_YEARS:
                    analysis.documentation_gaps.append((current.end_date, next_period.start_date))
                    analysis.red_flags.append((
                        RedFlag.DOCUMENTATION_GAP,
                        f"Moderate {gap_years:.1f}-year documentation gap - requires explanation"
                    ))
    
    def _detect_swiss_collector(self, chain: ProvenanceChain,
                                analysis: ProvenanceAnalysis) -> None:
        """Detect 'Swiss collector' red flag pattern"""
        for period in chain.ownership_periods:
            owner_lower = period.owner_name.lower()
            
            # Check against known patterns
            for pattern in self.SWISS_COLLECTOR_PATTERNS:
                if re.search(pattern, owner_lower, re.IGNORECASE):
                    analysis.suspicious_owners.append(period.owner_name)
                    analysis.red_flags.append((
                        RedFlag.SWISS_COLLECTOR,
                        f"Suspicious 'Swiss collector' pattern: {period.owner_name}. "
                        f"Common false provenance in art trafficking."
                    ))
                    break
            
            # Check for anonymous ownership
            if period.is_anonymous or "anonymous" in owner_lower or "private" in owner_lower:
                analysis.suspicious_owners.append(period.owner_name)
                analysis.red_flags.append((
                    RedFlag.SWISS_COLLECTOR,
                    f"Anonymous ownership: {period.owner_name}. Provenance obscured."
                ))
    
    def _detect_shell_companies(self, chain: ProvenanceChain,
                               analysis: ProvenanceAnalysis) -> None:
        """Detect shell company ownership patterns"""
        for period in chain.ownership_periods:
            if period.is_shell_company:
                analysis.suspicious_owners.append(period.owner_name)
                analysis.red_flags.append((
                    RedFlag.SHELL_COMPANY,
                    f"Shell company ownership: {period.owner_name} in {period.jurisdiction}. "
                    f"May conceal beneficial owner."
                ))
                continue
            
            # Check for shell company indicators
            owner_lower = period.owner_name.lower()
            location_lower = period.location.lower()
            
            for indicator in self.SHELL_COMPANY_INDICATORS:
                if indicator in owner_lower or indicator in location_lower:
                    analysis.suspicious_owners.append(period.owner_name)
                    analysis.red_flags.append((
                        RedFlag.SHELL_COMPANY,
                        f"Possible shell company: {period.owner_name}. "
                        f"Contains indicator '{indicator}'."
                    ))
                    break
    
    def _analyze_price_anomalies(self, chain: ProvenanceChain,
                                 analysis: ProvenanceAnalysis) -> None:
        """Detect suspicious price changes indicating laundering"""
        prices = []
        for period in chain.ownership_periods:
            if period.acquisition_price:
                prices.append((period.start_date, period.acquisition_price, "acquisition", period.owner_name))
            if period.disposition_price:
                prices.append((period.end_date or datetime.now(), period.disposition_price, "disposition", period.owner_name))
        
        if len(prices) < 2:
            return
        
        # Sort by date
        prices.sort(key=lambda x: x[0])
        
        # Check for anomalies
        for i in range(len(prices) - 1):
            current_date, current_price, current_type, current_owner = prices[i]
            next_date, next_price, next_type, next_owner = prices[i + 1]
            
            # Calculate price change
            if current_price > 0:
                price_change_pct = ((next_price - current_price) / current_price) * 100
                years_elapsed = (next_date - current_date).days / 365.25
                
                # Suspicious: Massive undervaluation (customs fraud)
                if price_change_pct < -50 and years_elapsed < 2:
                    analysis.price_anomalies.append({
                        "from_owner": current_owner,
                        "to_owner": next_owner,
                        "price_drop_pct": price_change_pct,
                        "years": years_elapsed,
                        "suspicion": "customs_fraud_undervaluation"
                    })
                    analysis.red_flags.append((
                        RedFlag.PRICE_ANOMALY,
                        f"Suspicious {price_change_pct:.1f}% price drop from ${current_price:,.0f} to ${next_price:,.0f} "
                        f"in {years_elapsed:.1f} years. May indicate customs fraud."
                    ))
                
                # Suspicious: Massive overvaluation (laundering)
                elif price_change_pct > 500 and years_elapsed < 5:
                    analysis.price_anomalies.append({
                        "from_owner": current_owner,
                        "to_owner": next_owner,
                        "price_increase_pct": price_change_pct,
                        "years": years_elapsed,
                        "suspicion": "money_laundering_overvaluation"
                    })
                    analysis.red_flags.append((
                        RedFlag.PRICE_ANOMALY,
                        f"Suspicious {price_change_pct:.1f}% price increase from ${current_price:,.0f} to ${next_price:,.0f} "
                        f"in {years_elapsed:.1f} years. May indicate money laundering."
                    ))
    
    def _detect_transit_laundering(self, chain: ProvenanceChain,
                                   analysis: ProvenanceAnalysis) -> None:
        """Detect transit country laundering patterns"""
        if len(chain.ownership_periods) < 3:
            return
        
        # Look for pattern: Origin -> Transit hub -> Final destination
        for i in range(len(chain.ownership_periods) - 2):
            origin = chain.ownership_periods[i]
            transit = chain.ownership_periods[i + 1]
            final = chain.ownership_periods[i + 2]
            
            if transit.location.lower() in self.TRANSIT_LAUNDERING_COUNTRIES:
                # Check if transit period is short (< 2 years)
                if transit.end_date and (transit.end_date - transit.start_date).days < 730:
                    analysis.red_flags.append((
                        RedFlag.TRANSIT_LAUNDERING,
                        f"Transit country laundering: {origin.location} -> {transit.location} -> {final.location}. "
                        f"Brief stop in {transit.location} ({(transit.end_date - transit.start_date).days} days) "
                        f"may be provenance laundering."
                    ))
    
    def _check_origin_export(self, chain: ProvenanceChain,
                            analysis: ProvenanceAnalysis) -> None:
        """Check for valid export license from origin country"""
        if not chain.origin_location:
            return
        
        # Look for export license from origin
        export_licenses = [
            doc for doc in chain.all_documents
            if doc.document_type == DocumentType.EXPORT_LICENSE
            and chain.origin_location.lower() in doc.location.lower()
        ]
        
        if export_licenses:
            analysis.origin_export_verified = True
        else:
            analysis.origin_export_verified = False
            analysis.red_flags.append((
                RedFlag.MISSING_EXPORT_LICENSE,
                f"No export license from origin country ({chain.origin_location}). "
                f"May violate cultural property laws."
            ))
    
    def _check_conflict_zone_risk(self, chain: ProvenanceChain,
                                  analysis: ProvenanceAnalysis) -> None:
        """Check if item emerged from conflict zone during war/instability"""
        # Conflict zones and periods (simplified)
        conflict_zones = {
            "iraq": [(datetime(2003, 3, 20), datetime(2011, 12, 15))],  # Iraq War
            "syria": [(datetime(2011, 3, 15), datetime.now())],  # Syrian Civil War
            "libya": [(datetime(2011, 2, 15), datetime(2020, 10, 23))],  # Libyan Civil War
            "afghanistan": [(datetime(2001, 10, 7), datetime(2021, 8, 30))],  # Afghan War
            "yemen": [(datetime(2014, 9, 21), datetime.now())],  # Yemeni Civil War
        }
        
        if not chain.origin_location:
            return
        
        origin_lower = chain.origin_location.lower()
        
        for country, periods in conflict_zones.items():
            if country in origin_lower:
                # Check if item appeared during conflict
                for conflict_start, conflict_end in periods:
                    for period in chain.ownership_periods:
                        if conflict_start <= period.start_date <= conflict_end:
                            analysis.conflict_zone_concern = True
                            analysis.recent_looting_risk = True
                            analysis.red_flags.append((
                                RedFlag.CONFLICT_ZONE_ORIGIN,
                                f"Item from {chain.origin_location} appeared during conflict "
                                f"({conflict_start.year}-{conflict_end.year if conflict_end != datetime.now() else 'present'}). "
                                f"High risk of looting/trafficking."
                            ))
                            return
    
    def _analyze_jurisdiction_changes(self, chain: ProvenanceChain,
                                      analysis: ProvenanceAnalysis) -> None:
        """Track rapid jurisdiction changes (may indicate laundering)"""
        if len(chain.ownership_periods) < 2:
            return
        
        jurisdictions = []
        for period in sorted(chain.ownership_periods, key=lambda p: p.start_date):
            jurisdictions.append((period.jurisdiction, period.start_date))
        
        # Detect rapid changes
        rapid_changes = 0
        for i in range(len(jurisdictions) - 1):
            current_juris, current_date = jurisdictions[i]
            next_juris, next_date = jurisdictions[i + 1]
            
            if current_juris != next_juris:
                days_diff = (next_date - current_date).days
                analysis.jurisdiction_changes.append((current_juris, next_juris, next_date))
                
                if days_diff < 365:  # Less than 1 year
                    rapid_changes += 1
        
        if rapid_changes >= 3:
            analysis.red_flags.append((
                RedFlag.MULTIPLE_JURISDICTIONS,
                f"Rapid jurisdiction changes ({rapid_changes} changes in short period). "
                f"May indicate money laundering or provenance obscuring."
            ))
    
    def _check_recent_restoration(self, chain: ProvenanceChain,
                                  analysis: ProvenanceAnalysis) -> None:
        """Check for recent restoration (may conceal recent looting)"""
        restoration_docs = [
            doc for doc in chain.all_documents
            if doc.document_type == DocumentType.RESTORATION_RECORD
        ]
        
        if not restoration_docs:
            return
        
        # Check if restoration very recent compared to item age
        recent_cutoff = datetime.now() - timedelta(days=365 * 5)  # Last 5 years
        
        for doc in restoration_docs:
            if doc.date > recent_cutoff:
                # If item is ancient but restoration recent, suspicious
                if chain.origin_date_estimate and \
                   (datetime.now() - chain.origin_date_estimate).days > 365 * 100:  # 100+ years old
                    analysis.red_flags.append((
                        RedFlag.FAKE_RESTORATION,
                        f"Recent restoration ({doc.date.year}) of ancient item. "
                        f"May conceal fresh looting damage."
                    ))
    
    def _calculate_risk_score(self, analysis: ProvenanceAnalysis) -> float:
        """Calculate overall risk score (0-1)"""
        score = 0.0
        
        # Weight different red flags
        weights = {
            RedFlag.CONFLICT_ZONE_ORIGIN: 0.25,
            RedFlag.DOCUMENTATION_GAP: 0.15,
            RedFlag.MISSING_EXPORT_LICENSE: 0.20,
            RedFlag.SWISS_COLLECTOR: 0.10,
            RedFlag.SHELL_COMPANY: 0.12,
            RedFlag.TRANSIT_LAUNDERING: 0.15,
            RedFlag.PRICE_ANOMALY: 0.10,
            RedFlag.FAKE_RESTORATION: 0.08,
            RedFlag.MULTIPLE_JURISDICTIONS: 0.10,
            RedFlag.FORGED_DOCUMENTS: 0.30,
            RedFlag.KNOWN_TRAFFICKER: 0.35,
            RedFlag.RECENT_EXPORT: 0.18
        }
        
        # Sum weighted flags (cap at 1.0)
        for flag, _ in analysis.red_flags:
            score += weights.get(flag, 0.05)
        
        # Additional penalties
        if not analysis.pre_1970_documentation:
            score += 0.15
        
        if len(analysis.documentation_gaps) > 2:
            score += 0.10
        
        if len(analysis.suspicious_owners) > 1:
            score += 0.08
        
        return min(score, 1.0)
    
    def _determine_risk_level(self, risk_score: float) -> RiskLevel:
        """Determine risk level from score"""
        if risk_score >= 0.75:
            return RiskLevel.CRITICAL
        elif risk_score >= 0.50:
            return RiskLevel.HIGH
        elif risk_score >= 0.30:
            return RiskLevel.MODERATE
        elif risk_score >= 0.10:
            return RiskLevel.LOW
        else:
            return RiskLevel.CLEAR
    
    def _generate_recommendations(self, analysis: ProvenanceAnalysis) -> None:
        """Generate actionable recommendations based on findings"""
        if analysis.overall_risk in [RiskLevel.HIGH, RiskLevel.CRITICAL]:
            analysis.requires_further_investigation = True
            analysis.recommendations.append(
                "URGENT: Initiate full forensic investigation of provenance chain"
            )
        
        if not analysis.pre_1970_documentation:
            analysis.recommendations.append(
                "Obtain documentation establishing pre-1970 UNESCO Convention provenance"
            )
        
        if not analysis.origin_export_verified:
            analysis.recommendations.append(
                f"Verify export license from origin country ({analysis.chain.origin_location})"
            )
            analysis.repatriation_candidate = True
        
        if analysis.conflict_zone_concern:
            analysis.recommendations.append(
                "Cross-reference with Interpol stolen art database and UNESCO Red Lists"
            )
            analysis.repatriation_candidate = True
        
        if len(analysis.suspicious_owners) > 0:
            analysis.recommendations.append(
                f"Investigate beneficial ownership of: {', '.join(analysis.suspicious_owners)}"
            )
        
        if len(analysis.price_anomalies) > 0:
            analysis.recommendations.append(
                "Conduct financial forensics on transaction patterns (potential laundering)"
            )
        
        if len(analysis.documentation_gaps) > 1:
            analysis.recommendations.append(
                "Request additional documentation to fill chronological gaps"
            )
    
    def batch_analyze(self, chains: List[ProvenanceChain]) -> List[ProvenanceAnalysis]:
        """
        Analyze multiple provenance chains in batch.
        
        Args:
            chains: List of ProvenanceChain objects
            
        Returns:
            List of ProvenanceAnalysis results
        """
        results = []
        for chain in chains:
            results.append(self.analyze_chain(chain))
        return results
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get analyzer statistics"""
        return {
            "total_analyses": self.analysis_count,
            "high_risk_detections": self.high_risk_detections,
            "high_risk_rate": self.high_risk_detections / self.analysis_count if self.analysis_count > 0 else 0.0
        }


# Example usage and testing
if __name__ == "__main__":
    print("=" * 80)
    print("PROVENANCE CHAIN ANALYZER - Test Cases")
    print("Based on Medici Conspiracy Investigation Techniques")
    print("=" * 80)
    
    analyzer = ProvenanceChainAnalyzer()
    
    # Test Case 1: Suspicious antiquity with Swiss collector
    print("\n" + "=" * 80)
    print("TEST CASE 1: Suspicious Etruscan Vase")
    print("=" * 80)
    
    chain1 = ProvenanceChain(
        item_id="ITEM-001",
        item_description="Etruscan red-figure krater, 5th century BCE",
        item_category="antiquity",
        origin_location="Italy",
        origin_date_estimate=datetime(450, 1, 1),  # ~450 BCE
        current_owner="Major Museum",
        current_location="New York, USA",
        ownership_periods=[
            OwnershipPeriod(
                owner_name="Private Swiss Collector",
                owner_type="collector",
                start_date=datetime(1985, 3, 15),
                end_date=datetime(1995, 6, 20),
                location="Geneva, Switzerland",
                jurisdiction="Switzerland",
                acquisition_method="unknown",
                is_anonymous=True
            ),
            OwnershipPeriod(
                owner_name="Prominent Gallery London",
                owner_type="gallery",
                start_date=datetime(1995, 6, 20),
                end_date=datetime(1998, 11, 10),
                location="London, UK",
                jurisdiction="United Kingdom",
                acquisition_method="purchase",
                acquisition_price=500000,
                disposition_method="sale",
                disposition_price=1200000
            ),
            OwnershipPeriod(
                owner_name="Major Museum",
                owner_type="museum",
                start_date=datetime(1998, 11, 10),
                end_date=None,
                location="New York, USA",
                jurisdiction="United States",
                acquisition_method="purchase",
                acquisition_price=1200000
            )
        ],
        all_documents=[
            ProvenanceDocument(
                document_type=DocumentType.GALLERY_INVOICE,
                date=datetime(1995, 6, 20),
                issuer="Prominent Gallery London",
                recipient="Private Swiss Collector",
                location="London",
                jurisdiction="United Kingdom",
                transaction_value=500000
            ),
            ProvenanceDocument(
                document_type=DocumentType.AUCTION_RECORD,
                date=datetime(1998, 11, 10),
                issuer="Christie's",
                recipient="Major Museum",
                location="New York",
                jurisdiction="United States",
                transaction_value=1200000
            )
        ]
    )
    
    analysis1 = analyzer.analyze_chain(chain1)
    
    print(f"\nItem: {chain1.item_description}")
    print(f"Origin: {chain1.origin_location}, ~{chain1.origin_date_estimate.year}")
    print(f"\nRisk Assessment:")
    print(f"  Overall Risk: {analysis1.overall_risk.value.upper()}")
    print(f"  Risk Score: {analysis1.risk_score:.2f}")
    print(f"\nRed Flags Detected: {len(analysis1.red_flags)}")
    for flag, explanation in analysis1.red_flags:
        print(f"  • [{flag.value}] {explanation}")
    
    print(f"\nRecommendations:")
    for rec in analysis1.recommendations:
        print(f"  • {rec}")
    
    # Test Case 2: Clean provenance
    print("\n" + "=" * 80)
    print("TEST CASE 2: Well-Documented Painting")
    print("=" * 80)
    
    chain2 = ProvenanceChain(
        item_id="ITEM-002",
        item_description="Impressionist landscape painting, 1890",
        item_category="art",
        origin_location="France",
        origin_date_estimate=datetime(1890, 1, 1),
        current_owner="Art Collector",
        ownership_periods=[
            OwnershipPeriod(
                owner_name="Original Artist Family",
                owner_type="individual",
                start_date=datetime(1890, 1, 1),
                end_date=datetime(1950, 5, 10),
                location="Paris, France",
                jurisdiction="France",
                acquisition_method="inheritance"
            ),
            OwnershipPeriod(
                owner_name="Established Paris Gallery",
                owner_type="gallery",
                start_date=datetime(1950, 5, 10),
                end_date=datetime(1975, 8, 15),
                location="Paris, France",
                jurisdiction="France",
                acquisition_method="purchase",
                acquisition_price=10000,
                disposition_method="sale",
                disposition_price=50000
            ),
            OwnershipPeriod(
                owner_name="John Smith",
                owner_type="individual",
                start_date=datetime(1975, 8, 15),
                end_date=None,
                location="Boston, USA",
                jurisdiction="United States",
                acquisition_method="purchase",
                acquisition_price=50000
            )
        ],
        all_documents=[
            ProvenanceDocument(
                document_type=DocumentType.BILL_OF_SALE,
                date=datetime(1950, 5, 10),
                issuer="Artist Family Estate",
                recipient="Established Paris Gallery",
                location="Paris",
                jurisdiction="France",
                transaction_value=10000,
                authenticity_verified=True,
                authenticity_score=0.95
            ),
            ProvenanceDocument(
                document_type=DocumentType.EXPORT_LICENSE,
                date=datetime(1975, 8, 1),
                issuer="French Ministry of Culture",
                recipient="John Smith",
                location="Paris",
                jurisdiction="France"
            ),
            ProvenanceDocument(
                document_type=DocumentType.CUSTOMS_DECLARATION,
                date=datetime(1975, 8, 14),
                issuer="US Customs",
                recipient="John Smith",
                location="Boston",
                jurisdiction="United States",
                declared_value=50000
            )
        ]
    )
    
    analysis2 = analyzer.analyze_chain(chain2)
    
    print(f"\nItem: {chain2.item_description}")
    print(f"Origin: {chain2.origin_location}, {chain2.origin_date_estimate.year}")
    print(f"\nRisk Assessment:")
    print(f"  Overall Risk: {analysis2.overall_risk.value.upper()}")
    print(f"  Risk Score: {analysis2.risk_score:.2f}")
    print(f"\nRed Flags Detected: {len(analysis2.red_flags)}")
    if analysis2.red_flags:
        for flag, explanation in analysis2.red_flags:
            print(f"  • [{flag.value}] {explanation}")
    else:
        print("  None - Clean provenance")
    
    # Statistics
    print("\n" + "=" * 80)
    print("ANALYZER STATISTICS")
    print("=" * 80)
    stats = analyzer.get_statistics()
    print(f"Total Analyses: {stats['total_analyses']}")
    print(f"High Risk Detections: {stats['high_risk_detections']}")
    print(f"High Risk Rate: {stats['high_risk_rate']:.1%}")
    
    print("\n✅ Provenance Chain Analyzer: OPERATIONAL")
