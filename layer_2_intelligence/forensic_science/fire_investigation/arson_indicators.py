"""
Arson Indicators Module
=======================

Detection of incendiary fire indicators, accelerant patterns,
incendiary devices, and motive analysis for arson investigation.

Author: Veritaxis Framework
Date: November 2, 2025
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Dict, List, Optional, Set, Any


class IndicatorType(Enum):
    """Types of arson indicators"""
    MULTIPLE_ORIGINS = "multiple_origins"
    ACCELERANT_PATTERN = "accelerant_pattern"
    TRAILER_PATTERN = "trailer_pattern"
    INCENDIARY_DEVICE = "incendiary_device"
    FORCED_ENTRY = "forced_entry"
    DISABLED_PROTECTION = "disabled_protection"
    SUSPICIOUS_TIMING = "suspicious_timing"
    FINANCIAL_MOTIVE = "financial_motive"
    PROPERTY_REMOVAL = "property_removal"
    OBSTACLES_TO_SUPPRESSION = "obstacles_to_suppression"


class AccelerantType(Enum):
    """Common accelerants"""
    GASOLINE = "gasoline"
    DIESEL = "diesel"
    KEROSENE = "kerosene"
    LIGHTER_FLUID = "lighter_fluid"
    PAINT_THINNER = "paint_thinner"
    ALCOHOL = "alcohol"
    ACETONE = "acetone"
    UNKNOWN_PETROLEUM = "unknown_petroleum"
    UNKNOWN = "unknown"


class MotiveCategory(Enum):
    """Arson motive categories"""
    FRAUD = "fraud"  # Insurance, financial gain
    VANDALISM = "vandalism"
    REVENGE = "revenge"
    CONCEALMENT = "concealment"  # Hide other crime
    EXCITEMENT = "excitement"  # Pyromania
    EXTREMISM = "extremism"  # Political, terrorist
    UNKNOWN = "unknown"


@dataclass
class ArsonIndicator:
    """Individual arson indicator"""
    indicator_type: IndicatorType
    description: str
    location: str = ""
    severity: str = "LOW"  # LOW, MEDIUM, HIGH
    evidence: List[str] = field(default_factory=list)
    photo_ids: List[str] = field(default_factory=list)
    weight: float = 1.0  # Indicator strength 0-10


@dataclass
class AccelerantPattern:
    """Accelerant pour/splash pattern"""
    pattern_id: str
    accelerant_type: AccelerantType = AccelerantType.UNKNOWN
    location: str = ""
    pattern_description: str = ""
    length: float = 0.0  # meters
    width: float = 0.0
    depth_of_burn: int = 0  # 1-5 scale
    irregular_boundary: bool = False
    lab_confirmed: bool = False
    sample_ids: List[str] = field(default_factory=list)


@dataclass
class IncendiaryDevice:
    """Incendiary device information"""
    device_type: str = ""
    components: List[str] = field(default_factory=list)
    location_found: str = ""
    ignition_mechanism: str = ""
    timing_mechanism: str = ""
    fuel_source: str = ""
    sophistication: str = "LOW"  # LOW, MEDIUM, HIGH
    recovered_evidence: List[str] = field(default_factory=list)


class ArsonIndicatorDetector:
    """Detect and analyze arson indicators"""
    
    def __init__(self):
        self.indicators: List[ArsonIndicator] = []
        self.total_weight = 0.0
        
    def add_indicator(
        self,
        indicator_type: IndicatorType,
        description: str,
        severity: str = "MEDIUM",
        weight: float = 1.0
    ) -> ArsonIndicator:
        """Add arson indicator"""
        indicator = ArsonIndicator(
            indicator_type=indicator_type,
            description=description,
            severity=severity,
            weight=weight
        )
        
        self.indicators.append(indicator)
        self.total_weight += weight
        
        return indicator
    
    def detect_multiple_origins(self, origin_count: int) -> Optional[ArsonIndicator]:
        """Detect multiple fire origins"""
        if origin_count <= 1:
            return None
        
        weight = min(origin_count * 2, 10)  # Cap at 10
        severity = "HIGH" if origin_count >= 3 else "MEDIUM"
        
        return self.add_indicator(
            IndicatorType.MULTIPLE_ORIGINS,
            f"{origin_count} separate fire origins detected",
            severity=severity,
            weight=weight
        )
    
    def detect_trailer_pattern(
        self,
        pattern_length: float,
        locations: List[str]
    ) -> Optional[ArsonIndicator]:
        """Detect accelerant trailer pattern"""
        if pattern_length < 1.0:  # Less than 1 meter
            return None
        
        severity = "HIGH" if pattern_length > 5.0 else "MEDIUM"
        weight = min(pattern_length, 10)
        
        description = (
            f"Trailer pattern {pattern_length:.1f}m long connecting " +
            f"{len(locations)} locations"
        )
        
        return self.add_indicator(
            IndicatorType.TRAILER_PATTERN,
            description,
            severity=severity,
            weight=weight
        )
    
    def detect_disabled_protection(
        self,
        protection_type: str,
        method: str
    ) -> ArsonIndicator:
        """Detect disabled fire protection"""
        description = f"{protection_type} disabled by {method}"
        
        return self.add_indicator(
            IndicatorType.DISABLED_PROTECTION,
            description,
            severity="HIGH",
            weight=8.0
        )
    
    def detect_forced_entry(
        self,
        entry_point: str,
        method: str
    ) -> ArsonIndicator:
        """Detect forced entry"""
        description = f"Forced entry at {entry_point} via {method}"
        
        return self.add_indicator(
            IndicatorType.FORCED_ENTRY,
            description,
            severity="MEDIUM",
            weight=5.0
        )
    
    def detect_property_removal(
        self,
        items_removed: List[str]
    ) -> Optional[ArsonIndicator]:
        """Detect suspicious property removal"""
        if not items_removed:
            return None
        
        description = f"{len(items_removed)} valuable items removed before fire"
        
        return self.add_indicator(
            IndicatorType.PROPERTY_REMOVAL,
            description,
            severity="HIGH",
            weight=7.0
        )
    
    def calculate_arson_likelihood(self) -> Dict[str, Any]:
        """Calculate overall arson likelihood"""
        if not self.indicators:
            return {
                "likelihood": "UNDETERMINED",
                "confidence": 0.0,
                "indicator_count": 0
            }
        
        # Weighted score
        high_severity = sum(1 for i in self.indicators if i.severity == "HIGH")
        medium_severity = sum(1 for i in self.indicators if i.severity == "MEDIUM")
        
        score = self.total_weight
        
        # Classify likelihood
        if score >= 15 and high_severity >= 2:
            likelihood = "VERY HIGH"
            confidence = 0.9
        elif score >= 10:
            likelihood = "HIGH"
            confidence = 0.75
        elif score >= 5:
            likelihood = "MODERATE"
            confidence = 0.5
        else:
            likelihood = "LOW"
            confidence = 0.25
        
        return {
            "likelihood": likelihood,
            "confidence": confidence,
            "total_score": score,
            "indicator_count": len(self.indicators),
            "high_severity_count": high_severity,
            "medium_severity_count": medium_severity
        }
    
    def get_indicators_by_type(
        self,
        indicator_type: IndicatorType
    ) -> List[ArsonIndicator]:
        """Get all indicators of specific type"""
        return [i for i in self.indicators if i.indicator_type == indicator_type]


class AccelerantDetector:
    """Detect and analyze accelerant usage"""
    
    def __init__(self):
        self.patterns: List[AccelerantPattern] = []
        self.samples_collected: List[str] = []
        
    def add_pattern(
        self,
        pattern_id: str,
        location: str,
        description: str,
        length: float = 0.0,
        width: float = 0.0
    ) -> AccelerantPattern:
        """Add accelerant pattern"""
        pattern = AccelerantPattern(
            pattern_id=pattern_id,
            location=location,
            pattern_description=description,
            length=length,
            width=width
        )
        
        self.patterns.append(pattern)
        return pattern
    
    def analyze_burn_pattern(
        self,
        floor_damage: int,
        pattern_shape: str,
        boundary_type: str
    ) -> Dict[str, Any]:
        """Analyze burn pattern for accelerant indicators"""
        accelerant_indicators = []
        
        # Deep floor burn
        if floor_damage >= 4:
            accelerant_indicators.append("Deep floor burn pattern")
        
        # Irregular boundaries
        if boundary_type == "irregular":
            accelerant_indicators.append("Irregular burn boundaries")
        
        # Pool or pour pattern
        if pattern_shape in ["pool", "pour", "splash"]:
            accelerant_indicators.append(f"{pattern_shape.title()} pattern detected")
        
        likelihood = "HIGH" if len(accelerant_indicators) >= 2 else "MODERATE"
        
        return {
            "accelerant_likely": len(accelerant_indicators) > 0,
            "likelihood": likelihood,
            "indicators": accelerant_indicators,
            "recommend_sampling": True
        }
    
    def identify_pour_pattern(
        self,
        start_location: str,
        end_location: str,
        path_length: float
    ) -> AccelerantPattern:
        """Identify accelerant pour pattern"""
        pattern = self.add_pattern(
            pattern_id=f"pour_{len(self.patterns)}",
            location=f"{start_location} to {end_location}",
            description="Linear pour pattern",
            length=path_length
        )
        
        pattern.irregular_boundary = True
        return pattern
    
    def identify_splash_pattern(
        self,
        location: str,
        radius: float
    ) -> AccelerantPattern:
        """Identify accelerant splash pattern"""
        pattern = self.add_pattern(
            pattern_id=f"splash_{len(self.patterns)}",
            location=location,
            description="Radial splash pattern",
            length=radius * 2,
            width=radius * 2
        )
        
        return pattern
    
    def recommend_sampling_locations(self) -> List[Dict[str, str]]:
        """Recommend locations for accelerant sampling"""
        recommendations = []
        
        for pattern in self.patterns:
            recommendations.append({
                "location": pattern.location,
                "reason": pattern.pattern_description,
                "priority": "HIGH" if pattern.depth_of_burn >= 4 else "MEDIUM"
            })
        
        return recommendations
    
    def confirm_lab_results(
        self,
        pattern_id: str,
        accelerant_type: AccelerantType,
        sample_ids: List[str]
    ) -> bool:
        """Confirm accelerant with lab results"""
        for pattern in self.patterns:
            if pattern.pattern_id == pattern_id:
                pattern.accelerant_type = accelerant_type
                pattern.lab_confirmed = True
                pattern.sample_ids = sample_ids
                return True
        
        return False


class IncendiaryDeviceAnalyzer:
    """Analyze incendiary devices"""
    
    def __init__(self):
        self.devices: List[IncendiaryDevice] = []
        
    def document_device(
        self,
        device_type: str,
        location: str,
        components: List[str],
        ignition_mechanism: str = ""
    ) -> IncendiaryDevice:
        """Document incendiary device"""
        device = IncendiaryDevice(
            device_type=device_type,
            location_found=location,
            components=components,
            ignition_mechanism=ignition_mechanism
        )
        
        # Assess sophistication
        if len(components) >= 5 or any(c in components for c in ["timer", "remote", "chemical delay"]):
            device.sophistication = "HIGH"
        elif len(components) >= 3:
            device.sophistication = "MEDIUM"
        else:
            device.sophistication = "LOW"
        
        self.devices.append(device)
        return device
    
    def analyze_molotov_cocktail(
        self,
        container_type: str,
        fuel_type: str,
        ignition_method: str
    ) -> IncendiaryDevice:
        """Analyze Molotov cocktail device"""
        components = [container_type, fuel_type, ignition_method]
        
        return self.document_device(
            device_type="Molotov Cocktail",
            location="",
            components=components,
            ignition_mechanism=ignition_method
        )
    
    def analyze_timing_device(
        self,
        timer_type: str,
        delay_period: str,
        activation_method: str
    ) -> IncendiaryDevice:
        """Analyze timing device"""
        components = [timer_type, "delay mechanism", activation_method]
        
        device = self.document_device(
            device_type="Timing Device",
            location="",
            components=components,
            ignition_mechanism="delayed ignition"
        )
        
        device.timing_mechanism = f"{timer_type} - {delay_period}"
        device.sophistication = "HIGH"
        
        return device


class MotiveAnalyzer:
    """Analyze potential arson motives"""
    
    def __init__(self):
        self.motive_indicators: Dict[MotiveCategory, List[str]] = {}
        self.financial_factors: List[str] = []
        
    def add_motive_indicator(
        self,
        motive: MotiveCategory,
        indicator: str
    ) -> None:
        """Add motive indicator"""
        if motive not in self.motive_indicators:
            self.motive_indicators[motive] = []
        
        self.motive_indicators[motive].append(indicator)
    
    def analyze_financial_motive(
        self,
        property_value: float,
        insurance_value: float,
        recent_increase: bool = False,
        financial_distress: bool = False
    ) -> Dict[str, Any]:
        """Analyze insurance fraud motive"""
        indicators = []
        score = 0
        
        # Over-insurance
        if insurance_value > property_value * 1.5:
            indicators.append("Property significantly over-insured")
            score += 3
        
        # Recent increase
        if recent_increase:
            indicators.append("Insurance coverage recently increased")
            score += 2
        
        # Financial distress
        if financial_distress:
            indicators.append("Owner experiencing financial difficulties")
            score += 3
        
        # Calculate over-insurance ratio
        ratio = insurance_value / property_value if property_value > 0 else 0
        
        likelihood = "HIGH" if score >= 5 else "MODERATE" if score >= 3 else "LOW"
        
        if indicators:
            self.add_motive_indicator(MotiveCategory.FRAUD, f"Score: {score}")
        
        return {
            "motive": MotiveCategory.FRAUD,
            "likelihood": likelihood,
            "score": score,
            "indicators": indicators,
            "over_insurance_ratio": ratio
        }
    
    def analyze_concealment_motive(
        self,
        prior_crime: bool,
        evidence_destroyed: bool,
        timing_suspicious: bool
    ) -> Dict[str, Any]:
        """Analyze crime concealment motive"""
        indicators = []
        score = 0
        
        if prior_crime:
            indicators.append("Evidence of prior criminal activity")
            score += 4
        
        if evidence_destroyed:
            indicators.append("Key evidence destroyed by fire")
            score += 3
        
        if timing_suspicious:
            indicators.append("Fire timing coincides with investigation")
            score += 2
        
        likelihood = "HIGH" if score >= 6 else "MODERATE" if score >= 3 else "LOW"
        
        if indicators:
            self.add_motive_indicator(MotiveCategory.CONCEALMENT, f"Score: {score}")
        
        return {
            "motive": MotiveCategory.CONCEALMENT,
            "likelihood": likelihood,
            "score": score,
            "indicators": indicators
        }
    
    def get_primary_motive(self) -> Optional[MotiveCategory]:
        """Determine most likely motive"""
        if not self.motive_indicators:
            return None
        
        # Return motive with most indicators
        return max(
            self.motive_indicators,
            key=lambda m: len(self.motive_indicators[m])
        )
    
    def generate_motive_report(self) -> Dict[str, Any]:
        """Generate comprehensive motive analysis"""
        primary = self.get_primary_motive()
        
        return {
            "primary_motive": primary.value if primary else "UNKNOWN",
            "all_motives": {
                motive.value: indicators
                for motive, indicators in self.motive_indicators.items()
            },
            "total_indicators": sum(len(i) for i in self.motive_indicators.values())
        }
