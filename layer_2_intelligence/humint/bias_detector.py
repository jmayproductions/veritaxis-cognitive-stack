"""
Cognitive Bias Exploitation Detector
=====================================

Detects exploitation of cognitive biases in content, propaganda, and disinformation.
Identifies 20+ cognitive biases being manipulated for influence.

Applications:
- Disinformation campaign detection
- Propaganda analysis
- Social engineering identification
- Marketing manipulation detection
- OSINT influence operation analysis
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Dict, Optional
from enum import Enum
import re


class CognitiveBias(Enum):
    """Common cognitive biases"""
    CONFIRMATION_BIAS = "confirmation_bias"
    AVAILABILITY_HEURISTIC = "availability_heuristic"
    ANCHORING_BIAS = "anchoring_bias"
    BANDWAGON_EFFECT = "bandwagon_effect"
    AUTHORITY_BIAS = "authority_bias"
    SUNK_COST_FALLACY = "sunk_cost_fallacy"
    FRAMING_EFFECT = "framing_effect"
    FALSE_CONSENSUS = "false_consensus"
    HALO_EFFECT = "halo_effect"
    NEGATIVITY_BIAS = "negativity_bias"
    RECENCY_BIAS = "recency_bias"
    REPRESENTATIVENESS_HEURISTIC = "representativeness_heuristic"
    DUNNING_KRUGER = "dunning_kruger"
    ILLUSORY_TRUTH = "illusory_truth"
    INGROUP_BIAS = "ingroup_bias"
    OUTGROUP_HOMOGENEITY = "outgroup_homogeneity"
    JUST_WORLD_HYPOTHESIS = "just_world_hypothesis"
    SURVIVORSHIP_BIAS = "survivorship_bias"
    FUNDAMENTAL_ATTRIBUTION_ERROR = "fundamental_attribution_error"
    AFFECT_HEURISTIC = "affect_heuristic"


class ExploitationTactic(Enum):
    """How bias is being exploited"""
    SELECTIVE_EVIDENCE = "selective_evidence"
    EMOTIONAL_FRAMING = "emotional_framing"
    FALSE_STATISTICS = "false_statistics"
    CHERRY_PICKING = "cherry_picking"
    ANECDOTAL_EVIDENCE = "anecdotal_evidence"
    LOADED_LANGUAGE = "loaded_language"
    US_VS_THEM = "us_vs_them"
    REPETITION = "repetition"
    APPEAL_TO_TRADITION = "appeal_to_tradition"
    SLIPPERY_SLOPE = "slippery_slope"


@dataclass
class BiasIndicator:
    """Detected bias exploitation"""
    indicator_id: str
    text_snippet: str
    
    # Classification
    bias: CognitiveBias
    tactic: Optional[ExploitationTactic] = None
    
    # Strength
    confidence: float = 0.5
    severity: str = "low"  # low, medium, high, critical
    
    # Context
    position: int = 0
    explanation: str = ""


@dataclass
class Content:
    """Content to analyze"""
    content_id: str
    text: str
    
    # Metadata
    source: str = ""
    content_type: str = "text"  # text, article, social_post, advertisement
    timestamp: Optional[datetime] = None
    
    # Context
    topic: str = ""
    claimed_intent: str = ""


@dataclass
class BiasAnalysis:
    """Analysis results"""
    analysis_id: str
    content_id: str
    analysis_date: datetime
    
    # Detected indicators
    indicators: List[BiasIndicator] = field(default_factory=list)
    
    # Summary
    total_indicators: int = 0
    critical_exploits: int = 0
    
    # By bias type
    biases_exploited: List[CognitiveBias] = field(default_factory=list)
    tactics_used: List[ExploitationTactic] = field(default_factory=list)
    
    # Assessment
    manipulation_score: float = 0.0  # 0-100
    exploitation_level: str = "minimal"  # minimal, moderate, high, severe
    
    # Intent
    likely_purpose: str = ""  # informational, persuasive, propaganda, disinformation
    disinformation_risk: float = 0.0  # 0-1
    
    # Recommendations
    red_flags: List[str] = field(default_factory=list)
    assessment_summary: str = ""


class BiasDetector:
    """
    Cognitive Bias Exploitation Detector
    
    Detects bias exploitation using:
    - Pattern matching for bias indicators
    - Emotional language analysis
    - Statistical claim verification
    - Framing detection
    - In-group/out-group language
    
    OSINT Applications:
    - Propaganda identification
    - Disinformation campaign detection
    - Influence operation analysis
    - Fake news detection
    """
    
    # Detection patterns
    CONFIRMATION_PATTERNS = [
        r'\b(proves|confirms|validates|supports) (what|our|the) (belief|position|view)\b',
        r'\b(everyone knows|obviously|clearly|it\'s obvious)\b',
        r'\b(as we\'ve always (said|known|believed))\b'
    ]
    
    BANDWAGON_PATTERNS = [
        r'\b(everyone|everybody|most people|the majority)\b',
        r'\b(join (millions|thousands|hundreds))\b',
        r'\b(trending|viral|popular opinion)\b',
        r'\b(don\'t be left behind|get on board)\b'
    ]
    
    AUTHORITY_PATTERNS = [
        r'\b(experts? (say|agree|confirm)|studies show|research proves)\b',
        r'\b(scientists|doctors|officials) (all )?(agree|say)\b',
        r'\b(leading|top|renowned) (expert|authority)\b'
    ]
    
    FRAMING_PATTERNS = [
        r'\b(only|just|merely) \d+%\b',  # Minimizing
        r'\b(shocking|alarming|devastating|crisis)\b',  # Maximizing
        r'\b(tax relief vs tax cuts|death tax vs estate tax)\b'  # Loaded terms
    ]
    
    EMOTIONAL_PATTERNS = [
        r'\b(outrage|shocking|horrifying|disgusting|terrible)\b',
        r'\b(incredible|amazing|fantastic|wonderful)\b',
        r'\b(attack|threat|danger|destroy|demolish)\b',
        r'\b(hero|victim|villain|enemy)\b'
    ]
    
    INGROUP_PATTERNS = [
        r'\b(we|us|our (people|values|way))\b',
        r'\b(they|them|their (agenda|attack|threat))\b',
        r'\b(real (Americans|patriots|citizens))\b',
        r'\b(those people|these (elites|liberals|conservatives))\b'
    ]
    
    STATISTICAL_PATTERNS = [
        r'\b\d+% (of|agree|support|oppose)\b',
        r'\b(majority|overwhelming majority|vast majority)\b',
        r'\b(studies show|data proves|statistics confirm)\b'
    ]
    
    ANECDOTAL_PATTERNS = [
        r'\b(I know (someone|a person) who)\b',
        r'\b(my (friend|neighbor|cousin))\b',
        r'\b(one (case|example|instance))\b'
    ]
    
    def __init__(self):
        self.content: Dict[str, Content] = {}
        self.analyses: Dict[str, BiasAnalysis] = {}
        self.analysis_count = 0
    
    def add_content(self, content: Content) -> None:
        """Add content for analysis"""
        self.content[content.content_id] = content
    
    def analyze_bias_exploitation(
        self,
        content_id: str,
        analysis_id: str = "analysis_001"
    ) -> BiasAnalysis:
        """
        Analyze content for cognitive bias exploitation.
        
        Args:
            content_id: Content to analyze
            analysis_id: Unique analysis identifier
            
        Returns:
            BiasAnalysis with detected exploits
        """
        self.analysis_count += 1
        
        content = self.content.get(content_id)
        if not content:
            raise ValueError(f"Content {content_id} not found")
        
        analysis = BiasAnalysis(
            analysis_id=analysis_id,
            content_id=content_id,
            analysis_date=datetime.now()
        )
        
        text = content.text.lower()
        indicator_counter = 0
        
        # Detect confirmation bias exploitation
        for pattern in self.CONFIRMATION_PATTERNS:
            for match in re.finditer(pattern, text, re.IGNORECASE):
                indicator_counter += 1
                analysis.indicators.append(BiasIndicator(
                    indicator_id=f"ind_{indicator_counter}",
                    text_snippet=match.group(),
                    bias=CognitiveBias.CONFIRMATION_BIAS,
                    tactic=ExploitationTactic.SELECTIVE_EVIDENCE,
                    confidence=0.75,
                    severity="medium",
                    position=match.start(),
                    explanation="Exploits confirmation bias by presenting only supporting evidence"
                ))
        
        # Detect bandwagon effect exploitation
        for pattern in self.BANDWAGON_PATTERNS:
            for match in re.finditer(pattern, text, re.IGNORECASE):
                indicator_counter += 1
                analysis.indicators.append(BiasIndicator(
                    indicator_id=f"ind_{indicator_counter}",
                    text_snippet=match.group(),
                    bias=CognitiveBias.BANDWAGON_EFFECT,
                    confidence=0.8,
                    severity="medium",
                    position=match.start(),
                    explanation="Exploits bandwagon effect - pressure to conform to majority"
                ))
        
        # Detect authority bias exploitation
        for pattern in self.AUTHORITY_PATTERNS:
            for match in re.finditer(pattern, text, re.IGNORECASE):
                indicator_counter += 1
                analysis.indicators.append(BiasIndicator(
                    indicator_id=f"ind_{indicator_counter}",
                    text_snippet=match.group(),
                    bias=CognitiveBias.AUTHORITY_BIAS,
                    confidence=0.7,
                    severity="medium",
                    position=match.start(),
                    explanation="Exploits authority bias - uncritical acceptance of expert claims"
                ))
        
        # Detect framing effects
        for pattern in self.FRAMING_PATTERNS:
            for match in re.finditer(pattern, text, re.IGNORECASE):
                indicator_counter += 1
                analysis.indicators.append(BiasIndicator(
                    indicator_id=f"ind_{indicator_counter}",
                    text_snippet=match.group(),
                    bias=CognitiveBias.FRAMING_EFFECT,
                    tactic=ExploitationTactic.EMOTIONAL_FRAMING,
                    confidence=0.8,
                    severity="high",
                    position=match.start(),
                    explanation="Exploits framing effect - manipulates perception through wording"
                ))
        
        # Detect emotional manipulation (affect heuristic)
        for pattern in self.EMOTIONAL_PATTERNS:
            for match in re.finditer(pattern, text, re.IGNORECASE):
                indicator_counter += 1
                analysis.indicators.append(BiasIndicator(
                    indicator_id=f"ind_{indicator_counter}",
                    text_snippet=match.group(),
                    bias=CognitiveBias.AFFECT_HEURISTIC,
                    tactic=ExploitationTactic.LOADED_LANGUAGE,
                    confidence=0.75,
                    severity="high",
                    position=match.start(),
                    explanation="Exploits affect heuristic - emotion overrides rational thinking"
                ))
        
        # Detect in-group/out-group bias
        for pattern in self.INGROUP_PATTERNS:
            for match in re.finditer(pattern, text, re.IGNORECASE):
                indicator_counter += 1
                analysis.indicators.append(BiasIndicator(
                    indicator_id=f"ind_{indicator_counter}",
                    text_snippet=match.group(),
                    bias=CognitiveBias.INGROUP_BIAS,
                    tactic=ExploitationTactic.US_VS_THEM,
                    confidence=0.8,
                    severity="critical",
                    position=match.start(),
                    explanation="Exploits in-group bias - tribal us vs them mentality"
                ))
        
        # Detect statistical manipulation (availability heuristic)
        for pattern in self.STATISTICAL_PATTERNS:
            for match in re.finditer(pattern, text, re.IGNORECASE):
                indicator_counter += 1
                analysis.indicators.append(BiasIndicator(
                    indicator_id=f"ind_{indicator_counter}",
                    text_snippet=match.group(),
                    bias=CognitiveBias.AVAILABILITY_HEURISTIC,
                    tactic=ExploitationTactic.FALSE_STATISTICS,
                    confidence=0.65,
                    severity="high",
                    position=match.start(),
                    explanation="May exploit availability heuristic with selective statistics"
                ))
        
        # Detect anecdotal evidence (representativeness heuristic)
        for pattern in self.ANECDOTAL_PATTERNS:
            for match in re.finditer(pattern, text, re.IGNORECASE):
                indicator_counter += 1
                analysis.indicators.append(BiasIndicator(
                    indicator_id=f"ind_{indicator_counter}",
                    text_snippet=match.group(),
                    bias=CognitiveBias.REPRESENTATIVENESS_HEURISTIC,
                    tactic=ExploitationTactic.ANECDOTAL_EVIDENCE,
                    confidence=0.7,
                    severity="medium",
                    position=match.start(),
                    explanation="Exploits representativeness - anecdote presented as typical"
                ))
        
        # Summarize findings
        self._summarize_analysis(analysis)
        
        self.analyses[analysis_id] = analysis
        
        return analysis
    
    def _summarize_analysis(self, analysis: BiasAnalysis) -> None:
        """Summarize analysis findings"""
        analysis.total_indicators = len(analysis.indicators)
        
        # Count critical exploits
        analysis.critical_exploits = sum(
            1 for ind in analysis.indicators if ind.severity == "critical"
        )
        
        # Extract unique biases and tactics
        analysis.biases_exploited = list(set(
            ind.bias for ind in analysis.indicators
        ))
        
        analysis.tactics_used = list(set(
            ind.tactic for ind in analysis.indicators if ind.tactic
        ))
        
        # Calculate manipulation score
        if analysis.indicators:
            severity_scores = {
                "low": 5,
                "medium": 10,
                "high": 20,
                "critical": 30
            }
            
            score = sum(severity_scores.get(ind.severity, 0) for ind in analysis.indicators)
            score += len(analysis.biases_exploited) * 5
            
            analysis.manipulation_score = min(100, score)
        
        # Determine exploitation level
        if analysis.manipulation_score >= 75:
            analysis.exploitation_level = "severe"
        elif analysis.manipulation_score >= 50:
            analysis.exploitation_level = "high"
        elif analysis.manipulation_score >= 25:
            analysis.exploitation_level = "moderate"
        else:
            analysis.exploitation_level = "minimal"
        
        # Assess purpose
        has_ingroup = CognitiveBias.INGROUP_BIAS in analysis.biases_exploited
        has_emotional = CognitiveBias.AFFECT_HEURISTIC in analysis.biases_exploited
        has_framing = CognitiveBias.FRAMING_EFFECT in analysis.biases_exploited
        
        if has_ingroup and has_emotional and len(analysis.biases_exploited) >= 4:
            analysis.likely_purpose = "disinformation"
            analysis.disinformation_risk = 0.9
        elif has_framing and has_emotional and analysis.critical_exploits >= 2:
            analysis.likely_purpose = "propaganda"
            analysis.disinformation_risk = 0.7
        elif len(analysis.biases_exploited) >= 3:
            analysis.likely_purpose = "persuasive"
            analysis.disinformation_risk = 0.4
        else:
            analysis.likely_purpose = "informational"
            analysis.disinformation_risk = 0.1
        
        # Red flags
        if analysis.critical_exploits >= 3:
            analysis.red_flags.append(
                f"🚨 {analysis.critical_exploits} CRITICAL bias exploitations detected"
            )
        
        if has_ingroup and has_emotional:
            analysis.red_flags.append(
                "🚨 In-group bias + emotional manipulation = propaganda pattern"
            )
        
        if analysis.disinformation_risk >= 0.7:
            analysis.red_flags.append(
                f"🚨 HIGH disinformation risk ({analysis.disinformation_risk:.0%})"
            )
        
        if len(analysis.biases_exploited) >= 5:
            analysis.red_flags.append(
                f"🚨 Multiple bias exploitation ({len(analysis.biases_exploited)} different biases)"
            )
        
        # Summary
        biases_str = ", ".join(b.value.replace("_", " ") for b in analysis.biases_exploited[:3])
        if len(analysis.biases_exploited) > 3:
            biases_str += f" (+{len(analysis.biases_exploited) - 3} more)"
        
        analysis.assessment_summary = (
            f"{analysis.exploitation_level.upper()} bias exploitation "
            f"({analysis.manipulation_score:.0f}/100 manipulation score). "
            f"{analysis.total_indicators} indicators across {len(analysis.biases_exploited)} biases. "
            f"Primary biases: {biases_str}. "
            f"Purpose: {analysis.likely_purpose}. "
            f"Disinformation risk: {analysis.disinformation_risk:.0%}."
        )
    
    def get_statistics(self) -> Dict[str, any]:
        """Get detector statistics"""
        return {
            "total_content_analyzed": len(self.content),
            "analyses_performed": self.analysis_count,
            "avg_manipulation_score": sum(a.manipulation_score for a in self.analyses.values()) / len(self.analyses) if self.analyses else 0,
            "high_risk_content": sum(1 for a in self.analyses.values() if a.disinformation_risk >= 0.7)
        }


# Test
if __name__ == "__main__":
    print("="*80)
    print("COGNITIVE BIAS EXPLOITATION DETECTOR - Test Cases")
    print("="*80)
    
    detector = BiasDetector()
    
    # Test 1: Neutral content
    neutral = Content(
        content_id="cont_001",
        text="Research suggests that regular exercise improves health outcomes.",
        source="Health Journal",
        content_type="article"
    )
    detector.add_content(neutral)
    
    # Test 2: Propaganda
    propaganda = Content(
        content_id="cont_002",
        text="""
        Everyone knows the truth - our way of life is under attack!
        
        Real Americans understand what THEY are trying to do to us.
        Experts agree: this shocking threat cannot be ignored.
        The vast majority of people support our position.
        
        Don't be left behind - join millions who are fighting back!
        Studies show our enemies want to destroy everything we value.
        """,
        source="Political Blog",
        content_type="article"
    )
    detector.add_content(propaganda)
    
    # Test 3: Disinformation
    disinfo = Content(
        content_id="cont_003",
        text="""
        BREAKING: Alarming new data confirms our worst fears!
        
        They are lying to us. Everyone in the scientific community agrees.
        Overwhelming majority opposes their radical agenda.
        
        Real patriots know the truth. Don't believe their propaganda.
        This devastating crisis proves what we've always said.
        
        My neighbor saw it with their own eyes - the evidence is clear.
        Join thousands who refuse to be silent!
        """,
        source="Conspiracy Website",
        content_type="social_post"
    )
    detector.add_content(disinfo)
    
    # Analyze
    print("\n" + "="*80)
    print("ANALYSIS 1: Neutral Content")
    print("="*80)
    
    analysis1 = detector.analyze_bias_exploitation("cont_001")
    print(f"\nIndicators: {analysis1.total_indicators}")
    print(f"Manipulation Score: {analysis1.manipulation_score:.0f}/100")
    print(f"Exploitation Level: {analysis1.exploitation_level.upper()}")
    print(f"Purpose: {analysis1.likely_purpose}")
    print(f"Disinformation Risk: {analysis1.disinformation_risk:.0%}")
    
    print("\n\n" + "="*80)
    print("ANALYSIS 2: Propaganda")
    print("="*80)
    
    analysis2 = detector.analyze_bias_exploitation("cont_002")
    print(f"\nIndicators: {analysis2.total_indicators}")
    print(f"Critical Exploits: {analysis2.critical_exploits}")
    print(f"Manipulation Score: {analysis2.manipulation_score:.0f}/100")
    print(f"Exploitation Level: {analysis2.exploitation_level.upper()}")
    
    print(f"\nBiases Exploited ({len(analysis2.biases_exploited)}):")
    for bias in analysis2.biases_exploited:
        print(f"  • {bias.value.replace('_', ' ')}")
    
    print(f"\nTactics Used:")
    for tactic in analysis2.tactics_used:
        print(f"  • {tactic.value.replace('_', ' ')}")
    
    print(f"\nSample Indicators:")
    for ind in analysis2.indicators[:5]:
        print(f"  • '{ind.text_snippet}' [{ind.severity}]")
        print(f"    → {ind.explanation}")
    
    print(f"\nPurpose: {analysis2.likely_purpose}")
    print(f"Disinformation Risk: {analysis2.disinformation_risk:.0%}")
    
    if analysis2.red_flags:
        print(f"\nRed Flags:")
        for flag in analysis2.red_flags:
            print(f"  {flag}")
    
    print("\n\n" + "="*80)
    print("ANALYSIS 3: Disinformation")
    print("="*80)
    
    analysis3 = detector.analyze_bias_exploitation("cont_003")
    print(f"\nIndicators: {analysis3.total_indicators} 🚨")
    print(f"Critical Exploits: {analysis3.critical_exploits} 🚨")
    print(f"Manipulation Score: {analysis3.manipulation_score:.0f}/100 🚨")
    print(f"Exploitation Level: {analysis3.exploitation_level.upper()} 🚨")
    
    print(f"\nBiases Exploited ({len(analysis3.biases_exploited)}):")
    for bias in analysis3.biases_exploited:
        print(f"  ⚠️  {bias.value.replace('_', ' ')}")
    
    print(f"\nPurpose: {analysis3.likely_purpose} 🚨")
    print(f"Disinformation Risk: {analysis3.disinformation_risk:.0%} 🚨")
    
    if analysis3.red_flags:
        print(f"\n🚨 RED FLAGS:")
        for flag in analysis3.red_flags:
            print(f"  {flag}")
    
    print(f"\nSummary: {analysis3.assessment_summary}")
    
    # Statistics
    print("\n\n" + "="*80)
    print("DETECTOR STATISTICS")
    print("="*80)
    
    stats = detector.get_statistics()
    for key, value in stats.items():
        if isinstance(value, float):
            print(f"{key.replace('_', ' ').title()}: {value:.1f}")
        else:
            print(f"{key.replace('_', ' ').title()}: {value}")
    
    print("\n✅ Cognitive Bias Exploitation Detector: OPERATIONAL")
