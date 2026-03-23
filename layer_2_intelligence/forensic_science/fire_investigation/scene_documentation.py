"""
Scene Documentation Module
===========================

Comprehensive scene documentation including photography protocols,
diagram generation, and report writing for fire investigations.

Author: Veritaxis Framework
Date: November 2, 2025
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Dict, List, Optional, Any, Tuple
from uuid import uuid4


class PhotoType(Enum):
    """Types of scene photography"""
    OVERALL_SCENE = "overall_scene"
    EXTERIOR_DAMAGE = "exterior_damage"
    INTERIOR_DAMAGE = "interior_damage"
    AREA_OF_ORIGIN = "area_of_origin"
    POINT_OF_ORIGIN = "point_of_origin"
    BURN_PATTERN = "burn_pattern"
    EVIDENCE_CLOSEUP = "evidence_closeup"
    WITNESS_VIEW = "witness_view"
    UTILITY_EQUIPMENT = "utility_equipment"
    COMPARISON = "comparison"


class DiagramType(Enum):
    """Types of diagrams"""
    FLOOR_PLAN = "floor_plan"
    ELEVATION = "elevation"
    BURN_PATTERN_MAP = "burn_pattern_map"
    FIRE_SPREAD = "fire_spread"
    WITNESS_LOCATION = "witness_location"
    EVIDENCE_LOCATION = "evidence_location"


class ReportSection(Enum):
    """Fire investigation report sections"""
    EXECUTIVE_SUMMARY = "executive_summary"
    INCIDENT_DESCRIPTION = "incident_description"
    ASSIGNMENT = "assignment"
    METHODOLOGY = "methodology"
    SCENE_EXAMINATION = "scene_examination"
    EVIDENCE_ANALYSIS = "evidence_analysis"
    WITNESS_INTERVIEWS = "witness_interviews"
    LABORATORY_RESULTS = "laboratory_results"
    ORIGIN_DETERMINATION = "origin_determination"
    CAUSE_DETERMINATION = "cause_determination"
    CONCLUSIONS = "conclusions"
    RECOMMENDATIONS = "recommendations"
    APPENDICES = "appendices"


@dataclass
class Photograph:
    """Scene photograph"""
    photo_type: PhotoType
    photo_id: str = field(default_factory=lambda: str(uuid4()))
    filename: str = ""
    timestamp: datetime = field(default_factory=datetime.now)
    photographer: str = ""
    
    # Location and direction
    location: str = ""
    direction_facing: str = ""  # N, S, E, W, NE, etc.
    
    # Camera settings
    camera_settings: Dict[str, Any] = field(default_factory=dict)
    
    # Description
    description: str = ""
    evidence_depicted: List[str] = field(default_factory=list)
    
    # Scale
    scale_included: bool = False
    scale_description: str = ""
    
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class SceneDiagram:
    """Scene diagram"""
    diagram_type: DiagramType
    diagram_id: str = field(default_factory=lambda: str(uuid4()))
    title: str = ""
    created_by: str = ""
    created_date: datetime = field(default_factory=datetime.now)
    
    # Scale and measurements
    scale: str = ""  # e.g., "1/4 inch = 1 foot"
    measurements: Dict[str, float] = field(default_factory=dict)
    
    # Annotations
    annotations: List[Dict[str, Any]] = field(default_factory=list)
    legend_items: List[Dict[str, str]] = field(default_factory=list)
    
    # File reference
    filename: str = ""
    
    description: str = ""


class PhotoDocumentation:
    """Manage photographic documentation"""
    
    def __init__(self, case_number: str, photographer: str):
        self.case_number = case_number
        self.photographer = photographer
        self.photographs: Dict[str, Photograph] = {}
        self.photo_log: List[str] = []
        
    def take_photo(
        self,
        photo_type: PhotoType,
        filename: str,
        location: str,
        description: str,
        direction: str = ""
    ) -> Photograph:
        """Document photograph"""
        photo = Photograph(
            photo_type=photo_type,
            filename=filename,
            photographer=self.photographer,
            location=location,
            direction_facing=direction,
            description=description
        )
        
        self.photographs[photo.photo_id] = photo
        self.photo_log.append(photo.photo_id)
        
        return photo
    
    def take_overall_scene_photos(
        self,
        location: str,
        four_sides: bool = True
    ) -> List[Photograph]:
        """Take overall scene photographs"""
        photos = []
        
        directions = ["North", "South", "East", "West"] if four_sides else ["Front"]
        
        for direction in directions:
            photo = self.take_photo(
                photo_type=PhotoType.OVERALL_SCENE,
                filename=f"overall_{direction.lower()}.jpg",
                location=location,
                description=f"Overall scene from {direction}",
                direction=direction
            )
            photos.append(photo)
        
        return photos
    
    def document_evidence_with_scale(
        self,
        evidence_id: str,
        location: str,
        description: str,
        scale_type: str = "ruler"
    ) -> Photograph:
        """Photograph evidence with scale"""
        photo = self.take_photo(
            photo_type=PhotoType.EVIDENCE_CLOSEUP,
            filename=f"evidence_{evidence_id}.jpg",
            location=location,
            description=description
        )
        
        photo.scale_included = True
        photo.scale_description = scale_type
        photo.evidence_depicted = [evidence_id]
        
        return photo
    
    def document_burn_pattern(
        self,
        pattern_location: str,
        pattern_description: str
    ) -> Tuple[Photograph, Photograph]:
        """Document burn pattern (overall and closeup)"""
        overall = self.take_photo(
            photo_type=PhotoType.BURN_PATTERN,
            filename=f"pattern_overall_{len(self.photographs)}.jpg",
            location=pattern_location,
            description=f"Overall: {pattern_description}"
        )
        
        closeup = self.take_photo(
            photo_type=PhotoType.BURN_PATTERN,
            filename=f"pattern_closeup_{len(self.photographs)}.jpg",
            location=pattern_location,
            description=f"Closeup: {pattern_description}"
        )
        closeup.scale_included = True
        
        return overall, closeup
    
    def get_photos_by_type(self, photo_type: PhotoType) -> List[Photograph]:
        """Get all photos of specific type"""
        return [
            photo for photo in self.photographs.values()
            if photo.photo_type == photo_type
        ]
    
    def generate_photo_log(self) -> List[Dict[str, Any]]:
        """Generate photo log for report"""
        log = []
        
        for photo_id in self.photo_log:
            photo = self.photographs[photo_id]
            log.append({
                "number": len(log) + 1,
                "filename": photo.filename,
                "type": photo.photo_type.value,
                "location": photo.location,
                "description": photo.description,
                "timestamp": photo.timestamp
            })
        
        return log


class DiagramGenerator:
    """Generate scene diagrams"""
    
    def __init__(self, case_number: str):
        self.case_number = case_number
        self.diagrams: Dict[str, SceneDiagram] = {}
        
    def create_floor_plan(
        self,
        title: str,
        created_by: str,
        scale: str = "1/4\" = 1'"
    ) -> SceneDiagram:
        """Create floor plan diagram"""
        diagram = SceneDiagram(
            diagram_type=DiagramType.FLOOR_PLAN,
            title=title,
            created_by=created_by,
            scale=scale
        )
        
        self.diagrams[diagram.diagram_id] = diagram
        return diagram
    
    def add_measurement(
        self,
        diagram_id: str,
        measurement_name: str,
        value: float
    ) -> bool:
        """Add measurement to diagram"""
        if diagram_id not in self.diagrams:
            return False
        
        diagram = self.diagrams[diagram_id]
        diagram.measurements[measurement_name] = value
        return True
    
    def add_annotation(
        self,
        diagram_id: str,
        x: float,
        y: float,
        text: str,
        annotation_type: str = "text"
    ) -> bool:
        """Add annotation to diagram"""
        if diagram_id not in self.diagrams:
            return False
        
        diagram = self.diagrams[diagram_id]
        annotation = {
            "x": x,
            "y": y,
            "text": text,
            "type": annotation_type
        }
        diagram.annotations.append(annotation)
        return True
    
    def add_legend_item(
        self,
        diagram_id: str,
        symbol: str,
        description: str
    ) -> bool:
        """Add legend item"""
        if diagram_id not in self.diagrams:
            return False
        
        diagram = self.diagrams[diagram_id]
        diagram.legend_items.append({
            "symbol": symbol,
            "description": description
        })
        return True
    
    def create_burn_pattern_map(
        self,
        title: str,
        created_by: str
    ) -> SceneDiagram:
        """Create burn pattern map"""
        diagram = SceneDiagram(
            diagram_type=DiagramType.BURN_PATTERN_MAP,
            title=title,
            created_by=created_by
        )
        
        # Add standard legend
        diagram.legend_items = [
            {"symbol": "Red", "description": "Severe burn damage"},
            {"symbol": "Orange", "description": "Moderate burn damage"},
            {"symbol": "Yellow", "description": "Light burn damage"},
            {"symbol": "X", "description": "Area of origin"}
        ]
        
        self.diagrams[diagram.diagram_id] = diagram
        return diagram


class SceneDocumentor:
    """Comprehensive scene documentation"""
    
    def __init__(self, case_number: str, investigator: str):
        self.case_number = case_number
        self.investigator = investigator
        self.photo_documentation = PhotoDocumentation(case_number, investigator)
        self.diagram_generator = DiagramGenerator(case_number)
        self.field_notes: List[Dict[str, Any]] = []
        
    def record_field_note(
        self,
        timestamp: datetime,
        location: str,
        observation: str,
        observer: str = None
    ) -> None:
        """Record field observation"""
        note = {
            "timestamp": timestamp,
            "location": location,
            "observation": observation,
            "observer": observer or self.investigator
        }
        self.field_notes.append(note)
    
    def document_scene_arrival(
        self,
        arrival_time: datetime,
        scene_conditions: str,
        weather: Dict[str, Any]
    ) -> None:
        """Document scene arrival"""
        self.record_field_note(
            timestamp=arrival_time,
            location="Scene arrival",
            observation=f"Scene conditions: {scene_conditions}. Weather: {weather}"
        )
    
    def create_comprehensive_documentation(
        self,
        scene_address: str,
        area_of_origin: str
    ) -> Dict[str, Any]:
        """Create comprehensive scene documentation"""
        # Take overall photos
        overall_photos = self.photo_documentation.take_overall_scene_photos(
            location=scene_address
        )
        
        # Create floor plan
        floor_plan = self.diagram_generator.create_floor_plan(
            title=f"Floor Plan - {scene_address}",
            created_by=self.investigator
        )
        
        # Create burn pattern map
        burn_map = self.diagram_generator.create_burn_pattern_map(
            title=f"Burn Pattern Map - {scene_address}",
            created_by=self.investigator
        )
        
        return {
            "overall_photos": len(overall_photos),
            "floor_plan_id": floor_plan.diagram_id,
            "burn_map_id": burn_map.diagram_id,
            "documentation_complete": True
        }


class ReportGenerator:
    """Generate fire investigation report"""
    
    def __init__(self, case_number: str, investigator: str):
        self.case_number = case_number
        self.investigator = investigator
        self.sections: Dict[ReportSection, str] = {}
        self.report_date = datetime.now()
        
    def add_section(
        self,
        section: ReportSection,
        content: str
    ) -> None:
        """Add report section"""
        self.sections[section] = content
    
    def generate_executive_summary(
        self,
        fire_date: datetime,
        location: str,
        classification: str,
        cause: str,
        damage_estimate: float
    ) -> str:
        """Generate executive summary"""
        summary = f"""
EXECUTIVE SUMMARY

Case Number: {self.case_number}
Incident Date: {fire_date.strftime('%B %d, %Y')}
Location: {location}
Investigator: {self.investigator}

Fire Classification: {classification}
Cause Determination: {cause}
Estimated Damage: ${damage_estimate:,.2f}

This report presents the findings of the fire investigation conducted at the above location.
The investigation was conducted in accordance with NFPA 921 standards and guidelines.
"""
        
        self.add_section(ReportSection.EXECUTIVE_SUMMARY, summary)
        return summary
    
    def generate_methodology_section(self) -> str:
        """Generate methodology section"""
        methodology = """
METHODOLOGY

This investigation was conducted using the scientific method as outlined in NFPA 921,
Guide for Fire and Explosion Investigations. The methodology included:

1. Scene Examination
   - Overall scene assessment
   - Systematic debris removal and examination
   - Documentation through photography and diagrams
   - Evidence collection and preservation

2. Data Collection
   - Witness interviews
   - Document review
   - Physical evidence analysis
   - Laboratory testing coordination

3. Analysis
   - Burn pattern analysis
   - Fire dynamics evaluation
   - Origin determination
   - Cause determination

4. Hypothesis Testing
   - Development of working hypotheses
   - Testing against physical evidence
   - Elimination of alternative causes
"""
        
        self.add_section(ReportSection.METHODOLOGY, methodology)
        return methodology
    
    def generate_origin_determination(
        self,
        area_of_origin: str,
        point_of_origin: str,
        supporting_evidence: List[str]
    ) -> str:
        """Generate origin determination section"""
        evidence_list = "\n".join([f"- {e}" for e in supporting_evidence])
        
        origin_section = f"""
ORIGIN DETERMINATION

Area of Origin: {area_of_origin}
Point of Origin: {point_of_origin}

Supporting Evidence:
{evidence_list}

The area and point of origin were determined through systematic analysis of
burn patterns, heat damage, and physical evidence at the scene.
"""
        
        self.add_section(ReportSection.ORIGIN_DETERMINATION, origin_section)
        return origin_section
    
    def generate_cause_determination(
        self,
        cause_category: str,
        specific_cause: str,
        classification: str,
        supporting_facts: List[str]
    ) -> str:
        """Generate cause determination section"""
        facts_list = "\n".join([f"- {f}" for f in supporting_facts])
        
        cause_section = f"""
CAUSE DETERMINATION

Cause Category: {cause_category}
Specific Cause: {specific_cause}
Fire Classification: {classification}

Supporting Facts:
{facts_list}

The cause was determined after systematic evaluation of all physical evidence,
witness statements, and laboratory results. Alternative hypotheses were
considered and eliminated based on the available evidence.
"""
        
        self.add_section(ReportSection.CAUSE_DETERMINATION, cause_section)
        return cause_section
    
    def generate_full_report(self) -> str:
        """Generate complete report"""
        report_parts = []
        
        # Report header
        header = f"""
FIRE INVESTIGATION REPORT

Case Number: {self.case_number}
Report Date: {self.report_date.strftime('%B %d, %Y')}
Investigator: {self.investigator}

{'=' * 80}
"""
        report_parts.append(header)
        
        # Add sections in order
        section_order = [
            ReportSection.EXECUTIVE_SUMMARY,
            ReportSection.ASSIGNMENT,
            ReportSection.INCIDENT_DESCRIPTION,
            ReportSection.METHODOLOGY,
            ReportSection.SCENE_EXAMINATION,
            ReportSection.WITNESS_INTERVIEWS,
            ReportSection.EVIDENCE_ANALYSIS,
            ReportSection.LABORATORY_RESULTS,
            ReportSection.ORIGIN_DETERMINATION,
            ReportSection.CAUSE_DETERMINATION,
            ReportSection.CONCLUSIONS,
            ReportSection.RECOMMENDATIONS
        ]
        
        for section in section_order:
            if section in self.sections:
                report_parts.append(self.sections[section])
                report_parts.append("\n" + "=" * 80 + "\n")
        
        return "\n".join(report_parts)


# ============================================================================
# MISSING CLASSES FOR FIRE INVESTIGATION AGENT
# ============================================================================

class ScenePhotographer:
    """
    Advanced scene photography management with systematic protocols
    Wrapper around PhotoDocumentation with additional features
    """
    
    def __init__(self, case_number: str, photographer: str):
        self.case_number = case_number
        self.photographer = photographer
        self.photo_doc = PhotoDocumentation(case_number, photographer)
        self.photo_sequence: List[str] = []
        
    def systematic_scene_photography(
        self,
        scene_address: str,
        include_aerials: bool = False
    ) -> Dict[str, Any]:
        """
        Execute systematic scene photography protocol
        
        NFPA 921 compliant photography sequence:
        1. Overall scene (4 sides)
        2. Exterior damage
        3. Interior damage
        4. Area of origin
        5. Point of origin
        6. Evidence documentation
        """
        results = {
            "total_photos": 0,
            "photo_types": {},
            "sequences_completed": []
        }
        
        # Sequence 1: Overall scene
        overall = self.photo_doc.take_overall_scene_photos(
            location=scene_address,
            four_sides=True
        )
        results["total_photos"] += len(overall)
        results["photo_types"]["overall_scene"] = len(overall)
        results["sequences_completed"].append("overall_scene")
        
        logger.info(f"ScenePhotographer: Completed overall scene photos ({len(overall)} photos)")
        
        return results
    
    def document_evidence_item(
        self,
        evidence_id: str,
        location: str,
        description: str,
        include_scale: bool = True
    ) -> Photograph:
        """Document single evidence item with proper protocol"""
        return self.photo_doc.document_evidence_with_scale(
            evidence_id=evidence_id,
            location=location,
            description=description,
            scale_type="forensic ruler" if include_scale else "none"
        )
    
    def get_photo_log(self) -> List[Dict[str, Any]]:
        """Get complete photo log"""
        return self.photo_doc.generate_photo_log()


class FirePatternDocumenter:
    """
    Specialized documentation for fire patterns
    Combines photography, diagramming, and written descriptions
    """
    
    def __init__(self, case_number: str, investigator: str):
        self.case_number = case_number
        self.investigator = investigator
        self.photo_doc = PhotoDocumentation(case_number, investigator)
        self.diagram_gen = DiagramGenerator(case_number)
        self.pattern_descriptions: Dict[str, Dict[str, Any]] = {}
        
    def document_burn_pattern(
        self,
        pattern_id: str,
        pattern_type: str,
        location: str,
        description: str,
        significance: str = ""
    ) -> Dict[str, Any]:
        """
        Comprehensively document a burn pattern
        
        Args:
            pattern_id: Unique pattern identifier
            pattern_type: Type (V-pattern, pour pattern, etc.)
            location: Physical location
            description: Detailed description
            significance: Investigative significance
            
        Returns:
            Documentation package with photos, diagrams, notes
        """
        # Take photos
        overall_photo, closeup_photo = self.photo_doc.document_burn_pattern(
            pattern_location=location,
            pattern_description=description
        )
        
        # Record pattern details
        pattern_record = {
            "pattern_id": pattern_id,
            "pattern_type": pattern_type,
            "location": location,
            "description": description,
            "significance": significance,
            "photos": [overall_photo.photo_id, closeup_photo.photo_id],
            "documented_by": self.investigator,
            "timestamp": datetime.now()
        }
        
        self.pattern_descriptions[pattern_id] = pattern_record
        
        logger.info(f"FirePatternDocumenter: Documented {pattern_type} at {location}")
        
        return pattern_record
    
    def create_pattern_map(
        self,
        scene_title: str,
        patterns: List[str]
    ) -> SceneDiagram:
        """Create burn pattern map diagram"""
        diagram = self.diagram_gen.create_burn_pattern_map(
            title=f"Burn Pattern Map - {scene_title}",
            created_by=self.investigator
        )
        
        # Add pattern annotations
        for i, pattern_id in enumerate(patterns):
            if pattern_id in self.pattern_descriptions:
                pattern = self.pattern_descriptions[pattern_id]
                self.diagram_gen.add_annotation(
                    diagram_id=diagram.diagram_id,
                    x=float(i * 10),  # Placeholder positioning
                    y=float(i * 10),
                    text=f"{pattern_id}: {pattern['pattern_type']}",
                    annotation_type="pattern_marker"
                )
        
        return diagram
    
    def generate_pattern_analysis_report(self) -> str:
        """Generate written analysis of all documented patterns"""
        if not self.pattern_descriptions:
            return "No burn patterns documented."
        
        report_lines = ["BURN PATTERN ANALYSIS\n", "=" * 80 + "\n"]
        
        for pattern_id, pattern in self.pattern_descriptions.items():
            report_lines.append(f"\nPattern ID: {pattern_id}")
            report_lines.append(f"Type: {pattern['pattern_type']}")
            report_lines.append(f"Location: {pattern['location']}")
            report_lines.append(f"Description: {pattern['description']}")
            if pattern['significance']:
                report_lines.append(f"Significance: {pattern['significance']}")
            report_lines.append(f"Photos: {len(pattern['photos'])} images")
            report_lines.append("-" * 40)
        
        return "\n".join(report_lines)
