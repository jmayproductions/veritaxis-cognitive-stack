"""
Persuasion Technique Analyzer
==============================

Identifies persuasion tactics in communications based on social psychology principles.
Detects Cialdini's 6 principles, compliance techniques, and influence strategies.

Applications:
- Social engineering detection
- Influence operation analysis
- Marketing/propaganda identification
- Agent recruitment tactic analysis
- OSINT communication analysis
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Dict, Optional
from enum import Enum
import re


class PersuasionPrinciple(Enum):
    """Cialdini's 6 principles of influence"""
    RECIPROCITY = "reciprocity"
    COMMITMENT_CONSISTENCY = "commitment_consistency"
    SOCIAL_PROOF = "social_proof"
    AUTHORITY = "authority"
    LIKING = "liking"
    SCARCITY = "scarcity"


class ComplianceTechnique(Enum):
    """Compliance-gaining techniques"""
    FOOT_IN_DOOR = "foot_in_door"  # Small request → big request
    DOOR_IN_FACE = "door_in_face"  # Big request (refused) → smaller request
    LOW_BALL = "low_ball"  # Attractive offer → add costs after commitment
    THATS_NOT_ALL = "thats_not_all"  # Add incentives before response
    DISRUPT_THEN_REFRAME = "disrupt_then_reframe"  # Confuse then redirect
    FEAR_THEN_RELIEF = "fear_then_relief"  # Create fear then offer solution


class PersuasionTactic(Enum):
    """Specific persuasion tactics"""
    EMOTIONAL_APPEAL = "emotional_appeal"
    LOGICAL_APPEAL = "logical_appeal"
    CREDIBILITY_APPEAL = "credibility_appeal"
    URGENCY_PRESSURE = "urgency_pressure"
    BANDWAGON_EFFECT = "bandwagon_effect"
    FALSE_DICHOTOMY = "false_dichotomy"
    LOADED_LANGUAGE = "loaded_language"
    APPEAL_TO_FEAR = "appeal_to_fear"
    APPEAL_TO_GREED = "appeal_to_greed"
    FLATTERY = "flattery"


@dataclass
class PersuasionIndicator:
    """Detected persuasion indicator"""
    indicator_id: str
    text_snippet: str
    
    # Classification
    principle: Optional[PersuasionPrinciple] = None
    technique: Optional[ComplianceTechnique] = None
    tactic: Optional[PersuasionTactic] = None
    
    # Strength
    confidence: float = 0.5  # 0-1
    manipulation_level: str = "low"  # low, medium, high
    
    # Context
    position: int = 0  # Character position in text
    explanation: str = ""


@dataclass
class Communication:
    """Communication to analyze"""
    comm_id: str
    content: str
    
    # Metadata
    source: str = ""
    medium: str = "text"  # text, email, social_media, advertisement
    timestamp: Optional[datetime] = None
    
    # Context
    target_audience: str = ""
    apparent_goal: str = ""


@dataclass
class PersuasionAnalysis:
    """Analysis results"""
    analysis_id: str
    comm_id: str
    analysis_date: datetime
    
    # Detected indicators
    indicators: List[PersuasionIndicator] = field(default_factory=list)
    
    # Summary counts
    total_indicators: int = 0
    high_manipulation_count: int = 0
    
    # By category
    principles_detected: List[PersuasionPrinciple] = field(default_factory=list)
    techniques_detected: List[ComplianceTechnique] = field(default_factory=list)
    tactics_detected: List[PersuasionTactic] = field(default_factory=list)
    
    # Assessment
    overall_manipulation_score: float = 0.0  # 0-100
    persuasion_intensity: str = "low"  # low, moderate, high, extreme
    
    # Intent assessment
    likely_intent: str = ""  # informational, commercial, political, malicious
    social_engineering_risk: float = 0.0  # 0-1
    
    # Recommendations
    red_flags: List[str] = field(default_factory=list)
    assessment_summary: str = ""


class PersuasionAnalyzer:
    """
    Persuasion Technique Analyzer
    
    Detects persuasion tactics using:
    - Cialdini's 6 principles of influence
    - Compliance-gaining techniques
    - Emotional/logical appeals
    - Urgency and scarcity markers
    - Authority and social proof indicators
    
    OSINT Applications:
    - Social media influence operation detection
    - Propaganda technique identification
    - Phishing/social engineering detection
    - Marketing manipulation analysis
    """
    
    # Keyword patterns for detection
    RECIPROCITY_PATTERNS = [
        r'\b(free|gift|bonus|complimentary|give you|offer you)\b',
        r'\b(in return|return the favor|owe|obligation)\b',
        r'\b(special offer|exclusive)\b'
    ]
    
    SCARCITY_PATTERNS = [
        r'\b(limited|scarce|rare|exclusive|while supplies last)\b',
        r'\b(only \d+|last chance|final|ending soon)\b',
        r'\b(act now|hurry|don\'t miss|running out)\b',
        r'\b(one-time|never again|won\'t last)\b'
    ]
    
    AUTHORITY_PATTERNS = [
        r'\b(expert|doctor|professor|official|certified)\b',
        r'\b(research shows|studies prove|scientists say)\b',
        r'\b(recommended by|endorsed by|approved)\b',
        r'\b(trust|trusted|credible|reputable)\b'
    ]
    
    SOCIAL_PROOF_PATTERNS = [
        r'\b(\d+[,\d]* (people|customers|users))\b',
        r'\b(everyone|most people|majority)\b',
        r'\b(popular|bestseller|trending|viral)\b',
        r'\b(join thousands|millions served)\b',
        r'\b(5-star|highly rated|top rated)\b'
    ]
    
    URGENCY_PATTERNS = [
        r'\b(urgent|immediately|now|today|asap)\b',
        r'\b(deadline|expires|time-sensitive)\b',
        r'\b(act fast|don\'t wait|instant)\b'
    ]
    
    FEAR_PATTERNS = [
        r'\b(danger|risk|threat|warning|alert)\b',
        r'\b(lose|miss out|regret|fail)\b',
        r'\b(vulnerable|exposed|unprotected)\b'
    ]
    
    FLATTERY_PATTERNS = [
        r'\b(you deserve|you\'re special|chosen|selected)\b',
        r'\b(smart|intelligent|wise|sophisticated)\b',
        r'\b(exclusive invitation|vip|elite)\b'
    ]
    
    def __init__(self):
        self.communications: Dict[str, Communication] = {}
        self.analyses: Dict[str, PersuasionAnalysis] = {}
        self.analysis_count = 0
    
    def add_communication(self, comm: Communication) -> None:
        """Add communication for analysis"""
        self.communications[comm.comm_id] = comm
    
    def analyze_persuasion(
        self,
        comm_id: str,
        analysis_id: str = "analysis_001"
    ) -> PersuasionAnalysis:
        """
        Analyze communication for persuasion techniques.
        
        Args:
            comm_id: Communication to analyze
            analysis_id: Unique analysis identifier
            
        Returns:
            PersuasionAnalysis with detected techniques
        """
        self.analysis_count += 1
        
        comm = self.communications.get(comm_id)
        if not comm:
            raise ValueError(f"Communication {comm_id} not found")
        
        analysis = PersuasionAnalysis(
            analysis_id=analysis_id,
            comm_id=comm_id,
            analysis_date=datetime.now()
        )
        
        text = comm.content.lower()
        indicator_counter = 0
        
        # Detect reciprocity
        for pattern in self.RECIPROCITY_PATTERNS:
            for match in re.finditer(pattern, text, re.IGNORECASE):
                indicator_counter += 1
                analysis.indicators.append(PersuasionIndicator(
                    indicator_id=f"ind_{indicator_counter}",
                    text_snippet=match.group(),
                    principle=PersuasionPrinciple.RECIPROCITY,
                    confidence=0.7,
                    manipulation_level="medium",
                    position=match.start(),
                    explanation="Triggers reciprocity norm - people feel obligated to return favors"
                ))
        
        # Detect scarcity
        for pattern in self.SCARCITY_PATTERNS:
            for match in re.finditer(pattern, text, re.IGNORECASE):
                indicator_counter += 1
                analysis.indicators.append(PersuasionIndicator(
                    indicator_id=f"ind_{indicator_counter}",
                    text_snippet=match.group(),
                    principle=PersuasionPrinciple.SCARCITY,
                    confidence=0.8,
                    manipulation_level="high",
                    position=match.start(),
                    explanation="Creates artificial scarcity to drive urgency"
                ))
        
        # Detect authority
        for pattern in self.AUTHORITY_PATTERNS:
            for match in re.finditer(pattern, text, re.IGNORECASE):
                indicator_counter += 1
                analysis.indicators.append(PersuasionIndicator(
                    indicator_id=f"ind_{indicator_counter}",
                    text_snippet=match.group(),
                    principle=PersuasionPrinciple.AUTHORITY,
                    confidence=0.65,
                    manipulation_level="medium",
                    position=match.start(),
                    explanation="Appeals to authority to increase compliance"
                ))
        
        # Detect social proof
        for pattern in self.SOCIAL_PROOF_PATTERNS:
            for match in re.finditer(pattern, text, re.IGNORECASE):
                indicator_counter += 1
                analysis.indicators.append(PersuasionIndicator(
                    indicator_id=f"ind_{indicator_counter}",
                    text_snippet=match.group(),
                    principle=PersuasionPrinciple.SOCIAL_PROOF,
                    confidence=0.75,
                    manipulation_level="medium",
                    position=match.start(),
                    explanation="Uses social validation to influence behavior"
                ))
        
        # Detect urgency tactics
        for pattern in self.URGENCY_PATTERNS:
            for match in re.finditer(pattern, text, re.IGNORECASE):
                indicator_counter += 1
                analysis.indicators.append(PersuasionIndicator(
                    indicator_id=f"ind_{indicator_counter}",
                    text_snippet=match.group(),
                    tactic=PersuasionTactic.URGENCY_PRESSURE,
                    confidence=0.8,
                    manipulation_level="high",
                    position=match.start(),
                    explanation="Creates time pressure to prevent careful consideration"
                ))
        
        # Detect fear appeals
        for pattern in self.FEAR_PATTERNS:
            for match in re.finditer(pattern, text, re.IGNORECASE):
                indicator_counter += 1
                analysis.indicators.append(PersuasionIndicator(
                    indicator_id=f"ind_{indicator_counter}",
                    text_snippet=match.group(),
                    tactic=PersuasionTactic.APPEAL_TO_FEAR,
                    confidence=0.7,
                    manipulation_level="high",
                    position=match.start(),
                    explanation="Uses fear to motivate action"
                ))
        
        # Detect flattery
        for pattern in self.FLATTERY_PATTERNS:
            for match in re.finditer(pattern, text, re.IGNORECASE):
                indicator_counter += 1
                analysis.indicators.append(PersuasionIndicator(
                    indicator_id=f"ind_{indicator_counter}",
                    text_snippet=match.group(),
                    principle=PersuasionPrinciple.LIKING,
                    tactic=PersuasionTactic.FLATTERY,
                    confidence=0.75,
                    manipulation_level="medium",
                    position=match.start(),
                    explanation="Uses flattery to increase liking and compliance"
                ))
        
        # Summarize findings
        self._summarize_analysis(analysis)
        
        self.analyses[analysis_id] = analysis
        
        return analysis
    
    def _summarize_analysis(self, analysis: PersuasionAnalysis) -> None:
        """Summarize analysis findings"""
        analysis.total_indicators = len(analysis.indicators)
        
        # Count high manipulation
        analysis.high_manipulation_count = sum(
            1 for ind in analysis.indicators if ind.manipulation_level == "high"
        )
        
        # Extract unique principles/techniques/tactics
        analysis.principles_detected = list(set(
            ind.principle for ind in analysis.indicators if ind.principle
        ))
        
        analysis.techniques_detected = list(set(
            ind.technique for ind in analysis.indicators if ind.technique
        ))
        
        analysis.tactics_detected = list(set(
            ind.tactic for ind in analysis.indicators if ind.tactic
        ))
        
        # Calculate manipulation score
        if analysis.indicators:
            confidence_sum = sum(ind.confidence for ind in analysis.indicators)
            high_weight = analysis.high_manipulation_count * 15
            med_weight = sum(10 for ind in analysis.indicators if ind.manipulation_level == "medium")
            
            analysis.overall_manipulation_score = min(100, confidence_sum * 5 + high_weight + med_weight)
        
        # Determine intensity
        if analysis.overall_manipulation_score >= 75:
            analysis.persuasion_intensity = "extreme"
        elif analysis.overall_manipulation_score >= 50:
            analysis.persuasion_intensity = "high"
        elif analysis.overall_manipulation_score >= 25:
            analysis.persuasion_intensity = "moderate"
        else:
            analysis.persuasion_intensity = "low"
        
        # Assess intent
        has_fear = any(ind.tactic == PersuasionTactic.APPEAL_TO_FEAR for ind in analysis.indicators)
        has_urgency = any(ind.tactic == PersuasionTactic.URGENCY_PRESSURE for ind in analysis.indicators)
        has_scarcity = any(ind.principle == PersuasionPrinciple.SCARCITY for ind in analysis.indicators)
        
        if has_fear and has_urgency:
            analysis.likely_intent = "malicious"
            analysis.social_engineering_risk = 0.85
        elif analysis.high_manipulation_count >= 5:
            analysis.likely_intent = "commercial"
            analysis.social_engineering_risk = 0.6
        elif len(analysis.principles_detected) >= 3:
            analysis.likely_intent = "political"
            analysis.social_engineering_risk = 0.4
        else:
            analysis.likely_intent = "informational"
            analysis.social_engineering_risk = 0.2
        
        # Red flags
        if analysis.high_manipulation_count >= 5:
            analysis.red_flags.append(f"🚨 {analysis.high_manipulation_count} high-manipulation tactics detected")
        
        if has_fear and has_urgency and has_scarcity:
            analysis.red_flags.append("🚨 Fear + Urgency + Scarcity combo = classic scam pattern")
        
        if analysis.social_engineering_risk >= 0.7:
            analysis.red_flags.append("🚨 HIGH social engineering risk")
        
        # Summary
        principles_str = ", ".join(p.value for p in analysis.principles_detected) if analysis.principles_detected else "None"
        
        analysis.assessment_summary = (
            f"{analysis.persuasion_intensity.upper()} persuasion intensity "
            f"({analysis.overall_manipulation_score:.0f}/100 manipulation score). "
            f"{analysis.total_indicators} indicators detected. "
            f"Principles: {principles_str}. "
            f"Intent: {analysis.likely_intent}. "
            f"Social engineering risk: {analysis.social_engineering_risk:.0%}."
        )
    
    def get_statistics(self) -> Dict[str, any]:
        """Get analyzer statistics"""
        return {
            "total_communications": len(self.communications),
            "analyses_performed": self.analysis_count,
            "avg_manipulation_score": sum(a.overall_manipulation_score for a in self.analyses.values()) / len(self.analyses) if self.analyses else 0,
            "high_risk_comms": sum(1 for a in self.analyses.values() if a.social_engineering_risk >= 0.7)
        }


# Test
if __name__ == "__main__":
    print("="*80)
    print("PERSUASION TECHNIQUE ANALYZER - Test Cases")
    print("="*80)
    
    analyzer = PersuasionAnalyzer()
    
    # Test 1: Legitimate informational
    info_comm = Communication(
        comm_id="comm_001",
        content="Our new research shows interesting findings about customer behavior.",
        source="Newsletter",
        medium="email"
    )
    analyzer.add_communication(info_comm)
    
    # Test 2: Aggressive marketing
    marketing_comm = Communication(
        comm_id="comm_002",
        content="""
        LIMITED TIME OFFER! Act now before it's too late!
        
        You've been SPECIALLY SELECTED for this exclusive deal.
        Join thousands of satisfied customers who trust our expert-recommended product.
        
        Only 5 left in stock - don't miss out!
        Free bonus gift if you order today!
        
        Hurry! Offer expires in 24 hours!
        """,
        source="Marketing Email",
        medium="email"
    )
    analyzer.add_communication(marketing_comm)
    
    # Test 3: Phishing/scam
    phishing_comm = Communication(
        comm_id="comm_003",
        content="""
        URGENT SECURITY ALERT!
        
        Your account has been compromised and is at risk!
        You must act immediately to protect yourself.
        
        Click here now to verify your information before your account is suspended.
        WARNING: Failure to respond within 24 hours will result in permanent account loss.
        
        Don't wait - secure your account today!
        """,
        source="Suspicious Email",
        medium="email"
    )
    analyzer.add_communication(phishing_comm)
    
    # Analyze
    print("\n" + "="*80)
    print("ANALYSIS 1: Informational Content")
    print("="*80)
    
    analysis1 = analyzer.analyze_persuasion("comm_001")
    print(f"\nIndicators Found: {analysis1.total_indicators}")
    print(f"Manipulation Score: {analysis1.overall_manipulation_score:.0f}/100")
    print(f"Persuasion Intensity: {analysis1.persuasion_intensity.upper()}")
    print(f"Likely Intent: {analysis1.likely_intent}")
    print(f"Social Engineering Risk: {analysis1.social_engineering_risk:.0%}")
    print(f"\nSummary: {analysis1.assessment_summary}")
    
    print("\n\n" + "="*80)
    print("ANALYSIS 2: Aggressive Marketing")
    print("="*80)
    
    analysis2 = analyzer.analyze_persuasion("comm_002")
    print(f"\nIndicators Found: {analysis2.total_indicators}")
    print(f"High-Manipulation Tactics: {analysis2.high_manipulation_count}")
    print(f"Manipulation Score: {analysis2.overall_manipulation_score:.0f}/100")
    print(f"Persuasion Intensity: {analysis2.persuasion_intensity.upper()}")
    
    print(f"\nPrinciples Detected:")
    for p in analysis2.principles_detected:
        print(f"  • {p.value}")
    
    print(f"\nTactics Detected:")
    for t in analysis2.tactics_detected:
        print(f"  • {t.value}")
    
    print(f"\nSample Indicators:")
    for ind in analysis2.indicators[:5]:
        print(f"  • '{ind.text_snippet}' - {ind.explanation}")
    
    print(f"\nLikely Intent: {analysis2.likely_intent}")
    print(f"Social Engineering Risk: {analysis2.social_engineering_risk:.0%}")
    
    if analysis2.red_flags:
        print(f"\nRed Flags:")
        for flag in analysis2.red_flags:
            print(f"  {flag}")
    
    print("\n\n" + "="*80)
    print("ANALYSIS 3: Phishing/Scam")
    print("="*80)
    
    analysis3 = analyzer.analyze_persuasion("comm_003")
    print(f"\nIndicators Found: {analysis3.total_indicators}")
    print(f"High-Manipulation Tactics: {analysis3.high_manipulation_count} 🚨")
    print(f"Manipulation Score: {analysis3.overall_manipulation_score:.0f}/100 🚨")
    print(f"Persuasion Intensity: {analysis3.persuasion_intensity.upper()} 🚨")
    
    print(f"\nPrinciples Detected:")
    for p in analysis3.principles_detected:
        print(f"  • {p.value}")
    
    print(f"\nTactics Detected:")
    for t in analysis3.tactics_detected:
        print(f"  ⚠️  {t.value}")
    
    print(f"\nLikely Intent: {analysis3.likely_intent} 🚨")
    print(f"Social Engineering Risk: {analysis3.social_engineering_risk:.0%} 🚨")
    
    if analysis3.red_flags:
        print(f"\n🚨 RED FLAGS:")
        for flag in analysis3.red_flags:
            print(f"  {flag}")
    
    print(f"\nSummary: {analysis3.assessment_summary}")
    
    # Statistics
    print("\n\n" + "="*80)
    print("ANALYZER STATISTICS")
    print("="*80)
    
    stats = analyzer.get_statistics()
    for key, value in stats.items():
        if isinstance(value, float):
            print(f"{key.replace('_', ' ').title()}: {value:.1f}")
        else:
            print(f"{key.replace('_', ' ').title()}: {value}")
    
    print("\n✅ Persuasion Technique Analyzer: OPERATIONAL")
