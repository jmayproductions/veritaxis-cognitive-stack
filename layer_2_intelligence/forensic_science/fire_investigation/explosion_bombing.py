"""
Explosion and Bombing Investigation Module
===========================================

Post-blast scene investigation, explosive residue analysis, blast pattern
interpretation, and IED examination based on NIJ guidelines and ATF standards.

Author: Veritaxis Framework
Date: November 2, 2025
"""

import math
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Dict, List, Optional, Set, Any, Tuple
from uuid import uuid4


class ExplosionType(Enum):
    """Types of explosions"""
    HIGH_EXPLOSIVE = "high_explosive"  # TNT, C4, dynamite
    LOW_EXPLOSIVE = "low_explosive"  # Gunpowder, smokeless powder
    MECHANICAL = "mechanical"  # Pressure vessel rupture
    VAPOR_CLOUD = "vapor_cloud"  # Gas explosion
    DUST = "dust"  # Grain, coal dust
    BLEVE = "bleve"  # Boiling liquid expanding vapor explosion
    UNDETERMINED = "undetermined"


class ExplosiveMaterial(Enum):
    """Common explosive materials"""
    TNT = "tnt"
    C4 = "c4"
    DYNAMITE = "dynamite"
    ANFO = "anfo"  # Ammonium nitrate/fuel oil
    PETN = "petn"
    RDX = "rdx"
    BLACK_POWDER = "black_powder"
    SMOKELESS_POWDER = "smokeless_powder"
    IMPROVISED = "improvised"
    COMMERCIAL = "commercial"
    MILITARY = "military"
    UNKNOWN = "unknown"


class BlastEffect(Enum):
    """Blast damage effects"""
    CRATER = "crater"
    FRAGMENTATION = "fragmentation"
    PRESSURE_DAMAGE = "pressure_damage"
    THERMAL_DAMAGE = "thermal_damage"
    STRUCTURAL_COLLAPSE = "structural_collapse"
    GLASS_BREAKAGE = "glass_breakage"
    DISPLACEMENT = "displacement"


class IEDComponent(Enum):
    """IED component types"""
    POWER_SOURCE = "power_source"
    INITIATOR = "initiator"
    SWITCH = "switch"
    TIMER = "timer"
    EXPLOSIVE_CHARGE = "explosive_charge"
    CONTAINER = "container"
    SHRAPNEL = "shrapnel"
    DETONATOR = "detonator"


@dataclass
class BlastSeat:
    """Seat (epicenter) of explosion"""
    seat_id: str = field(default_factory=lambda: str(uuid4()))
    location: str = ""
    x_coordinate: float = 0.0
    y_coordinate: float = 0.0
    z_coordinate: float = 0.0  # Height above ground
    
    # Crater characteristics
    crater_present: bool = False
    crater_diameter: float = 0.0  # meters
    crater_depth: float = 0.0  # meters
    crater_shape: str = ""  # Circular, irregular, etc.
    
    # Evidence
    residue_present: bool = False
    fragmentation_pattern: str = ""
    pressure_indicators: List[str] = field(default_factory=list)
    
    confidence: float = 0.0  # 0.0-1.0
    supporting_evidence: List[str] = field(default_factory=list)


@dataclass
class BlastPattern:
    """Blast damage pattern"""
    pattern_type: BlastEffect
    location: str = ""
    description: str = ""
    distance_from_seat: float = 0.0  # meters
    severity: int = 0  # 1-5 scale
    direction: str = ""  # Direction of force
    measurements: Dict[str, float] = field(default_factory=dict)
    photo_ids: List[str] = field(default_factory=list)


@dataclass
class ExplosiveResidue:
    """Explosive residue sample"""
    sample_id: str = field(default_factory=lambda: str(uuid4()))
    collection_location: str = ""
    substrate: str = ""  # Soil, concrete, metal, etc.
    
    # Analysis
    explosive_detected: bool = False
    explosive_type: ExplosiveMaterial = ExplosiveMaterial.UNKNOWN
    concentration: str = ""  # Trace, low, moderate, high
    
    # Lab results
    lab_method: str = ""  # IMS, GC-MS, etc.
    lab_report_id: str = ""
    analysis_date: Optional[datetime] = None
    
    findings: List[str] = field(default_factory=list)


@dataclass
class IEDAnalysis:
    """Improvised Explosive Device analysis"""
    device_id: str = field(default_factory=lambda: str(uuid4()))
    device_type: str = ""  # Pipe bomb, vehicle bomb, etc.
    
    # Components
    power_source: str = ""  # Battery, electrical outlet
    initiator_type: str = ""  # Blasting cap, bridge wire
    switch_mechanism: str = ""  # Timed, remote, victim-activated
    explosive_main_charge: str = ""
    container_type: str = ""
    
    # Sophistication
    sophistication_level: str = "LOW"  # LOW, MODERATE, HIGH
    commercial_components: List[str] = field(default_factory=list)
    improvised_components: List[str] = field(default_factory=list)
    
    # Signature
    signature_characteristics: List[str] = field(default_factory=list)
    similar_devices: List[str] = field(default_factory=list)


class ExplosionSceneAnalyzer:
    """Analyze explosion and bombing scenes"""
    
    def __init__(self, case_number: str):
        self.case_number = case_number
        self.blast_seats: List[BlastSeat] = []
        self.blast_patterns: List[BlastPattern] = []
        self.residue_samples: List[ExplosiveResidue] = []
        self.fragments: List[Dict[str, Any]] = []
        
    def identify_blast_seat(
        self,
        location: str,
        crater_diameter: float = 0.0,
        crater_depth: float = 0.0
    ) -> BlastSeat:
        """Identify seat of explosion"""
        seat = BlastSeat(
            location=location,
            crater_present=crater_diameter > 0 or crater_depth > 0,
            crater_diameter=crater_diameter,
            crater_depth=crater_depth
        )
        
        # Assess confidence based on crater presence
        if seat.crater_present:
            seat.confidence = 0.9
            seat.supporting_evidence.append("Crater present at location")
        else:
            seat.confidence = 0.6
        
        self.blast_seats.append(seat)
        return seat
    
    def analyze_crater(
        self,
        seat: BlastSeat,
        soil_type: str = "unknown"
    ) -> Dict[str, Any]:
        """Analyze blast crater characteristics"""
        if not seat.crater_present:
            return {"crater_present": False}
        
        # Estimate explosive weight (simplified)
        # Crater diameter correlates with explosive weight
        diameter_m = seat.crater_diameter
        depth_m = seat.crater_depth
        
        # Rough estimate: TNT equivalent in kg
        # Based on empirical formulas (simplified)
        if diameter_m > 0:
            estimated_tnt_kg = (diameter_m ** 3) / 10
        else:
            estimated_tnt_kg = 0
        
        return {
            "crater_present": True,
            "diameter_m": diameter_m,
            "depth_m": depth_m,
            "estimated_tnt_kg": round(estimated_tnt_kg, 2),
            "soil_type": soil_type,
            "crater_shape": seat.crater_shape
        }
    
    def add_blast_pattern(
        self,
        pattern_type: BlastEffect,
        location: str,
        distance_from_seat: float,
        severity: int
    ) -> BlastPattern:
        """Document blast damage pattern"""
        pattern = BlastPattern(
            pattern_type=pattern_type,
            location=location,
            distance_from_seat=distance_from_seat,
            severity=severity
        )
        
        self.blast_patterns.append(pattern)
        return pattern
    
    def collect_residue_sample(
        self,
        location: str,
        substrate: str
    ) -> ExplosiveResidue:
        """Collect explosive residue sample"""
        sample = ExplosiveResidue(
            collection_location=location,
            substrate=substrate
        )
        
        self.residue_samples.append(sample)
        return sample
    
    def calculate_blast_radius(
        self,
        tnt_equivalent_kg: float,
        overpressure_psi: float = 5.0
    ) -> float:
        """Calculate blast radius for given overpressure"""
        # Simplified Hopkinson-Cranz scaling law
        # R = scaled distance × (W^(1/3))
        # For 5 psi overpressure, scaled distance ≈ 4.5 ft/lb^(1/3)
        
        tnt_lbs = tnt_equivalent_kg * 2.20462
        scaled_distance = 4.5  # for 5 psi
        
        if overpressure_psi > 5.0:
            scaled_distance = 4.5 * (5.0 / overpressure_psi) ** 0.5
        
        radius_ft = scaled_distance * (tnt_lbs ** (1/3))
        radius_m = radius_ft * 0.3048
        
        return radius_m
    
    def assess_explosion_type(self) -> ExplosionType:
        """Determine explosion type from evidence"""
        # Check for high explosive indicators
        high_exp_indicators = 0
        
        for seat in self.blast_seats:
            if seat.crater_present:
                high_exp_indicators += 1
        
        for pattern in self.blast_patterns:
            if pattern.pattern_type == BlastEffect.FRAGMENTATION:
                high_exp_indicators += 1
        
        # Check residue
        for residue in self.residue_samples:
            if residue.explosive_detected:
                if residue.explosive_type in [
                    ExplosiveMaterial.TNT,
                    ExplosiveMaterial.C4,
                    ExplosiveMaterial.DYNAMITE
                ]:
                    return ExplosionType.HIGH_EXPLOSIVE
                elif residue.explosive_type in [
                    ExplosiveMaterial.BLACK_POWDER,
                    ExplosiveMaterial.SMOKELESS_POWDER
                ]:
                    return ExplosionType.LOW_EXPLOSIVE
        
        # Default based on indicators
        if high_exp_indicators >= 2:
            return ExplosionType.HIGH_EXPLOSIVE
        else:
            return ExplosionType.UNDETERMINED


class FragmentationAnalyzer:
    """Analyze fragmentation patterns"""
    
    def __init__(self):
        self.fragments: List[Dict[str, Any]] = []
        
    def add_fragment(
        self,
        fragment_id: str,
        material: str,
        weight: float,  # grams
        distance_from_seat: float,  # meters
        direction: str = ""
    ) -> None:
        """Document recovered fragment"""
        fragment = {
            "id": fragment_id,
            "material": material,
            "weight_g": weight,
            "distance_m": distance_from_seat,
            "direction": direction,
            "velocity_estimate": 0.0
        }
        
        self.fragments.append(fragment)
    
    def analyze_fragment_pattern(self) -> Dict[str, Any]:
        """Analyze overall fragmentation pattern"""
        if not self.fragments:
            return {"fragments_found": 0}
        
        # Calculate statistics
        distances = [f["distance_m"] for f in self.fragments]
        max_distance = max(distances) if distances else 0
        avg_distance = sum(distances) / len(distances) if distances else 0
        
        # Classify pattern
        if max_distance > 100:
            pattern = "WIDE_DISPERSAL"
        elif max_distance > 50:
            pattern = "MODERATE_DISPERSAL"
        else:
            pattern = "LIMITED_DISPERSAL"
        
        return {
            "fragments_found": len(self.fragments),
            "max_distance_m": max_distance,
            "avg_distance_m": avg_distance,
            "dispersal_pattern": pattern,
            "materials": list(set(f["material"] for f in self.fragments))
        }
    
    def estimate_fragment_velocity(
        self,
        fragment_weight_g: float,
        distance_m: float,
        height_m: float = 1.0
    ) -> float:
        """Estimate initial fragment velocity (simplified)"""
        # Simplified ballistics calculation
        # Assumes 45-degree launch angle for maximum range
        g = 9.81  # gravity m/s²
        
        # Range equation: R = v² sin(2θ) / g
        # For θ = 45°, sin(2θ) = 1
        velocity_ms = math.sqrt(distance_m * g)
        
        return velocity_ms


class IEDExaminer:
    """Examine and analyze IEDs"""
    
    def __init__(self):
        self.devices: List[IEDAnalysis] = []
        
    def analyze_device(
        self,
        device_type: str,
        components_found: List[str]
    ) -> IEDAnalysis:
        """Analyze IED construction"""
        device = IEDAnalysis(device_type=device_type)
        
        # Categorize components
        for component in components_found:
            comp_lower = component.lower()
            
            if any(word in comp_lower for word in ["battery", "power", "electrical"]):
                device.power_source = component
            elif any(word in comp_lower for word in ["detonator", "blasting cap", "initiator"]):
                device.initiator_type = component
            elif any(word in comp_lower for word in ["timer", "clock", "delay"]):
                device.switch_mechanism = "Timed"
            elif any(word in comp_lower for word in ["explosive", "charge", "powder"]):
                device.explosive_main_charge = component
            elif any(word in comp_lower for word in ["pipe", "container", "vessel"]):
                device.container_type = component
        
        # Assess sophistication
        sophistication_score = 0
        
        if device.switch_mechanism in ["Timed", "Remote control"]:
            sophistication_score += 2
        if "military" in str(device.explosive_main_charge).lower():
            sophistication_score += 2
        if any("commercial" in c.lower() for c in components_found):
            sophistication_score += 1
        
        if sophistication_score >= 4:
            device.sophistication_level = "HIGH"
        elif sophistication_score >= 2:
            device.sophistication_level = "MODERATE"
        else:
            device.sophistication_level = "LOW"
        
        self.devices.append(device)
        return device
    
    def identify_device_signature(
        self,
        device: IEDAnalysis,
        known_signatures: List[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Identify unique device characteristics"""
        signature = {
            "container": device.container_type,
            "initiator": device.initiator_type,
            "switch": device.switch_mechanism,
            "explosive": device.explosive_main_charge,
            "sophistication": device.sophistication_level
        }
        
        # Compare to known signatures
        matches = []
        if known_signatures:
            for known in known_signatures:
                match_score = sum(
                    1 for key in signature
                    if signature[key] == known.get(key)
                )
                if match_score >= 3:
                    matches.append(known)
        
        return {
            "signature": signature,
            "potential_matches": len(matches),
            "unique_characteristics": device.signature_characteristics
        }


class PostBlastInvestigation:
    """Complete post-blast investigation"""
    
    def __init__(self, case_number: str, location: str):
        self.case_number = case_number
        self.location = location
        self.scene_analyzer = ExplosionSceneAnalyzer(case_number)
        self.fragmentation_analyzer = FragmentationAnalyzer()
        self.ied_examiner = IEDExaminer()
        
        # Investigation details
        self.explosion_time: Optional[datetime] = None
        self.explosion_type: ExplosionType = ExplosionType.UNDETERMINED
        self.casualties: int = 0
        self.property_damage: float = 0.0
        
        # Findings
        self.findings: List[str] = []
        self.evidence_collected: List[str] = []
    
    def conduct_scene_assessment(
        self,
        blast_seat_location: str,
        crater_diameter: float = 0.0
    ) -> Dict[str, Any]:
        """Conduct initial scene assessment"""
        # Identify blast seat
        seat = self.scene_analyzer.identify_blast_seat(
            location=blast_seat_location,
            crater_diameter=crater_diameter
        )
        
        # Analyze crater if present
        crater_analysis = self.scene_analyzer.analyze_crater(seat)
        
        # Estimate blast radius
        if crater_analysis.get("estimated_tnt_kg", 0) > 0:
            tnt_kg = crater_analysis["estimated_tnt_kg"]
            blast_radius_5psi = self.scene_analyzer.calculate_blast_radius(tnt_kg, 5.0)
            blast_radius_1psi = self.scene_analyzer.calculate_blast_radius(tnt_kg, 1.0)
        else:
            blast_radius_5psi = 0
            blast_radius_1psi = 0
        
        return {
            "blast_seat": seat,
            "crater_analysis": crater_analysis,
            "blast_radius_5psi_m": round(blast_radius_5psi, 2),
            "blast_radius_1psi_m": round(blast_radius_1psi, 2),
            "search_area_recommended_m": round(blast_radius_1psi * 2, 2)
        }
    
    def determine_explosion_cause(self) -> Dict[str, Any]:
        """Determine cause of explosion"""
        explosion_type = self.scene_analyzer.assess_explosion_type()
        self.explosion_type = explosion_type
        
        # Check for IED indicators
        ied_indicators = len(self.ied_examiner.devices) > 0
        
        # Determine classification
        if ied_indicators:
            classification = "CRIMINAL - IED"
        elif explosion_type == ExplosionType.HIGH_EXPLOSIVE:
            classification = "POSSIBLY CRIMINAL - High Explosive"
        elif explosion_type == ExplosionType.MECHANICAL:
            classification = "ACCIDENTAL - Mechanical Failure"
        elif explosion_type == ExplosionType.VAPOR_CLOUD:
            classification = "ACCIDENTAL - Gas Explosion"
        else:
            classification = "UNDETERMINED"
        
        return {
            "explosion_type": explosion_type.value,
            "classification": classification,
            "ied_present": ied_indicators,
            "residue_samples": len(self.scene_analyzer.residue_samples),
            "fragments_recovered": len(self.fragmentation_analyzer.fragments)
        }
    
    def generate_investigation_summary(self) -> Dict[str, Any]:
        """Generate comprehensive investigation summary"""
        return {
            "case_number": self.case_number,
            "location": self.location,
            "explosion_time": self.explosion_time,
            "explosion_type": self.explosion_type.value,
            "blast_seats_identified": len(self.scene_analyzer.blast_seats),
            "blast_patterns_documented": len(self.scene_analyzer.blast_patterns),
            "residue_samples_collected": len(self.scene_analyzer.residue_samples),
            "fragments_recovered": len(self.fragmentation_analyzer.fragments),
            "ieds_analyzed": len(self.ied_examiner.devices),
            "casualties": self.casualties,
            "property_damage": self.property_damage,
            "findings_count": len(self.findings),
            "evidence_items": len(self.evidence_collected)
        }
