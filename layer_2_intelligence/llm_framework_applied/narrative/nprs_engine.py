"""
NPRS Engine Module
=================

Complete Narrative Processing Risk System engine from Veritaxis documentation.
Orchestrates entropy calculation, POSE analysis, GSPI scoring, and risk classification.

Enhanced with strongman propaganda detection capabilities from "The Age of the Strongman" analysis.
"""

from typing import Any, Dict, List, Optional, Union
import json
import re
from datetime import datetime
from ..base_module import BaseModule

# Enhanced imports for strongman propaganda integration
try:
    import sys
    import os
    sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..', '..', 'narrative'))
    from strongman_propaganda_analyzer import (
        StrongmanPropagandaAnalyzer, StrongmanPropagandaTechnique, 
        StrongmanNarrativeType, StrongmanPropagandaPattern
    )
    STRONGMAN_ANALYSIS_AVAILABLE = True
except ImportError:
    STRONGMAN_ANALYSIS_AVAILABLE = False

class NPRSEngineModule(BaseModule):
    """Complete NPRS engine for narrative risk assessment"""
    
    def __init__(self):
        super().__init__(
            name="nprs_engine",
            version="1.0.0",
            category="narrative"
        )
        self.description = "Complete Narrative Processing Risk System for disinformation detection"
        self.required_inputs = ["narrative_text"]
        self.dependencies = []
        self.tags = ["nprs", "narrative", "disinformation", "risk-assessment", "entropy"]
        
        # Risk classification rules from Veritaxis documentation
        self.classification_rules = [
            {
                "condition": lambda metrics: metrics["entropy_score"] > 0.7 and (metrics["flx_score"] > 0.75 or metrics["gspi_score"] > 85),
                "label": "Disinformation Narrative",
                "risk_band": "Red",
                "description": "High entropy with high manipulation indicators"
            },
            {
                "condition": lambda metrics: 0.4 <= metrics["entropy_score"] <= 0.6 and metrics.get("pose_conflict", False),
                "label": "Hostile Narrative", 
                "risk_band": "Amber",
                "description": "Moderate entropy with POSE conflicts"
            },
            {
                "condition": lambda metrics: metrics["entropy_score"] < 0.3 and metrics["gspi_score"] < 40,
                "label": "Probable",
                "risk_band": "Green",
                "description": "Low entropy and low pressure indicators"
            }
        ]
        
        # Risk tags based on thresholds
        self.risk_tags = {
            "High Signal Lock": lambda m: m["gspi_score"] >= 80,
            "Fallacy Saturation": lambda m: m["flx_score"] >= 0.7,
            "Contradiction Loop": lambda m: m["entropy_score"] >= 0.8 and m.get("contradictions", 0) >= 2,
            "Narrative Hostile Suppression": lambda m: m.get("suppression_indicators", 0) >= 2,
            "Linguistic Coercion": lambda m: m["flx_score"] >= 0.8 and m.get("emotional_density", 0) >= 0.6
        }
        
    def execute(self, inputs: Dict[str, Any], config: Optional[Dict] = None) -> Dict[str, Any]:
        """Execute complete NPRS analysis"""
        try:
            narrative_text = inputs["narrative_text"]
            config = config or {}
            
            # Generate unique narrative ID
            narrative_id = self._generate_narrative_id(narrative_text)
            
            # Run comprehensive analysis
            analysis_results = self._run_comprehensive_analysis(narrative_text, config)
            
            # Calculate risk classification
            risk_classification = self._classify_risk(analysis_results)
            
            # Generate risk tags
            risk_tags = self._generate_risk_tags(analysis_results)
            
            # Enhanced: Strongman propaganda analysis
            strongman_analysis = self._analyze_strongman_propaganda_patterns(narrative_text, analysis_results)
            
            # Create NPRS narrative card
            narrative_card = self._create_narrative_card(
                narrative_id, narrative_text, analysis_results, 
                risk_classification, risk_tags, config
            )
            
            output = {
                "narrative_id": narrative_id,
                "narrative_text": narrative_text[:200] + "..." if len(narrative_text) > 200 else narrative_text,
                "analysis_results": analysis_results,
                "risk_classification": risk_classification,
                "risk_tags": risk_tags,
                "narrative_card": narrative_card,
                "strongman_analysis": strongman_analysis,  # Enhanced: Strongman analysis results
                "audit_status": "Complete",
                "processing_metadata": self._get_processing_metadata(analysis_results)
            }
            
            self.log_execution(inputs, output, True)
            return self.format_output(output)
            
        except Exception as e:
            error_output = {"error": str(e), "step": "nprs_analysis"}
            self.log_execution(inputs, error_output, False)
            return self.format_output(error_output, "error")
    
    def _run_comprehensive_analysis(self, text: str, config: Dict) -> Dict[str, Any]:
        """Run all NPRS analysis components"""
        results = {}
        
        # Entropy calculation (FLX Engine)
        results.update(self._calculate_entropy_score(text, config))
        
        # POSE analysis
        results.update(self._analyze_pose(text, config))
        
        # GSPI calculation
        results.update(self._calculate_gspi(text, config))
        
        # Fallacy detection (FDS/FDP)
        results.update(self._detect_fallacies(text, config))
        
        # Additional narrative analysis
        results.update(self._analyze_narrative_structure(text, config))
        
        return results
    
    def _calculate_entropy_score(self, text: str, config: Dict) -> Dict[str, Any]:
        """Calculate FLX entropy score from Veritaxis documentation"""
        # Fallacy density analysis
        fallacy_patterns = {
            "ad_hominem": [r'\b(stupid|idiot|moron|fool)\b', r'\byou are\b.*\b(wrong|lying)\b'],
            "deflection": [r'\bwhat about\b', r'\bbut (they|you|he|she)\b', r'\banyway\b'],
            "strawman": [r'\bso you\'re saying\b', r'\byou think\b.*\bthat\b'],
            "false_dichotomy": [r'\beither.*or\b', r'\bonly two\b.*\boptions\b'],
            "appeal_to_emotion": [r'\bthink of the children\b', r'\bhow can you\b', r'\bimagine if\b']
        }
        
        # Count fallacies
        fallacy_counts = {}
        total_fallacies = 0
        
        for fallacy_type, patterns in fallacy_patterns.items():
            count = sum(len(re.findall(pattern, text, re.IGNORECASE)) for pattern in patterns)
            fallacy_counts[fallacy_type] = count
            total_fallacies += count
        
        # Calculate fallacy density per 100 words
        word_count = len(text.split())
        fallacy_density = (total_fallacies / max(1, word_count)) * 100
        
        # Analyze sentence structure variation
        sentences = re.split(r'[.!?]+', text)
        sentence_lengths = [len(s.split()) for s in sentences if s.strip()]
        
        if sentence_lengths:
            length_variance = self._calculate_variance(sentence_lengths)
            structure_entropy = min(1.0, length_variance / 20)  # Normalize
        else:
            structure_entropy = 0.0
        
        # Emotional vs factual analysis
        emotional_words = ['amazing', 'terrible', 'shocking', 'outrageous', 'incredible', 'devastating']
        factual_words = ['data', 'study', 'research', 'evidence', 'analysis', 'statistics']
        
        emotional_count = sum(text.lower().count(word) for word in emotional_words)
        factual_count = sum(text.lower().count(word) for word in factual_words)
        
        total_indicator_words = emotional_count + factual_count
        emotional_ratio = emotional_count / max(1, total_indicator_words)
        
        # Calculate FLX score
        flx_score = 0.0
        
        # Fallacy density component (40% weight)
        if fallacy_density > 4:
            flx_score += 0.7 * 0.4
        else:
            flx_score += (fallacy_density / 4) * 0.4
        
        # Emotional language component (30% weight)
        if emotional_ratio > 0.7 and structure_entropy > 0.5:
            flx_score += 0.8 * 0.3
        else:
            flx_score += emotional_ratio * 0.3
        
        # Structure entropy component (30% weight)
        flx_score += structure_entropy * 0.3
        
        flx_score = min(1.0, flx_score)
        
        return {
            "entropy_score": flx_score,
            "flx_score": flx_score,
            "fallacy_density": fallacy_density,
            "fallacy_counts": fallacy_counts,
            "total_fallacies": total_fallacies,
            "emotional_ratio": emotional_ratio,
            "structure_entropy": structure_entropy,
            "emotional_density": emotional_ratio
        }
    
    def _analyze_pose(self, text: str, config: Dict) -> Dict[str, Any]:
        """POSE analysis: Perception, Origin, Suppression, Emotion"""
        pose_analysis = {}
        
        # Perception analysis
        perception_indicators = {
            "contradictory": ["contradictory", "conflicting", "different versions", "various accounts"],
            "distorted": ["distorted", "biased", "one-sided", "incomplete"],
            "clear": ["clear", "obvious", "evident", "straightforward"]
        }
        
        perception_scores = {}
        for perception_type, indicators in perception_indicators.items():
            score = sum(text.lower().count(indicator) for indicator in indicators)
            perception_scores[perception_type] = score
        
        dominant_perception = max(perception_scores.items(), key=lambda x: x[1])[0] if any(perception_scores.values()) else "unclear"
        
        # Origin analysis
        origin_indicators = {
            "government": ["government", "official", "press release", "ministry", "department"],
            "anonymous": ["anonymous", "unnamed source", "leaked", "whistleblower"],
            "media": ["reported by", "news source", "journalist", "correspondent"],
            "social": ["social media", "viral", "trending", "shared"]
        }
        
        origin_scores = {}
        for origin_type, indicators in origin_indicators.items():
            score = sum(text.lower().count(indicator) for indicator in indicators)
            origin_scores[origin_type] = score
        
        dominant_origin = max(origin_scores.items(), key=lambda x: x[1])[0] if any(origin_scores.values()) else "unknown"
        
        # Suppression analysis
        suppression_indicators = [
            "removed", "deleted", "censored", "banned", "taken down", 
            "suppressed", "blocked", "restricted", "hidden"
        ]
        
        suppression_count = sum(text.lower().count(indicator) for indicator in suppression_indicators)
        suppression_detected = suppression_count > 0
        
        # Emotion analysis
        emotion_indicators = {
            "dismissive": ["dismissive", "ridiculous", "nonsense", "absurd"],
            "soothing": ["calm", "reassuring", "nothing to worry", "under control"],
            "aggressive": ["outrageous", "unacceptable", "must act", "urgent"],
            "neutral": ["reported", "stated", "according to", "data shows"]
        }
        
        emotion_scores = {}
        for emotion_type, indicators in emotion_indicators.items():
            score = sum(text.lower().count(indicator) for indicator in indicators)
            emotion_scores[emotion_type] = score
        
        dominant_emotion = max(emotion_scores.items(), key=lambda x: x[1])[0] if any(emotion_scores.values()) else "neutral"
        
        # Detect POSE conflicts
        pose_conflict = False
        if dominant_perception in ["contradictory", "distorted"] and suppression_detected:
            pose_conflict = True
        if dominant_origin == "anonymous" and suppression_detected:
            pose_conflict = True
        
        pose_analysis = {
            "pose": {
                "perception": dominant_perception,
                "origin": dominant_origin,
                "suppression": "detected" if suppression_detected else "none",
                "emotion": dominant_emotion
            },
            "pose_conflict": pose_conflict,
            "suppression_indicators": suppression_count,
            "perception_scores": perception_scores,
            "origin_scores": origin_scores,
            "emotion_scores": emotion_scores
        }
        
        return pose_analysis
    
    def _calculate_gspi(self, text: str, config: Dict) -> Dict[str, Any]:
        """Calculate Global Signal Pressure Index"""
        gspi_score = 50  # Default baseline
        
        # Analyze coverage concentration
        mainstream_indicators = ["cnn", "bbc", "reuters", "ap news", "mainstream media"]
        alt_indicators = ["alternative", "independent", "citizen journalist", "blog"]
        
        mainstream_mentions = sum(text.lower().count(indicator) for indicator in mainstream_indicators)
        alt_mentions = sum(text.lower().count(indicator) for indicator in alt_indicators)
        
        # High mainstream concentration
        if mainstream_mentions > 3 and alt_mentions == 0:
            gspi_score += 30  # High Signal Lock
        
        # Censorship events
        censorship_indicators = ["banned", "removed", "censored", "platform ban", "suppressed"]
        censorship_count = sum(text.lower().count(indicator) for indicator in censorship_indicators)
        
        if censorship_count >= 3:
            gspi_score += 15  # Multiple censorship events
        
        # Government alignment
        gov_alignment_indicators = ["government statement", "official position", "ministry says", "authorities confirm"]
        gov_alignment = sum(text.lower().count(indicator) for indicator in gov_alignment_indicators)
        
        contradiction_indicators = ["contradicts", "disputes", "challenges", "questions official"]
        contradictions = sum(text.lower().count(indicator) for indicator in contradiction_indicators)
        
        if gov_alignment > 0 and contradictions > 0:
            gspi_score += 15  # Government narrative contradicts field data
        
        # Public backlash analysis
        backlash_indicators = ["public outrage", "criticism", "backlash", "controversy"]
        backlash = sum(text.lower().count(indicator) for indicator in backlash_indicators)
        
        if backlash > 2:
            gspi_score += 10
        
        # Clamp GSPI score
        gspi_score = min(100, max(0, gspi_score))
        
        # Determine signal lock status
        signal_lock = gspi_score >= 80
        
        return {
            "gspi_score": gspi_score,
            "signal_lock": signal_lock,
            "mainstream_mentions": mainstream_mentions,
            "alt_mentions": alt_mentions,
            "censorship_events": censorship_count,
            "gov_alignment_score": gov_alignment,
            "contradiction_score": contradictions,
            "backlash_score": backlash
        }
    
    def _detect_fallacies(self, text: str, config: Dict) -> Dict[str, Any]:
        """Detect fallacies for FDS/FDP calculation"""
        fallacy_patterns = {
            "Ad Hominem": [
                r'\b(you are|he is|she is)\s+(stupid|wrong|lying|ignorant)\b',
                r'\b(idiot|moron|fool|loser)\b',
                r'\btypical\s+(liberal|conservative|democrat|republican)\b'
            ],
            "Deflection": [
                r'\bwhat about\b',
                r'\bbut (what about|they|you)\b',
                r'\bthat\'s not the point\b',
                r'\blet\'s talk about\b'
            ],
            "Strawman": [
                r'\bso you\'re saying\b',
                r'\byou think that\b',
                r'\byour position is\b'
            ],
            "False Dichotomy": [
                r'\beither.*or\b',
                r'\bonly two (choices|options)\b',
                r'\byou\'re either\b'
            ],
            "Appeal to Emotion": [
                r'\bthink of the children\b',
                r'\bhow can you\b',
                r'\bimagine if\b',
                r'\bwould you want\b'
            ]
        }
        
        fallacy_counts = {}
        fallacy_percentages = {}
        total_fallacies = 0
        
        word_count = len(text.split())
        
        for fallacy_type, patterns in fallacy_patterns.items():
            count = sum(len(re.findall(pattern, text, re.IGNORECASE)) for pattern in patterns)
            fallacy_counts[fallacy_type] = count
            total_fallacies += count
        
        # Calculate percentages
        for fallacy_type, count in fallacy_counts.items():
            percentage = (count / max(1, total_fallacies)) * 100
            fallacy_percentages[fallacy_type] = f"{percentage:.0f}%"
        
        # Calculate FDS (Fallacy Density Score)
        fds_score = (total_fallacies / max(1, word_count)) * 100
        
        return {
            "fds_score": fds_score,
            "fdp_breakdown": fallacy_percentages,
            "fallacy_counts_detailed": fallacy_counts,
            "total_fallacies_detected": total_fallacies,
            "fallacy_density_per_100_words": fds_score
        }
    
    def _analyze_narrative_structure(self, text: str, config: Dict) -> Dict[str, Any]:
        """Additional narrative structure analysis"""
        # Contradiction detection
        contradiction_indicators = [
            r'\bbut\b', r'\bhowever\b', r'\balthough\b', r'\bdespite\b',
            r'\bon the other hand\b', r'\bcontrary to\b'
        ]
        
        contradictions = sum(len(re.findall(pattern, text, re.IGNORECASE)) for pattern in contradiction_indicators)
        
        # Repetitive pattern detection
        sentences = re.split(r'[.!?]+', text)
        sentence_starts = [s.strip().split()[:3] for s in sentences if s.strip()]
        
        repeated_patterns = 0
        for i, start in enumerate(sentence_starts):
            for j, other_start in enumerate(sentence_starts[i+1:], i+1):
                if len(start) >= 2 and len(other_start) >= 2:
                    if start[:2] == other_start[:2]:
                        repeated_patterns += 1
        
        # Linguistic complexity
        unique_words = len(set(text.lower().split()))
        total_words = len(text.split())
        lexical_diversity = unique_words / max(1, total_words)
        
        return {
            "contradictions": contradictions,
            "repeated_patterns": repeated_patterns,
            "lexical_diversity": lexical_diversity,
            "linguistic_complexity": 1 - lexical_diversity  # Higher value = more repetitive
        }
    
    def _classify_risk(self, analysis_results: Dict) -> Dict[str, Any]:
        """Classify narrative risk based on NPRS rules"""
        # Try each classification rule
        for rule in self.classification_rules:
            try:
                if rule["condition"](analysis_results):
                    return {
                        "label": rule["label"],
                        "risk_band": rule["risk_band"],
                        "description": rule["description"],
                        "confidence": self._calculate_classification_confidence(analysis_results, rule)
                    }
            except Exception:
                continue
        
        # Fallback classification
        return {
            "label": "Unscored",
            "risk_band": "Grey",
            "description": "Unable to classify based on available metrics",
            "confidence": 0.1
        }
    
    def _generate_risk_tags(self, analysis_results: Dict) -> List[str]:
        """Generate risk tags based on analysis results"""
        active_tags = []
        
        for tag_name, condition in self.risk_tags.items():
            try:
                if condition(analysis_results):
                    active_tags.append(f"☑ {tag_name}")
            except Exception:
                continue
        
        return active_tags
    
    def _create_narrative_card(self, narrative_id: str, text: str, analysis: Dict, 
                             classification: Dict, tags: List[str], config: Dict) -> Dict[str, Any]:
        """Create complete NPRS narrative card"""
        card = {
            "narrative_id": narrative_id,
            "entropy_score": analysis.get("entropy_score", 0.0),
            "nprs_label": classification["label"],
            "risk_band": classification["risk_band"],
            "triggers": {
                "FLX": analysis.get("flx_score", 0.0),
                "GSPI": analysis.get("gspi_score", 50),
                "FDS": analysis.get("fds_score", 0.0),
                "FDP": analysis.get("fdp_breakdown", {}),
                "POSE": analysis.get("pose", {})
            },
            "risk_tags": tags,
            "linked_esa_score": config.get("esa_score", 42),  # External Signal Analysis score
            "audit_status": "Complete",
            "timestamp": datetime.now().isoformat(),
            "log_path": f"/veritaxis/narratives/{narrative_id}.json",
            "classification_confidence": classification.get("confidence", 0.5)
        }
        
        return card
    
    def _generate_narrative_id(self, text: str) -> str:
        """Generate unique narrative ID"""
        import hashlib
        text_hash = hashlib.md5(text.encode()).hexdigest()[:8]
        return f"narr-{text_hash}"
    
    def _calculate_variance(self, values: List[float]) -> float:
        """Calculate variance of values"""
        if not values:
            return 0.0
        mean = sum(values) / len(values)
        return sum((x - mean) ** 2 for x in values) / len(values)
    
    def _calculate_classification_confidence(self, analysis: Dict, rule: Dict) -> float:
        """Calculate confidence in classification"""
        confidence = 0.5  # Base confidence
        
        # Higher entropy increases confidence
        entropy = analysis.get("entropy_score", 0.0)
        confidence += entropy * 0.3
        
        # Multiple risk indicators increase confidence
        flx = analysis.get("flx_score", 0.0)
        gspi = analysis.get("gspi_score", 50)
        
        if flx > 0.5:
            confidence += 0.1
        if gspi > 70:
            confidence += 0.1
        if analysis.get("pose_conflict", False):
            confidence += 0.15
        
        return min(1.0, confidence)
    
    def _get_processing_metadata(self, analysis_results: Dict) -> Dict[str, Any]:
        """Generate processing metadata"""
        return {
            "processing_version": self.version,
            "components_analyzed": list(analysis_results.keys()),
            "total_metrics": len(analysis_results),
            "processing_timestamp": datetime.now().isoformat(),
            "analysis_complete": True
        }
    
    def export_narrative_card(self, narrative_card: Dict, format: str = "json") -> str:
        """Export narrative card in specified format"""
        if format == "json":
            return json.dumps(narrative_card, indent=2)
        elif format == "summary":
            return f"""
NPRS Analysis Summary
====================
ID: {narrative_card['narrative_id']}
Risk Band: {narrative_card['risk_band']} ({narrative_card['nprs_label']})
Entropy Score: {narrative_card['entropy_score']:.2f}
Risk Tags: {', '.join(narrative_card['risk_tags'])}
Confidence: {narrative_card.get('classification_confidence', 0.5):.2f}
"""
        else:
            raise ValueError(f"Unknown export format: {format}")
    
    def get_output_schema(self) -> Dict[str, Any]:
        """Define expected output structure"""
        return {
            "type": "object",
            "properties": {
                "narrative_id": {"type": "string"},
                "narrative_text": {"type": "string"},
                "analysis_results": {"type": "object"},
                "risk_classification": {"type": "object"},
                "risk_tags": {"type": "array", "items": {"type": "string"}},
                "narrative_card": {"type": "object"},
                "audit_status": {"type": "string"},
                "processing_metadata": {"type": "object"},
                "strongman_analysis": {"type": "object"}  # Enhanced: Strongman analysis results
            },
            "required": ["narrative_id", "analysis_results", "risk_classification", "narrative_card"]
        }
    
    # ═══════════════════════════════════════════════════════════════════
    # STRONGMAN PROPAGANDA ENHANCEMENT METHODS
    # ═══════════════════════════════════════════════════════════════════
    
    def _analyze_strongman_propaganda_patterns(self, narrative_text: str, analysis_results: Dict[str, Any]) -> Dict[str, Any]:
        """
        Enhanced NPRS analysis with strongman propaganda pattern detection
        Integrates with existing NPRS metrics for comprehensive assessment
        """
        
        strongman_analysis = {
            'strongman_patterns_detected': [],
            'authoritarian_risk_level': 'LOW',
            'propaganda_technique_scores': {},
            'democratic_erosion_indicators': [],
            'overton_manipulation_potential': 0.0,
            'nprs_strongman_integration': {},
            'enhanced_risk_classification': None
        }
        
        # Simplified strongman analysis (without external dependency)
        text_lower = narrative_text.lower()
        
        # Detect strongman propaganda patterns through keyword analysis
        strongman_patterns = {
            'enemy_identification': {
                'keywords': ['enemy', 'threat', 'dangerous', 'foreign', 'infiltration', 'attack'],
                'weight': 0.8
            },
            'democracy_delegitimization': {
                'keywords': ['corrupt', 'rigged', 'fake', 'illegitimate', 'broken', 'fraud'],
                'weight': 0.9
            },
            'cult_of_personality': {
                'keywords': ['only', 'great leader', 'chosen', 'destiny', 'savior', 'unprecedented'],
                'weight': 0.7
            },
            'victimization_narrative': {
                'keywords': ['victim', 'persecution', 'unfair', 'attack', 'suffering', 'betrayed'],
                'weight': 0.6
            },
            'crisis_exploitation': {
                'keywords': ['crisis', 'emergency', 'urgent', 'immediate action', 'existential'],
                'weight': 0.8
            },
            'binary_framing': {
                'keywords': ['either', 'only choice', 'with us or against us', 'must choose'],
                'weight': 0.7
            }
        }
        
        # Calculate pattern scores
        total_strongman_score = 0.0
        for pattern_name, pattern_data in strongman_patterns.items():
            keyword_matches = sum(1 for keyword in pattern_data['keywords'] if keyword in text_lower)
            pattern_score = (keyword_matches / len(pattern_data['keywords'])) * pattern_data['weight']
            
            if pattern_score > 0.3:  # Threshold for pattern detection
                strongman_analysis['strongman_patterns_detected'].append({
                    'pattern': pattern_name,
                    'score': pattern_score,
                    'keywords_found': [kw for kw in pattern_data['keywords'] if kw in text_lower]
                })
                total_strongman_score += pattern_score
            
            strongman_analysis['propaganda_technique_scores'][pattern_name] = pattern_score
        
        # Assess democratic erosion indicators
        democratic_threats = []
        if strongman_analysis['propaganda_technique_scores']['democracy_delegitimization'] > 0.5:
            democratic_threats.append('institutional_delegitimization')
        if strongman_analysis['propaganda_technique_scores']['enemy_identification'] > 0.6:
            democratic_threats.append('opposition_dehumanization')
        if strongman_analysis['propaganda_technique_scores']['binary_framing'] > 0.5:
            democratic_threats.append('false_choice_manipulation')
        
        strongman_analysis['democratic_erosion_indicators'] = democratic_threats
        
        # Calculate Overton manipulation potential
        manipulation_indicators = [
            strongman_analysis['propaganda_technique_scores']['crisis_exploitation'],
            strongman_analysis['propaganda_technique_scores']['binary_framing'],
            strongman_analysis['propaganda_technique_scores']['enemy_identification']
        ]
        strongman_analysis['overton_manipulation_potential'] = sum(manipulation_indicators) / len(manipulation_indicators)
        
        # Determine authoritarian risk level
        if total_strongman_score > 2.0:
            strongman_analysis['authoritarian_risk_level'] = 'CRITICAL'
        elif total_strongman_score > 1.5:
            strongman_analysis['authoritarian_risk_level'] = 'HIGH'
        elif total_strongman_score > 0.8:
            strongman_analysis['authoritarian_risk_level'] = 'MODERATE'
        else:
            strongman_analysis['authoritarian_risk_level'] = 'LOW'
        
        # Integrate with NPRS metrics
        nprs_integration = self._integrate_strongman_with_nprs(analysis_results, strongman_analysis)
        strongman_analysis['nprs_strongman_integration'] = nprs_integration
        
        # Enhanced risk classification
        enhanced_classification = self._calculate_enhanced_risk_classification(
            analysis_results, strongman_analysis
        )
        strongman_analysis['enhanced_risk_classification'] = enhanced_classification
        
        return strongman_analysis
    
    def _integrate_strongman_with_nprs(self, nprs_results: Dict[str, Any], strongman_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """
        Integrate strongman analysis with existing NPRS metrics for enhanced assessment
        """
        
        integration = {
            'entropy_strongman_correlation': 0.0,
            'gspi_authoritarian_amplification': 0.0,
            'combined_threat_multiplier': 1.0,
            'narrative_warfare_indicators': [],
            'enhanced_risk_tags': []
        }
        
        # Correlate entropy with strongman patterns
        entropy_score = nprs_results.get('entropy_score', 0.0)
        strongman_entropy_factor = sum(strongman_analysis['propaganda_technique_scores'].values()) / 6.0
        integration['entropy_strongman_correlation'] = entropy_score * strongman_entropy_factor
        
        # Amplify GSPI with authoritarian indicators
        gspi_score = nprs_results.get('gspi_score', 0.0)
        auth_amplification = 1.0 + (strongman_analysis['overton_manipulation_potential'] * 0.5)
        integration['gspi_authoritarian_amplification'] = gspi_score * auth_amplification
        
        # Calculate combined threat multiplier
        base_threat = nprs_results.get('flx_score', 0.0)
        strongman_threat = strongman_analysis['overton_manipulation_potential']
        integration['combined_threat_multiplier'] = 1.0 + (base_threat * strongman_threat)
        
        # Identify narrative warfare indicators
        if entropy_score > 0.6 and strongman_analysis['authoritarian_risk_level'] in ['HIGH', 'CRITICAL']:
            integration['narrative_warfare_indicators'].append('coordinated_disinformation_campaign')
        
        if gspi_score > 70 and len(strongman_analysis['strongman_patterns_detected']) > 2:
            integration['narrative_warfare_indicators'].append('multi_vector_propaganda_operation')
        
        if strongman_analysis['overton_manipulation_potential'] > 0.7:
            integration['narrative_warfare_indicators'].append('overton_window_manipulation_campaign')
        
        # Enhanced risk tags
        if integration['entropy_strongman_correlation'] > 0.5:
            integration['enhanced_risk_tags'].append('Strongman Propaganda Detected')
        
        if strongman_analysis['authoritarian_risk_level'] == 'CRITICAL':
            integration['enhanced_risk_tags'].append('Critical Authoritarian Threat')
        
        if len(strongman_analysis['democratic_erosion_indicators']) > 2:
            integration['enhanced_risk_tags'].append('Democratic Erosion Campaign')
        
        return integration
    
    def _calculate_enhanced_risk_classification(self, nprs_results: Dict[str, Any], strongman_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """
        Calculate enhanced risk classification incorporating strongman threat assessment
        """
        
        # Base NPRS risk scores
        entropy_score = nprs_results.get('entropy_score', 0.0)
        gspi_score = nprs_results.get('gspi_score', 0.0)
        flx_score = nprs_results.get('flx_score', 0.0)
        
        # Strongman threat modifiers
        auth_risk_multiplier = {
            'CRITICAL': 1.5,
            'HIGH': 1.3,
            'MODERATE': 1.1,
            'LOW': 1.0
        }[strongman_analysis['authoritarian_risk_level']]
        
        overton_manipulation_bonus = strongman_analysis['overton_manipulation_potential'] * 0.3
        democratic_erosion_penalty = len(strongman_analysis['democratic_erosion_indicators']) * 0.1
        
        # Enhanced scores
        enhanced_entropy = min(1.0, entropy_score * auth_risk_multiplier + overton_manipulation_bonus)
        enhanced_gspi = min(100, gspi_score * auth_risk_multiplier + democratic_erosion_penalty * 20)
        enhanced_flx = min(1.0, flx_score + strongman_analysis['overton_manipulation_potential'] * 0.2)
        
        # Enhanced classification logic
        if (enhanced_entropy > 0.8 or enhanced_gspi > 90 or 
            strongman_analysis['authoritarian_risk_level'] == 'CRITICAL'):
            enhanced_classification = {
                'label': 'Authoritarian Disinformation Campaign',
                'risk_band': 'Red',
                'threat_level': 'CRITICAL',
                'description': 'High-confidence strongman propaganda with significant democratic threat'
            }
        elif (enhanced_entropy > 0.6 or enhanced_gspi > 75 or 
              strongman_analysis['authoritarian_risk_level'] == 'HIGH'):
            enhanced_classification = {
                'label': 'Hostile Strongman Narrative',
                'risk_band': 'Amber',
                'threat_level': 'HIGH',
                'description': 'Authoritarian propaganda patterns with moderate democratic threat'
            }
        elif strongman_analysis['authoritarian_risk_level'] == 'MODERATE':
            enhanced_classification = {
                'label': 'Potential Authoritarian Influence',
                'risk_band': 'Yellow',
                'threat_level': 'MODERATE',
                'description': 'Some strongman characteristics requiring monitoring'
            }
        else:
            enhanced_classification = {
                'label': 'Low Authoritarian Risk',
                'risk_band': 'Green',
                'threat_level': 'LOW',
                'description': 'Minimal strongman propaganda indicators detected'
            }
        
        # Add specific threat vectors
        enhanced_classification['threat_vectors'] = [
            pattern['pattern'] for pattern in strongman_analysis['strongman_patterns_detected']
            if pattern['score'] > 0.5
        ]
        
        enhanced_classification['countermeasure_priority'] = self._generate_countermeasure_priorities(
            strongman_analysis, enhanced_classification['threat_level']
        )
        
        return enhanced_classification
    
    def _generate_countermeasure_priorities(self, strongman_analysis: Dict[str, Any], threat_level: str) -> List[str]:
        """Generate prioritized countermeasures based on strongman threat analysis"""
        
        priorities = []
        
        if threat_level in ['CRITICAL', 'HIGH']:
            priorities.extend([
                'Immediate fact-checking and debunking',
                'Counter-narrative development and amplification',
                'Social media platform coordination for content moderation'
            ])
        
        if 'democracy_delegitimization' in [p['pattern'] for p in strongman_analysis['strongman_patterns_detected']]:
            priorities.append('Strengthen institutional credibility messaging')
        
        if 'enemy_identification' in [p['pattern'] for p in strongman_analysis['strongman_patterns_detected']]:
            priorities.append('Unity and bridge-building counter-narratives')
        
        if strongman_analysis['overton_manipulation_potential'] > 0.6:
            priorities.append('Media literacy education on manipulation techniques')
        
        if len(strongman_analysis['democratic_erosion_indicators']) > 1:
            priorities.append('Democratic resilience and civic engagement programs')
        
        return priorities