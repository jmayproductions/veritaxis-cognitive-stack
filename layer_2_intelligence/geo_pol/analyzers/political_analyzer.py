"""
Political System Analyzer
========================

Analyzes political systems, stability, and strategic doctrine.
"""

from typing import Dict, Any
from ..models.entity import GeopoliticalEntity
from ..models.analysis_result import DimensionScore, AnalysisDimension


class PoliticalAnalyzer:
    """
    Analyzer for political dimensions:
    - Political System & Strategic Doctrine
    - Ideological Influence
    - Bureaucratic Efficiency
    - Legal & Regulatory Framework
    """
    
    def __init__(self, config: Dict[str, Any]):
        """Initialize political analyzer"""
        self.config = config
        self.sources = [
            "U.S. State Department", "CSIS", "Freedom House",
            "Transparency International", "World Bank Governance Indicators"
        ]
    
    def analyze(self, entity: GeopoliticalEntity) -> Dict[AnalysisDimension, DimensionScore]:
        """Perform political analysis on entity"""
        results = {}
        
        # Political System Analysis
        political_system = self._analyze_political_system(entity)
        results[AnalysisDimension.POLITICAL_SYSTEM] = political_system
        
        # Ideological Influence
        ideological = self._analyze_ideological_influence(entity)
        results[AnalysisDimension.IDEOLOGICAL_INFLUENCE] = ideological
        
        # Bureaucratic Efficiency
        bureaucratic = self._analyze_bureaucratic_efficiency(entity)
        results[AnalysisDimension.BUREAUCRATIC_EFFICIENCY] = bureaucratic
        
        # Legal & Regulatory
        legal = self._analyze_legal_regulatory(entity)
        results[AnalysisDimension.LEGAL_REGULATORY] = legal
        
        return results
    
    def _analyze_political_system(self, entity: GeopoliticalEntity) -> DimensionScore:
        """Analyze political system and strategic doctrine"""
        score_value = 60.0
        confidence = 0.80
        
        # Adjust based on stability index
        if entity.political_stability_index:
            score_value = entity.political_stability_index
            confidence = 0.90
        
        narrative = f"""
        Political System Analysis for {entity.name}:
        
        Government Type: {entity.government_type or 'Not specified'}
        Head of State: {entity.head_of_state or 'Not specified'}
        
        The political system demonstrates varying levels of stability and
        institutional capacity. Strategic doctrine shapes foreign policy
        and international engagement.
        """
        
        score = DimensionScore(
            dimension=AnalysisDimension.POLITICAL_SYSTEM,
            score=score_value,
            confidence=confidence,
            narrative=narrative.strip(),
            relevance_statement="Political stability directly impacts economic performance and security",
            veritaxis_integration="Use World Bank Governance Indicators and Freedom House scores"
        )
        
        if entity.political_stability_index:
            score.add_quantifiable(
                "Political Stability Index",
                entity.political_stability_index,
                unit="index",
                confidence=0.90,
                source="World Bank"
            )
        
        if entity.un_membership:
            score.add_quantifiable(
                "UN Membership",
                1,
                confidence=1.0,
                source="United Nations"
            )
        
        if entity.major_alliances:
            score.add_quantifiable(
                "Major Alliance Memberships",
                len(entity.major_alliances),
                confidence=0.95,
                source="CSIS"
            )
        
        return score
    
    def _analyze_ideological_influence(self, entity: GeopoliticalEntity) -> DimensionScore:
        """Analyze ideological influence and soft power"""
        score_value = 55.0
        confidence = 0.70
        
        score = DimensionScore(
            dimension=AnalysisDimension.IDEOLOGICAL_INFLUENCE,
            score=score_value,
            confidence=confidence,
            narrative=f"Ideological influence analysis for {entity.name} across regional and global contexts.",
            relevance_statement="Ideological influence shapes alliance formation and conflict dynamics",
            veritaxis_integration="Track narrative spread through social media and diplomatic channels"
        )
        
        score.add_quantifiable(
            "Soft Power Index",
            50.0,  # Placeholder
            unit="index",
            confidence=0.65,
            source="Portland Soft Power Index"
        )
        
        return score
    
    def _analyze_bureaucratic_efficiency(self, entity: GeopoliticalEntity) -> DimensionScore:
        """Analyze bureaucratic efficiency"""
        score_value = 60.0
        confidence = 0.75
        
        score = DimensionScore(
            dimension=AnalysisDimension.BUREAUCRATIC_EFFICIENCY,
            score=score_value,
            confidence=confidence,
            narrative=f"Bureaucratic efficiency assessment for {entity.name}.",
            relevance_statement="Bureaucratic efficiency affects policy implementation speed",
            veritaxis_integration="Use World Bank Doing Business indicators"
        )
        
        score.add_quantifiable(
            "Government Effectiveness",
            60.0,  # Placeholder
            unit="percentile",
            confidence=0.80,
            source="World Bank"
        )
        
        return score
    
    def _analyze_legal_regulatory(self, entity: GeopoliticalEntity) -> DimensionScore:
        """Analyze legal and regulatory framework"""
        score_value = 65.0
        confidence = 0.75
        
        score = DimensionScore(
            dimension=AnalysisDimension.LEGAL_REGULATORY,
            score=score_value,
            confidence=confidence,
            narrative=f"Legal and regulatory framework analysis for {entity.name}.",
            relevance_statement="Strong legal frameworks attract investment and ensure stability",
            veritaxis_integration="Use Rule of Law Index and regulatory quality indicators"
        )
        
        score.add_quantifiable(
            "Rule of Law Index",
            0.65,  # Placeholder
            unit="index",
            confidence=0.85,
            source="World Justice Project"
        )
        
        return score
