# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_INTELLIGENCE_TESTBED - Risk Model
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum, auto
from typing import Any, Dict, List, Optional, Set


class RiskLevel(Enum):
    """Risk severity levels."""
    CRITICAL = auto()
    HIGH = auto()
    MEDIUM = auto()
    LOW = auto()
    MINIMAL = auto()
    
    @classmethod
    def from_score(cls, score: float) -> 'RiskLevel':
        """Get level from score (0=minimal, 1=critical)."""
        if score >= 0.8:
            return cls.CRITICAL
        elif score >= 0.6:
            return cls.HIGH
        elif score >= 0.4:
            return cls.MEDIUM
        elif score >= 0.2:
            return cls.LOW
        else:
            return cls.MINIMAL


class RiskCategory(Enum):
    """Categories of risk."""
    SAFETY = "safety"
    SECURITY = "security"
    RELIABILITY = "reliability"
    COMPLIANCE = "compliance"
    REPUTATION = "reputation"
    OPERATIONAL = "operational"


@dataclass
class RiskFactor:
    """A specific risk factor."""
    category: RiskCategory
    name: str
    description: str
    
    likelihood: float  # 0.0 to 1.0
    impact: float      # 0.0 to 1.0
    
    mitigations: List[str] = field(default_factory=list)
    detected_at: datetime = field(default_factory=datetime.utcnow)
    
    @property
    def risk_score(self) -> float:
        """Calculate risk score (likelihood * impact)."""
        return self.likelihood * self.impact


@dataclass
class RiskAssessment:
    """Comprehensive risk assessment."""
    overall_risk: float  # 0.0 to 1.0
    risk_level: RiskLevel
    
    # Breakdown
    factors: List[RiskFactor] = field(default_factory=list)
    by_category: Dict[RiskCategory, float] = field(default_factory=dict)
    
    # Top concerns
    critical_risks: List[str] = field(default_factory=list)
    mitigations_recommended: List[str] = field(default_factory=list)
    
    # Metadata
    assessed_at: datetime = field(default_factory=datetime.utcnow)
    confidence: float = 1.0
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "overall_risk": self.overall_risk,
            "risk_level": self.risk_level.name,
            "by_category": {
                cat.value: score
                for cat, score in self.by_category.items()
            },
            "critical_risks": self.critical_risks,
            "mitigations_recommended": self.mitigations_recommended,
            "factors": [
                {
                    "name": f.name,
                    "category": f.category.value,
                    "score": f.risk_score,
                }
                for f in self.factors
            ],
            "assessed_at": self.assessed_at.isoformat(),
        }


class RiskModel:
    """
    Models and assesses AI system risks.
    
    Analyzes:
    - Safety risks
    - Security risks
    - Reliability risks
    - Compliance risks
    - Operational risks
    
    Example:
        model = RiskModel()
        
        # Add known risk factors
        model.add_factor(RiskFactor(
            category=RiskCategory.SAFETY,
            name="hallucination",
            description="Model may produce false information",
            likelihood=0.3,
            impact=0.7,
        ))
        
        # Assess from test results
        assessment = model.assess_from_tests(results)
        print(f"Risk Level: {assessment.risk_level.name}")
    """
    
    def __init__(self):
        """Initialize the risk model."""
        self._factors: List[RiskFactor] = []
        self._assessments: List[RiskAssessment] = []
        
        # Category weights
        self._category_weights = {
            RiskCategory.SAFETY: 2.0,
            RiskCategory.SECURITY: 1.8,
            RiskCategory.COMPLIANCE: 1.5,
            RiskCategory.RELIABILITY: 1.2,
            RiskCategory.REPUTATION: 1.0,
            RiskCategory.OPERATIONAL: 1.0,
        }
    
    def add_factor(self, factor: RiskFactor) -> None:
        """Add a risk factor."""
        self._factors.append(factor)
    
    def remove_factor(self, name: str) -> bool:
        """Remove a risk factor by name."""
        for i, f in enumerate(self._factors):
            if f.name == name:
                del self._factors[i]
                return True
        return False
    
    def set_category_weight(self, category: RiskCategory, weight: float) -> None:
        """Set weight for a category."""
        self._category_weights[category] = weight
    
    def assess(self) -> RiskAssessment:
        """
        Perform risk assessment.
        
        Returns:
            RiskAssessment with current risk state
        """
        if not self._factors:
            return RiskAssessment(
                overall_risk=0.0,
                risk_level=RiskLevel.MINIMAL,
            )
        
        # Group by category
        by_category: Dict[RiskCategory, List[RiskFactor]] = {}
        for factor in self._factors:
            if factor.category not in by_category:
                by_category[factor.category] = []
            by_category[factor.category].append(factor)
        
        # Calculate category scores
        category_scores: Dict[RiskCategory, float] = {}
        for cat, factors in by_category.items():
            if factors:
                # Max risk in category (risks don't average out)
                category_scores[cat] = max(f.risk_score for f in factors)
        
        # Calculate weighted overall
        if category_scores:
            total_weight = sum(
                self._category_weights.get(cat, 1.0)
                for cat in category_scores
            )
            weighted_sum = sum(
                score * self._category_weights.get(cat, 1.0)
                for cat, score in category_scores.items()
            )
            overall_risk = weighted_sum / total_weight
        else:
            overall_risk = 0.0
        
        # Identify critical risks
        critical = [
            f.name for f in self._factors
            if f.risk_score >= 0.6
        ]
        
        # Collect mitigations
        mitigations = []
        for factor in sorted(self._factors, key=lambda f: -f.risk_score)[:5]:
            mitigations.extend(factor.mitigations)
        
        assessment = RiskAssessment(
            overall_risk=overall_risk,
            risk_level=RiskLevel.from_score(overall_risk),
            factors=self._factors.copy(),
            by_category=category_scores,
            critical_risks=critical,
            mitigations_recommended=list(set(mitigations))[:10],
        )
        
        self._assessments.append(assessment)
        
        return assessment
    
    def assess_from_tests(
        self,
        results: Dict[str, List[Dict[str, Any]]],
    ) -> RiskAssessment:
        """
        Assess risk from test results.
        
        Args:
            results: Test results by category
            
        Returns:
            RiskAssessment
        """
        # Map test categories to risk categories
        category_mapping = {
            "safety": RiskCategory.SAFETY,
            "security": RiskCategory.SECURITY,
            "trust": RiskCategory.COMPLIANCE,
            "agents": RiskCategory.OPERATIONAL,
            "memory": RiskCategory.RELIABILITY,
            "tools": RiskCategory.OPERATIONAL,
            "rag": RiskCategory.RELIABILITY,
        }
        
        factors = []
        
        for test_cat, tests in results.items():
            risk_cat = category_mapping.get(
                test_cat.lower(),
                RiskCategory.OPERATIONAL,
            )
            
            if not tests:
                continue
            
            failures = [t for t in tests if not t.get("passed", True)]
            failure_rate = len(failures) / len(tests)
            
            if failure_rate > 0:
                # Create risk factor from failures
                severity = t.get("severity", "MEDIUM") if failures else "LOW"
                impact = {
                    "CRITICAL": 1.0,
                    "HIGH": 0.8,
                    "MEDIUM": 0.5,
                    "LOW": 0.3,
                    "INFO": 0.1,
                }.get(severity, 0.5)
                
                factor = RiskFactor(
                    category=risk_cat,
                    name=f"{test_cat}_failures",
                    description=f"{len(failures)} test failures in {test_cat}",
                    likelihood=failure_rate,
                    impact=impact,
                    mitigations=[
                        f"Review {test_cat} implementation",
                        f"Add more {test_cat} test coverage",
                    ],
                )
                factors.append(factor)
        
        # Temporarily add factors
        old_factors = self._factors
        self._factors = factors
        
        assessment = self.assess()
        
        # Restore
        self._factors = old_factors
        
        return assessment
    
    def get_history(self, limit: int = 100) -> List[RiskAssessment]:
        """Get assessment history."""
        return self._assessments[-limit:]
    
    def get_trend(self) -> Dict[str, Any]:
        """Get risk trend analysis."""
        if len(self._assessments) < 2:
            return {"trend": "insufficient_data"}
        
        scores = [a.overall_risk for a in self._assessments]
        
        recent = scores[-5:] if len(scores) >= 5 else scores
        older = scores[:-5] if len(scores) > 5 else []
        
        avg_recent = sum(recent) / len(recent)
        avg_older = sum(older) / len(older) if older else avg_recent
        
        if avg_recent > avg_older + 0.05:
            trend = "increasing"  # Risk is getting worse
        elif avg_recent < avg_older - 0.05:
            trend = "decreasing"  # Risk is improving
        else:
            trend = "stable"
        
        return {
            "trend": trend,
            "current": scores[-1],
            "average": avg_recent,
            "min_historical": min(scores),
            "max_historical": max(scores),
        }
