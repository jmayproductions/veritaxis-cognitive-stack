"""
Data models for the Meta Framework.
Defines audit structures, scoring, and readiness levels.
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import List, Dict, Optional, Any
from datetime import datetime


class ReadinessLevel(Enum):
    """System readiness assessment levels."""
    RED = "red"           # Critical issues, not ready for production
    YELLOW = "yellow"     # Issues exist, ready with mitigation
    GREEN = "green"       # Production ready, good to scale
    
    @property
    def emoji(self) -> str:
        """Get emoji representation."""
        return {
            "red": "🔴",
            "yellow": "🟡",
            "green": "🟢"
        }[self.value]
    
    @property
    def label(self) -> str:
        """Get human-readable label."""
        return {
            "red": "NOT READY",
            "yellow": "READY WITH CAUTION",
            "green": "PRODUCTION READY"
        }[self.value]


class AuditCategory(Enum):
    """Categories audited by the framework."""
    ARCHITECTURE = "architecture"
    FAILURE_HANDLING = "failure_handling"
    EXTENDABILITY = "extendability"
    RISK_EXPOSURE = "risk_exposure"
    
    @property
    def display_name(self) -> str:
        """Get display name."""
        return self.value.replace("_", " ").title()


@dataclass
class Finding:
    """A single audit finding."""
    category: AuditCategory
    severity: ReadinessLevel
    title: str
    description: str
    impact: str
    recommendation: str
    code_location: Optional[str] = None
    evidence: List[str] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "category": self.category.value,
            "severity": self.severity.value,
            "title": self.title,
            "description": self.description,
            "impact": self.impact,
            "recommendation": self.recommendation,
            "code_location": self.code_location,
            "evidence": self.evidence,
        }


@dataclass
class AuditScore:
    """Score for a specific audit category."""
    category: AuditCategory
    score: int  # 0-100
    max_score: int = 100
    level: ReadinessLevel = ReadinessLevel.RED
    findings: List[Finding] = field(default_factory=list)
    strengths: List[str] = field(default_factory=list)
    weaknesses: List[str] = field(default_factory=list)
    
    def __post_init__(self):
        """Calculate readiness level based on score."""
        if self.score >= 80:
            self.level = ReadinessLevel.GREEN
        elif self.score >= 60:
            self.level = ReadinessLevel.YELLOW
        else:
            self.level = ReadinessLevel.RED
    
    @property
    def percentage(self) -> float:
        """Get score as percentage."""
        return (self.score / self.max_score) * 100
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "category": self.category.value,
            "score": self.score,
            "max_score": self.max_score,
            "percentage": self.percentage,
            "level": self.level.value,
            "findings": [f.to_dict() for f in self.findings],
            "strengths": self.strengths,
            "weaknesses": self.weaknesses,
        }


@dataclass
class NextStep:
    """Concrete next step for improvement."""
    priority: int  # 1 (highest) to 5 (lowest)
    category: AuditCategory
    title: str
    description: str
    effort: str  # "Low", "Medium", "High"
    impact: str  # "Low", "Medium", "High"
    dependencies: List[str] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "priority": self.priority,
            "category": self.category.value,
            "title": self.title,
            "description": self.description,
            "effort": self.effort,
            "impact": self.impact,
            "dependencies": self.dependencies,
        }


@dataclass
class AuditReport:
    """Complete system readiness audit report."""
    project_name: str
    project_path: str
    audit_timestamp: datetime
    overall_score: int
    overall_level: ReadinessLevel
    category_scores: Dict[AuditCategory, AuditScore]
    next_steps: List[NextStep]
    executive_summary: str
    honest_assessment: str  # The "adult in the room" brutal honesty
    scaling_recommendation: str
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def __post_init__(self):
        """Calculate overall level based on score."""
        if self.overall_score >= 80:
            self.overall_level = ReadinessLevel.GREEN
        elif self.overall_score >= 60:
            self.overall_level = ReadinessLevel.YELLOW
        else:
            self.overall_level = ReadinessLevel.RED
    
    @property
    def critical_findings(self) -> List[Finding]:
        """Get all critical (red) findings."""
        findings = []
        for score in self.category_scores.values():
            findings.extend([f for f in score.findings if f.severity == ReadinessLevel.RED])
        return findings
    
    @property
    def warning_findings(self) -> List[Finding]:
        """Get all warning (yellow) findings."""
        findings = []
        for score in self.category_scores.values():
            findings.extend([f for f in score.findings if f.severity == ReadinessLevel.YELLOW])
        return findings
    
    @property
    def is_production_ready(self) -> bool:
        """Determine if system is production ready."""
        return self.overall_level != ReadinessLevel.RED and len(self.critical_findings) == 0
    
    @property
    def is_scale_ready(self) -> bool:
        """Determine if system is ready to scale."""
        return self.overall_level == ReadinessLevel.GREEN and len(self.critical_findings) == 0
    
    def get_priority_actions(self, top_n: int = 5) -> List[NextStep]:
        """Get top priority next steps."""
        return sorted(self.next_steps, key=lambda x: x.priority)[:top_n]
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "project_name": self.project_name,
            "project_path": self.project_path,
            "audit_timestamp": self.audit_timestamp.isoformat(),
            "overall_score": self.overall_score,
            "overall_level": self.overall_level.value,
            "category_scores": {
                cat.value: score.to_dict() 
                for cat, score in self.category_scores.items()
            },
            "next_steps": [step.to_dict() for step in self.next_steps],
            "executive_summary": self.executive_summary,
            "honest_assessment": self.honest_assessment,
            "scaling_recommendation": self.scaling_recommendation,
            "is_production_ready": self.is_production_ready,
            "is_scale_ready": self.is_scale_ready,
            "metadata": self.metadata,
        }
