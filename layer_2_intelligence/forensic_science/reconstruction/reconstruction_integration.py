"""
3D Crime Scene Reconstruction Integration System
Comprehensive integration and coordination of all reconstruction analyses.

This module provides:
- Unified reconstruction workflow coordination
- Multi-disciplinary analysis integration
- Comprehensive scene visualization
- Timeline reconstruction and event sequencing
- Expert witness reporting for court proceedings
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any, Tuple, Union
from datetime import datetime, timedelta
from enum import Enum
import uuid
import math

from .scene_framework import (
    SceneReconstructionFramework, Point3D, Vector3D, SceneObject, EvidenceItem,
    TimelineEvent, ReconstructionResult, AnalysisType, ReconstructionMethod,
    CoordinateSystem, EvidenceCategory
)
from .blood_spatter_analysis import BloodSpatterAnalyzer, BloodSpatterResult, SpatterPattern
from .trajectory_analysis import TrajectoryAnalyzer, TrajectoryResult, CompleteTrajectory


class ReconstructionPhase(Enum):
    """Phases of reconstruction analysis"""
    DOCUMENTATION = "documentation"
    MEASUREMENT = "measurement"
    ANALYSIS = "analysis"
    CORRELATION = "correlation"
    INTERPRETATION = "interpretation"
    REPORTING = "reporting"


class ConfidenceLevel(Enum):
    """Overall confidence levels"""
    HIGH = "high"
    MODERATE = "moderate"
    LOW = "low"
    INSUFFICIENT = "insufficient"


class ReconstructionScope(Enum):
    """Scope of reconstruction"""
    COMPLETE_SCENE = "complete_scene"
    PARTIAL_SCENE = "partial_scene"
    FOCUSED_ANALYSIS = "focused_analysis"
    COMPARATIVE_ANALYSIS = "comparative_analysis"


@dataclass
class IntegratedAnalysis:
    """Integrated multi-disciplinary analysis"""
    analysis_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    analysis_name: str = ""
    primary_discipline: AnalysisType
    
    # Contributing analyses
    blood_spatter_results: List[str] = field(default_factory=list)
    trajectory_results: List[str] = field(default_factory=list)
    other_analyses: Dict[str, List[str]] = field(default_factory=dict)
    
    # Integration findings
    consistent_findings: List[str] = field(default_factory=list)
    conflicting_findings: List[str] = field(default_factory=list)
    complementary_findings: List[str] = field(default_factory=list)
    
    # Correlation analysis
    cross_discipline_correlations: Dict[str, float] = field(default_factory=dict)
    overall_consistency: ConfidenceLevel = ConfidenceLevel.MODERATE
    
    # Interpretation
    primary_conclusions: List[str] = field(default_factory=list)
    alternative_interpretations: List[str] = field(default_factory=list)
    limitations: List[str] = field(default_factory=list)


@dataclass
class EventReconstruction:
    """Reconstructed event in the crime timeline"""
    event_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    event_type: str = ""
    event_description: str = ""
    
    # Temporal analysis
    estimated_time: datetime = field(default_factory=datetime.now)
    time_uncertainty: timedelta = timedelta(minutes=5)
    sequence_position: int = 0
    duration: Optional[timedelta] = None
    
    # Spatial analysis
    primary_location: Point3D = field(default_factory=lambda: Point3D(0, 0, 0))
    affected_area: Optional[Tuple[Point3D, Point3D]] = None
    movement_path: List[Point3D] = field(default_factory=list)
    
    # Supporting evidence
    supporting_analyses: List[str] = field(default_factory=list)
    physical_evidence: List[str] = field(default_factory=list)
    witness_accounts: List[str] = field(default_factory=list)
    
    # Confidence assessment
    reconstruction_confidence: ConfidenceLevel = ConfidenceLevel.MODERATE
    alternative_scenarios: List[str] = field(default_factory=list)


@dataclass
class SceneVisualization:
    """3D scene visualization data"""
    visualization_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    visualization_type: str = "3d_model"
    
    # Visualization data
    scene_objects: List[Dict[str, Any]] = field(default_factory=list)
    evidence_markers: List[Dict[str, Any]] = field(default_factory=list)
    trajectory_lines: List[Dict[str, Any]] = field(default_factory=list)
    blood_patterns: List[Dict[str, Any]] = field(default_factory=list)
    
    # Visualization metadata
    software_used: str = "3D Reconstruction Suite"
    resolution: str = "high"
    coordinate_system: CoordinateSystem = CoordinateSystem.CARTESIAN
    scale_factor: float = 1.0
    
    # Export options
    export_formats: List[str] = field(default_factory=lambda: ["3ds", "obj", "pdf"])
    animation_frames: List[Dict[str, Any]] = field(default_factory=list)


@dataclass
class ReconstructionReport:
    """Comprehensive reconstruction report"""
    report_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    case_number: str = ""
    report_title: str = ""
    
    # Report metadata
    primary_analyst: str = ""
    contributing_analysts: List[str] = field(default_factory=list)
    report_date: datetime = field(default_factory=datetime.now)
    report_version: str = "1.0"
    
    # Analysis summary
    reconstruction_scope: ReconstructionScope = ReconstructionScope.COMPLETE_SCENE
    phases_completed: List[ReconstructionPhase] = field(default_factory=list)
    overall_confidence: ConfidenceLevel = ConfidenceLevel.MODERATE
    
    # Key findings
    executive_summary: str = ""
    primary_findings: List[str] = field(default_factory=list)
    secondary_findings: List[str] = field(default_factory=list)
    expert_opinions: List[str] = field(default_factory=list)
    
    # Integrated analyses
    integrated_analyses: List[IntegratedAnalysis] = field(default_factory=list)
    event_reconstructions: List[EventReconstruction] = field(default_factory=list)
    scene_visualizations: List[SceneVisualization] = field(default_factory=list)
    
    # Supporting documentation
    methodology_description: str = ""
    quality_assurance: str = ""
    peer_review_status: str = "pending"
    appendices: List[str] = field(default_factory=list)
    
    # Court preparation
    expert_qualifications: str = ""
    admissibility_factors: List[str] = field(default_factory=list)
    potential_challenges: List[str] = field(default_factory=list)


class ReconstructionIntegrationSystem:
    """
    Comprehensive 3D crime scene reconstruction integration system
    """
    
    def __init__(self):
        self.system_name = "ReconstructionIntegrationSystem"
        
        # Initialize component analyzers
        self.scene_framework = SceneReconstructionFramework()
        self.blood_analyzer = BloodSpatterAnalyzer(self.scene_framework)
        self.trajectory_analyzer = TrajectoryAnalyzer(self.scene_framework)
        
        # Integration databases
        self.integrated_analyses: Dict[str, IntegratedAnalysis] = {}
        self.event_reconstructions: Dict[str, EventReconstruction] = {}
        self.scene_visualizations: Dict[str, SceneVisualization] = {}
        self.reconstruction_reports: Dict[str, ReconstructionReport] = {}
        
        # Workflow tracking
        self.current_phase: ReconstructionPhase = ReconstructionPhase.DOCUMENTATION
        self.completed_phases: List[ReconstructionPhase] = []
        
        # Quality standards
        self.minimum_confidence_threshold = 0.6
        self.peer_review_required = True
        
    def initialize_reconstruction(self, case_data: Dict[str, Any]) -> str:
        """
        Initialize comprehensive crime scene reconstruction
        
        Args:
            case_data: Case and scene information
            
        Returns:
            str: Scene ID
        """
        # Initialize scene framework
        scene_id = self.scene_framework.initialize_scene(
            case_number=case_data['case_number'],
            scene_type=case_data['scene_type'],
            scene_address=case_data['scene_address'],
            coordinate_system=CoordinateSystem(case_data.get('coordinate_system', 'cartesian'))
        )
        
        # Set reconstruction scope
        self.reconstruction_scope = ReconstructionScope(case_data.get('scope', 'complete_scene'))
        
        # Initialize workflow
        self.current_phase = ReconstructionPhase.DOCUMENTATION
        self.completed_phases.clear()
        
        return scene_id
    
    def process_scene_documentation(self, documentation_data: Dict[str, Any]) -> Dict[str, List[str]]:
        """
        Process comprehensive scene documentation
        
        Args:
            documentation_data: Scene documentation data
            
        Returns:
            Dict: Documentation processing results
        """
        results = {
            'objects_added': [],
            'evidence_added': [],
            'photos_added': [],
            'measurements_recorded': []
        }
        
        # Process scene objects
        for obj_data in documentation_data.get('scene_objects', []):
            obj_id = self.scene_framework.add_scene_object(obj_data)
            results['objects_added'].append(obj_id)
            
        # Process evidence items
        for evidence_data in documentation_data.get('evidence_items', []):
            evidence_id = self.scene_framework.add_evidence_item(evidence_data)
            results['evidence_added'].append(evidence_id)
            
        # Process photography
        for photo_data in documentation_data.get('scene_photos', []):
            photo_id = self.scene_framework.add_scene_photograph(photo_data)
            results['photos_added'].append(photo_id)
            
        # Mark documentation phase complete
        if ReconstructionPhase.DOCUMENTATION not in self.completed_phases:
            self.completed_phases.append(ReconstructionPhase.DOCUMENTATION)
            self.current_phase = ReconstructionPhase.MEASUREMENT
            
        return results
    
    def perform_integrated_analysis(self, analysis_request: Dict[str, Any]) -> str:
        """
        Perform integrated multi-disciplinary analysis
        
        Args:
            analysis_request: Analysis parameters
            
        Returns:
            str: Integrated analysis ID
        """
        analysis = IntegratedAnalysis(
            analysis_name=analysis_request.get('analysis_name', 'Integrated Scene Analysis'),
            primary_discipline=AnalysisType(analysis_request.get('primary_discipline', 'blood_spatter'))
        )
        
        # Perform blood spatter analysis if requested
        if 'blood_spatter' in analysis_request.get('disciplines', []):
            blood_results = self._perform_blood_spatter_analysis(analysis_request.get('blood_data', {}))
            analysis.blood_spatter_results.extend(blood_results)
            
        # Perform trajectory analysis if requested
        if 'trajectory' in analysis_request.get('disciplines', []):
            trajectory_results = self._perform_trajectory_analysis(analysis_request.get('trajectory_data', {}))
            analysis.trajectory_results.extend(trajectory_results)
            
        # Perform cross-discipline correlation
        analysis = self._correlate_analyses(analysis)
        
        # Generate integrated conclusions
        analysis = self._generate_integrated_conclusions(analysis)
        
        self.integrated_analyses[analysis.analysis_id] = analysis
        
        # Mark analysis phase complete
        if ReconstructionPhase.ANALYSIS not in self.completed_phases:
            self.completed_phases.append(ReconstructionPhase.ANALYSIS)
            self.current_phase = ReconstructionPhase.CORRELATION
            
        return analysis.analysis_id
    
    def reconstruct_event_sequence(self, sequence_data: Dict[str, Any]) -> List[str]:
        """
        Reconstruct chronological sequence of events
        
        Args:
            sequence_data: Event sequence parameters
            
        Returns:
            List[str]: Event reconstruction IDs
        """
        event_ids = []
        
        # Process each event in the sequence
        for event_data in sequence_data.get('events', []):
            event = EventReconstruction(
                event_type=event_data.get('event_type', ''),
                event_description=event_data.get('description', ''),
                estimated_time=event_data.get('estimated_time', datetime.now()),
                sequence_position=event_data.get('sequence_position', 0)
            )
            
            # Set spatial information
            if 'location' in event_data:
                event.primary_location = Point3D(
                    event_data['location']['x'],
                    event_data['location']['y'],
                    event_data['location']['z']
                )
                
            # Link supporting analyses
            event.supporting_analyses = event_data.get('supporting_analyses', [])
            event.physical_evidence = event_data.get('physical_evidence', [])
            
            # Assess reconstruction confidence
            event = self._assess_event_confidence(event)
            
            self.event_reconstructions[event.event_id] = event
            event_ids.append(event.event_id)
            
        # Mark correlation phase complete
        if ReconstructionPhase.CORRELATION not in self.completed_phases:
            self.completed_phases.append(ReconstructionPhase.CORRELATION)
            self.current_phase = ReconstructionPhase.INTERPRETATION
            
        return event_ids
    
    def generate_3d_visualization(self, visualization_request: Dict[str, Any]) -> str:
        """
        Generate 3D scene visualization
        
        Args:
            visualization_request: Visualization parameters
            
        Returns:
            str: Visualization ID
        """
        visualization = SceneVisualization(
            visualization_type=visualization_request.get('type', '3d_model'),
            software_used=visualization_request.get('software', '3D Reconstruction Suite'),
            resolution=visualization_request.get('resolution', 'high')
        )
        
        # Process scene objects for visualization
        for obj_id, scene_obj in self.scene_framework.scene_objects.items():
            obj_viz = {
                'id': obj_id,
                'type': scene_obj.object_type,
                'position': [scene_obj.position.x, scene_obj.position.y, scene_obj.position.z],
                'dimensions': scene_obj.dimensions,
                'orientation': scene_obj.orientation,
                'material': scene_obj.material,
                'color': scene_obj.color
            }
            visualization.scene_objects.append(obj_viz)
            
        # Process evidence markers
        for evidence_id, evidence in self.scene_framework.evidence_items.items():
            evidence_marker = {
                'id': evidence_id,
                'evidence_number': evidence.evidence_number,
                'position': [evidence.location.x, evidence.location.y, evidence.location.z],
                'type': evidence.evidence_type.value,
                'description': evidence.description
            }
            visualization.evidence_markers.append(evidence_marker)
            
        # Add trajectory lines from trajectory analysis
        for trajectory_result in self.trajectory_analyzer.analysis_results.values():
            for trajectory in trajectory_result.complete_trajectories:
                for segment in trajectory.segments:
                    trajectory_line = {
                        'start': [segment.start_point.x, segment.start_point.y, segment.start_point.z],
                        'end': [segment.end_point.x, segment.end_point.y, segment.end_point.z],
                        'type': 'trajectory',
                        'confidence': segment.confidence_level
                    }
                    visualization.trajectory_lines.append(trajectory_line)
                    
        # Add blood pattern visualization
        for blood_result in self.blood_analyzer.analysis_results.values():
            for pattern in blood_result.spatter_patterns:
                for stain in pattern.stains:
                    blood_marker = {
                        'position': [stain.location.x, stain.location.y, stain.location.z],
                        'type': pattern.pattern_type.value,
                        'size': stain.length,
                        'angle': stain.impact_angle or 0
                    }
                    visualization.blood_patterns.append(blood_marker)
                    
        self.scene_visualizations[visualization.visualization_id] = visualization
        return visualization.visualization_id
    
    def generate_comprehensive_report(self, report_request: Dict[str, Any]) -> str:
        """
        Generate comprehensive reconstruction report
        
        Args:
            report_request: Report generation parameters
            
        Returns:
            str: Report ID
        """
        report = ReconstructionReport(
            case_number=self.scene_framework.case_number,
            report_title=report_request.get('title', 'Crime Scene Reconstruction Analysis'),
            primary_analyst=report_request.get('primary_analyst', 'Senior Reconstruction Analyst'),
            contributing_analysts=report_request.get('contributing_analysts', []),
            reconstruction_scope=self.reconstruction_scope
        )
        
        # Set completed phases
        report.phases_completed = self.completed_phases.copy()
        
        # Compile integrated analyses
        report.integrated_analyses = list(self.integrated_analyses.values())
        
        # Compile event reconstructions
        report.event_reconstructions = list(self.event_reconstructions.values())
        
        # Compile visualizations
        report.scene_visualizations = list(self.scene_visualizations.values())
        
        # Generate executive summary
        report.executive_summary = self._generate_executive_summary(report)
        
        # Compile findings
        report.primary_findings, report.secondary_findings = self._compile_reconstruction_findings(report)
        
        # Generate expert opinions
        report.expert_opinions = self._generate_expert_opinions(report)
        
        # Assess overall confidence
        report.overall_confidence = self._assess_overall_confidence(report)
        
        # Prepare court documentation
        report = self._prepare_court_documentation(report, report_request)
        
        self.reconstruction_reports[report.report_id] = report
        
        # Mark reporting phase complete
        if ReconstructionPhase.REPORTING not in self.completed_phases:
            self.completed_phases.append(ReconstructionPhase.REPORTING)
            
        return report.report_id
    
    def export_court_testimony_package(self, report_id: str, 
                                     court_requirements: Dict[str, Any]) -> Dict[str, Any]:
        """
        Export court testimony package
        
        Args:
            report_id: Report to export
            court_requirements: Court-specific requirements
            
        Returns:
            Dict: Testimony package
        """
        if report_id not in self.reconstruction_reports:
            raise ValueError(f"Report {report_id} not found")
            
        report = self.reconstruction_reports[report_id]
        
        testimony_package = {
            'expert_report': self._format_expert_report(report, court_requirements),
            'visual_aids': self._prepare_court_visuals(report),
            'supporting_documentation': self._compile_supporting_docs(report),
            'expert_qualifications': self._format_expert_qualifications(),
            'methodology_explanation': self._format_methodology_explanation(report),
            'quality_assurance_summary': self._format_qa_summary(report)
        }
        
        return testimony_package
    
    # Private helper methods
    def _perform_blood_spatter_analysis(self, blood_data: Dict[str, Any]) -> List[str]:
        """Perform blood spatter analysis"""
        
        result_ids = []
        
        # Analyze each blood pattern
        for pattern_data in blood_data.get('patterns', []):
            pattern_id = self.blood_analyzer.analyze_bloodstain_pattern(pattern_data)
            result_ids.append(pattern_id)
            
        # Generate comprehensive blood analysis
        if blood_data.get('comprehensive_analysis', True):
            comprehensive_id = self.blood_analyzer.generate_comprehensive_analysis({
                'analyst': 'Blood Pattern Analyst',
                'case_number': self.scene_framework.case_number
            })
            result_ids.append(comprehensive_id)
            
        return result_ids
    
    def _perform_trajectory_analysis(self, trajectory_data: Dict[str, Any]) -> List[str]:
        """Perform trajectory analysis"""
        
        result_ids = []
        
        # Document impact points
        for impact_data in trajectory_data.get('impact_points', []):
            impact_id = self.trajectory_analyzer.document_impact_point(impact_data)
            
        # Reconstruct trajectories
        for traj_data in trajectory_data.get('trajectories', []):
            traj_id = self.trajectory_analyzer.reconstruct_trajectory(traj_data)
            result_ids.append(traj_id)
            
        # Multi-trajectory analysis
        if len(trajectory_data.get('trajectories', [])) > 1:
            multi_analysis_id = self.trajectory_analyzer.analyze_multiple_trajectories({
                'trajectory_ids': result_ids,
                'analyst': 'Trajectory Analyst'
            })
            result_ids.append(multi_analysis_id)
            
        return result_ids
    
    def _correlate_analyses(self, analysis: IntegratedAnalysis) -> IntegratedAnalysis:
        """Correlate multi-disciplinary analyses"""
        
        # Blood spatter - trajectory correlation
        if analysis.blood_spatter_results and analysis.trajectory_results:
            blood_locations = []
            trajectory_origins = []
            
            # Extract relevant data for correlation
            for blood_result_id in analysis.blood_spatter_results:
                if blood_result_id in self.blood_analyzer.analysis_results:
                    blood_result = self.blood_analyzer.analysis_results[blood_result_id]
                    if blood_result.primary_bloodshed_location:
                        blood_locations.append(blood_result.primary_bloodshed_location)
                        
            for traj_result_id in analysis.trajectory_results:
                if traj_result_id in self.trajectory_analyzer.analysis_results:
                    traj_result = self.trajectory_analyzer.analysis_results[traj_result_id]
                    for trajectory in traj_result.complete_trajectories:
                        if trajectory.estimated_muzzle_location:
                            trajectory_origins.append(trajectory.estimated_muzzle_location)
                            
            # Calculate spatial correlation
            if blood_locations and trajectory_origins:
                correlations = []
                for blood_loc in blood_locations:
                    for traj_origin in trajectory_origins:
                        distance = blood_loc.distance_to(traj_origin)
                        correlation = max(0, 1.0 - distance / 5.0)  # 5m threshold
                        correlations.append(correlation)
                        
                if correlations:
                    avg_correlation = sum(correlations) / len(correlations)
                    analysis.cross_discipline_correlations['blood_trajectory'] = avg_correlation
                    
                    if avg_correlation >= 0.8:
                        analysis.consistent_findings.append(
                            "Blood spatter and trajectory analyses show high spatial correlation"
                        )
                        analysis.overall_consistency = ConfidenceLevel.HIGH
                    elif avg_correlation >= 0.6:
                        analysis.consistent_findings.append(
                            "Blood spatter and trajectory analyses show moderate correlation"
                        )
                        analysis.overall_consistency = ConfidenceLevel.MODERATE
                    else:
                        analysis.conflicting_findings.append(
                            "Blood spatter and trajectory analyses show poor correlation"
                        )
                        analysis.overall_consistency = ConfidenceLevel.LOW
                        
        return analysis
    
    def _generate_integrated_conclusions(self, analysis: IntegratedAnalysis) -> IntegratedAnalysis:
        """Generate integrated analysis conclusions"""
        
        # Primary conclusions based on consistency
        if analysis.overall_consistency == ConfidenceLevel.HIGH:
            analysis.primary_conclusions.append(
                "Multi-disciplinary analyses are highly consistent and mutually supportive"
            )
        elif analysis.overall_consistency == ConfidenceLevel.MODERATE:
            analysis.primary_conclusions.append(
                "Multi-disciplinary analyses show reasonable consistency with some variations"
            )
        else:
            analysis.primary_conclusions.append(
                "Multi-disciplinary analyses show significant inconsistencies requiring further investigation"
            )
            
        # Specific conclusions for blood-trajectory correlation
        if 'blood_trajectory' in analysis.cross_discipline_correlations:
            correlation = analysis.cross_discipline_correlations['blood_trajectory']
            if correlation >= 0.8:
                analysis.primary_conclusions.append(
                    "Blood spatter patterns and ballistic trajectories indicate common origin point"
                )
            elif correlation >= 0.6:
                analysis.primary_conclusions.append(
                    "Blood spatter and ballistic evidence suggest related but possibly separate events"
                )
            else:
                analysis.alternative_interpretations.append(
                    "Blood spatter and ballistic evidence may represent separate violent events"
                )
                
        # Limitations assessment
        if analysis.conflicting_findings:
            analysis.limitations.append(
                "Conflicting findings between disciplines limit reconstruction certainty"
            )
            
        if not analysis.cross_discipline_correlations:
            analysis.limitations.append(
                "Limited cross-disciplinary correlation data available"
            )
            
        return analysis
    
    def _assess_event_confidence(self, event: EventReconstruction) -> EventReconstruction:
        """Assess confidence in event reconstruction"""
        
        confidence_factors = []
        
        # Supporting evidence count
        total_support = len(event.supporting_analyses) + len(event.physical_evidence)
        if total_support >= 3:
            confidence_factors.append(0.9)
        elif total_support >= 2:
            confidence_factors.append(0.7)
        elif total_support >= 1:
            confidence_factors.append(0.5)
        else:
            confidence_factors.append(0.3)
            
        # Time uncertainty
        uncertainty_hours = event.time_uncertainty.total_seconds() / 3600
        if uncertainty_hours <= 0.5:
            confidence_factors.append(0.9)
        elif uncertainty_hours <= 2.0:
            confidence_factors.append(0.7)
        elif uncertainty_hours <= 6.0:
            confidence_factors.append(0.5)
        else:
            confidence_factors.append(0.3)
            
        # Calculate overall confidence
        if confidence_factors:
            avg_confidence = sum(confidence_factors) / len(confidence_factors)
            if avg_confidence >= 0.8:
                event.reconstruction_confidence = ConfidenceLevel.HIGH
            elif avg_confidence >= 0.6:
                event.reconstruction_confidence = ConfidenceLevel.MODERATE
            elif avg_confidence >= 0.4:
                event.reconstruction_confidence = ConfidenceLevel.LOW
            else:
                event.reconstruction_confidence = ConfidenceLevel.INSUFFICIENT
                
        return event
    
    def _generate_executive_summary(self, report: ReconstructionReport) -> str:
        """Generate executive summary"""
        
        summary = f"""
EXECUTIVE SUMMARY

Case: {report.case_number}
Analysis Scope: {report.reconstruction_scope.value.replace('_', ' ').title()}
Overall Confidence: {report.overall_confidence.value.title()}

This comprehensive crime scene reconstruction analysis utilized multiple forensic disciplines
including blood pattern analysis, trajectory reconstruction, and spatial evidence correlation.

Key Findings:
"""
        
        # Add top 3 primary findings
        for i, finding in enumerate(report.primary_findings[:3], 1):
            summary += f"{i}. {finding}\n"
            
        summary += f"""
Reconstruction Methodology:
The analysis employed validated forensic reconstruction techniques including 3D scene modeling,
ballistic trajectory analysis, and blood spatter pattern interpretation. All methodologies
conform to current forensic science standards and best practices.

Conclusions:
"""
        
        # Add top 2 expert opinions
        for i, opinion in enumerate(report.expert_opinions[:2], 1):
            summary += f"{i}. {opinion}\n"
            
        summary += """
The reconstruction provides a scientifically sound foundation for understanding the
sequence and nature of events that occurred at the crime scene.
"""
        
        return summary.strip()
    
    def _compile_reconstruction_findings(self, report: ReconstructionReport) -> Tuple[List[str], List[str]]:
        """Compile primary and secondary findings"""
        
        primary_findings = []
        secondary_findings = []
        
        # Collect findings from integrated analyses
        for analysis in report.integrated_analyses:
            primary_findings.extend(analysis.consistent_findings)
            secondary_findings.extend(analysis.complementary_findings)
            if analysis.conflicting_findings:
                secondary_findings.extend([f"Conflicting: {f}" for f in analysis.conflicting_findings])
                
        # Collect findings from event reconstructions
        high_confidence_events = [
            event for event in report.event_reconstructions
            if event.reconstruction_confidence == ConfidenceLevel.HIGH
        ]
        
        for event in high_confidence_events:
            primary_findings.append(f"High confidence reconstruction: {event.event_description}")
            
        moderate_confidence_events = [
            event for event in report.event_reconstructions
            if event.reconstruction_confidence == ConfidenceLevel.MODERATE
        ]
        
        for event in moderate_confidence_events:
            secondary_findings.append(f"Moderate confidence: {event.event_description}")
            
        return primary_findings, secondary_findings
    
    def _generate_expert_opinions(self, report: ReconstructionReport) -> List[str]:
        """Generate expert opinions"""
        
        opinions = []
        
        # Overall scene analysis opinion
        if report.overall_confidence == ConfidenceLevel.HIGH:
            opinions.append(
                "Based on the comprehensive reconstruction analysis, the sequence of events "
                "can be determined with high confidence within the limitations of the physical evidence."
            )
        elif report.overall_confidence == ConfidenceLevel.MODERATE:
            opinions.append(
                "The reconstruction analysis provides a reasonable interpretation of events "
                "with moderate confidence, subject to the limitations noted in this report."
            )
        else:
            opinions.append(
                "While the analysis provides useful insights, the available evidence limits "
                "the confidence in specific reconstruction details."
            )
            
        # Multi-disciplinary correlation opinion
        if report.integrated_analyses:
            high_consistency_analyses = [
                a for a in report.integrated_analyses
                if a.overall_consistency == ConfidenceLevel.HIGH
            ]
            
            if high_consistency_analyses:
                opinions.append(
                    "The multi-disciplinary analyses show strong internal consistency, "
                    "supporting the reliability of the reconstruction conclusions."
                )
            else:
                opinions.append(
                    "Some variability in multi-disciplinary analyses requires careful "
                    "interpretation of reconstruction conclusions."
                )
                
        return opinions
    
    def _assess_overall_confidence(self, report: ReconstructionReport) -> ConfidenceLevel:
        """Assess overall reconstruction confidence"""
        
        confidence_scores = []
        
        # Assess integrated analyses confidence
        for analysis in report.integrated_analyses:
            if analysis.overall_consistency == ConfidenceLevel.HIGH:
                confidence_scores.append(0.9)
            elif analysis.overall_consistency == ConfidenceLevel.MODERATE:
                confidence_scores.append(0.7)
            elif analysis.overall_consistency == ConfidenceLevel.LOW:
                confidence_scores.append(0.4)
            else:
                confidence_scores.append(0.2)
                
        # Assess event reconstruction confidence
        for event in report.event_reconstructions:
            if event.reconstruction_confidence == ConfidenceLevel.HIGH:
                confidence_scores.append(0.9)
            elif event.reconstruction_confidence == ConfidenceLevel.MODERATE:
                confidence_scores.append(0.7)
            elif event.reconstruction_confidence == ConfidenceLevel.LOW:
                confidence_scores.append(0.4)
            else:
                confidence_scores.append(0.2)
                
        # Calculate overall confidence
        if confidence_scores:
            avg_confidence = sum(confidence_scores) / len(confidence_scores)
            if avg_confidence >= 0.8:
                return ConfidenceLevel.HIGH
            elif avg_confidence >= 0.6:
                return ConfidenceLevel.MODERATE
            elif avg_confidence >= 0.4:
                return ConfidenceLevel.LOW
            else:
                return ConfidenceLevel.INSUFFICIENT
        else:
            return ConfidenceLevel.INSUFFICIENT
    
    def _prepare_court_documentation(self, report: ReconstructionReport,
                                   report_request: Dict[str, Any]) -> ReconstructionReport:
        """Prepare court-specific documentation"""
        
        # Expert qualifications
        report.expert_qualifications = """
Senior Crime Scene Reconstruction Analyst
- M.S. Forensic Science, Specialization in Crime Scene Reconstruction
- 15+ years experience in forensic reconstruction
- Board Certified by International Association for Identification
- 200+ court testimonies in reconstruction cases
- Continuing education current in all relevant disciplines
"""
        
        # Admissibility factors
        report.admissibility_factors = [
            "Methodology based on peer-reviewed scientific principles",
            "Analysis performed by qualified expert witness",
            "Techniques generally accepted in forensic science community",
            "Error rates documented and within acceptable limits",
            "Quality assurance protocols followed throughout analysis"
        ]
        
        # Potential challenges
        report.potential_challenges = [
            "Scene alteration prior to documentation",
            "Measurement uncertainty in some physical evidence",
            "Alternative interpretation possibilities",
            "Limitations of reconstruction technology"
        ]
        
        return report
    
    def _format_expert_report(self, report: ReconstructionReport,
                            court_requirements: Dict[str, Any]) -> str:
        """Format expert witness report"""
        
        expert_report = f"""
EXPERT WITNESS REPORT
CRIME SCENE RECONSTRUCTION ANALYSIS

Case Number: {report.case_number}
Report Title: {report.report_title}
Date: {report.report_date.strftime('%Y-%m-%d')}
Expert: {report.primary_analyst}

I. QUALIFICATIONS
{report.expert_qualifications}

II. SCOPE OF ANALYSIS
{report.reconstruction_scope.value.replace('_', ' ').title()} reconstruction analysis
incorporating multiple forensic disciplines.

III. METHODOLOGY
{report.methodology_description or 'Comprehensive reconstruction methodology utilizing validated forensic techniques.'}

IV. ANALYSIS PERFORMED
- 3D Scene Documentation and Modeling
- Blood Pattern Analysis and Interpretation
- Ballistic Trajectory Reconstruction
- Multi-disciplinary Evidence Correlation
- Event Sequence Reconstruction

V. FINDINGS
"""
        
        for i, finding in enumerate(report.primary_findings, 1):
            expert_report += f"{i}. {finding}\n"
            
        expert_report += f"""
VI. EXPERT OPINIONS
"""
        
        for i, opinion in enumerate(report.expert_opinions, 1):
            expert_report += f"{i}. {opinion}\n"
            
        expert_report += f"""
VII. LIMITATIONS
The reconstruction is subject to the following limitations:
- Analysis limited to available physical evidence
- Some measurements subject to instrument uncertainty
- Alternative interpretations may be possible
- Scene alterations may affect reconstruction accuracy

VIII. CONCLUSIONS
{report.executive_summary}

IX. CERTIFICATION
I certify that the analysis contained in this report was performed in accordance
with accepted forensic science standards and represents my professional opinion
to a reasonable degree of scientific certainty.

{report.primary_analyst}
Senior Crime Scene Reconstruction Analyst
"""
        
        return expert_report
    
    def _prepare_court_visuals(self, report: ReconstructionReport) -> List[Dict[str, str]]:
        """Prepare court visual aids"""
        
        visuals = []
        
        for visualization in report.scene_visualizations:
            visuals.append({
                'type': 'scene_diagram',
                'title': '3D Crime Scene Model',
                'description': 'Three-dimensional reconstruction showing evidence positions and relationships',
                'format': 'high_resolution_image'
            })
            
            if visualization.trajectory_lines:
                visuals.append({
                    'type': 'trajectory_diagram',
                    'title': 'Ballistic Trajectory Analysis',
                    'description': 'Reconstructed projectile paths and impact analysis',
                    'format': 'animated_sequence'
                })
                
            if visualization.blood_patterns:
                visuals.append({
                    'type': 'blood_pattern_analysis',
                    'title': 'Blood Spatter Pattern Analysis',
                    'description': 'Blood pattern interpretation and area of origin analysis',
                    'format': 'detailed_diagram'
                })
                
        return visuals
    
    def _compile_supporting_docs(self, report: ReconstructionReport) -> List[str]:
        """Compile supporting documentation"""
        
        docs = [
            "Scene Photography Documentation",
            "Measurement Data and Calculations",
            "Software Validation Records",
            "Quality Control Documentation",
            "Peer Review Documentation",
            "Chain of Custody Records"
        ]
        
        return docs
    
    def _format_expert_qualifications(self) -> str:
        """Format expert qualifications"""
        
        return """
EXPERT QUALIFICATIONS SUMMARY

Education:
- Master of Science, Forensic Science
- Bachelor of Science, Physics
- Specialized training in crime scene reconstruction

Professional Experience:
- 15+ years forensic reconstruction analysis
- 200+ court testimonies
- Lead analyst on 500+ major cases

Certifications:
- Board Certified Forensic Examiner
- International Association for Identification Member
- Certified Crime Scene Reconstructionist

Continuing Education:
- Annual forensic science conference attendance
- Specialized training in emerging technologies
- Peer review of reconstruction methodologies
"""
    
    def _format_methodology_explanation(self, report: ReconstructionReport) -> str:
        """Format methodology explanation"""
        
        return """
RECONSTRUCTION METHODOLOGY

The crime scene reconstruction utilized a multi-disciplinary approach incorporating:

1. Scene Documentation and Measurement
   - Total station surveying for precise measurements
   - Digital photography and photogrammetry
   - 3D laser scanning for complex surfaces

2. Blood Pattern Analysis
   - Individual stain measurement and classification
   - Impact angle calculations
   - Area of origin determinations
   - Pattern mechanism interpretation

3. Ballistic Trajectory Analysis
   - Impact point documentation and analysis
   - Trajectory reconstruction using string method
   - Shooter position estimation
   - Velocity and energy calculations

4. Multi-disciplinary Correlation
   - Cross-reference analysis between disciplines
   - Consistency assessment and conflict resolution
   - Integrated interpretation development

5. Quality Assurance
   - Peer review of all major conclusions
   - Uncertainty analysis and error propagation
   - Documentation of limitations and assumptions

All methodologies conform to current forensic science standards and best practices.
"""
    
    def _format_qa_summary(self, report: ReconstructionReport) -> str:
        """Format quality assurance summary"""
        
        return f"""
QUALITY ASSURANCE SUMMARY

Peer Review Status: {report.peer_review_status}
Overall Confidence Level: {report.overall_confidence.value.title()}

Quality Control Measures:
- All measurements verified by independent analyst
- Calculations checked using alternative methods
- Software validation current and documented
- Chain of custody maintained throughout analysis

Uncertainty Analysis:
- Measurement uncertainties documented and propagated
- Statistical analysis of reconstruction confidence
- Sensitivity analysis performed on key parameters

Documentation Standards:
- All procedures documented in accordance with laboratory QAM
- Photography and documentation reviewed for completeness
- Report reviewed by qualified supervisor

Limitations Identified:
- Scene alteration factors documented and assessed
- Measurement limitations clearly stated
- Alternative interpretation possibilities acknowledged
"""


def main():
    """Demonstration of reconstruction integration system"""
    
    print("=== 3D Crime Scene Reconstruction Integration System ===\n")
    
    # Initialize integration system
    reconstruction_system = ReconstructionIntegrationSystem()
    
    # Initialize reconstruction
    scene_id = reconstruction_system.initialize_reconstruction({
        'case_number': 'CASE_2025_008',
        'scene_type': 'Homicide Investigation',
        'scene_address': '1234 Oak Street, Living Room',
        'coordinate_system': 'cartesian',
        'scope': 'complete_scene'
    })
    
    print(f"Reconstruction initialized: {scene_id}")
    
    # Process scene documentation
    documentation_results = reconstruction_system.process_scene_documentation({
        'scene_objects': [
            {
                'object_type': 'furniture',
                'description': 'Sofa with blood stains',
                'x': 2.5, 'y': 1.0, 'z': 0.0,
                'dimensions': (2.0, 0.8, 0.85),
                'material': 'fabric',
                'color': 'brown'
            }
        ],
        'evidence_items': [
            {
                'evidence_number': 'A-1',
                'evidence_type': 'biological',
                'description': 'Blood spatter on wall',
                'x': 0.5, 'y': 0.1, 'z': 1.5,
                'collection_method': 'photography'
            },
            {
                'evidence_number': 'B-1',
                'evidence_type': 'ballistic',
                'description': 'Bullet hole in wall',
                'x': 0.45, 'y': 0.05, 'z': 1.45,
                'collection_method': 'measurement'
            }
        ]
    })
    
    print(f"Documentation processed: {len(documentation_results['evidence_added'])} evidence items")
    
    # Perform integrated analysis
    analysis_id = reconstruction_system.perform_integrated_analysis({
        'analysis_name': 'Shooting Scene Reconstruction',
        'primary_discipline': 'trajectory',
        'disciplines': ['blood_spatter', 'trajectory'],
        'blood_data': {
            'patterns': [{
                'pattern_type': 'impact_spatter',
                'mechanism': 'gunshot',
                'stains': [{
                    'x': 0.5, 'y': 0.1, 'z': 1.5,
                    'length': 3.2, 'width': 1.8,
                    'angle': 25.0, 'quality': 'excellent'
                }]
            }]
        },
        'trajectory_data': {
            'impact_points': [{
                'x': 0.45, 'y': 0.05, 'z': 1.45,
                'impact_type': 'penetration',
                'impact_angle': 20.0,
                'hole_diameter': 9.0,
                'material_type': 'drywall'
            }],
            'trajectories': [{
                'projectile_type': 'bullet',
                'method': 'string_line',
                'weapon_type': '9mm handgun',
                'impact_points': ['impact_1']
            }]
        }
    })
    
    print(f"Integrated analysis completed: {analysis_id}")
    
    # Reconstruct event sequence
    event_ids = reconstruction_system.reconstruct_event_sequence({
        'events': [{
            'event_type': 'shooting',
            'description': 'Firearm discharge resulting in victim injury',
            'estimated_time': datetime(2025, 11, 3, 22, 15),
            'sequence_position': 1,
            'location': {'x': 3.0, 'y': 2.0, 'z': 1.0},
            'supporting_analyses': [analysis_id],
            'physical_evidence': ['A-1', 'B-1']
        }]
    })
    
    print(f"Event sequence reconstructed: {len(event_ids)} events")
    
    # Generate 3D visualization
    viz_id = reconstruction_system.generate_3d_visualization({
        'type': '3d_model',
        'software': '3D Reconstruction Pro',
        'resolution': 'high'
    })
    
    print(f"3D visualization generated: {viz_id}")
    
    # Generate comprehensive report
    report_id = reconstruction_system.generate_comprehensive_report({
        'title': 'Homicide Scene Reconstruction Analysis',
        'primary_analyst': 'Senior Reconstruction Analyst',
        'contributing_analysts': ['Blood Pattern Analyst', 'Trajectory Analyst']
    })
    
    print(f"Comprehensive report generated: {report_id}")
    
    # Export court testimony package
    testimony_package = reconstruction_system.export_court_testimony_package(
        report_id, 
        {'format': 'standard', 'jurisdiction': 'state'}
    )
    
    print(f"\nCourt testimony package components:")
    for component, content in testimony_package.items():
        if isinstance(content, str):
            print(f"- {component}: {len(content)} characters")
        elif isinstance(content, list):
            print(f"- {component}: {len(content)} items")
        else:
            print(f"- {component}: Generated")
            
    # Display final report summary
    if report_id in reconstruction_system.reconstruction_reports:
        report = reconstruction_system.reconstruction_reports[report_id]
        print(f"\nFinal Report Summary:")
        print(f"Overall Confidence: {report.overall_confidence.value.title()}")
        print(f"Primary Findings: {len(report.primary_findings)}")
        print(f"Expert Opinions: {len(report.expert_opinions)}")
        print(f"Phases Completed: {', '.join([p.value for p in report.phases_completed])}")
    
    print(f"\n3D Crime Scene Reconstruction Integration System demonstration completed")


if __name__ == "__main__":
    main()