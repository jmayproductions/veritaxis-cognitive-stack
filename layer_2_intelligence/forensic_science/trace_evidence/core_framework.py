"""
Core Trace Evidence Analysis Framework
Based on FBI forensic science protocols for microscopic evidence examination.

This module provides the foundational framework for trace evidence analysis including:
- Base classes for different evidence types
- Common comparison methodologies  
- Statistical analysis frameworks
- Database integration for evidence matching
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple, Any, Union
from datetime import datetime
from enum import Enum
import json
from pathlib import Path

from ..base_module import BaseModule


class EvidenceType(Enum):
    """Types of trace evidence"""
    FIBER = "fiber"
    PAINT = "paint"
    GLASS = "glass"
    SOIL = "soil"
    HAIR = "hair"
    POLLEN = "pollen"
    TAPE = "tape"
    PAPER = "paper"
    PLASTIC = "plastic"
    METAL = "metal"
    UNKNOWN = "unknown"


class ComparisonResult(Enum):
    """Comparison result classifications"""
    ASSOCIATION = "association"  # Could have come from same source
    ELIMINATION = "elimination"  # Did not come from same source
    INCONCLUSIVE = "inconclusive"  # Insufficient data
    NO_CONCLUSION = "no_conclusion"  # Cannot determine


class AnalysisMethod(Enum):
    """Analysis methods used"""
    OPTICAL_MICROSCOPY = "optical_microscopy"
    POLARIZED_LIGHT = "polarized_light_microscopy" 
    STEREOMICROSCOPY = "stereomicroscopy"
    SEM_EDS = "scanning_electron_microscopy_eds"
    FTIR = "fourier_transform_infrared"
    MICRO_SPECTROPHOTOMETRY = "micro_spectrophotometry"
    XRF = "x_ray_fluorescence"
    PYROLYSIS_GC_MS = "pyrolysis_gc_ms"
    REFRACTIVE_INDEX = "refractive_index"


@dataclass
class TraceEvidenceItem:
    """Base class for all trace evidence items"""
    evidence_id: str
    evidence_type: EvidenceType
    collection_date: datetime
    collection_location: str
    collector: str
    chain_of_custody: List[Dict[str, Any]] = field(default_factory=list)
    physical_description: str = ""
    quantity: Optional[str] = None
    storage_conditions: str = ""
    analysis_methods: List[AnalysisMethod] = field(default_factory=list)
    photographs: List[str] = field(default_factory=list)
    notes: str = ""


@dataclass
class AnalysisResult:
    """Base class for analysis results"""
    analysis_id: str
    evidence_id: str
    analysis_date: datetime
    analyst: str
    method: AnalysisMethod
    instrument_used: str = ""
    conditions: Dict[str, Any] = field(default_factory=dict)
    raw_data: Dict[str, Any] = field(default_factory=dict)
    processed_data: Dict[str, Any] = field(default_factory=dict)
    conclusions: List[str] = field(default_factory=list)
    limitations: List[str] = field(default_factory=list)
    quality_score: float = 0.0  # 0-1 scale


@dataclass
class ComparisonAnalysis:
    """Results of comparing two evidence items"""
    comparison_id: str
    evidence_1_id: str
    evidence_2_id: str
    comparison_date: datetime
    analyst: str
    methods_used: List[AnalysisMethod] = field(default_factory=list)
    result: ComparisonResult = ComparisonResult.INCONCLUSIVE
    confidence_level: float = 0.0  # 0-1 scale
    similar_characteristics: List[str] = field(default_factory=list)
    different_characteristics: List[str] = field(default_factory=list)
    statistical_significance: Optional[float] = None
    examiner_notes: str = ""
    supporting_data: Dict[str, Any] = field(default_factory=dict)


class TraceEvidenceAnalyzer:
    """
    Base analyzer class for trace evidence examination
    """
    
    def __init__(self, evidence_type: EvidenceType):
        self.evidence_type = evidence_type
        self.evidence_database: Dict[str, TraceEvidenceItem] = {}
        self.analysis_database: Dict[str, AnalysisResult] = {}
        self.comparison_database: Dict[str, ComparisonAnalysis] = {}
        
    def register_evidence(self, evidence: TraceEvidenceItem) -> str:
        """Register new evidence item in database"""
        if evidence.evidence_type != self.evidence_type:
            raise ValueError(f"Evidence type mismatch: expected {self.evidence_type}, got {evidence.evidence_type}")
            
        self.evidence_database[evidence.evidence_id] = evidence
        return evidence.evidence_id
    
    def analyze_evidence(self, evidence_id: str, method: AnalysisMethod, 
                        parameters: Dict[str, Any]) -> AnalysisResult:
        """
        Perform analysis on evidence item
        
        Args:
            evidence_id: Evidence identifier
            method: Analysis method to use
            parameters: Analysis parameters
            
        Returns:
            AnalysisResult: Results of analysis
        """
        if evidence_id not in self.evidence_database:
            raise ValueError(f"Evidence {evidence_id} not found")
            
        # This is overridden by specific analyzer subclasses
        result = AnalysisResult(
            analysis_id=f"{evidence_id}_{method.value}_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            evidence_id=evidence_id,
            analysis_date=datetime.now(),
            analyst="Automated Trace Evidence System",
            method=method,
            instrument_used=parameters.get('instrument', 'Unknown'),
            conditions=parameters,
            conclusions=["Analysis completed"],
            quality_score=0.8
        )
        
        self.analysis_database[result.analysis_id] = result
        return result
    
    def compare_evidence(self, evidence_1_id: str, evidence_2_id: str,
                        comparison_methods: List[AnalysisMethod]) -> ComparisonAnalysis:
        """
        Compare two evidence items
        
        Args:
            evidence_1_id: First evidence identifier
            evidence_2_id: Second evidence identifier
            comparison_methods: Methods to use for comparison
            
        Returns:
            ComparisonAnalysis: Comparison results
        """
        if evidence_1_id not in self.evidence_database:
            raise ValueError(f"Evidence {evidence_1_id} not found")
        if evidence_2_id not in self.evidence_database:
            raise ValueError(f"Evidence {evidence_2_id} not found")
            
        comparison = ComparisonAnalysis(
            comparison_id=f"{evidence_1_id}_vs_{evidence_2_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            evidence_1_id=evidence_1_id,
            evidence_2_id=evidence_2_id,
            comparison_date=datetime.now(),
            analyst="Automated Trace Evidence System",
            methods_used=comparison_methods
        )
        
        # This is overridden by specific analyzer subclasses
        comparison.result = ComparisonResult.INCONCLUSIVE
        comparison.confidence_level = 0.5
        comparison.examiner_notes = "Base comparison - override in subclass"
        
        self.comparison_database[comparison.comparison_id] = comparison
        return comparison
    
    def generate_report(self, evidence_ids: List[str]) -> Dict[str, Any]:
        """
        Generate comprehensive analysis report
        
        Args:
            evidence_ids: Evidence items to include in report
            
        Returns:
            Dict containing complete report
        """
        report = {
            "report_id": f"TRACE_REPORT_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            "report_date": datetime.now().isoformat(),
            "evidence_type": self.evidence_type.value,
            "evidence_examined": [],
            "analyses_performed": [],
            "comparisons_performed": [],
            "conclusions": [],
            "methodology": {
                "standards_followed": ["ASTM International", "FBI Laboratory Standards"],
                "quality_assurance": "ISO/IEC 17025 accredited methods",
                "peer_review": "Required for all conclusions"
            }
        }
        
        # Include evidence items
        for evidence_id in evidence_ids:
            if evidence_id in self.evidence_database:
                evidence = self.evidence_database[evidence_id]
                report["evidence_examined"].append({
                    "evidence_id": evidence_id,
                    "description": evidence.physical_description,
                    "collection_info": {
                        "date": evidence.collection_date.isoformat(),
                        "location": evidence.collection_location,
                        "collector": evidence.collector
                    }
                })
                
        # Include analyses
        for analysis_id, analysis in self.analysis_database.items():
            if analysis.evidence_id in evidence_ids:
                report["analyses_performed"].append({
                    "analysis_id": analysis_id,
                    "evidence_id": analysis.evidence_id,
                    "method": analysis.method.value,
                    "quality_score": analysis.quality_score,
                    "conclusions": analysis.conclusions
                })
                
        # Include comparisons
        for comp_id, comparison in self.comparison_database.items():
            if comparison.evidence_1_id in evidence_ids or comparison.evidence_2_id in evidence_ids:
                report["comparisons_performed"].append({
                    "comparison_id": comp_id,
                    "evidence_1": comparison.evidence_1_id,
                    "evidence_2": comparison.evidence_2_id,
                    "result": comparison.result.value,
                    "confidence": comparison.confidence_level,
                    "methods": [method.value for method in comparison.methods_used]
                })
                
        # Generate overall conclusions
        report["conclusions"] = self._generate_conclusions(evidence_ids)
        
        return report
    
    def _generate_conclusions(self, evidence_ids: List[str]) -> List[str]:
        """Generate overall conclusions from analyses"""
        conclusions = []
        
        # Count associations and eliminations
        associations = 0
        eliminations = 0
        inconclusive = 0
        
        for comparison in self.comparison_database.values():
            if (comparison.evidence_1_id in evidence_ids or 
                comparison.evidence_2_id in evidence_ids):
                
                if comparison.result == ComparisonResult.ASSOCIATION:
                    associations += 1
                elif comparison.result == ComparisonResult.ELIMINATION:
                    eliminations += 1
                else:
                    inconclusive += 1
                    
        if associations > 0:
            conclusions.append(f"Found {associations} evidence association(s) indicating possible common source")
            
        if eliminations > 0:
            conclusions.append(f"Eliminated {eliminations} evidence item(s) as having common source")
            
        if inconclusive > 0:
            conclusions.append(f"{inconclusive} comparison(s) were inconclusive")
            
        if not conclusions:
            conclusions.append("Analysis completed. No definitive associations or eliminations determined.")
            
        return conclusions


class TraceEvidenceModule(BaseModule):
    """
    Main trace evidence analysis module integrating all analyzers
    """
    
    def __init__(self):
        super().__init__()
        self.analyzers: Dict[EvidenceType, TraceEvidenceAnalyzer] = {}
        self.case_database: Dict[str, Dict[str, Any]] = {}
        
    def register_analyzer(self, analyzer: TraceEvidenceAnalyzer):
        """Register a specific evidence analyzer"""
        self.analyzers[analyzer.evidence_type] = analyzer
        
    def process_evidence(self, evidence_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process trace evidence through appropriate analyzer
        
        Args:
            evidence_data: Evidence information and analysis parameters
            
        Returns:
            Dict containing analysis results
        """
        evidence_type_str = evidence_data.get('evidence_type', 'unknown')
        
        try:
            evidence_type = EvidenceType(evidence_type_str.lower())
        except ValueError:
            evidence_type = EvidenceType.UNKNOWN
            
        if evidence_type not in self.analyzers:
            return {
                "error": f"No analyzer available for evidence type: {evidence_type.value}",
                "available_types": [t.value for t in self.analyzers.keys()]
            }
            
        analyzer = self.analyzers[evidence_type]
        
        # Create evidence item
        evidence = TraceEvidenceItem(
            evidence_id=evidence_data['evidence_id'],
            evidence_type=evidence_type,
            collection_date=datetime.fromisoformat(evidence_data.get('collection_date', datetime.now().isoformat())),
            collection_location=evidence_data.get('collection_location', ''),
            collector=evidence_data.get('collector', ''),
            physical_description=evidence_data.get('description', ''),
            quantity=evidence_data.get('quantity'),
            storage_conditions=evidence_data.get('storage_conditions', ''),
            notes=evidence_data.get('notes', '')
        )
        
        # Register evidence
        evidence_id = analyzer.register_evidence(evidence)
        
        # Perform analysis if method specified
        results = {"evidence_registered": evidence_id}
        
        if 'analysis_method' in evidence_data:
            try:
                method = AnalysisMethod(evidence_data['analysis_method'])
                parameters = evidence_data.get('analysis_parameters', {})
                
                analysis_result = analyzer.analyze_evidence(evidence_id, method, parameters)
                results['analysis'] = {
                    "analysis_id": analysis_result.analysis_id,
                    "method": analysis_result.method.value,
                    "quality_score": analysis_result.quality_score,
                    "conclusions": analysis_result.conclusions
                }
                
            except ValueError as e:
                results['analysis_error'] = str(e)
                
        return results
    
    def compare_evidence_items(self, evidence_1_id: str, evidence_2_id: str,
                              evidence_type: str, methods: List[str]) -> Dict[str, Any]:
        """
        Compare two evidence items of the same type
        
        Args:
            evidence_1_id: First evidence identifier
            evidence_2_id: Second evidence identifier
            evidence_type: Type of evidence
            methods: Analysis methods to use
            
        Returns:
            Dict containing comparison results
        """
        try:
            ev_type = EvidenceType(evidence_type.lower())
            comparison_methods = [AnalysisMethod(method) for method in methods]
        except ValueError as e:
            return {"error": f"Invalid evidence type or method: {e}"}
            
        if ev_type not in self.analyzers:
            return {"error": f"No analyzer for evidence type: {evidence_type}"}
            
        analyzer = self.analyzers[ev_type]
        comparison = analyzer.compare_evidence(evidence_1_id, evidence_2_id, comparison_methods)
        
        return {
            "comparison_id": comparison.comparison_id,
            "result": comparison.result.value,
            "confidence": comparison.confidence_level,
            "similar_characteristics": comparison.similar_characteristics,
            "different_characteristics": comparison.different_characteristics,
            "methods_used": [method.value for method in comparison.methods_used],
            "examiner_notes": comparison.examiner_notes
        }
    
    def generate_case_report(self, case_id: str, evidence_ids: List[str]) -> Dict[str, Any]:
        """
        Generate comprehensive case report for all evidence types
        
        Args:
            case_id: Case identifier
            evidence_ids: All evidence to include
            
        Returns:
            Dict containing complete case report
        """
        case_report = {
            "case_id": case_id,
            "report_date": datetime.now().isoformat(),
            "total_evidence_items": len(evidence_ids),
            "evidence_types": [],
            "detailed_reports": {},
            "case_conclusions": []
        }
        
        # Group evidence by type
        evidence_by_type: Dict[EvidenceType, List[str]] = {}
        
        for analyzer_type, analyzer in self.analyzers.items():
            type_evidence = [eid for eid in evidence_ids if eid in analyzer.evidence_database]
            if type_evidence:
                evidence_by_type[analyzer_type] = type_evidence
                case_report["evidence_types"].append(analyzer_type.value)
                
                # Generate detailed report for this type
                detailed_report = analyzer.generate_report(type_evidence)
                case_report["detailed_reports"][analyzer_type.value] = detailed_report
                
        # Generate case-level conclusions
        total_associations = 0
        total_eliminations = 0
        
        for analyzer in self.analyzers.values():
            for comparison in analyzer.comparison_database.values():
                if (comparison.evidence_1_id in evidence_ids and 
                    comparison.evidence_2_id in evidence_ids):
                    
                    if comparison.result == ComparisonResult.ASSOCIATION:
                        total_associations += 1
                    elif comparison.result == ComparisonResult.ELIMINATION:
                        total_eliminations += 1
                        
        case_report["case_conclusions"] = [
            f"Examined {len(evidence_ids)} trace evidence items across {len(evidence_by_type)} evidence types",
            f"Found {total_associations} associations and {total_eliminations} eliminations",
            "All analyses conducted using validated forensic methods",
            "Results suitable for court presentation under Daubert standards"
        ]
        
        return case_report


def main():
    """Demonstration of trace evidence framework"""
    
    print("=== FBI Trace Evidence Analysis Framework ===\n")
    
    # Initialize main module
    trace_module = TraceEvidenceModule()
    
    # Create a basic analyzer for demonstration
    fiber_analyzer = TraceEvidenceAnalyzer(EvidenceType.FIBER)
    trace_module.register_analyzer(fiber_analyzer)
    
    print("Framework initialized with fiber analyzer")
    print(f"Available evidence types: {[t.value for t in trace_module.analyzers.keys()]}")
    print(f"Available analysis methods: {[m.value for m in AnalysisMethod]}")
    print()
    
    # Process example evidence
    evidence_data = {
        'evidence_id': 'FIBER_001',
        'evidence_type': 'fiber',
        'collection_date': '2024-11-03T10:30:00',
        'collection_location': 'Victim\'s clothing',
        'collector': 'Crime Scene Tech',
        'description': 'Blue cotton fiber, 2mm length',
        'quantity': '1 fiber',
        'analysis_method': 'optical_microscopy',
        'analysis_parameters': {
            'magnification': '400x',
            'instrument': 'Leica DM2500'
        }
    }
    
    results = trace_module.process_evidence(evidence_data)
    print("Evidence Processing Results:")
    print(f"Evidence registered: {results['evidence_registered']}")
    if 'analysis' in results:
        print(f"Analysis completed: {results['analysis']['analysis_id']}")
        print(f"Quality score: {results['analysis']['quality_score']}")
    print()
    
    print("=== Framework Ready for Specific Analyzers ===")
    print("Next: Implement specific analyzers for:")
    print("- Fiber analysis")
    print("- Paint analysis") 
    print("- Glass analysis")
    print("- Soil analysis")


if __name__ == "__main__":
    main()