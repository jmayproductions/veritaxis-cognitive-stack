"""
Analysis Result Models
======================

Data structures for storing analysis results.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Dict, List, Optional, Any
from pathlib import Path
import json


class AnalysisDimension(Enum):
    """40+ Analysis dimensions from Veritaxis framework"""
    # Core Geopolitical
    CULTURAL_IDENTITY = "cultural_identity"
    POLITICAL_SYSTEM = "political_system"
    HISTORICAL_CONTEXT = "historical_context"
    ECONOMIC_STRATEGY = "economic_strategy"
    SECURITY_MILITARY = "security_military"
    
    # Financial
    FINANCIAL_TRAILS = "financial_trails"
    BANKING_NETWORKS = "banking_networks"
    ILLICIT_FLOWS = "illicit_flows"
    LOBBYING_PACS = "lobbying_pacs"
    MARKET_DYNAMICS = "market_dynamics"
    
    # Infrastructure & Resources
    ENERGY_RESOURCES = "energy_resources"
    TECHNOLOGICAL_INNOVATION = "technological_innovation"
    ENVIRONMENTAL_CLIMATE = "environmental_climate"
    
    # Social
    SOCIAL_DEMOGRAPHIC = "social_demographic"
    DIASPORA_NETWORKS = "diaspora_networks"
    HUMAN_RIGHTS = "human_rights"
    MIGRATION_PATTERNS = "migration_patterns"
    HEALTH_BIOSECURITY = "health_biosecurity"
    
    # Information & Influence
    INFORMATION_WARFARE = "information_warfare"
    IDEOLOGICAL_INFLUENCE = "ideological_influence"
    SOCIAL_MOVEMENTS = "social_movements"
    ETHICAL_NORMS = "ethical_norms"
    
    # Communication & Media
    CROSS_CULTURAL_COMMUNICATION = "cross_cultural_communication"
    MULTILINGUAL_PROCESSING = "multilingual_processing"
    SOCIAL_MEDIA_COMPREHENSIVE = "social_media_comprehensive"
    SOCIAL_MEDIA_BOT_DETECTION = "social_media_bot_detection"
    SOCIAL_MEDIA_CLAIM_VERIFICATION = "social_media_claim_verification"
    SOCIAL_MEDIA_CROSS_CULTURAL = "social_media_cross_cultural"
    SOCIAL_MEDIA_REAL_TIME = "social_media_real_time"
    
    # Forensic & Validation
    FORENSIC_AUTHENTICITY = "forensic_authenticity"
    ATTRIBUTION_ANALYSIS = "attribution_analysis"
    CULTURAL_NUANCE = "cultural_nuance"
    
    # Legal & Governance
    LEGAL_REGULATORY = "legal_regulatory"
    BUREAUCRATIC_EFFICIENCY = "bureaucratic_efficiency"
    
    # Advanced Tech
    DECENTRALIZED_AI = "decentralized_ai"
    BLOCKCHAIN_ANALYTICS = "blockchain_analytics"
    ZERO_KNOWLEDGE_PROOFS = "zero_knowledge_proofs"
    WEB3_INFRASTRUCTURE = "web3_infrastructure"
    BLOCKCHAIN_ORACLES = "blockchain_oracles"
    SMART_CONTRACTS = "smart_contracts"
    QUANTUM_RESISTANT = "quantum_resistant"
    
    # Predictive
    PREDICTIVE_MODELING = "predictive_modeling"
    
    # Non-Human
    NON_HUMAN_ELEMENTS = "non_human_elements"
    
    # Cross-Domain
    INTERDEPENDENCY_ANALYSIS = "interdependency_analysis"


@dataclass
class QuantifiableElement:
    """Quantifiable metric within an analysis dimension"""
    name: str
    value: Any
    unit: Optional[str] = None
    confidence: float = 1.0
    source: Optional[str] = None
    timestamp: datetime = field(default_factory=datetime.now)
    
    def to_dict(self) -> Dict:
        return {
            "name": self.name,
            "value": self.value,
            "unit": self.unit,
            "confidence": self.confidence,
            "source": self.source,
            "timestamp": self.timestamp.isoformat()
        }


@dataclass
class DimensionScore:
    """Analysis result for a single dimension"""
    dimension: AnalysisDimension
    score: float  # 0-100
    confidence: float  # 0-1
    quantifiable_elements: List[QuantifiableElement] = field(default_factory=list)
    narrative: str = ""
    relevance_statement: str = ""
    veritaxis_integration: str = ""
    recommendations: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict:
        return {
            "dimension": self.dimension.value,
            "score": self.score,
            "confidence": self.confidence,
            "quantifiable_elements": [elem.to_dict() for elem in self.quantifiable_elements],
            "narrative": self.narrative,
            "relevance_statement": self.relevance_statement,
            "veritaxis_integration": self.veritaxis_integration,
            "recommendations": self.recommendations,
            "warnings": self.warnings,
            "metadata": self.metadata
        }
    
    def add_quantifiable(self, name: str, value: Any, unit: Optional[str] = None, 
                        confidence: float = 1.0, source: Optional[str] = None):
        """Add a quantifiable element to this dimension"""
        element = QuantifiableElement(
            name=name,
            value=value,
            unit=unit,
            confidence=confidence,
            source=source
        )
        self.quantifiable_elements.append(element)
        return element
    
    def get_quantifiable(self, name: str) -> Optional[QuantifiableElement]:
        """Get a quantifiable element by name"""
        for elem in self.quantifiable_elements:
            if elem.name == name:
                return elem
        return None


@dataclass
class AnalysisResult:
    """Complete analysis result for an entity"""
    entity_name: str
    entity_type: str
    analysis_timestamp: datetime = field(default_factory=datetime.now)
    framework_version: str = "Veritaxis 1.0"
    
    # Dimension scores
    dimensions: Dict[AnalysisDimension, DimensionScore] = field(default_factory=dict)
    
    # Overall metrics
    overall_score: float = 0.0
    overall_confidence: float = 0.0
    risk_level: str = "UNKNOWN"  # LOW, MODERATE, HIGH, CRITICAL
    
    # Strategic outputs
    strategic_recommendations: List[str] = field(default_factory=list)
    scenario_probabilities: Dict[str, float] = field(default_factory=dict)
    interdependencies: Dict[str, List[str]] = field(default_factory=dict)
    
    # Metadata
    sources_used: List[str] = field(default_factory=list)
    analysis_duration_seconds: float = 0.0
    nprs_verification_score: Optional[float] = None
    
    def add_dimension_score(self, dimension: AnalysisDimension, score: float, 
                           confidence: float = 1.0, **kwargs) -> DimensionScore:
        """Add a dimension score to the analysis"""
        dimension_score = DimensionScore(
            dimension=dimension,
            score=score,
            confidence=confidence,
            **kwargs
        )
        self.dimensions[dimension] = dimension_score
        self._recalculate_overall()
        return dimension_score
    
    def get_dimension_score(self, dimension: AnalysisDimension) -> Optional[DimensionScore]:
        """Get score for a specific dimension"""
        return self.dimensions.get(dimension)
    
    def _recalculate_overall(self):
        """Recalculate overall score and confidence"""
        if not self.dimensions:
            self.overall_score = 0.0
            self.overall_confidence = 0.0
            return
        
        # Weighted average by confidence
        total_weight = 0.0
        weighted_sum = 0.0
        confidence_sum = 0.0
        
        for dim_score in self.dimensions.values():
            weight = dim_score.confidence
            weighted_sum += dim_score.score * weight
            total_weight += weight
            confidence_sum += dim_score.confidence
        
        self.overall_score = weighted_sum / total_weight if total_weight > 0 else 0.0
        self.overall_confidence = confidence_sum / len(self.dimensions)
        
        # Determine risk level
        if self.overall_score >= 80:
            self.risk_level = "LOW"
        elif self.overall_score >= 60:
            self.risk_level = "MODERATE"
        elif self.overall_score >= 40:
            self.risk_level = "HIGH"
        else:
            self.risk_level = "CRITICAL"
    
    def to_dict(self) -> Dict:
        """Convert analysis result to dictionary"""
        return {
            "entity_name": self.entity_name,
            "entity_type": self.entity_type,
            "analysis_timestamp": self.analysis_timestamp.isoformat(),
            "framework_version": self.framework_version,
            "dimensions": {dim.value: score.to_dict() for dim, score in self.dimensions.items()},
            "overall_score": self.overall_score,
            "overall_confidence": self.overall_confidence,
            "risk_level": self.risk_level,
            "strategic_recommendations": self.strategic_recommendations,
            "scenario_probabilities": self.scenario_probabilities,
            "interdependencies": self.interdependencies,
            "sources_used": self.sources_used,
            "analysis_duration_seconds": self.analysis_duration_seconds,
            "nprs_verification_score": self.nprs_verification_score
        }
    
    def to_json(self, filepath: Optional[Path] = None) -> str:
        """Export analysis to JSON"""
        data = self.to_dict()
        json_str = json.dumps(data, indent=2)
        
        if filepath:
            filepath.write_text(json_str)
        
        return json_str
    
    def save(self, filepath: Path):
        """Save analysis result to file"""
        self.to_json(filepath)
    
    def get_summary(self) -> str:
        """Get text summary of analysis"""
        summary_lines = [
            f"═══════════════════════════════════════════════════════",
            f"GEOPOL Analysis Summary",
            f"═══════════════════════════════════════════════════════",
            f"Entity: {self.entity_name}",
            f"Type: {self.entity_type}",
            f"Timestamp: {self.analysis_timestamp.strftime('%Y-%m-%d %H:%M:%S')}",
            f"Framework: {self.framework_version}",
            f"",
            f"Overall Score: {self.overall_score:.2f}/100",
            f"Confidence: {self.overall_confidence:.2%}",
            f"Risk Level: {self.risk_level}",
            f"",
            f"Dimensions Analyzed: {len(self.dimensions)}",
            f"───────────────────────────────────────────────────────"
        ]
        
        # Top 5 dimensions
        sorted_dims = sorted(self.dimensions.items(), 
                           key=lambda x: x[1].score, 
                           reverse=True)
        
        if sorted_dims:
            summary_lines.append("Top Performing Dimensions:")
            for dim, score in sorted_dims[:5]:
                summary_lines.append(f"  • {dim.value}: {score.score:.1f}/100")
        
        summary_lines.append("───────────────────────────────────────────────────────")
        
        if self.strategic_recommendations:
            summary_lines.append("Strategic Recommendations:")
            for rec in self.strategic_recommendations[:3]:
                summary_lines.append(f"  • {rec}")
        
        summary_lines.append("═══════════════════════════════════════════════════════")
        
        return "\n".join(summary_lines)
    
    def get_top_risks(self, n: int = 5) -> List[tuple[AnalysisDimension, DimensionScore]]:
        """Get top N risk dimensions (lowest scores)"""
        sorted_dims = sorted(self.dimensions.items(), key=lambda x: x[1].score)
        return sorted_dims[:n]
    
    def get_top_strengths(self, n: int = 5) -> List[tuple[AnalysisDimension, DimensionScore]]:
        """Get top N strength dimensions (highest scores)"""
        sorted_dims = sorted(self.dimensions.items(), 
                           key=lambda x: x[1].score, 
                           reverse=True)
        return sorted_dims[:n]
    
    def filter_by_confidence(self, min_confidence: float = 0.7) -> Dict[AnalysisDimension, DimensionScore]:
        """Get dimensions with confidence above threshold"""
        return {
            dim: score for dim, score in self.dimensions.items()
            if score.confidence >= min_confidence
        }
