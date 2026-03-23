"""
Economic Strategy Analyzer
=========================

Analyzes economic systems, strategies, and market dynamics.
"""

from typing import Dict, Any
from ..models.entity import GeopoliticalEntity
from ..models.analysis_result import DimensionScore, AnalysisDimension


class EconomicAnalyzer:
    """
    Analyzer for economic dimensions:
    - Economic Strategy
    - Market Dynamics
    - Energy & Resources
    - Trade Patterns
    """
    
    def __init__(self, config: Dict[str, Any]):
        """Initialize economic analyzer"""
        self.config = config
        self.sources = [
            "World Bank", "IMF", "IEA", "IRENA",
            "Bloomberg", "Refinitiv"
        ]
    
    def analyze(self, entity: GeopoliticalEntity) -> Dict[AnalysisDimension, DimensionScore]:
        """Perform economic analysis on entity"""
        results = {}
        
        # Economic Strategy
        economic_strategy = self._analyze_economic_strategy(entity)
        results[AnalysisDimension.ECONOMIC_STRATEGY] = economic_strategy
        
        # Market Dynamics
        market = self._analyze_market_dynamics(entity)
        results[AnalysisDimension.MARKET_DYNAMICS] = market
        
        # Energy & Resources
        energy = self._analyze_energy_resources(entity)
        results[AnalysisDimension.ENERGY_RESOURCES] = energy
        
        return results
    
    def _analyze_economic_strategy(self, entity: GeopoliticalEntity) -> DimensionScore:
        """Analyze economic strategy and performance"""
        score_value = entity._calculate_economic_health() if hasattr(entity, '_calculate_economic_health') else 60.0
        confidence = 0.85
        
        _gdp       = f"${entity.gdp:,.0f} USD" if entity.gdp else "Not available"
        _gdp_pc    = f"${entity.gdp_per_capita:,.0f}" if entity.gdp_per_capita else "Not available"
        _growth    = f"{entity.gdp_growth_rate}%" if entity.gdp_growth_rate is not None else "Not available"
        _industries = ', '.join(entity.major_industries[:3]) if entity.major_industries else 'diversified sectors'

        narrative = f"""
        Economic Strategy Analysis for {entity.name}:

        GDP: {_gdp}
        GDP per capita: {_gdp_pc}
        Growth rate: {_growth}

        Economic strategy focuses on {_industries}.
        """
        
        score = DimensionScore(
            dimension=AnalysisDimension.ECONOMIC_STRATEGY,
            score=score_value,
            confidence=confidence,
            narrative=narrative.strip(),
            relevance_statement="Economic strategy determines long-term growth trajectory",
            veritaxis_integration="Use World Bank and IMF economic indicators"
        )
        
        if entity.gdp:
            score.add_quantifiable(
                "GDP",
                entity.gdp,
                unit="USD",
                confidence=0.95,
                source="World Bank"
            )
        
        if entity.gdp_growth_rate:
            score.add_quantifiable(
                "GDP Growth Rate",
                entity.gdp_growth_rate,
                unit="percentage",
                confidence=0.90,
                source="IMF"
            )
        
        if entity.unemployment_rate:
            score.add_quantifiable(
                "Unemployment Rate",
                entity.unemployment_rate,
                unit="percentage",
                confidence=0.85,
                source="ILO"
            )
        
        return score
    
    def _analyze_market_dynamics(self, entity: GeopoliticalEntity) -> DimensionScore:
        """Analyze market dynamics"""
        score_value = 65.0
        confidence = 0.75
        
        score = DimensionScore(
            dimension=AnalysisDimension.MARKET_DYNAMICS,
            score=score_value,
            confidence=confidence,
            narrative=f"Market dynamics analysis for {entity.name} including trade, investment, and currency.",
            relevance_statement="Market dynamics affect economic stability and investor confidence",
            veritaxis_integration="Use Bloomberg, Refinitiv, and central bank data"
        )
        
        if entity.trade_partners:
            score.add_quantifiable(
                "Major Trade Partners",
                len(entity.trade_partners),
                confidence=0.90,
                source="WTO"
            )
        
        return score
    
    def _analyze_energy_resources(self, entity: GeopoliticalEntity) -> DimensionScore:
        """Analyze energy and resource systems"""
        score_value = 60.0
        confidence = 0.70
        
        # Adjust based on energy diversity
        if entity.energy_sources:
            diversity = len(entity.energy_sources)
            score_value += min(diversity * 5, 20)
        
        narrative = f"""
        Energy & Resources Analysis for {entity.name}:
        
        Energy Sources: {', '.join(entity.energy_sources.keys()) if entity.energy_sources else 'Not specified'}
        Natural Resources: {', '.join(entity.natural_resources[:5]) if entity.natural_resources else 'Not specified'}
        Water Stress: {entity.water_stress_level or 'Not assessed'}
        """
        
        score = DimensionScore(
            dimension=AnalysisDimension.ENERGY_RESOURCES,
            score=min(score_value, 100),
            confidence=confidence,
            narrative=narrative.strip(),
            relevance_statement="Energy security drives strategic priorities and alliances",
            veritaxis_integration="Use IEA, IRENA, and USGS resource data"
        )
        
        if entity.energy_sources:
            for source, percentage in entity.energy_sources.items():
                score.add_quantifiable(
                    f"Energy from {source}",
                    percentage,
                    unit="percentage",
                    confidence=0.85,
                    source="IEA"
                )
        
        if entity.natural_resources:
            score.add_quantifiable(
                "Natural Resource Diversity",
                len(entity.natural_resources),
                confidence=0.75,
                source="USGS"
            )
        
        return score
