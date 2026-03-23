"""
Electrical and Mechanical Analysis Module
==========================================

Electrical system failure analysis, appliance examination,
HVAC analysis, and wiring inspection for fire cause determination.

Author: Veritaxis Framework
Date: November 2, 2025
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Dict, List, Optional, Any
from uuid import uuid4


class FailureMode(Enum):
    """Electrical failure modes"""
    SHORT_CIRCUIT = "short_circuit"
    OVERLOAD = "overload"
    ARCING = "arcing"
    GROUND_FAULT = "ground_fault"
    INSULATION_FAILURE = "insulation_failure"
    LOOSE_CONNECTION = "loose_connection"
    OVERCURRENT = "overcurrent"
    NO_FAILURE = "no_failure"
    UNDETERMINED = "undetermined"


class WiringType(Enum):
    """Types of electrical wiring"""
    MODERN_ROMEX = "modern_romex"  # NM cable
    ALUMINUM = "aluminum"
    KNOB_AND_TUBE = "knob_and_tube"
    BX_ARMORED = "bx_armored_cable"
    CONDUIT = "conduit"
    EXTENSION_CORD = "extension_cord"


class ApplianceType(Enum):
    """Common appliances"""
    REFRIGERATOR = "refrigerator"
    STOVE_RANGE = "stove_range"
    DISHWASHER = "dishwasher"
    WASHER_DRYER = "washer_dryer"
    WATER_HEATER = "water_heater"
    FURNACE = "furnace"
    AIR_CONDITIONER = "air_conditioner"
    SPACE_HEATER = "space_heater"
    MICROWAVE = "microwave"
    TELEVISION = "television"
    COMPUTER = "computer"
    OTHER = "other"


@dataclass
class ElectricalComponent:
    """Electrical component"""
    component_id: str = field(default_factory=lambda: str(uuid4()))
    component_type: str = ""
    location: str = ""
    manufacturer: str = ""
    model_number: str = ""
    rating: str = ""  # Voltage, amperage, etc.
    
    # Condition
    fire_damage: int = 0  # 1-5 scale
    arcing_observed: bool = False
    melting_observed: bool = False
    short_circuit_indicators: bool = False
    
    # Analysis
    failure_mode: FailureMode = FailureMode.UNDETERMINED
    cause_of_fire: bool = False
    
    observations: List[str] = field(default_factory=list)
    test_results: Dict[str, Any] = field(default_factory=dict)
    
    photo_ids: List[str] = field(default_factory=list)


@dataclass
class WiringSegment:
    """Electrical wiring segment"""
    wiring_type: WiringType
    segment_id: str = field(default_factory=lambda: str(uuid4()))
    location: str = ""
    circuit: str = ""
    wire_gauge: str = ""  # 14 AWG, 12 AWG, etc.
    
    # Condition
    insulation_condition: str = ""  # Good, degraded, missing
    connection_quality: str = ""  # Tight, loose, corroded
    overheating_evidence: bool = False
    arcing_damage: bool = False
    
    # Testing
    continuity_test: bool = False
    resistance_reading: Optional[float] = None
    
    failure_indicators: List[str] = field(default_factory=list)


class ElectricalFailureAnalyzer:
    """Analyze electrical failures"""
    
    def __init__(self):
        self.components: Dict[str, ElectricalComponent] = {}
        self.wiring_segments: Dict[str, WiringSegment] = {}
        self.findings: List[str] = []
        
    def examine_component(
        self,
        component_type: str,
        location: str,
        fire_damage: int
    ) -> ElectricalComponent:
        """Examine electrical component"""
        component = ElectricalComponent(
            component_type=component_type,
            location=location,
            fire_damage=fire_damage
        )
        
        self.components[component.component_id] = component
        return component
    
    def examine_wiring(
        self,
        wiring_type: WiringType,
        location: str,
        circuit: str,
        wire_gauge: str
    ) -> WiringSegment:
        """Examine wiring segment"""
        segment = WiringSegment(
            wiring_type=wiring_type,
            location=location,
            circuit=circuit,
            wire_gauge=wire_gauge
        )
        
        self.wiring_segments[segment.segment_id] = segment
        return segment
    
    def analyze_arcing(
        self,
        component_id: str,
        bead_size: float,  # millimeters
        bead_location: str,
        multiple_beads: bool = False
    ) -> Dict[str, Any]:
        """Analyze electrical arcing"""
        if component_id not in self.components:
            return {}
        
        component = self.components[component_id]
        component.arcing_observed = True
        
        # Determine if arcing caused fire or resulted from fire
        analysis = {
            "arcing_confirmed": True,
            "bead_size_mm": bead_size,
            "multiple_beads": multiple_beads,
            "arc_type": "",
            "likely_cause": False
        }
        
        # Larger beads suggest cause rather than result
        if bead_size > 3.0:
            analysis["arc_type"] = "PRIMARY"
            analysis["likely_cause"] = True
            component.failure_mode = FailureMode.ARCING
            component.cause_of_fire = True
        else:
            analysis["arc_type"] = "SECONDARY"
            analysis["likely_cause"] = False
        
        component.observations.append(
            f"Arcing: {bead_size}mm bead at {bead_location}"
        )
        
        return analysis
    
    def analyze_short_circuit(
        self,
        component_id: str,
        melting_pattern: str,
        fault_location: str
    ) -> Dict[str, Any]:
        """Analyze short circuit"""
        if component_id not in self.components:
            return {}
        
        component = self.components[component_id]
        component.short_circuit_indicators = True
        component.failure_mode = FailureMode.SHORT_CIRCUIT
        
        analysis = {
            "short_circuit_confirmed": True,
            "melting_pattern": melting_pattern,
            "fault_location": fault_location,
            "recommendations": []
        }
        
        # Check for overcurrent protection
        analysis["recommendations"].append("Verify circuit breaker operation")
        analysis["recommendations"].append("Check wire gauge vs. circuit rating")
        
        component.observations.append(
            f"Short circuit: {melting_pattern} at {fault_location}"
        )
        
        return analysis
    
    def check_aluminum_wiring(
        self,
        segment_id: str,
        connection_type: str
    ) -> Dict[str, Any]:
        """Check aluminum wiring hazards"""
        if segment_id not in self.wiring_segments:
            return {}
        
        segment = self.wiring_segments[segment_id]
        
        if segment.wiring_type != WiringType.ALUMINUM:
            return {"aluminum_wiring": False}
        
        hazards = []
        
        # Aluminum wiring hazards
        if connection_type.lower() not in ["co/alr", "copper pigtail"]:
            hazards.append("Incompatible connection device")
        
        if segment.connection_quality == "loose":
            hazards.append("Loose connections - oxidation risk")
        
        if segment.overheating_evidence:
            hazards.append("Overheating evidence - thermal expansion")
        
        return {
            "aluminum_wiring": True,
            "hazards_identified": hazards,
            "risk_level": "HIGH" if len(hazards) >= 2 else "MODERATE"
        }
    
    def check_knob_and_tube(
        self,
        segment_id: str,
        insulation_condition: str
    ) -> Dict[str, Any]:
        """Check knob-and-tube wiring"""
        if segment_id not in self.wiring_segments:
            return {}
        
        segment = self.wiring_segments[segment_id]
        
        if segment.wiring_type != WiringType.KNOB_AND_TUBE:
            return {"knob_and_tube": False}
        
        issues = []
        
        # Knob-and-tube issues
        if insulation_condition in ["degraded", "missing"]:
            issues.append("Degraded insulation")
        
        issues.append("Outdated wiring system")
        issues.append("No ground wire")
        
        return {
            "knob_and_tube": True,
            "issues_identified": issues,
            "recommendation": "Replace with modern wiring"
        }
    
    def calculate_overload(
        self,
        circuit_rating: float,  # Amps
        connected_load: float,  # Amps
        duration: str = "unknown"
    ) -> Dict[str, Any]:
        """Calculate circuit overload"""
        overload_percentage = (connected_load / circuit_rating * 100) if circuit_rating > 0 else 0
        
        overloaded = connected_load > circuit_rating
        
        return {
            "circuit_rating_amps": circuit_rating,
            "connected_load_amps": connected_load,
            "overload_percentage": overload_percentage,
            "overloaded": overloaded,
            "severity": "CRITICAL" if overload_percentage > 150 else "MODERATE" if overload_percentage > 100 else "NORMAL",
            "duration": duration
        }


class ApplianceAnalyzer:
    """Analyze appliances for fire cause"""
    
    def __init__(self):
        self.appliances: List[Dict[str, Any]] = []
        
    def examine_appliance(
        self,
        appliance_type: ApplianceType,
        manufacturer: str,
        model: str,
        location: str
    ) -> Dict[str, Any]:
        """Examine appliance"""
        appliance = {
            "id": str(uuid4()),
            "type": appliance_type,
            "manufacturer": manufacturer,
            "model": model,
            "location": location,
            "power_on_at_ignition": False,
            "failure_found": False,
            "failure_type": "",
            "observations": []
        }
        
        self.appliances.append(appliance)
        return appliance
    
    def check_heating_element(
        self,
        appliance_id: str,
        element_condition: str,
        nearby_combustibles: bool
    ) -> Dict[str, Any]:
        """Check heating element"""
        appliance = next((a for a in self.appliances if a["id"] == appliance_id), None)
        
        if not appliance:
            return {}
        
        analysis = {
            "element_condition": element_condition,
            "nearby_combustibles": nearby_combustibles,
            "fire_risk": "UNKNOWN"
        }
        
        if element_condition in ["damaged", "exposed"] and nearby_combustibles:
            analysis["fire_risk"] = "HIGH"
            appliance["failure_found"] = True
            appliance["failure_type"] = "Heating element ignition"
        
        return analysis
    
    def check_thermostat(
        self,
        appliance_id: str,
        cycling_properly: bool,
        stuck_position: Optional[str] = None
    ) -> Dict[str, Any]:
        """Check thermostat operation"""
        appliance = next((a for a in self.appliances if a["id"] == appliance_id), None)
        
        if not appliance:
            return {}
        
        analysis = {
            "cycling_properly": cycling_properly,
            "stuck_position": stuck_position,
            "overheating_risk": False
        }
        
        if not cycling_properly and stuck_position == "ON":
            analysis["overheating_risk"] = True
            appliance["failure_found"] = True
            appliance["failure_type"] = "Thermostat failure - continuous heating"
        
        return analysis


class HVACAnalyzer:
    """Analyze HVAC systems"""
    
    def __init__(self):
        self.hvac_systems: List[Dict[str, Any]] = []
        
    def examine_furnace(
        self,
        fuel_type: str,  # Gas, oil, electric
        location: str,
        age_years: int
    ) -> Dict[str, Any]:
        """Examine furnace"""
        furnace = {
            "type": "furnace",
            "fuel_type": fuel_type,
            "location": location,
            "age_years": age_years,
            "findings": []
        }
        
        self.hvac_systems.append(furnace)
        return furnace
    
    def check_heat_exchanger(
        self,
        cracks_present: bool,
        soot_buildup: str  # None, light, moderate, heavy
    ) -> Dict[str, Any]:
        """Check furnace heat exchanger"""
        findings = []
        risk_level = "LOW"
        
        if cracks_present:
            findings.append("Heat exchanger cracks detected")
            risk_level = "HIGH"
        
        if soot_buildup in ["moderate", "heavy"]:
            findings.append(f"Excessive soot buildup: {soot_buildup}")
            risk_level = "MODERATE"
        
        return {
            "cracks_present": cracks_present,
            "soot_buildup": soot_buildup,
            "findings": findings,
            "risk_level": risk_level
        }
    
    def check_ductwork(
        self,
        material: str,
        insulation_present: bool,
        clearance_adequate: bool
    ) -> Dict[str, Any]:
        """Check ductwork"""
        issues = []
        
        if not clearance_adequate:
            issues.append("Inadequate clearance from combustibles")
        
        if material == "flexible" and not insulation_present:
            issues.append("Uninsulated flexible duct")
        
        return {
            "material": material,
            "insulation_present": insulation_present,
            "clearance_adequate": clearance_adequate,
            "issues": issues
        }


class WiringInspector:
    """Inspect electrical wiring systems"""
    
    @staticmethod
    def check_wire_gauge(
        circuit_amperage: int,
        wire_gauge: str
    ) -> Dict[str, Any]:
        """Check if wire gauge is appropriate"""
        # Standard wire gauge requirements
        required_gauge = {
            15: "14 AWG",
            20: "12 AWG",
            30: "10 AWG",
            40: "8 AWG",
            50: "6 AWG"
        }
        
        recommended = required_gauge.get(circuit_amperage, "Unknown")
        
        # Parse gauge (simplified)
        try:
            gauge_num = int(wire_gauge.split()[0])
            recommended_num = int(recommended.split()[0]) if recommended != "Unknown" else 0
            
            # Lower number = thicker wire
            adequate = gauge_num <= recommended_num if recommended_num > 0 else False
        except:
            adequate = False
        
        return {
            "circuit_amperage": circuit_amperage,
            "actual_gauge": wire_gauge,
            "recommended_gauge": recommended,
            "adequate": adequate,
            "issue": None if adequate else "Wire gauge too small for circuit rating"
        }
    
    @staticmethod
    def check_connections(
        connection_type: str,
        tightness: str,
        corrosion: str
    ) -> Dict[str, Any]:
        """Check electrical connections"""
        issues = []
        risk = "LOW"
        
        if tightness in ["loose", "very loose"]:
            issues.append("Loose connection")
            risk = "HIGH"
        
        if corrosion in ["moderate", "severe"]:
            issues.append(f"Corrosion: {corrosion}")
            risk = "HIGH" if risk != "HIGH" else risk
        
        return {
            "connection_type": connection_type,
            "tightness": tightness,
            "corrosion": corrosion,
            "issues": issues,
            "fire_risk": risk
        }
    
    @staticmethod
    def evaluate_extension_cord_use(
        cord_gauge: str,
        length_feet: float,
        load_amps: float,
        permanent_use: bool
    ) -> Dict[str, Any]:
        """Evaluate extension cord usage"""
        issues = []
        
        if permanent_use:
            issues.append("Extension cord used as permanent wiring")
        
        if load_amps > 15:  # Standard extension cord limit
            issues.append(f"Overloaded: {load_amps}A exceeds safe limit")
        
        if length_feet > 100:
            issues.append("Excessive length causing voltage drop")
        
        risk = "HIGH" if len(issues) >= 2 else "MODERATE" if issues else "LOW"
        
        return {
            "cord_gauge": cord_gauge,
            "length_feet": length_feet,
            "load_amps": load_amps,
            "permanent_use": permanent_use,
            "issues": issues,
            "fire_risk": risk
        }
