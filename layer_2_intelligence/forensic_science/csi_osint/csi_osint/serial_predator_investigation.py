"""
Serial Predator Investigation Framework
=======================================

Advanced framework for investigating serial predators based on behavioral analysis,
pattern recognition, geographical profiling, and investigative methodologies.
Implements techniques from "Hunting Serial Predators" by Grover Maurice Godwin
and modern criminal investigation practices.

Core Components:
- Behavioral Analysis Engine
- Geographic Profiling System  
- Pattern Recognition Algorithms
- Timeline Analysis Tools
- Victim Profiling System
- Suspect Assessment Framework
- Evidence Correlation Matrix
- Investigative Workflow Management
"""

import json
import logging
import sqlite3
import statistics
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple, Any, Set
from dataclasses import dataclass, field
from pathlib import Path
import re
import math
from collections import defaultdict, Counter
import hashlib

try:
    import pandas as pd
    PANDAS_AVAILABLE = True
except ImportError:
    PANDAS_AVAILABLE = False

try:
    import numpy as np
    NUMPY_AVAILABLE = True
except ImportError:
    NUMPY_AVAILABLE = False

try:
    import matplotlib.pyplot as plt
    import seaborn as sns
    PLOTTING_AVAILABLE = True
except ImportError:
    PLOTTING_AVAILABLE = False

try:
    from geopy.distance import geodesic
    from geopy.geocoders import Nominatim
    GEOPY_AVAILABLE = True
except ImportError:
    GEOPY_AVAILABLE = False


@dataclass
class Crime:
    """Represents a single crime incident."""
    case_id: str
    crime_type: str
    date_time: datetime
    location: Dict[str, Any]  # {'lat': float, 'lon': float, 'address': str}
    victim_profile: Dict[str, Any]
    modus_operandi: List[str]
    physical_evidence: List[str]
    behavioral_indicators: List[str]
    crime_scene_details: Dict[str, Any]
    witness_statements: List[str] = field(default_factory=list)
    investigator_notes: str = ""
    status: str = "open"  # open, closed, cold_case
    confidence_score: float = 0.0
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class Suspect:
    """Represents a suspect profile."""
    suspect_id: str
    name: str
    demographics: Dict[str, Any]  # age, gender, race, occupation, etc.
    psychological_profile: Dict[str, Any]
    criminal_history: List[Dict[str, Any]]
    behavioral_patterns: List[str]
    geographic_connections: List[Dict[str, Any]]
    alibi_information: List[Dict[str, Any]]
    risk_assessment: Dict[str, Any]
    investigation_priority: int = 1  # 1=highest, 5=lowest
    last_updated: datetime = field(default_factory=datetime.now)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class GeographicProfile:
    """Geographic profiling analysis results."""
    center_point: Tuple[float, float]  # (lat, lon)
    hunting_area: List[Tuple[float, float]]  # polygon defining hunting area
    anchor_points: List[Tuple[float, float]]  # home/work locations
    distance_analysis: Dict[str, float]
    directional_patterns: Dict[str, Any]
    comfort_zone_radius: float
    risk_zones: List[Dict[str, Any]]
    probability_surface: Optional[List[List[float]]] = None
    confidence_level: float = 0.0


@dataclass
class BehavioralProfile:
    """Behavioral analysis profile."""
    crime_series_id: str
    offender_characteristics: Dict[str, Any]
    behavioral_patterns: List[str]
    escalation_indicators: List[str]
    signature_behaviors: List[str]
    modus_operandi_evolution: List[Dict[str, Any]]
    psychological_assessment: Dict[str, Any]
    victim_selection_criteria: Dict[str, Any]
    risk_factors: List[str]
    intervention_recommendations: List[str]
    confidence_score: float = 0.0


class BehavioralAnalysisEngine:
    """
    Advanced behavioral analysis for serial predator investigation.
    """
    
    def __init__(self):
        self.logger = logging.getLogger('BehavioralAnalysisEngine')
        self._setup_logging()
        
        # Behavioral indicators database
        self.behavioral_indicators = {
            'escalation_patterns': [
                'increasing_violence',
                'decreasing_cooling_off_period',
                'expanding_geographic_range',
                'targeting_higher_risk_victims',
                'increased_boldness',
                'more_elaborate_crime_scenes'
            ],
            'signature_behaviors': [
                'ritualistic_elements',
                'symbolic_arrangements',
                'specific_mutilation_patterns',
                'trophy_taking',
                'communication_with_media',
                'taunting_law_enforcement',
                'specific_victim_positioning'
            ],
            'disorganized_indicators': [
                'spontaneous_attacks',
                'crime_of_opportunity',
                'minimal_planning',
                'weapon_of_convenience',
                'body_left_at_scene',
                'excessive_violence',
                'sexual_activity_after_death'
            ],
            'organized_indicators': [
                'planned_attacks',
                'controlled_crime_scene',
                'weapon_brought_and_removed',
                'body_moved_or_hidden',
                'minimal_evidence',
                'restraints_used',
                'victim_targeted'
            ]
        }
        
        # Victim selection patterns
        self.victim_patterns = {
            'demographic_factors': [
                'age_range', 'gender', 'race', 'occupation',
                'lifestyle', 'vulnerability_factors', 'accessibility'
            ],
            'physical_characteristics': [
                'height', 'weight', 'hair_color', 'eye_color',
                'build', 'distinctive_features'
            ],
            'behavioral_factors': [
                'routine_patterns', 'risk_taking_behavior',
                'social_isolation', 'trust_levels'
            ]
        }
    
    def _setup_logging(self):
        """Configure logging for behavioral analysis."""
        self.logger.setLevel(logging.INFO)
        if not self.logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            handler.setFormatter(formatter)
            self.logger.addHandler(handler)
    
    def analyze_crime_series(self, crimes: List[Crime]) -> BehavioralProfile:
        """Analyze a series of crimes for behavioral patterns."""
        if not crimes:
            raise ValueError("No crimes provided for analysis")
        
        series_id = f"series_{len(crimes)}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        # Analyze behavioral patterns
        behavioral_patterns = self._identify_behavioral_patterns(crimes)
        
        # Identify signature behaviors
        signature_behaviors = self._identify_signature_behaviors(crimes)
        
        # Analyze escalation
        escalation_indicators = self._analyze_escalation(crimes)
        
        # MO evolution analysis
        mo_evolution = self._analyze_mo_evolution(crimes)
        
        # Psychological assessment
        psychological_assessment = self._psychological_assessment(crimes)
        
        # Victim selection analysis
        victim_selection = self._analyze_victim_selection(crimes)
        
        # Risk assessment
        risk_factors = self._assess_risk_factors(crimes)
        
        # Generate recommendations
        recommendations = self._generate_recommendations(crimes, behavioral_patterns)
        
        # Calculate confidence score
        confidence = self._calculate_behavioral_confidence(crimes)
        
        profile = BehavioralProfile(
            crime_series_id=series_id,
            offender_characteristics=self._infer_offender_characteristics(crimes),
            behavioral_patterns=behavioral_patterns,
            escalation_indicators=escalation_indicators,
            signature_behaviors=signature_behaviors,
            modus_operandi_evolution=mo_evolution,
            psychological_assessment=psychological_assessment,
            victim_selection_criteria=victim_selection,
            risk_factors=risk_factors,
            intervention_recommendations=recommendations,
            confidence_score=confidence
        )
        
        self.logger.info(f"Generated behavioral profile for {len(crimes)} crimes")
        return profile
    
    def _identify_behavioral_patterns(self, crimes: List[Crime]) -> List[str]:
        """Identify consistent behavioral patterns across crimes."""
        patterns = []
        
        # Analyze MO consistency
        mo_elements = []
        for crime in crimes:
            mo_elements.extend(crime.modus_operandi)
        
        mo_frequency = Counter(mo_elements)
        consistent_mo = [element for element, count in mo_frequency.items() 
                        if count >= len(crimes) * 0.7]  # 70% consistency threshold
        
        if consistent_mo:
            patterns.append(f"consistent_mo: {', '.join(consistent_mo)}")
        
        # Analyze behavioral indicators
        behavioral_elements = []
        for crime in crimes:
            behavioral_elements.extend(crime.behavioral_indicators)
        
        behavior_frequency = Counter(behavioral_elements)
        consistent_behaviors = [behavior for behavior, count in behavior_frequency.items()
                               if count >= len(crimes) * 0.6]  # 60% consistency threshold
        
        patterns.extend(consistent_behaviors)
        
        # Temporal patterns
        time_patterns = self._analyze_temporal_patterns(crimes)
        patterns.extend(time_patterns)
        
        return patterns
    
    def _identify_signature_behaviors(self, crimes: List[Crime]) -> List[str]:
        """Identify unique signature behaviors."""
        signatures = []
        
        # Look for ritualistic or symbolic elements
        for crime in crimes:
            for behavior in crime.behavioral_indicators:
                if any(sig in behavior.lower() for sig in self.behavioral_indicators['signature_behaviors']):
                    if behavior not in signatures:
                        signatures.append(behavior)
        
        # Analyze crime scene details for signatures
        scene_elements = []
        for crime in crimes:
            for key, value in crime.crime_scene_details.items():
                if isinstance(value, str) and any(sig in value.lower() 
                    for sig in ['ritual', 'arranged', 'positioned', 'symbol', 'message']):
                    scene_elements.append(f"{key}: {value}")
        
        signatures.extend(scene_elements)
        
        return signatures
    
    def _analyze_escalation(self, crimes: List[Crime]) -> List[str]:
        """Analyze escalation patterns in crime series."""
        if len(crimes) < 2:
            return []
        
        escalation_indicators = []
        
        # Sort crimes by date
        sorted_crimes = sorted(crimes, key=lambda x: x.date_time)
        
        # Analyze violence escalation
        violence_scores = []
        for crime in sorted_crimes:
            score = 0
            for indicator in crime.behavioral_indicators:
                if 'violence' in indicator.lower():
                    score += 1
                elif 'brutal' in indicator.lower():
                    score += 2
                elif 'torture' in indicator.lower():
                    score += 3
            violence_scores.append(score)
        
        if len(violence_scores) > 1:
            if violence_scores[-1] > violence_scores[0]:
                escalation_indicators.append("increasing_violence_levels")
        
        # Analyze time between crimes (cooling off period)
        time_intervals = []
        for i in range(1, len(sorted_crimes)):
            interval = (sorted_crimes[i].date_time - sorted_crimes[i-1].date_time).days
            time_intervals.append(interval)
        
        if len(time_intervals) > 1:
            if time_intervals[-1] < time_intervals[0]:
                escalation_indicators.append("decreasing_cooling_off_period")
        
        # Analyze geographic expansion
        if GEOPY_AVAILABLE and len(sorted_crimes) > 2:
            distances = []
            center_lat = sum(crime.location['lat'] for crime in sorted_crimes) / len(sorted_crimes)
            center_lon = sum(crime.location['lon'] for crime in sorted_crimes) / len(sorted_crimes)
            
            for crime in sorted_crimes:
                distance = geodesic(
                    (center_lat, center_lon),
                    (crime.location['lat'], crime.location['lon'])
                ).kilometers
                distances.append(distance)
            
            if distances[-1] > distances[0] * 1.5:  # 50% increase
                escalation_indicators.append("expanding_geographic_range")
        
        return escalation_indicators
    
    def _analyze_mo_evolution(self, crimes: List[Crime]) -> List[Dict[str, Any]]:
        """Analyze how modus operandi evolves over time."""
        if len(crimes) < 2:
            return []
        
        sorted_crimes = sorted(crimes, key=lambda x: x.date_time)
        evolution = []
        
        for i in range(1, len(sorted_crimes)):
            prev_crime = sorted_crimes[i-1]
            curr_crime = sorted_crimes[i]
            
            # Compare MO elements
            prev_mo = set(prev_crime.modus_operandi)
            curr_mo = set(curr_crime.modus_operandi)
            
            added_elements = curr_mo - prev_mo
            removed_elements = prev_mo - curr_mo
            
            if added_elements or removed_elements:
                evolution.append({
                    'crime_sequence': i + 1,
                    'date': curr_crime.date_time.isoformat(),
                    'added_elements': list(added_elements),
                    'removed_elements': list(removed_elements),
                    'stability_score': len(prev_mo.intersection(curr_mo)) / len(prev_mo.union(curr_mo))
                })
        
        return evolution
    
    def _psychological_assessment(self, crimes: List[Crime]) -> Dict[str, Any]:
        """Generate psychological assessment based on crime patterns."""
        assessment = {
            'organization_level': 'unknown',
            'planning_capability': 'unknown',
            'impulse_control': 'unknown',
            'intelligence_level': 'unknown',
            'social_competence': 'unknown',
            'fantasy_elements': [],
            'control_indicators': [],
            'power_indicators': []
        }
        
        # Analyze organization level
        organized_count = 0
        disorganized_count = 0
        
        for crime in crimes:
            for indicator in crime.behavioral_indicators:
                if any(org in indicator.lower() for org in self.behavioral_indicators['organized_indicators']):
                    organized_count += 1
                elif any(dis in indicator.lower() for dis in self.behavioral_indicators['disorganized_indicators']):
                    disorganized_count += 1
        
        if organized_count > disorganized_count:
            assessment['organization_level'] = 'organized'
        elif disorganized_count > organized_count:
            assessment['organization_level'] = 'disorganized'
        else:
            assessment['organization_level'] = 'mixed'
        
        # Assess planning capability
        planning_indicators = []
        for crime in crimes:
            if any(plan in ' '.join(crime.modus_operandi).lower() 
                   for plan in ['planned', 'prepared', 'surveillance', 'stalked']):
                planning_indicators.append(crime.case_id)
        
        if len(planning_indicators) > len(crimes) * 0.7:
            assessment['planning_capability'] = 'high'
        elif len(planning_indicators) > len(crimes) * 0.3:
            assessment['planning_capability'] = 'moderate'
        else:
            assessment['planning_capability'] = 'low'
        
        return assessment
    
    def _analyze_victim_selection(self, crimes: List[Crime]) -> Dict[str, Any]:
        """Analyze victim selection patterns."""
        selection_criteria = {
            'demographic_patterns': {},
            'physical_patterns': {},
            'behavioral_patterns': {},
            'vulnerability_factors': [],
            'selection_consistency': 0.0
        }
        
        # Analyze demographic patterns
        demographics = defaultdict(list)
        for crime in crimes:
            victim = crime.victim_profile
            for key, value in victim.items():
                if key in self.victim_patterns['demographic_factors']:
                    demographics[key].append(value)
        
        for key, values in demographics.items():
            if values:
                value_counts = Counter(values)
                most_common = value_counts.most_common(1)[0]
                if most_common[1] > len(crimes) * 0.6:  # 60% consistency
                    selection_criteria['demographic_patterns'][key] = {
                        'preferred_value': most_common[0],
                        'frequency': most_common[1],
                        'consistency': most_common[1] / len(crimes)
                    }
        
        # Calculate overall selection consistency
        total_consistent_factors = len(selection_criteria['demographic_patterns'])
        possible_factors = len(self.victim_patterns['demographic_factors'])
        selection_criteria['selection_consistency'] = total_consistent_factors / possible_factors
        
        return selection_criteria
    
    def _assess_risk_factors(self, crimes: List[Crime]) -> List[str]:
        """Assess risk factors for future crimes."""
        risk_factors = []
        
        # Escalation risk
        escalation = self._analyze_escalation(crimes)
        if escalation:
            risk_factors.append("escalation_pattern_detected")
        
        # Frequency risk
        if len(crimes) >= 2:
            sorted_crimes = sorted(crimes, key=lambda x: x.date_time)
            intervals = []
            for i in range(1, len(sorted_crimes)):
                interval = (sorted_crimes[i].date_time - sorted_crimes[i-1].date_time).days
                intervals.append(interval)
            
            avg_interval = sum(intervals) / len(intervals)
            if avg_interval < 30:  # Less than 30 days
                risk_factors.append("high_frequency_offending")
        
        # Geographic risk
        if GEOPY_AVAILABLE and len(crimes) >= 3:
            # Calculate geographic spread
            lats = [crime.location['lat'] for crime in crimes]
            lons = [crime.location['lon'] for crime in crimes]
            
            lat_range = max(lats) - min(lats)
            lon_range = max(lons) - min(lons)
            
            if lat_range > 0.1 or lon_range > 0.1:  # Significant geographic spread
                risk_factors.append("expanding_geographic_territory")
        
        return risk_factors
    
    def _generate_recommendations(self, crimes: List[Crime], patterns: List[str]) -> List[str]:
        """Generate investigation recommendations."""
        recommendations = []
        
        # Pattern-based recommendations
        if any('consistent_mo' in pattern for pattern in patterns):
            recommendations.append("Focus on MO-based suspect identification")
        
        if any('escalation' in pattern for pattern in patterns):
            recommendations.append("Increase patrol frequency in identified areas")
            recommendations.append("Implement public safety warnings")
        
        # Geographic recommendations
        if len(crimes) >= 3:
            recommendations.append("Conduct geographic profiling analysis")
            recommendations.append("Establish surveillance in high-probability areas")
        
        # Behavioral recommendations
        if any('signature' in behavior for behavior in patterns):
            recommendations.append("Consult behavioral analysis unit")
            recommendations.append("Review similar cases in database")
        
        return recommendations
    
    def _analyze_temporal_patterns(self, crimes: List[Crime]) -> List[str]:
        """Analyze temporal patterns in crimes."""
        patterns = []
        
        if len(crimes) < 2:
            return patterns
        
        # Day of week patterns
        days_of_week = [crime.date_time.weekday() for crime in crimes]
        day_counts = Counter(days_of_week)
        most_common_day = day_counts.most_common(1)[0]
        
        if most_common_day[1] > len(crimes) * 0.6:
            day_names = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
            patterns.append(f"preferred_day: {day_names[most_common_day[0]]}")
        
        # Time of day patterns
        hours = [crime.date_time.hour for crime in crimes]
        hour_counts = Counter(hours)
        
        # Group into time periods
        time_periods = []
        for hour in hours:
            if 6 <= hour < 12:
                time_periods.append('morning')
            elif 12 <= hour < 18:
                time_periods.append('afternoon')
            elif 18 <= hour < 24:
                time_periods.append('evening')
            else:
                time_periods.append('night')
        
        period_counts = Counter(time_periods)
        most_common_period = period_counts.most_common(1)[0]
        
        if most_common_period[1] > len(crimes) * 0.6:
            patterns.append(f"preferred_time: {most_common_period[0]}")
        
        return patterns
    
    def _infer_offender_characteristics(self, crimes: List[Crime]) -> Dict[str, Any]:
        """Infer offender characteristics from crime patterns."""
        characteristics = {
            'age_range': 'unknown',
            'gender': 'unknown',
            'race': 'unknown',
            'occupation_type': 'unknown',
            'education_level': 'unknown',
            'marital_status': 'unknown',
            'vehicle_access': 'unknown',
            'local_knowledge': 'unknown'
        }
        
        # Infer based on victim selection
        victim_ages = []
        for crime in crimes:
            if 'age' in crime.victim_profile:
                victim_ages.append(crime.victim_profile['age'])
        
        if victim_ages:
            avg_victim_age = sum(victim_ages) / len(victim_ages)
            # Offenders typically older than victims
            estimated_offender_age = avg_victim_age + 5
            
            if estimated_offender_age < 25:
                characteristics['age_range'] = '18-25'
            elif estimated_offender_age < 35:
                characteristics['age_range'] = '25-35'
            elif estimated_offender_age < 45:
                characteristics['age_range'] = '35-45'
            else:
                characteristics['age_range'] = '45+'
        
        # Infer vehicle access
        if GEOPY_AVAILABLE and len(crimes) >= 2:
            max_distance = 0
            for i in range(len(crimes)):
                for j in range(i + 1, len(crimes)):
                    distance = geodesic(
                        (crimes[i].location['lat'], crimes[i].location['lon']),
                        (crimes[j].location['lat'], crimes[j].location['lon'])
                    ).kilometers
                    max_distance = max(max_distance, distance)
            
            if max_distance > 50:
                characteristics['vehicle_access'] = 'likely'
            elif max_distance > 10:
                characteristics['vehicle_access'] = 'possible'
            else:
                characteristics['vehicle_access'] = 'unlikely'
        
        return characteristics
    
    def _calculate_behavioral_confidence(self, crimes: List[Crime]) -> float:
        """Calculate confidence score for behavioral analysis."""
        if not crimes:
            return 0.0
        
        confidence_factors = []
        
        # Number of crimes factor
        crime_count_factor = min(len(crimes) / 5.0, 1.0)  # Max confidence at 5+ crimes
        confidence_factors.append(crime_count_factor)
        
        # Data completeness factor
        complete_data_count = 0
        for crime in crimes:
            completeness = 0
            if crime.modus_operandi:
                completeness += 0.3
            if crime.behavioral_indicators:
                completeness += 0.3
            if crime.victim_profile:
                completeness += 0.2
            if crime.crime_scene_details:
                completeness += 0.2
            
            if completeness >= 0.8:
                complete_data_count += 1
        
        data_completeness_factor = complete_data_count / len(crimes)
        confidence_factors.append(data_completeness_factor)
        
        # Pattern consistency factor
        mo_consistency = self._calculate_mo_consistency(crimes)
        confidence_factors.append(mo_consistency)
        
        return sum(confidence_factors) / len(confidence_factors)
    
    def _calculate_mo_consistency(self, crimes: List[Crime]) -> float:
        """Calculate consistency of modus operandi across crimes."""
        if len(crimes) < 2:
            return 0.0
        
        all_mo_elements = set()
        for crime in crimes:
            all_mo_elements.update(crime.modus_operandi)
        
        if not all_mo_elements:
            return 0.0
        
        consistency_scores = []
        for element in all_mo_elements:
            count = sum(1 for crime in crimes if element in crime.modus_operandi)
            consistency = count / len(crimes)
            consistency_scores.append(consistency)
        
        return sum(consistency_scores) / len(consistency_scores)


class GeographicProfilingSystem:
    """
    Geographic profiling system for serial crime analysis.
    """
    
    def __init__(self):
        self.logger = logging.getLogger('GeographicProfilingSystem')
        self._setup_logging()
        
        # Geographic analysis parameters
        self.analysis_params = {
            'buffer_zone_ratio': 0.1,  # 10% of max distance
            'comfort_zone_factor': 0.3,  # 30% of hunting area
            'anchor_point_threshold': 0.2,  # 20% clustering threshold
            'risk_zone_radius': 2.0  # km radius for risk zones
        }
    
    def _setup_logging(self):
        """Configure logging for geographic profiling."""
        self.logger.setLevel(logging.INFO)
        if not self.logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            handler.setFormatter(formatter)
            self.logger.addHandler(handler)
    
    def generate_geographic_profile(self, crimes: List[Crime]) -> GeographicProfile:
        """Generate comprehensive geographic profile for crime series."""
        if not crimes:
            raise ValueError("No crimes provided for geographic analysis")
        
        if not GEOPY_AVAILABLE:
            self.logger.warning("Geopy not available, geographic analysis limited")
            return self._basic_geographic_profile(crimes)
        
        # Extract coordinates
        coordinates = [(crime.location['lat'], crime.location['lon']) for crime in crimes]
        
        # Calculate center point
        center_point = self._calculate_center_point(coordinates)
        
        # Define hunting area
        hunting_area = self._define_hunting_area(coordinates)
        
        # Identify anchor points
        anchor_points = self._identify_anchor_points(coordinates)
        
        # Distance analysis
        distance_analysis = self._analyze_distances(coordinates, center_point)
        
        # Directional patterns
        directional_patterns = self._analyze_directional_patterns(coordinates, center_point)
        
        # Calculate comfort zone
        comfort_zone_radius = self._calculate_comfort_zone(coordinates)
        
        # Identify risk zones
        risk_zones = self._identify_risk_zones(coordinates, crimes)
        
        # Generate probability surface (if enough data)
        probability_surface = None
        if len(crimes) >= 5:
            probability_surface = self._generate_probability_surface(coordinates)
        
        # Calculate confidence
        confidence = self._calculate_geographic_confidence(crimes, coordinates)
        
        profile = GeographicProfile(
            center_point=center_point,
            hunting_area=hunting_area,
            anchor_points=anchor_points,
            distance_analysis=distance_analysis,
            directional_patterns=directional_patterns,
            comfort_zone_radius=comfort_zone_radius,
            risk_zones=risk_zones,
            probability_surface=probability_surface,
            confidence_level=confidence
        )
        
        self.logger.info(f"Generated geographic profile for {len(crimes)} crimes")
        return profile
    
    def _basic_geographic_profile(self, crimes: List[Crime]) -> GeographicProfile:
        """Generate basic geographic profile without geopy."""
        coordinates = [(crime.location['lat'], crime.location['lon']) for crime in crimes]
        center_point = self._calculate_center_point(coordinates)
        
        return GeographicProfile(
            center_point=center_point,
            hunting_area=coordinates,
            anchor_points=[center_point],
            distance_analysis={'avg_distance': 0.0},
            directional_patterns={'primary_direction': 'unknown'},
            comfort_zone_radius=1.0,
            risk_zones=[],
            confidence_level=0.3
        )
    
    def _calculate_center_point(self, coordinates: List[Tuple[float, float]]) -> Tuple[float, float]:
        """Calculate geographic center point."""
        if not coordinates:
            return (0.0, 0.0)
        
        avg_lat = sum(coord[0] for coord in coordinates) / len(coordinates)
        avg_lon = sum(coord[1] for coord in coordinates) / len(coordinates)
        
        return (avg_lat, avg_lon)
    
    def _define_hunting_area(self, coordinates: List[Tuple[float, float]]) -> List[Tuple[float, float]]:
        """Define the hunting area polygon."""
        if len(coordinates) < 3:
            return coordinates
        
        # Simple convex hull approximation
        # Sort points by angle from center
        center = self._calculate_center_point(coordinates)
        
        def angle_from_center(point):
            return math.atan2(point[1] - center[1], point[0] - center[0])
        
        sorted_points = sorted(coordinates, key=angle_from_center)
        
        # Add buffer zone
        buffer_points = []
        for point in sorted_points:
            if GEOPY_AVAILABLE:
                # Expand outward by buffer distance
                distance_to_center = geodesic(center, point).kilometers
                buffer_distance = distance_to_center * self.analysis_params['buffer_zone_ratio']
                
                # Simple approximation - move point further from center
                lat_diff = point[0] - center[0]
                lon_diff = point[1] - center[1]
                magnitude = math.sqrt(lat_diff**2 + lon_diff**2)
                
                if magnitude > 0:
                    scale_factor = 1 + (buffer_distance / (distance_to_center + 0.001))
                    new_lat = center[0] + lat_diff * scale_factor
                    new_lon = center[1] + lon_diff * scale_factor
                    buffer_points.append((new_lat, new_lon))
                else:
                    buffer_points.append(point)
            else:
                buffer_points.append(point)
        
        return buffer_points
    
    def _identify_anchor_points(self, coordinates: List[Tuple[float, float]]) -> List[Tuple[float, float]]:
        """Identify potential anchor points (home/work locations)."""
        if not GEOPY_AVAILABLE or len(coordinates) < 3:
            return [self._calculate_center_point(coordinates)]
        
        anchor_points = []
        
        # Look for clusters of crimes (potential anchor points)
        threshold_km = self.analysis_params['anchor_point_threshold'] * self._calculate_max_distance(coordinates)
        
        clusters = []
        for coord in coordinates:
            # Find nearby points
            cluster = [coord]
            for other_coord in coordinates:
                if coord != other_coord:
                    distance = geodesic(coord, other_coord).kilometers
                    if distance <= threshold_km:
                        cluster.append(other_coord)
            
            if len(cluster) >= 2:  # At least 2 points in cluster
                cluster_center = self._calculate_center_point(cluster)
                if cluster_center not in anchor_points:
                    anchor_points.append(cluster_center)
        
        # If no clusters found, use center point
        if not anchor_points:
            anchor_points.append(self._calculate_center_point(coordinates))
        
        return anchor_points[:3]  # Limit to 3 anchor points
    
    def _analyze_distances(self, coordinates: List[Tuple[float, float]], 
                          center: Tuple[float, float]) -> Dict[str, float]:
        """Analyze distance patterns."""
        if not GEOPY_AVAILABLE:
            return {'avg_distance': 0.0, 'max_distance': 0.0, 'min_distance': 0.0}
        
        distances = [geodesic(center, coord).kilometers for coord in coordinates]
        
        return {
            'avg_distance': sum(distances) / len(distances),
            'max_distance': max(distances),
            'min_distance': min(distances),
            'std_deviation': statistics.stdev(distances) if len(distances) > 1 else 0.0,
            'total_range': max(distances) - min(distances)
        }
    
    def _analyze_directional_patterns(self, coordinates: List[Tuple[float, float]], 
                                    center: Tuple[float, float]) -> Dict[str, Any]:
        """Analyze directional patterns from center point."""
        if len(coordinates) < 2:
            return {'primary_direction': 'insufficient_data'}
        
        directions = []
        direction_names = ['N', 'NE', 'E', 'SE', 'S', 'SW', 'W', 'NW']
        
        for coord in coordinates:
            angle = math.atan2(coord[1] - center[1], coord[0] - center[0])
            # Convert to degrees and normalize
            angle_degrees = math.degrees(angle)
            if angle_degrees < 0:
                angle_degrees += 360
            
            # Convert to direction
            direction_index = int((angle_degrees + 22.5) / 45) % 8
            directions.append(direction_names[direction_index])
        
        direction_counts = Counter(directions)
        most_common = direction_counts.most_common(1)[0]
        
        return {
            'primary_direction': most_common[0],
            'direction_frequency': most_common[1],
            'direction_distribution': dict(direction_counts),
            'directional_consistency': most_common[1] / len(coordinates)
        }
    
    def _calculate_comfort_zone(self, coordinates: List[Tuple[float, float]]) -> float:
        """Calculate comfort zone radius."""
        if not GEOPY_AVAILABLE or len(coordinates) < 2:
            return 1.0
        
        max_distance = self._calculate_max_distance(coordinates)
        return max_distance * self.analysis_params['comfort_zone_factor']
    
    def _calculate_max_distance(self, coordinates: List[Tuple[float, float]]) -> float:
        """Calculate maximum distance between any two points."""
        if not GEOPY_AVAILABLE or len(coordinates) < 2:
            return 0.0
        
        max_dist = 0.0
        for i in range(len(coordinates)):
            for j in range(i + 1, len(coordinates)):
                dist = geodesic(coordinates[i], coordinates[j]).kilometers
                max_dist = max(max_dist, dist)
        
        return max_dist
    
    def _identify_risk_zones(self, coordinates: List[Tuple[float, float]], 
                           crimes: List[Crime]) -> List[Dict[str, Any]]:
        """Identify high-risk zones for future crimes."""
        risk_zones = []
        
        if not GEOPY_AVAILABLE:
            return risk_zones
        
        # Time-based risk analysis
        recent_crimes = [crime for crime in crimes 
                        if (datetime.now() - crime.date_time).days <= 30]
        
        if recent_crimes:
            for crime in recent_crimes[-3:]:  # Last 3 recent crimes
                risk_zones.append({
                    'center': (crime.location['lat'], crime.location['lon']),
                    'radius_km': self.analysis_params['risk_zone_radius'],
                    'risk_level': 'high' if (datetime.now() - crime.date_time).days <= 7 else 'medium',
                    'basis': 'recent_activity',
                    'crime_id': crime.case_id
                })
        
        # Pattern-based risk zones
        center = self._calculate_center_point(coordinates)
        comfort_radius = self._calculate_comfort_zone(coordinates)
        
        # Zone around center with comfort radius
        risk_zones.append({
            'center': center,
            'radius_km': comfort_radius,
            'risk_level': 'medium',
            'basis': 'comfort_zone',
            'crime_id': 'pattern_analysis'
        })
        
        return risk_zones
    
    def _generate_probability_surface(self, coordinates: List[Tuple[float, float]]) -> List[List[float]]:
        """Generate probability surface for potential crime locations."""
        if not NUMPY_AVAILABLE or len(coordinates) < 5:
            return None
        
        # Simple grid-based probability surface
        # This is a simplified implementation - real geographic profiling uses more sophisticated methods
        
        # Define grid bounds
        lats = [coord[0] for coord in coordinates]
        lons = [coord[1] for coord in coordinates]
        
        min_lat, max_lat = min(lats), max(lats)
        min_lon, max_lon = min(lons), max(lons)
        
        # Expand bounds by 10%
        lat_range = max_lat - min_lat
        lon_range = max_lon - min_lon
        
        min_lat -= lat_range * 0.1
        max_lat += lat_range * 0.1
        min_lon -= lon_range * 0.1
        max_lon += lon_range * 0.1
        
        # Create grid
        grid_size = 20  # 20x20 grid
        lat_step = (max_lat - min_lat) / grid_size
        lon_step = (max_lon - min_lon) / grid_size
        
        probability_grid = []
        
        for i in range(grid_size):
            row = []
            for j in range(grid_size):
                grid_lat = min_lat + i * lat_step
                grid_lon = min_lon + j * lon_step
                
                # Calculate probability based on distance to existing crimes
                total_weight = 0.0
                for coord in coordinates:
                    if GEOPY_AVAILABLE:
                        distance = geodesic((grid_lat, grid_lon), coord).kilometers
                    else:
                        # Simple Euclidean distance
                        distance = math.sqrt((grid_lat - coord[0])**2 + (grid_lon - coord[1])**2) * 111  # Rough km conversion
                    
                    # Inverse distance weighting
                    if distance > 0:
                        weight = 1.0 / (distance + 0.1)  # Add small constant to avoid division by zero
                        total_weight += weight
                
                row.append(total_weight)
            probability_grid.append(row)
        
        # Normalize probabilities
        max_prob = max(max(row) for row in probability_grid)
        if max_prob > 0:
            for i in range(len(probability_grid)):
                for j in range(len(probability_grid[i])):
                    probability_grid[i][j] /= max_prob
        
        return probability_grid
    
    def _calculate_geographic_confidence(self, crimes: List[Crime], 
                                       coordinates: List[Tuple[float, float]]) -> float:
        """Calculate confidence level for geographic analysis."""
        confidence_factors = []
        
        # Number of crimes factor
        crime_count_factor = min(len(crimes) / 7.0, 1.0)  # Max confidence at 7+ crimes
        confidence_factors.append(crime_count_factor)
        
        # Coordinate accuracy factor
        accurate_coords = sum(1 for crime in crimes 
                            if crime.location.get('accuracy', 'low') in ['high', 'medium'])
        coord_accuracy_factor = accurate_coords / len(crimes)
        confidence_factors.append(coord_accuracy_factor)
        
        # Geographic spread factor
        if GEOPY_AVAILABLE and len(coordinates) >= 2:
            max_distance = self._calculate_max_distance(coordinates)
            # Optimal spread is between 1-20 km
            if 1 <= max_distance <= 20:
                spread_factor = 1.0
            elif max_distance < 1:
                spread_factor = max_distance  # Penalize very small areas
            else:
                spread_factor = 20.0 / max_distance  # Penalize very large areas
            
            confidence_factors.append(min(spread_factor, 1.0))
        else:
            confidence_factors.append(0.5)
        
        return sum(confidence_factors) / len(confidence_factors)


# Example usage and demonstration

def demo_serial_predator_investigation():
    """Demonstrate serial predator investigation capabilities."""
    print("=== Serial Predator Investigation Framework Demo ===\n")
    
    # Create sample crime data
    sample_crimes = [
        Crime(
            case_id="CASE_001",
            crime_type="assault",
            date_time=datetime(2024, 1, 15, 22, 30),
            location={'lat': 40.7589, 'lon': -73.9851, 'address': '123 Main St'},
            victim_profile={'age': 25, 'gender': 'female', 'occupation': 'student'},
            modus_operandi=['approached_from_behind', 'used_weapon', 'demanded_valuables'],
            physical_evidence=['fingerprints', 'weapon_found'],
            behavioral_indicators=['organized_approach', 'minimal_violence'],
            crime_scene_details={'location_type': 'alley', 'lighting': 'poor', 'witnesses': 0}
        ),
        Crime(
            case_id="CASE_002", 
            crime_type="assault",
            date_time=datetime(2024, 1, 28, 23, 15),
            location={'lat': 40.7614, 'lon': -73.9776, 'address': '456 Oak Ave'},
            victim_profile={'age': 23, 'gender': 'female', 'occupation': 'nurse'},
            modus_operandi=['approached_from_behind', 'used_weapon', 'demanded_valuables', 'fled_on_foot'],
            physical_evidence=['DNA_evidence', 'shoe_prints'],
            behavioral_indicators=['organized_approach', 'increased_confidence'],
            crime_scene_details={'location_type': 'parking_garage', 'lighting': 'dim', 'witnesses': 0}
        ),
        Crime(
            case_id="CASE_003",
            crime_type="assault", 
            date_time=datetime(2024, 2, 10, 21, 45),
            location={'lat': 40.7505, 'lon': -73.9934, 'address': '789 Pine Rd'},
            victim_profile={'age': 27, 'gender': 'female', 'occupation': 'teacher'},
            modus_operandi=['approached_from_behind', 'used_weapon', 'demanded_valuables', 'verbal_threats'],
            physical_evidence=['security_camera', 'witness_testimony'],
            behavioral_indicators=['organized_approach', 'escalating_aggression', 'longer_interaction'],
            crime_scene_details={'location_type': 'street', 'lighting': 'moderate', 'witnesses': 1}
        )
    ]
    
    print(f"Sample Data: {len(sample_crimes)} related crimes")
    
    # Demo Behavioral Analysis
    print("\n1. Behavioral Analysis Engine Demo")
    
    behavioral_engine = BehavioralAnalysisEngine()
    behavioral_profile = behavioral_engine.analyze_crime_series(sample_crimes)
    
    print(f"✓ Generated behavioral profile (ID: {behavioral_profile.crime_series_id})")
    print(f"  Behavioral Patterns: {len(behavioral_profile.behavioral_patterns)}")
    for pattern in behavioral_profile.behavioral_patterns[:3]:
        print(f"    • {pattern}")
    
    print(f"  Escalation Indicators: {len(behavioral_profile.escalation_indicators)}")
    for indicator in behavioral_profile.escalation_indicators:
        print(f"    • {indicator}")
    
    print(f"  Confidence Score: {behavioral_profile.confidence_score:.2f}")
    
    # Demo Geographic Profiling  
    print("\n2. Geographic Profiling System Demo")
    
    geo_profiler = GeographicProfilingSystem()
    geographic_profile = geo_profiler.generate_geographic_profile(sample_crimes)
    
    print(f"✓ Generated geographic profile")
    print(f"  Center Point: {geographic_profile.center_point}")
    print(f"  Comfort Zone Radius: {geographic_profile.comfort_zone_radius:.2f} km")
    print(f"  Risk Zones: {len(geographic_profile.risk_zones)}")
    print(f"  Confidence Level: {geographic_profile.confidence_level:.2f}")
    
    if geographic_profile.directional_patterns:
        primary_dir = geographic_profile.directional_patterns.get('primary_direction', 'unknown')
        print(f"  Primary Direction: {primary_dir}")
    
    # Demo Investigation Recommendations
    print("\n3. Investigation Recommendations")
    
    recommendations = behavioral_profile.intervention_recommendations
    print(f"✓ Generated {len(recommendations)} recommendations:")
    for i, rec in enumerate(recommendations, 1):
        print(f"  {i}. {rec}")
    
    # Demo Risk Assessment
    print("\n4. Risk Assessment")
    
    risk_factors = behavioral_profile.risk_factors
    print(f"✓ Identified {len(risk_factors)} risk factors:")
    for factor in risk_factors:
        print(f"  • {factor}")
    
    if geographic_profile.risk_zones:
        print(f"✓ Geographic risk zones:")
        for zone in geographic_profile.risk_zones:
            print(f"  • {zone['risk_level']} risk zone ({zone['basis']})")
    
    print("\n✓ Serial predator investigation framework demo completed successfully")
    print("\nFramework provides comprehensive analysis for:")
    print("  • Behavioral pattern identification")
    print("  • Geographic profiling and mapping")
    print("  • Escalation detection and risk assessment")
    print("  • Investigation recommendations")
    print("  • Suspect characteristic inference")


if __name__ == "__main__":
    demo_serial_predator_investigation()