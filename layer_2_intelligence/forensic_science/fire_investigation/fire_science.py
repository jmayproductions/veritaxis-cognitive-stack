"""
Fire Science Module
===================

Fire dynamics, burn patterns, heat flow, and ventilation analysis
based on NFPA 921 fire science principles.

Author: Veritaxis Framework
Date: November 2, 2025
"""

import math
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional, Tuple, Any


class BurnPatternType(Enum):
    """Types of burn patterns"""
    V_PATTERN = "v_pattern"
    INVERTED_CONE = "inverted_cone"
    FLOOR_BURN = "floor_burn"
    CEILING_BURN = "ceiling_burn"
    WALL_BURN = "wall_burn"
    DEMARCATION_LINE = "demarcation_line"
    SPALLING = "spalling"
    CHAR_DEPTH = "char_depth"
    CLEAN_BURN = "clean_burn"
    SMOKE_STAIN = "smoke_stain"


class FlameSpreadMode(Enum):
    """Flame spread directions"""
    UPWARD = "upward"
    LATERAL = "lateral"
    DOWNWARD = "downward"
    RADIAL = "radial"


class VentilationCondition(Enum):
    """Ventilation states"""
    VENTILATION_LIMITED = "ventilation_limited"
    FUEL_LIMITED = "fuel_limited"
    FLASHOVER = "flashover"
    BACKDRAFT = "backdraft"
    SMOKE_EXPLOSION = "smoke_explosion"


@dataclass
class BurnPattern:
    """Individual burn pattern observation"""
    pattern_type: BurnPatternType
    location: str
    dimensions: Dict[str, float] = field(default_factory=dict)
    severity: int = 0  # 1-5 scale
    description: str = ""
    photo_ids: List[str] = field(default_factory=list)
    indicates_origin: bool = False
    confidence: float = 0.0


@dataclass
class HeatVector:
    """Heat flow vector"""
    direction: str  # Up, down, lateral
    magnitude: float  # Relative intensity
    evidence: List[str] = field(default_factory=list)


class BurnPatternAnalyzer:
    """Analyze burn patterns for origin determination"""
    
    def __init__(self):
        self.patterns: List[BurnPattern] = []
        self.heat_vectors: List[HeatVector] = []
        
    def add_pattern(
        self,
        pattern_type: BurnPatternType,
        location: str,
        severity: int,
        description: str = ""
    ) -> BurnPattern:
        """Record burn pattern"""
        pattern = BurnPattern(
            pattern_type=pattern_type,
            location=location,
            severity=severity,
            description=description
        )
        
        self.patterns.append(pattern)
        return pattern
    
    def analyze_v_patterns(self) -> List[BurnPattern]:
        """Find V-patterns indicating point of origin"""
        v_patterns = [
            p for p in self.patterns
            if p.pattern_type == BurnPatternType.V_PATTERN
        ]
        
        # V-patterns with narrow base suggest point of origin
        for pattern in v_patterns:
            if "dimensions" in pattern.dimensions:
                base_width = pattern.dimensions.get("base_width", 0)
                height = pattern.dimensions.get("height", 0)
                
                if height > 0 and base_width / height < 0.3:
                    pattern.indicates_origin = True
                    pattern.confidence = 0.8
        
        return v_patterns
    
    def analyze_floor_patterns(self) -> Dict[str, Any]:
        """Analyze floor burn patterns"""
        floor_patterns = [
            p for p in self.patterns
            if p.pattern_type == BurnPatternType.FLOOR_BURN
        ]
        
        analysis = {
            "count": len(floor_patterns),
            "total_area": 0.0,
            "deepest_burn": None,
            "patterns": []
        }
        
        max_severity = 0
        for pattern in floor_patterns:
            area = pattern.dimensions.get("area", 0)
            analysis["total_area"] += area
            
            if pattern.severity > max_severity:
                max_severity = pattern.severity
                analysis["deepest_burn"] = pattern
            
            analysis["patterns"].append({
                "location": pattern.location,
                "severity": pattern.severity,
                "area": area
            })
        
        return analysis
    
    def calculate_heat_intensity(self, pattern: BurnPattern) -> float:
        """Estimate heat intensity from pattern"""
        # Simplified heat intensity calculation
        base_intensity = pattern.severity * 100  # Base temperature estimate
        
        # Adjust for pattern type
        multipliers = {
            BurnPatternType.SPALLING: 1.5,  # Requires high heat
            BurnPatternType.CLEAN_BURN: 1.3,
            BurnPatternType.CHAR_DEPTH: 1.2,
            BurnPatternType.V_PATTERN: 1.1,
            BurnPatternType.SMOKE_STAIN: 0.7
        }
        
        multiplier = multipliers.get(pattern.pattern_type, 1.0)
        return base_intensity * multiplier
    
    def identify_origin_indicators(self) -> List[BurnPattern]:
        """Find patterns indicating fire origin"""
        indicators = []
        
        for pattern in self.patterns:
            # V-patterns with narrow base
            if pattern.pattern_type == BurnPatternType.V_PATTERN:
                if pattern.dimensions.get("base_width", 100) < 30:  # cm
                    pattern.indicates_origin = True
                    indicators.append(pattern)
            
            # Deep floor burns
            elif pattern.pattern_type == BurnPatternType.FLOOR_BURN:
                if pattern.severity >= 4:
                    pattern.indicates_origin = True
                    indicators.append(pattern)
            
            # Inverted cone patterns
            elif pattern.pattern_type == BurnPatternType.INVERTED_CONE:
                pattern.indicates_origin = True
                indicators.append(pattern)
        
        return indicators


class FlameSpreadAnalyzer:
    """Analyze flame spread patterns"""
    
    def __init__(self):
        self.spread_observations: List[Dict[str, Any]] = []
        
    def add_spread_observation(
        self,
        mode: FlameSpreadMode,
        start_location: str,
        end_location: str,
        fuel_type: str,
        estimated_rate: float = 0.0
    ) -> None:
        """Record flame spread observation"""
        observation = {
            "mode": mode,
            "start": start_location,
            "end": end_location,
            "fuel": fuel_type,
            "rate": estimated_rate,
            "distance": 0.0
        }
        
        self.spread_observations.append(observation)
    
    def calculate_spread_rate(
        self,
        fuel_type: str,
        ventilation: str = "normal"
    ) -> float:
        """Calculate expected flame spread rate (cm/min)"""
        # Simplified spread rates by fuel type
        base_rates = {
            "wood": 5.0,
            "carpet": 15.0,
            "upholstery": 20.0,
            "plastic": 25.0,
            "liquid": 100.0,
            "gas": 300.0
        }
        
        rate = base_rates.get(fuel_type.lower(), 10.0)
        
        # Adjust for ventilation
        if ventilation == "high":
            rate *= 1.5
        elif ventilation == "low":
            rate *= 0.7
        
        return rate
    
    def analyze_upward_spread(self) -> Dict[str, Any]:
        """Analyze upward flame spread"""
        upward = [
            obs for obs in self.spread_observations
            if obs["mode"] == FlameSpreadMode.UPWARD
        ]
        
        return {
            "count": len(upward),
            "observations": upward,
            "note": "Upward spread is fastest due to buoyancy and preheating"
        }
    
    def determine_dominant_spread(self) -> FlameSpreadMode:
        """Determine primary spread direction"""
        if not self.spread_observations:
            return FlameSpreadMode.UPWARD  # Default
        
        mode_counts = {}
        for obs in self.spread_observations:
            mode = obs["mode"]
            mode_counts[mode] = mode_counts.get(mode, 0) + 1
        
        return max(mode_counts, key=mode_counts.get)


class HeatFlowAnalyzer:
    """Analyze heat transfer and flow"""
    
    def __init__(self):
        self.temperature_readings: List[Dict[str, Any]] = []
        self.damage_levels: Dict[str, int] = {}
        
    def add_temperature_reading(
        self,
        location: str,
        height: float,
        estimated_temp: float
    ) -> None:
        """Record temperature indication"""
        self.temperature_readings.append({
            "location": location,
            "height": height,
            "temperature": estimated_temp
        })
    
    def calculate_plume_temperature(
        self,
        heat_release_rate: float,
        height: float
    ) -> float:
        """Calculate fire plume temperature (simplified Heskestad)"""
        if height <= 0:
            return 0.0
        
        # Simplified plume temperature calculation
        Q = heat_release_rate  # kW
        z = height  # meters
        
        # Heskestad correlation (simplified)
        T_ambient = 20  # Celsius
        delta_T = 25 * (Q ** (2/3)) / (z ** (5/3))
        
        return T_ambient + delta_T
    
    def estimate_heat_flux(
        self,
        distance: float,
        flame_temperature: float = 800
    ) -> float:
        """Estimate radiant heat flux (kW/m²)"""
        if distance <= 0:
            return 0.0
        
        # Simplified radiation model
        stefan_boltzmann = 5.67e-8  # W/(m²·K⁴)
        emissivity = 0.9
        view_factor = 1 / (4 * math.pi * distance ** 2)
        
        T_flame = flame_temperature + 273.15  # Convert to Kelvin
        T_ambient = 293.15  # 20°C in Kelvin
        
        flux = (
            emissivity * stefan_boltzmann * view_factor *
            (T_flame ** 4 - T_ambient ** 4)
        )
        
        return flux / 1000  # Convert to kW/m²
    
    def analyze_ceiling_jet(
        self,
        ceiling_height: float,
        heat_release_rate: float
    ) -> Dict[str, float]:
        """Analyze ceiling jet characteristics"""
        # Simplified Alpert correlation
        Q = heat_release_rate  # kW
        H = ceiling_height  # meters
        
        if H <= 0:
            return {"velocity": 0.0, "temperature": 20.0}
        
        # Velocity and temperature at ceiling
        velocity = 0.95 * (Q / H) ** (1/3)  # m/s
        delta_T = 16.9 * (Q ** (2/3)) / (H ** (5/3))  # °C
        
        return {
            "velocity": velocity,
            "temperature": 20 + delta_T,
            "heat_release_rate": Q,
            "ceiling_height": H
        }
    
    def assess_flashover_potential(
        self,
        room_area: float,
        room_height: float,
        ventilation_area: float,
        fuel_load: float
    ) -> Dict[str, Any]:
        """Assess likelihood of flashover"""
        # Critical heat flux for flashover: ~20 kW/m²
        # Critical heat release rate (Thomas correlation)
        
        if room_area <= 0 or ventilation_area <= 0:
            return {"potential": "UNKNOWN", "critical_hrr": 0}
        
        # Minimum HRR for flashover (simplified)
        critical_hrr = 750 * ventilation_area * math.sqrt(room_height)
        
        # Fuel load assessment
        available_hrr = fuel_load * room_area * 0.3  # Rough estimate
        
        flashover_likely = available_hrr >= critical_hrr
        
        return {
            "potential": "HIGH" if flashover_likely else "LOW",
            "critical_hrr": critical_hrr,
            "available_hrr": available_hrr,
            "ratio": available_hrr / critical_hrr if critical_hrr > 0 else 0
        }


class VentilationAnalyzer:
    """Analyze ventilation effects on fire"""
    
    def __init__(self):
        self.openings: List[Dict[str, Any]] = []
        self.ventilation_evidence: List[str] = []
        
    def add_opening(
        self,
        opening_type: str,
        location: str,
        width: float,
        height: float,
        state: str  # "open", "closed", "broken"
    ) -> None:
        """Record ventilation opening"""
        area = width * height
        
        self.openings.append({
            "type": opening_type,
            "location": location,
            "width": width,
            "height": height,
            "area": area,
            "state": state
        })
    
    def calculate_ventilation_factor(self) -> float:
        """Calculate ventilation factor (Aw√Hw)"""
        total_factor = 0.0
        
        for opening in self.openings:
            if opening["state"] in ["open", "broken"]:
                area = opening["area"]
                height = opening["height"]
                total_factor += area * math.sqrt(height)
        
        return total_factor
    
    def assess_ventilation_condition(
        self,
        heat_release_rate: float,
        room_volume: float
    ) -> VentilationCondition:
        """Determine ventilation condition"""
        vent_factor = self.calculate_ventilation_factor()
        
        if vent_factor == 0:
            return VentilationCondition.VENTILATION_LIMITED
        
        # Simplified assessment
        ventilation_rate = vent_factor / room_volume if room_volume > 0 else 0
        
        if ventilation_rate < 0.01:
            return VentilationCondition.VENTILATION_LIMITED
        elif ventilation_rate > 0.1:
            return VentilationCondition.FUEL_LIMITED
        else:
            return VentilationCondition.FUEL_LIMITED
    
    def analyze_smoke_patterns(self) -> Dict[str, Any]:
        """Analyze smoke staining for airflow"""
        return {
            "evidence": self.ventilation_evidence,
            "opening_count": len(self.openings),
            "total_vent_area": sum(o["area"] for o in self.openings if o["state"] != "closed")
        }


class FireDynamicsCalculator:
    """Fire dynamics calculations"""
    
    @staticmethod
    def calculate_time_to_flashover(
        heat_release_rate: float,
        room_area: float,
        room_height: float,
        thermal_inertia: float = 1000
    ) -> float:
        """Estimate time to flashover (minutes)"""
        # Simplified calculation
        if heat_release_rate <= 0:
            return float('inf')
        
        critical_heat = 20  # kW/m² to floor
        room_volume = room_area * room_height
        
        # Time to reach critical conditions (rough estimate)
        time_seconds = (thermal_inertia * room_volume) / heat_release_rate
        
        return time_seconds / 60  # Convert to minutes
    
    @staticmethod
    def estimate_burn_duration(
        fuel_load: float,
        heat_release_rate: float
    ) -> float:
        """Estimate total burn duration (minutes)"""
        if heat_release_rate <= 0:
            return 0.0
        
        # Total energy / burn rate
        duration_seconds = (fuel_load * 1000) / heat_release_rate
        return duration_seconds / 60
    
    @staticmethod
    def calculate_smoke_layer_height(
        time: float,
        heat_release_rate: float,
        room_area: float,
        room_height: float
    ) -> float:
        """Calculate smoke layer height over time"""
        # Simplified two-zone model
        if time <= 0 or room_area <= 0:
            return room_height
        
        # Mass flow rate into upper layer
        plume_flow = 0.071 * (heat_release_rate ** (1/3)) * (time ** (5/3))
        
        # Layer height
        layer_volume = plume_flow / 1.2  # Air density
        layer_thickness = layer_volume / room_area
        
        height = room_height - layer_thickness
        return max(0, min(room_height, height))
