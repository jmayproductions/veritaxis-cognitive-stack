"""
Intent Classification

Detect query intent using pattern matching and heuristics.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional, Tuple
from enum import Enum
import re


class IntentType(Enum):
    """Detailed intent types"""
    # Information seeking
    FACT_SEEKING = "fact_seeking"
    DEFINITION = "definition"
    EXPLANATION = "explanation"
    
    # Action oriented
    HOW_TO = "how_to"
    TROUBLESHOOTING = "troubleshooting"
    
    # Analysis
    COMPARISON = "comparison"
    EVALUATION = "evaluation"
    OPINION = "opinion"
    
    # Navigation
    LIST = "list"
    EXAMPLE = "example"
    NAVIGATION = "navigation"
    
    # Other
    UNKNOWN = "unknown"


@dataclass
class IntentConfidence:
    """Intent with confidence score"""
    intent: IntentType
    confidence: float
    matched_patterns: List[str] = field(default_factory=list)


@dataclass
class Intent:
    """Single intent detection result"""
    primary_intent: IntentType
    confidence: float
    alternative_intents: List[IntentConfidence] = field(default_factory=list)
    
    def __str__(self) -> str:
        return f"{self.primary_intent.value} ({self.confidence:.1%})"


@dataclass
class MultiIntentResult:
    """Result for multi-intent queries"""
    intents: List[IntentConfidence]
    is_multi_intent: bool
    
    @property
    def primary(self) -> IntentConfidence:
        """Get primary intent"""
        return max(self.intents, key=lambda x: x.confidence)


class IntentClassifier:
    """
    Classify query intent using pattern matching.
    
    Uses keyword patterns and linguistic structures to detect intent.
    
    Example:
        classifier = IntentClassifier()
        
        result = classifier.classify("How do I configure Nginx?")
        print(result.primary_intent)  # HOW_TO
        
        result = classifier.classify("What is the difference between X and Y?")
        print(result.primary_intent)  # COMPARISON
    """
    
    def __init__(self):
        """Initialize intent classifier"""
        self.patterns = self._build_patterns()
    
    def _build_patterns(self) -> Dict[IntentType, List[Tuple[re.Pattern, float]]]:
        """Build intent detection patterns"""
        return {
            IntentType.HOW_TO: [
                (re.compile(r'\bhow\s+(do|can|to)\b', re.I), 0.9),
                (re.compile(r'\bsteps?\s+to\b', re.I), 0.8),
                (re.compile(r'\bguide\s+(to|for)\b', re.I), 0.7),
                (re.compile(r'\btutorial\b', re.I), 0.7),
                (re.compile(r'\binstall|configure|setup\b', re.I), 0.6),
            ],
            
            IntentType.DEFINITION: [
                (re.compile(r'\bwhat\s+is\b', re.I), 0.9),
                (re.compile(r'\bdefin(e|ition)\b', re.I), 0.9),
                (re.compile(r'\bmeaning\s+of\b', re.I), 0.8),
                (re.compile(r'\bexplain\s+what\b', re.I), 0.8),
            ],
            
            IntentType.EXPLANATION: [
                (re.compile(r'\bwhy\s+(does|is|do)\b', re.I), 0.9),
                (re.compile(r'\bexplain\s+why\b', re.I), 0.9),
                (re.compile(r'\breason\s+(for|why)\b', re.I), 0.8),
                (re.compile(r'\bcause\s+of\b', re.I), 0.7),
            ],
            
            IntentType.COMPARISON: [
                (re.compile(r'\b(vs|versus|compared\s+to)\b', re.I), 0.95),
                (re.compile(r'\bdifferen(ce|t)\s+between\b', re.I), 0.9),
                (re.compile(r'\bbetter\s+than\b', re.I), 0.8),
                (re.compile(r'\bcompare\b', re.I), 0.8),
                (re.compile(r'\bwhich\s+is\s+(better|faster|more)\b', re.I), 0.7),
            ],
            
            IntentType.TROUBLESHOOTING: [
                (re.compile(r"\b(doesn't|does\s+not|won't|will\s+not)\s+work\b", re.I), 0.95),
                (re.compile(r'\berror|exception|bug|issue|problem\b', re.I), 0.8),
                (re.compile(r'\bfix|solve|resolve\b', re.I), 0.7),
                (re.compile(r'\bnot\s+working\b', re.I), 0.9),
                (re.compile(r'\bfail(ed|ing|s)?\b', re.I), 0.8),
            ],
            
            IntentType.LIST: [
                (re.compile(r'\blist\s+(all|of)\b', re.I), 0.9),
                (re.compile(r'\bshow\s+me\s+(all|every)\b', re.I), 0.8),
                (re.compile(r'\bwhat\s+are\s+(all|the)\b', re.I), 0.7),
                (re.compile(r'\benumerate\b', re.I), 0.8),
            ],
            
            IntentType.EXAMPLE: [
                (re.compile(r'\bexample\b', re.I), 0.9),
                (re.compile(r'\bsample\b', re.I), 0.8),
                (re.compile(r'\bshow\s+me\s+(a|an|some)\b', re.I), 0.7),
                (re.compile(r'\bdemonstrat(e|ion)\b', re.I), 0.7),
            ],
            
            IntentType.EVALUATION: [
                (re.compile(r'\b(should|would)\s+I\s+(use|choose)\b', re.I), 0.8),
                (re.compile(r'\bbest\s+(way|practice|approach)\b', re.I), 0.8),
                (re.compile(r'\brecommend(ed|ation)?\b', re.I), 0.7),
                (re.compile(r'\badvantages?\b', re.I), 0.6),
            ],
            
            IntentType.OPINION: [
                (re.compile(r'\b(is|are)\s+\w+\s+good\b', re.I), 0.8),
                (re.compile(r'\bworth\s+(it|using)\b', re.I), 0.7),
                (re.compile(r'\bopinion\b', re.I), 0.9),
                (re.compile(r'\bthoughts?\s+on\b', re.I), 0.7),
            ],
            
            IntentType.FACT_SEEKING: [
                (re.compile(r'\bwhen\s+(did|was|were)\b', re.I), 0.8),
                (re.compile(r'\bwhere\s+(is|are|was)\b', re.I), 0.8),
                (re.compile(r'\bwho\s+(is|are|was)\b', re.I), 0.8),
                (re.compile(r'\bwhich\s+\w+\s+(is|are)\b', re.I), 0.7),
            ],
        }
    
    def classify(self, query: str) -> Intent:
        """
        Classify query intent.
        
        Args:
            query: Query string
            
        Returns:
            Intent classification result
        """
        # Score each intent
        scores: Dict[IntentType, List[Tuple[str, float]]] = {}
        
        for intent_type, patterns in self.patterns.items():
            matched = []
            for pattern, confidence in patterns:
                if pattern.search(query):
                    matched.append((pattern.pattern, confidence))
            
            if matched:
                scores[intent_type] = matched
        
        # No matches = unknown
        if not scores:
            return Intent(
                primary_intent=IntentType.UNKNOWN,
                confidence=0.0
            )
        
        # Calculate aggregate scores
        intent_confidences = []
        for intent_type, matches in scores.items():
            # Take max confidence from matched patterns
            max_conf = max(conf for _, conf in matches)
            # Bonus for multiple pattern matches
            bonus = min(0.1 * (len(matches) - 1), 0.2)
            total_conf = min(max_conf + bonus, 1.0)
            
            matched_patterns = [pattern for pattern, _ in matches]
            intent_confidences.append(
                IntentConfidence(
                    intent=intent_type,
                    confidence=total_conf,
                    matched_patterns=matched_patterns
                )
            )
        
        # Sort by confidence
        intent_confidences.sort(key=lambda x: x.confidence, reverse=True)
        
        primary = intent_confidences[0]
        alternatives = intent_confidences[1:] if len(intent_confidences) > 1 else []
        
        return Intent(
            primary_intent=primary.intent,
            confidence=primary.confidence,
            alternative_intents=alternatives
        )
    
    def classify_multi_intent(self, query: str, threshold: float = 0.5) -> MultiIntentResult:
        """
        Detect multiple intents in a query.
        
        Args:
            query: Query string
            threshold: Minimum confidence for secondary intents
            
        Returns:
            Multi-intent detection result
        """
        result = self.classify(query)
        
        # Collect all intents above threshold
        all_intents = [
            IntentConfidence(
                intent=result.primary_intent,
                confidence=result.confidence,
                matched_patterns=[]
            )
        ]
        
        for alt in result.alternative_intents:
            if alt.confidence >= threshold:
                all_intents.append(alt)
        
        return MultiIntentResult(
            intents=all_intents,
            is_multi_intent=len(all_intents) > 1
        )
    
    def get_intent_keywords(self, intent: IntentType) -> List[str]:
        """Get keywords associated with an intent"""
        if intent not in self.patterns:
            return []
        
        keywords = []
        for pattern, _ in self.patterns[intent]:
            # Extract keywords from pattern
            # This is simplified - real implementation would parse regex
            pattern_str = pattern.pattern.lower()
            pattern_str = re.sub(r'[^a-z\s]', ' ', pattern_str)
            words = pattern_str.split()
            keywords.extend(w for w in words if len(w) > 2)
        
        return list(set(keywords))
