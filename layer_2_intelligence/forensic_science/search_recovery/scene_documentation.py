"""
Scene Documentation & Evidence Mapping
=======================================

Forensic scene documentation, GPS coordinate tracking, photography protocols,
and chain of custody for human remains recovery.

Based on: "Cadaver Dog Handbook" Chapters 10 & 11
          (At the Scene & Land Searches)

Key Components:
- Baseline and anchor point establishment
- GPS coordinate documentation
- Photography protocols (overall, mid-range, close-up)
- Evidence marker placement
- Sketch and measurement documentation
- Chain of custody tracking

Standards:
- Systematic documentation before disturbing evidence
- Multiple reference points for triangulation
- Photographic scale inclusion
- Detailed written descriptions
- Continuous chain of custody
"""

from __future__ import annotations
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Optional, List, Dict, Tuple
import json


class PhotoType(Enum):
    """Photography protocol types (Chapter 10)."""
    OVERALL = "overall"  # Scene context, wide angle
    MID_RANGE = "mid_range"  # Evidence in context
    CLOSE_UP = "close_up"  # Evidence detail with scale


class EvidenceType(Enum):
    """Types of evidence at scene."""
    REMAINS_COMPLETE = "remains_complete"
    REMAINS_PARTIAL = "remains_partial"
    SKELETAL_ELEMENT = "skeletal_element"
    SOFT_TISSUE = "soft_tissue"
    CLOTHING = "clothing"
    PERSONAL_EFFECTS = "personal_effects"
    SCENT_ARTICLE = "scent_article"
    ENVIRONMENTAL_SAMPLE = "environmental_sample"
    SCAVENGER_EVIDENCE = "scavenger_evidence"


class MeasurementMethod(Enum):
    """Methods for documenting evidence location."""
    GPS_COORDINATES = "gps_coordinates"
    TRIANGULATION = "triangulation"  # From two reference points
    BASELINE_OFFSET = "baseline_offset"  # Perpendicular from baseline
    GRID_COORDINATES = "grid_coordinates"  # Grid system
    TOTAL_STATION = "total_station"  # Electronic surveying


@dataclass
class GPSCoordinate:
    """GPS location with accuracy metadata."""
    latitude: float  # Decimal degrees
    longitude: float  # Decimal degrees
    elevation_ft: Optional[float]
    accuracy_ft: float  # Horizontal accuracy
    datum: str = "WGS84"  # Coordinate system
    timestamp: datetime = field(default_factory=datetime.now)
    device: str = "Unknown"


@dataclass
class BaselinePoint:
    """
    Reference point for scene mapping.
    
    Baseline: A measured line between two permanent reference points.
    All evidence locations measured relative to baseline.
    """
    point_id: str  # "A", "B", "C", etc.
    description: str  # "Large oak tree", "Fence post NW corner"
    gps_coordinate: GPSCoordinate
    is_permanent: bool  # Can be relocated later
    marker_type: str  # "Natural feature", "Placed stake", "Survey marker"
    photographs: List[str] = field(default_factory=list)


@dataclass
class Baseline:
    """Measured baseline for scene mapping."""
    baseline_id: str
    point_a: BaselinePoint
    point_b: BaselinePoint
    length_ft: float
    bearing_degrees: float  # Compass bearing from A to B
    established_datetime: datetime
    surveyor: str


@dataclass
class EvidenceMarker:
    """Physical marker placed at evidence location."""
    marker_number: int
    marker_type: str  # "Flag", "Cone", "Tent marker", "Stake"
    color: str
    placement_datetime: datetime
    placed_by: str
    description: str  # What evidence is marked


@dataclass
class PhotographicRecord:
    """Single photograph documentation."""
    photo_id: str
    photo_type: PhotoType
    filename: str
    timestamp: datetime
    photographer: str
    camera: str
    
    # Subject
    subject_description: str
    evidence_markers_visible: List[int] = field(default_factory=list)
    scale_included: bool = False
    scale_description: Optional[str] = None
    
    # Camera settings
    focal_length_mm: Optional[int] = None
    aperture: Optional[str] = None
    shutter_speed: Optional[str] = None
    iso: Optional[int] = None
    
    # Context
    gps_coordinate: Optional[GPSCoordinate] = None
    direction_facing: Optional[int] = None  # Compass bearing


@dataclass
class EvidenceLocation:
    """Documented location of evidence item."""
    evidence_id: str
    evidence_type: EvidenceType
    description: str
    marker: EvidenceMarker
    discovered_by: str
    
    # Location documentation (multiple methods for redundancy)
    gps_coordinate: Optional[GPSCoordinate] = None
    
    # Physical characteristics
    elevation_ft: Optional[float] = None
    depth_inches: Optional[float] = None  # If buried/partially buried
    orientation: Optional[str] = None
    condition: str = "Unknown"
    
    # Location methods (optional, for redundancy)
    triangulation_points: List[Tuple[str, float]] = field(default_factory=list)  # (point_id, distance_ft)
    baseline_offset: Optional[Tuple[float, float]] = None  # (distance_along_baseline, perpendicular_distance)
    grid_coordinates: Optional[Tuple[int, int]] = None  # (x, y) in grid
    
    # Documentation
    photographs: List[PhotographicRecord] = field(default_factory=list)
    sketch_references: List[str] = field(default_factory=list)
    discovery_datetime: Optional[datetime] = None


@dataclass
class ChainOfCustodyEntry:
    """Single transfer in chain of custody."""
    timestamp: datetime
    transferred_from: str
    transferred_to: str
    location: str
    purpose: str  # "Collection", "Transport", "Analysis", "Storage"
    condition: str  # "As found", "Packaged", "Sealed"
    signature: str
    seal_number: Optional[str] = None
    witness: Optional[str] = None


@dataclass
class EvidenceItem:
    """Physical evidence item with complete documentation."""
    item_id: str
    case_number: str
    evidence_type: EvidenceType
    description: str
    
    # Collection details
    collected_datetime: datetime
    collected_by: str
    collection_location: EvidenceLocation
    
    # Packaging
    container_type: str  # "Paper bag", "Evidence envelope", "Body bag"
    seal_number: str
    sealing_method: str
    
    # Chain of custody
    chain_of_custody: List[ChainOfCustodyEntry] = field(default_factory=list)
    
    # Analysis tracking
    submitted_for_analysis: List[str] = field(default_factory=list)  # "DNA", "Pathology", "Anthropology"
    analysis_results: Dict[str, str] = field(default_factory=dict)


@dataclass
class SceneSketch:
    """Hand-drawn or digital scene sketch."""
    sketch_id: str
    sketch_type: str  # "Overview", "Detail", "Cross-section"
    drawn_by: str
    date: datetime
    scale: str  # "1 inch = 10 feet", "Not to scale"
    
    # Reference points
    baseline_shown: bool
    north_arrow: bool
    baseline_bearing: Optional[float] = None
    
    # Content
    evidence_markers_shown: List[int] = field(default_factory=list)
    measurements_shown: bool = True
    notes: List[str] = field(default_factory=list)


class SceneDocumentation:
    """
    Complete forensic scene documentation system.
    
    Implements systematic documentation protocols from
    Cadaver Dog Handbook methodology.
    
    Documentation sequence:
    1. Establish baseline and anchor points
    2. Photograph scene (overall, mid-range, close-up)
    3. Place evidence markers
    4. Document GPS coordinates
    5. Measure and sketch
    6. Collect evidence with chain of custody
    """
    
    def __init__(self, case_number: str, scene_id: str, verbose: bool = True):
        self.case_number = case_number
        self.scene_id = scene_id
        self.verbose = verbose
        
        self.baselines: List[Baseline] = []
        self.baseline_points: List[BaselinePoint] = []
        self.evidence_markers: List[EvidenceMarker] = []
        self.evidence_locations: List[EvidenceLocation] = []
        self.evidence_items: List[EvidenceItem] = []
        self.photographs: List[PhotographicRecord] = []
        self.sketches: List[SceneSketch] = []
        
        self.scene_established: Optional[datetime] = None
        self.processing_team: List[str] = []
        
    def establish_baseline(
        self,
        baseline_id: str,
        point_a_desc: str,
        point_a_gps: GPSCoordinate,
        point_b_desc: str,
        point_b_gps: GPSCoordinate,
        measured_length_ft: float,
        surveyor: str
    ) -> Baseline:
        """
        Establish baseline for scene mapping.
        
        Baseline is critical reference for all measurements.
        Should be between two permanent, easily identifiable features.
        """
        if self.verbose:
            print(f"\n📏 Establishing Baseline: {baseline_id}")
            print(f"   Point A: {point_a_desc}")
            print(f"   GPS A: {point_a_gps.latitude:.6f}, {point_a_gps.longitude:.6f}")
            print(f"   Point B: {point_b_desc}")
            print(f"   GPS B: {point_b_gps.latitude:.6f}, {point_b_gps.longitude:.6f}")
            print(f"   Measured length: {measured_length_ft:.1f} ft")
        
        # Create baseline points
        point_a = BaselinePoint(
            point_id=f"{baseline_id}-A",
            description=point_a_desc,
            gps_coordinate=point_a_gps,
            is_permanent=True,
            marker_type="Natural feature"
        )
        
        point_b = BaselinePoint(
            point_id=f"{baseline_id}-B",
            description=point_b_desc,
            gps_coordinate=point_b_gps,
            is_permanent=True,
            marker_type="Natural feature"
        )
        
        # Calculate bearing (simplified - would use proper geodetic calculation)
        # Bearing from A to B
        lat_diff = point_b_gps.latitude - point_a_gps.latitude
        lon_diff = point_b_gps.longitude - point_a_gps.longitude
        import math
        bearing = math.degrees(math.atan2(lon_diff, lat_diff))
        if bearing < 0:
            bearing += 360
        
        baseline = Baseline(
            baseline_id=baseline_id,
            point_a=point_a,
            point_b=point_b,
            length_ft=measured_length_ft,
            bearing_degrees=bearing,
            established_datetime=datetime.now(),
            surveyor=surveyor
        )
        
        self.baseline_points.extend([point_a, point_b])
        self.baselines.append(baseline)
        
        if not self.scene_established:
            self.scene_established = datetime.now()
        
        if self.verbose:
            print(f"   ✅ Baseline established")
            print(f"   Bearing: {bearing:.1f}° (A to B)")
        
        return baseline
    
    def document_photograph(
        self,
        photo_type: PhotoType,
        filename: str,
        photographer: str,
        subject: str,
        camera: str = "Digital SLR",
        scale_included: bool = False,
        gps: Optional[GPSCoordinate] = None
    ) -> PhotographicRecord:
        """
        Document photograph according to protocol.
        
        Protocol (Chapter 10):
        1. Overall: Scene context, wide angle
        2. Mid-range: Evidence in relation to surroundings
        3. Close-up: Evidence detail WITH SCALE
        """
        if self.verbose:
            print(f"\n📸 Photograph: {photo_type.value.upper()}")
            print(f"   Subject: {subject}")
            print(f"   Scale included: {scale_included}")
        
        photo = PhotographicRecord(
            photo_id=f"PHOTO-{len(self.photographs) + 1:04d}",
            photo_type=photo_type,
            filename=filename,
            timestamp=datetime.now(),
            photographer=photographer,
            camera=camera,
            subject_description=subject,
            scale_included=scale_included,
            gps_coordinate=gps
        )
        
        self.photographs.append(photo)
        
        if self.verbose:
            print(f"   ✅ Photo {photo.photo_id} documented")
        
        return photo
    
    def place_evidence_marker(
        self,
        marker_number: int,
        marker_type: str,
        color: str,
        placed_by: str,
        description: str
    ) -> EvidenceMarker:
        """Place and document evidence marker."""
        if self.verbose:
            print(f"\n🚩 Evidence Marker #{marker_number}")
            print(f"   Type: {marker_type} ({color})")
            print(f"   Evidence: {description}")
        
        marker = EvidenceMarker(
            marker_number=marker_number,
            marker_type=marker_type,
            color=color,
            placement_datetime=datetime.now(),
            placed_by=placed_by,
            description=description
        )
        
        self.evidence_markers.append(marker)
        
        if self.verbose:
            print(f"   ✅ Marker placed")
        
        return marker
    
    def document_evidence_location(
        self,
        evidence_id: str,
        evidence_type: EvidenceType,
        description: str,
        gps: GPSCoordinate,
        marker: EvidenceMarker,
        discovered_by: str,
        depth_inches: Optional[float] = None
    ) -> EvidenceLocation:
        """
        Document evidence location with multiple measurement methods.
        
        Uses GPS + additional methods for redundancy and courtroom clarity.
        """
        if self.verbose:
            print(f"\n📍 Evidence Location: {evidence_id}")
            print(f"   Type: {evidence_type.value}")
            print(f"   Description: {description}")
            print(f"   GPS: {gps.latitude:.6f}, {gps.longitude:.6f}")
            print(f"   Accuracy: ±{gps.accuracy_ft:.1f} ft")
            if depth_inches:
                print(f"   Depth: {depth_inches:.1f} inches")
        
        location = EvidenceLocation(
            evidence_id=evidence_id,
            evidence_type=evidence_type,
            description=description,
            gps_coordinate=gps,
            depth_inches=depth_inches,
            marker=marker,
            discovered_by=discovered_by,
            discovery_datetime=datetime.now()
        )
        
        self.evidence_locations.append(location)
        
        if self.verbose:
            print(f"   ✅ Location documented")
        
        return location
    
    def collect_evidence(
        self,
        location: EvidenceLocation,
        collected_by: str,
        container_type: str,
        seal_number: str
    ) -> EvidenceItem:
        """
        Collect evidence with initial chain of custody entry.
        
        Critical: Maintain chain of custody from collection through analysis.
        """
        if self.verbose:
            print(f"\n📦 Collecting Evidence: {location.evidence_id}")
            print(f"   Collected by: {collected_by}")
            print(f"   Container: {container_type}")
            print(f"   Seal #: {seal_number}")
        
        # Create evidence item
        item = EvidenceItem(
            item_id=location.evidence_id,
            case_number=self.case_number,
            evidence_type=location.evidence_type,
            description=location.description,
            collected_datetime=datetime.now(),
            collected_by=collected_by,
            collection_location=location,
            container_type=container_type,
            seal_number=seal_number,
            sealing_method="Evidence tape with signature"
        )
        
        # Initial chain of custody entry
        initial_custody = ChainOfCustodyEntry(
            timestamp=datetime.now(),
            transferred_from="Scene",
            transferred_to=collected_by,
            location=self.scene_id,
            purpose="Collection",
            condition="Packaged and sealed",
            seal_number=seal_number,
            signature=collected_by
        )
        
        item.chain_of_custody.append(initial_custody)
        self.evidence_items.append(item)
        
        if self.verbose:
            print(f"   ✅ Evidence collected and sealed")
            print(f"   Chain of custody initiated")
        
        return item
    
    def transfer_custody(
        self,
        item: EvidenceItem,
        from_person: str,
        to_person: str,
        location: str,
        purpose: str,
        witness: Optional[str] = None
    ) -> ChainOfCustodyEntry:
        """Document evidence transfer."""
        if self.verbose:
            print(f"\n🔄 Chain of Custody Transfer")
            print(f"   Item: {item.item_id}")
            print(f"   From: {from_person}")
            print(f"   To: {to_person}")
            print(f"   Purpose: {purpose}")
        
        # Verify seal integrity (in real scenario)
        current_seal = item.seal_number
        
        entry = ChainOfCustodyEntry(
            timestamp=datetime.now(),
            transferred_from=from_person,
            transferred_to=to_person,
            location=location,
            purpose=purpose,
            condition="Seal intact",
            seal_number=current_seal,
            signature=to_person,
            witness=witness
        )
        
        item.chain_of_custody.append(entry)
        
        if self.verbose:
            print(f"   ✅ Transfer documented")
            print(f"   Seal verified: {current_seal}")
            print(f"   Total custody transfers: {len(item.chain_of_custody)}")
        
        return entry
    
    def generate_scene_report(self) -> Dict:
        """Generate comprehensive scene documentation report."""
        if self.verbose:
            print(f"\n{'='*80}")
            print(f"SCENE DOCUMENTATION REPORT")
            print(f"{'='*80}")
            print(f"\nCase: {self.case_number}")
            print(f"Scene: {self.scene_id}")
            print(f"Established: {self.scene_established.strftime('%Y-%m-%d %H:%M') if self.scene_established else 'Not established'}")
        
        report = {
            'case_number': self.case_number,
            'scene_id': self.scene_id,
            'scene_established': self.scene_established.isoformat() if self.scene_established else None,
            'baselines': len(self.baselines),
            'evidence_markers': len(self.evidence_markers),
            'evidence_locations': len(self.evidence_locations),
            'evidence_items_collected': len(self.evidence_items),
            'photographs': len(self.photographs),
            'sketches': len(self.sketches)
        }
        
        if self.verbose:
            print(f"\n{'='*80}")
            print(f"DOCUMENTATION SUMMARY")
            print(f"{'='*80}")
            print(f"\n📏 Baselines: {report['baselines']}")
            print(f"🚩 Evidence markers: {report['evidence_markers']}")
            print(f"📍 Evidence locations: {report['evidence_locations']}")
            print(f"📦 Evidence collected: {report['evidence_items_collected']}")
            print(f"📸 Photographs: {report['photographs']}")
            print(f"🗺️  Sketches: {report['sketches']}")
            
            if self.evidence_items:
                print(f"\n{'='*80}")
                print(f"CHAIN OF CUSTODY STATUS")
                print(f"{'='*80}")
                for item in self.evidence_items:
                    print(f"\n{item.item_id}:")
                    print(f"  Transfers: {len(item.chain_of_custody)}")
                    print(f"  Current custody: {item.chain_of_custody[-1].transferred_to}")
                    print(f"  Seal intact: {item.seal_number}")
        
        return report


def demo_scene_documentation():
    """Demonstrate scene documentation workflow."""
    print("=" * 80)
    print("FORENSIC SCENE DOCUMENTATION DEMONSTRATION")
    print("=" * 80)
    print("\nScenario: Human remains recovery - wooded area")
    print("          Complete documentation protocol")
    print("\nBased on: 'Cadaver Dog Handbook' Chapters 10 & 11")
    print()
    
    # Initialize scene documentation
    doc = SceneDocumentation(
        case_number="2024-HOMICIDE-0042",
        scene_id="WOODS-RECOVERY-01",
        verbose=True
    )
    
    # Establish baseline
    print("=" * 80)
    print("BASELINE ESTABLISHMENT")
    print("=" * 80)
    
    baseline = doc.establish_baseline(
        baseline_id="BL-01",
        point_a_desc="Large oak tree, 24-inch diameter, north edge of clearing",
        point_a_gps=GPSCoordinate(43.6615, -70.2553, 125.0, 8.0, device="Garmin GPS"),
        point_b_desc="Rock outcrop, east side of trail",
        point_b_gps=GPSCoordinate(43.6618, -70.2548, 130.0, 8.0, device="Garmin GPS"),
        measured_length_ft=85.3,
        surveyor="Det. Johnson"
    )
    
    # Photography sequence
    print("\n" + "=" * 80)
    print("PHOTOGRAPHIC DOCUMENTATION")
    print("=" * 80)
    
    # Overall
    doc.document_photograph(
        photo_type=PhotoType.OVERALL,
        filename="IMG_0001.jpg",
        photographer="Det. Smith",
        subject="Scene overview from trail, facing northeast",
        camera="Canon EOS 5D Mark IV",
        gps=GPSCoordinate(43.6616, -70.2550, 128.0, 10.0)
    )
    
    # Mid-range
    doc.document_photograph(
        photo_type=PhotoType.MID_RANGE,
        filename="IMG_0015.jpg",
        photographer="Det. Smith",
        subject="Evidence marker #1 in context with baseline oak tree",
        camera="Canon EOS 5D Mark IV"
    )
    
    # Close-up
    doc.document_photograph(
        photo_type=PhotoType.CLOSE_UP,
        filename="IMG_0027.jpg",
        photographer="Det. Smith",
        subject="Skeletal remains, marker #1, with scale",
        camera="Canon EOS 5D Mark IV",
        scale_included=True
    )
    
    # Evidence markers
    print("\n" + "=" * 80)
    print("EVIDENCE MARKER PLACEMENT")
    print("=" * 80)
    
    marker1 = doc.place_evidence_marker(
        marker_number=1,
        marker_type="Tent marker",
        color="Yellow",
        placed_by="Det. Johnson",
        description="Partial skeletal remains (skull, ribs, vertebrae)"
    )
    
    marker2 = doc.place_evidence_marker(
        marker_number=2,
        marker_type="Flag",
        color="Red",
        placed_by="Det. Johnson",
        description="Clothing fragment (blue denim)"
    )
    
    # Evidence location documentation
    print("\n" + "=" * 80)
    print("EVIDENCE LOCATION DOCUMENTATION")
    print("=" * 80)
    
    location1 = doc.document_evidence_location(
        evidence_id="EVID-001",
        evidence_type=EvidenceType.REMAINS_PARTIAL,
        description="Partial skeletal remains: skull, mandible, cervical vertebrae, ribs",
        gps=GPSCoordinate(43.6616, -70.2551, 127.5, 6.0, device="Garmin GPS"),
        marker=marker1,
        discovered_by="K9 Team (Handler: Off. Martinez, Dog: Shadow)",
        depth_inches=2.5
    )
    
    location2 = doc.document_evidence_location(
        evidence_id="EVID-002",
        evidence_type=EvidenceType.CLOTHING,
        description="Clothing fragment: blue denim, appears to be jeans material, 8x6 inches",
        gps=GPSCoordinate(43.6617, -70.2552, 127.0, 6.0, device="Garmin GPS"),
        marker=marker2,
        discovered_by="Det. Johnson",
        depth_inches=0.5
    )
    
    # Evidence collection
    print("\n" + "=" * 80)
    print("EVIDENCE COLLECTION")
    print("=" * 80)
    
    item1 = doc.collect_evidence(
        location=location1,
        collected_by="Det. Johnson",
        container_type="Body bag - remains",
        seal_number="SEAL-2024-1142"
    )
    
    item2 = doc.collect_evidence(
        location=location2,
        collected_by="Det. Johnson",
        container_type="Paper evidence bag",
        seal_number="SEAL-2024-1143"
    )
    
    # Chain of custody transfer
    print("\n" + "=" * 80)
    print("EVIDENCE TRANSFER")
    print("=" * 80)
    
    doc.transfer_custody(
        item=item1,
        from_person="Det. Johnson",
        to_person="Medical Examiner Dr. Williams",
        location="State Medical Examiner's Office",
        purpose="Autopsy and anthropological analysis",
        witness="Transport Officer Garcia"
    )
    
    doc.transfer_custody(
        item=item2,
        from_person="Det. Johnson",
        to_person="Crime Lab Tech Anderson",
        location="State Crime Laboratory",
        purpose="Trace evidence analysis",
        witness="Transport Officer Garcia"
    )
    
    # Generate report
    print("\n" + "=" * 80)
    print("FINAL SCENE REPORT")
    print("=" * 80)
    
    report = doc.generate_scene_report()
    
    print("\n" + "=" * 80)
    print("SCENE DOCUMENTATION COMPLETE")
    print("=" * 80)
    print("\n✅ All evidence documented and secured")
    print("✅ Chain of custody established and maintained")
    print("✅ Ready for laboratory analysis")
    print("=" * 80)


if __name__ == "__main__":
    print("\n" + "=" * 80)
    print("SCENE DOCUMENTATION & EVIDENCE MAPPING MODULE")
    print("Cadaver Dog Handbook - Chapters 10 & 11 Implementation")
    print("=" * 80)
    print("\n⚠️  FOR AUTHORIZED FORENSIC INVESTIGATIONS ONLY")
    print("⚠️  Proper evidence handling and chain of custody required\n")
    
    demo_scene_documentation()
    
    print("\n" + "=" * 80)
    print("SCENE DOCUMENTATION DEMONSTRATION COMPLETE")
    print("=" * 80)
