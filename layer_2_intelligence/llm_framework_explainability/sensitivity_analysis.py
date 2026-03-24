"""
SensitivityAnalysis - What Would Change the Answer
====================================================

S-tier gold. Proves the system is anchored to reality, not vibes.

Examples:
- "If source credibility increases → confidence +0.12"
- "If temporal freshness drops → confidence −0.20"
"""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional, Tuple
from enum import Enum


class ChangeDirection(Enum):
    """Direction of change."""
    INCREASE = "increase"
    DECREASE = "decrease"


class ImpactMagnitude(Enum):
    """Magnitude of impact."""
    NEGLIGIBLE = "negligible"    # < 0.05
    MINOR = "minor"              # 0.05 - 0.10
    MODERATE = "moderate"        # 0.10 - 0.20
    SIGNIFICANT = "significant"  # 0.20 - 0.35
    MAJOR = "major"              # > 0.35


@dataclass
class SensitivityPoint:
    """A single sensitivity analysis point."""
    variable: str
    direction: ChangeDirection
    impact: float  # Change in confidence
    impact_magnitude: ImpactMagnitude
    
    # Human explanation
    explanation: str = ""
    
    # Scenario
    scenario: str = ""  # "If X happens..."
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "variable": self.variable,
            "direction": self.direction.value,
            "impact": round(self.impact, 3),
            "magnitude": self.impact_magnitude.value,
            "explanation": self.explanation,
        }
    
    def to_narrative(self) -> str:
        """Generate narrative explanation."""
        sign = "+" if self.impact > 0 else ""
        return f"If {self.variable} {self.direction.value}s → confidence {sign}{self.impact:.2f}"


@dataclass
class SensitivityReport:
    """Complete sensitivity analysis."""
    # Most sensitive variables (what changes the answer most)
    most_sensitive: List[SensitivityPoint] = field(default_factory=list)
    
    # Least sensitive (what doesn't matter much)
    least_sensitive: List[SensitivityPoint] = field(default_factory=list)
    
    # All points
    all_points: List[SensitivityPoint] = field(default_factory=list)
    
    # Stability score (how stable is the conclusion)
    stability_score: float = 0.0  # 0 = very sensitive, 1 = very stable
    
    # Tipping points (what would flip the conclusion)
    tipping_points: List[str] = field(default_factory=list)
    
    # Summary
    summary: str = ""
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "stability_score": round(self.stability_score, 2),
            "most_sensitive": [p.to_dict() for p in self.most_sensitive[:3]],
            "least_sensitive": [p.to_dict() for p in self.least_sensitive[:3]],
            "tipping_points": self.tipping_points,
            "summary": self.summary,
        }
    
    def to_narrative(self) -> str:
        """Generate narrative summary."""
        lines = []
        
        # Stability
        if self.stability_score > 0.7:
            lines.append("This conclusion is **stable** and robust to changes.")
        elif self.stability_score > 0.4:
            lines.append("This conclusion is **moderately stable** but sensitive to key factors.")
        else:
            lines.append("This conclusion is **sensitive** and could change with new information.")
        
        # Most sensitive
        if self.most_sensitive:
            lines.append(f"Most sensitive to: {self.most_sensitive[0].variable}")
            lines.append(self.most_sensitive[0].to_narrative())
        
        # Tipping points
        if self.tipping_points:
            lines.append(f"Could flip if: {self.tipping_points[0]}")
        
        return "\n".join(lines)


class SensitivityAnalyzer:
    """
    Analyzes how sensitive conclusions are to input changes.
    
    Proves the system is anchored to reality.
    """
    
    def __init__(self):
        self.variable_weights = self._default_weights()
    
    def analyze(
        self,
        confidence_envelope: Any,
        conclusion_confidence: float = 0.0,
        context: Any = None,
    ) -> SensitivityReport:
        """Run sensitivity analysis."""
        points = []
        
        # Analyze each confidence component
        components = self._extract_components(confidence_envelope)
        
        for name, value in components.items():
            # Analyze increase sensitivity
            up_impact = self._compute_impact(name, value, ChangeDirection.INCREASE)
            points.append(SensitivityPoint(
                variable=self._friendly_name(name),
                direction=ChangeDirection.INCREASE,
                impact=up_impact,
                impact_magnitude=self._magnitude(up_impact),
                explanation=f"Improving {self._friendly_name(name)} would strengthen confidence",
                scenario=f"If {self._friendly_name(name)} improves...",
            ))
            
            # Analyze decrease sensitivity
            down_impact = self._compute_impact(name, value, ChangeDirection.DECREASE)
            points.append(SensitivityPoint(
                variable=self._friendly_name(name),
                direction=ChangeDirection.DECREASE,
                impact=down_impact,
                impact_magnitude=self._magnitude(down_impact),
                explanation=f"Degrading {self._friendly_name(name)} would weaken confidence",
                scenario=f"If {self._friendly_name(name)} degrades...",
            ))
        
        # Sort by absolute impact
        points.sort(key=lambda p: abs(p.impact), reverse=True)
        
        # Identify most/least sensitive
        most_sensitive = points[:4]  # Top 4
        least_sensitive = sorted(points, key=lambda p: abs(p.impact))[:4]
        
        # Compute stability
        max_impact = max(abs(p.impact) for p in points) if points else 0
        stability = 1.0 - min(max_impact / 0.5, 1.0)  # Scale to 0-1
        
        # Find tipping points
        tipping_points = self._find_tipping_points(points, conclusion_confidence)
        
        # Build summary
        summary = self._build_summary(stability, most_sensitive, tipping_points)
        
        return SensitivityReport(
            most_sensitive=most_sensitive,
            least_sensitive=least_sensitive,
            all_points=points,
            stability_score=stability,
            tipping_points=tipping_points,
            summary=summary,
        )
    
    def what_if(
        self,
        variable: str,
        change: ChangeDirection,
        current_confidence: float,
    ) -> Tuple[float, str]:
        """Compute what-if scenario."""
        weight = self.variable_weights.get(variable.lower().replace(" ", "_"), 0.1)
        
        if change == ChangeDirection.INCREASE:
            delta = weight * (1.0 - current_confidence)
        else:
            delta = -weight * current_confidence
        
        new_confidence = max(0, min(1, current_confidence + delta))
        
        explanation = f"If {variable} {change.value}s, confidence would change from {current_confidence:.0%} to {new_confidence:.0%}"
        
        return new_confidence, explanation
    
    def _extract_components(self, envelope: Any) -> Dict[str, float]:
        """Extract components from envelope."""
        if isinstance(envelope, (int, float)):
            return {"overall": float(envelope)}
        
        components = {}
        for attr in ['source_quality', 'reasoning_strength', 'domain_expertise',
                     'temporal_validity', 'consensus', 'adversarial_robustness']:
            if hasattr(envelope, attr):
                components[attr] = getattr(envelope, attr)
        
        return components
    
    def _compute_impact(self, name: str, current: float, direction: ChangeDirection) -> float:
        """Compute impact of changing a variable."""
        weight = self.variable_weights.get(name, 0.1)
        
        if direction == ChangeDirection.INCREASE:
            # Room to improve
            room = 1.0 - current
            return weight * room * 0.5  # Partial improvement
        else:
            # Room to degrade
            room = current
            return -weight * room * 0.5
    
    def _magnitude(self, impact: float) -> ImpactMagnitude:
        """Classify impact magnitude."""
        abs_impact = abs(impact)
        if abs_impact < 0.05:
            return ImpactMagnitude.NEGLIGIBLE
        elif abs_impact < 0.10:
            return ImpactMagnitude.MINOR
        elif abs_impact < 0.20:
            return ImpactMagnitude.MODERATE
        elif abs_impact < 0.35:
            return ImpactMagnitude.SIGNIFICANT
        return ImpactMagnitude.MAJOR
    
    def _find_tipping_points(
        self,
        points: List[SensitivityPoint],
        current_confidence: float
    ) -> List[str]:
        """Find changes that could flip the conclusion."""
        tipping = []
        
        # Find decreases that could push below threshold
        threshold = 0.5  # Decision threshold
        
        for point in points:
            if point.direction == ChangeDirection.DECREASE:
                potential_new = current_confidence + point.impact
                if current_confidence > threshold and potential_new < threshold:
                    tipping.append(f"{point.variable} degrades significantly")
        
        # Also check for confidence category changes
        for point in points:
            if point.direction == ChangeDirection.DECREASE:
                # Would drop from "high" to "moderate"?
                if current_confidence > 0.7 and (current_confidence + point.impact) < 0.7:
                    if f"{point.variable}" not in str(tipping):
                        tipping.append(f"{point.variable} drops below high-confidence threshold")
        
        return tipping[:3]
    
    def _build_summary(
        self,
        stability: float,
        most_sensitive: List[SensitivityPoint],
        tipping_points: List[str]
    ) -> str:
        """Build summary text."""
        parts = []
        
        if stability > 0.7:
            parts.append("Conclusion is stable.")
        elif stability > 0.4:
            parts.append("Conclusion is moderately stable.")
        else:
            parts.append("Conclusion is sensitive to changes.")
        
        if most_sensitive:
            parts.append(f"Most sensitive to {most_sensitive[0].variable}.")
        
        if tipping_points:
            parts.append(f"Tipping point: {tipping_points[0]}.")
        
        return " ".join(parts)
    
    def _friendly_name(self, name: str) -> str:
        """Convert to friendly name."""
        return name.replace("_", " ").title()
    
    def _default_weights(self) -> Dict[str, float]:
        """Default sensitivity weights."""
        return {
            "source_quality": 0.25,
            "reasoning_strength": 0.20,
            "domain_expertise": 0.15,
            "temporal_validity": 0.20,
            "consensus": 0.10,
            "adversarial_robustness": 0.15,
            "overall": 0.20,
        }


def create_analyzer() -> SensitivityAnalyzer:
    """Factory function."""
    return SensitivityAnalyzer()
