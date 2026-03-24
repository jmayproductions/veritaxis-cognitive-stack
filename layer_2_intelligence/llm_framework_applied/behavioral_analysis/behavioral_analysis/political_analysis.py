"""
Political Behavior Analyzer
============================

Specialized analysis for politicians, public figures, and high-stakes public speaking.

Analyzes:
- Rhetoric and persuasion tactics
- Public vs private persona alignment
- Authenticity markers
- Deception in policy statements
- Media manipulation techniques
- Audience engagement patterns

Author: Veritaxis Framework
Date: November 4, 2025
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Dict, List, Optional, Any
import numpy as np
from uuid import uuid4


class PersuasionTactics(Enum):
    """Persuasion and rhetoric tactics"""
    ETHOS = "ethos"  # Credibility/authority appeal
    PATHOS = "pathos"  # Emotional appeal
    LOGOS = "logos"  # Logical appeal
    
    REPETITION = "repetition"  # Repeating key phrases
    ANAPHORA = "anaphora"  # Repeated beginning ("I have a dream...")
    RULE_OF_THREE = "rule_of_three"  # Three-part lists
    
    FEAR_APPEAL = "fear_appeal"  # Invoking fear
    HOPE_APPEAL = "hope_appeal"  # Invoking hope
    ANGER_APPEAL = "anger_appeal"  # Invoking anger
    PRIDE_APPEAL = "pride_appeal"  # National/group pride
    
    US_VS_THEM = "us_vs_them"  # In-group/out-group
    SCAPEGOATING = "scapegoating"  # Blaming others
    STRAWMAN = "strawman"  # Misrepresenting opponent
    FALSE_DILEMMA = "false_dilemma"  # Only two options
    
    APPEAL_TO_AUTHORITY = "appeal_to_authority"
    APPEAL_TO_TRADITION = "appeal_to_tradition"
    APPEAL_TO_POPULISM = "appeal_to_populism"  # "The people want..."
    
    DEFLECTION = "deflection"  # Avoiding question
    PIVOT = "pivot"  # Changing subject
    ATTACK_THE_MESSENGER = "attack_messenger"  # Ad hominem
    WHATABOUTISM = "whataboutism"  # "But what about..."


class RhetoricDevice(Enum):
    """Specific rhetorical devices"""
    METAPHOR = "metaphor"
    SIMILE = "simile"
    HYPERBOLE = "hyperbole"
    UNDERSTATEMENT = "understatement"
    RHETORICAL_QUESTION = "rhetorical_question"
    PARALLELISM = "parallelism"
    ALLITERATION = "alliteration"
    CONTRAST = "contrast"  # "Ask not what..."
    CLIMAX = "climax"  # Building intensity
    ANTICLIMAX = "anticlimax"  # Deflating expectation


@dataclass
class PublicSpeakingMetrics:
    """Metrics for public speaking performance"""
    speech_id: str = field(default_factory=lambda: str(uuid4()))
    speaker_id: str = ""
    timestamp: datetime = field(default_factory=datetime.now)
    
    # Delivery metrics
    speech_duration_seconds: float = 0.0
    words_per_minute: float = 0.0
    pauses_per_minute: float = 0.0
    average_pause_duration: float = 0.0
    
    # Voice quality
    pitch_variability: float = 0.0  # Monotone vs dynamic
    volume_variability: float = 0.0
    emphasis_count: int = 0  # Vocal emphasis points
    
    # Body language
    gesture_rate: float = 0.0  # Gestures per minute
    eye_contact_percentage: float = 0.0
    smile_count: int = 0
    power_poses: int = 0  # Expansive gestures
    
    # Engagement
    audience_scan_rate: float = 0.0  # Looking across audience
    pointing_gestures: int = 0
    inclusive_gestures: int = 0  # Open arms, etc.
    
    # Confidence indicators
    confident_stance_percentage: float = 0.0
    fidgeting_rate: float = 0.0
    self_soothing_behaviors: int = 0
    
    # Authenticity markers
    genuine_emotion_count: int = 0
    fake_smile_count: int = 0  # Non-Duchenne smiles
    micro_expression_conflicts: int = 0
    
    # Rhetoric
    persuasion_tactics_used: List[PersuasionTactics] = field(default_factory=list)
    rhetoric_devices_used: List[RhetoricDevice] = field(default_factory=list)
    
    # Content analysis
    policy_statements: int = 0
    concrete_proposals: int = 0
    vague_promises: int = 0
    deflections: int = 0
    question_dodges: int = 0
    
    # Deception markers (political lies)
    false_claims_detected: int = 0
    misleading_statistics: int = 0
    out_of_context_quotes: int = 0
    
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class PoliticalDeceptionPattern:
    """Specific deception pattern in political context"""
    pattern_id: str = field(default_factory=lambda: str(uuid4()))
    
    pattern_type: str = ""  # e.g., "false_statistics", "broken_promise"
    description: str = ""
    
    # Evidence
    statement: str = ""
    actual_fact: str = ""
    discrepancy: str = ""
    
    # Behavioral markers during lie
    body_language_markers: List[str] = field(default_factory=list)
    voice_markers: List[str] = field(default_factory=list)
    facial_markers: List[str] = field(default_factory=list)
    
    # Context
    topic: str = ""
    audience: str = ""
    stakes: str = ""  # low/medium/high
    
    confidence: float = 0.5
    
    metadata: Dict[str, Any] = field(default_factory=dict)


class PoliticalBehaviorAnalyzer:
    """
    Specialized analyzer for politicians and public figures
    
    Focuses on:
    - Detecting rehearsed vs authentic responses
    - Identifying persuasion tactics
    - Analyzing policy position shifts
    - Detecting question dodging
    - Evaluating public speaking effectiveness
    """
    
    def __init__(self):
        # Known political deflection phrases
        self.deflection_phrases = [
            "let me be clear",
            "the fact of the matter is",
            "what the american people want",
            "let me tell you",
            "the real question is",
            "but what about",
            "i'm glad you asked that",
            "that's a great question",
            "as i've said before",
            "we need to focus on"
        ]
        
        # Rehearsed speech markers
        self.rehearsed_markers = [
            "talking points repeated",
            "identical phrasing across speeches",
            "overly smooth delivery",
            "lack of spontaneity",
            "scripted gestures"
        ]
    
    def analyze_political_speech(
        self,
        video_data: List[Dict],
        audio_data: np.ndarray,
        transcript: str,
        speaker_id: str,
        context: Dict[str, Any]
    ) -> PublicSpeakingMetrics:
        """
        Analyze political speech for effectiveness and authenticity
        
        Args:
            video_data: Video frames with pose/face data
            audio_data: Audio waveform
            transcript: Speech text
            speaker_id: Speaker identifier
            context: Context (debate, rally, interview, etc.)
            
        Returns:
            Public speaking metrics
        """
        metrics = PublicSpeakingMetrics(speaker_id=speaker_id)
        
        # Calculate speech duration
        metrics.speech_duration_seconds = len(audio_data) / 16000  # Assume 16kHz
        
        # Analyze transcript
        words = transcript.split()
        metrics.words_per_minute = (len(words) / metrics.speech_duration_seconds) * 60 if metrics.speech_duration_seconds > 0 else 0
        
        # Detect persuasion tactics
        metrics.persuasion_tactics_used = self._detect_persuasion_tactics(transcript)
        
        # Detect rhetoric devices
        metrics.rhetoric_devices_used = self._detect_rhetoric_devices(transcript)
        
        # Analyze content quality
        metrics.policy_statements = self._count_policy_statements(transcript)
        metrics.concrete_proposals = self._count_concrete_proposals(transcript)
        metrics.vague_promises = self._count_vague_promises(transcript)
        metrics.deflections = self._count_deflections(transcript)
        
        # Analyze body language from video
        if video_data:
            metrics.gesture_rate = self._calculate_gesture_rate(video_data)
            metrics.power_poses = self._count_power_poses(video_data)
            metrics.fidgeting_rate = self._calculate_fidgeting_rate(video_data)
        
        return metrics
    
    def analyze_debate_performance(
        self,
        politician_data: Dict[str, Any],
        opponent_data: Dict[str, Any],
        questions: List[str]
    ) -> Dict[str, Any]:
        """
        Analyze politician performance in debate
        
        Args:
            politician_data: Video/audio/transcript for politician
            opponent_data: Same for opponent
            questions: List of questions asked
            
        Returns:
            Debate performance analysis
        """
        analysis = {
            'question_responses': [],
            'direct_answer_rate': 0.0,
            'attack_count': 0,
            'defense_count': 0,
            'pivot_count': 0,
            'interruption_count': 0,
            'confidence_score': 0.0,
            'authenticity_score': 0.0
        }
        
        # Analyze each question response
        for i, question in enumerate(questions):
            response = politician_data['responses'][i] if i < len(politician_data['responses']) else ""
            
            response_analysis = {
                'question': question,
                'response': response,
                'directly_answered': self._did_answer_directly(question, response),
                'deflected': self._is_deflection(response),
                'attacked_opponent': self._contains_attack(response, opponent_data.get('name', '')),
                'tactics_used': self._detect_persuasion_tactics(response)
            }
            
            analysis['question_responses'].append(response_analysis)
        
        # Calculate aggregate metrics
        direct_answers = sum(1 for r in analysis['question_responses'] if r['directly_answered'])
        analysis['direct_answer_rate'] = direct_answers / len(questions) if questions else 0
        
        analysis['attack_count'] = sum(1 for r in analysis['question_responses'] if r['attacked_opponent'])
        analysis['pivot_count'] = sum(1 for r in analysis['question_responses'] if r['deflected'])
        
        return analysis
    
    def detect_policy_flip_flop(
        self,
        historical_statements: List[Dict],
        current_statement: str,
        topic: str
    ) -> Optional[Dict]:
        """
        Detect if politician has changed position on issue
        
        Args:
            historical_statements: Previous statements on topic
            current_statement: Current statement
            topic: Issue/topic
            
        Returns:
            Flip-flop analysis if detected
        """
        # Simple semantic comparison (in production, use NLP/embeddings)
        historical_sentiment = self._analyze_policy_stance(historical_statements, topic)
        current_sentiment = self._analyze_single_stance(current_statement, topic)
        
        if historical_sentiment and current_sentiment:
            if historical_sentiment['stance'] != current_sentiment['stance']:
                return {
                    'topic': topic,
                    'original_stance': historical_sentiment['stance'],
                    'original_statements': historical_statements[:3],  # First 3
                    'current_stance': current_sentiment['stance'],
                    'current_statement': current_statement,
                    'flip_flop_severity': abs(historical_sentiment['strength'] - current_sentiment['strength']),
                    'detected_at': datetime.now()
                }
        
        return None
    
    def analyze_authenticity(
        self,
        video_data: List[Dict],
        transcript: str,
        baseline_persona: Optional[Dict] = None
    ) -> float:
        """
        Analyze how authentic politician is being (vs rehearsed/performing)
        
        Args:
            video_data: Video frames
            transcript: Speech text
            baseline_persona: Known authentic behavior baseline
            
        Returns:
            Authenticity score (0-1, higher = more authentic)
        """
        authenticity_score = 0.5  # Neutral baseline
        
        # Check for overly rehearsed speech patterns
        if self._is_overly_rehearsed(transcript):
            authenticity_score -= 0.2
        
        # Check for genuine micro-expressions
        # (In production, use MicroExpressionDetector)
        genuine_emotions = self._count_genuine_emotions(video_data)
        if genuine_emotions > 3:
            authenticity_score += 0.2
        
        # Check for natural speech disfluencies (um, uh)
        # Paradoxically, some disfluency = more authentic
        if self._has_natural_disfluencies(transcript):
            authenticity_score += 0.1
        
        # Check for spontaneous gestures vs choreographed
        spontaneous_gestures = self._count_spontaneous_gestures(video_data)
        if spontaneous_gestures > 5:
            authenticity_score += 0.15
        
        return max(0.0, min(1.0, authenticity_score))
    
    def _detect_persuasion_tactics(self, text: str) -> List[PersuasionTactics]:
        """Detect persuasion tactics in speech"""
        tactics = []
        text_lower = text.lower()
        
        # Detect emotional appeals
        fear_words = ['danger', 'threat', 'crisis', 'disaster', 'catastrophe', 'destroy']
        if any(word in text_lower for word in fear_words):
            tactics.append(PersuasionTactics.FEAR_APPEAL)
        
        hope_words = ['hope', 'future', 'better', 'tomorrow', 'opportunity', 'prosperity']
        if any(word in text_lower for word in hope_words):
            tactics.append(PersuasionTactics.HOPE_APPEAL)
        
        # Detect us vs them
        us_them_phrases = ['they want', 'our values', 'our way of life', 'the elite', 'the establishment']
        if any(phrase in text_lower for phrase in us_them_phrases):
            tactics.append(PersuasionTactics.US_VS_THEM)
        
        # Detect deflection phrases
        if any(phrase in text_lower for phrase in self.deflection_phrases):
            tactics.append(PersuasionTactics.DEFLECTION)
        
        # Detect whataboutism
        if 'but what about' in text_lower or 'what about' in text_lower:
            tactics.append(PersuasionTactics.WHATABOUTISM)
        
        # Detect appeal to populism
        populist_phrases = ['the people', 'ordinary americans', 'working families', 'the forgotten']
        if any(phrase in text_lower for phrase in populist_phrases):
            tactics.append(PersuasionTactics.APPEAL_TO_POPULISM)
        
        return tactics
    
    def _detect_rhetoric_devices(self, text: str) -> List[RhetoricDevice]:
        """Detect rhetorical devices"""
        devices = []
        
        # Detect rhetorical questions
        if '?' in text:
            devices.append(RhetoricDevice.RHETORICAL_QUESTION)
        
        # Detect hyperbole
        hyperbole_words = ['always', 'never', 'everyone', 'nobody', 'greatest', 'worst', 'tremendous']
        if any(word in text.lower() for word in hyperbole_words):
            devices.append(RhetoricDevice.HYPERBOLE)
        
        # Detect repetition (simple check)
        words = text.lower().split()
        word_counts = {}
        for word in words:
            if len(word) > 4:  # Only significant words
                word_counts[word] = word_counts.get(word, 0) + 1
        
        if any(count > 3 for count in word_counts.values()):
            devices.append(RhetoricDevice.METAPHOR)  # Placeholder for repetition
        
        return devices
    
    def _count_policy_statements(self, text: str) -> int:
        """Count concrete policy statements"""
        policy_keywords = ['will', 'plan to', 'propose', 'implement', 'legislation', 'bill', 'law']
        return sum(text.lower().count(keyword) for keyword in policy_keywords)
    
    def _count_concrete_proposals(self, text: str) -> int:
        """Count specific, concrete proposals"""
        # Look for numbers and specific actions
        has_numbers = any(char.isdigit() for char in text)
        has_specifics = any(word in text.lower() for word in ['percent', 'dollar', 'billion', 'million', 'year'])
        
        return 1 if (has_numbers and has_specifics) else 0
    
    def _count_vague_promises(self, text: str) -> int:
        """Count vague, non-specific promises"""
        vague_phrases = ['we will work on', 'looking into', 'considering', 'exploring options',
                        'better', 'stronger', 'great again', 'believe me']
        return sum(text.lower().count(phrase) for phrase in vague_phrases)
    
    def _count_deflections(self, text: str) -> int:
        """Count deflections/question dodges"""
        return sum(text.lower().count(phrase) for phrase in self.deflection_phrases)
    
    def _did_answer_directly(self, question: str, response: str) -> bool:
        """Check if response directly addresses question"""
        # Simple heuristic - in production, use NLP
        question_keywords = set(question.lower().split())
        response_keywords = set(response.lower().split())
        
        overlap = len(question_keywords & response_keywords)
        return overlap >= 3  # At least 3 shared keywords
    
    def _is_deflection(self, response: str) -> bool:
        """Check if response is a deflection"""
        return any(phrase in response.lower() for phrase in self.deflection_phrases)
    
    def _contains_attack(self, response: str, opponent_name: str) -> bool:
        """Check if response attacks opponent"""
        if opponent_name and opponent_name.lower() in response.lower():
            attack_words = ['wrong', 'failed', 'disaster', 'terrible', 'weak', 'incompetent']
            return any(word in response.lower() for word in attack_words)
        return False
    
    def _analyze_policy_stance(self, statements: List[Dict], topic: str) -> Optional[Dict]:
        """Analyze historical policy stance"""
        # Placeholder - in production, use NLP sentiment/stance detection
        if not statements:
            return None
        
        return {
            'stance': 'for',  # or 'against', 'neutral'
            'strength': 0.8,  # 0-1
            'consistency': 0.9  # How consistent across statements
        }
    
    def _analyze_single_stance(self, statement: str, topic: str) -> Optional[Dict]:
        """Analyze single statement stance"""
        # Placeholder
        return {
            'stance': 'for',
            'strength': 0.7
        }
    
    def _is_overly_rehearsed(self, text: str) -> bool:
        """Check if speech is overly rehearsed/scripted"""
        # Check for perfect grammar, no disfluencies
        disfluencies = ['um', 'uh', 'like', 'you know']
        has_disfluency = any(word in text.lower() for word in disfluencies)
        
        return not has_disfluency  # No disfluencies = might be rehearsed
    
    def _has_natural_disfluencies(self, text: str) -> bool:
        """Check for natural speech disfluencies"""
        disfluencies = ['um', 'uh', 'like', 'you know', 'i mean']
        count = sum(text.lower().count(word) for word in disfluencies)
        return 1 <= count <= 5  # Natural range
    
    def _count_genuine_emotions(self, video_data: List[Dict]) -> int:
        """Count genuine emotional expressions"""
        # Placeholder - use MicroExpressionDetector in production
        return len(video_data) // 100  # Rough estimate
    
    def _count_spontaneous_gestures(self, video_data: List[Dict]) -> int:
        """Count spontaneous (non-choreographed) gestures"""
        # Placeholder
        return len(video_data) // 50
    
    def _calculate_gesture_rate(self, video_data: List[Dict]) -> float:
        """Calculate gestures per minute"""
        # Placeholder
        duration_minutes = len(video_data) / 30 / 60  # Assume 30 fps
        return 5.0 if duration_minutes > 0 else 0.0  # Estimate
    
    def _count_power_poses(self, video_data: List[Dict]) -> int:
        """Count expansive, confident poses"""
        # Placeholder
        return len(video_data) // 200
    
    def _calculate_fidgeting_rate(self, video_data: List[Dict]) -> float:
        """Calculate fidgeting per minute"""
        # Placeholder
        duration_minutes = len(video_data) / 30 / 60
        return 2.0 if duration_minutes > 0 else 0.0


class RhetoricAnalyzer:
    """Analyzes rhetorical effectiveness and persuasion"""
    
    def analyze_speech_effectiveness(
        self,
        transcript: str,
        audience_type: str,
        delivery_metrics: PublicSpeakingMetrics
    ) -> Dict[str, Any]:
        """
        Analyze how effective speech is likely to be
        
        Args:
            transcript: Speech text
            audience_type: Type of audience (partisan, neutral, hostile)
            delivery_metrics: How speech was delivered
            
        Returns:
            Effectiveness analysis
        """
        effectiveness = {
            'persuasion_score': 0.5,
            'memorability_score': 0.5,
            'credibility_score': 0.5,
            'emotional_impact': 0.5,
            'strengths': [],
            'weaknesses': []
        }
        
        # Analyze persuasion tactics
        if len(delivery_metrics.persuasion_tactics_used) > 3:
            effectiveness['persuasion_score'] += 0.2
            effectiveness['strengths'].append("Multiple persuasion tactics employed")
        
        # Analyze rhetoric devices
        if len(delivery_metrics.rhetoric_devices_used) > 2:
            effectiveness['memorability_score'] += 0.2
            effectiveness['strengths'].append("Effective rhetorical devices")
        
        # Analyze delivery
        if delivery_metrics.confident_stance_percentage > 0.7:
            effectiveness['credibility_score'] += 0.2
            effectiveness['strengths'].append("Confident delivery")
        
        if delivery_metrics.fidgeting_rate > 5:
            effectiveness['credibility_score'] -= 0.2
            effectiveness['weaknesses'].append("Excessive fidgeting")
        
        # Analyze content specificity
        if delivery_metrics.concrete_proposals > delivery_metrics.vague_promises:
            effectiveness['credibility_score'] += 0.15
            effectiveness['strengths'].append("Concrete proposals over vague promises")
        
        return effectiveness
