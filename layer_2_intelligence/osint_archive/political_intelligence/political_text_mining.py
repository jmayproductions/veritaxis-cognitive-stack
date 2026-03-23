"""
Political Text Mining Module
Based on: Urdinez F. "R for Political Data Science" Ch 13 (Quantitative Analysis of Political Texts)

Analyzes political texts for intelligence extraction:
- Political discourse analysis
- Speech analysis and rhetorical patterns
- Policy document analysis
- Political framing detection
- Rhetoric pattern detection
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import List, Dict, Optional, Set


class TextType(Enum):
    """Types of political texts"""
    SPEECH = "speech"
    POLICY_DOCUMENT = "policy_document"
    PRESS_RELEASE = "press_release"
    DEBATE_TRANSCRIPT = "debate_transcript"
    LEGISLATIVE_TEXT = "legislative_text"
    CAMPAIGN_MATERIAL = "campaign_material"


class RhetoricalDevice(Enum):
    """Common rhetorical devices"""
    REPETITION = "repetition"
    METAPHOR = "metaphor"
    APPEAL_TO_EMOTION = "appeal_to_emotion"
    APPEAL_TO_AUTHORITY = "appeal_to_authority"
    FEAR_MONGERING = "fear_mongering"
    SCAPEGOATING = "scapegoating"
    US_VS_THEM = "us_vs_them"
    LOADED_LANGUAGE = "loaded_language"


@dataclass
class SpeechAnalysis:
    """
    Analysis of a political speech
    Based on Urdinez Ch 13 (Quantitative Analysis of Political Texts)
    """
    speech_id: str
    speaker: str
    title: str
    date: datetime
    full_text: str
    
    # Basic metrics
    word_count: int = 0
    unique_words: int = 0
    readability_score: float = 0.0  # Flesch-Kincaid or similar
    
    # Content analysis
    key_themes: List[str] = field(default_factory=list)
    policy_mentions: Dict[str, int] = field(default_factory=dict)  # policy area -> mentions
    named_entities: List[Dict[str, str]] = field(default_factory=list)  # NER results
    
    # Rhetorical analysis
    rhetorical_devices_used: Dict[RhetoricalDevice, int] = field(default_factory=dict)
    emotional_appeals: List[str] = field(default_factory=list)
    target_audiences: List[str] = field(default_factory=list)
    
    # Sentiment/tone
    overall_tone: str = "neutral"  # positive, negative, neutral, aggressive, conciliatory
    sentiment_score: float = 0.0  # -1 to +1
    
    # Comparative analysis
    similarity_to_previous_speeches: float = 0.0  # 0-1
    talking_points_matched: List[str] = field(default_factory=list)
    
    def calculate_lexical_diversity(self) -> float:
        """Calculate type-token ratio (lexical diversity)"""
        if self.word_count > 0:
            return self.unique_words / self.word_count
        return 0.0


@dataclass
class PolicyDocumentAnalysis:
    """Analysis of policy documents"""
    document_id: str
    title: str
    issuing_body: str
    date_issued: datetime
    
    # Document characteristics
    page_count: int = 0
    policy_area: str = ""
    document_type: str = ""  # White Paper, Proposal, Implementation Plan
    
    # Content analysis
    executive_summary: str = ""
    key_provisions: List[str] = field(default_factory=list)
    affected_stakeholders: List[str] = field(default_factory=list)
    
    # Financial analysis
    estimated_cost: Optional[float] = None
    funding_sources: List[str] = field(default_factory=list)
    
    # Political analysis
    partisan_leaning: str = "neutral"  # left, center, right, neutral
    political_feasibility: float = 0.0  # 0-1 score
    opposition_points: List[str] = field(default_factory=list)
    
    # Impact assessment
    projected_beneficiaries: int = 0
    geographic_scope: str = ""
    implementation_timeline: str = ""


@dataclass
class PoliticalFramingAnalysis:
    """
    Analyzes how political issues are framed in texts
    Critical for understanding messaging strategies
    """
    issue: str
    text_source: str
    author: str
    
    # Framing elements
    problem_definition: str = ""  # How is the issue defined?
    causal_attribution: str = ""  # Who/what is blamed?
    moral_evaluation: str = ""  # Moral judgment implicit in framing
    solution_proposed: str = ""  # What remedy is suggested?
    
    # Frame type classification
    frame_type: str = ""  # economic, moral, conflict, human_interest, etc.
    
    # Framing devices
    metaphors_used: List[str] = field(default_factory=list)
    exemplars: List[str] = field(default_factory=list)  # Specific examples used
    catchphrases: List[str] = field(default_factory=list)
    
    # Strategic analysis
    intended_audience: str = ""
    counter_frames: List[str] = field(default_factory=list)  # Opposing framings


@dataclass
class RhetoricPatternDetector:
    """Detects rhetorical patterns across multiple texts"""
    politician_id: str
    analyzed_texts: List[str] = field(default_factory=list)  # Text IDs
    
    # Pattern detection
    signature_phrases: List[str] = field(default_factory=list)  # Frequently repeated phrases
    preferred_rhetorical_devices: List[RhetoricalDevice] = field(default_factory=list)
    common_themes: List[str] = field(default_factory=list)
    
    # Messaging consistency
    message_consistency_score: float = 0.0  # 0-1, how consistent messaging is
    evolution_over_time: Dict[str, List[str]] = field(default_factory=dict)  # date -> themes
    
    # Audience targeting
    audience_adaptation: Dict[str, List[str]] = field(default_factory=dict)  # audience -> themes
    
    # Comparison with peers
    rhetorical_similarity_to_peers: Dict[str, float] = field(default_factory=dict)  # peer_id -> similarity


@dataclass
class PoliticalDiscourseAnalysis:
    """
    High-level discourse analysis across multiple actors and texts
    """
    discourse_id: str
    topic: str
    time_period_start: datetime
    time_period_end: datetime
    
    # Participants
    actors_involved: List[str] = field(default_factory=list)
    texts_analyzed: List[str] = field(default_factory=list)
    
    # Discourse characteristics
    dominant_frames: List[Dict[str, any]] = field(default_factory=list)
    competing_narratives: Dict[str, List[str]] = field(default_factory=dict)  # actor -> narrative
    polarization_level: float = 0.0  # 0-1, how polarized the discourse
    
    # Evolution
    frame_shifts_over_time: List[Dict] = field(default_factory=list)
    consensus_points: List[str] = field(default_factory=list)
    conflict_points: List[str] = field(default_factory=list)
    
    # External influences
    media_influence: Dict[str, int] = field(default_factory=dict)  # media_outlet -> mentions
    public_opinion_correlation: float = 0.0  # Correlation with polling


class PoliticalTextAnalyzer:
    """
    Main analyzer for political text intelligence
    Based on Urdinez Ch 13 (Quantitative Analysis of Political Texts)
    """
    
    def __init__(self):
        self.speeches: Dict[str, SpeechAnalysis] = {}
        self.policy_documents: Dict[str, PolicyDocumentAnalysis] = {}
        self.framing_analyses: Dict[str, PoliticalFramingAnalysis] = {}
        self.rhetoric_patterns: Dict[str, RhetoricPatternDetector] = {}
        self.discourse_analyses: Dict[str, PoliticalDiscourseAnalysis] = {}
    
    def analyze_speech(self, speech_id: str, speaker: str, title: str, 
                      date: datetime, text: str) -> SpeechAnalysis:
        """
        Comprehensive speech analysis
        Based on Urdinez Ch 13
        """
        # Basic text processing
        words = text.lower().split()
        word_count = len(words)
        unique_words = len(set(words))
        
        # Simplified analysis (real implementation would use NLP libraries)
        analysis = SpeechAnalysis(
            speech_id=speech_id,
            speaker=speaker,
            title=title,
            date=date,
            full_text=text,
            word_count=word_count,
            unique_words=unique_words,
            readability_score=self._calculate_readability(text),
            key_themes=self._extract_themes(text),
            rhetorical_devices_used=self._detect_rhetoric(text),
            overall_tone=self._analyze_tone(text)
        )
        
        self.speeches[speech_id] = analysis
        return analysis
    
    def _calculate_readability(self, text: str) -> float:
        """Calculate readability score (simplified Flesch-Kincaid)"""
        words = text.split()
        sentences = text.count('.') + text.count('!') + text.count('?')
        
        if sentences == 0 or len(words) == 0:
            return 0.0
        
        avg_words_per_sentence = len(words) / sentences
        # Simplified - real implementation would count syllables
        avg_syllables_per_word = 1.5  # Placeholder
        
        score = 206.835 - (1.015 * avg_words_per_sentence) - (84.6 * avg_syllables_per_word)
        return max(0.0, min(100.0, score))
    
    def _extract_themes(self, text: str) -> List[str]:
        """Extract key themes from text (simplified)"""
        # In real implementation, would use topic modeling or keyword extraction
        theme_keywords = {
            'economy': ['economy', 'jobs', 'economic', 'employment', 'growth'],
            'healthcare': ['healthcare', 'health', 'medical', 'insurance', 'medicare'],
            'security': ['security', 'defense', 'military', 'terrorism', 'safety'],
            'education': ['education', 'schools', 'students', 'teachers', 'college'],
            'environment': ['environment', 'climate', 'energy', 'pollution', 'green']
        }
        
        text_lower = text.lower()
        themes = []
        
        for theme, keywords in theme_keywords.items():
            if any(kw in text_lower for kw in keywords):
                themes.append(theme)
        
        return themes
    
    def _detect_rhetoric(self, text: str) -> Dict[RhetoricalDevice, int]:
        """Detect rhetorical devices (simplified)"""
        rhetoric_counts = {}
        text_lower = text.lower()
        
        # Simple heuristics (real implementation would use sophisticated NLP)
        
        # Repetition detection (very simplified)
        words = text_lower.split()
        word_freq = {}
        for word in words:
            if len(word) > 4:  # Only meaningful words
                word_freq[word] = word_freq.get(word, 0) + 1
        
        repeated_words = sum(1 for count in word_freq.values() if count >= 3)
        if repeated_words > 0:
            rhetoric_counts[RhetoricalDevice.REPETITION] = repeated_words
        
        # Fear-based language
        fear_words = ['danger', 'threat', 'crisis', 'disaster', 'catastrophe']
        fear_count = sum(text_lower.count(word) for word in fear_words)
        if fear_count > 0:
            rhetoric_counts[RhetoricalDevice.FEAR_MONGERING] = fear_count
        
        # Us vs them language
        us_them_words = ['we', 'us', 'our', 'they', 'them', 'their', 'enemy', 'opponent']
        if any(word in text_lower for word in us_them_words):
            rhetoric_counts[RhetoricalDevice.US_VS_THEM] = 1
        
        return rhetoric_counts
    
    def _analyze_tone(self, text: str) -> str:
        """Analyze overall tone (simplified)"""
        text_lower = text.lower()
        
        # Count positive and negative words (simplified)
        positive_words = ['great', 'excellent', 'success', 'progress', 'opportunity']
        negative_words = ['failed', 'disaster', 'crisis', 'wrong', 'terrible']
        
        pos_count = sum(text_lower.count(word) for word in positive_words)
        neg_count = sum(text_lower.count(word) for word in negative_words)
        
        if pos_count > neg_count * 1.5:
            return "positive"
        elif neg_count > pos_count * 1.5:
            return "negative"
        elif neg_count > pos_count:
            return "critical"
        else:
            return "neutral"
    
    def compare_speeches(self, speech_id_1: str, speech_id_2: str) -> Dict[str, any]:
        """Compare two speeches for similarity and differences"""
        speech_1 = self.speeches.get(speech_id_1)
        speech_2 = self.speeches.get(speech_id_2)
        
        if not speech_1 or not speech_2:
            return {}
        
        # Calculate theme overlap
        themes_1 = set(speech_1.key_themes)
        themes_2 = set(speech_2.key_themes)
        theme_overlap = len(themes_1 & themes_2) / max(len(themes_1 | themes_2), 1)
        
        comparison = {
            'speech_1': speech_1.title,
            'speech_2': speech_2.title,
            'theme_similarity': f'{theme_overlap * 100:.1f}%',
            'shared_themes': list(themes_1 & themes_2),
            'unique_to_speech_1': list(themes_1 - themes_2),
            'unique_to_speech_2': list(themes_2 - themes_1),
            'tone_match': speech_1.overall_tone == speech_2.overall_tone,
            'readability_diff': abs(speech_1.readability_score - speech_2.readability_score)
        }
        
        return comparison
    
    def analyze_framing(self, issue: str, text: str, author: str) -> PoliticalFramingAnalysis:
        """
        Analyze how an issue is framed in a text
        Critical for understanding political messaging
        """
        # Simplified framing analysis
        framing = PoliticalFramingAnalysis(
            issue=issue,
            text_source=text[:100] + "...",
            author=author
        )
        
        # Extract framing elements (would use NLP in real implementation)
        text_lower = text.lower()
        
        # Detect frame type based on keywords
        if any(word in text_lower for word in ['cost', 'budget', 'economic', 'financial']):
            framing.frame_type = 'economic'
        elif any(word in text_lower for word in ['right', 'wrong', 'moral', 'ethical']):
            framing.frame_type = 'moral'
        elif any(word in text_lower for word in ['fight', 'battle', 'conflict', 'vs']):
            framing.frame_type = 'conflict'
        else:
            framing.frame_type = 'neutral'
        
        self.framing_analyses[f"{author}_{issue}"] = framing
        return framing
    
    def detect_politician_rhetoric_pattern(self, politician_id: str) -> RhetoricPatternDetector:
        """
        Detect rhetorical patterns for a politician across all their texts
        """
        # Get all speeches by this politician
        politician_speeches = [
            speech for speech in self.speeches.values()
            if speech.speaker == politician_id
        ]
        
        if not politician_speeches:
            return RhetoricPatternDetector(politician_id=politician_id)
        
        # Aggregate themes
        all_themes = []
        for speech in politician_speeches:
            all_themes.extend(speech.key_themes)
        
        theme_freq = {}
        for theme in all_themes:
            theme_freq[theme] = theme_freq.get(theme, 0) + 1
        
        common_themes = [theme for theme, count in theme_freq.items() 
                        if count >= len(politician_speeches) / 2]
        
        # Aggregate rhetorical devices
        all_devices = []
        for speech in politician_speeches:
            all_devices.extend(speech.rhetorical_devices_used.keys())
        
        pattern = RhetoricPatternDetector(
            politician_id=politician_id,
            analyzed_texts=[s.speech_id for s in politician_speeches],
            common_themes=common_themes,
            preferred_rhetorical_devices=list(set(all_devices))
        )
        
        self.rhetoric_patterns[politician_id] = pattern
        return pattern
    
    def generate_text_intelligence_report(self, politician_id: str) -> Dict[str, any]:
        """Generate comprehensive text analysis intelligence report"""
        politician_speeches = [
            speech for speech in self.speeches.values()
            if speech.speaker == politician_id
        ]
        
        if not politician_speeches:
            return {'error': 'No speeches found for politician'}
        
        # Get rhetoric pattern if available
        pattern = self.rhetoric_patterns.get(politician_id)
        
        # Calculate aggregate metrics
        avg_readability = sum(s.readability_score for s in politician_speeches) / len(politician_speeches)
        
        # Most common themes
        all_themes = []
        for speech in politician_speeches:
            all_themes.extend(speech.key_themes)
        
        theme_freq = {}
        for theme in all_themes:
            theme_freq[theme] = theme_freq.get(theme, 0) + 1
        
        top_themes = sorted(theme_freq.items(), key=lambda x: x[1], reverse=True)[:5]
        
        report = {
            'politician_id': politician_id,
            'speeches_analyzed': len(politician_speeches),
            'average_readability': f'{avg_readability:.1f}',
            'top_themes': [{'theme': theme, 'mentions': count} for theme, count in top_themes],
            'rhetorical_signature': pattern.preferred_rhetorical_devices if pattern else [],
            'message_consistency': pattern.message_consistency_score if pattern else 0.0,
            'recent_speeches': [
                {
                    'title': s.title,
                    'date': s.date.strftime('%Y-%m-%d'),
                    'tone': s.overall_tone,
                    'themes': s.key_themes
                }
                for s in sorted(politician_speeches, key=lambda x: x.date, reverse=True)[:5]
            ]
        }
        
        return report


# Sample data for demonstration
def create_sample_text_analysis() -> PoliticalTextAnalyzer:
    """Create sample political text analysis"""
    analyzer = PoliticalTextAnalyzer()
    
    # Sample speech 1
    speech_text_1 = """
    My fellow citizens, we stand at a crossroads. Our economy faces unprecedented challenges,
    but also tremendous opportunities. We must invest in our future - in jobs, in education,
    in infrastructure. The time for action is now. Together, we can build a stronger, more
    prosperous nation for all Americans. We cannot afford to wait. The crisis demands bold
    leadership and decisive action. Our children deserve better. Our future depends on the
    choices we make today.
    """
    
    analyzer.analyze_speech(
        speech_id="SPEECH_001",
        speaker="POL_SMITH",
        title="State of the Economy Address",
        date=datetime(2024, 3, 15),
        text=speech_text_1
    )
    
    # Sample speech 2
    speech_text_2 = """
    Healthcare is a right, not a privilege. Every American deserves access to quality,
    affordable healthcare. We have made progress, but our work is not done. Too many families
    still struggle with medical bills. Too many cannot afford their prescriptions. We must
    do better. We must ensure that no one has to choose between their health and their
    financial security. This is our moral obligation.
    """
    
    analyzer.analyze_speech(
        speech_id="SPEECH_002",
        speaker="POL_SMITH",
        title="Healthcare Reform Speech",
        date=datetime(2024, 5, 20),
        text=speech_text_2
    )
    
    # Detect rhetoric pattern
    analyzer.detect_politician_rhetoric_pattern("POL_SMITH")
    
    # Create policy document
    policy_doc = PolicyDocumentAnalysis(
        document_id="POL_DOC_001",
        title="Comprehensive Infrastructure Investment Plan",
        issuing_body="Senate Infrastructure Committee",
        date_issued=datetime(2024, 4, 1),
        page_count=127,
        policy_area="Infrastructure",
        document_type="Legislative Proposal",
        key_provisions=[
            "$300B for road and bridge repair",
            "$150B for public transportation",
            "$100B for broadband expansion",
            "$50B for water infrastructure"
        ],
        estimated_cost=600_000_000_000.0,
        partisan_leaning="bipartisan",
        political_feasibility=0.72
    )
    
    analyzer.policy_documents["POL_DOC_001"] = policy_doc
    
    return analyzer
