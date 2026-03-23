"""
Whistleblower & Leak Analysis Framework
========================================

Analyze whistleblowers, anonymous sources, and information leaks based on MI5 counterintelligence methods.
Assess motivations, credibility, and leak impact.

Applications:
- Anonymous source verification
- Leak triangulation and validation
- Whistleblower credibility assessment
- Information damage assessment
- OSINT leak analysis
"""

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional, Set, Tuple
from enum import Enum
import statistics


class WhistleblowerType(Enum):
    """Whistleblower classification"""
    GENUINE_CONSCIENCE = "genuine_conscience"  # True ethical motivation
    DISGRUNTLED_EMPLOYEE = "disgruntled_employee"  # Revenge/grievance
    FOREIGN_AGENT = "foreign_agent"  # Espionage
    OPPORTUNIST = "opportunist"  # Fame/money
    FABRICATOR = "fabricator"  # False information
    DOUBLE_AGENT = "double_agent"  # Working for target
    UNWITTING = "unwitting"  # Manipulated by others


class LeakType(Enum):
    """Types of leaks"""
    CLASSIFIED_DOCUMENT = "classified_document"
    INTERNAL_COMMUNICATION = "internal_communication"
    FINANCIAL_RECORD = "financial_record"
    PERSONAL_DATA = "personal_data"
    TRADE_SECRET = "trade_secret"
    OPERATIONAL_DETAIL = "operational_detail"
    SOURCE_IDENTITY = "source_identity"
    STRATEGIC_PLAN = "strategic_plan"


class Motivation(Enum):
    """Whistleblower motivation"""
    ETHICAL_CONCERN = "ethical_concern"  # Public interest
    REVENGE = "revenge"  # Personal grievance
    FINANCIAL_GAIN = "financial_gain"  # Selling information
    IDEOLOGY = "ideology"  # Political/religious beliefs
    COERCION = "coercion"  # Blackmail/threat
    PSYCHOLOGICAL = "psychological"  # Narcissism/attention-seeking
    PATRIOTISM = "patriotism"  # National interest
    FOREIGN_SERVICE = "foreign_service"  # Working for foreign power


class DamageLevel(Enum):
    """Information damage assessment"""
    MINIMAL = "minimal"  # Public information
    LIMITED = "limited"  # Minor operational impact
    MODERATE = "moderate"  # Significant but recoverable
    SERIOUS = "serious"  # Major operational compromise
    CRITICAL = "critical"  # Lives at risk, strategic damage
    CATASTROPHIC = "catastrophic"  # National security crisis


class VerificationStatus(Enum):
    """Information verification"""
    UNVERIFIED = "unverified"
    PARTIALLY_VERIFIED = "partially_verified"
    VERIFIED = "verified"
    FABRICATED = "fabricated"
    DISINFORMATION = "disinformation"


@dataclass
class LeakItem:
    """Individual leaked item"""
    leak_id: str
    leak_type: LeakType
    
    # Content
    description: str = ""
    classification_level: str = ""  # CONFIDENTIAL, SECRET, TOP SECRET
    
    # Source
    original_classification: str = ""
    original_compartment: str = ""  # SCI, SAP, etc.
    
    # Metadata
    leak_date: Optional[datetime] = None
    publication_date: Optional[datetime] = None
    
    # Verification
    verification_status: VerificationStatus = VerificationStatus.UNVERIFIED
    accuracy_score: float = 0.5  # 0-1
    corroborating_sources: int = 0
    
    # Damage
    damage_level: DamageLevel = DamageLevel.MINIMAL
    damage_description: str = ""
    
    # Attribution
    likely_source_access: List[str] = field(default_factory=list)  # Who could access this?
    unique_identifiers: List[str] = field(default_factory=list)  # Tracking marks


@dataclass
class Whistleblower:
    """Whistleblower/anonymous source profile"""
    source_id: str
    
    # Identity (if known)
    name: Optional[str] = None
    identity_known: bool = False
    
    # Access
    claimed_position: str = ""
    claimed_clearance: str = ""
    verified_access: bool = False
    
    # Assessment
    whistleblower_type: Optional[WhistleblowerType] = None
    primary_motivation: Optional[Motivation] = None
    secondary_motivations: List[Motivation] = field(default_factory=list)
    
    # Credibility
    credibility_score: float = 0.5  # 0-1
    reliability_track_record: float = 0.5  # 0-1 (past accuracy)
    
    # Behavioral indicators
    timeline_consistency: float = 0.5  # Story consistency
    detail_appropriateness: float = 0.5  # Right level of detail
    knowledge_authenticity: float = 0.5  # Insider knowledge vs research
    
    # Red flags
    red_flags: List[str] = field(default_factory=list)
    green_flags: List[str] = field(default_factory=list)
    
    # Context
    first_contact: Optional[datetime] = None
    communication_method: str = ""  # Email, drop box, media, etc.
    
    # Risk
    foreign_contact: bool = False
    financial_motivation_detected: bool = False
    revenge_indicators: int = 0


@dataclass
class LeakEvent:
    """Complete leak event"""
    event_id: str
    event_date: datetime
    
    # Source
    whistleblower_id: Optional[str] = None
    anonymous: bool = True
    
    # Content
    leaked_items: List[LeakItem] = field(default_factory=list)
    
    # Publication
    published_by: str = ""  # Media outlet, platform
    publication_date: Optional[datetime] = None
    
    # Impact
    overall_damage: DamageLevel = DamageLevel.MINIMAL
    
    # Investigation
    investigation_opened: bool = False
    suspects_identified: List[str] = field(default_factory=list)
    
    # Response
    damage_mitigation_actions: List[str] = field(default_factory=list)
    legal_action: bool = False


@dataclass
class LeakAnalysis:
    """Analysis of whistleblower/leak"""
    analysis_id: str
    analysis_date: datetime
    
    # Subject
    event_id: str
    whistleblower_name: str
    
    # Authenticity assessment
    authenticity_score: float = 0.5  # 0-1 (genuine vs fabricated)
    information_accuracy: float = 0.5  # 0-1
    
    # Motivation assessment
    assessed_motivation: Optional[Motivation] = None
    motivation_confidence: float = 0.5
    
    # Type assessment
    assessed_type: Optional[WhistleblowerType] = None
    type_confidence: float = 0.5
    
    # Credibility
    overall_credibility: float = 0.5  # 0-1
    reliability_rating: str = "medium"  # low, medium, high
    
    # Damage assessment
    assessed_damage: DamageLevel = DamageLevel.MINIMAL
    damage_justification: str = ""
    
    # Red flags identified
    red_flags_count: int = 0
    critical_red_flags: List[str] = field(default_factory=list)
    
    # Green flags identified
    green_flags_count: int = 0
    
    # Verification
    verified_items: int = 0
    unverified_items: int = 0
    fabricated_items: int = 0
    
    # Attribution
    likely_insiders: List[str] = field(default_factory=list)
    access_requirements: List[str] = field(default_factory=list)
    
    # Recommendations
    investigation_priority: str = "medium"  # low, medium, high, critical
    recommended_actions: List[str] = field(default_factory=list)
    
    # Verdict
    assessment_summary: str = ""


class WhistleblowerAnalyzer:
    """
    Whistleblower & Leak Analysis Framework
    
    Analyzes whistleblowers and leaks using:
    - Motivation assessment (genuine vs malicious)
    - Information verification and accuracy
    - Damage impact analysis
    - Source attribution and insider identification
    - Credibility scoring
    - Red flag detection
    
    OSINT Applications:
    - Anonymous source verification
    - Leak triangulation across sources
    - Public whistleblower credibility
    - Document authenticity verification
    """
    
    # Analysis thresholds
    HIGH_CREDIBILITY_THRESHOLD = 0.75
    LOW_CREDIBILITY_THRESHOLD = 0.4
    HIGH_RISK_RED_FLAGS = 3
    VERIFICATION_THRESHOLD = 0.7
    
    # Red flag weights
    RED_FLAG_WEIGHTS = {
        "foreign_contact": 0.3,
        "financial_motivation": 0.2,
        "no_verification": 0.15,
        "inconsistent_timeline": 0.15,
        "excessive_claims": 0.1,
        "fabricated_content": 0.4
    }
    
    def __init__(self):
        self.whistleblowers: Dict[str, Whistleblower] = {}
        self.leak_events: Dict[str, LeakEvent] = {}
        self.analyses: Dict[str, LeakAnalysis] = {}
        self.analysis_count = 0
    
    def add_whistleblower(self, whistleblower: Whistleblower) -> None:
        """Add whistleblower to system"""
        self.whistleblowers[whistleblower.source_id] = whistleblower
    
    def add_leak_event(self, event: LeakEvent) -> None:
        """Add leak event"""
        self.leak_events[event.event_id] = event
    
    def analyze_whistleblower(
        self,
        event_id: str,
        analysis_id: str = "analysis_001"
    ) -> LeakAnalysis:
        """
        Analyze whistleblower and leak for credibility and damage.
        
        Args:
            event_id: Leak event to analyze
            analysis_id: Unique analysis identifier
            
        Returns:
            LeakAnalysis with assessment
        """
        self.analysis_count += 1
        
        event = self.leak_events.get(event_id)
        if not event:
            raise ValueError(f"Event {event_id} not found")
        
        whistleblower = None
        if event.whistleblower_id:
            whistleblower = self.whistleblowers.get(event.whistleblower_id)
        
        analysis = LeakAnalysis(
            analysis_id=analysis_id,
            analysis_date=datetime.now(),
            event_id=event_id,
            whistleblower_name=whistleblower.name if whistleblower and whistleblower.name else "Anonymous"
        )
        
        # Analyze leaked information
        self._analyze_leaked_information(event, analysis)
        
        # Assess whistleblower if known
        if whistleblower:
            self._assess_whistleblower(whistleblower, analysis)
        
        # Assess damage
        self._assess_damage(event, analysis)
        
        # Attribution analysis
        self._analyze_attribution(event, analysis)
        
        # Calculate overall credibility
        self._calculate_credibility(whistleblower, analysis)
        
        # Generate recommendations
        self._generate_recommendations(event, whistleblower, analysis)
        
        self.analyses[analysis_id] = analysis
        
        return analysis
    
    def _analyze_leaked_information(
        self,
        event: LeakEvent,
        analysis: LeakAnalysis
    ) -> None:
        """Analyze leaked information for accuracy and verification"""
        for item in event.leaked_items:
            if item.verification_status == VerificationStatus.VERIFIED:
                analysis.verified_items += 1
            elif item.verification_status in [VerificationStatus.FABRICATED, VerificationStatus.DISINFORMATION]:
                analysis.fabricated_items += 1
            else:
                analysis.unverified_items += 1
        
        # Calculate information accuracy
        if event.leaked_items:
            total_items = len(event.leaked_items)
            accuracy_scores = [item.accuracy_score for item in event.leaked_items]
            analysis.information_accuracy = statistics.mean(accuracy_scores)
            
            # Authenticity score based on verification
            verified_ratio = analysis.verified_items / total_items
            fabricated_ratio = analysis.fabricated_items / total_items
            
            analysis.authenticity_score = verified_ratio - (fabricated_ratio * 2)
            analysis.authenticity_score = max(0.0, min(1.0, analysis.authenticity_score))
    
    def _assess_whistleblower(
        self,
        whistleblower: Whistleblower,
        analysis: LeakAnalysis
    ) -> None:
        """Assess whistleblower motivation and type"""
        # Count red/green flags
        analysis.red_flags_count = len(whistleblower.red_flags)
        analysis.green_flags_count = len(whistleblower.green_flags)
        
        # Identify critical red flags
        critical_flags = [
            flag for flag in whistleblower.red_flags
            if any(critical in flag.lower() for critical in 
                   ['foreign', 'fabricat', 'disinformation', 'financial', 'double'])
        ]
        analysis.critical_red_flags = critical_flags
        
        # Assess motivation
        if whistleblower.primary_motivation:
            analysis.assessed_motivation = whistleblower.primary_motivation
            
            # Calculate confidence based on indicators
            confidence = 0.5
            
            # High confidence for clear motivations
            if whistleblower.primary_motivation in [Motivation.REVENGE, Motivation.FINANCIAL_GAIN]:
                if whistleblower.revenge_indicators > 2 or whistleblower.financial_motivation_detected:
                    confidence = 0.85
            elif whistleblower.primary_motivation == Motivation.ETHICAL_CONCERN:
                if analysis.green_flags_count > 2 and whistleblower.timeline_consistency > 0.7:
                    confidence = 0.8
            
            analysis.motivation_confidence = confidence
        
        # Assess type
        if whistleblower.whistleblower_type:
            analysis.assessed_type = whistleblower.whistleblower_type
            
            # Calculate type confidence
            type_confidence = 0.5
            
            # Foreign agent indicators
            if whistleblower.whistleblower_type == WhistleblowerType.FOREIGN_AGENT:
                if whistleblower.foreign_contact:
                    type_confidence = 0.9
            
            # Genuine conscience indicators
            elif whistleblower.whistleblower_type == WhistleblowerType.GENUINE_CONSCIENCE:
                if (whistleblower.timeline_consistency > 0.7 and
                    whistleblower.knowledge_authenticity > 0.7 and
                    not whistleblower.financial_motivation_detected):
                    type_confidence = 0.8
            
            analysis.type_confidence = type_confidence
    
    def _assess_damage(
        self,
        event: LeakEvent,
        analysis: LeakAnalysis
    ) -> None:
        """Assess damage from leak"""
        if not event.leaked_items:
            analysis.assessed_damage = DamageLevel.MINIMAL
            return
        
        # Get highest damage level
        damage_levels = {
            DamageLevel.MINIMAL: 0,
            DamageLevel.LIMITED: 1,
            DamageLevel.MODERATE: 2,
            DamageLevel.SERIOUS: 3,
            DamageLevel.CRITICAL: 4,
            DamageLevel.CATASTROPHIC: 5
        }
        
        max_damage = max(event.leaked_items, key=lambda x: damage_levels.get(x.damage_level, 0))
        analysis.assessed_damage = max_damage.damage_level
        
        # Count items by classification
        classified_items = [item for item in event.leaked_items 
                          if item.classification_level in ["SECRET", "TOP SECRET"]]
        
        # Build justification
        justification_parts = []
        
        if classified_items:
            justification_parts.append(
                f"{len(classified_items)} classified items leaked"
            )
        
        if any(item.leak_type == LeakType.SOURCE_IDENTITY for item in event.leaked_items):
            justification_parts.append("Source identities compromised")
        
        if any(item.leak_type == LeakType.OPERATIONAL_DETAIL for item in event.leaked_items):
            justification_parts.append("Operational details exposed")
        
        analysis.damage_justification = "; ".join(justification_parts) if justification_parts else "Minimal impact"
    
    def _analyze_attribution(
        self,
        event: LeakEvent,
        analysis: LeakAnalysis
    ) -> None:
        """Analyze who could have leaked information"""
        access_requirements_set = set()
        
        for item in event.leaked_items:
            # Collect required access
            if item.original_compartment:
                access_requirements_set.add(item.original_compartment)
            if item.classification_level:
                access_requirements_set.add(f"{item.classification_level} clearance")
            
            # Collect likely sources
            for source in item.likely_source_access:
                if source not in analysis.likely_insiders:
                    analysis.likely_insiders.append(source)
        
        analysis.access_requirements = list(access_requirements_set)
    
    def _calculate_credibility(
        self,
        whistleblower: Optional[Whistleblower],
        analysis: LeakAnalysis
    ) -> None:
        """Calculate overall credibility"""
        credibility = 0.5
        
        # Information accuracy (positive)
        credibility += analysis.information_accuracy * 0.3
        
        # Verification (positive)
        if analysis.verified_items + analysis.unverified_items > 0:
            verification_ratio = analysis.verified_items / (analysis.verified_items + analysis.unverified_items)
            credibility += verification_ratio * 0.2
        
        # Fabrication (negative)
        if analysis.fabricated_items > 0:
            credibility -= analysis.fabricated_items * 0.2
        
        # Whistleblower factors
        if whistleblower:
            # Timeline consistency (positive)
            credibility += (whistleblower.timeline_consistency - 0.5) * 0.2
            
            # Knowledge authenticity (positive)
            credibility += (whistleblower.knowledge_authenticity - 0.5) * 0.15
            
            # Red flags (negative)
            credibility -= min(0.4, analysis.red_flags_count * 0.1)
            
            # Critical red flags (severe negative)
            credibility -= len(analysis.critical_red_flags) * 0.15
            
            # Green flags (positive)
            credibility += min(0.3, analysis.green_flags_count * 0.05)
            
            # Track record (if exists)
            if whistleblower.reliability_track_record != 0.5:
                credibility += (whistleblower.reliability_track_record - 0.5) * 0.2
        
        # Clamp to 0-1
        analysis.overall_credibility = max(0.0, min(1.0, credibility))
        
        # Determine reliability rating
        if analysis.overall_credibility >= self.HIGH_CREDIBILITY_THRESHOLD:
            analysis.reliability_rating = "high"
        elif analysis.overall_credibility >= self.LOW_CREDIBILITY_THRESHOLD:
            analysis.reliability_rating = "medium"
        else:
            analysis.reliability_rating = "low"
    
    def _generate_recommendations(
        self,
        event: LeakEvent,
        whistleblower: Optional[Whistleblower],
        analysis: LeakAnalysis
    ) -> None:
        """Generate investigation recommendations"""
        # Priority assessment
        if analysis.assessed_damage in [DamageLevel.CRITICAL, DamageLevel.CATASTROPHIC]:
            analysis.investigation_priority = "critical"
        elif analysis.assessed_damage == DamageLevel.SERIOUS:
            analysis.investigation_priority = "high"
        elif len(analysis.critical_red_flags) >= self.HIGH_RISK_RED_FLAGS:
            analysis.investigation_priority = "high"
        elif analysis.overall_credibility < self.LOW_CREDIBILITY_THRESHOLD:
            analysis.investigation_priority = "high"  # Potential disinformation
        else:
            analysis.investigation_priority = "medium"
        
        # Recommendations
        if analysis.unverified_items > analysis.verified_items:
            analysis.recommended_actions.append(
                f"Verify {analysis.unverified_items} unverified claims through independent sources"
            )
        
        if analysis.fabricated_items > 0:
            analysis.recommended_actions.append(
                f"⚠️ {analysis.fabricated_items} fabricated items detected - "
                "assess disinformation campaign possibility"
            )
        
        if analysis.critical_red_flags:
            analysis.recommended_actions.append(
                f"🚨 Investigate {len(analysis.critical_red_flags)} critical red flags: "
                f"{', '.join(analysis.critical_red_flags[:2])}"
            )
        
        if analysis.likely_insiders:
            analysis.recommended_actions.append(
                f"Investigate {len(analysis.likely_insiders)} individuals with required access"
            )
        
        if whistleblower and whistleblower.foreign_contact:
            analysis.recommended_actions.append(
                "⚠️ Foreign contact detected - counterintelligence investigation recommended"
            )
        
        if analysis.assessed_damage in [DamageLevel.SERIOUS, DamageLevel.CRITICAL, DamageLevel.CATASTROPHIC]:
            analysis.recommended_actions.append(
                f"Implement damage mitigation for {analysis.assessed_damage.value.upper()} level breach"
            )
        
        # Summary
        if analysis.overall_credibility < self.LOW_CREDIBILITY_THRESHOLD:
            analysis.assessment_summary = (
                f"LOW CREDIBILITY ({analysis.overall_credibility:.0%}) - "
                f"{analysis.red_flags_count} red flags detected. "
                f"Assessed motivation: {analysis.assessed_motivation.value if analysis.assessed_motivation else 'Unknown'}. "
                f"Likely type: {analysis.assessed_type.value if analysis.assessed_type else 'Unknown'}. "
                f"Damage: {analysis.assessed_damage.value.upper()}. "
                "Recommend treating with extreme caution; possible disinformation."
            )
        elif analysis.overall_credibility >= self.HIGH_CREDIBILITY_THRESHOLD:
            analysis.assessment_summary = (
                f"HIGH CREDIBILITY ({analysis.overall_credibility:.0%}) - "
                f"{analysis.verified_items}/{analysis.verified_items + analysis.unverified_items} items verified. "
                f"{analysis.green_flags_count} positive indicators. "
                f"Damage: {analysis.assessed_damage.value.upper()}. "
                "Information appears authentic and reliable."
            )
        else:
            analysis.assessment_summary = (
                f"MEDIUM CREDIBILITY ({analysis.overall_credibility:.0%}) - "
                f"{analysis.verified_items} verified, {analysis.unverified_items} unverified items. "
                f"Damage: {analysis.assessed_damage.value.upper()}. "
                "Recommend independent corroboration before acting on information."
            )
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get analyzer statistics"""
        return {
            "total_whistleblowers": len(self.whistleblowers),
            "total_leak_events": len(self.leak_events),
            "analyses_performed": self.analysis_count,
            "avg_credibility": statistics.mean([a.overall_credibility for a in self.analyses.values()]) if self.analyses else 0.0,
            "high_credibility_sources": sum(1 for a in self.analyses.values() if a.reliability_rating == "high"),
            "low_credibility_sources": sum(1 for a in self.analyses.values() if a.reliability_rating == "low")
        }


# Test and demonstration
if __name__ == "__main__":
    print("=" * 80)
    print("WHISTLEBLOWER & LEAK ANALYSIS FRAMEWORK - Test Cases")
    print("Credibility Assessment and Damage Analysis")
    print("=" * 80)
    
    analyzer = WhistleblowerAnalyzer()
    
    # Test Case 1: Genuine whistleblower (Edward Snowden-like)
    genuine_whistleblower = Whistleblower(
        source_id="wb_001",
        name="Alex Martinez",
        identity_known=True,
        claimed_position="NSA Contractor",
        claimed_clearance="TOP SECRET/SCI",
        verified_access=True,
        whistleblower_type=WhistleblowerType.GENUINE_CONSCIENCE,
        primary_motivation=Motivation.ETHICAL_CONCERN,
        credibility_score=0.85,
        timeline_consistency=0.9,
        detail_appropriateness=0.85,
        knowledge_authenticity=0.95,
        green_flags=[
            "Consistent timeline across interviews",
            "Appropriate technical knowledge",
            "No financial demands",
            "Documented access to leaked programs",
            "Authentic insider terminology"
        ],
        red_flags=[],
        first_contact=datetime(2024, 6, 1),
        communication_method="Encrypted journalist contact",
        foreign_contact=False,
        financial_motivation_detected=False,
        revenge_indicators=0
    )
    analyzer.add_whistleblower(genuine_whistleblower)
    
    genuine_leak = LeakEvent(
        event_id="leak_001",
        event_date=datetime(2024, 6, 15),
        whistleblower_id="wb_001",
        anonymous=False,
        published_by="The Guardian",
        publication_date=datetime(2024, 6, 15)
    )
    
    # Add leaked items
    genuine_leak.leaked_items.append(LeakItem(
        leak_id="item_001",
        leak_type=LeakType.CLASSIFIED_DOCUMENT,
        description="Mass surveillance program details",
        classification_level="TOP SECRET",
        original_compartment="SCI - PRISM",
        verification_status=VerificationStatus.VERIFIED,
        accuracy_score=0.95,
        corroborating_sources=3,
        damage_level=DamageLevel.SERIOUS,
        damage_description="Surveillance capabilities exposed",
        likely_source_access=["NSA employees", "Contractors with SCI clearance"],
        unique_identifiers=["Document formatting matches NSA templates"]
    ))
    
    genuine_leak.leaked_items.append(LeakItem(
        leak_id="item_002",
        leak_type=LeakType.OPERATIONAL_DETAIL,
        description="Data collection methods",
        classification_level="SECRET",
        verification_status=VerificationStatus.VERIFIED,
        accuracy_score=0.9,
        corroborating_sources=2,
        damage_level=DamageLevel.MODERATE,
        likely_source_access=["NSA technical staff"]
    ))
    
    analyzer.add_leak_event(genuine_leak)
    
    # Test Case 2: Foreign agent disguised as whistleblower
    foreign_agent = Whistleblower(
        source_id="wb_002",
        name="Ivan Petrov",
        identity_known=True,
        claimed_position="CIA Analyst",
        claimed_clearance="SECRET",
        verified_access=False,
        whistleblower_type=WhistleblowerType.FOREIGN_AGENT,
        primary_motivation=Motivation.FOREIGN_SERVICE,
        secondary_motivations=[Motivation.FINANCIAL_GAIN],
        credibility_score=0.2,
        timeline_consistency=0.3,
        detail_appropriateness=0.4,
        knowledge_authenticity=0.25,
        red_flags=[
            "Known foreign intelligence contact",
            "Financial payment to Russian media outlet",
            "Inconsistent timeline of alleged employment",
            "Fabricated documents detected",
            "Knowledge gaps in claimed specialty",
            "Disinformation patterns match Russian active measures"
        ],
        green_flags=[],
        first_contact=datetime(2024, 8, 1),
        communication_method="Russian news agency",
        foreign_contact=True,
        financial_motivation_detected=True,
        revenge_indicators=0
    )
    analyzer.add_whistleblower(foreign_agent)
    
    foreign_leak = LeakEvent(
        event_id="leak_002",
        event_date=datetime(2024, 8, 10),
        whistleblower_id="wb_002",
        anonymous=False,
        published_by="RT News",
        publication_date=datetime(2024, 8, 10)
    )
    
    # Fabricated/disinformation items
    foreign_leak.leaked_items.append(LeakItem(
        leak_id="item_003",
        leak_type=LeakType.CLASSIFIED_DOCUMENT,
        description="Alleged CIA operation in Ukraine",
        classification_level="TOP SECRET",
        verification_status=VerificationStatus.FABRICATED,
        accuracy_score=0.1,
        corroborating_sources=0,
        damage_level=DamageLevel.MODERATE,  # Disinformation damage
        damage_description="False narrative spread",
        likely_source_access=[],
        unique_identifiers=["Document formatting inconsistent with CIA standards"]
    ))
    
    foreign_leak.leaked_items.append(LeakItem(
        leak_id="item_004",
        leak_type=LeakType.INTERNAL_COMMUNICATION,
        description="Fabricated email exchange",
        classification_level="CONFIDENTIAL",
        verification_status=VerificationStatus.DISINFORMATION,
        accuracy_score=0.05,
        damage_level=DamageLevel.LIMITED
    ))
    
    analyzer.add_leak_event(foreign_leak)
    
    # Analyze both cases
    print("\n" + "=" * 80)
    print("ANALYSIS: Genuine Whistleblower (Alex Martinez)")
    print("=" * 80)
    
    analysis1 = analyzer.analyze_whistleblower("leak_001")
    
    print(f"\nWhistleblower: {analysis1.whistleblower_name}")
    print(f"Event: {analysis1.event_id}")
    print(f"Analysis Date: {analysis1.analysis_date.strftime('%Y-%m-%d %H:%M')}")
    
    print(f"\n{'=' * 80}")
    print("CREDIBILITY ASSESSMENT")
    print(f"{'=' * 80}")
    print(f"Overall Credibility: {analysis1.overall_credibility:.0%}")
    print(f"Reliability Rating: {analysis1.reliability_rating.upper()}")
    print(f"Information Accuracy: {analysis1.information_accuracy:.0%}")
    print(f"Authenticity Score: {analysis1.authenticity_score:.0%}")
    
    print(f"\n{'=' * 80}")
    print("MOTIVATION & TYPE")
    print(f"{'=' * 80}")
    print(f"Assessed Motivation: {analysis1.assessed_motivation.value if analysis1.assessed_motivation else 'Unknown'}")
    print(f"Motivation Confidence: {analysis1.motivation_confidence:.0%}")
    print(f"Assessed Type: {analysis1.assessed_type.value if analysis1.assessed_type else 'Unknown'}")
    print(f"Type Confidence: {analysis1.type_confidence:.0%}")
    
    print(f"\n{'=' * 80}")
    print("INFORMATION VERIFICATION")
    print(f"{'=' * 80}")
    print(f"Verified Items: {analysis1.verified_items} ✓")
    print(f"Unverified Items: {analysis1.unverified_items}")
    print(f"Fabricated Items: {analysis1.fabricated_items}")
    
    print(f"\n{'=' * 80}")
    print("DAMAGE ASSESSMENT")
    print(f"{'=' * 80}")
    print(f"Assessed Damage Level: {analysis1.assessed_damage.value.upper()}")
    print(f"Justification: {analysis1.damage_justification}")
    
    print(f"\n{'=' * 80}")
    print("INDICATORS")
    print(f"{'=' * 80}")
    print(f"Green Flags: {analysis1.green_flags_count}")
    print(f"Red Flags: {analysis1.red_flags_count}")
    print(f"Critical Red Flags: {len(analysis1.critical_red_flags)}")
    
    if analysis1.access_requirements:
        print(f"\nRequired Access:")
        for req in analysis1.access_requirements:
            print(f"  • {req}")
    
    if analysis1.likely_insiders:
        print(f"\nLikely Insider Categories:")
        for insider in analysis1.likely_insiders:
            print(f"  • {insider}")
    
    print(f"\n{'=' * 80}")
    print("RECOMMENDATIONS")
    print(f"{'=' * 80}")
    print(f"Investigation Priority: {analysis1.investigation_priority.upper()}")
    
    if analysis1.recommended_actions:
        print(f"\nRecommended Actions:")
        for action in analysis1.recommended_actions:
            print(f"  • {action}")
    
    print(f"\n{'=' * 80}")
    print("ASSESSMENT SUMMARY")
    print(f"{'=' * 80}")
    print(analysis1.assessment_summary)
    
    # Foreign agent analysis
    print("\n\n" + "=" * 80)
    print("ANALYSIS: Foreign Agent / Disinformation (Ivan Petrov)")
    print("=" * 80)
    
    analysis2 = analyzer.analyze_whistleblower("leak_002")
    
    print(f"\nWhistleblower: {analysis2.whistleblower_name}")
    print(f"Event: {analysis2.event_id}")
    
    print(f"\n{'=' * 80}")
    print("CREDIBILITY ASSESSMENT")
    print(f"{'=' * 80}")
    print(f"Overall Credibility: {analysis2.overall_credibility:.0%} ⚠️")
    print(f"Reliability Rating: {analysis2.reliability_rating.upper()}")
    print(f"Information Accuracy: {analysis2.information_accuracy:.0%}")
    print(f"Authenticity Score: {analysis2.authenticity_score:.0%}")
    
    print(f"\n{'=' * 80}")
    print("MOTIVATION & TYPE")
    print(f"{'=' * 80}")
    print(f"Assessed Motivation: {analysis2.assessed_motivation.value if analysis2.assessed_motivation else 'Unknown'} ⚠️")
    print(f"Motivation Confidence: {analysis2.motivation_confidence:.0%}")
    print(f"Assessed Type: {analysis2.assessed_type.value if analysis2.assessed_type else 'Unknown'} 🚨")
    print(f"Type Confidence: {analysis2.type_confidence:.0%}")
    
    print(f"\n{'=' * 80}")
    print("INFORMATION VERIFICATION")
    print(f"{'=' * 80}")
    print(f"Verified Items: {analysis2.verified_items}")
    print(f"Unverified Items: {analysis2.unverified_items}")
    print(f"Fabricated Items: {analysis2.fabricated_items} 🚨")
    
    print(f"\n{'=' * 80}")
    print("DAMAGE ASSESSMENT")
    print(f"{'=' * 80}")
    print(f"Assessed Damage Level: {analysis2.assessed_damage.value.upper()}")
    print(f"Justification: {analysis2.damage_justification}")
    
    print(f"\n{'=' * 80}")
    print("🚨 INDICATORS")
    print(f"{'=' * 80}")
    print(f"Green Flags: {analysis2.green_flags_count}")
    print(f"Red Flags: {analysis2.red_flags_count} ⚠️")
    print(f"Critical Red Flags: {len(analysis2.critical_red_flags)} 🚨")
    
    if analysis2.critical_red_flags:
        print(f"\nCritical Red Flags:")
        for flag in analysis2.critical_red_flags:
            print(f"  🚨 {flag}")
    
    print(f"\n{'=' * 80}")
    print("RECOMMENDATIONS")
    print(f"{'=' * 80}")
    print(f"Investigation Priority: {analysis2.investigation_priority.upper()} 🚨")
    
    if analysis2.recommended_actions:
        print(f"\nRecommended Actions:")
        for action in analysis2.recommended_actions:
            print(f"  • {action}")
    
    print(f"\n{'=' * 80}")
    print("ASSESSMENT SUMMARY")
    print(f"{'=' * 80}")
    print(analysis2.assessment_summary)
    
    # Statistics
    print("\n\n" + "=" * 80)
    print("ANALYZER STATISTICS")
    print("=" * 80)
    
    stats = analyzer.get_statistics()
    for key, value in stats.items():
        if isinstance(value, float):
            print(f"{key.replace('_', ' ').title()}: {value:.0%}")
        else:
            print(f"{key.replace('_', ' ').title()}: {value}")
    
    print("\n✅ Whistleblower & Leak Analysis Framework: OPERATIONAL")
