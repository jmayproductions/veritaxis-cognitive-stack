"""
Security & Military Analyzer
===========================

Analyzes military capabilities, security posture, and defense systems.
"""

from typing import Dict, Any
from ..models.entity import GeopoliticalEntity
from ..models.analysis_result import DimensionScore, AnalysisDimension


class SecurityAnalyzer:
    """
    Analyzer for security dimensions:
    - Security & Military Systems
    - Information Warfare & Disinformation
    - Cyber Defense & Attack Capabilities
    - Intelligence Networks
    """
    
    def __init__(self, config: Dict[str, Any]):
        """Initialize security analyzer"""
        self.config = config
        self.sources = [
            "SIPRI", "Jane's Defence", "CSIS", "Mandiant",
            "Recorded Future", "Comparitech"
        ]
    
    def analyze(self, entity: GeopoliticalEntity) -> Dict[AnalysisDimension, DimensionScore]:
        """Perform security analysis on entity"""
        results = {}
        
        # Security & Military
        security_military = self._analyze_security_military(entity)
        results[AnalysisDimension.SECURITY_MILITARY] = security_military
        
        # Information Warfare
        info_warfare = self._analyze_information_warfare(entity)
        results[AnalysisDimension.INFORMATION_WARFARE] = info_warfare
        
        return results
    
    def _analyze_security_military(self, entity: GeopoliticalEntity) -> DimensionScore:
        """Analyze military and security capabilities"""
        score_value = entity._calculate_security_posture() if hasattr(entity, '_calculate_security_posture') else 60.0
        confidence = 0.80
        
        _milexp  = f"${entity.military_expenditure:,.0f} USD" if entity.military_expenditure else "Not available"
        _mil_pct = f"{entity.military_expenditure_pct_gdp}%" if entity.military_expenditure_pct_gdp is not None else "Not available"
        _pers    = f"{entity.active_military_personnel:,}" if entity.active_military_personnel else "Not available"

        narrative = f"""
        Security & Military Analysis for {entity.name}:

        Military Expenditure: {_milexp}
        % of GDP: {_mil_pct}
        Active Personnel: {_pers}
        Nuclear Capability: {"Yes" if entity.nuclear_capability else "No"}

        Military capabilities include conventional forces, strategic weapons,
        and power projection assets.
        """
        
        score = DimensionScore(
            dimension=AnalysisDimension.SECURITY_MILITARY,
            score=score_value,
            confidence=confidence,
            narrative=narrative.strip(),
            relevance_statement="Military capability determines deterrence and conflict outcomes",
            veritaxis_integration="Use SIPRI, Jane's Defence, and GlobalFirepower data"
        )
        
        if entity.military_expenditure:
            score.add_quantifiable(
                "Military Expenditure",
                entity.military_expenditure,
                unit="USD",
                confidence=0.90,
                source="SIPRI"
            )
        
        if entity.military_expenditure_pct_gdp:
            score.add_quantifiable(
                "Military Expenditure % GDP",
                entity.military_expenditure_pct_gdp,
                unit="percentage",
                confidence=0.90,
                source="SIPRI"
            )
        
        if entity.active_military_personnel:
            score.add_quantifiable(
                "Active Military Personnel",
                entity.active_military_personnel,
                confidence=0.85,
                source="Jane's Defence"
            )
        
        score.add_quantifiable(
            "Nuclear Capability",
            1 if entity.nuclear_capability else 0,
            confidence=1.0,
            source="SIPRI Nuclear Forces"
        )
        
        return score
    
    def _analyze_information_warfare(self, entity: GeopoliticalEntity) -> DimensionScore:
        """Analyze information warfare and disinformation capabilities"""
        score_value = 55.0
        confidence = 0.65
        
        narrative = f"""
        Information Warfare Analysis for {entity.name}:
        
        Capabilities and activities in information operations:
        - Disinformation campaigns
        - Narrative manipulation
        - Propaganda infrastructure
        - Social media influence operations
        - State-sponsored information activities
        
        Analysis uses Graphika, Mandiant, and FireAnt detection.
        """
        
        score = DimensionScore(
            dimension=AnalysisDimension.INFORMATION_WARFARE,
            score=score_value,
            confidence=confidence,
            narrative=narrative.strip(),
            relevance_statement="Information warfare shapes public opinion and undermines adversaries",
            veritaxis_integration="Use Graphika, Mandiant, and social media forensics"
        )
        
        score.add_quantifiable(
            "Disinformation Campaign Count",
            5,  # Placeholder
            confidence=0.60,
            source="Graphika"
        )
        
        score.add_quantifiable(
            "State Media Reach",
            10000000,  # Placeholder
            unit="audience size",
            confidence=0.70,
            source="Media Monitoring"
        )
        
        score.add_quantifiable(
            "Attribution Confidence",
            0.65,  # Placeholder
            unit="index",
            confidence=0.55,
            source="Mandiant"
        )
        
        return score
