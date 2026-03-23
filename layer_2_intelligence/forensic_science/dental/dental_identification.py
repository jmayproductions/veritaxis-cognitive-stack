"""
Dental Identification
=====================

Victim identification through dental records comparison and analysis.

Forensic dentistry is one of the most reliable methods of identification:
- Teeth are highly resistant to decomposition
- Dental work is unique to individuals
- Comprehensive dental records often exist
- Can identify victims when other methods fail

Usage:
    from core.intelligence.forensics.dental import DentalIdentificationEngine

    engine = DentalIdentificationEngine()
    match = engine.identify_victim(
        postmortem_record=victim_dental_chart,
        antemortem_database=dental_records_db
    )
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Tuple
import math

try:
    from ...base_module import BaseModule
except ImportError:
    class BaseModule:
        def __init__(self, config=None):
            self.config = config or {}


class ToothStatus(Enum):
    """Status of individual tooth."""
    PRESENT = "present"
    MISSING_ANTEMORTEM = "missing_antemortem"  # Lost before death
    MISSING_POSTMORTEM = "missing_postmortem"  # Lost after death
    IMPACTED = "impacted"
    UNERUPTED = "unerupted"
    CONGENITALLY_MISSING = "congenitally_missing"


class RestorationTy (Enum):
    """Types of dental restorations."""
    AMALGAM = "amalgam"  # Silver filling
    COMPOSITE = "composite"  # Tooth-colored filling
    GOLD = "gold"
    PORCELAIN = "porcelain"
    CROWN = "crown"
    BRIDGE = "bridge"
    IMPLANT = "implant"
    VENEER = "veneer"
    INLAY = "inlay"
    ONLAY = "onlay"
    ROOT_CANAL = "root_canal"


class ToothSurface(Enum):
    """Tooth surfaces."""
    MESIAL = "mesial"  # Toward midline
    DISTAL = "distal"  # Away from midline
    BUCCAL = "buccal"  # Cheek side
    LINGUAL = "lingual"  # Tongue side
    OCCLUSAL = "occlusal"  # Biting surface
    INCISAL = "incisal"  # Cutting edge (front teeth)


class DentalAbnormality(Enum):
    """Dental abnormalities and characteristics."""
    ROTATION = "rotation"
    DIASTEMA = "diastema"  # Gap between teeth
    MALPOSITION = "malposition"
    SUPERNUMERARY = "supernumerary"  # Extra tooth
    FRACTURE = "fracture"
    WEAR = "wear"
    ATTRITION = "attrition"
    EROSION = "erosion"
    HYPOPLASIA = "hypoplasia"  # Enamel defect
    CARIES = "caries"  # Decay
    ABSCESS = "abscess"


@dataclass
class DentalFeature:
    """A specific dental feature for identification."""
    tooth_number: int  # FDI notation (11-48)
    feature_type: str  # "restoration", "abnormality", "morphology"
    description: str
    surfaces: List[ToothSurface] = field(default_factory=list)
    restoration_type: Optional[RestorationType] = None
    abnormality_type: Optional[DentalAbnormality] = None
    distinctive: bool = False  # Highly unique feature
    confidence: float = 1.0  # 0-1


@dataclass
class ToothChart:
    """Complete dental chart (32 permanent teeth)."""
    # Quadrant 1 (Upper Right): 11-18
    # Quadrant 2 (Upper Left): 21-28
    # Quadrant 3 (Lower Left): 31-38
    # Quadrant 4 (Lower Right): 41-48
    
    teeth_status: Dict[int, ToothStatus] = field(default_factory=dict)
    features: List[DentalFeature] = field(default_factory=list)
    
    # Additional characteristics
    orthodontic_work: bool = False
    dentures: bool = False
    third_molars_present: List[int] = field(default_factory=list)  # Wisdom teeth
    
    notes: str = ""
    examiner: str = ""
    exam_date: Optional[datetime] = None


@dataclass
class DentalRecord:
    """Complete dental record for an individual."""
    record_id: str
    
    # Identity (if known)
    name: Optional[str] = None
    date_of_birth: Optional[datetime] = None
    sex: Optional[str] = None
    
    # Dental information
    dental_chart: ToothChart = field(default_factory=ToothChart)
    x_rays: List[str] = field(default_factory=list)  # Image file paths
    
    # Record metadata
    record_type: str = "antemortem"  # or "postmortem"
    dentist: Optional[str] = None
    last_visit: Optional[datetime] = None
    
    # Distinctive features for identification
    distinctive_features: List[DentalFeature] = field(default_factory=list)
    
    timestamp: datetime = field(default_factory=datetime.utcnow)


@dataclass
class IdentificationMatch:
    """Result of dental identification comparison."""
    postmortem_id: str
    antemortem_id: str
    
    # Match scores
    overall_score: float  # 0-1
    concordant_features: int  # Features that match
    discordant_features: int  # Features that don't match
    unexplained_features: int  # Features in one but not other
    
    # Detailed comparison
    matching_features: List[Tuple[DentalFeature, DentalFeature]]
    discrepancies: List[Tuple[str, str]]  # (feature, reason)
    
    # Identification conclusion
    identification_level: str  # "Positive", "Possible", "Insufficient", "Exclusion"
    confidence: float  # 0-1
    reasoning: List[str]
    
    timestamp: datetime = field(default_factory=datetime.utcnow)


class DentalIdentificationEngine(BaseModule):
    """
    Dental identification engine for victim identification.
    
    Uses dental records comparison following forensic dentistry standards:
    - Minimum of 12 concordant points for positive ID
    - No unexplained discordances
    - Distinctive features significantly increase confidence
    
    Identification Levels:
    1. Positive Identification: Sufficient unique concordances
    2. Possible Identification: Some concordances, needs more data
    3. Insufficient: Not enough data
    4. Exclusion: Unexplained discordances
    """

    # FDI tooth numbering system
    UPPER_RIGHT = list(range(11, 19))  # 11-18
    UPPER_LEFT = list(range(21, 29))   # 21-28
    LOWER_LEFT = list(range(31, 39))   # 31-38
    LOWER_RIGHT = list(range(41, 49))  # 41-48
    ALL_TEETH = UPPER_RIGHT + UPPER_LEFT + LOWER_LEFT + LOWER_RIGHT

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        
        # Database of antemortem records
        self.antemortem_database: Dict[str, DentalRecord] = {}
        
        # Identification results
        self.identifications: List[IdentificationMatch] = []
        
        # Statistics
        self.total_comparisons: int = 0
        self.positive_identifications: int = 0
        self.possible_identifications: int = 0
        self.exclusions: int = 0

    def add_antemortem_record(self, record: DentalRecord) -> None:
        """Add antemortem (before death) dental record to database."""
        record.record_type = "antemortem"
        self.antemortem_database[record.record_id] = record

    def identify_victim(
        self,
        postmortem_record: DentalRecord,
        candidate_records: Optional[List[DentalRecord]] = None,
    ) -> List[IdentificationMatch]:
        """
        Attempt to identify victim through dental record comparison.
        
        Args:
            postmortem_record: Dental record from deceased
            candidate_records: Specific records to compare (or all in database)
        
        Returns:
            List of matches sorted by confidence
        """
        if candidate_records is None:
            candidate_records = list(self.antemortem_database.values())
        
        matches = []
        
        for antemortem_record in candidate_records:
            self.total_comparisons += 1
            
            match = self._compare_records(
                postmortem_record,
                antemortem_record
            )
            
            matches.append(match)
            
            # Track statistics
            if match.identification_level == "Positive":
                self.positive_identifications += 1
            elif match.identification_level == "Possible":
                self.possible_identifications += 1
            elif match.identification_level == "Exclusion":
                self.exclusions += 1
        
        # Sort by confidence
        matches.sort(key=lambda x: x.confidence, reverse=True)
        
        self.identifications.extend(matches)
        
        return matches

    def _compare_records(
        self,
        postmortem: DentalRecord,
        antemortem: DentalRecord,
    ) -> IdentificationMatch:
        """Compare two dental records for identification."""
        
        concordant = 0
        discordant = 0
        unexplained = 0
        
        matching_features = []
        discrepancies = []
        reasoning = []
        
        pm_chart = postmortem.dental_chart
        am_chart = antemortem.dental_chart
        
        # 1. Compare tooth presence/absence
        for tooth_num in self.ALL_TEETH:
            pm_status = pm_chart.teeth_status.get(tooth_num, ToothStatus.PRESENT)
            am_status = am_chart.teeth_status.get(tooth_num, ToothStatus.PRESENT)
            
            # Concordant: Both present, both missing, or explained missing
            if pm_status == am_status:
                concordant += 1
            elif pm_status == ToothStatus.MISSING_POSTMORTEM:
                # Tooth lost after death - not a discordance
                pass
            elif am_status == ToothStatus.MISSING_ANTEMORTEM and pm_status == ToothStatus.MISSING_POSTMORTEM:
                # Both missing - concordant
                concordant += 1
            else:
                # Unexplained discordance
                discordant += 1
                discrepancies.append((
                    f"Tooth {tooth_num}",
                    f"PM: {pm_status.value}, AM: {am_status.value}"
                ))
        
        # 2. Compare dental features (restorations, abnormalities)
        pm_features_by_tooth = self._group_features_by_tooth(pm_chart.features)
        am_features_by_tooth = self._group_features_by_tooth(am_chart.features)
        
        all_teeth_with_features = set(pm_features_by_tooth.keys()) | set(am_features_by_tooth.keys())
        
        for tooth_num in all_teeth_with_features:
            pm_feats = pm_features_by_tooth.get(tooth_num, [])
            am_feats = am_features_by_tooth.get(tooth_num, [])
            
            # Compare features
            for pm_feat in pm_feats:
                # Look for matching feature in antemortem
                matched = False
                for am_feat in am_feats:
                    if self._features_match(pm_feat, am_feat):
                        concordant += 1
                        matching_features.append((pm_feat, am_feat))
                        matched = True
                        
                        if pm_feat.distinctive or am_feat.distinctive:
                            reasoning.append(
                                f"Distinctive feature match: {pm_feat.description} on tooth {tooth_num}"
                            )
                        break
                
                if not matched:
                    unexplained += 1
            
            # Check for features in AM not in PM
            for am_feat in am_feats:
                matched = any(self._features_match(pm_feat, am_feat) for pm_feat in pm_feats)
                if not matched:
                    # Feature in AM but not PM - could be lost postmortem
                    if am_feat.restoration_type:
                        # Restorations shouldn't disappear
                        discordant += 1
                        discrepancies.append((
                            f"Tooth {tooth_num}",
                            f"AM restoration {am_feat.restoration_type.value} not found in PM"
                        ))
        
        # 3. Calculate overall score
        total_features = concordant + discordant + unexplained
        if total_features > 0:
            overall_score = concordant / total_features
        else:
            overall_score = 0.0
        
        # 4. Determine identification level
        identification_level, confidence = self._determine_identification_level(
            concordant,
            discordant,
            unexplained,
            len(matching_features),
            postmortem,
            antemortem,
            reasoning
        )
        
        return IdentificationMatch(
            postmortem_id=postmortem.record_id,
            antemortem_id=antemortem.record_id,
            overall_score=overall_score,
            concordant_features=concordant,
            discordant_features=discordant,
            unexplained_features=unexplained,
            matching_features=matching_features,
            discrepancies=discrepancies,
            identification_level=identification_level,
            confidence=confidence,
            reasoning=reasoning,
        )

    def _group_features_by_tooth(
        self,
        features: List[DentalFeature]
    ) -> Dict[int, List[DentalFeature]]:
        """Group features by tooth number."""
        grouped = {}
        for feature in features:
            if feature.tooth_number not in grouped:
                grouped[feature.tooth_number] = []
            grouped[feature.tooth_number].append(feature)
        return grouped

    def _features_match(
        self,
        feature1: DentalFeature,
        feature2: DentalFeature,
    ) -> bool:
        """Check if two dental features match."""
        # Must be same tooth
        if feature1.tooth_number != feature2.tooth_number:
            return False
        
        # Must be same type
        if feature1.feature_type != feature2.feature_type:
            return False
        
        # For restorations
        if feature1.restoration_type and feature2.restoration_type:
            if feature1.restoration_type != feature2.restoration_type:
                return False
            
            # Check surfaces
            surfaces1 = set(feature1.surfaces)
            surfaces2 = set(feature2.surfaces)
            
            # At least 50% surface overlap
            if surfaces1 and surfaces2:
                overlap = len(surfaces1 & surfaces2)
                total = len(surfaces1 | surfaces2)
                if overlap / total < 0.5:
                    return False
        
        # For abnormalities
        if feature1.abnormality_type and feature2.abnormality_type:
            if feature1.abnormality_type != feature2.abnormality_type:
                return False
        
        return True

    def _determine_identification_level(
        self,
        concordant: int,
        discordant: int,
        unexplained: int,
        matching_features_count: int,
        postmortem: DentalRecord,
        antemortem: DentalRecord,
        reasoning: List[str],
    ) -> Tuple[str, float]:
        """
        Determine identification level and confidence.
        
        Standards:
        - Positive: >= 12 concordant points, no unexplained discordances
        - Possible: Some concordances, explainable discrepancies
        - Insufficient: Too few features to decide
        - Exclusion: Unexplained discordances
        """
        
        # Check for distinctive features
        distinctive_matches = sum(
            1 for feat in postmortem.dental_chart.features
            if feat.distinctive
        )
        
        # Exclusion criteria
        if discordant >= 3:
            reasoning.append(f"{discordant} unexplained discordances - EXCLUSION")
            return ("Exclusion", 0.95)
        
        if discordant > 0 and concordant < 6:
            reasoning.append("Discordances with insufficient concordances - EXCLUSION")
            return ("Exclusion", 0.85)
        
        # Positive identification criteria
        if concordant >= 12 and discordant == 0:
            reasoning.append(f"{concordant} concordant points with no discordances - POSITIVE ID")
            confidence = min(0.98, 0.8 + (concordant - 12) * 0.01)
            return ("Positive", confidence)
        
        # Distinctive features can lower threshold
        if distinctive_matches >= 3 and concordant >= 8 and discordant == 0:
            reasoning.append(f"{distinctive_matches} distinctive features - POSITIVE ID")
            return ("Positive", 0.95)
        
        # Possible identification criteria
        if concordant >= 6 and concordant > discordant * 3:
            reasoning.append(f"{concordant} concordances suggest possible match")
            confidence = 0.5 + (concordant / 20) * 0.3
            return ("Possible", min(0.79, confidence))
        
        # Insufficient data
        if concordant + discordant < 6:
            reasoning.append("Insufficient dental data for identification")
            return ("Insufficient", 0.2)
        
        # Default to possible with low confidence
        return ("Possible", 0.4)

    def create_dental_chart_from_description(
        self,
        description: str,
        record_id: str,
    ) -> DentalRecord:
        """Create dental chart from textual description."""
        # This would parse dental notation
        # For now, return empty chart
        chart = ToothChart()
        record = DentalRecord(
            record_id=record_id,
            dental_chart=chart,
            notes=description
        )
        return record

    def get_statistics(self) -> Dict[str, Any]:
        """Get identification statistics."""
        if self.total_comparisons > 0:
            positive_rate = self.positive_identifications / self.total_comparisons
            possible_rate = self.possible_identifications / self.total_comparisons
            exclusion_rate = self.exclusions / self.total_comparisons
        else:
            positive_rate = possible_rate = exclusion_rate = 0.0
        
        return {
            "total_comparisons": self.total_comparisons,
            "positive_identifications": self.positive_identifications,
            "possible_identifications": self.possible_identifications,
            "exclusions": self.exclusions,
            "positive_rate": positive_rate,
            "possible_rate": possible_rate,
            "exclusion_rate": exclusion_rate,
            "database_size": len(self.antemortem_database),
        }


# Example usage
if __name__ == "__main__":
    print("=== DENTAL IDENTIFICATION ENGINE DEMO ===\n")
    
    engine = DentalIdentificationEngine()
    
    # Create antemortem record (missing person's dental records)
    am_chart = ToothChart()
    am_chart.teeth_status = {
        11: ToothStatus.PRESENT,
        12: ToothStatus.PRESENT,
        16: ToothStatus.MISSING_ANTEMORTEM,  # Extracted
        21: ToothStatus.PRESENT,
        22: ToothStatus.PRESENT,
        26: ToothStatus.PRESENT,
        31: ToothStatus.PRESENT,
        36: ToothStatus.PRESENT,
        46: ToothStatus.PRESENT,
    }
    
    am_chart.features = [
        DentalFeature(
            tooth_number=11,
            feature_type="restoration",
            description="Mesial composite restoration",
            surfaces=[ToothSurface.MESIAL],
            restoration_type=RestorationTy.COMPOSITE,
            distinctive=False
        ),
        DentalFeature(
            tooth_number=36,
            feature_type="restoration",
            description="Large amalgam MOD",
            surfaces=[ToothSurface.MESIAL, ToothSurface.OCCLUSAL, ToothSurface.DISTAL],
            restoration_type=RestorationTy.AMALGAM,
            distinctive=True
        ),
        DentalFeature(
            tooth_number=46,
            feature_type="restoration",
            description="Gold crown",
            restoration_type=RestorationTy.CROWN,
            distinctive=True
        ),
    ]
    
    am_record = DentalRecord(
        record_id="AM_001",
        name="John Doe",
        dental_chart=am_chart,
        record_type="antemortem",
        dentist="Dr. Smith"
    )
    
    engine.add_antemortem_record(am_record)
    
    # Create postmortem record (victim's dental examination)
    pm_chart = ToothChart()
    pm_chart.teeth_status = {
        11: ToothStatus.PRESENT,
        12: ToothStatus.PRESENT,
        16: ToothStatus.MISSING_POSTMORTEM,  # Lost in trauma
        21: ToothStatus.PRESENT,
        22: ToothStatus.PRESENT,
        26: ToothStatus.PRESENT,
        31: ToothStatus.PRESENT,
        36: ToothStatus.PRESENT,
        46: ToothStatus.PRESENT,
    }
    
    pm_chart.features = [
        DentalFeature(
            tooth_number=11,
            feature_type="restoration",
            description="Mesial composite",
            surfaces=[ToothSurface.MESIAL],
            restoration_type=RestorationTy.COMPOSITE,
        ),
        DentalFeature(
            tooth_number=36,
            feature_type="restoration",
            description="Large amalgam filling",
            surfaces=[ToothSurface.MESIAL, ToothSurface.OCCLUSAL, ToothSurface.DISTAL],
            restoration_type=RestorationTy.AMALGAM,
            distinctive=True
        ),
        DentalFeature(
            tooth_number=46,
            feature_type="restoration",
            description="Crown (gold)",
            restoration_type=RestorationTy.CROWN,
            distinctive=True
        ),
    ]
    
    pm_record = DentalRecord(
        record_id="PM_001",
        dental_chart=pm_chart,
        record_type="postmortem"
    )
    pm_chart.examiner = "Dr. Johnson"
    
    # Perform identification
    print("=== IDENTIFICATION COMPARISON ===")
    matches = engine.identify_victim(pm_record)
    
    if matches:
        match = matches[0]
        print(f"\nComparison: PM {match.postmortem_id} vs AM {match.antemortem_id}")
        print(f"Identification Level: {match.identification_level}")
        print(f"Confidence: {match.confidence:.1%}")
        print(f"Overall Score: {match.overall_score:.2f}")
        print(f"\nConcordant Features: {match.concordant_features}")
        print(f"Discordant Features: {match.discordant_features}")
        print(f"Unexplained Features: {match.unexplained_features}")
        
        print(f"\nMatching Features: {len(match.matching_features)}")
        for pm_feat, am_feat in match.matching_features[:3]:
            print(f"  - Tooth {pm_feat.tooth_number}: {pm_feat.description}")
        
        print(f"\nReasoning:")
        for reason in match.reasoning:
            print(f"  - {reason}")
        
        if match.discrepancies:
            print(f"\nDiscrepancies:")
            for feature, reason in match.discrepancies:
                print(f"  - {feature}: {reason}")
    
    # Statistics
    print("\n=== STATISTICS ===")
    stats = engine.get_statistics()
    print(f"Total Comparisons: {stats['total_comparisons']}")
    print(f"Positive IDs: {stats['positive_identifications']}")
    print(f"Positive Rate: {stats['positive_rate']:.1%}")
    print(f"Database Size: {stats['database_size']} records")
