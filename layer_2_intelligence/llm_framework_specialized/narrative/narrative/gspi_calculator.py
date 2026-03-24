"""
GSPI Calculator Module
=====================

Implements Global Signal Pressure Index calculation from Veritaxis NPRS system.
Measures information environment pressure through coverage concentration, censorship events, and signal lock.
"""

from typing import Any, Dict, List, Optional, Tuple
import re
from datetime import datetime
from ..base_module import BaseModule

class GSPICalculatorModule(BaseModule):
    """Global Signal Pressure Index calculator"""
    
    def __init__(self):
        super().__init__(
            name="gspi_calculator",
            version="1.0.0",
            category="narrative"
        )
        self.description = "Global Signal Pressure Index for measuring information environment pressure"
        self.required_inputs = ["text"]
        self.dependencies = []
        self.tags = ["gspi", "signal-pressure", "coverage-analysis", "censorship", "information-warfare"]
        
        # Coverage concentration indicators
        self.coverage_indicators = {
            "mainstream_media": {
                "patterns": [
                    "cnn", "bbc", "reuters", "ap news", "associated press", "npr",
                    "nbc", "abc", "cbs", "fox news", "msnbc", "new york times",
                    "washington post", "wall street journal", "guardian", "financial times",
                    "mainstream media", "major outlets", "traditional media"
                ],
                "concentration_factor": 1.5,
                "signal_strength": 0.8
            },
            "alternative_media": {
                "patterns": [
                    "alternative", "independent", "citizen journalist", "blog",
                    "podcast", "substack", "medium", "independent media",
                    "alternative news", "grassroots", "crowdsourced", "user-generated"
                ],
                "concentration_factor": 0.7,
                "signal_strength": 0.4
            },
            "social_platforms": {
                "patterns": [
                    "twitter", "facebook", "instagram", "tiktok", "youtube",
                    "reddit", "telegram", "discord", "social media", "viral",
                    "trending", "hashtag", "influencer", "creator"
                ],
                "concentration_factor": 1.0,
                "signal_strength": 0.5
            },
            "government_sources": {
                "patterns": [
                    "government", "official", "ministry", "department", "administration",
                    "federal", "state", "municipal", "authorities", "spokesperson",
                    "press secretary", "official statement", "white house", "congress"
                ],
                "concentration_factor": 1.8,
                "signal_strength": 0.9
            },
            "academic_sources": {
                "patterns": [
                    "university", "research", "study", "professor", "academic",
                    "institute", "think tank", "scholar", "peer-reviewed",
                    "journal", "analysis", "expert", "specialist"
                ],
                "concentration_factor": 0.5,
                "signal_strength": 0.7
            }
        }
        
        # Censorship event indicators
        self.censorship_indicators = {
            "platform_removal": {
                "patterns": [
                    "removed", "deleted", "taken down", "suspended", "banned",
                    "blocked", "restricted", "hidden", "suppressed", "censored"
                ],
                "severity": 1.0,
                "pressure_impact": 15
            },
            "content_labeling": {
                "patterns": [
                    "fact-checked", "disputed", "misleading", "warning label",
                    "context added", "flagged", "reviewed", "community note"
                ],
                "severity": 0.6,
                "pressure_impact": 8
            },
            "reach_limitation": {
                "patterns": [
                    "shadowban", "reduced reach", "algorithm change", "visibility limited",
                    "engagement throttled", "distribution limited", "reach restricted"
                ],
                "severity": 0.7,
                "pressure_impact": 10
            },
            "demonetization": {
                "patterns": [
                    "demonetized", "ad revenue removed", "monetization suspended",
                    "income restricted", "payment blocked", "revenue limited"
                ],
                "severity": 0.8,
                "pressure_impact": 12
            },
            "account_action": {
                "patterns": [
                    "account suspended", "profile restricted", "user banned",
                    "posting limited", "features disabled", "timeout", "muted"
                ],
                "severity": 0.9,
                "pressure_impact": 14
            }
        }
        
        # Government alignment indicators
        self.government_alignment = {
            "supportive": {
                "patterns": [
                    "government confirms", "officials support", "policy aligned",
                    "administration backs", "endorsed by", "official approval",
                    "government statement supports", "authorities agree"
                ],
                "alignment_score": 1.0
            },
            "neutral": {
                "patterns": [
                    "government monitoring", "under review", "being evaluated",
                    "officials studying", "no comment", "assessment ongoing"
                ],
                "alignment_score": 0.5
            },
            "contradictory": {
                "patterns": [
                    "contradicts official", "disputes government", "challenges policy",
                    "opposes administration", "contrary to official", "questions authority",
                    "against government position", "conflicts with policy"
                ],
                "alignment_score": -1.0
            }
        }
        
        # Public response indicators
        self.public_response = {
            "support": {
                "patterns": [
                    "public support", "widespread approval", "popular backing",
                    "community endorsement", "broad acceptance", "general agreement"
                ],
                "response_factor": -0.5  # Reduces pressure
            },
            "neutral": {
                "patterns": [
                    "mixed reaction", "divided opinion", "various responses",
                    "some support", "debate ongoing", "discussion continues"
                ],
                "response_factor": 0.0
            },
            "backlash": {
                "patterns": [
                    "public outrage", "backlash", "criticism", "controversy",
                    "public anger", "widespread criticism", "negative reaction",
                    "public pushback", "community outrage", "strong opposition"
                ],
                "response_factor": 1.0  # Increases pressure
            }
        }
        
    def execute(self, inputs: Dict[str, Any], config: Optional[Dict] = None) -> Dict[str, Any]:
        """Execute GSPI calculation"""
        try:
            text = inputs["text"]
            config = config or {}
            
            # Calculate coverage concentration
            coverage_analysis = self._analyze_coverage_concentration(text)
            
            # Analyze censorship events
            censorship_analysis = self._analyze_censorship_events(text)
            
            # Assess government alignment
            alignment_analysis = self._analyze_government_alignment(text)
            
            # Evaluate public response
            response_analysis = self._analyze_public_response(text)
            
            # Calculate base GSPI score
            base_gspi = self._calculate_base_gspi(
                coverage_analysis, censorship_analysis,
                alignment_analysis, response_analysis
            )
            
            # Apply signal lock detection
            signal_lock_analysis = self._detect_signal_lock(
                coverage_analysis, censorship_analysis, base_gspi
            )
            
            # Calculate final GSPI score
            final_gspi = self._calculate_final_gspi(
                base_gspi, signal_lock_analysis, config
            )
            
            # Generate pressure assessment
            pressure_assessment = self._assess_pressure_level(final_gspi)
            
            output = {
                "gspi_score": final_gspi,
                "pressure_level": pressure_assessment["level"],
                "signal_lock": signal_lock_analysis["signal_lock_detected"],
                "coverage_analysis": coverage_analysis,
                "censorship_analysis": censorship_analysis,
                "alignment_analysis": alignment_analysis,
                "response_analysis": response_analysis,
                "signal_lock_analysis": signal_lock_analysis,
                "pressure_assessment": pressure_assessment,
                "gspi_components": self._breakdown_gspi_components(
                    coverage_analysis, censorship_analysis, alignment_analysis, response_analysis
                )
            }
            
            self.log_execution(inputs, output, True)
            return self.format_output(output)
            
        except Exception as e:
            error_output = {"error": str(e), "step": "gspi_calculation"}
            self.log_execution(inputs, error_output, False)
            return self.format_output(error_output, "error")
    
    def _analyze_coverage_concentration(self, text: str) -> Dict[str, Any]:
        """Analyze coverage concentration patterns"""
        coverage_scores = {}
        concentration_factors = {}
        signal_strengths = {}
        total_coverage = 0
        
        for source_type, data in self.coverage_indicators.items():
            count = 0
            for pattern in data["patterns"]:
                count += text.lower().count(pattern.lower())
            
            coverage_scores[source_type] = count
            concentration_factors[source_type] = count * data["concentration_factor"]
            signal_strengths[source_type] = count * data["signal_strength"]
            total_coverage += count
        
        # Calculate concentration metrics
        if total_coverage > 0:
            # Dominant source type
            dominant_source = max(coverage_scores.items(), key=lambda x: x[1])[0]
            
            # Coverage diversity (lower = more concentrated)
            active_sources = len([score for score in coverage_scores.values() if score > 0])
            coverage_diversity = active_sources / len(self.coverage_indicators)
            
            # Mainstream concentration ratio
            mainstream_count = coverage_scores.get("mainstream_media", 0) + coverage_scores.get("government_sources", 0)
            mainstream_ratio = mainstream_count / max(1, total_coverage)
            
            # Overall signal strength
            overall_signal_strength = sum(signal_strengths.values()) / max(1, total_coverage)
            
            # Concentration score (higher = more concentrated = higher pressure)
            concentration_score = (
                (1 - coverage_diversity) * 0.4 +  # Low diversity increases concentration
                mainstream_ratio * 0.4 +           # High mainstream ratio increases concentration
                overall_signal_strength * 0.2      # High signal strength increases concentration
            )
        else:
            dominant_source = "unknown"
            coverage_diversity = 0.0
            mainstream_ratio = 0.0
            overall_signal_strength = 0.0
            concentration_score = 0.0
        
        return {
            "dominant_source": dominant_source,
            "coverage_scores": coverage_scores,
            "total_coverage": total_coverage,
            "coverage_diversity": coverage_diversity,
            "mainstream_ratio": mainstream_ratio,
            "concentration_score": concentration_score,
            "overall_signal_strength": overall_signal_strength,
            "active_source_types": active_sources if total_coverage > 0 else 0
        }
    
    def _analyze_censorship_events(self, text: str) -> Dict[str, Any]:
        """Analyze censorship and suppression events"""
        censorship_scores = {}
        pressure_impacts = {}
        total_events = 0
        max_severity = 0.0
        
        for event_type, data in self.censorship_indicators.items():
            count = 0
            for pattern in data["patterns"]:
                count += text.lower().count(pattern.lower())
            
            censorship_scores[event_type] = count
            pressure_impacts[event_type] = count * data["pressure_impact"]
            total_events += count
            
            if count > 0:
                max_severity = max(max_severity, data["severity"])
        
        # Calculate censorship pressure
        total_pressure_impact = sum(pressure_impacts.values())
        
        # Determine censorship level
        if total_events == 0:
            censorship_level = "none"
        elif max_severity >= 0.9:
            censorship_level = "severe"
        elif max_severity >= 0.7:
            censorship_level = "moderate"
        else:
            censorship_level = "minor"
        
        return {
            "censorship_level": censorship_level,
            "total_events": total_events,
            "max_severity": max_severity,
            "total_pressure_impact": total_pressure_impact,
            "censorship_scores": censorship_scores,
            "pressure_impacts": pressure_impacts,
            "censorship_detected": total_events > 0
        }
    
    def _analyze_government_alignment(self, text: str) -> Dict[str, Any]:
        """Analyze government position alignment"""
        alignment_scores = {}
        weighted_alignment = 0.0
        total_alignment_indicators = 0
        
        for alignment_type, data in self.government_alignment.items():
            count = 0
            for pattern in data["patterns"]:
                count += text.lower().count(pattern.lower())
            
            alignment_scores[alignment_type] = count
            weighted_alignment += count * data["alignment_score"]
            total_alignment_indicators += count
        
        # Calculate alignment metrics
        if total_alignment_indicators > 0:
            # Average alignment score (-1 to 1)
            avg_alignment = weighted_alignment / total_alignment_indicators
            
            # Determine alignment status
            if avg_alignment > 0.3:
                alignment_status = "supportive"
            elif avg_alignment < -0.3:
                alignment_status = "contradictory"
            else:
                alignment_status = "neutral"
        else:
            avg_alignment = 0.0
            alignment_status = "unknown"
        
        # Calculate government pressure factor
        # Contradictory alignment increases pressure
        government_pressure = max(0, -avg_alignment) * 15  # 0-15 points
        
        return {
            "alignment_status": alignment_status,
            "avg_alignment": avg_alignment,
            "alignment_scores": alignment_scores,
            "total_indicators": total_alignment_indicators,
            "government_pressure": government_pressure
        }
    
    def _analyze_public_response(self, text: str) -> Dict[str, Any]:
        """Analyze public response indicators"""
        response_scores = {}
        response_factors = {}
        total_response = 0
        weighted_response = 0.0
        
        for response_type, data in self.public_response.items():
            count = 0
            for pattern in data["patterns"]:
                count += text.lower().count(pattern.lower())
            
            response_scores[response_type] = count
            response_factors[response_type] = count * data["response_factor"]
            weighted_response += count * data["response_factor"]
            total_response += count
        
        # Calculate response metrics
        if total_response > 0:
            avg_response = weighted_response / total_response
            
            # Determine dominant response
            dominant_response = max(response_scores.items(), key=lambda x: x[1])[0]
        else:
            avg_response = 0.0
            dominant_response = "unknown"
        
        # Calculate public pressure adjustment
        # Positive response reduces pressure, negative increases it
        public_pressure_adjustment = avg_response * 10  # -5 to +10 points
        
        return {
            "dominant_response": dominant_response,
            "avg_response": avg_response,
            "response_scores": response_scores,
            "total_response": total_response,
            "public_pressure_adjustment": public_pressure_adjustment
        }
    
    def _calculate_base_gspi(self, coverage: Dict, censorship: Dict,
                           alignment: Dict, response: Dict) -> int:
        """Calculate base GSPI score (0-100)"""
        base_score = 50  # Baseline
        
        # Coverage concentration factor (0-25 points)
        concentration_points = coverage["concentration_score"] * 25
        base_score += concentration_points
        
        # Censorship pressure (0-20 points)
        censorship_points = min(20, censorship["total_pressure_impact"])
        base_score += censorship_points
        
        # Government alignment pressure (0-15 points)
        alignment_points = alignment["government_pressure"]
        base_score += alignment_points
        
        # Public response adjustment (-5 to +10 points)
        response_adjustment = response["public_pressure_adjustment"]
        base_score += response_adjustment
        
        # Clamp to 0-100 range
        return max(0, min(100, int(base_score)))
    
    def _detect_signal_lock(self, coverage: Dict, censorship: Dict, base_gspi: int) -> Dict[str, Any]:
        """Detect signal lock conditions"""
        signal_lock_indicators = []
        signal_lock_score = 0.0
        
        # High mainstream concentration
        if coverage["mainstream_ratio"] > 0.8 and coverage["total_coverage"] > 5:
            signal_lock_indicators.append("High mainstream media concentration")
            signal_lock_score += 0.3
        
        # Low coverage diversity
        if coverage["coverage_diversity"] < 0.3:
            signal_lock_indicators.append("Low source diversity")
            signal_lock_score += 0.2
        
        # Multiple censorship events
        if censorship["total_events"] >= 3:
            signal_lock_indicators.append("Multiple censorship events")
            signal_lock_score += 0.3
        
        # High severity censorship
        if censorship["max_severity"] >= 0.8:
            signal_lock_indicators.append("High severity suppression")
            signal_lock_score += 0.2
        
        # Government narrative contradiction with suppression
        if (censorship["censorship_detected"] and 
            coverage["dominant_source"] in ["government_sources", "mainstream_media"]):
            signal_lock_indicators.append("Official narrative with suppression")
            signal_lock_score += 0.2
        
        # Signal lock detection threshold
        signal_lock_detected = signal_lock_score >= 0.5 or base_gspi >= 80
        
        return {
            "signal_lock_detected": signal_lock_detected,
            "signal_lock_score": signal_lock_score,
            "signal_lock_indicators": signal_lock_indicators,
            "lock_strength": "Strong" if signal_lock_score >= 0.8 else "Moderate" if signal_lock_score >= 0.5 else "Weak"
        }
    
    def _calculate_final_gspi(self, base_gspi: int, signal_lock: Dict, config: Dict) -> int:
        """Calculate final GSPI score with adjustments"""
        final_gspi = base_gspi
        
        # Signal lock bonus
        if signal_lock["signal_lock_detected"]:
            lock_bonus = int(signal_lock["signal_lock_score"] * 15)  # Up to 15 extra points
            final_gspi += lock_bonus
        
        # Apply any configuration adjustments
        adjustment_factor = config.get("gspi_adjustment", 1.0)
        final_gspi = int(final_gspi * adjustment_factor)
        
        # Clamp to 0-100 range
        return max(0, min(100, final_gspi))
    
    def _assess_pressure_level(self, gspi_score: int) -> Dict[str, Any]:
        """Assess information pressure level"""
        if gspi_score >= 85:
            level = "Critical"
            description = "Extreme information pressure with probable signal lock"
            risk_band = "Red"
        elif gspi_score >= 70:
            level = "High"
            description = "High information pressure with concentration indicators"
            risk_band = "Amber"
        elif gspi_score >= 55:
            level = "Moderate"
            description = "Moderate pressure with some concentration"
            risk_band = "Yellow"
        elif gspi_score >= 40:
            level = "Low"
            description = "Low pressure, relatively open information environment"
            risk_band = "Green"
        else:
            level = "Minimal"
            description = "Minimal pressure, diverse information environment"
            risk_band = "Green"
        
        return {
            "level": level,
            "description": description,
            "risk_band": risk_band,
            "score": gspi_score
        }
    
    def _breakdown_gspi_components(self, coverage: Dict, censorship: Dict,
                                 alignment: Dict, response: Dict) -> Dict[str, Any]:
        """Breakdown GSPI component contributions"""
        return {
            "coverage_contribution": {
                "points": coverage["concentration_score"] * 25,
                "factors": [
                    f"Source diversity: {coverage['coverage_diversity']:.2f}",
                    f"Mainstream ratio: {coverage['mainstream_ratio']:.2f}",
                    f"Signal strength: {coverage['overall_signal_strength']:.2f}"
                ]
            },
            "censorship_contribution": {
                "points": min(20, censorship["total_pressure_impact"]),
                "factors": [
                    f"Total events: {censorship['total_events']}",
                    f"Max severity: {censorship['max_severity']:.2f}",
                    f"Pressure impact: {censorship['total_pressure_impact']:.1f}"
                ]
            },
            "alignment_contribution": {
                "points": alignment["government_pressure"],
                "factors": [
                    f"Alignment status: {alignment['alignment_status']}",
                    f"Average alignment: {alignment['avg_alignment']:.2f}"
                ]
            },
            "response_contribution": {
                "points": response["public_pressure_adjustment"],
                "factors": [
                    f"Dominant response: {response['dominant_response']}",
                    f"Response factor: {response['avg_response']:.2f}"
                ]
            }
        }
    
    def get_gspi_report(self, gspi_data: Dict) -> str:
        """Generate human-readable GSPI report"""
        gspi_score = gspi_data["gspi_score"]
        pressure_level = gspi_data["pressure_level"]
        signal_lock = gspi_data["signal_lock"]
        
        report = f"""
GSPI Analysis Report
===================
GSPI Score: {gspi_score}/100
Pressure Level: {pressure_level}
Signal Lock: {"DETECTED" if signal_lock else "Not Detected"}

Coverage Analysis:
- Dominant Source: {gspi_data['coverage_analysis']['dominant_source']}
- Source Diversity: {gspi_data['coverage_analysis']['coverage_diversity']:.2f}
- Mainstream Ratio: {gspi_data['coverage_analysis']['mainstream_ratio']:.2f}

Censorship Analysis:
- Events Detected: {gspi_data['censorship_analysis']['total_events']}
- Censorship Level: {gspi_data['censorship_analysis']['censorship_level']}
- Max Severity: {gspi_data['censorship_analysis']['max_severity']:.2f}

Government Alignment:
- Status: {gspi_data['alignment_analysis']['alignment_status']}
- Pressure Points: {gspi_data['alignment_analysis']['government_pressure']:.1f}

Public Response:
- Dominant Response: {gspi_data['response_analysis']['dominant_response']}
- Pressure Adjustment: {gspi_data['response_analysis']['public_pressure_adjustment']:.1f}
"""
        
        if signal_lock:
            report += f"""
Signal Lock Indicators:
{chr(10).join(f"• {indicator}" for indicator in gspi_data['signal_lock_analysis']['signal_lock_indicators'])}
"""
        
        return report