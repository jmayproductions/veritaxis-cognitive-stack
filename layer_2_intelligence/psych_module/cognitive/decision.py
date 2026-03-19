"""
Decision Analysis and Support.

Models for analyzing decision-making processes and providing
decision support based on psychological principles.
"""

from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime
import math

from ..core.base import PsychModel, PsychOutput, AnalysisDomain
from ..core.schemas import BiasMatch
from .biases import BiasDetector, BIAS_CATALOG


class DecisionType(Enum):
    """Types of decisions."""
    FINANCIAL = "financial"
    CAREER = "career"
    RELATIONSHIP = "relationship"
    HEALTH = "health"
    PURCHASE = "purchase"
    RISK = "risk"
    STRATEGIC = "strategic"
    ETHICAL = "ethical"
    CREATIVE = "creative"
    ROUTINE = "routine"


class DecisionState(Enum):
    """Current state in decision process."""
    PROBLEM_RECOGNITION = "problem_recognition"
    INFORMATION_SEARCH = "information_search"
    ALTERNATIVE_EVALUATION = "alternative_evaluation"
    CHOICE = "choice"
    POST_DECISION = "post_decision"


class RiskTolerance(Enum):
    """Risk tolerance levels."""
    VERY_LOW = "very_low"
    LOW = "low"
    MODERATE = "moderate"
    HIGH = "high"
    VERY_HIGH = "very_high"


@dataclass
class DecisionOption:
    """Represents a decision option."""
    id: str
    name: str
    description: str
    expected_value: float = 0.0
    probability: float = 0.5
    emotional_appeal: float = 0.5
    risk_level: float = 0.5
    time_horizon: str = "medium"
    reversibility: float = 0.5
    social_approval: float = 0.5
    alignment_with_values: float = 0.5
    
    def expected_utility(self, risk_aversion: float = 0.5) -> float:
        """Calculate expected utility with risk adjustment."""
        # Utility function with risk aversion
        if risk_aversion > 0.5:
            # Risk-averse: penalize high-risk options
            risk_penalty = (self.risk_level ** 2) * (risk_aversion - 0.5) * 2
            return (self.expected_value * self.probability) - risk_penalty
        elif risk_aversion < 0.5:
            # Risk-seeking: bonus for high-risk options
            risk_bonus = (self.risk_level ** 0.5) * (0.5 - risk_aversion)
            return (self.expected_value * self.probability) + risk_bonus
        else:
            return self.expected_value * self.probability


@dataclass
class DecisionContext:
    """Context for a decision."""
    decision_type: DecisionType
    description: str
    options: List[DecisionOption] = field(default_factory=list)
    time_pressure: float = 0.5
    stakes: float = 0.5
    reversibility: float = 0.5
    emotional_intensity: float = 0.5
    information_quality: float = 0.5
    social_pressure: float = 0.0
    past_experiences: List[str] = field(default_factory=list)
    values: List[str] = field(default_factory=list)


@dataclass
class DecisionAnalysis:
    """Result of decision analysis."""
    recommended_option: Optional[str]
    confidence: float
    biases_detected: List[BiasMatch]
    risk_assessment: Dict[str, float]
    emotional_factors: Dict[str, float]
    cognitive_load: float
    decision_quality_score: float
    recommendations: List[str]
    warnings: List[str]
    option_scores: Dict[str, float]


class DecisionAnalyzer(PsychModel):
    """
    Analyzes decisions and provides psychological insights.
    """
    
    def __init__(self):
        self.bias_detector = BiasDetector(sensitivity=0.6)
        self.analysis_history: List[DecisionAnalysis] = []
        
    def analyze(self, input_data: Dict[str, Any]) -> PsychOutput:
        """Analyze decision context."""
        context = self._parse_context(input_data)
        analysis = self.analyze_decision(context)
        
        return PsychOutput(
            biases=analysis.biases_detected,
            emotions=[],
            behaviors=[],
            identity_markers=[],
            risk_factors=analysis.warnings,
            confidence=analysis.confidence,
            raw_output=analysis.__dict__
        )
    
    def analyze_decision(
        self,
        context: DecisionContext,
        decision_text: Optional[str] = None
    ) -> DecisionAnalysis:
        """
        Perform comprehensive decision analysis.
        
        Args:
            context: Decision context
            decision_text: Optional text describing decision rationale
            
        Returns:
            Comprehensive decision analysis
        """
        # Detect biases
        biases = []
        if decision_text:
            biases = self.bias_detector.detect(decision_text)
        
        # Assess options
        option_scores = {}
        for option in context.options:
            score = self._score_option(option, context)
            option_scores[option.id] = score
        
        # Find best option
        if option_scores:
            recommended = max(option_scores, key=option_scores.get)
        else:
            recommended = None
        
        # Calculate cognitive load
        cognitive_load = self._calculate_cognitive_load(context)
        
        # Assess emotional factors
        emotional_factors = self._assess_emotional_factors(context)
        
        # Risk assessment
        risk_assessment = self._assess_risks(context)
        
        # Generate recommendations
        recommendations = self._generate_recommendations(
            context, biases, cognitive_load, emotional_factors
        )
        
        # Generate warnings
        warnings = self._generate_warnings(
            context, biases, risk_assessment
        )
        
        # Calculate decision quality score
        quality_score = self._calculate_quality_score(
            context, biases, cognitive_load
        )
        
        # Confidence in analysis
        confidence = min(context.information_quality + 0.2, 1.0)
        
        analysis = DecisionAnalysis(
            recommended_option=recommended,
            confidence=confidence,
            biases_detected=biases,
            risk_assessment=risk_assessment,
            emotional_factors=emotional_factors,
            cognitive_load=cognitive_load,
            decision_quality_score=quality_score,
            recommendations=recommendations,
            warnings=warnings,
            option_scores=option_scores
        )
        
        self.analysis_history.append(analysis)
        return analysis
    
    def _parse_context(self, data: Dict[str, Any]) -> DecisionContext:
        """Parse input data into DecisionContext."""
        decision_type = DecisionType(data.get("type", "routine"))
        
        options = []
        for opt in data.get("options", []):
            options.append(DecisionOption(
                id=opt.get("id", "unknown"),
                name=opt.get("name", "Unknown Option"),
                description=opt.get("description", ""),
                expected_value=opt.get("expected_value", 0.0),
                probability=opt.get("probability", 0.5),
                risk_level=opt.get("risk_level", 0.5),
            ))
        
        return DecisionContext(
            decision_type=decision_type,
            description=data.get("description", ""),
            options=options,
            time_pressure=data.get("time_pressure", 0.5),
            stakes=data.get("stakes", 0.5),
            emotional_intensity=data.get("emotional_intensity", 0.5),
            information_quality=data.get("information_quality", 0.5),
        )
    
    def _score_option(
        self,
        option: DecisionOption,
        context: DecisionContext
    ) -> float:
        """Score an option based on multiple factors."""
        weights = {
            "expected_utility": 0.3,
            "emotional_appeal": 0.15,
            "values_alignment": 0.2,
            "reversibility": 0.15,
            "social_approval": 0.1,
            "risk_adjusted": 0.1,
        }
        
        # Calculate expected utility with moderate risk aversion
        utility = option.expected_utility(risk_aversion=0.6)
        normalized_utility = min(max(utility / 100, 0), 1)  # Normalize
        
        score = (
            weights["expected_utility"] * normalized_utility +
            weights["emotional_appeal"] * option.emotional_appeal +
            weights["values_alignment"] * option.alignment_with_values +
            weights["reversibility"] * option.reversibility +
            weights["social_approval"] * option.social_approval +
            weights["risk_adjusted"] * (1 - option.risk_level)
        )
        
        # Penalty for time pressure on complex decisions
        if context.time_pressure > 0.7 and option.risk_level > 0.5:
            score *= 0.9
        
        return score
    
    def _calculate_cognitive_load(self, context: DecisionContext) -> float:
        """Calculate cognitive load of the decision."""
        factors = [
            len(context.options) / 10,  # More options = higher load
            context.time_pressure,
            context.stakes,
            context.emotional_intensity,
            1 - context.information_quality,  # Poor info = higher load
        ]
        
        return min(sum(factors) / len(factors), 1.0)
    
    def _assess_emotional_factors(
        self,
        context: DecisionContext
    ) -> Dict[str, float]:
        """Assess emotional factors in decision."""
        return {
            "fear_of_loss": context.stakes * 0.8,
            "excitement": max(0, context.stakes - 0.5) * 2,
            "anxiety": context.time_pressure * context.stakes,
            "social_pressure": context.social_pressure,
            "regret_anticipation": (1 - min(o.reversibility for o in context.options) if context.options else 0.5),
        }
    
    def _assess_risks(self, context: DecisionContext) -> Dict[str, float]:
        """Assess risks in decision."""
        risks = {
            "financial_risk": 0.0,
            "reputational_risk": 0.0,
            "opportunity_cost_risk": 0.0,
            "regret_risk": 0.0,
            "time_risk": 0.0,
        }
        
        if context.options:
            avg_risk = sum(o.risk_level for o in context.options) / len(context.options)
            risks["financial_risk"] = avg_risk * context.stakes
            risks["reputational_risk"] = context.social_pressure * avg_risk
            risks["regret_risk"] = (1 - min(o.reversibility for o in context.options)) * context.stakes
        
        risks["opportunity_cost_risk"] = 0.3  # Base rate
        risks["time_risk"] = context.time_pressure * 0.5
        
        return risks
    
    def _generate_recommendations(
        self,
        context: DecisionContext,
        biases: List[BiasMatch],
        cognitive_load: float,
        emotional_factors: Dict[str, float]
    ) -> List[str]:
        """Generate decision recommendations."""
        recommendations = []
        
        # Cognitive load recommendations
        if cognitive_load > 0.7:
            recommendations.append(
                "Consider simplifying: break decision into smaller steps"
            )
        
        # Time pressure recommendations
        if context.time_pressure > 0.7:
            recommendations.append(
                "High time pressure detected - use satisficing instead of maximizing"
            )
        
        # Emotional recommendations
        if emotional_factors.get("anxiety", 0) > 0.6:
            recommendations.append(
                "High anxiety detected - consider sleeping on this decision"
            )
        
        if emotional_factors.get("fear_of_loss", 0) > 0.7:
            recommendations.append(
                "Loss aversion may be affecting judgment - frame in terms of gains"
            )
        
        # Bias-specific recommendations
        for bias in biases[:3]:
            if bias.counter_strategy:
                recommendations.append(
                    f"For {bias.name}: {bias.counter_strategy}"
                )
        
        # Information quality
        if context.information_quality < 0.4:
            recommendations.append(
                "Information quality is low - gather more data before deciding"
            )
        
        return recommendations[:5]  # Limit to top 5
    
    def _generate_warnings(
        self,
        context: DecisionContext,
        biases: List[BiasMatch],
        risks: Dict[str, float]
    ) -> List[str]:
        """Generate decision warnings."""
        warnings = []
        
        # High-stakes warnings
        if context.stakes > 0.8:
            warnings.append(
                "⚠️ HIGH STAKES: Consider getting external input"
            )
        
        # Bias warnings
        high_confidence_biases = [b for b in biases if b.confidence > 0.7]
        for bias in high_confidence_biases[:2]:
            warnings.append(
                f"⚠️ Strong {bias.name} detected - reasoning may be compromised"
            )
        
        # Risk warnings
        for risk_name, risk_value in risks.items():
            if risk_value > 0.7:
                warnings.append(
                    f"⚠️ High {risk_name.replace('_', ' ')}: {risk_value:.1%}"
                )
        
        # Irreversibility warning
        if context.options:
            min_reversibility = min(o.reversibility for o in context.options)
            if min_reversibility < 0.2 and context.stakes > 0.5:
                warnings.append(
                    "⚠️ Low reversibility: This decision may be difficult to undo"
                )
        
        return warnings
    
    def _calculate_quality_score(
        self,
        context: DecisionContext,
        biases: List[BiasMatch],
        cognitive_load: float
    ) -> float:
        """Calculate overall decision quality score."""
        # Start with base score
        score = 0.5
        
        # Information quality boost
        score += (context.information_quality - 0.5) * 0.3
        
        # Bias penalty
        bias_penalty = min(len(biases) * 0.05, 0.25)
        score -= bias_penalty
        
        # Cognitive load penalty
        if cognitive_load > 0.7:
            score -= (cognitive_load - 0.7) * 0.3
        
        # Time pressure penalty
        if context.time_pressure > 0.8:
            score -= 0.1
        
        # Multiple options bonus (some choice is good)
        if 2 <= len(context.options) <= 5:
            score += 0.1
        
        return max(min(score, 1.0), 0.0)
    
    def pre_mortem(self, context: DecisionContext) -> List[str]:
        """
        Conduct pre-mortem analysis.
        
        Imagine the decision failed - what went wrong?
        """
        failure_modes = []
        
        for option in context.options:
            # Generate failure scenarios
            if option.risk_level > 0.5:
                failure_modes.append(
                    f"'{option.name}' failed due to underestimated risks"
                )
            
            if option.probability < 0.5:
                failure_modes.append(
                    f"'{option.name}' failed because success was unlikely"
                )
            
            if option.reversibility < 0.3:
                failure_modes.append(
                    f"'{option.name}' failed and we couldn't recover"
                )
        
        # General failure modes
        if context.time_pressure > 0.7:
            failure_modes.append(
                "Rushed decision led to overlooked critical factors"
            )
        
        if context.information_quality < 0.5:
            failure_modes.append(
                "Insufficient information led to wrong assumptions"
            )
        
        if context.emotional_intensity > 0.7:
            failure_modes.append(
                "Emotional decision-making overrode rational analysis"
            )
        
        return failure_modes
    
    def regret_minimization(
        self,
        context: DecisionContext,
        time_horizon_years: int = 10
    ) -> Dict[str, float]:
        """
        Apply Bezos's regret minimization framework.
        
        Project to future and ask: "What would I regret not doing?"
        """
        regret_scores = {}
        
        for option in context.options:
            # Calculate potential regret of NOT choosing this option
            inaction_regret = (
                option.expected_value * 0.3 +
                option.emotional_appeal * 0.2 +
                option.alignment_with_values * 0.3 +
                (1 - option.reversibility) * 0.2  # Irreversible = more regret
            )
            
            # Adjust for time horizon (longer = more regret for safe choices)
            time_factor = min(time_horizon_years / 10, 2.0)
            
            # High-risk, high-reward options generate more regret if not taken
            if option.risk_level > 0.6 and option.expected_value > 0.6:
                inaction_regret *= (1 + 0.3 * time_factor)
            
            regret_scores[option.id] = inaction_regret
        
        return regret_scores
    
    def train(self, examples: List[Dict[str, Any]]) -> None:
        """Train on decision examples (for learning patterns)."""
        pass  # Placeholder for ML training
    
    def export(self) -> Dict[str, Any]:
        """Export model configuration."""
        return {
            "type": "decision_analyzer",
            "history_length": len(self.analysis_history),
        }
    
    def reset(self) -> None:
        """Reset analyzer state."""
        self.analysis_history = []
        self.bias_detector.reset_history()
