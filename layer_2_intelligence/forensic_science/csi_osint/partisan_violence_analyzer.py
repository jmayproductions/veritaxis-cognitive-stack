"""
Partisan Violence Analyzer
===========================

Detects, tracks, and measures partisan violence patterns, radicalization mechanisms,
political dehumanization, and violent rhetoric in American political discourse.

Based on research by Nathan P. Kalmoe (2020) "Radical American Partisanship: Mapping
Violent Hostility, Its Causes, and the Consequences for Democracy."

Core Capabilities:
- Partisan violence pattern detection (4 types)
- Radicalization mechanism tracking (4 mechanisms)
- Political dehumanization measurement (3 scales)
- Violent rhetoric analysis (4 types)
- Violence risk scoring system
- Intervention strategy recommendations

Key Findings from Research:
- 15-20% of strong partisans endorse violence against opposing party
- 8-12% unconditionally support partisan violence
- 20-25% express dehumanization of political opponents
- Elite violent rhetoric increases mass violence endorsement by 10-15%
- Trait-based partisans 2x more likely to endorse violence

Author: Veritaxis OSINT Development
Date: November 5, 2025
Version: 1.0
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional, Tuple, Set
from enum import Enum
from datetime import datetime


# ============================================================================
# ENUMERATIONS
# ============================================================================

class ViolencePatternType(Enum):
    """Types of partisan violence patterns."""
    VERBAL_AGGRESSION = "verbal_aggression"
    DEHUMANIZATION = "dehumanization"
    VIOLENCE_ENDORSEMENT = "violence_endorsement"
    MILITIA_FORMATION = "militia_formation"


class RadicalizationMechanism(Enum):
    """Mechanisms driving partisan radicalization."""
    TRAIT_PARTISANSHIP = "trait_partisanship"
    AFFECTIVE_POLARIZATION = "affective_polarization"
    MORAL_CONVICTION = "moral_conviction"
    ELITE_INCITEMENT = "elite_incitement"


class DehumanizationLevel(Enum):
    """Levels of political dehumanization."""
    NONE = "none"
    TRAIT_DENIAL = "trait_denial"  # Denies rationality/morality
    ANIMALISTIC = "animalistic"  # Compares to animals
    MECHANISTIC = "mechanistic"  # Denies emotions/warmth
    EXPLICIT = "explicit"  # Explicit "not human" statements


class ViolentRhetoricType(Enum):
    """Types of violent political rhetoric."""
    WAR_METAPHORS = "war_metaphors"
    ELIMINATIONIST = "eliminationist"
    EXISTENTIAL_THREAT = "existential_threat"
    DEHUMANIZING_LANGUAGE = "dehumanizing_language"


class PartisanIdentity(Enum):
    """Partisan identity types."""
    STRONG_DEMOCRAT = "strong_democrat"
    WEAK_DEMOCRAT = "weak_democrat"
    INDEPENDENT = "independent"
    WEAK_REPUBLICAN = "weak_republican"
    STRONG_REPUBLICAN = "strong_republican"


class ViolenceRiskLevel(Enum):
    """Violence risk assessment levels."""
    MINIMAL = "minimal"
    LOW = "low"
    MODERATE = "moderate"
    HIGH = "high"
    CRITICAL = "critical"


class InterventionType(Enum):
    """Types of de-radicalization interventions."""
    CONTACT_THEORY = "contact_theory"
    CROSS_CUTTING_IDENTITY = "cross_cutting_identity"
    ELITE_NORM_ENFORCEMENT = "elite_norm_enforcement"
    COUNTER_NARRATIVE = "counter_narrative"
    EMPATHY_BUILDING = "empathy_building"
    PROCEDURAL_FAIRNESS = "procedural_fairness"


# ============================================================================
# DATA STRUCTURES
# ============================================================================

@dataclass
class ViolencePattern:
    """Detected partisan violence pattern."""
    pattern_type: ViolencePatternType
    description: str
    evidence: List[str]
    triggers: List[str]
    escalation_stage: str  # "early", "intermediate", "advanced", "critical"
    prevalence_estimate: float  # 0.0-1.0
    historical_precedents: List[str]
    confidence: float  # 0.0-1.0


@dataclass
class RadicalizationProfile:
    """Profile of radicalization mechanisms present."""
    mechanisms: Dict[RadicalizationMechanism, float]  # mechanism -> strength (0.0-1.0)
    trait_partisanship_score: float  # 0.0-1.0
    affective_polarization_score: float  # 0.0-1.0
    moral_conviction_score: float  # 0.0-1.0
    elite_incitement_exposure: float  # 0.0-1.0
    overall_radicalization: float  # 0.0-1.0
    violence_correlation: float  # Expected violence endorsement probability


@dataclass
class DehumanizationMeasurement:
    """Measurement of political dehumanization."""
    target_group: str
    dehumanization_level: DehumanizationLevel
    language_patterns: List[str]
    trait_denials: List[str]  # "rationality", "morality", "humanity"
    animalistic_comparisons: List[str]
    mechanistic_comparisons: List[str]
    violence_linkage_strength: float  # 0.0-1.0
    score: float  # 0.0-1.0


@dataclass
class ViolentRhetoricAnalysis:
    """Analysis of violent political rhetoric."""
    rhetoric_type: ViolentRhetoricType
    examples: List[str]
    speaker: str
    audience: str
    context: str
    normalization_indicators: List[str]
    behavioral_impact_estimate: float  # Expected increase in violence endorsement
    democratic_harm_score: float  # 0.0-1.0
    mitigation_strategies: List[str]


@dataclass
class ViolenceRiskAssessment:
    """Comprehensive violence risk assessment."""
    subject: str  # Individual, group, or movement
    risk_level: ViolenceRiskLevel
    risk_score: float  # 0.0-1.0
    
    # Risk factors
    violence_patterns: List[ViolencePattern]
    radicalization_profile: RadicalizationProfile
    dehumanization_measurements: List[DehumanizationMeasurement]
    violent_rhetoric_exposure: List[ViolentRhetoricAnalysis]
    
    # Contributing factors
    partisan_identity_strength: float  # 0.0-1.0
    out_group_hostility: float  # 0.0-1.0
    violence_endorsement_probability: float  # 0.0-1.0
    
    # Recommendations
    intervention_priority: str  # "low", "medium", "high", "urgent"
    recommended_interventions: List[InterventionType]
    monitoring_recommendations: List[str]


@dataclass
class InterventionStrategy:
    """De-radicalization intervention strategy."""
    intervention_type: InterventionType
    description: str
    target_mechanisms: List[RadicalizationMechanism]
    implementation_steps: List[str]
    expected_effectiveness: float  # 0.0-1.0
    evidence_base: str
    contraindications: List[str]


# ============================================================================
# PATTERN DATABASES
# ============================================================================

# Verbal Aggression Patterns
VERBAL_AGGRESSION_PATTERNS = {
    "war_metaphors": [
        "political war", "battle for America", "fight like hell",
        "take back our country", "destroy the opposition", "crush them",
        "total war", "war on [group]", "battlefield", "combat",
        "take no prisoners", "annihilate", "obliterate"
    ],
    "violent_imagery": [
        "blood in the streets", "heads will roll", "take up arms",
        "lock and load", "second amendment solution", "trial by combat",
        "day of the rope", "storm the [location]", "burn it down"
    ],
    "aggressive_demands": [
        "force them to", "make them pay", "no mercy",
        "show no quarter", "take them down", "eliminate them",
        "purge them", "cleanse", "eradicate"
    ]
}

# Dehumanization Language Database
DEHUMANIZATION_PATTERNS = {
    "animalistic": {
        "insects": ["vermin", "cockroaches", "parasites", "infestation", "plague"],
        "predators": ["wolves", "snakes", "rats", "vipers"],
        "livestock": ["sheep", "cattle", "herd", "animals"],
        "general": ["beasts", "monsters", "creatures", "savages"]
    },
    "mechanistic": {
        "objects": ["tools", "pawns", "puppets", "robots", "automatons"],
        "disease": ["cancer", "virus", "infection", "disease", "contagion"],
        "waste": ["garbage", "trash", "filth", "scum", "dregs"]
    },
    "trait_denial": {
        "rationality": ["brainwashed", "stupid", "mindless", "sheep", "zombies"],
        "morality": ["evil", "wicked", "demonic", "soulless", "corrupt"],
        "humanity": ["not human", "subhuman", "inhuman", "monsters"]
    }
}

# Violence Endorsement Indicators
VIOLENCE_ENDORSEMENT_INDICATORS = {
    "conditional": [
        "if they don't stop", "unless they change", "if they steal the election",
        "when peaceful change becomes impossible", "if they take our guns",
        "if they keep pushing", "when they cross the line"
    ],
    "hypothetical": [
        "what if we", "imagine if", "someone should", "wouldn't it be",
        "maybe it's time", "perhaps we need to", "could we"
    ],
    "explicit": [
        "we should use violence", "time for violence", "violence is justified",
        "violence is necessary", "no other option but violence",
        "violence is the answer", "ready to fight"
    ],
    "stochastic": [
        "someone needs to do something", "will no one rid us of",
        "these people are dangerous", "they're coming for you",
        "it's us or them", "survival requires action"
    ]
}

# Militia/Extremist Group Indicators
MILITIA_INDICATORS = {
    "formation": [
        "forming militia", "armed citizens group", "patriot group",
        "defenders of", "citizen soldiers", "prepare for war",
        "training exercises", "tactical training"
    ],
    "recruitment": [
        "join us", "sign up", "enlist", "call to arms",
        "patriots wanted", "defend America", "stand with us",
        "take a stand", "be ready"
    ],
    "coordination": [
        "meetup", "rendezvous", "rally point", "assembly",
        "operation", "mission", "deployment", "mobilization"
    ],
    "armament": [
        "stock up on ammo", "arm yourself", "get your guns ready",
        "prepare weapons", "arsenal", "armed and ready",
        "locked and loaded"
    ]
}

# Trait-Based Partisanship Indicators
TRAIT_PARTISANSHIP_INDICATORS = {
    "essentialism": [
        "born a [partisan]", "always been", "in my blood",
        "part of who I am", "it's genetic", "natural [partisan]",
        "can't change", "innate", "essential part of me"
    ],
    "immutability": [
        "could never be", "impossible to become", "never change",
        "fixed", "permanent", "unchangeable", "forever"
    ],
    "identity_centrality": [
        "defines me", "core of my identity", "everything I am",
        "my whole life", "most important thing", "who I am at my core"
    ]
}

# Elite Incitement Patterns
ELITE_INCITEMENT_PATTERNS = {
    "permission_giving": [
        "I'll pay your legal fees", "I'll protect you", "you're justified",
        "you have every right", "do what you need to do", "I've got your back",
        "don't worry about consequences"
    ],
    "normalization": [
        "many people are saying", "lots of folks agree", "everyone knows",
        "it's normal to", "perfectly reasonable", "nothing wrong with"
    ],
    "demonization": [
        "enemy of the people", "traitors", "evil", "destroying our country",
        "greatest threat", "dangerous", "must be stopped", "existential threat"
    ],
    "mobilization": [
        "take action", "do something", "fight back", "stand up",
        "don't let them", "stop them", "it's up to you"
    ]
}


# ============================================================================
# PARTISAN VIOLENCE ANALYZER
# ============================================================================

class PartisanViolenceAnalyzer:
    """
    Core analyzer for partisan violence patterns, radicalization, dehumanization,
    and violent rhetoric in American political discourse.
    """
    
    def __init__(self):
        """Initialize the analyzer with pattern databases."""
        self.violence_patterns = VERBAL_AGGRESSION_PATTERNS
        self.dehumanization_db = DEHUMANIZATION_PATTERNS
        self.violence_endorsement_db = VIOLENCE_ENDORSEMENT_INDICATORS
        self.militia_db = MILITIA_INDICATORS
        self.trait_partisanship_db = TRAIT_PARTISANSHIP_INDICATORS
        self.elite_incitement_db = ELITE_INCITEMENT_PATTERNS
    
    def detect_violence_patterns(
        self,
        text: str,
        context: Optional[str] = None
    ) -> List[ViolencePattern]:
        """
        Detect partisan violence patterns in text.
        
        Args:
            text: Text to analyze
            context: Optional context (speaker, setting, etc.)
            
        Returns:
            List of detected violence patterns
        """
        patterns = []
        text_lower = text.lower()
        
        # Check verbal aggression
        verbal_agg_evidence = []
        for category, terms in self.violence_patterns.items():
            for term in terms:
                if term.lower() in text_lower:
                    verbal_agg_evidence.append(f"{category}: '{term}'")
        
        if verbal_agg_evidence:
            patterns.append(ViolencePattern(
                pattern_type=ViolencePatternType.VERBAL_AGGRESSION,
                description="Violent metaphors and aggressive language against political opponents",
                evidence=verbal_agg_evidence[:5],  # Top 5
                triggers=self._identify_triggers(text_lower),
                escalation_stage=self._assess_escalation_stage(len(verbal_agg_evidence)),
                prevalence_estimate=0.18,  # 15-20% from research
                historical_precedents=["1850s Bleeding Kansas", "2017 Congressional shooting", "2021 Capitol insurrection"],
                confidence=min(len(verbal_agg_evidence) / 10.0, 0.95)
            ))
        
        # Check dehumanization
        dehumanization_evidence = []
        for category, subcategories in self.dehumanization_db.items():
            if isinstance(subcategories, dict):
                for subcat, terms in subcategories.items():
                    for term in terms:
                        if term.lower() in text_lower:
                            dehumanization_evidence.append(f"{category}/{subcat}: '{term}'")
        
        if dehumanization_evidence:
            patterns.append(ViolencePattern(
                pattern_type=ViolencePatternType.DEHUMANIZATION,
                description="Denial of humanity, rationality, or morality to political opponents",
                evidence=dehumanization_evidence[:5],
                triggers=["intense partisan identity", "moral conviction", "group threat perception"],
                escalation_stage=self._assess_dehumanization_stage(dehumanization_evidence),
                prevalence_estimate=0.22,  # 20-25% from research
                historical_precedents=["Civil War dehumanization", "McCarthy era", "Trump era 'enemy of the people'"],
                confidence=min(len(dehumanization_evidence) / 8.0, 0.95)
            ))
        
        # Check violence endorsement
        endorsement_evidence = []
        for category, terms in self.violence_endorsement_db.items():
            for term in terms:
                if term.lower() in text_lower:
                    endorsement_evidence.append(f"{category}: '{term}'")
        
        if endorsement_evidence:
            patterns.append(ViolencePattern(
                pattern_type=ViolencePatternType.VIOLENCE_ENDORSEMENT,
                description="Explicit or implicit support for political violence",
                evidence=endorsement_evidence[:5],
                triggers=["electoral fraud beliefs", "perceived democratic breakdown", "demographic threat"],
                escalation_stage=self._assess_endorsement_stage(endorsement_evidence),
                prevalence_estimate=0.10,  # 8-12% from research
                historical_precedents=["1960s Weather Underground", "1990s militia movement", "2020-2021 election violence"],
                confidence=min(len(endorsement_evidence) / 6.0, 0.95)
            ))
        
        # Check militia formation
        militia_evidence = []
        for category, terms in self.militia_db.items():
            for term in terms:
                if term.lower() in text_lower:
                    militia_evidence.append(f"{category}: '{term}'")
        
        if militia_evidence:
            patterns.append(ViolencePattern(
                pattern_type=ViolencePatternType.MILITIA_FORMATION,
                description="Indicators of armed partisan group formation or coordination",
                evidence=militia_evidence[:5],
                triggers=["gun rights mobilization", "anti-government ideology", "apocalyptic worldview"],
                escalation_stage=self._assess_militia_stage(militia_evidence),
                prevalence_estimate=0.04,  # 3-5% from research
                historical_precedents=["1990s Oklahoma City", "2010s Oath Keepers", "2020 Michigan plot"],
                confidence=min(len(militia_evidence) / 5.0, 0.95)
            ))
        
        return patterns
    
    def track_radicalization(
        self,
        text: str,
        partisan_identity: PartisanIdentity,
        speaker_history: Optional[List[str]] = None
    ) -> RadicalizationProfile:
        """
        Track radicalization mechanisms in individual or group.
        
        Args:
            text: Text to analyze
            partisan_identity: Subject's partisan identity
            speaker_history: Optional historical statements for trend analysis
            
        Returns:
            RadicalizationProfile with mechanism strengths
        """
        text_lower = text.lower()
        
        # Measure trait-based partisanship
        trait_score = 0.0
        trait_matches = 0
        for category, terms in self.trait_partisanship_db.items():
            for term in terms:
                if term.lower() in text_lower:
                    trait_matches += 1
        trait_score = min(trait_matches / 5.0, 1.0)
        
        # Measure affective polarization (inferred from language)
        affective_indicators = [
            "hate", "despise", "loathe", "disgusted", "evil", "terrible",
            "worst", "dangerous", "threat", "enemy", "destroy"
        ]
        affective_matches = sum(1 for ind in affective_indicators if ind in text_lower)
        affective_score = min(affective_matches / 6.0, 1.0)
        
        # Measure moral conviction
        moral_indicators = [
            "moral", "immoral", "right and wrong", "good and evil",
            "sacred", "values", "principles", "absolute", "non-negotiable",
            "betrayal", "compromise is", "sell out"
        ]
        moral_matches = sum(1 for ind in moral_indicators if ind in text_lower)
        moral_score = min(moral_matches / 5.0, 1.0)
        
        # Measure elite incitement exposure (if speaker is elite)
        elite_score = 0.0
        elite_matches = 0
        for category, terms in self.elite_incitement_db.items():
            for term in terms:
                if term.lower() in text_lower:
                    elite_matches += 1
        elite_score = min(elite_matches / 4.0, 1.0)
        
        # Calculate overall radicalization
        mechanisms = {
            RadicalizationMechanism.TRAIT_PARTISANSHIP: trait_score,
            RadicalizationMechanism.AFFECTIVE_POLARIZATION: affective_score,
            RadicalizationMechanism.MORAL_CONVICTION: moral_score,
            RadicalizationMechanism.ELITE_INCITEMENT: elite_score
        }
        
        overall = sum(mechanisms.values()) / len(mechanisms)
        
        # Calculate violence correlation (from research)
        # Trait partisans 2x more likely, affective polarization r=.35
        base_violence_prob = 0.15  # 15% baseline
        violence_correlation = base_violence_prob * (
            1.0 + (trait_score * 1.0) +  # 2x multiplier
            (affective_score * 0.35) +  # r=.35
            (moral_score * 0.25) +  # estimated
            (elite_score * 0.15)  # 10-15% increase from research
        )
        violence_correlation = min(violence_correlation, 0.95)
        
        return RadicalizationProfile(
            mechanisms=mechanisms,
            trait_partisanship_score=trait_score,
            affective_polarization_score=affective_score,
            moral_conviction_score=moral_score,
            elite_incitement_exposure=elite_score,
            overall_radicalization=overall,
            violence_correlation=violence_correlation
        )
    
    def measure_dehumanization(
        self,
        text: str,
        target_group: str
    ) -> DehumanizationMeasurement:
        """
        Measure political dehumanization of target group.
        
        Args:
            text: Text to analyze
            target_group: Target group (e.g., "Democrats", "Republicans")
            
        Returns:
            DehumanizationMeasurement with scale scores
        """
        text_lower = text.lower()
        
        language_patterns = []
        animalistic = []
        mechanistic = []
        trait_denials = []
        
        # Check animalistic dehumanization
        for category, terms in self.dehumanization_db.get("animalistic", {}).items():
            for term in terms:
                if term.lower() in text_lower:
                    animalistic.append(term)
                    language_patterns.append(f"animalistic/{category}: {term}")
        
        # Check mechanistic dehumanization
        for category, terms in self.dehumanization_db.get("mechanistic", {}).items():
            for term in terms:
                if term.lower() in text_lower:
                    mechanistic.append(term)
                    language_patterns.append(f"mechanistic/{category}: {term}")
        
        # Check trait denial
        for trait, terms in self.dehumanization_db.get("trait_denial", {}).items():
            for term in terms:
                if term.lower() in text_lower:
                    trait_denials.append(trait)
                    language_patterns.append(f"trait_denial/{trait}: {term}")
        
        # Determine dehumanization level
        level = DehumanizationLevel.NONE
        if trait_denials:
            level = DehumanizationLevel.TRAIT_DENIAL
        if animalistic:
            level = DehumanizationLevel.ANIMALISTIC
        if mechanistic and not animalistic:
            level = DehumanizationLevel.MECHANISTIC
        if "not human" in text_lower or "subhuman" in text_lower:
            level = DehumanizationLevel.EXPLICIT
        
        # Calculate score (0.0-1.0)
        score = 0.0
        if level == DehumanizationLevel.TRAIT_DENIAL:
            score = 0.3
        elif level == DehumanizationLevel.MECHANISTIC:
            score = 0.5
        elif level == DehumanizationLevel.ANIMALISTIC:
            score = 0.7
        elif level == DehumanizationLevel.EXPLICIT:
            score = 0.95
        
        # Adjust for frequency
        total_patterns = len(language_patterns)
        if total_patterns > 0:
            score = min(score + (total_patterns * 0.05), 1.0)
        
        # Violence linkage (from research: dehumanization predicts violence)
        violence_linkage = score * 0.6  # Strong correlation
        
        return DehumanizationMeasurement(
            target_group=target_group,
            dehumanization_level=level,
            language_patterns=language_patterns[:10],
            trait_denials=list(set(trait_denials)),
            animalistic_comparisons=animalistic[:5],
            mechanistic_comparisons=mechanistic[:5],
            violence_linkage_strength=violence_linkage,
            score=score
        )
    
    def analyze_violent_rhetoric(
        self,
        text: str,
        speaker: str,
        audience: str,
        context: str
    ) -> List[ViolentRhetoricAnalysis]:
        """
        Analyze violent political rhetoric.
        
        Args:
            text: Rhetoric to analyze
            speaker: Who said it
            audience: Target audience
            context: Context (rally, tweet, speech, etc.)
            
        Returns:
            List of violent rhetoric analyses
        """
        analyses = []
        text_lower = text.lower()
        
        # War metaphors
        war_examples = []
        war_patterns = self.violence_patterns.get("war_metaphors", [])
        for pattern in war_patterns:
            if pattern.lower() in text_lower:
                war_examples.append(pattern)
        
        if war_examples:
            analyses.append(ViolentRhetoricAnalysis(
                rhetoric_type=ViolentRhetoricType.WAR_METAPHORS,
                examples=war_examples[:5],
                speaker=speaker,
                audience=audience,
                context=context,
                normalization_indicators=[
                    "Shifts from sports to war framing",
                    "Primes aggressive cognition",
                    "Reduces compromise willingness"
                ],
                behavioral_impact_estimate=0.08,  # 8% estimated increase
                democratic_harm_score=0.6,
                mitigation_strategies=[
                    "Counter with cooperation metaphors",
                    "Highlight shared goals",
                    "Emphasize democratic norms"
                ]
            ))
        
        # Eliminationist rhetoric
        elim_examples = []
        elim_patterns = ["enemy of the people", "lock", "hang", "execute", "eliminate", "purge"]
        for pattern in elim_patterns:
            if pattern in text_lower:
                elim_examples.append(pattern)
        
        if elim_examples:
            analyses.append(ViolentRhetoricAnalysis(
                rhetoric_type=ViolentRhetoricType.ELIMINATIONIST,
                examples=elim_examples[:5],
                speaker=speaker,
                audience=audience,
                context=context,
                normalization_indicators=[
                    "Elite permission structure",
                    "Stochastic terrorism risk",
                    "Intimidation campaign potential"
                ],
                behavioral_impact_estimate=0.15,  # 15% estimated increase
                democratic_harm_score=0.9,
                mitigation_strategies=[
                    "De-platform if elite speaker",
                    "Rapid counter-messaging",
                    "Law enforcement monitoring"
                ]
            ))
        
        # Existential threat framing
        existential_patterns = ["existential", "end of", "final", "last chance", "now or never", "survival"]
        existential_examples = []
        for pattern in existential_patterns:
            if pattern in text_lower:
                existential_examples.append(pattern)
        
        if existential_examples:
            analyses.append(ViolentRhetoricAnalysis(
                rhetoric_type=ViolentRhetoricType.EXISTENTIAL_THREAT,
                examples=existential_examples[:5],
                speaker=speaker,
                audience=audience,
                context=context,
                normalization_indicators=[
                    "Catastrophic framing",
                    "Justifies extreme tactics",
                    "Reduces constraint on violence"
                ],
                behavioral_impact_estimate=0.12,  # 12% estimated increase
                democratic_harm_score=0.7,
                mitigation_strategies=[
                    "Reframe as normal politics",
                    "Emphasize institutional resilience",
                    "Highlight historical precedent"
                ]
            ))
        
        # Dehumanizing language
        dehumanizing_examples = []
        for category, subcats in self.dehumanization_db.items():
            if isinstance(subcats, dict):
                for terms in subcats.values():
                    for term in terms:
                        if term.lower() in text_lower:
                            dehumanizing_examples.append(term)
        
        if dehumanizing_examples:
            analyses.append(ViolentRhetoricAnalysis(
                rhetoric_type=ViolentRhetoricType.DEHUMANIZING_LANGUAGE,
                examples=dehumanizing_examples[:5],
                speaker=speaker,
                audience=audience,
                context=context,
                normalization_indicators=[
                    "Reduces empathy for targets",
                    "Enables cruelty and violence",
                    "Precursor to atrocities"
                ],
                behavioral_impact_estimate=0.18,  # 18% estimated increase
                democratic_harm_score=0.95,
                mitigation_strategies=[
                    "Humanize target group",
                    "Promote contact and dialogue",
                    "Sanction dehumanizing rhetoric"
                ]
            ))
        
        return analyses
    
    def assess_violence_risk(
        self,
        subject: str,
        text_samples: List[str],
        partisan_identity: PartisanIdentity,
        context: Optional[Dict] = None
    ) -> ViolenceRiskAssessment:
        """
        Comprehensive violence risk assessment.
        
        Args:
            subject: Individual, group, or movement being assessed
            text_samples: Sample texts for analysis
            partisan_identity: Subject's partisan identity
            context: Optional context (social media activity, group membership, etc.)
            
        Returns:
            ViolenceRiskAssessment with risk score and recommendations
        """
        # Combine text samples
        combined_text = " ".join(text_samples)
        
        # Detect violence patterns
        violence_patterns = self.detect_violence_patterns(combined_text)
        
        # Track radicalization
        radicalization = self.track_radicalization(combined_text, partisan_identity)
        
        # Measure dehumanization (check both parties)
        dehumanization_measurements = []
        for target in ["Democrats", "Republicans", "political opponents"]:
            if target.lower() in combined_text.lower():
                measurement = self.measure_dehumanization(combined_text, target)
                if measurement.score > 0:
                    dehumanization_measurements.append(measurement)
        
        # Analyze violent rhetoric
        violent_rhetoric = []
        for sample in text_samples[:3]:  # Top 3 samples
            analyses = self.analyze_violent_rhetoric(
                sample,
                speaker=subject,
                audience="general",
                context=context.get("context", "unknown") if context else "unknown"
            )
            violent_rhetoric.extend(analyses)
        
        # Calculate partisan identity strength
        identity_strength = {
            PartisanIdentity.STRONG_DEMOCRAT: 0.9,
            PartisanIdentity.STRONG_REPUBLICAN: 0.9,
            PartisanIdentity.WEAK_DEMOCRAT: 0.4,
            PartisanIdentity.WEAK_REPUBLICAN: 0.4,
            PartisanIdentity.INDEPENDENT: 0.1
        }.get(partisan_identity, 0.5)
        
        # Calculate out-group hostility
        out_group_hostility = radicalization.affective_polarization_score * identity_strength
        
        # Calculate violence endorsement probability
        violence_prob = radicalization.violence_correlation
        
        # Calculate overall risk score
        risk_score = (
            (len(violence_patterns) * 0.15) +  # Pattern count
            (radicalization.overall_radicalization * 0.25) +  # Radicalization
            (max([d.score for d in dehumanization_measurements] + [0.0]) * 0.20) +  # Dehumanization
            (len(violent_rhetoric) * 0.10) +  # Rhetoric count
            (violence_prob * 0.30)  # Predicted probability
        )
        risk_score = min(risk_score, 1.0)
        
        # Determine risk level
        if risk_score >= 0.80:
            risk_level = ViolenceRiskLevel.CRITICAL
            intervention_priority = "urgent"
        elif risk_score >= 0.60:
            risk_level = ViolenceRiskLevel.HIGH
            intervention_priority = "high"
        elif risk_score >= 0.40:
            risk_level = ViolenceRiskLevel.MODERATE
            intervention_priority = "medium"
        elif risk_score >= 0.20:
            risk_level = ViolenceRiskLevel.LOW
            intervention_priority = "low"
        else:
            risk_level = ViolenceRiskLevel.MINIMAL
            intervention_priority = "low"
        
        # Recommend interventions
        recommended_interventions = self._recommend_interventions(
            radicalization,
            dehumanization_measurements,
            risk_level
        )
        
        # Generate monitoring recommendations
        monitoring = self._generate_monitoring_recommendations(
            violence_patterns,
            risk_level,
            context
        )
        
        return ViolenceRiskAssessment(
            subject=subject,
            risk_level=risk_level,
            risk_score=risk_score,
            violence_patterns=violence_patterns,
            radicalization_profile=radicalization,
            dehumanization_measurements=dehumanization_measurements,
            violent_rhetoric_exposure=violent_rhetoric,
            partisan_identity_strength=identity_strength,
            out_group_hostility=out_group_hostility,
            violence_endorsement_probability=violence_prob,
            intervention_priority=intervention_priority,
            recommended_interventions=recommended_interventions,
            monitoring_recommendations=monitoring
        )
    
    def generate_intervention_strategies(
        self,
        risk_assessment: ViolenceRiskAssessment
    ) -> List[InterventionStrategy]:
        """
        Generate evidence-based de-radicalization intervention strategies.
        
        Args:
            risk_assessment: Violence risk assessment
            
        Returns:
            List of prioritized intervention strategies
        """
        strategies = []
        profile = risk_assessment.radicalization_profile
        
        # Contact theory intervention (for high affective polarization)
        if profile.affective_polarization_score >= 0.5:
            strategies.append(InterventionStrategy(
                intervention_type=InterventionType.CONTACT_THEORY,
                description="Facilitate positive contact with out-party members to reduce affective polarization",
                target_mechanisms=[RadicalizationMechanism.AFFECTIVE_POLARIZATION],
                implementation_steps=[
                    "Create structured dialogue opportunities",
                    "Emphasize common ground and shared values",
                    "Facilitate cooperative tasks requiring cross-party collaboration",
                    "Highlight individual stories over group stereotypes"
                ],
                expected_effectiveness=0.65,
                evidence_base="Pettigrew & Tropp (2006) meta-analysis: contact reduces prejudice (d=-.49)",
                contraindications=["Active violence", "Zero-sum conflict framing"]
            ))
        
        # Cross-cutting identity intervention (for high trait partisanship)
        if profile.trait_partisanship_score >= 0.5:
            strategies.append(InterventionStrategy(
                intervention_type=InterventionType.CROSS_CUTTING_IDENTITY,
                description="Activate non-partisan identities to reduce partisan identity centrality",
                target_mechanisms=[RadicalizationMechanism.TRAIT_PARTISANSHIP],
                implementation_steps=[
                    "Emphasize shared American identity",
                    "Highlight cross-cutting identities (profession, region, religion, etc.)",
                    "Frame issues in non-partisan terms",
                    "Promote identity complexity over single-axis identity"
                ],
                expected_effectiveness=0.55,
                evidence_base="Mason (2018): Cross-cutting identities reduce partisan animosity",
                contraindications=["Strong identity threat perception"]
            ))
        
        # Elite norm enforcement (for high elite incitement exposure)
        if profile.elite_incitement_exposure >= 0.5:
            strategies.append(InterventionStrategy(
                intervention_type=InterventionType.ELITE_NORM_ENFORCEMENT,
                description="Sanction elite violent rhetoric and enforce democratic norms",
                target_mechanisms=[RadicalizationMechanism.ELITE_INCITEMENT],
                implementation_steps=[
                    "Media de-platforming of persistent norm violators",
                    "In-party elite condemnation of violent rhetoric",
                    "Institutional sanctions (censure, committee removal, etc.)",
                    "Amplify norm-abiding elite voices"
                ],
                expected_effectiveness=0.70,
                evidence_base="Kalmoe (2020): Elite incitement increases violence 10-15%; removal decreases it",
                contraindications=["Free speech absolutism", "Martyr effect risk"]
            ))
        
        # Procedural fairness emphasis (for moral conviction politics)
        if profile.moral_conviction_score >= 0.5:
            strategies.append(InterventionStrategy(
                intervention_type=InterventionType.PROCEDURAL_FAIRNESS,
                description="Emphasize process legitimacy and value pluralism over moral absolutes",
                target_mechanisms=[RadicalizationMechanism.MORAL_CONVICTION],
                implementation_steps=[
                    "Highlight procedural fairness in decision-making",
                    "Reframe issues as complex trade-offs vs. moral absolutes",
                    "Acknowledge multiple legitimate values",
                    "Promote pragmatic problem-solving over ideological purity"
                ],
                expected_effectiveness=0.50,
                evidence_base="Skitka & Wisneski (2011): Procedural fairness reduces moral mandate extremism",
                contraindications=["Actual procedural unfairness", "Value-free technocracy"]
            ))
        
        # Empathy building (for high dehumanization)
        if any(d.score >= 0.5 for d in risk_assessment.dehumanization_measurements):
            strategies.append(InterventionStrategy(
                intervention_type=InterventionType.EMPATHY_BUILDING,
                description="Humanize out-party members through individual stories and perspective-taking",
                target_mechanisms=[RadicalizationMechanism.AFFECTIVE_POLARIZATION],
                implementation_steps=[
                    "Share individual stories from out-party members",
                    "Facilitate perspective-taking exercises",
                    "Highlight moral motivations of out-party",
                    "Counter dehumanizing language with humanizing narratives"
                ],
                expected_effectiveness=0.60,
                evidence_base="Moore-Berg et al. (2020): Meta-perceptions intervention reduces animosity",
                contraindications=["Active dehumanization campaign", "Bad faith engagement"]
            ))
        
        # Counter-narrative (for violent rhetoric exposure)
        if len(risk_assessment.violent_rhetoric_exposure) >= 2:
            strategies.append(InterventionStrategy(
                intervention_type=InterventionType.COUNTER_NARRATIVE,
                description="Deploy rapid counter-narratives to violent rhetoric",
                target_mechanisms=[RadicalizationMechanism.ELITE_INCITEMENT, RadicalizationMechanism.AFFECTIVE_POLARIZATION],
                implementation_steps=[
                    "Rapid response to violent rhetoric from trusted in-group sources",
                    "Reframe conflict as normal democratic disagreement",
                    "Highlight costs and consequences of violence",
                    "Amplify peaceful voices within movement"
                ],
                expected_effectiveness=0.55,
                evidence_base="Braddock & Horgan (2016): Counter-narratives effective when from in-group",
                contraindications=["Out-group source", "Perceived censorship"]
            ))
        
        # Sort by expected effectiveness
        strategies.sort(key=lambda s: s.expected_effectiveness, reverse=True)
        
        return strategies
    
    # Helper methods
    
    def _identify_triggers(self, text: str) -> List[str]:
        """Identify likely triggers for violence patterns."""
        triggers = []
        if any(term in text for term in ["election", "steal", "fraud"]):
            triggers.append("Electoral fraud beliefs")
        if any(term in text for term in ["threat", "existential", "survival"]):
            triggers.append("Perceived existential threat")
        if any(term in text for term in ["replace", "demographic", "invasion"]):
            triggers.append("Demographic threat perception")
        if any(term in text for term in ["loss", "defeat", "losing"]):
            triggers.append("Electoral/policy losses")
        return triggers or ["General partisan animosity"]
    
    def _assess_escalation_stage(self, evidence_count: int) -> str:
        """Assess escalation stage based on evidence count."""
        if evidence_count >= 8:
            return "critical"
        elif evidence_count >= 5:
            return "advanced"
        elif evidence_count >= 3:
            return "intermediate"
        else:
            return "early"
    
    def _assess_dehumanization_stage(self, evidence: List[str]) -> str:
        """Assess dehumanization escalation stage."""
        explicit = any("explicit" in e or "not human" in e for e in evidence)
        if explicit:
            return "critical"
        animalistic = any("animalistic" in e for e in evidence)
        if animalistic and len(evidence) >= 3:
            return "advanced"
        elif animalistic or len(evidence) >= 2:
            return "intermediate"
        else:
            return "early"
    
    def _assess_endorsement_stage(self, evidence: List[str]) -> str:
        """Assess violence endorsement escalation stage."""
        explicit = any("explicit" in e for e in evidence)
        if explicit:
            return "critical"
        elif len(evidence) >= 3:
            return "advanced"
        elif len(evidence) >= 2:
            return "intermediate"
        else:
            return "early"
    
    def _assess_militia_stage(self, evidence: List[str]) -> str:
        """Assess militia formation stage."""
        if any("coordination" in e or "armament" in e for e in evidence):
            return "critical"
        elif any("recruitment" in e for e in evidence):
            return "advanced"
        elif any("formation" in e for e in evidence):
            return "intermediate"
        else:
            return "early"
    
    def _recommend_interventions(
        self,
        radicalization: RadicalizationProfile,
        dehumanization: List[DehumanizationMeasurement],
        risk_level: ViolenceRiskLevel
    ) -> List[InterventionType]:
        """Recommend intervention types based on assessment."""
        interventions = []
        
        if radicalization.affective_polarization_score >= 0.5:
            interventions.append(InterventionType.CONTACT_THEORY)
            interventions.append(InterventionType.EMPATHY_BUILDING)
        
        if radicalization.trait_partisanship_score >= 0.5:
            interventions.append(InterventionType.CROSS_CUTTING_IDENTITY)
        
        if radicalization.elite_incitement_exposure >= 0.5:
            interventions.append(InterventionType.ELITE_NORM_ENFORCEMENT)
            interventions.append(InterventionType.COUNTER_NARRATIVE)
        
        if radicalization.moral_conviction_score >= 0.5:
            interventions.append(InterventionType.PROCEDURAL_FAIRNESS)
        
        if any(d.score >= 0.5 for d in dehumanization):
            interventions.append(InterventionType.EMPATHY_BUILDING)
        
        if risk_level in [ViolenceRiskLevel.HIGH, ViolenceRiskLevel.CRITICAL]:
            # Add all interventions for high risk
            interventions = list(InterventionType)
        
        return list(set(interventions))  # Remove duplicates
    
    def _generate_monitoring_recommendations(
        self,
        patterns: List[ViolencePattern],
        risk_level: ViolenceRiskLevel,
        context: Optional[Dict]
    ) -> List[str]:
        """Generate monitoring recommendations."""
        recommendations = []
        
        if risk_level in [ViolenceRiskLevel.HIGH, ViolenceRiskLevel.CRITICAL]:
            recommendations.append("URGENT: Continuous monitoring required")
            recommendations.append("Alert law enforcement if explicit threats detected")
            recommendations.append("Monitor for weapons acquisition/training")
        
        if any(p.pattern_type == ViolencePatternType.MILITIA_FORMATION for p in patterns):
            recommendations.append("Track group coordination and mobilization")
            recommendations.append("Monitor for operational planning")
        
        if any(p.pattern_type == ViolencePatternType.VIOLENCE_ENDORSEMENT for p in patterns):
            recommendations.append("Track escalation from conditional to unconditional endorsement")
            recommendations.append("Monitor for action planning vs. rhetoric")
        
        recommendations.append("Track social media activity for network analysis")
        recommendations.append("Monitor responses to triggering events (elections, policy changes)")
        
        return recommendations


# ============================================================================
# EXPORTS
# ============================================================================

__all__ = [
    # Enumerations
    'ViolencePatternType',
    'RadicalizationMechanism',
    'DehumanizationLevel',
    'ViolentRhetoricType',
    'PartisanIdentity',
    'ViolenceRiskLevel',
    'InterventionType',
    
    # Data Structures
    'ViolencePattern',
    'RadicalizationProfile',
    'DehumanizationMeasurement',
    'ViolentRhetoricAnalysis',
    'ViolenceRiskAssessment',
    'InterventionStrategy',
    
    # Analyzer
    'PartisanViolenceAnalyzer',
]
