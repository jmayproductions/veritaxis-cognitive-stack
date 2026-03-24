"""
Entropy Calculator Module
========================

Implements the FLX entropy engine from Veritaxis NPRS system.
Calculates narrative entropy through fallacy density, structure analysis, and emotional indicators.
"""

from typing import Any, Dict, List, Optional, Tuple
import re
import math
from collections import Counter
from ..base_module import BaseModule

class EntropyCalculatorModule(BaseModule):
    """FLX entropy engine for narrative analysis"""
    
    def __init__(self):
        super().__init__(
            name="entropy_calculator",
            version="1.0.0",
            category="narrative"
        )
        self.description = "FLX entropy engine for measuring narrative chaos and manipulation"
        self.required_inputs = ["text"]
        self.dependencies = []
        self.tags = ["entropy", "flx", "fallacy", "narrative-analysis", "manipulation-detection"]
        
        # Fallacy pattern definitions from Veritaxis documentation
        self.fallacy_patterns = {
            "ad_hominem": {
                "patterns": [
                    r'\b(you are|he is|she is)\s+(stupid|wrong|lying|ignorant|an idiot)\b',
                    r'\b(idiot|moron|fool|loser|dummy)\b',
                    r'\btypical\s+(liberal|conservative|democrat|republican)\b',
                    r'\bonly\s+(idiots|fools|morons)\s+would\b'
                ],
                "weight": 1.5,
                "entropy_factor": 0.8
            },
            "deflection": {
                "patterns": [
                    r'\bwhat about\b',
                    r'\bbut (what about|they|you|he|she)\b',
                    r'\bthat\'s not the point\b',
                    r'\blet\'s talk about\b.*instead\b',
                    r'\byou\'re changing the subject\b'
                ],
                "weight": 1.2,
                "entropy_factor": 0.6
            },
            "strawman": {
                "patterns": [
                    r'\bso you\'re saying\b',
                    r'\byou think that\b',
                    r'\byour position is\b',
                    r'\bwhat you\'re really saying\b',
                    r'\byou believe\b.*\bthat\b'
                ],
                "weight": 1.8,
                "entropy_factor": 0.9
            },
            "false_dichotomy": {
                "patterns": [
                    r'\beither.*or\b',
                    r'\bonly two (choices|options)\b',
                    r'\byou\'re either\b.*\bor\b',
                    r'\bif you\'re not\b.*\bthen you\'re\b'
                ],
                "weight": 1.6,
                "entropy_factor": 0.7
            },
            "appeal_to_emotion": {
                "patterns": [
                    r'\bthink of the children\b',
                    r'\bhow can you\b',
                    r'\bimagine if\b',
                    r'\bwould you want\b',
                    r'\bwhat if it was your\b'
                ],
                "weight": 1.3,
                "entropy_factor": 0.5
            },
            "appeal_to_authority": {
                "patterns": [
                    r'\bexperts say\b',
                    r'\bscientists agree\b',
                    r'\bstudies show\b',
                    r'\bresearch proves\b',
                    r'\ball scientists\b'
                ],
                "weight": 1.1,
                "entropy_factor": 0.4
            },
            "bandwagon": {
                "patterns": [
                    r'\beveryone knows\b',
                    r'\ball reasonable people\b',
                    r'\bobviously\b',
                    r'\bit\'s common sense\b',
                    r'\bany intelligent person\b'
                ],
                "weight": 1.4,
                "entropy_factor": 0.6
            }
        }
        
        # Emotional manipulation indicators
        self.emotional_indicators = {
            "fear": ["terrifying", "devastating", "catastrophic", "disaster", "crisis", "dangerous"],
            "anger": ["outrageous", "unacceptable", "disgusting", "ridiculous", "absurd"],
            "urgency": ["immediately", "urgent", "crisis", "emergency", "now or never"],
            "guilt": ["should be ashamed", "how can you", "think of", "responsibility"],
            "pride": ["patriotic", "real americans", "true believers", "authentic"]
        }
        
        # Linguistic complexity patterns
        self.complexity_patterns = {
            "hedging": [r'\bmight\b', r'\bcould\b', r'\bperhaps\b', r'\bpossibly\b'],
            "certainty": [r'\bobviously\b', r'\bclearly\b', r'\bundoubtedly\b', r'\bdefinitely\b'],
            "generalization": [r'\ball\b', r'\bevery\b', r'\bnever\b', r'\balways\b'],
            "intensifiers": [r'\bvery\b', r'\bextremely\b', r'\bincredibly\b', r'\babsolutely\b']
        }
        
    def execute(self, inputs: Dict[str, Any], config: Optional[Dict] = None) -> Dict[str, Any]:
        """Execute entropy calculation"""
        try:
            text = inputs["text"]
            config = config or {}
            
            # Calculate individual entropy components
            fallacy_entropy = self._calculate_fallacy_entropy(text)
            structure_entropy = self._calculate_structure_entropy(text)
            emotional_entropy = self._calculate_emotional_entropy(text)
            linguistic_entropy = self._calculate_linguistic_entropy(text)
            
            # Combine into final FLX score
            flx_score = self._calculate_flx_score(
                fallacy_entropy, structure_entropy, 
                emotional_entropy, linguistic_entropy, config
            )
            
            # Generate detailed breakdown
            breakdown = self._generate_entropy_breakdown(
                text, fallacy_entropy, structure_entropy,
                emotional_entropy, linguistic_entropy
            )
            
            output = {
                "entropy_score": flx_score,
                "flx_score": flx_score,
                "entropy_components": {
                    "fallacy_entropy": fallacy_entropy["score"],
                    "structure_entropy": structure_entropy["score"],
                    "emotional_entropy": emotional_entropy["score"],
                    "linguistic_entropy": linguistic_entropy["score"]
                },
                "detailed_breakdown": breakdown,
                "entropy_classification": self._classify_entropy(flx_score),
                "manipulation_indicators": self._detect_manipulation_indicators(breakdown)
            }
            
            self.log_execution(inputs, output, True)
            return self.format_output(output)
            
        except Exception as e:
            error_output = {"error": str(e), "step": "entropy_calculation"}
            self.log_execution(inputs, error_output, False)
            return self.format_output(error_output, "error")
    
    def _calculate_fallacy_entropy(self, text: str) -> Dict[str, Any]:
        """Calculate entropy from fallacy patterns"""
        fallacy_counts = {}
        weighted_score = 0.0
        total_fallacies = 0
        
        word_count = len(text.split())
        
        for fallacy_type, fallacy_data in self.fallacy_patterns.items():
            count = 0
            for pattern in fallacy_data["patterns"]:
                matches = re.findall(pattern, text, re.IGNORECASE)
                count += len(matches)
            
            fallacy_counts[fallacy_type] = count
            total_fallacies += count
            
            # Apply weighting and entropy factor
            weighted_score += count * fallacy_data["weight"] * fallacy_data["entropy_factor"]
        
        # Calculate fallacy density per 100 words
        fallacy_density = (total_fallacies / max(1, word_count)) * 100
        
        # Normalize weighted score
        max_possible_score = word_count * 0.1  # Theoretical maximum
        normalized_score = min(1.0, weighted_score / max(1, max_possible_score))
        
        return {
            "score": normalized_score,
            "fallacy_counts": fallacy_counts,
            "total_fallacies": total_fallacies,
            "fallacy_density": fallacy_density,
            "weighted_score": weighted_score
        }
    
    def _calculate_structure_entropy(self, text: str) -> Dict[str, Any]:
        """Calculate entropy from narrative structure"""
        sentences = re.split(r'[.!?]+', text)
        sentences = [s.strip() for s in sentences if s.strip()]
        
        if not sentences:
            return {"score": 0.0, "sentence_count": 0}
        
        # Sentence length variation
        sentence_lengths = [len(s.split()) for s in sentences]
        length_variance = self._calculate_variance(sentence_lengths)
        length_entropy = min(1.0, length_variance / 50)  # Normalize
        
        # Repetitive pattern detection
        sentence_starts = [s.split()[:3] for s in sentences if len(s.split()) >= 3]
        repetition_score = self._calculate_repetition_score(sentence_starts)
        
        # Contradiction indicators
        contradiction_patterns = [
            r'\bbut\b', r'\bhowever\b', r'\balthough\b', r'\bdespite\b',
            r'\bon the other hand\b', r'\bcontrary to\b', r'\bin contrast\b'
        ]
        
        contradiction_count = sum(
            len(re.findall(pattern, text, re.IGNORECASE)) 
            for pattern in contradiction_patterns
        )
        
        contradiction_entropy = min(1.0, contradiction_count / 5)  # Normalize to max 5 contradictions
        
        # Combine structure components
        structure_score = (length_entropy * 0.4 + repetition_score * 0.3 + contradiction_entropy * 0.3)
        
        return {
            "score": structure_score,
            "length_variance": length_variance,
            "repetition_score": repetition_score,
            "contradiction_count": contradiction_count,
            "sentence_count": len(sentences),
            "avg_sentence_length": sum(sentence_lengths) / len(sentence_lengths)
        }
    
    def _calculate_emotional_entropy(self, text: str) -> Dict[str, Any]:
        """Calculate entropy from emotional manipulation"""
        emotion_scores = {}
        total_emotional_words = 0
        
        for emotion_type, words in self.emotional_indicators.items():
            count = sum(text.lower().count(word) for word in words)
            emotion_scores[emotion_type] = count
            total_emotional_words += count
        
        word_count = len(text.split())
        emotional_density = total_emotional_words / max(1, word_count)
        
        # Calculate emotional diversity (more types = higher entropy)
        active_emotions = sum(1 for score in emotion_scores.values() if score > 0)
        emotional_diversity = active_emotions / len(self.emotional_indicators)
        
        # High emotional density + high diversity = high entropy
        emotional_entropy = (emotional_density * 0.7 + emotional_diversity * 0.3)
        emotional_entropy = min(1.0, emotional_entropy * 2)  # Scale up
        
        return {
            "score": emotional_entropy,
            "emotion_scores": emotion_scores,
            "emotional_density": emotional_density,
            "emotional_diversity": emotional_diversity,
            "total_emotional_words": total_emotional_words
        }
    
    def _calculate_linguistic_entropy(self, text: str) -> Dict[str, Any]:
        """Calculate entropy from linguistic patterns"""
        linguistic_scores = {}
        
        for pattern_type, patterns in self.complexity_patterns.items():
            count = sum(
                len(re.findall(pattern, text, re.IGNORECASE)) 
                for pattern in patterns
            )
            linguistic_scores[pattern_type] = count
        
        # Calculate lexical diversity
        words = text.lower().split()
        unique_words = len(set(words))
        total_words = len(words)
        lexical_diversity = unique_words / max(1, total_words)
        
        # High certainty + low hedging + low diversity = high entropy
        certainty_ratio = linguistic_scores["certainty"] / max(1, total_words / 100)
        hedging_ratio = linguistic_scores["hedging"] / max(1, total_words / 100)
        
        linguistic_entropy = 0.0
        
        # Certainty without hedging indicates propaganda
        if certainty_ratio > hedging_ratio and certainty_ratio > 0.5:
            linguistic_entropy += 0.4
        
        # Low lexical diversity indicates scripted content
        if lexical_diversity < 0.5:
            linguistic_entropy += 0.3
        
        # High use of generalizations
        generalization_ratio = linguistic_scores["generalization"] / max(1, total_words / 100)
        if generalization_ratio > 1.0:
            linguistic_entropy += 0.3
        
        linguistic_entropy = min(1.0, linguistic_entropy)
        
        return {
            "score": linguistic_entropy,
            "linguistic_scores": linguistic_scores,
            "lexical_diversity": lexical_diversity,
            "certainty_ratio": certainty_ratio,
            "hedging_ratio": hedging_ratio,
            "generalization_ratio": generalization_ratio
        }
    
    def _calculate_flx_score(self, fallacy_entropy: Dict, structure_entropy: Dict,
                           emotional_entropy: Dict, linguistic_entropy: Dict, 
                           config: Dict) -> float:
        """Calculate final FLX entropy score"""
        # Default weights from Veritaxis documentation
        weights = config.get("entropy_weights", {
            "fallacy": 0.35,      # Fallacies are strongest indicator
            "structure": 0.25,    # Structure chaos is important
            "emotional": 0.25,    # Emotional manipulation
            "linguistic": 0.15    # Linguistic patterns
        })
        
        flx_score = (
            fallacy_entropy["score"] * weights["fallacy"] +
            structure_entropy["score"] * weights["structure"] +
            emotional_entropy["score"] * weights["emotional"] +
            linguistic_entropy["score"] * weights["linguistic"]
        )
        
        return min(1.0, flx_score)
    
    def _calculate_variance(self, values: List[float]) -> float:
        """Calculate variance of values"""
        if not values:
            return 0.0
        mean = sum(values) / len(values)
        return sum((x - mean) ** 2 for x in values) / len(values)
    
    def _calculate_repetition_score(self, sentence_starts: List[List[str]]) -> float:
        """Calculate repetition in sentence structure"""
        if len(sentence_starts) < 2:
            return 0.0
        
        repeated_patterns = 0
        total_comparisons = 0
        
        for i, start1 in enumerate(sentence_starts):
            for j, start2 in enumerate(sentence_starts[i+1:], i+1):
                total_comparisons += 1
                if len(start1) >= 2 and len(start2) >= 2:
                    if start1[:2] == start2[:2]:
                        repeated_patterns += 1
        
        return repeated_patterns / max(1, total_comparisons)
    
    def _generate_entropy_breakdown(self, text: str, fallacy_entropy: Dict,
                                  structure_entropy: Dict, emotional_entropy: Dict,
                                  linguistic_entropy: Dict) -> Dict[str, Any]:
        """Generate detailed entropy breakdown"""
        return {
            "text_stats": {
                "word_count": len(text.split()),
                "sentence_count": len(re.split(r'[.!?]+', text)),
                "character_count": len(text)
            },
            "fallacy_analysis": {
                "total_fallacies": fallacy_entropy["total_fallacies"],
                "fallacy_density": fallacy_entropy["fallacy_density"],
                "dominant_fallacies": self._get_dominant_fallacies(fallacy_entropy["fallacy_counts"])
            },
            "structure_analysis": {
                "contradiction_count": structure_entropy["contradiction_count"],
                "repetition_score": structure_entropy["repetition_score"],
                "sentence_variance": structure_entropy["length_variance"]
            },
            "emotional_analysis": {
                "emotional_density": emotional_entropy["emotional_density"],
                "dominant_emotions": self._get_dominant_emotions(emotional_entropy["emotion_scores"])
            },
            "linguistic_analysis": {
                "lexical_diversity": linguistic_entropy["lexical_diversity"],
                "certainty_indicators": linguistic_entropy["certainty_ratio"],
                "generalization_usage": linguistic_entropy["generalization_ratio"]
            }
        }
    
    def _get_dominant_fallacies(self, fallacy_counts: Dict[str, int]) -> List[str]:
        """Get top 3 fallacies by count"""
        sorted_fallacies = sorted(fallacy_counts.items(), key=lambda x: x[1], reverse=True)
        return [fallacy for fallacy, count in sorted_fallacies[:3] if count > 0]
    
    def _get_dominant_emotions(self, emotion_scores: Dict[str, int]) -> List[str]:
        """Get top emotions by score"""
        sorted_emotions = sorted(emotion_scores.items(), key=lambda x: x[1], reverse=True)
        return [emotion for emotion, score in sorted_emotions[:3] if score > 0]
    
    def _classify_entropy(self, flx_score: float) -> Dict[str, Any]:
        """Classify entropy level"""
        if flx_score >= 0.8:
            return {
                "level": "Extreme",
                "description": "Highly chaotic narrative with multiple manipulation indicators",
                "risk": "Critical"
            }
        elif flx_score >= 0.6:
            return {
                "level": "High",
                "description": "Significant entropy with clear manipulation patterns",
                "risk": "High"
            }
        elif flx_score >= 0.4:
            return {
                "level": "Moderate",
                "description": "Some chaotic elements and potential manipulation",
                "risk": "Medium"
            }
        elif flx_score >= 0.2:
            return {
                "level": "Low",
                "description": "Minor entropy indicators present",
                "risk": "Low"
            }
        else:
            return {
                "level": "Minimal",
                "description": "Low entropy, appears coherent and factual",
                "risk": "Minimal"
            }
    
    def _detect_manipulation_indicators(self, breakdown: Dict) -> List[str]:
        """Detect specific manipulation indicators"""
        indicators = []
        
        # High fallacy density
        if breakdown["fallacy_analysis"]["fallacy_density"] > 3:
            indicators.append("High fallacy concentration")
        
        # Dominant emotional manipulation
        if breakdown["emotional_analysis"]["emotional_density"] > 0.05:
            indicators.append("Emotional manipulation detected")
        
        # Repetitive structure
        if breakdown["structure_analysis"]["repetition_score"] > 0.3:
            indicators.append("Repetitive messaging patterns")
        
        # Low lexical diversity
        if breakdown["linguistic_analysis"]["lexical_diversity"] < 0.4:
            indicators.append("Limited vocabulary (scripted content)")
        
        # High certainty without hedging
        if breakdown["linguistic_analysis"]["certainty_indicators"] > 1.0:
            indicators.append("Excessive certainty claims")
        
        return indicators
    
    def get_entropy_report(self, entropy_data: Dict) -> str:
        """Generate human-readable entropy report"""
        report = f"""
FLX Entropy Analysis Report
===========================
Overall Entropy Score: {entropy_data['flx_score']:.3f}
Classification: {entropy_data['entropy_classification']['level']} Risk

Component Breakdown:
- Fallacy Entropy: {entropy_data['entropy_components']['fallacy_entropy']:.3f}
- Structure Entropy: {entropy_data['entropy_components']['structure_entropy']:.3f}
- Emotional Entropy: {entropy_data['entropy_components']['emotional_entropy']:.3f}
- Linguistic Entropy: {entropy_data['entropy_components']['linguistic_entropy']:.3f}

Manipulation Indicators:
{chr(10).join(f"• {indicator}" for indicator in entropy_data['manipulation_indicators'])}

Text Statistics:
- Word Count: {entropy_data['detailed_breakdown']['text_stats']['word_count']}
- Fallacy Density: {entropy_data['detailed_breakdown']['fallacy_analysis']['fallacy_density']:.2f} per 100 words
- Emotional Density: {entropy_data['detailed_breakdown']['emotional_analysis']['emotional_density']:.3f}
- Lexical Diversity: {entropy_data['detailed_breakdown']['linguistic_analysis']['lexical_diversity']:.3f}
"""
        return report