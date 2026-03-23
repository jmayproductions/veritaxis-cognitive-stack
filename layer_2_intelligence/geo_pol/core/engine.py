"""
Core Geopolitical Analysis Engine
=================================

Main engine orchestrating entity analysis across all dimensions.
"""

from dataclasses import dataclass
from datetime import datetime
from typing import Dict, List, Optional, Any
from pathlib import Path
import time

from ..models.entity import Entity, GeopoliticalEntity, EntityType
from ..models.analysis_result import AnalysisResult, AnalysisDimension, DimensionScore
from ..analyzers.cultural_analyzer import CulturalAnalyzer
from ..analyzers.political_analyzer import PoliticalAnalyzer
from ..analyzers.economic_analyzer import EconomicAnalyzer
from ..analyzers.financial_analyzer import FinancialAnalyzer
from ..analyzers.security_analyzer import SecurityAnalyzer
from ..analyzers.social_media_analyzer import SocialMediaAnalyzer
from ..analyzers.forensic_analyzer import ForensicAnalyzer


class GeopoliticalEngine:
    """
    Main engine for comprehensive geopolitical entity analysis.
    
    Supports:
    - 40+ dimensional analysis
    - Multi-entity comparison
    - Time-series tracking
    - Risk assessment
    - Scenario modeling
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialize the geopolitical analysis engine.
        
        Args:
            config: Configuration dictionary for analyzers
        """
        self.config = config or {}
        
        # Initialize analyzers
        self.cultural_analyzer = CulturalAnalyzer(self.config.get('cultural', {}))
        self.political_analyzer = PoliticalAnalyzer(self.config.get('political', {}))
        self.economic_analyzer = EconomicAnalyzer(self.config.get('economic', {}))
        self.financial_analyzer = FinancialAnalyzer(self.config.get('financial', {}))
        self.security_analyzer = SecurityAnalyzer(self.config.get('security', {}))
        self.social_media_analyzer = SocialMediaAnalyzer(self.config.get('social_media', {}))
        self.forensic_analyzer = ForensicAnalyzer(self.config.get('forensic', {}))
        
        # Analysis cache
        self.cache: Dict[str, AnalysisResult] = {}
        
        print(f"✓ GEOPOL Engine initialized with {len(self._get_all_analyzers())} analyzers")
    
    def _get_all_analyzers(self) -> List[Any]:
        """Get list of all registered analyzers"""
        return [
            self.cultural_analyzer,
            self.political_analyzer,
            self.economic_analyzer,
            self.financial_analyzer,
            self.security_analyzer,
            self.social_media_analyzer,
            self.forensic_analyzer
        ]
    
    def analyze_entity(
        self,
        name: str,
        entity_type: EntityType,
        dimensions: Optional[List[str]] = None,
        include_blockchain: bool = False,
        include_social_media: bool = False,
        include_financial: bool = False,
        use_cache: bool = True,
        entity: Optional[Any] = None,  # pre-built GeopoliticalEntity from nations_registry
    ) -> AnalysisResult:
        """
        Perform comprehensive analysis on an entity.
        
        Args:
            name: Entity name
            entity_type: Type of entity (country, FTO, etc.)
            dimensions: Specific dimensions to analyze (None = all)
            include_blockchain: Include blockchain analysis
            include_social_media: Include social media analysis
            include_financial: Include financial analysis
            use_cache: Use cached results if available
        
        Returns:
            AnalysisResult with scores across all requested dimensions
        """
        cache_key = f"{name}_{entity_type.value}"
        
        if use_cache and cache_key in self.cache:
            print(f"✓ Using cached analysis for {name}")
            return self.cache[cache_key]
        
        print(f"\n╔══════════════════════════════════════════════════════╗")
        print(f"║ Starting Analysis: {name:<35} ║")
        print(f"║ Entity Type: {entity_type.value:<41} ║")
        print(f"╚══════════════════════════════════════════════════════╝\n")
        
        start_time = time.time()
        
        # Use pre-built entity if provided; otherwise create a blank shell
        if entity is None:
            entity = GeopoliticalEntity(
                name=name,
                entity_type=entity_type
            )
        
        # Initialize result
        result = AnalysisResult(
            entity_name=name,
            entity_type=entity_type.value
        )
        
        # Determine dimensions to analyze
        if dimensions is None:
            # Analyze all dimensions
            target_dimensions = list(AnalysisDimension)
        else:
            # Convert dimension names to enums
            target_dimensions = [
                AnalysisDimension[d.upper()] for d in dimensions
                if hasattr(AnalysisDimension, d.upper())
            ]
        
        # Run analyses
        analyzed_count = 0
        
        # Cultural analysis
        if any(d in target_dimensions for d in [
            AnalysisDimension.CULTURAL_IDENTITY,
            AnalysisDimension.CROSS_CULTURAL_COMMUNICATION,
            AnalysisDimension.CULTURAL_NUANCE
        ]):
            print("→ Running cultural analysis...")
            cultural_scores = self.cultural_analyzer.analyze(entity)
            for dim, score in cultural_scores.items():
                result.dimensions[dim] = score
                analyzed_count += 1
        
        # Political analysis
        if any(d in target_dimensions for d in [
            AnalysisDimension.POLITICAL_SYSTEM,
            AnalysisDimension.IDEOLOGICAL_INFLUENCE,
            AnalysisDimension.BUREAUCRATIC_EFFICIENCY
        ]):
            print("→ Running political analysis...")
            political_scores = self.political_analyzer.analyze(entity)
            for dim, score in political_scores.items():
                result.dimensions[dim] = score
                analyzed_count += 1
        
        # Economic analysis
        if any(d in target_dimensions for d in [
            AnalysisDimension.ECONOMIC_STRATEGY,
            AnalysisDimension.MARKET_DYNAMICS,
            AnalysisDimension.ENERGY_RESOURCES
        ]):
            print("→ Running economic analysis...")
            economic_scores = self.economic_analyzer.analyze(entity)
            for dim, score in economic_scores.items():
                result.dimensions[dim] = score
                analyzed_count += 1
        
        # Financial analysis
        if include_financial or any(d in target_dimensions for d in [
            AnalysisDimension.FINANCIAL_TRAILS,
            AnalysisDimension.BANKING_NETWORKS,
            AnalysisDimension.ILLICIT_FLOWS,
            AnalysisDimension.LOBBYING_PACS
        ]):
            print("→ Running financial analysis...")
            financial_scores = self.financial_analyzer.analyze(entity)
            for dim, score in financial_scores.items():
                result.dimensions[dim] = score
                analyzed_count += 1
        
        # Security analysis
        if any(d in target_dimensions for d in [
            AnalysisDimension.SECURITY_MILITARY,
            AnalysisDimension.INFORMATION_WARFARE
        ]):
            print("→ Running security analysis...")
            security_scores = self.security_analyzer.analyze(entity)
            for dim, score in security_scores.items():
                result.dimensions[dim] = score
                analyzed_count += 1
        
        # Social media analysis
        if include_social_media or any(d in target_dimensions for d in [
            AnalysisDimension.SOCIAL_MEDIA_COMPREHENSIVE,
            AnalysisDimension.SOCIAL_MEDIA_BOT_DETECTION,
            AnalysisDimension.SOCIAL_MEDIA_CLAIM_VERIFICATION
        ]):
            print("→ Running social media analysis...")
            social_scores = self.social_media_analyzer.analyze(entity)
            for dim, score in social_scores.items():
                result.dimensions[dim] = score
                analyzed_count += 1
        
        # Forensic analysis
        if any(d in target_dimensions for d in [
            AnalysisDimension.FORENSIC_AUTHENTICITY,
            AnalysisDimension.ATTRIBUTION_ANALYSIS
        ]):
            print("→ Running forensic analysis...")
            forensic_scores = self.forensic_analyzer.analyze(entity)
            for dim, score in forensic_scores.items():
                result.dimensions[dim] = score
                analyzed_count += 1
        
        # Blockchain analysis
        if include_blockchain:
            print("→ Running blockchain analysis...")
            # This will be handled by integrations
            pass
        
        # Finalize result
        result._recalculate_overall()
        
        end_time = time.time()
        result.analysis_duration_seconds = end_time - start_time
        
        # Cache result
        if use_cache:
            self.cache[cache_key] = result
        
        print(f"\n✓ Analysis complete!")
        print(f"  Dimensions analyzed: {analyzed_count}")
        print(f"  Overall score: {result.overall_score:.2f}/100")
        print(f"  Risk level: {result.risk_level}")
        print(f"  Duration: {result.analysis_duration_seconds:.2f}s\n")
        
        return result
    
    def compare_entities(
        self,
        entities: List[tuple[str, EntityType]],
        dimensions: Optional[List[AnalysisDimension]] = None
    ) -> Dict[str, AnalysisResult]:
        """
        Compare multiple entities across dimensions.
        
        Args:
            entities: List of (name, entity_type) tuples
            dimensions: Dimensions to compare (None = all)
        
        Returns:
            Dictionary mapping entity names to their analysis results
        """
        print(f"\n╔══════════════════════════════════════════════════════╗")
        print(f"║ Comparative Analysis: {len(entities)} entities{' ' * (25 - len(str(len(entities))))}║")
        print(f"╚══════════════════════════════════════════════════════╝\n")
        
        results = {}
        
        for name, entity_type in entities:
            result = self.analyze_entity(
                name=name,
                entity_type=entity_type,
                dimensions=[d.value for d in dimensions] if dimensions else None
            )
            results[name] = result
        
        # Generate comparison summary
        print("\n" + "═" * 56)
        print("COMPARISON SUMMARY")
        print("═" * 56)
        
        for name, result in results.items():
            print(f"{name:30} | Score: {result.overall_score:>6.2f} | Risk: {result.risk_level}")
        
        print("═" * 56 + "\n")
        
        return results
    
    def clear_cache(self):
        """Clear the analysis cache"""
        self.cache.clear()
        print("✓ Analysis cache cleared")


class AnalysisPipeline:
    """
    Pipeline for batch entity analysis.
    """
    
    def __init__(self, engine: Optional[GeopoliticalEngine] = None):
        """
        Initialize analysis pipeline.
        
        Args:
            engine: GeopoliticalEngine instance (creates new if None)
        """
        self.engine = engine or GeopoliticalEngine()
        self.results: List[AnalysisResult] = []
    
    def add_entity(self, name: str, entity_type: EntityType):
        """Add entity to pipeline"""
        result = self.engine.analyze_entity(name, entity_type)
        self.results.append(result)
        return result
    
    def add_entities(self, entities: List[tuple[str, EntityType]]):
        """Add multiple entities to pipeline"""
        for name, entity_type in entities:
            self.add_entity(name, entity_type)
    
    def export_results(self, output_dir: Path):
        """Export all results to directory"""
        output_dir.mkdir(parents=True, exist_ok=True)
        
        for result in self.results:
            filename = f"{result.entity_name.replace(' ', '_')}_analysis.json"
            filepath = output_dir / filename
            result.save(filepath)
            print(f"✓ Exported: {filepath}")
    
    def get_summary_report(self) -> str:
        """Generate summary report for all entities"""
        lines = [
            "╔══════════════════════════════════════════════════════╗",
            "║          GEOPOL Pipeline Summary Report             ║",
            "╚══════════════════════════════════════════════════════╝",
            "",
            f"Total Entities Analyzed: {len(self.results)}",
            "─" * 56
        ]
        
        for result in self.results:
            lines.append(f"\n{result.entity_name} ({result.entity_type})")
            lines.append(f"  Score: {result.overall_score:.2f}/100")
            lines.append(f"  Risk: {result.risk_level}")
            lines.append(f"  Dimensions: {len(result.dimensions)}")
        
        lines.append("\n" + "═" * 56)
        
        return "\n".join(lines)
