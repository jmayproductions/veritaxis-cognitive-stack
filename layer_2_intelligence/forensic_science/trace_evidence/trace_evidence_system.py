"""
Trace Evidence Analysis Integration Module
Comprehensive trace evidence examination system integrating all specialized analyzers.

This module coordinates the complete trace evidence analysis workflow and
provides unified access to all trace evidence analysis capabilities.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any, Union
from datetime import datetime
from enum import Enum

from .core_framework import (
    TraceEvidenceAnalyzer, TraceEvidenceItem, AnalysisResult, 
    ComparisonAnalysis, EvidenceType, AnalysisMethod, ComparisonResult
)
from .fiber_analysis import FiberAnalyzer, FiberAnalysisResult
from .paint_analysis import PaintAnalyzer, PaintAnalysisResult  
from .glass_analysis import GlassAnalyzer, GlassAnalysisResult
from .soil_analysis import SoilAnalyzer, SoilAnalysisResult


@dataclass
class TraceEvidenceReport:
    """Comprehensive trace evidence examination report"""
    case_number: str
    report_id: str
    examination_date: datetime
    examiner: str
    evidence_items: List[TraceEvidenceItem] = field(default_factory=list)
    analysis_results: List[AnalysisResult] = field(default_factory=list)
    comparisons: List[ComparisonAnalysis] = field(default_factory=list)
    conclusions: List[str] = field(default_factory=list)
    recommendations: List[str] = field(default_factory=list)
    limitations: List[str] = field(default_factory=list)
    quality_assurance: Dict[str, Any] = field(default_factory=dict)


class TraceEvidenceExaminationSystem:
    """
    Integrated trace evidence examination system
    Coordinates all specialized trace evidence analyzers
    """
    
    def __init__(self):
        # Initialize specialized analyzers
        self.fiber_analyzer = FiberAnalyzer()
        self.paint_analyzer = PaintAnalyzer()
        self.glass_analyzer = GlassAnalyzer()
        self.soil_analyzer = SoilAnalyzer()
        
        # Master evidence registry
        self.evidence_registry: Dict[str, TraceEvidenceItem] = {}
        self.case_registry: Dict[str, List[str]] = {}  # case_id -> evidence_ids
        self.reports: Dict[str, TraceEvidenceReport] = {}
        
        # Analysis routing
        self.analyzer_map = {
            EvidenceType.FIBER: self.fiber_analyzer,
            EvidenceType.PAINT: self.paint_analyzer,
            EvidenceType.GLASS: self.glass_analyzer,
            EvidenceType.SOIL: self.soil_analyzer
        }
        
    def register_case_evidence(self, case_number: str, evidence_items: List[TraceEvidenceItem]) -> List[str]:
        """
        Register multiple evidence items for a case
        
        Args:
            case_number: Case identifier
            evidence_items: List of evidence items to register
            
        Returns:
            List of evidence IDs successfully registered
        """
        registered_ids = []
        
        for evidence in evidence_items:
            # Register with appropriate analyzer
            if evidence.evidence_type in self.analyzer_map:
                analyzer = self.analyzer_map[evidence.evidence_type]
                analyzer.register_evidence(evidence)
                
                # Add to master registry
                self.evidence_registry[evidence.evidence_id] = evidence
                
                # Associate with case
                if case_number not in self.case_registry:
                    self.case_registry[case_number] = []
                self.case_registry[case_number].append(evidence.evidence_id)
                
                registered_ids.append(evidence.evidence_id)
                
        return registered_ids
    
    def perform_comprehensive_analysis(self, evidence_id: str, 
                                     analysis_methods: Optional[List[AnalysisMethod]] = None) -> List[AnalysisResult]:
        """
        Perform comprehensive analysis on evidence item
        
        Args:
            evidence_id: Evidence to analyze
            analysis_methods: Specific methods to use (if None, uses recommended methods)
            
        Returns:
            List of analysis results
        """
        if evidence_id not in self.evidence_registry:
            raise ValueError(f"Evidence {evidence_id} not registered")
            
        evidence = self.evidence_registry[evidence_id]
        analyzer = self.analyzer_map.get(evidence.evidence_type)
        
        if not analyzer:
            raise ValueError(f"No analyzer available for evidence type {evidence.evidence_type}")
            
        # Determine analysis methods if not specified
        if analysis_methods is None:
            analysis_methods = self._get_recommended_methods(evidence.evidence_type)
            
        results = []
        
        # Perform each analysis method
        for method in analysis_methods:
            try:
                # Get method-specific parameters
                parameters = self._get_method_parameters(evidence, method)
                
                # Perform analysis
                result = analyzer.analyze_evidence(evidence_id, method, parameters)
                results.append(result)
                
            except Exception as e:
                # Log error but continue with other methods
                print(f"Error in {method.value} analysis for {evidence_id}: {str(e)}")
                
        return results
    
    def perform_case_comparisons(self, case_number: str, 
                               comparison_groups: Optional[List[Tuple[str, str]]] = None) -> List[ComparisonAnalysis]:
        """
        Perform all relevant comparisons for a case
        
        Args:
            case_number: Case to analyze
            comparison_groups: Specific evidence pairs to compare (if None, compares all relevant pairs)
            
        Returns:
            List of comparison analyses
        """
        if case_number not in self.case_registry:
            raise ValueError(f"Case {case_number} not found")
            
        evidence_ids = self.case_registry[case_number]
        
        # Determine comparison pairs if not specified
        if comparison_groups is None:
            comparison_groups = self._determine_comparison_groups(evidence_ids)
            
        comparisons = []
        
        for evidence_1_id, evidence_2_id in comparison_groups:
            if evidence_1_id not in self.evidence_registry or evidence_2_id not in self.evidence_registry:
                continue
                
            evidence_1 = self.evidence_registry[evidence_1_id]
            evidence_2 = self.evidence_registry[evidence_2_id]
            
            # Only compare same evidence types
            if evidence_1.evidence_type != evidence_2.evidence_type:
                continue
                
            analyzer = self.analyzer_map.get(evidence_1.evidence_type)
            if not analyzer:
                continue
                
            try:
                # Get recommended comparison methods
                comparison_methods = self._get_recommended_comparison_methods(evidence_1.evidence_type)
                
                # Perform comparison
                comparison = analyzer.compare_evidence(evidence_1_id, evidence_2_id, comparison_methods)
                comparisons.append(comparison)
                
            except Exception as e:
                print(f"Error comparing {evidence_1_id} vs {evidence_2_id}: {str(e)}")
                
        return comparisons
    
    def generate_case_report(self, case_number: str, examiner: str) -> TraceEvidenceReport:
        """
        Generate comprehensive case report
        
        Args:
            case_number: Case to report on
            examiner: Examiner name
            
        Returns:
            Complete trace evidence report
        """
        if case_number not in self.case_registry:
            raise ValueError(f"Case {case_number} not found")
            
        evidence_ids = self.case_registry[case_number]
        
        # Collect all evidence items
        evidence_items = [self.evidence_registry[eid] for eid in evidence_ids]
        
        # Collect all analysis results
        all_results = []
        for evidence_type, analyzer in self.analyzer_map.items():
            results = [r for r in analyzer.analysis_database.values() 
                      if r.evidence_id in evidence_ids]
            all_results.extend(results)
            
        # Collect all comparisons
        all_comparisons = []
        for evidence_type, analyzer in self.analyzer_map.items():
            comparisons = [c for c in analyzer.comparison_database.values()
                          if c.evidence_1_id in evidence_ids and c.evidence_2_id in evidence_ids]
            all_comparisons.extend(comparisons)
            
        # Generate report
        report = TraceEvidenceReport(
            case_number=case_number,
            report_id=f"TER_{case_number}_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            examination_date=datetime.now(),
            examiner=examiner,
            evidence_items=evidence_items,
            analysis_results=all_results,
            comparisons=all_comparisons
        )
        
        # Generate conclusions and recommendations
        report.conclusions = self._generate_case_conclusions(all_results, all_comparisons)
        report.recommendations = self._generate_recommendations(all_results, all_comparisons)
        report.limitations = self._identify_limitations(all_results)
        report.quality_assurance = self._perform_quality_assurance(all_results, all_comparisons)
        
        # Store report
        self.reports[report.report_id] = report
        
        return report
    
    def get_evidence_summary(self, evidence_id: str) -> Dict[str, Any]:
        """Get comprehensive summary of evidence analysis"""
        
        if evidence_id not in self.evidence_registry:
            raise ValueError(f"Evidence {evidence_id} not found")
            
        evidence = self.evidence_registry[evidence_id]
        analyzer = self.analyzer_map.get(evidence.evidence_type)
        
        if not analyzer:
            return {"error": f"No analyzer for {evidence.evidence_type}"}
            
        # Get all analysis results for this evidence
        results = [r for r in analyzer.analysis_database.values() 
                  if r.evidence_id == evidence_id]
        
        # Get all comparisons involving this evidence
        comparisons = [c for c in analyzer.comparison_database.values()
                      if c.evidence_1_id == evidence_id or c.evidence_2_id == evidence_id]
        
        summary = {
            "evidence_info": {
                "id": evidence.evidence_id,
                "type": evidence.evidence_type.value,
                "description": evidence.physical_description,
                "collection_date": evidence.collection_date.isoformat(),
                "collection_location": evidence.collection_location,
                "quantity": evidence.quantity
            },
            "analysis_summary": {
                "total_analyses": len(results),
                "methods_used": list(set(r.method.value for r in results)),
                "average_quality": sum(r.quality_score for r in results) / len(results) if results else 0,
                "best_result": max(results, key=lambda r: r.quality_score) if results else None
            },
            "comparison_summary": {
                "total_comparisons": len(comparisons),
                "associations": len([c for c in comparisons if c.result == ComparisonResult.ASSOCIATION]),
                "eliminations": len([c for c in comparisons if c.result == ComparisonResult.ELIMINATION]),
                "inconclusive": len([c for c in comparisons if c.result == ComparisonResult.INCONCLUSIVE])
            }
        }
        
        return summary
    
    # Helper methods
    def _get_recommended_methods(self, evidence_type: EvidenceType) -> List[AnalysisMethod]:
        """Get recommended analysis methods for evidence type"""
        
        method_recommendations = {
            EvidenceType.FIBER: [
                AnalysisMethod.OPTICAL_MICROSCOPY,
                AnalysisMethod.PLM,
                AnalysisMethod.FTIR,
                AnalysisMethod.MICRO_SPECTROPHOTOMETRY
            ],
            EvidenceType.PAINT: [
                AnalysisMethod.STEREOMICROSCOPY,
                AnalysisMethod.FTIR,
                AnalysisMethod.SEM_EDS,
                AnalysisMethod.MICRO_SPECTROPHOTOMETRY
            ],
            EvidenceType.GLASS: [
                AnalysisMethod.REFRACTIVE_INDEX,
                AnalysisMethod.SEM_EDS,
                AnalysisMethod.DENSITY_MEASUREMENT,
                AnalysisMethod.OPTICAL_MICROSCOPY
            ],
            EvidenceType.SOIL: [
                AnalysisMethod.PARTICLE_SIZE_ANALYSIS,
                AnalysisMethod.XRD,
                AnalysisMethod.SEM_EDS,
                AnalysisMethod.COLOR_ANALYSIS
            ]
        }
        
        return method_recommendations.get(evidence_type, [])
    
    def _get_recommended_comparison_methods(self, evidence_type: EvidenceType) -> List[AnalysisMethod]:
        """Get recommended comparison methods for evidence type"""
        
        # Use subset of most discriminating methods for comparison
        comparison_methods = {
            EvidenceType.FIBER: [AnalysisMethod.FTIR, AnalysisMethod.MICRO_SPECTROPHOTOMETRY],
            EvidenceType.PAINT: [AnalysisMethod.FTIR, AnalysisMethod.SEM_EDS],
            EvidenceType.GLASS: [AnalysisMethod.REFRACTIVE_INDEX, AnalysisMethod.SEM_EDS],
            EvidenceType.SOIL: [AnalysisMethod.XRD, AnalysisMethod.SEM_EDS]
        }
        
        return comparison_methods.get(evidence_type, [])
    
    def _get_method_parameters(self, evidence: TraceEvidenceItem, method: AnalysisMethod) -> Dict[str, Any]:
        """Generate method-specific parameters for analysis"""
        
        # Base parameters
        parameters = {
            'instrument': f'Standard {method.value} instrument',
            'operator': 'Automated System',
            'date': datetime.now().isoformat()
        }
        
        # Method-specific mock parameters for demonstration
        if method == AnalysisMethod.REFRACTIVE_INDEX:
            parameters.update({
                'refractive_index': 1.5163,
                'uncertainty': 0.0001,
                'temperature': 25.0
            })
        elif method == AnalysisMethod.SEM_EDS:
            parameters.update({
                'elemental_composition': {
                    'Si': 25.3, 'Al': 8.1, 'Fe': 4.2, 'Ca': 3.8, 'Na': 2.1, 'K': 1.9
                }
            })
        elif method == AnalysisMethod.FTIR:
            parameters.update({
                'ftir_data': [
                    {'absorption_bands': [(1730, 1735), (1450, 1455)]}
                ]
            })
        # Add more method-specific parameters as needed
        
        return parameters
    
    def _determine_comparison_groups(self, evidence_ids: List[str]) -> List[Tuple[str, str]]:
        """Determine which evidence items should be compared"""
        
        groups = []
        
        # Group by evidence type
        type_groups = {}
        for eid in evidence_ids:
            evidence = self.evidence_registry[eid]
            if evidence.evidence_type not in type_groups:
                type_groups[evidence.evidence_type] = []
            type_groups[evidence.evidence_type].append(eid)
            
        # Generate all pairs within each type
        for evidence_type, type_evidence_ids in type_groups.items():
            for i in range(len(type_evidence_ids)):
                for j in range(i + 1, len(type_evidence_ids)):
                    groups.append((type_evidence_ids[i], type_evidence_ids[j]))
                    
        return groups
    
    def _generate_case_conclusions(self, results: List[AnalysisResult], 
                                 comparisons: List[ComparisonAnalysis]) -> List[str]:
        """Generate case-level conclusions"""
        
        conclusions = []
        
        # Analysis summary
        if results:
            conclusions.append(f"Total of {len(results)} analyses performed on trace evidence")
            
            # Quality assessment
            avg_quality = sum(r.quality_score for r in results) / len(results)
            conclusions.append(f"Average analysis quality score: {avg_quality:.2f}")
            
        # Comparison summary
        if comparisons:
            associations = len([c for c in comparisons if c.result == ComparisonResult.ASSOCIATION])
            eliminations = len([c for c in comparisons if c.result == ComparisonResult.ELIMINATION])
            
            conclusions.append(f"Comparison results: {associations} associations, {eliminations} eliminations")
            
            # Significant findings
            high_confidence = [c for c in comparisons if c.confidence_level > 0.8]
            if high_confidence:
                conclusions.append(f"{len(high_confidence)} high-confidence comparison results obtained")
                
        return conclusions
    
    def _generate_recommendations(self, results: List[AnalysisResult], 
                                comparisons: List[ComparisonAnalysis]) -> List[str]:
        """Generate recommendations for further analysis"""
        
        recommendations = []
        
        # Low quality results
        low_quality = [r for r in results if r.quality_score < 0.6]
        if low_quality:
            recommendations.append("Consider additional analysis methods for low-quality results")
            
        # Inconclusive comparisons
        inconclusive = [c for c in comparisons if c.result == ComparisonResult.INCONCLUSIVE]
        if inconclusive:
            recommendations.append("Additional discriminating analysis recommended for inconclusive comparisons")
            
        # Missing analysis types
        evidence_types = set(self.evidence_registry[r.evidence_id].evidence_type for r in results)
        for etype in evidence_types:
            performed_methods = set(r.method for r in results 
                                  if self.evidence_registry[r.evidence_id].evidence_type == etype)
            recommended_methods = set(self._get_recommended_methods(etype))
            missing_methods = recommended_methods - performed_methods
            
            if missing_methods:
                method_names = [m.value for m in missing_methods]
                recommendations.append(f"Consider {', '.join(method_names)} for {etype.value} evidence")
                
        return recommendations
    
    def _identify_limitations(self, results: List[AnalysisResult]) -> List[str]:
        """Identify limitations in the analysis"""
        
        limitations = []
        
        # Sample size limitations
        small_samples = [r for r in results if 'small sample' in r.conclusions]
        if small_samples:
            limitations.append("Limited sample quantity may affect analysis reliability")
            
        # Method limitations
        method_counts = {}
        for result in results:
            method_counts[result.method] = method_counts.get(result.method, 0) + 1
            
        if len(method_counts) < 3:
            limitations.append("Limited analytical methods may reduce discriminating power")
            
        # Quality limitations
        avg_quality = sum(r.quality_score for r in results) / len(results) if results else 0
        if avg_quality < 0.7:
            limitations.append("Below-average analysis quality may affect reliability of conclusions")
            
        return limitations
    
    def _perform_quality_assurance(self, results: List[AnalysisResult], 
                                 comparisons: List[ComparisonAnalysis]) -> Dict[str, Any]:
        """Perform quality assurance checks"""
        
        qa = {
            "total_analyses": len(results),
            "total_comparisons": len(comparisons),
            "quality_metrics": {
                "average_analysis_quality": sum(r.quality_score for r in results) / len(results) if results else 0,
                "high_quality_analyses": len([r for r in results if r.quality_score >= 0.8]),
                "low_quality_analyses": len([r for r in results if r.quality_score < 0.6])
            },
            "comparison_metrics": {
                "high_confidence_comparisons": len([c for c in comparisons if c.confidence_level >= 0.8]),
                "low_confidence_comparisons": len([c for c in comparisons if c.confidence_level < 0.5])
            },
            "validation_status": "PASSED" if all(r.quality_score >= 0.5 for r in results) else "ATTENTION_REQUIRED"
        }
        
        return qa


def main():
    """Demonstration of integrated trace evidence system"""
    
    print("=== FBI Integrated Trace Evidence System ===\n")
    
    # Initialize system
    trace_system = TraceEvidenceExaminationSystem()
    
    # Example case evidence
    case_evidence = [
        TraceEvidenceItem(
            evidence_id="CASE001_FIBER_01",
            evidence_type=EvidenceType.FIBER,
            collection_date=datetime.now(),
            collection_location="Suspect clothing",
            collector="CSI Team",
            physical_description="Blue cotton fibers",
            quantity="Multiple fibers"
        ),
        TraceEvidenceItem(
            evidence_id="CASE001_PAINT_01", 
            evidence_type=EvidenceType.PAINT,
            collection_date=datetime.now(),
            collection_location="Vehicle damage",
            collector="CSI Team",
            physical_description="White paint chip",
            quantity="1 chip, 2x3mm"
        ),
        TraceEvidenceItem(
            evidence_id="CASE001_GLASS_01",
            evidence_type=EvidenceType.GLASS,
            collection_date=datetime.now(),
            collection_location="Crime scene",
            collector="CSI Team", 
            physical_description="Clear glass fragments",
            quantity="5 fragments"
        )
    ]
    
    # Register case evidence
    registered_ids = trace_system.register_case_evidence("CASE_001", case_evidence)
    print(f"Registered {len(registered_ids)} evidence items for case CASE_001")
    
    # Perform comprehensive analysis
    for evidence_id in registered_ids:
        print(f"\nAnalyzing {evidence_id}...")
        results = trace_system.perform_comprehensive_analysis(evidence_id)
        print(f"Completed {len(results)} analyses")
        
    # Generate case report
    report = trace_system.generate_case_report("CASE_001", "Senior Examiner")
    print(f"\nGenerated case report: {report.report_id}")
    print(f"Total conclusions: {len(report.conclusions)}")
    print(f"Quality status: {report.quality_assurance['validation_status']}")


if __name__ == "__main__":
    main()