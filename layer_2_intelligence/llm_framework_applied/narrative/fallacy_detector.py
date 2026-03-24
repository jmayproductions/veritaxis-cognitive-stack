"""
Fallacy Detector Module
======================

Implements fallacy detection and percentage distribution (FDS/FDP) from Veritaxis NPRS system.
Detects and categorizes logical fallacies for narrative integrity assessment.
"""

from typing import Any, Dict, List, Optional, Tuple
import re
from collections import Counter
from ..base_module import BaseModule

class FallacyDetectorModule(BaseModule):
    """Fallacy Detection System for logical fallacy identification and analysis"""
    
    def __init__(self):
        super().__init__(
            name="fallacy_detector",
            version="1.0.0",
            category="narrative"
        )
        self.description = "FDS/FDP system for logical fallacy detection and categorization"
        self.required_inputs = ["text"]
        self.dependencies = []
        self.tags = ["fallacy", "fds", "fdp", "logic", "argument-analysis", "rhetoric"]
        
        # Comprehensive fallacy patterns from Veritaxis documentation
        self.fallacy_patterns = {
            "Ad Hominem": {
                "patterns": [
                    r'\b(you are|he is|she is)\s+(stupid|wrong|lying|ignorant|an idiot|a fool)\b',
                    r'\b(idiot|moron|fool|loser|dummy|clown)\b',
                    r'\btypical\s+(liberal|conservative|democrat|republican|leftist|right-winger)\b',
                    r'\bonly\s+(idiots|fools|morons)\s+would\b',
                    r'\byou\'re\s+(just|obviously|clearly)\s+(wrong|stupid|biased)\b',
                    r'\bwhat\s+an?\s+(idiot|moron|fool)\b'
                ],
                "severity": 0.8,
                "category": "Personal Attack",
                "description": "Attacking the person rather than their argument"
            },
            "Deflection": {
                "patterns": [
                    r'\bwhat about\b',
                    r'\bbut (what about|they|you|he|she)\b',
                    r'\bthat\'s not the point\b',
                    r'\blet\'s talk about\b.*\binstead\b',
                    r'\byou\'re changing the subject\b',
                    r'\bwhy don\'t we discuss\b',
                    r'\bthat\'s beside the point\b'
                ],
                "severity": 0.6,
                "category": "Evasion",
                "description": "Avoiding the issue by changing the subject"
            },
            "Strawman": {
                "patterns": [
                    r'\bso you\'re saying\b',
                    r'\byou think that\b',
                    r'\byour position is\b',
                    r'\bwhat you\'re really saying\b',
                    r'\byou believe\b.*\bthat\b',
                    r'\byou want\b.*\bto\b',
                    r'\byou\'re arguing\b.*\bthat\b'
                ],
                "severity": 0.9,
                "category": "Misrepresentation",
                "description": "Misrepresenting someone's argument to make it easier to attack"
            },
            "False Dichotomy": {
                "patterns": [
                    r'\beither.*or\b',
                    r'\bonly two (choices|options)\b',
                    r'\byou\'re either\b.*\bor\b',
                    r'\bif you\'re not\b.*\bthen you\'re\b',
                    r'\bthere are only\b.*\boptions\b',
                    r'\bit\'s (black|white)\b.*\bor\b'
                ],
                "severity": 0.7,
                "category": "False Choice",
                "description": "Presenting only two options when more exist"
            },
            "Appeal to Emotion": {
                "patterns": [
                    r'\bthink of the children\b',
                    r'\bhow can you\b',
                    r'\bimagine if\b',
                    r'\bwould you want\b',
                    r'\bwhat if it was your\b',
                    r'\bfor the sake of\b',
                    r'\bif you care about\b'
                ],
                "severity": 0.5,
                "category": "Emotional Manipulation",
                "description": "Appealing to emotions rather than logic"
            },
            "Appeal to Authority": {
                "patterns": [
                    r'\bexperts say\b',
                    r'\bscientists agree\b',
                    r'\bstudies show\b',
                    r'\bresearch proves\b',
                    r'\ball scientists\b',
                    r'\bthe consensus is\b',
                    r'\bauthorities confirm\b'
                ],
                "severity": 0.4,
                "category": "False Authority",
                "description": "Appealing to authority without proper justification"
            },
            "Bandwagon": {
                "patterns": [
                    r'\beveryone knows\b',
                    r'\ball reasonable people\b',
                    r'\bobviously\b',
                    r'\bit\'s common sense\b',
                    r'\bany intelligent person\b',
                    r'\bmost people agree\b',
                    r'\bthe majority believes\b'
                ],
                "severity": 0.6,
                "category": "Popular Opinion",
                "description": "Arguing something is true because many people believe it"
            },
            "Slippery Slope": {
                "patterns": [
                    r'\bif we allow\b.*\bthen\b',
                    r'\bthis will lead to\b',
                    r'\bnext thing you know\b',
                    r'\bwhere will it end\b',
                    r'\bthe logical conclusion\b',
                    r'\bit\'s a slippery slope\b'
                ],
                "severity": 0.7,
                "category": "False Causation",
                "description": "Assuming one event will lead to extreme consequences"
            },
            "Circular Reasoning": {
                "patterns": [
                    r'\bbecause\b.*\bsaid so\b',
                    r'\bit\'s true because\b.*\bit\'s true\b',
                    r'\bthe reason is\b.*\bbecause\b',
                    r'\bobviously true\b.*\bbecause\b.*\bobvious\b'
                ],
                "severity": 0.8,
                "category": "Logical Error",
                "description": "Using the conclusion as evidence for the premise"
            },
            "Red Herring": {
                "patterns": [
                    r'\bbut the real issue\b',
                    r'\bwhat really matters\b',
                    r'\bthe important thing\b',
                    r'\bwe should focus on\b',
                    r'\bthe bigger picture\b',
                    r'\blet\'s not forget\b'
                ],
                "severity": 0.6,
                "category": "Distraction",
                "description": "Introducing irrelevant information to distract from the argument"
            },
            "False Cause": {
                "patterns": [
                    r'\bbecause of\b.*\btherefore\b',
                    r'\bafter\b.*\bso\b',
                    r'\bsince\b.*\bmust be\b',
                    r'\bthis caused\b',
                    r'\bthe reason for\b.*\bis\b'
                ],
                "severity": 0.7,
                "category": "Causal Error",
                "description": "Assuming causation from correlation"
            },
            "Appeal to Ignorance": {
                "patterns": [
                    r'\byou can\'t prove\b',
                    r'\bno evidence against\b',
                    r'\bno one has shown\b',
                    r'\bif you can\'t prove\b.*\bthen\b',
                    r'\babsence of evidence\b'
                ],
                "severity": 0.6,
                "category": "Burden of Proof",
                "description": "Arguing something is true because it hasn't been proven false"
            }
        }
        
        # Contextual modifiers that affect fallacy interpretation
        self.context_modifiers = {
            "qualifier_words": [
                "seems", "appears", "might", "could", "possibly", "perhaps",
                "likely", "probably", "allegedly", "reportedly"
            ],
            "absolute_words": [
                "always", "never", "all", "none", "every", "completely",
                "totally", "absolutely", "definitely", "certainly"
            ],
            "emotional_intensifiers": [
                "very", "extremely", "incredibly", "absolutely", "completely",
                "utterly", "totally", "obviously", "clearly"
            ]
        }
        
    def execute(self, inputs: Dict[str, Any], config: Optional[Dict] = None) -> Dict[str, Any]:
        """Execute fallacy detection and analysis"""
        try:
            text = inputs["text"]
            config = config or {}
            
            # Detect all fallacies
            fallacy_detections = self._detect_fallacies(text)
            
            # Calculate FDS (Fallacy Density Score)
            fds_analysis = self._calculate_fds(fallacy_detections, text)
            
            # Calculate FDP (Fallacy Distribution Percentage)
            fdp_analysis = self._calculate_fdp(fallacy_detections)
            
            # Analyze fallacy patterns
            pattern_analysis = self._analyze_fallacy_patterns(fallacy_detections, text)
            
            # Assess argument quality
            argument_quality = self._assess_argument_quality(
                fallacy_detections, fds_analysis, pattern_analysis
            )
            
            # Generate detailed report
            fallacy_report = self._generate_fallacy_report(
                fallacy_detections, fds_analysis, fdp_analysis, 
                pattern_analysis, argument_quality
            )
            
            output = {
                "fds_score": fds_analysis["density_score"],
                "fdp_breakdown": fdp_analysis["percentage_breakdown"],
                "fallacy_detections": fallacy_detections,
                "fds_analysis": fds_analysis,
                "fdp_analysis": fdp_analysis,
                "pattern_analysis": pattern_analysis,
                "argument_quality": argument_quality,
                "fallacy_report": fallacy_report,
                "total_fallacies": sum(d["count"] for d in fallacy_detections.values()),
                "unique_fallacy_types": len([d for d in fallacy_detections.values() if d["count"] > 0])
            }
            
            self.log_execution(inputs, output, True)
            return self.format_output(output)
            
        except Exception as e:
            error_output = {"error": str(e), "step": "fallacy_detection"}
            self.log_execution(inputs, error_output, False)
            return self.format_output(error_output, "error")
    
    def _detect_fallacies(self, text: str) -> Dict[str, Dict[str, Any]]:
        """Detect all fallacy types in text"""
        detections = {}
        
        for fallacy_name, fallacy_data in self.fallacy_patterns.items():
            matches = []
            total_count = 0
            
            for pattern in fallacy_data["patterns"]:
                found_matches = list(re.finditer(pattern, text, re.IGNORECASE))
                for match in found_matches:
                    matches.append({
                        "text": match.group(),
                        "start": match.start(),
                        "end": match.end(),
                        "pattern": pattern,
                        "context": self._extract_context(text, match.start(), match.end())
                    })
                total_count += len(found_matches)
            
            detections[fallacy_name] = {
                "count": total_count,
                "matches": matches,
                "severity": fallacy_data["severity"],
                "category": fallacy_data["category"],
                "description": fallacy_data["description"],
                "weighted_score": total_count * fallacy_data["severity"]
            }
        
        return detections
    
    def _calculate_fds(self, detections: Dict, text: str) -> Dict[str, Any]:
        """Calculate Fallacy Density Score"""
        word_count = len(text.split())
        total_fallacies = sum(d["count"] for d in detections.values())
        total_weighted_score = sum(d["weighted_score"] for d in detections.values())
        
        # Basic density (fallacies per 100 words)
        basic_density = (total_fallacies / max(1, word_count)) * 100
        
        # Weighted density (considers fallacy severity)
        weighted_density = (total_weighted_score / max(1, word_count)) * 100
        
        # Normalized FDS score (0-10 scale)
        fds_score = min(10.0, weighted_density * 2)  # Scale factor for practical range
        
        # Density classification
        if fds_score >= 8:
            density_level = "Extreme"
        elif fds_score >= 6:
            density_level = "High"
        elif fds_score >= 4:
            density_level = "Moderate"
        elif fds_score >= 2:
            density_level = "Low"
        else:
            density_level = "Minimal"
        
        return {
            "density_score": fds_score,
            "density_level": density_level,
            "basic_density": basic_density,
            "weighted_density": weighted_density,
            "total_fallacies": total_fallacies,
            "word_count": word_count,
            "fallacies_per_sentence": total_fallacies / max(1, len(re.split(r'[.!?]+', text)))
        }
    
    def _calculate_fdp(self, detections: Dict) -> Dict[str, Any]:
        """Calculate Fallacy Distribution Percentage"""
        total_fallacies = sum(d["count"] for d in detections.values())
        
        if total_fallacies == 0:
            return {
                "percentage_breakdown": {},
                "dominant_fallacy": "None",
                "fallacy_diversity": 0.0,
                "distribution_entropy": 0.0
            }
        
        # Calculate percentages
        percentage_breakdown = {}
        for fallacy_name, data in detections.items():
            if data["count"] > 0:
                percentage = (data["count"] / total_fallacies) * 100
                percentage_breakdown[fallacy_name] = f"{percentage:.1f}%"
        
        # Find dominant fallacy
        dominant_fallacy = max(detections.items(), key=lambda x: x[1]["count"])[0]
        
        # Calculate fallacy diversity (how many different types are present)
        active_fallacies = len([d for d in detections.values() if d["count"] > 0])
        fallacy_diversity = active_fallacies / len(self.fallacy_patterns)
        
        # Calculate distribution entropy (evenness of distribution)
        distribution_entropy = self._calculate_distribution_entropy(
            [d["count"] for d in detections.values() if d["count"] > 0]
        )
        
        return {
            "percentage_breakdown": percentage_breakdown,
            "dominant_fallacy": dominant_fallacy,
            "fallacy_diversity": fallacy_diversity,
            "distribution_entropy": distribution_entropy,
            "active_fallacy_types": active_fallacies
        }
    
    def _analyze_fallacy_patterns(self, detections: Dict, text: str) -> Dict[str, Any]:
        """Analyze patterns in fallacy usage"""
        # Categorize fallacies by type
        categories = {}
        for fallacy_name, data in detections.items():
            category = data["category"]
            if category not in categories:
                categories[category] = {"count": 0, "fallacies": []}
            categories[category]["count"] += data["count"]
            if data["count"] > 0:
                categories[category]["fallacies"].append(fallacy_name)
        
        # Find dominant category
        dominant_category = max(categories.items(), key=lambda x: x[1]["count"])[0] if categories else "None"
        
        # Analyze contextual modifiers
        context_analysis = self._analyze_context_modifiers(text)
        
        # Detect argument structure
        structure_analysis = self._analyze_argument_structure(detections, text)
        
        # Calculate manipulation indicators
        manipulation_score = self._calculate_manipulation_score(detections, context_analysis)
        
        return {
            "category_breakdown": categories,
            "dominant_category": dominant_category,
            "context_analysis": context_analysis,
            "structure_analysis": structure_analysis,
            "manipulation_score": manipulation_score,
            "fallacy_clustering": self._detect_fallacy_clustering(detections)
        }
    
    def _assess_argument_quality(self, detections: Dict, fds: Dict, patterns: Dict) -> Dict[str, Any]:
        """Assess overall argument quality"""
        # Base quality score (starts at 100, deductions for problems)
        quality_score = 100.0
        
        # FDS penalty
        quality_score -= fds["density_score"] * 8  # Up to 80 point penalty
        
        # Severe fallacy penalty
        severe_fallacies = sum(1 for d in detections.values() 
                             if d["count"] > 0 and d["severity"] >= 0.8)
        quality_score -= severe_fallacies * 5
        
        # Manipulation penalty
        quality_score -= patterns["manipulation_score"] * 20
        
        # Diversity bonus (using different fallacy types is worse)
        diversity_penalty = patterns["category_breakdown"] and len(patterns["category_breakdown"]) * 2
        quality_score -= diversity_penalty
        
        # Clamp to 0-100
        quality_score = max(0.0, min(100.0, quality_score))
        
        # Quality classification
        if quality_score >= 80:
            quality_level = "High"
            description = "Strong argumentative content with minimal logical flaws"
        elif quality_score >= 60:
            quality_level = "Good"
            description = "Generally sound arguments with some logical issues"
        elif quality_score >= 40:
            quality_level = "Poor"
            description = "Significant logical flaws and argumentative problems"
        elif quality_score >= 20:
            quality_level = "Very Poor"
            description = "Heavily flawed arguments with many logical errors"
        else:
            quality_level = "Extremely Poor"
            description = "Severely compromised logical integrity"
        
        return {
            "quality_score": quality_score,
            "quality_level": quality_level,
            "description": description,
            "major_issues": self._identify_major_issues(detections, fds, patterns),
            "recommendations": self._generate_recommendations(detections, patterns)
        }
    
    def _extract_context(self, text: str, start: int, end: int, window: int = 50) -> str:
        """Extract context around a match"""
        context_start = max(0, start - window)
        context_end = min(len(text), end + window)
        return text[context_start:context_end].strip()
    
    def _calculate_distribution_entropy(self, counts: List[int]) -> float:
        """Calculate entropy of fallacy distribution"""
        if not counts or sum(counts) == 0:
            return 0.0
        
        total = sum(counts)
        probabilities = [count / total for count in counts]
        entropy = -sum(p * (p and (p * (2.718 ** (1 / p))).bit_length() or 0) for p in probabilities)
        
        # Normalize to 0-1 range
        max_entropy = len(counts) and (len(counts) * (2.718 ** (1 / len(counts)))).bit_length() or 1
        return entropy / max_entropy if max_entropy > 0 else 0.0
    
    def _analyze_context_modifiers(self, text: str) -> Dict[str, Any]:
        """Analyze contextual language modifiers"""
        qualifier_count = sum(text.lower().count(word) for word in self.context_modifiers["qualifier_words"])
        absolute_count = sum(text.lower().count(word) for word in self.context_modifiers["absolute_words"])
        intensifier_count = sum(text.lower().count(word) for word in self.context_modifiers["emotional_intensifiers"])
        
        word_count = len(text.split())
        
        return {
            "qualifier_ratio": qualifier_count / max(1, word_count),
            "absolute_ratio": absolute_count / max(1, word_count),
            "intensifier_ratio": intensifier_count / max(1, word_count),
            "certainty_index": (absolute_count - qualifier_count) / max(1, word_count)
        }
    
    def _analyze_argument_structure(self, detections: Dict, text: str) -> Dict[str, Any]:
        """Analyze the structure of arguments"""
        # Count logical connectors
        connectors = ["therefore", "because", "since", "thus", "hence", "consequently"]
        connector_count = sum(text.lower().count(word) for word in connectors)
        
        # Count evidence markers
        evidence_markers = ["evidence", "data", "study", "research", "proof", "fact"]
        evidence_count = sum(text.lower().count(word) for word in evidence_markers)
        
        # Analyze sentence structure
        sentences = re.split(r'[.!?]+', text)
        avg_sentence_length = sum(len(s.split()) for s in sentences) / max(1, len(sentences))
        
        return {
            "logical_connectors": connector_count,
            "evidence_markers": evidence_count,
            "avg_sentence_length": avg_sentence_length,
            "argument_structure_score": (connector_count + evidence_count) / max(1, len(sentences))
        }
    
    def _calculate_manipulation_score(self, detections: Dict, context: Dict) -> float:
        """Calculate manipulation potential score"""
        manipulation_score = 0.0
        
        # High emotional manipulation fallacies
        emotional_fallacies = ["Appeal to Emotion", "Ad Hominem", "Bandwagon"]
        emotional_count = sum(detections[f]["count"] for f in emotional_fallacies if f in detections)
        manipulation_score += min(1.0, emotional_count / 5)  # Normalize
        
        # High certainty without qualifiers
        if context["certainty_index"] > 0.02:  # More absolutes than qualifiers
            manipulation_score += 0.3
        
        # High intensifier usage
        if context["intensifier_ratio"] > 0.02:
            manipulation_score += 0.2
        
        return min(1.0, manipulation_score)
    
    def _detect_fallacy_clustering(self, detections: Dict) -> Dict[str, Any]:
        """Detect clustering of fallacies"""
        # Find fallacies that appear together frequently
        clustered_fallacies = []
        
        for fallacy_name, data in detections.items():
            if data["count"] >= 2:  # Multiple instances
                clustered_fallacies.append(fallacy_name)
        
        return {
            "clustered_fallacies": clustered_fallacies,
            "clustering_score": len(clustered_fallacies) / len(self.fallacy_patterns)
        }
    
    def _identify_major_issues(self, detections: Dict, fds: Dict, patterns: Dict) -> List[str]:
        """Identify major argumentative issues"""
        issues = []
        
        if fds["density_score"] >= 6:
            issues.append("Extremely high fallacy density")
        
        severe_fallacies = [name for name, data in detections.items() 
                          if data["count"] > 0 and data["severity"] >= 0.8]
        if severe_fallacies:
            issues.append(f"Severe logical fallacies: {', '.join(severe_fallacies)}")
        
        if patterns["manipulation_score"] >= 0.7:
            issues.append("High manipulation indicators")
        
        if patterns["dominant_category"] in ["Personal Attack", "Evasion"]:
            issues.append("Reliance on personal attacks or evasion tactics")
        
        return issues
    
    def _generate_recommendations(self, detections: Dict, patterns: Dict) -> List[str]:
        """Generate improvement recommendations"""
        recommendations = []
        
        # Address dominant fallacy types
        dominant_fallacies = sorted(detections.items(), key=lambda x: x[1]["count"], reverse=True)[:3]
        for fallacy_name, data in dominant_fallacies:
            if data["count"] > 0:
                recommendations.append(f"Reduce {fallacy_name}: {data['description']}")
        
        # Address manipulation
        if patterns["manipulation_score"] >= 0.5:
            recommendations.append("Use more objective language and evidence-based arguments")
        
        # Address structure
        if patterns["structure_analysis"]["evidence_markers"] == 0:
            recommendations.append("Include more factual evidence and data")
        
        return recommendations[:5]  # Top 5 recommendations
    
    def _generate_fallacy_report(self, detections: Dict, fds: Dict, fdp: Dict,
                               patterns: Dict, quality: Dict) -> Dict[str, Any]:
        """Generate comprehensive fallacy report"""
        return {
            "summary": {
                "total_fallacies": sum(d["count"] for d in detections.values()),
                "unique_types": len([d for d in detections.values() if d["count"] > 0]),
                "density_level": fds["density_level"],
                "quality_level": quality["quality_level"]
            },
            "top_fallacies": [
                {"name": name, "count": data["count"], "category": data["category"]}
                for name, data in sorted(detections.items(), key=lambda x: x[1]["count"], reverse=True)[:5]
                if data["count"] > 0
            ],
            "analysis_highlights": [
                f"FDS Score: {fds['density_score']:.1f}/10",
                f"Dominant Category: {patterns['dominant_category']}",
                f"Argument Quality: {quality['quality_score']:.0f}/100",
                f"Manipulation Score: {patterns['manipulation_score']:.2f}"
            ]
        }
    
    def get_detailed_fallacy_report(self, fallacy_data: Dict) -> str:
        """Generate detailed human-readable report"""
        report = f"""
Fallacy Detection Analysis Report
================================
FDS Score: {fallacy_data['fds_score']:.1f}/10 ({fallacy_data['fds_analysis']['density_level']})
Total Fallacies: {fallacy_data['total_fallacies']}
Unique Types: {fallacy_data['unique_fallacy_types']}
Argument Quality: {fallacy_data['argument_quality']['quality_score']:.0f}/100

Fallacy Distribution (FDP):
{chr(10).join(f"• {fallacy}: {percent}" for fallacy, percent in fallacy_data['fdp_breakdown'].items())}

Major Issues:
{chr(10).join(f"• {issue}" for issue in fallacy_data['argument_quality']['major_issues'])}

Recommendations:
{chr(10).join(f"• {rec}" for rec in fallacy_data['argument_quality']['recommendations'])}
"""
        return report