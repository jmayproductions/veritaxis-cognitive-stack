"""
POSE Analyzer Module
===================

Implements POSE analysis (Perception, Origin, Suppression, Emotion) from Veritaxis NPRS system.
Analyzes narrative positioning and context to detect information warfare patterns.
"""

from typing import Any, Dict, List, Optional, Tuple
import re
from collections import Counter
from ..base_module import BaseModule

class POSEAnalyzerModule(BaseModule):
    """POSE analysis for narrative context assessment"""
    
    def __init__(self):
        super().__init__(
            name="pose_analyzer",
            version="1.0.0",
            category="narrative"
        )
        self.description = "POSE analysis engine for narrative positioning and context assessment"
        self.required_inputs = ["text"]
        self.dependencies = []
        self.tags = ["pose", "perception", "origin", "suppression", "emotion", "context-analysis"]
        
        # Perception indicators from Veritaxis documentation
        self.perception_indicators = {
            "contradictory": {
                "patterns": [
                    "contradictory", "conflicting", "different versions", "various accounts",
                    "disputed", "contested", "inconsistent", "mixed reports",
                    "conflicting information", "contradictory evidence"
                ],
                "weight": 1.5,
                "risk_factor": 0.8
            },
            "distorted": {
                "patterns": [
                    "distorted", "biased", "one-sided", "incomplete", "partial",
                    "misleading", "selective", "cherry-picked", "taken out of context",
                    "spin", "propaganda", "manipulated"
                ],
                "weight": 1.7,
                "risk_factor": 0.9
            },
            "clear": {
                "patterns": [
                    "clear", "obvious", "evident", "straightforward", "transparent",
                    "unambiguous", "factual", "documented", "verified", "confirmed"
                ],
                "weight": 0.5,
                "risk_factor": 0.1
            },
            "uncertain": {
                "patterns": [
                    "uncertain", "unclear", "ambiguous", "confusing", "vague",
                    "unconfirmed", "alleged", "reportedly", "supposedly", "claims"
                ],
                "weight": 1.0,
                "risk_factor": 0.4
            }
        }
        
        # Origin source indicators
        self.origin_indicators = {
            "government": {
                "patterns": [
                    "government", "official", "press release", "ministry", "department",
                    "administration", "federal", "state", "municipal", "authorities",
                    "spokesperson", "official statement", "policy", "directive"
                ],
                "credibility": 0.7,
                "control_factor": 0.8
            },
            "anonymous": {
                "patterns": [
                    "anonymous", "unnamed source", "leaked", "whistleblower",
                    "insider", "confidential source", "off the record", "source says",
                    "sources claim", "allegedly", "according to sources"
                ],
                "credibility": 0.3,
                "control_factor": 0.2
            },
            "media": {
                "patterns": [
                    "reported by", "news source", "journalist", "correspondent",
                    "news outlet", "broadcaster", "publication", "newspaper",
                    "magazine", "editor", "newsroom", "breaking news"
                ],
                "credibility": 0.6,
                "control_factor": 0.5
            },
            "social": {
                "patterns": [
                    "social media", "viral", "trending", "shared", "posted",
                    "tweet", "facebook", "instagram", "tiktok", "youtube",
                    "influencer", "user-generated", "grassroots"
                ],
                "credibility": 0.4,
                "control_factor": 0.3
            },
            "academic": {
                "patterns": [
                    "study", "research", "university", "professor", "academic",
                    "peer-reviewed", "journal", "institute", "scholar", "analysis",
                    "data", "statistics", "methodology", "findings"
                ],
                "credibility": 0.8,
                "control_factor": 0.4
            },
            "corporate": {
                "patterns": [
                    "company", "corporation", "business", "industry", "ceo",
                    "executive", "board", "shareholders", "profits", "market",
                    "investment", "revenue", "commercial", "enterprise"
                ],
                "credibility": 0.5,
                "control_factor": 0.6
            }
        }
        
        # Suppression indicators
        self.suppression_indicators = {
            "direct_censorship": {
                "patterns": [
                    "removed", "deleted", "censored", "banned", "taken down",
                    "suspended", "blocked", "restricted", "hidden", "filtered",
                    "moderated", "suppressed", "silenced", "muted"
                ],
                "severity": 1.0
            },
            "platform_action": {
                "patterns": [
                    "fact-checked", "disputed", "misleading label", "warning",
                    "reduced reach", "shadowbanned", "demonetized", "age-restricted",
                    "community guidelines", "terms of service", "violation"
                ],
                "severity": 0.7
            },
            "social_pressure": {
                "patterns": [
                    "cancelled", "boycotted", "shamed", "ostracized", "silenced",
                    "pressure to retract", "forced apology", "social consequences",
                    "public backlash", "outcry"
                ],
                "severity": 0.6
            },
            "legal_pressure": {
                "patterns": [
                    "lawsuit", "legal action", "court order", "injunction",
                    "defamation", "libel", "cease and desist", "subpoena",
                    "legal threat", "litigation"
                ],
                "severity": 0.8
            }
        }
        
        # Emotional positioning indicators
        self.emotion_indicators = {
            "dismissive": {
                "patterns": [
                    "dismissive", "ridiculous", "nonsense", "absurd", "laughable",
                    "conspiracy theory", "debunked", "baseless", "unfounded",
                    "preposterous", "ludicrous", "far-fetched"
                ],
                "intensity": 1.2,
                "manipulation_factor": 0.7
            },
            "soothing": {
                "patterns": [
                    "calm", "reassuring", "nothing to worry", "under control",
                    "safe", "secure", "protected", "normal", "routine",
                    "everything is fine", "no cause for concern", "stable"
                ],
                "intensity": 0.8,
                "manipulation_factor": 0.5
            },
            "aggressive": {
                "patterns": [
                    "outrageous", "unacceptable", "disgusting", "must act", "urgent",
                    "crisis", "emergency", "immediate action", "threat", "danger",
                    "catastrophe", "disaster", "critical", "alarming"
                ],
                "intensity": 1.5,
                "manipulation_factor": 0.9
            },
            "neutral": {
                "patterns": [
                    "reported", "stated", "according to", "data shows", "evidence",
                    "factual", "objective", "documented", "observed", "measured",
                    "recorded", "noted", "indicated"
                ],
                "intensity": 0.3,
                "manipulation_factor": 0.1
            },
            "fearful": {
                "patterns": [
                    "terrifying", "scary", "frightening", "alarming", "concerning",
                    "worrying", "disturbing", "shocking", "devastating", "horrible",
                    "awful", "terrible", "nightmare", "catastrophic"
                ],
                "intensity": 1.3,
                "manipulation_factor": 0.8
            }
        }
        
    def execute(self, inputs: Dict[str, Any], config: Optional[Dict] = None) -> Dict[str, Any]:
        """Execute POSE analysis"""
        try:
            text = inputs["text"]
            config = config or {}
            
            # Analyze each POSE component
            perception_analysis = self._analyze_perception(text)
            origin_analysis = self._analyze_origin(text)
            suppression_analysis = self._analyze_suppression(text)
            emotion_analysis = self._analyze_emotion(text)
            
            # Detect POSE conflicts
            pose_conflicts = self._detect_pose_conflicts(
                perception_analysis, origin_analysis, 
                suppression_analysis, emotion_analysis
            )
            
            # Calculate overall POSE risk score
            pose_risk_score = self._calculate_pose_risk(
                perception_analysis, origin_analysis,
                suppression_analysis, emotion_analysis, pose_conflicts
            )
            
            # Generate POSE summary
            pose_summary = self._generate_pose_summary(
                perception_analysis, origin_analysis,
                suppression_analysis, emotion_analysis
            )
            
            output = {
                "pose": pose_summary,
                "pose_analysis": {
                    "perception": perception_analysis,
                    "origin": origin_analysis,
                    "suppression": suppression_analysis,
                    "emotion": emotion_analysis
                },
                "pose_conflicts": pose_conflicts,
                "pose_risk_score": pose_risk_score,
                "manipulation_indicators": self._detect_manipulation_patterns(
                    perception_analysis, origin_analysis, emotion_analysis
                ),
                "credibility_assessment": self._assess_credibility(origin_analysis, suppression_analysis)
            }
            
            self.log_execution(inputs, output, True)
            return self.format_output(output)
            
        except Exception as e:
            error_output = {"error": str(e), "step": "pose_analysis"}
            self.log_execution(inputs, error_output, False)
            return self.format_output(error_output, "error")
    
    def _analyze_perception(self, text: str) -> Dict[str, Any]:
        """Analyze perception indicators in narrative"""
        perception_scores = {}
        weighted_scores = {}
        total_indicators = 0
        
        for perception_type, data in self.perception_indicators.items():
            count = 0
            for pattern in data["patterns"]:
                count += text.lower().count(pattern.lower())
            
            perception_scores[perception_type] = count
            weighted_scores[perception_type] = count * data["weight"]
            total_indicators += count
        
        # Determine dominant perception
        if total_indicators > 0:
            dominant_perception = max(weighted_scores.items(), key=lambda x: x[1])[0]
            perception_confidence = weighted_scores[dominant_perception] / sum(weighted_scores.values())
        else:
            dominant_perception = "unclear"
            perception_confidence = 0.0
        
        # Calculate perception risk
        perception_risk = 0.0
        if dominant_perception in self.perception_indicators:
            perception_risk = self.perception_indicators[dominant_perception]["risk_factor"]
        
        return {
            "dominant_perception": dominant_perception,
            "perception_confidence": perception_confidence,
            "perception_scores": perception_scores,
            "weighted_scores": weighted_scores,
            "total_indicators": total_indicators,
            "perception_risk": perception_risk
        }
    
    def _analyze_origin(self, text: str) -> Dict[str, Any]:
        """Analyze origin source indicators"""
        origin_scores = {}
        credibility_scores = {}
        control_scores = {}
        total_indicators = 0
        
        for origin_type, data in self.origin_indicators.items():
            count = 0
            for pattern in data["patterns"]:
                count += text.lower().count(pattern.lower())
            
            origin_scores[origin_type] = count
            credibility_scores[origin_type] = count * data["credibility"]
            control_scores[origin_type] = count * data["control_factor"]
            total_indicators += count
        
        # Determine dominant origin
        if total_indicators > 0:
            dominant_origin = max(origin_scores.items(), key=lambda x: x[1])[0]
            origin_confidence = origin_scores[dominant_origin] / total_indicators
            
            # Calculate overall credibility and control
            overall_credibility = sum(credibility_scores.values()) / max(1, total_indicators)
            overall_control = sum(control_scores.values()) / max(1, total_indicators)
        else:
            dominant_origin = "unknown"
            origin_confidence = 0.0
            overall_credibility = 0.5  # Neutral
            overall_control = 0.5      # Neutral
        
        return {
            "dominant_origin": dominant_origin,
            "origin_confidence": origin_confidence,
            "origin_scores": origin_scores,
            "overall_credibility": overall_credibility,
            "overall_control": overall_control,
            "total_indicators": total_indicators,
            "credibility_by_source": credibility_scores,
            "control_by_source": control_scores
        }
    
    def _analyze_suppression(self, text: str) -> Dict[str, Any]:
        """Analyze suppression indicators"""
        suppression_scores = {}
        severity_scores = {}
        total_suppression = 0
        max_severity = 0.0
        
        for suppression_type, data in self.suppression_indicators.items():
            count = 0
            for pattern in data["patterns"]:
                count += text.lower().count(pattern.lower())
            
            suppression_scores[suppression_type] = count
            severity_scores[suppression_type] = count * data["severity"]
            total_suppression += count
            
            if count > 0:
                max_severity = max(max_severity, data["severity"])
        
        # Calculate overall suppression risk
        suppression_risk = min(1.0, sum(severity_scores.values()) / 10)  # Normalize
        
        # Determine suppression status
        if total_suppression == 0:
            suppression_status = "none"
        elif max_severity >= 0.8:
            suppression_status = "severe"
        elif max_severity >= 0.6:
            suppression_status = "moderate"
        else:
            suppression_status = "minor"
        
        return {
            "suppression_status": suppression_status,
            "suppression_risk": suppression_risk,
            "suppression_scores": suppression_scores,
            "severity_scores": severity_scores,
            "total_suppression": total_suppression,
            "max_severity": max_severity,
            "suppression_detected": total_suppression > 0
        }
    
    def _analyze_emotion(self, text: str) -> Dict[str, Any]:
        """Analyze emotional positioning"""
        emotion_scores = {}
        intensity_scores = {}
        manipulation_scores = {}
        total_emotional = 0
        
        for emotion_type, data in self.emotion_indicators.items():
            count = 0
            for pattern in data["patterns"]:
                count += text.lower().count(pattern.lower())
            
            emotion_scores[emotion_type] = count
            intensity_scores[emotion_type] = count * data["intensity"]
            manipulation_scores[emotion_type] = count * data["manipulation_factor"]
            total_emotional += count
        
        # Determine dominant emotion
        if total_emotional > 0:
            dominant_emotion = max(emotion_scores.items(), key=lambda x: x[1])[0]
            emotion_confidence = emotion_scores[dominant_emotion] / total_emotional
            
            # Calculate manipulation potential
            manipulation_potential = sum(manipulation_scores.values()) / max(1, total_emotional)
            emotional_intensity = sum(intensity_scores.values()) / max(1, total_emotional)
        else:
            dominant_emotion = "neutral"
            emotion_confidence = 0.0
            manipulation_potential = 0.0
            emotional_intensity = 0.0
        
        return {
            "dominant_emotion": dominant_emotion,
            "emotion_confidence": emotion_confidence,
            "emotion_scores": emotion_scores,
            "manipulation_potential": manipulation_potential,
            "emotional_intensity": emotional_intensity,
            "total_emotional": total_emotional,
            "emotion_diversity": len([score for score in emotion_scores.values() if score > 0])
        }
    
    def _detect_pose_conflicts(self, perception: Dict, origin: Dict, 
                             suppression: Dict, emotion: Dict) -> List[Dict[str, Any]]:
        """Detect conflicts between POSE components"""
        conflicts = []
        
        # Perception-Suppression conflicts
        if (perception["dominant_perception"] in ["contradictory", "distorted"] and 
            suppression["suppression_detected"]):
            conflicts.append({
                "type": "perception_suppression",
                "description": "Narrative perceived as contradictory/distorted with suppression indicators",
                "severity": 0.8,
                "components": ["perception", "suppression"]
            })
        
        # Origin-Suppression conflicts  
        if (origin["dominant_origin"] == "anonymous" and suppression["suppression_detected"]):
            conflicts.append({
                "type": "origin_suppression",
                "description": "Anonymous sources with suppression indicators",
                "severity": 0.7,
                "components": ["origin", "suppression"]
            })
        
        # Emotion-Origin conflicts
        if (emotion["dominant_emotion"] in ["dismissive", "aggressive"] and 
            origin["dominant_origin"] in ["government", "corporate"]):
            conflicts.append({
                "type": "emotion_origin",
                "description": "Aggressive/dismissive tone from official sources",
                "severity": 0.6,
                "components": ["emotion", "origin"]
            })
        
        # High credibility with high manipulation
        if (origin["overall_credibility"] > 0.7 and emotion["manipulation_potential"] > 0.7):
            conflicts.append({
                "type": "credibility_manipulation",
                "description": "High credibility source with high manipulation indicators",
                "severity": 0.9,
                "components": ["origin", "emotion"]
            })
        
        # Clear perception with suppression
        if (perception["dominant_perception"] == "clear" and suppression["suppression_detected"]):
            conflicts.append({
                "type": "clarity_suppression",
                "description": "Clear narrative with suppression indicators (potential censorship)",
                "severity": 0.8,
                "components": ["perception", "suppression"]
            })
        
        return conflicts
    
    def _calculate_pose_risk(self, perception: Dict, origin: Dict,
                           suppression: Dict, emotion: Dict, conflicts: List[Dict]) -> float:
        """Calculate overall POSE risk score"""
        risk_score = 0.0
        
        # Component risk contributions
        risk_score += perception["perception_risk"] * 0.25
        risk_score += (1 - origin["overall_credibility"]) * 0.25  # Lower credibility = higher risk
        risk_score += suppression["suppression_risk"] * 0.25
        risk_score += emotion["manipulation_potential"] * 0.25
        
        # Conflict penalties
        conflict_penalty = sum(conflict["severity"] for conflict in conflicts) * 0.1
        risk_score += min(0.3, conflict_penalty)  # Cap conflict penalty
        
        return min(1.0, risk_score)
    
    def _generate_pose_summary(self, perception: Dict, origin: Dict,
                             suppression: Dict, emotion: Dict) -> Dict[str, str]:
        """Generate POSE summary for output"""
        return {
            "perception": perception["dominant_perception"],
            "origin": origin["dominant_origin"], 
            "suppression": suppression["suppression_status"],
            "emotion": emotion["dominant_emotion"]
        }
    
    def _detect_manipulation_patterns(self, perception: Dict, origin: Dict, emotion: Dict) -> List[str]:
        """Detect specific manipulation patterns"""
        patterns = []
        
        if perception["dominant_perception"] == "distorted":
            patterns.append("Distorted perception framing")
        
        if origin["dominant_origin"] == "anonymous" and origin["origin_confidence"] > 0.7:
            patterns.append("Heavy reliance on anonymous sources")
        
        if emotion["manipulation_potential"] > 0.6:
            patterns.append("High emotional manipulation indicators")
        
        if emotion["dominant_emotion"] in ["dismissive", "aggressive"]:
            patterns.append("Aggressive or dismissive emotional positioning")
        
        if origin["overall_control"] > 0.7:
            patterns.append("High control factor in source origins")
        
        return patterns
    
    def _assess_credibility(self, origin: Dict, suppression: Dict) -> Dict[str, Any]:
        """Assess overall narrative credibility"""
        base_credibility = origin["overall_credibility"]
        
        # Suppression reduces credibility
        suppression_penalty = suppression["suppression_risk"] * 0.3
        adjusted_credibility = max(0.0, base_credibility - suppression_penalty)
        
        # Credibility classification
        if adjusted_credibility >= 0.8:
            credibility_level = "High"
        elif adjusted_credibility >= 0.6:
            credibility_level = "Moderate"
        elif adjusted_credibility >= 0.4:
            credibility_level = "Low"
        else:
            credibility_level = "Very Low"
        
        return {
            "base_credibility": base_credibility,
            "adjusted_credibility": adjusted_credibility,
            "credibility_level": credibility_level,
            "suppression_impact": suppression_penalty,
            "primary_source": origin["dominant_origin"]
        }
    
    def get_pose_report(self, pose_data: Dict) -> str:
        """Generate human-readable POSE report"""
        pose = pose_data["pose"]
        conflicts = pose_data["pose_conflicts"]
        risk_score = pose_data["pose_risk_score"]
        
        report = f"""
POSE Analysis Report
===================
Overall Risk Score: {risk_score:.3f}

POSE Components:
- Perception: {pose['perception']}
- Origin: {pose['origin']}
- Suppression: {pose['suppression']}
- Emotion: {pose['emotion']}

Detected Conflicts: {len(conflicts)}
{chr(10).join(f"• {conflict['description']} (Severity: {conflict['severity']:.1f})" for conflict in conflicts)}

Manipulation Patterns:
{chr(10).join(f"• {pattern}" for pattern in pose_data['manipulation_indicators'])}

Credibility Assessment: {pose_data['credibility_assessment']['credibility_level']}
- Base Credibility: {pose_data['credibility_assessment']['base_credibility']:.2f}
- Adjusted Credibility: {pose_data['credibility_assessment']['adjusted_credibility']:.2f}
"""
        return report