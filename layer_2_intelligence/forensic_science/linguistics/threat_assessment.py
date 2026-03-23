"""
Forensic Linguistics Threat Assessment Module

Advanced threat assessment system for analyzing threatening communications,
suicide notes, extortion letters, and other concerning text evidence.
Provides risk classification, urgency determination, and forensic analysis.

Created: November 3, 2025
Author: Forensic Linguistics Framework
Version: 1.0
"""

import re
import json
import math
from datetime import datetime
from typing import Dict, List, Optional, Any, Tuple, Set
from dataclasses import dataclass, field
from enum import Enum

from ...base_module import BaseModule


class ThreatLevel(Enum):
    """Threat level classification for forensic assessment."""
    CRITICAL = "Critical - Immediate Action Required"
    HIGH = "High - Urgent Investigation"
    MODERATE = "Moderate - Active Monitoring"
    LOW = "Low - Routine Follow-up"
    MINIMAL = "Minimal - Documentation Only"


class ThreatType(Enum):
    """Types of threatening communications."""
    VIOLENCE_THREAT = "Violence/Physical Harm"
    DEATH_THREAT = "Death Threat"
    SUICIDE_IDEATION = "Suicide Ideation"
    EXTORTION = "Extortion/Blackmail"
    HARASSMENT = "Harassment"
    TERRORISM = "Terrorism/Mass Violence"
    STALKING = "Stalking/Pursuit"
    WEAPON_REFERENCE = "Weapon Reference"
    BOMB_THREAT = "Bomb/Explosive Threat"
    CYBER_THREAT = "Cyber Attack Threat"


class UrgencyLevel(Enum):
    """Urgency classification for law enforcement response."""
    IMMEDIATE = "Immediate (0-2 hours)"
    URGENT = "Urgent (2-24 hours)"
    PRIORITY = "Priority (1-3 days)"
    ROUTINE = "Routine (1-7 days)"
    NON_URGENT = "Non-urgent (as resources permit)"


@dataclass
class ThreatIndicators:
    """Comprehensive threat indicator analysis."""
    
    # Violence indicators
    violence_keywords: List[str] = field(default_factory=list)
    weapon_references: List[str] = field(default_factory=list)
    death_keywords: List[str] = field(default_factory=list)
    
    # Temporal indicators
    time_references: List[str] = field(default_factory=list)
    immediacy_indicators: List[str] = field(default_factory=list)
    planning_indicators: List[str] = field(default_factory=list)
    
    # Target indicators
    target_references: List[str] = field(default_factory=list)
    location_references: List[str] = field(default_factory=list)
    group_references: List[str] = field(default_factory=list)
    
    # Emotional indicators
    anger_indicators: List[str] = field(default_factory=list)
    desperation_indicators: List[str] = field(default_factory=list)
    detachment_indicators: List[str] = field(default_factory=list)
    
    # Linguistic patterns
    imperative_statements: int = 0
    first_person_future: int = 0
    second_person_threats: int = 0
    conditional_threats: int = 0
    
    # Psychological indicators
    grandiosity_score: float = 0.0
    paranoia_score: float = 0.0
    revenge_motivation: float = 0.0
    suicide_risk: float = 0.0


@dataclass
class ThreatAssessment:
    """Complete threat assessment results."""
    
    # Identification
    document_id: str
    timestamp: datetime
    
    # Classification
    threat_level: ThreatLevel
    threat_types: List[ThreatType]
    urgency_level: UrgencyLevel
    
    # Analysis
    indicators: ThreatIndicators
    risk_score: float
    confidence_score: float
    
    # Details
    key_phrases: List[str]
    specific_threats: List[str]
    target_analysis: Dict[str, Any]
    timeline_analysis: Dict[str, Any]
    
    # Recommendations
    immediate_actions: List[str]
    investigation_priorities: List[str]
    monitoring_recommendations: List[str]
    
    # Forensic context
    linguistic_markers: Dict[str, Any]
    credibility_assessment: str
    behavioral_indicators: List[str]


class ThreatAssessmentAnalyzer(BaseModule):
    """
    Advanced threat assessment analyzer for forensic linguistics.
    
    Analyzes threatening communications to determine risk level,
    urgency, and appropriate response recommendations.
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """Initialize threat assessment analyzer."""
        super().__init__(config)
        
        # Analysis tracking
        self.assessments: Dict[str, ThreatAssessment] = {}
        self.total_assessments = 0
        
        # Initialize threat detection vocabularies
        self._initialize_threat_vocabularies()
        
        # Risk assessment weights
        self.risk_weights = {
            'specificity': 0.25,      # How specific the threat
            'capability': 0.20,       # Apparent capability to carry out
            'history': 0.15,          # References to past actions
            'planning': 0.15,         # Evidence of planning
            'timeline': 0.10,         # Time urgency
            'target_clarity': 0.10,   # Clear identification of target
            'emotional_state': 0.05   # Emotional indicators
        }
    
    def _initialize_threat_vocabularies(self):
        """Initialize comprehensive threat detection vocabularies."""
        
        # Violence and physical harm
        self.violence_keywords = {
            'kill', 'murder', 'assassinate', 'execute', 'eliminate', 'destroy',
            'hurt', 'harm', 'damage', 'attack', 'assault', 'beat', 'punch',
            'stab', 'shoot', 'strangle', 'choke', 'torture', 'maim', 'mutilate',
            'slice', 'cut', 'slash', 'burn', 'poison', 'suffocate', 'drown'
        }
        
        # Weapons and tools
        self.weapon_keywords = {
            'gun', 'rifle', 'pistol', 'shotgun', 'firearm', 'weapon', 'knife',
            'blade', 'sword', 'machete', 'axe', 'hammer', 'bat', 'club',
            'bomb', 'explosive', 'grenade', 'dynamite', 'c4', 'tnt',
            'acid', 'chemical', 'gas', 'poison', 'rope', 'wire', 'noose'
        }
        
        # Death references
        self.death_keywords = {
            'die', 'death', 'dead', 'corpse', 'body', 'funeral', 'grave',
            'cemetery', 'morgue', 'autopsy', 'obituary', 'coffin', 'casket',
            'blood', 'bleed', 'bleeding', 'fatal', 'lethal', 'deadly'
        }
        
        # Temporal urgency
        self.immediacy_keywords = {
            'now', 'today', 'tonight', 'immediately', 'soon', 'shortly',
            'urgent', 'hurry', 'quick', 'fast', 'asap', 'right now',
            'this minute', 'no time', 'deadline', 'last chance'
        }
        
        # Planning indicators
        self.planning_keywords = {
            'plan', 'scheme', 'plot', 'prepare', 'ready', 'arrange',
            'organize', 'schedule', 'coordinate', 'strategy', 'method',
            'approach', 'technique', 'procedure', 'steps', 'process'
        }
        
        # Target references
        self.target_keywords = {
            'you', 'your', 'yours', 'yourself', 'target', 'victim',
            'enemy', 'they', 'them', 'their', 'everyone', 'all',
            'people', 'public', 'crowd', 'group', 'family', 'children'
        }
        
        # Emotional state indicators
        self.anger_keywords = {
            'angry', 'rage', 'fury', 'furious', 'mad', 'pissed', 'hate',
            'hatred', 'despise', 'loathe', 'revenge', 'payback', 'get back',
            'vengeance', 'retaliate', 'punish', 'suffer', 'regret'
        }
        
        self.desperation_keywords = {
            'desperate', 'hopeless', 'nothing left', 'no choice', 'last resort',
            'end', 'over', 'finished', 'done', 'cant take', 'breaking point',
            'edge', 'limit', 'enough', 'fed up', 'sick of'
        }
        
        # Suicide indicators
        self.suicide_keywords = {
            'suicide', 'kill myself', 'end it', 'end my life', 'not worth living',
            'better off dead', 'want to die', 'jump', 'overdose', 'hang myself',
            'slit my wrists', 'goodbye', 'farewell', 'last time', 'final message'
        }
    
    def analyze_threat(self, text: str, document_id: str, 
                      context: Optional[Dict[str, Any]] = None) -> ThreatAssessment:
        """
        Analyze text for threat indicators and risk assessment.
        
        Args:
            text: Text to analyze for threats
            document_id: Unique identifier for the document
            context: Additional context (sender info, case details, etc.)
            
        Returns:
            ThreatAssessment: Comprehensive threat analysis
        """
        self.total_assessments += 1
        
        # Preprocess text
        text_lower = text.lower()
        words = re.findall(r'\b\w+\b', text_lower)
        sentences = re.split(r'[.!?]+', text)
        
        # Extract threat indicators
        indicators = self._extract_threat_indicators(text, text_lower, words, sentences)
        
        # Classify threat types
        threat_types = self._classify_threat_types(indicators, text_lower)
        
        # Calculate risk score
        risk_score = self._calculate_risk_score(indicators, threat_types, context)
        
        # Determine threat level
        threat_level = self._determine_threat_level(risk_score, threat_types)
        
        # Determine urgency
        urgency_level = self._determine_urgency(indicators, threat_types, risk_score)
        
        # Extract key information
        key_phrases = self._extract_key_phrases(text, indicators)
        specific_threats = self._extract_specific_threats(text, indicators)
        
        # Analyze targets and timeline
        target_analysis = self._analyze_targets(text, indicators)
        timeline_analysis = self._analyze_timeline(text, indicators)
        
        # Generate recommendations
        immediate_actions, investigation_priorities, monitoring_recs = \
            self._generate_recommendations(threat_level, threat_types, urgency_level, indicators)
        
        # Linguistic and behavioral analysis
        linguistic_markers = self._analyze_linguistic_markers(text, words, sentences)
        credibility_assessment = self._assess_credibility(indicators, linguistic_markers, context)
        behavioral_indicators = self._identify_behavioral_indicators(indicators, text)
        
        # Calculate confidence
        confidence_score = self._calculate_confidence(indicators, linguistic_markers, context)
        
        # Create assessment
        assessment = ThreatAssessment(
            document_id=document_id,
            timestamp=datetime.now(),
            threat_level=threat_level,
            threat_types=threat_types,
            urgency_level=urgency_level,
            indicators=indicators,
            risk_score=risk_score,
            confidence_score=confidence_score,
            key_phrases=key_phrases,
            specific_threats=specific_threats,
            target_analysis=target_analysis,
            timeline_analysis=timeline_analysis,
            immediate_actions=immediate_actions,
            investigation_priorities=investigation_priorities,
            monitoring_recommendations=monitoring_recs,
            linguistic_markers=linguistic_markers,
            credibility_assessment=credibility_assessment,
            behavioral_indicators=behavioral_indicators
        )
        
        # Store assessment
        self.assessments[document_id] = assessment
        
        return assessment
    
    def _extract_threat_indicators(self, text: str, text_lower: str, 
                                 words: List[str], sentences: List[str]) -> ThreatIndicators:
        """Extract comprehensive threat indicators from text."""
        
        indicators = ThreatIndicators()
        
        # Violence indicators
        indicators.violence_keywords = [word for word in words if word in self.violence_keywords]
        indicators.weapon_references = [word for word in words if word in self.weapon_keywords]
        indicators.death_keywords = [word for word in words if word in self.death_keywords]
        
        # Temporal indicators
        indicators.time_references = self._extract_time_references(text_lower)
        indicators.immediacy_indicators = [word for word in words if word in self.immediacy_keywords]
        indicators.planning_indicators = [word for word in words if word in self.planning_keywords]
        
        # Target indicators
        indicators.target_references = [word for word in words if word in self.target_keywords]
        indicators.location_references = self._extract_location_references(text)
        indicators.group_references = self._extract_group_references(text_lower)
        
        # Emotional indicators
        indicators.anger_indicators = [word for word in words if word in self.anger_keywords]
        indicators.desperation_indicators = [word for word in words if word in self.desperation_keywords]
        indicators.detachment_indicators = self._extract_detachment_indicators(text_lower)
        
        # Linguistic pattern analysis
        indicators.imperative_statements = self._count_imperatives(sentences)
        indicators.first_person_future = self._count_first_person_future(text_lower)
        indicators.second_person_threats = self._count_second_person_threats(text_lower)
        indicators.conditional_threats = self._count_conditional_threats(text_lower)
        
        # Psychological scoring
        indicators.grandiosity_score = self._score_grandiosity(text_lower, words)
        indicators.paranoia_score = self._score_paranoia(text_lower, words)
        indicators.revenge_motivation = self._score_revenge_motivation(text_lower, words)
        indicators.suicide_risk = self._score_suicide_risk(text_lower, words)
        
        return indicators
    
    def _extract_time_references(self, text: str) -> List[str]:
        """Extract temporal references from text."""
        time_patterns = [
            r'\b(?:today|tomorrow|tonight|yesterday)\b',
            r'\b(?:monday|tuesday|wednesday|thursday|friday|saturday|sunday)\b',
            r'\b\d{1,2}:\d{2}\b',  # Time format
            r'\b(?:am|pm)\b',
            r'\b(?:morning|afternoon|evening|night)\b',
            r'\b(?:soon|later|now|then)\b'
        ]
        
        matches = []
        for pattern in time_patterns:
            matches.extend(re.findall(pattern, text, re.IGNORECASE))
        
        return matches
    
    def _extract_location_references(self, text: str) -> List[str]:
        """Extract location and place references."""
        location_patterns = [
            r'\b(?:school|office|work|home|house|building)\b',
            r'\b(?:street|road|avenue|boulevard|lane)\b',
            r'\b(?:city|town|state|country)\b',
            r'\b(?:park|mall|store|restaurant|church)\b',
            r'\b(?:address|location|place|where)\b'
        ]
        
        matches = []
        for pattern in location_patterns:
            matches.extend(re.findall(pattern, text, re.IGNORECASE))
        
        return matches
    
    def _extract_group_references(self, text: str) -> List[str]:
        """Extract references to groups or multiple targets."""
        group_patterns = [
            r'\b(?:everyone|everybody|all of you|all of them)\b',
            r'\b(?:family|children|kids|students|workers)\b',
            r'\b(?:people|crowd|group|public|society)\b',
            r'\b(?:they|them|their|those)\b'
        ]
        
        matches = []
        for pattern in group_patterns:
            matches.extend(re.findall(pattern, text))
        
        return matches
    
    def _extract_detachment_indicators(self, text: str) -> List[str]:
        """Extract indicators of emotional detachment."""
        detachment_patterns = [
            r'\b(?:cold|numb|empty|void|nothing)\b',
            r'\b(?:dont care|doesnt matter|whatever)\b',
            r'\b(?:emotionless|detached|distant)\b'
        ]
        
        matches = []
        for pattern in detachment_patterns:
            matches.extend(re.findall(pattern, text))
        
        return matches
    
    def _count_imperatives(self, sentences: List[str]) -> int:
        """Count imperative statements (commands)."""
        imperative_patterns = [
            r'^\s*(?:go|come|stop|wait|listen|look|watch|run|hide|die)\b',
            r'^\s*(?:you will|you must|you should|you better)\b',
            r'^\s*(?:dont|do not|never|always)\b'
        ]
        
        count = 0
        for sentence in sentences:
            sentence = sentence.strip().lower()
            for pattern in imperative_patterns:
                if re.search(pattern, sentence):
                    count += 1
                    break
        
        return count
    
    def _count_first_person_future(self, text: str) -> int:
        """Count first-person future tense threats."""
        patterns = [
            r'\bi will\b.*\b(?:kill|hurt|destroy|attack)\b',
            r'\bi am going to\b.*\b(?:kill|hurt|destroy|attack)\b',
            r'\bi plan to\b.*\b(?:kill|hurt|destroy|attack)\b'
        ]
        
        count = 0
        for pattern in patterns:
            count += len(re.findall(pattern, text))
        
        return count
    
    def _count_second_person_threats(self, text: str) -> int:
        """Count direct second-person threats."""
        patterns = [
            r'\byou will\b.*\b(?:die|suffer|regret|pay)\b',
            r'\byou are going to\b.*\b(?:die|suffer|regret|pay)\b',
            r'\byou better\b.*\b(?:watch|run|hide|stop)\b'
        ]
        
        count = 0
        for pattern in patterns:
            count += len(re.findall(pattern, text))
        
        return count
    
    def _count_conditional_threats(self, text: str) -> int:
        """Count conditional threats."""
        patterns = [
            r'\bif you\b.*\b(?:will|going to)\b.*\b(?:kill|hurt|destroy)\b',
            r'\bunless you\b.*\b(?:will|going to)\b.*\b(?:die|suffer|pay)\b',
            r'\bwhen\b.*\b(?:find|get|catch)\b.*\b(?:will|going to)\b'
        ]
        
        count = 0
        for pattern in patterns:
            count += len(re.findall(pattern, text))
        
        return count
    
    def _score_grandiosity(self, text: str, words: List[str]) -> float:
        """Score grandiose thinking patterns."""
        grandiose_indicators = {
            'power', 'control', 'superior', 'better', 'special', 'chosen',
            'destiny', 'mission', 'important', 'famous', 'legendary',
            'unstoppable', 'invincible', 'perfect', 'genius', 'master'
        }
        
        matches = sum(1 for word in words if word in grandiose_indicators)
        return min(1.0, matches / 10.0)  # Normalize to 0-1
    
    def _score_paranoia(self, text: str, words: List[str]) -> float:
        """Score paranoid thinking patterns."""
        paranoia_indicators = {
            'conspiracy', 'plot', 'against', 'watching', 'following',
            'spying', 'tracking', 'monitoring', 'betrayed', 'deceived',
            'lies', 'lying', 'fake', 'setup', 'trap', 'enemy', 'enemies'
        }
        
        matches = sum(1 for word in words if word in paranoia_indicators)
        return min(1.0, matches / 8.0)  # Normalize to 0-1
    
    def _score_revenge_motivation(self, text: str, words: List[str]) -> float:
        """Score revenge and retaliation motivation."""
        revenge_indicators = {
            'revenge', 'payback', 'get back', 'retaliate', 'even',
            'deserve', 'owe', 'pay', 'justice', 'fair', 'wrong',
            'betrayed', 'hurt', 'wronged', 'cheated', 'stolen'
        }
        
        matches = sum(1 for word in words if word in revenge_indicators)
        # Check for revenge phrases
        revenge_phrases = [
            'get back at', 'pay for', 'make them pay', 'they deserve',
            'get what they deserve', 'eye for an eye'
        ]
        phrase_matches = sum(1 for phrase in revenge_phrases if phrase in text)
        
        total_score = (matches + phrase_matches * 2) / 10.0
        return min(1.0, total_score)
    
    def _score_suicide_risk(self, text: str, words: List[str]) -> float:
        """Score suicide risk indicators."""
        suicide_matches = sum(1 for word in words if word in self.suicide_keywords)
        
        # Check for suicide phrases
        suicide_phrases = [
            'kill myself', 'end it all', 'not worth living', 'better off dead',
            'want to die', 'end my life', 'take my own life'
        ]
        phrase_matches = sum(1 for phrase in suicide_phrases if phrase in text)
        
        total_score = (suicide_matches + phrase_matches * 3) / 8.0
        return min(1.0, total_score)
    
    def _classify_threat_types(self, indicators: ThreatIndicators, text: str) -> List[ThreatType]:
        """Classify the types of threats present in the text."""
        threat_types = []
        
        # Violence/Physical Harm
        if indicators.violence_keywords or indicators.weapon_references:
            threat_types.append(ThreatType.VIOLENCE_THREAT)
        
        # Death Threats
        if indicators.death_keywords or any('kill' in word for word in indicators.violence_keywords):
            threat_types.append(ThreatType.DEATH_THREAT)
        
        # Suicide Ideation
        if indicators.suicide_risk > 0.3:
            threat_types.append(ThreatType.SUICIDE_IDEATION)
        
        # Extortion/Blackmail
        extortion_indicators = ['money', 'pay', 'demand', 'ransom', 'unless', 'or else']
        if any(word in text for word in extortion_indicators):
            threat_types.append(ThreatType.EXTORTION)
        
        # Harassment
        harassment_indicators = ['follow', 'watch', 'know where', 'see you', 'find you']
        if any(phrase in text for phrase in harassment_indicators):
            threat_types.append(ThreatType.HARASSMENT)
        
        # Terrorism/Mass Violence
        terrorism_indicators = ['bomb', 'explosive', 'mass', 'everyone', 'public', 'building']
        if any(word in text for word in terrorism_indicators):
            threat_types.append(ThreatType.TERRORISM)
        
        # Stalking
        stalking_indicators = ['follow', 'watching', 'know where you', 'track', 'surveillance']
        if any(phrase in text for phrase in stalking_indicators):
            threat_types.append(ThreatType.STALKING)
        
        # Weapon Reference
        if indicators.weapon_references:
            threat_types.append(ThreatType.WEAPON_REFERENCE)
        
        # Bomb Threat
        bomb_indicators = ['bomb', 'explosive', 'detonate', 'blast', 'blow up']
        if any(word in text for word in bomb_indicators):
            threat_types.append(ThreatType.BOMB_THREAT)
        
        # Cyber Threat
        cyber_indicators = ['hack', 'virus', 'attack', 'system', 'network', 'computer']
        if any(word in text for word in cyber_indicators):
            threat_types.append(ThreatType.CYBER_THREAT)
        
        return threat_types
    
    def _calculate_risk_score(self, indicators: ThreatIndicators, 
                            threat_types: List[ThreatType], 
                            context: Optional[Dict[str, Any]]) -> float:
        """Calculate comprehensive risk score (0.0-1.0)."""
        
        score_components = {}
        
        # Specificity score
        specificity = 0.0
        if indicators.target_references:
            specificity += 0.3
        if indicators.location_references:
            specificity += 0.3
        if indicators.time_references:
            specificity += 0.2
        if indicators.weapon_references:
            specificity += 0.2
        score_components['specificity'] = min(1.0, specificity)
        
        # Capability score
        capability = 0.0
        if indicators.weapon_references:
            capability += 0.4
        if indicators.planning_indicators:
            capability += 0.3
        if context and context.get('access_to_weapons', False):
            capability += 0.3
        score_components['capability'] = min(1.0, capability)
        
        # History score (from context)
        history = 0.0
        if context:
            if context.get('prior_threats', False):
                history += 0.4
            if context.get('criminal_history', False):
                history += 0.3
            if context.get('violence_history', False):
                history += 0.3
        score_components['history'] = min(1.0, history)
        
        # Planning score
        planning = len(indicators.planning_indicators) / 5.0
        planning = min(1.0, planning)
        score_components['planning'] = planning
        
        # Timeline urgency
        timeline = 0.0
        if indicators.immediacy_indicators:
            timeline = len(indicators.immediacy_indicators) / 3.0
        timeline = min(1.0, timeline)
        score_components['timeline'] = timeline
        
        # Target clarity
        target_clarity = 0.0
        if indicators.target_references:
            target_clarity = len(indicators.target_references) / 5.0
        if indicators.second_person_threats > 0:
            target_clarity += 0.3
        target_clarity = min(1.0, target_clarity)
        score_components['target_clarity'] = target_clarity
        
        # Emotional state
        emotional_state = (
            indicators.grandiosity_score * 0.2 +
            indicators.paranoia_score * 0.3 +
            indicators.revenge_motivation * 0.4 +
            len(indicators.anger_indicators) / 10.0 * 0.1
        )
        emotional_state = min(1.0, emotional_state)
        score_components['emotional_state'] = emotional_state
        
        # Calculate weighted score
        total_score = sum(
            score_components[component] * self.risk_weights[component]
            for component in score_components
        )
        
        # Boost for high-risk threat types
        if ThreatType.DEATH_THREAT in threat_types:
            total_score *= 1.2
        if ThreatType.TERRORISM in threat_types:
            total_score *= 1.3
        if ThreatType.BOMB_THREAT in threat_types:
            total_score *= 1.3
        
        return min(1.0, total_score)
    
    def _determine_threat_level(self, risk_score: float, threat_types: List[ThreatType]) -> ThreatLevel:
        """Determine threat level based on risk score and threat types."""
        
        # Critical threats
        critical_types = {ThreatType.TERRORISM, ThreatType.BOMB_THREAT}
        if any(tt in critical_types for tt in threat_types) and risk_score > 0.6:
            return ThreatLevel.CRITICAL
        
        if risk_score >= 0.8:
            return ThreatLevel.CRITICAL
        elif risk_score >= 0.6:
            return ThreatLevel.HIGH
        elif risk_score >= 0.4:
            return ThreatLevel.MODERATE
        elif risk_score >= 0.2:
            return ThreatLevel.LOW
        else:
            return ThreatLevel.MINIMAL
    
    def _determine_urgency(self, indicators: ThreatIndicators, 
                          threat_types: List[ThreatType], 
                          risk_score: float) -> UrgencyLevel:
        """Determine urgency level for law enforcement response."""
        
        # Immediate urgency factors
        if indicators.immediacy_indicators and risk_score > 0.5:
            return UrgencyLevel.IMMEDIATE
        
        if ThreatType.BOMB_THREAT in threat_types:
            return UrgencyLevel.IMMEDIATE
        
        if ThreatType.TERRORISM in threat_types and risk_score > 0.4:
            return UrgencyLevel.IMMEDIATE
        
        # Urgent factors
        if risk_score >= 0.7:
            return UrgencyLevel.URGENT
        
        if ThreatType.DEATH_THREAT in threat_types and risk_score > 0.4:
            return UrgencyLevel.URGENT
        
        if indicators.suicide_risk > 0.6:
            return UrgencyLevel.URGENT
        
        # Priority factors
        if risk_score >= 0.5:
            return UrgencyLevel.PRIORITY
        
        if ThreatType.VIOLENCE_THREAT in threat_types:
            return UrgencyLevel.PRIORITY
        
        # Routine factors
        if risk_score >= 0.3:
            return UrgencyLevel.ROUTINE
        
        # Non-urgent
        return UrgencyLevel.NON_URGENT
    
    def _extract_key_phrases(self, text: str, indicators: ThreatIndicators) -> List[str]:
        """Extract key threatening phrases from text."""
        phrases = []
        
        # Violence phrases
        violence_patterns = [
            r'[^.!?]*(?:kill|murder|destroy|hurt)[^.!?]*',
            r'[^.!?]*(?:gun|knife|weapon)[^.!?]*',
            r'[^.!?]*(?:die|death|dead)[^.!?]*'
        ]
        
        for pattern in violence_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            phrases.extend([match.strip() for match in matches if len(match.strip()) > 10])
        
        # Threat phrases
        threat_patterns = [
            r'[^.!?]*(?:you will|going to)[^.!?]*(?:regret|pay|suffer)[^.!?]*',
            r'[^.!?]*(?:watch out|be careful|last warning)[^.!?]*',
            r'[^.!?]*(?:find you|get you|come for you)[^.!?]*'
        ]
        
        for pattern in threat_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            phrases.extend([match.strip() for match in matches if len(match.strip()) > 10])
        
        return list(set(phrases))[:10]  # Return unique phrases, max 10
    
    def _extract_specific_threats(self, text: str, indicators: ThreatIndicators) -> List[str]:
        """Extract specific, actionable threats."""
        threats = []
        
        # Direct threat patterns
        direct_patterns = [
            r'i will kill .*',
            r'going to hurt .*',
            r'you will die .*',
            r'bomb .*',
            r'shoot .*'
        ]
        
        for pattern in direct_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            threats.extend(matches)
        
        return threats[:5]  # Max 5 specific threats
    
    def _analyze_targets(self, text: str, indicators: ThreatIndicators) -> Dict[str, Any]:
        """Analyze target identification and characteristics."""
        
        analysis = {
            'target_specificity': 'Unknown',
            'target_type': 'Unknown',
            'multiple_targets': False,
            'target_details': []
        }
        
        # Determine target specificity
        if indicators.target_references:
            if 'you' in indicators.target_references or 'your' in indicators.target_references:
                analysis['target_specificity'] = 'Specific Individual'
            elif any(word in indicators.target_references for word in ['everyone', 'all', 'people']):
                analysis['target_specificity'] = 'Multiple/Mass'
                analysis['multiple_targets'] = True
            else:
                analysis['target_specificity'] = 'Group/Category'
        
        # Determine target type
        if indicators.group_references:
            if any(word in indicators.group_references for word in ['family', 'children']):
                analysis['target_type'] = 'Family/Personal'
            elif any(word in indicators.group_references for word in ['students', 'workers']):
                analysis['target_type'] = 'Institutional'
            elif any(word in indicators.group_references for word in ['public', 'people']):
                analysis['target_type'] = 'Public/Mass'
        
        # Extract target details
        target_patterns = [
            r'(?:kill|hurt|attack)\s+([^.!?]+)',
            r'(?:you|your)\s+([^.!?]+)',
            r'(?:target|victim):\s*([^.!?]+)'
        ]
        
        for pattern in target_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            analysis['target_details'].extend([match.strip() for match in matches])
        
        return analysis
    
    def _analyze_timeline(self, text: str, indicators: ThreatIndicators) -> Dict[str, Any]:
        """Analyze temporal aspects of threats."""
        
        analysis = {
            'urgency_level': 'Unknown',
            'specific_times': indicators.time_references,
            'planning_evidence': bool(indicators.planning_indicators),
            'immediacy_signals': bool(indicators.immediacy_indicators)
        }
        
        # Determine urgency from temporal language
        if indicators.immediacy_indicators:
            urgency_words = indicators.immediacy_indicators
            if any(word in ['now', 'immediately', 'tonight'] for word in urgency_words):
                analysis['urgency_level'] = 'Immediate'
            elif any(word in ['soon', 'today', 'shortly'] for word in urgency_words):
                analysis['urgency_level'] = 'Near-term'
            else:
                analysis['urgency_level'] = 'General'
        
        return analysis
    
    def _generate_recommendations(self, threat_level: ThreatLevel, 
                                threat_types: List[ThreatType],
                                urgency_level: UrgencyLevel,
                                indicators: ThreatIndicators) -> Tuple[List[str], List[str], List[str]]:
        """Generate actionable recommendations."""
        
        immediate_actions = []
        investigation_priorities = []
        monitoring_recommendations = []
        
        # Immediate actions based on threat level
        if threat_level in [ThreatLevel.CRITICAL, ThreatLevel.HIGH]:
            immediate_actions.extend([
                "Notify law enforcement immediately",
                "Assess target safety and provide protection if needed",
                "Preserve all evidence and documentation"
            ])
            
            if ThreatType.BOMB_THREAT in threat_types:
                immediate_actions.extend([
                    "Evacuate threatened location if specific",
                    "Contact bomb squad/explosive experts",
                    "Coordinate with emergency services"
                ])
            
            if indicators.suicide_risk > 0.6:
                immediate_actions.extend([
                    "Conduct welfare check on threat author",
                    "Consider mental health intervention",
                    "Monitor for escalation signs"
                ])
        
        # Investigation priorities
        if threat_level != ThreatLevel.MINIMAL:
            investigation_priorities.extend([
                "Identify and locate threat author",
                "Assess author's capability and history",
                "Analyze digital evidence and metadata"
            ])
            
            if indicators.weapon_references:
                investigation_priorities.append("Investigate author's access to weapons")
            
            if indicators.target_references:
                investigation_priorities.append("Interview and protect identified targets")
            
            if indicators.planning_indicators:
                investigation_priorities.append("Investigate evidence of planning and preparation")
        
        # Monitoring recommendations
        monitoring_recommendations.extend([
            "Monitor author's communications and online activity",
            "Track behavioral changes and escalation patterns",
            "Coordinate with relevant agencies and institutions"
        ])
        
        if threat_level in [ThreatLevel.MODERATE, ThreatLevel.LOW]:
            monitoring_recommendations.extend([
                "Periodic check-ins with targets",
                "Review and update threat assessment regularly",
                "Document all related incidents and communications"
            ])
        
        return immediate_actions, investigation_priorities, monitoring_recommendations
    
    def _analyze_linguistic_markers(self, text: str, words: List[str], 
                                  sentences: List[str]) -> Dict[str, Any]:
        """Analyze linguistic markers for behavioral insights."""
        
        markers = {
            'text_length': len(text),
            'word_count': len(words),
            'sentence_count': len(sentences),
            'avg_sentence_length': len(words) / max(1, len(sentences)),
            'exclamation_count': text.count('!'),
            'question_count': text.count('?'),
            'all_caps_words': len([w for w in words if w.isupper() and len(w) > 1]),
            'spelling_errors': self._count_spelling_errors(words),
            'coherence_score': self._assess_coherence(sentences)
        }
        
        return markers
    
    def _count_spelling_errors(self, words: List[str]) -> int:
        """Simple spelling error detection."""
        # This is a simplified version - in production, use proper spell checker
        common_errors = {
            'recieve': 'receive', 'seperate': 'separate', 'definately': 'definitely',
            'occured': 'occurred', 'begining': 'beginning', 'loosing': 'losing'
        }
        
        return sum(1 for word in words if word in common_errors)
    
    def _assess_coherence(self, sentences: List[str]) -> float:
        """Assess text coherence (simplified)."""
        if len(sentences) < 2:
            return 1.0
        
        # Simple coherence based on sentence length variance
        lengths = [len(s.split()) for s in sentences if s.strip()]
        if not lengths:
            return 0.5
        
        avg_length = sum(lengths) / len(lengths)
        variance = sum((l - avg_length) ** 2 for l in lengths) / len(lengths)
        
        # Lower variance suggests more coherent writing
        coherence = max(0.0, 1.0 - (variance / 100.0))
        return min(1.0, coherence)
    
    def _assess_credibility(self, indicators: ThreatIndicators, 
                          linguistic_markers: Dict[str, Any],
                          context: Optional[Dict[str, Any]]) -> str:
        """Assess threat credibility."""
        
        credibility_factors = []
        
        # Specificity increases credibility
        if indicators.weapon_references and indicators.target_references:
            credibility_factors.append("High specificity in threat details")
        
        # Planning evidence increases credibility
        if indicators.planning_indicators:
            credibility_factors.append("Evidence of planning and preparation")
        
        # Capability assessment
        if context and context.get('access_to_weapons'):
            credibility_factors.append("Confirmed access to weapons")
        
        # Linguistic coherence
        if linguistic_markers['coherence_score'] > 0.7:
            credibility_factors.append("Coherent and organized communication")
        elif linguistic_markers['coherence_score'] < 0.3:
            credibility_factors.append("Disorganized communication may indicate impaired judgment")
        
        # Historical context
        if context and context.get('prior_threats'):
            credibility_factors.append("History of making threats")
        
        # Determine overall credibility
        if len(credibility_factors) >= 3:
            return "High credibility - threat should be taken seriously"
        elif len(credibility_factors) >= 2:
            return "Moderate credibility - requires investigation"
        elif len(credibility_factors) >= 1:
            return "Low-moderate credibility - monitor situation"
        else:
            return "Low credibility - likely empty threat but document"
    
    def _identify_behavioral_indicators(self, indicators: ThreatIndicators, 
                                      text: str) -> List[str]:
        """Identify behavioral indicators from threat analysis."""
        
        behavioral_signs = []
        
        # Emotional state indicators
        if indicators.anger_indicators:
            behavioral_signs.append(f"High anger levels ({len(indicators.anger_indicators)} anger indicators)")
        
        if indicators.desperation_indicators:
            behavioral_signs.append(f"Signs of desperation ({len(indicators.desperation_indicators)} indicators)")
        
        # Psychological indicators
        if indicators.grandiosity_score > 0.5:
            behavioral_signs.append("Grandiose thinking patterns suggesting inflated self-importance")
        
        if indicators.paranoia_score > 0.5:
            behavioral_signs.append("Paranoid thinking patterns suggesting persecution beliefs")
        
        if indicators.revenge_motivation > 0.5:
            behavioral_signs.append("Strong revenge motivation indicating grievance mentality")
        
        # Communication patterns
        if indicators.imperative_statements > 2:
            behavioral_signs.append("Commanding/controlling communication style")
        
        if indicators.first_person_future > 0:
            behavioral_signs.append("Direct future-tense threats indicating planning mindset")
        
        # Risk factors
        if indicators.suicide_risk > 0.4:
            behavioral_signs.append("Suicide risk indicators present - individual may be in crisis")
        
        return behavioral_signs
    
    def _calculate_confidence(self, indicators: ThreatIndicators,
                            linguistic_markers: Dict[str, Any],
                            context: Optional[Dict[str, Any]]) -> float:
        """Calculate confidence in threat assessment."""
        
        confidence_factors = 0.0
        
        # Text quality factors
        if linguistic_markers['word_count'] > 50:
            confidence_factors += 0.2  # Sufficient text for analysis
        
        if linguistic_markers['coherence_score'] > 0.5:
            confidence_factors += 0.15  # Coherent communication
        
        # Indicator strength
        total_indicators = (
            len(indicators.violence_keywords) +
            len(indicators.weapon_references) +
            len(indicators.target_references) +
            len(indicators.time_references)
        )
        
        if total_indicators >= 5:
            confidence_factors += 0.25
        elif total_indicators >= 3:
            confidence_factors += 0.15
        
        # Context availability
        if context:
            confidence_factors += 0.15
        
        # Psychological indicators
        if (indicators.grandiosity_score + indicators.paranoia_score + 
            indicators.revenge_motivation) > 1.0:
            confidence_factors += 0.1
        
        # Linguistic pattern strength
        if (indicators.imperative_statements + indicators.first_person_future + 
            indicators.second_person_threats) > 2:
            confidence_factors += 0.15
        
        return min(1.0, confidence_factors)
    
    def generate_threat_report(self, assessment: ThreatAssessment) -> str:
        """Generate comprehensive threat assessment report."""
        
        report = []
        report.append("=" * 80)
        report.append("THREAT ASSESSMENT REPORT")
        report.append("=" * 80)
        report.append("")
        
        # Header information
        report.append(f"Document ID: {assessment.document_id}")
        report.append(f"Assessment Date: {assessment.timestamp.strftime('%Y-%m-%d %H:%M:%S')}")
        report.append(f"Overall Risk Score: {assessment.risk_score:.3f}")
        report.append("")
        
        # Executive Summary
        report.append("EXECUTIVE SUMMARY:")
        report.append(f"Threat Level: {assessment.threat_level.value}")
        report.append(f"Urgency Level: {assessment.urgency_level.value}")
        report.append(f"Confidence Score: {assessment.confidence_score:.3f}")
        report.append("")
        
        if assessment.threat_types:
            report.append("Identified Threat Types:")
            for threat_type in assessment.threat_types:
                report.append(f"- {threat_type.value}")
            report.append("")
        
        # Immediate Actions
        if assessment.immediate_actions:
            report.append("IMMEDIATE ACTIONS REQUIRED:")
            for action in assessment.immediate_actions:
                report.append(f"• {action}")
            report.append("")
        
        # Key Findings
        if assessment.key_phrases:
            report.append("KEY THREATENING PHRASES:")
            for phrase in assessment.key_phrases:
                report.append(f"- \"{phrase}\"")
            report.append("")
        
        if assessment.specific_threats:
            report.append("SPECIFIC THREATS IDENTIFIED:")
            for threat in assessment.specific_threats:
                report.append(f"- {threat}")
            report.append("")
        
        # Target Analysis
        report.append("TARGET ANALYSIS:")
        target = assessment.target_analysis
        report.append(f"Target Specificity: {target['target_specificity']}")
        report.append(f"Target Type: {target['target_type']}")
        report.append(f"Multiple Targets: {'Yes' if target['multiple_targets'] else 'No'}")
        report.append("")
        
        # Timeline Analysis
        report.append("TIMELINE ANALYSIS:")
        timeline = assessment.timeline_analysis
        report.append(f"Urgency Level: {timeline['urgency_level']}")
        report.append(f"Planning Evidence: {'Yes' if timeline['planning_evidence'] else 'No'}")
        report.append(f"Immediacy Signals: {'Yes' if timeline['immediacy_signals'] else 'No'}")
        if timeline['specific_times']:
            report.append(f"Time References: {', '.join(timeline['specific_times'])}")
        report.append("")
        
        # Behavioral Indicators
        if assessment.behavioral_indicators:
            report.append("BEHAVIORAL INDICATORS:")
            for indicator in assessment.behavioral_indicators:
                report.append(f"- {indicator}")
            report.append("")
        
        # Investigation Priorities
        if assessment.investigation_priorities:
            report.append("INVESTIGATION PRIORITIES:")
            for priority in assessment.investigation_priorities:
                report.append(f"• {priority}")
            report.append("")
        
        # Monitoring Recommendations
        if assessment.monitoring_recommendations:
            report.append("MONITORING RECOMMENDATIONS:")
            for rec in assessment.monitoring_recommendations:
                report.append(f"• {rec}")
            report.append("")
        
        # Credibility Assessment
        report.append("CREDIBILITY ASSESSMENT:")
        report.append(assessment.credibility_assessment)
        report.append("")
        
        # Technical Details
        report.append("TECHNICAL ANALYSIS DETAILS:")
        indicators = assessment.indicators
        report.append(f"Violence Keywords: {len(indicators.violence_keywords)}")
        report.append(f"Weapon References: {len(indicators.weapon_references)}")
        report.append(f"Target References: {len(indicators.target_references)}")
        report.append(f"Planning Indicators: {len(indicators.planning_indicators)}")
        report.append(f"Grandiosity Score: {indicators.grandiosity_score:.3f}")
        report.append(f"Paranoia Score: {indicators.paranoia_score:.3f}")
        report.append(f"Revenge Motivation: {indicators.revenge_motivation:.3f}")
        report.append(f"Suicide Risk: {indicators.suicide_risk:.3f}")
        report.append("")
        
        # Disclaimer
        report.append("ASSESSMENT DISCLAIMER:")
        report.append("This threat assessment is based on computational analysis of linguistic")
        report.append("and behavioral indicators. It should be used in conjunction with human")
        report.append("expert judgment and additional investigative information. The assessment")
        report.append("is not a prediction of future behavior but an evaluation of current risk")
        report.append("factors based on available text evidence.")
        report.append("")
        
        report.append("=" * 80)
        report.append("END OF THREAT ASSESSMENT REPORT")
        report.append("=" * 80)
        
        return "\n".join(report)
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get threat assessment statistics."""
        if not self.assessments:
            return {
                'total_assessments': 0,
                'threat_level_distribution': {},
                'urgency_distribution': {},
                'threat_type_frequency': {},
                'average_risk_score': 0.0,
                'average_confidence': 0.0
            }
        
        # Collect statistics
        threat_levels = {}
        urgency_levels = {}
        threat_types = {}
        risk_scores = []
        confidence_scores = []
        
        for assessment in self.assessments.values():
            # Threat levels
            level = assessment.threat_level.value
            threat_levels[level] = threat_levels.get(level, 0) + 1
            
            # Urgency levels
            urgency = assessment.urgency_level.value
            urgency_levels[urgency] = urgency_levels.get(urgency, 0) + 1
            
            # Threat types
            for threat_type in assessment.threat_types:
                tt = threat_type.value
                threat_types[tt] = threat_types.get(tt, 0) + 1
            
            # Scores
            risk_scores.append(assessment.risk_score)
            confidence_scores.append(assessment.confidence_score)
        
        return {
            'total_assessments': len(self.assessments),
            'threat_level_distribution': threat_levels,
            'urgency_distribution': urgency_levels,
            'threat_type_frequency': threat_types,
            'average_risk_score': sum(risk_scores) / len(risk_scores),
            'average_confidence': sum(confidence_scores) / len(confidence_scores)
        }


# Example usage and testing
if __name__ == "__main__":
    print("=== THREAT ASSESSMENT ANALYZER DEMO ===\n")
    
    analyzer = ThreatAssessmentAnalyzer()
    
    # Test case 1: Death threat
    print("=== TEST CASE 1: Death Threat ===")
    death_threat = """
    I am going to kill you for what you did to me. You will pay for this.
    I have a gun and I know where you live. Tonight is your last night.
    """
    
    assessment1 = analyzer.analyze_threat(death_threat, "THREAT_001")
    print(f"Threat Level: {assessment1.threat_level.value}")
    print(f"Risk Score: {assessment1.risk_score:.3f}")
    print(f"Urgency: {assessment1.urgency_level.value}")
    print()
    
    # Test case 2: Bomb threat
    print("=== TEST CASE 2: Bomb Threat ===")
    bomb_threat = """
    There is a bomb in the building. You have 30 minutes to evacuate
    everyone or people will die. This is not a joke.
    """
    
    assessment2 = analyzer.analyze_threat(bomb_threat, "THREAT_002")
    print(f"Threat Level: {assessment2.threat_level.value}")
    print(f"Risk Score: {assessment2.risk_score:.3f}")
    print(f"Urgency: {assessment2.urgency_level.value}")
    print()
    
    # Test case 3: Suicide note
    print("=== TEST CASE 3: Suicide Ideation ===")
    suicide_note = """
    I can't take this anymore. Life is not worth living.
    I am going to end it all tonight. Goodbye everyone.
    """
    
    assessment3 = analyzer.analyze_threat(suicide_note, "THREAT_003")
    print(f"Threat Level: {assessment3.threat_level.value}")
    print(f"Risk Score: {assessment3.risk_score:.3f}")
    print(f"Suicide Risk: {assessment3.indicators.suicide_risk:.3f}")
    print()
    
    # Generate full report for death threat
    print("=== FULL THREAT ASSESSMENT REPORT ===")
    report = analyzer.generate_threat_report(assessment1)
    print(report[:1000] + "..." if len(report) > 1000 else report)
    
    # Statistics
    print("\n=== ANALYZER STATISTICS ===")
    stats = analyzer.get_statistics()
    print(f"Total Assessments: {stats['total_assessments']}")
    print(f"Average Risk Score: {stats['average_risk_score']:.3f}")
    print(f"Threat Level Distribution: {stats['threat_level_distribution']}")