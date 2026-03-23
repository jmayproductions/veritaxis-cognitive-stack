"""
Counter-Surveillance and Operational Security Framework

This module implements comprehensive counter-surveillance techniques, 
handler failover systems, and operational security measures for 
intelligence operations and security training.

Author: Veritaxis Logic Framework
Version: 1.0
Domain: Field Tradecraft Simulation / Security Training
"""

import json
import random
import math
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional, Any, Union
from dataclasses import dataclass, field
from enum import Enum
import hashlib


class SurveillanceLevel(Enum):
    NONE = "none"
    LIGHT = "light"
    MODERATE = "moderate"
    HEAVY = "heavy"
    HOSTILE = "hostile"


class CounterMeasureType(Enum):
    ROUTE_VARIATION = "route_variation"
    TIME_DILATION = "time_dilation"
    REFLECTIVE_AUDIT = "reflective_audit"
    LOOP_BACK = "loop_back"
    TRANSPORT_VARIATION = "transport_variation"
    DECOY_DEPLOYMENT = "decoy_deployment"


class HandlerStatus(Enum):
    ACTIVE = "active"
    COMPROMISED = "compromised"
    MISSING = "missing"
    BURNED = "burned"
    REASSIGNED = "reassigned"


class StressLevel(Enum):
    LOW = "low"           # 0-30
    MODERATE = "moderate" # 31-60
    HIGH = "high"         # 61-85
    CRITICAL = "critical" # 86-100


@dataclass
class SurveillanceEvent:
    """Surveillance detection event"""
    event_id: str
    timestamp: datetime
    location: str
    surveillance_indicators: List[str]
    confidence_level: float  # 0.0-1.0
    threat_assessment: SurveillanceLevel
    countermeasures_applied: List[CounterMeasureType]
    

@dataclass
class RouteProfile:
    """Route analysis and variation tracking"""
    route_id: str
    origin: str
    destination: str
    typical_duration: int  # minutes
    transport_methods: List[str]
    usage_frequency: Dict[str, int]  # Date -> count
    known_chokepoints: List[str]
    surveillance_risk: float  # 0.0-1.0
    

@dataclass
class HandlerProfile:
    """Handler operational profile"""
    handler_id: str
    status: HandlerStatus
    last_contact: Optional[datetime]
    communication_schedule: Dict[str, Any]
    missed_checkins: int
    backup_handlers: List[str]
    emergency_protocols: List[str]
    

@dataclass
class AssetStressProfile:
    """Asset psychological stress monitoring"""
    asset_id: str
    current_stress_level: float  # 0-100
    stress_factors: Dict[str, float]
    loyalty_score: float  # 0.0-1.0
    collapse_risk: float  # 0.0-1.0
    last_assessment: datetime
    psychological_interventions: List[Dict[str, Any]]


class CounterSurveillanceSystem:
    """
    Physical Surveillance Counterplay Logic implementing
    systematic counter-surveillance, handler security, and
    operational stress management
    """
    
    def __init__(self):
        self.surveillance_events: Dict[str, SurveillanceEvent] = {}
        self.route_profiles: Dict[str, RouteProfile] = {}
        self.handler_profiles: Dict[str, HandlerProfile] = {}
        self.asset_stress_profiles: Dict[str, AssetStressProfile] = {}
        self.operation_log: List[Dict[str, Any]] = []
        self.countermeasure_tactics = self._initialize_countermeasure_tactics()
        
    def detect_surveillance(self, 
                          location: str,
                          indicators: List[str],
                          confidence_factors: Dict[str, float]) -> SurveillanceEvent:
        """
        Detect and assess surveillance based on indicators
        """
        event_id = self._generate_event_id()
        
        # Calculate confidence level
        confidence = self._calculate_surveillance_confidence(indicators, confidence_factors)
        
        # Assess threat level
        threat_level = self._assess_threat_level(confidence, indicators)
        
        # Recommend countermeasures
        recommended_countermeasures = self._recommend_countermeasures(threat_level, indicators)
        
        event = SurveillanceEvent(
            event_id=event_id,
            timestamp=datetime.now(),
            location=location,
            surveillance_indicators=indicators,
            confidence_level=confidence,
            threat_assessment=threat_level,
            countermeasures_applied=recommended_countermeasures
        )
        
        self.surveillance_events[event_id] = event
        
        self._log_operation({
            'action': 'surveillance_detected',
            'event_id': event_id,
            'timestamp': datetime.now(),
            'location': location,
            'confidence': confidence,
            'threat_level': threat_level.value,
            'indicators_count': len(indicators)
        })
        
        return event
    
    def execute_route_variation(self, 
                              route_id: str,
                              current_usage: Dict[str, int]) -> Dict[str, Any]:
        """
        Route Variation Logic:
        - Never use same exit/entry 3x in a week
        - Vary transport method: car → walk → ride-share
        """
        if route_id not in self.route_profiles:
            # Create new route profile
            self.route_profiles[route_id] = RouteProfile(
                route_id=route_id,
                origin="Unknown",
                destination="Unknown", 
                typical_duration=30,
                transport_methods=["car", "walk", "ride-share", "public_transit"],
                usage_frequency={},
                known_chokepoints=[],
                surveillance_risk=0.5
            )
        
        route = self.route_profiles[route_id]
        
        # Update usage frequency
        today = datetime.now().strftime('%Y-%m-%d')
        route.usage_frequency[today] = current_usage.get(today, 0) + 1
        
        # Check for overuse (3x+ in a week)
        week_usage = self._get_week_usage(route.usage_frequency)
        overuse_detected = week_usage >= 3
        
        recommendations = {
            'route_id': route_id,
            'overuse_detected': overuse_detected,
            'current_week_usage': week_usage,
            'recommended_actions': [],
            'alternative_routes': [],
            'transport_recommendations': []
        }
        
        if overuse_detected:
            recommendations['recommended_actions'].extend([
                'Suspend route for 72 hours',
                'Use alternative transportation methods',
                'Consider decoy movements'
            ])
            
        # Transport method recommendations
        last_transport = current_usage.get('last_transport', 'car')
        if last_transport == 'car':
            recommendations['transport_recommendations'] = ['walk', 'ride-share']
        elif last_transport == 'walk':
            recommendations['transport_recommendations'] = ['car', 'public_transit']
        else:
            recommendations['transport_recommendations'] = ['car', 'walk']
            
        # Update surveillance risk
        route.surveillance_risk = min(1.0, route.surveillance_risk + (0.1 if overuse_detected else -0.05))
        
        self._log_operation({
            'action': 'route_variation_executed',
            'route_id': route_id,
            'timestamp': datetime.now(),
            'overuse_detected': overuse_detected,
            'week_usage': week_usage,
            'surveillance_risk': route.surveillance_risk
        })
        
        return recommendations
    
    def execute_time_dilation(self, 
                            planned_duration: int,
                            dilation_tactics: List[str]) -> Dict[str, Any]:
        """
        Time Dilation:
        - Leave early but stall intentionally (false stop)
        - Sync patterns to throw off predictive AI
        """
        base_dilation = random.uniform(0.2, 0.5)  # 20-50% time increase
        
        # Apply tactic-specific modifiers
        tactic_modifiers = {
            'false_stop': 0.3,
            'route_extension': 0.4,
            'random_pause': 0.2,
            'decoy_destination': 0.6,
            'counter_rhythm': 0.25
        }
        
        total_modifier = base_dilation
        for tactic in dilation_tactics:
            if tactic in tactic_modifiers:
                total_modifier += tactic_modifiers[tactic]
                
        # Calculate new duration
        dilated_duration = int(planned_duration * (1 + total_modifier))
        
        # Generate specific tactical recommendations
        tactical_actions = []
        for tactic in dilation_tactics:
            if tactic == 'false_stop':
                tactical_actions.append('Stop at coffee shop for 10-15 minutes')
            elif tactic == 'route_extension':
                tactical_actions.append('Take longer route with 2-3 unnecessary turns')
            elif tactic == 'random_pause':
                tactical_actions.append('Pause to check phone/tie shoes at random intervals')
            elif tactic == 'decoy_destination':
                tactical_actions.append('Visit unrelated location before actual destination')
            elif tactic == 'counter_rhythm':
                tactical_actions.append('Alter walking pace and timing patterns')
                
        result = {
            'planned_duration': planned_duration,
            'dilated_duration': dilated_duration,
            'time_increase_percent': int(total_modifier * 100),
            'tactics_applied': dilation_tactics,
            'tactical_actions': tactical_actions,
            'surveillance_confusion_factor': min(0.9, total_modifier)
        }
        
        self._log_operation({
            'action': 'time_dilation_executed',
            'timestamp': datetime.now(),
            'planned_duration': planned_duration,
            'dilated_duration': dilated_duration,
            'tactics_count': len(dilation_tactics)
        })
        
        return result
    
    def execute_reflective_audit(self, environment_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Reflective Surface Audit:
        - Use windows, car bumpers, screens
        - Observe anomalies in walk rhythm or angle shift
        """
        available_surfaces = environment_data.get('reflective_surfaces', [])
        crowd_density = environment_data.get('crowd_density', 'medium')
        lighting_conditions = environment_data.get('lighting', 'normal')
        
        # Calculate audit effectiveness
        effectiveness_factors = {
            'surface_count': min(len(available_surfaces) * 0.2, 1.0),
            'crowd_density': {'low': 0.8, 'medium': 0.6, 'high': 0.3}.get(crowd_density, 0.6),
            'lighting': {'poor': 0.3, 'normal': 0.7, 'good': 0.9}.get(lighting_conditions, 0.7)
        }
        
        overall_effectiveness = sum(effectiveness_factors.values()) / len(effectiveness_factors)
        
        # Simulate surveillance detection
        detection_probability = overall_effectiveness * 0.8
        surveillance_detected = random.random() < detection_probability
        
        # Generate specific observations
        observations = []
        if surveillance_detected:
            observations.extend([
                'Same individual visible in multiple reflective surfaces',
                'Anomalous walking rhythm matching operator pace',
                'Consistent distance maintenance across route changes'
            ])
        else:
            observations.append('No anomalous patterns detected in reflective surfaces')
            
        # Recommendations
        recommendations = []
        if overall_effectiveness < 0.5:
            recommendations.extend([
                'Seek environment with better reflective surface availability',
                'Adjust route to include more window-lined streets',
                'Use mobile device screen as portable reflective surface'
            ])
            
        result = {
            'audit_effectiveness': overall_effectiveness,
            'surveillance_detected': surveillance_detected,
            'detection_probability': detection_probability,
            'observations': observations,
            'recommendations': recommendations,
            'surface_utilization': len(available_surfaces)
        }
        
        self._log_operation({
            'action': 'reflective_audit_executed',
            'timestamp': datetime.now(),
            'effectiveness': overall_effectiveness,
            'surveillance_detected': surveillance_detected,
            'surfaces_used': len(available_surfaces)
        })
        
        return result
    
    def execute_loop_back_maneuver(self, route_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Loop Back Maneuver:
        - Double back through narrow street or blind curve
        - If same tail reappears: confirmation protocol = 80%+
        """
        maneuver_locations = route_data.get('potential_locations', [])
        current_surveillance_confidence = route_data.get('surveillance_confidence', 0.3)
        
        # Select optimal loop-back location
        optimal_location = self._select_loopback_location(maneuver_locations)
        
        # Simulate maneuver execution
        execution_success = random.random() < 0.85  # 85% success rate
        
        if execution_success:
            # Simulate tail detection
            tail_reappears = random.random() < (current_surveillance_confidence + 0.2)
            
            if tail_reappears:
                confirmation_confidence = 0.8 + random.uniform(0.0, 0.15)
                surveillance_confirmed = True
            else:
                confirmation_confidence = max(0.0, current_surveillance_confidence - 0.3)
                surveillance_confirmed = False
        else:
            # Maneuver failed due to environmental factors
            confirmation_confidence = current_surveillance_confidence
            surveillance_confirmed = False
            
        # Generate tactical recommendations
        recommendations = []
        if surveillance_confirmed:
            recommendations.extend([
                'Initiate advanced counter-surveillance protocols',
                'Consider aborting current operation',
                'Deploy decoy movements',
                'Switch to backup communication methods'
            ])
        elif not execution_success:
            recommendations.extend([
                'Retry maneuver at next suitable location',
                'Consider alternative detection methods',
                'Maintain heightened awareness'
            ])
        else:
            recommendations.append('Continue monitoring for surveillance indicators')
            
        result = {
            'maneuver_location': optimal_location,
            'execution_success': execution_success,
            'tail_reappears': tail_reappears if execution_success else False,
            'confirmation_confidence': confirmation_confidence,
            'surveillance_confirmed': surveillance_confirmed,
            'recommendations': recommendations,
            'next_actions': self._determine_next_actions(surveillance_confirmed)
        }
        
        self._log_operation({
            'action': 'loop_back_executed',
            'timestamp': datetime.now(),
            'location': optimal_location,
            'execution_success': execution_success,
            'surveillance_confirmed': surveillance_confirmed,
            'confidence': confirmation_confidence
        })
        
        return result
    
    def monitor_handler_status(self, handler_id: str, checkin_data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Monitor handler status and detect compromise/missing scenarios
        """
        if handler_id not in self.handler_profiles:
            # Create new handler profile
            self.handler_profiles[handler_id] = HandlerProfile(
                handler_id=handler_id,
                status=HandlerStatus.ACTIVE,
                last_contact=datetime.now(),
                communication_schedule={'frequency': 'weekly', 'day': 'tuesday'},
                missed_checkins=0,
                backup_handlers=[],
                emergency_protocols=['echo_mode', 'signal_drift', 'proxy_bounce']
            )
        
        handler = self.handler_profiles[handler_id]
        
        if checkin_data:
            # Handler checked in
            handler.last_contact = datetime.now()
            handler.missed_checkins = 0
            handler.status = HandlerStatus.ACTIVE
            
            status_result = {
                'handler_id': handler_id,
                'status': handler.status.value,
                'last_contact': handler.last_contact.isoformat(),
                'missed_checkins': 0,
                'alert_level': 'normal',
                'recommended_actions': ['Continue normal operations']
            }
        else:
            # Check for missed checkins
            expected_checkin = self._calculate_expected_checkin(handler)
            time_since_checkin = datetime.now() - (handler.last_contact or datetime.now())
            
            if time_since_checkin > expected_checkin:
                handler.missed_checkins += 1
                
                # Determine handler status based on missed checkins
                if handler.missed_checkins >= 3:
                    handler.status = HandlerStatus.MISSING
                    alert_level = 'critical'
                    recommended_actions = self._get_missing_handler_protocols(handler)
                elif handler.missed_checkins >= 2:
                    handler.status = HandlerStatus.COMPROMISED
                    alert_level = 'high'
                    recommended_actions = self._get_compromised_handler_protocols(handler)
                else:
                    alert_level = 'medium'
                    recommended_actions = ['Attempt alternative communication methods']
                    
                status_result = {
                    'handler_id': handler_id,
                    'status': handler.status.value,
                    'last_contact': handler.last_contact.isoformat() if handler.last_contact else None,
                    'missed_checkins': handler.missed_checkins,
                    'time_since_checkin_hours': int(time_since_checkin.total_seconds() / 3600),
                    'alert_level': alert_level,
                    'recommended_actions': recommended_actions
                }
            else:
                status_result = {
                    'handler_id': handler_id,
                    'status': handler.status.value,
                    'last_contact': handler.last_contact.isoformat(),
                    'missed_checkins': handler.missed_checkins,
                    'alert_level': 'normal',
                    'recommended_actions': ['Monitor for next scheduled checkin']
                }
        
        self._log_operation({
            'action': 'handler_status_monitored',
            'handler_id': handler_id,
            'timestamp': datetime.now(),
            'status': handler.status.value,
            'missed_checkins': handler.missed_checkins,
            'alert_level': status_result['alert_level']
        })
        
        return status_result
    
    def calculate_asset_stress_level(self, 
                                   asset_id: str,
                                   stress_factors: Dict[str, float]) -> AssetStressProfile:
        """
        Stress Load Simulator for loyalty/collapse prediction
        
        Formula:
        stress_level = 0.25 * silence + 0.25 * isolation + 0.25 * perceived_risk +
                      0.15 * sleep_deprivation + 0.10 * moral_compromise_index
        """
        if asset_id not in self.asset_stress_profiles:
            self.asset_stress_profiles[asset_id] = AssetStressProfile(
                asset_id=asset_id,
                current_stress_level=30.0,  # Baseline stress
                stress_factors={},
                loyalty_score=0.7,
                collapse_risk=0.2,
                last_assessment=datetime.now(),
                psychological_interventions=[]
            )
        
        profile = self.asset_stress_profiles[asset_id]
        
        # Extract stress factors (normalized to 0-100)
        handler_silence = stress_factors.get('handler_silence_hours', 0)
        isolation_score = stress_factors.get('personal_isolation', 0)
        perceived_risk = stress_factors.get('risk_perception', 0)
        sleep_deprivation = stress_factors.get('sleep_deprivation', 0)
        moral_compromise = stress_factors.get('moral_compromise_index', 0)
        
        # Calculate stress level using the formula
        stress_level = (
            0.25 * min(handler_silence / 24, 100) +  # Normalize hours to 0-100
            0.25 * isolation_score +
            0.25 * perceived_risk +
            0.15 * sleep_deprivation +
            0.10 * moral_compromise
        )
        
        profile.current_stress_level = min(100.0, max(0.0, stress_level))
        profile.stress_factors = stress_factors.copy()
        profile.last_assessment = datetime.now()
        
        # Calculate loyalty impact
        if profile.current_stress_level > 70:
            loyalty_impact = -0.02 * (profile.current_stress_level - 70)
            profile.loyalty_score = max(0.0, profile.loyalty_score + loyalty_impact)
            
        # Calculate collapse risk
        profile.collapse_risk = min(1.0, profile.current_stress_level / 100 * 0.8)
        
        # Determine stress classification
        if profile.current_stress_level >= 86:
            stress_classification = StressLevel.CRITICAL
            interventions_needed = [
                'Immediate handler reconnect',
                'Psychological reinforcement',
                'Emergency support protocols',
                'Consider extraction'
            ]
        elif profile.current_stress_level >= 61:
            stress_classification = StressLevel.HIGH
            interventions_needed = [
                'Enhanced communication frequency',
                'Reassurance protocols',
                'Risk mitigation briefing'
            ]
        elif profile.current_stress_level >= 31:
            stress_classification = StressLevel.MODERATE
            interventions_needed = [
                'Regular check-ins',
                'Stress monitoring',
                'Performance support'
            ]
        else:
            stress_classification = StressLevel.LOW
            interventions_needed = ['Continue normal protocols']
            
        # Check for loyalty collapse imminent
        loyalty_collapse_imminent = profile.current_stress_level > 85
        
        self._log_operation({
            'action': 'asset_stress_calculated',
            'asset_id': asset_id,
            'timestamp': datetime.now(),
            'stress_level': profile.current_stress_level,
            'stress_classification': stress_classification.value,
            'loyalty_score': profile.loyalty_score,
            'collapse_risk': profile.collapse_risk,
            'loyalty_collapse_imminent': loyalty_collapse_imminent
        })
        
        return profile
    
    def deploy_decoy_tactics(self, tactic_type: str, location: str) -> Dict[str, Any]:
        """
        Deploy bait & confuse tactics for counter-surveillance
        """
        decoy_tactics = {
            'fake_wallet': {
                'description': 'Drop fake wallet with half-burn ID',
                'outcome': 'Initiates misdirection investigation',
                'delay_window_hours': random.randint(48, 96),  # 2-4 days
                'effectiveness': 0.7,
                'risk_level': 'medium'
            },
            'burner_phone': {
                'description': 'Leave burner phone in cafe',
                'outcome': 'Triggers comm triangulation search',
                'delay_window_hours': random.randint(1, 2),  # 1-2 hours
                'effectiveness': 0.8,
                'risk_level': 'high'
            },
            'decoy_destination': {
                'description': 'Ride-share to decoy location',
                'outcome': 'Misplaces tracking vector',
                'delay_window_hours': random.randint(6, 12),  # 6-12 hours
                'effectiveness': 0.6,
                'risk_level': 'low'
            }
        }
        
        if tactic_type not in decoy_tactics:
            raise ValueError(f"Unknown decoy tactic: {tactic_type}")
            
        tactic = decoy_tactics[tactic_type]
        
        # Simulate deployment
        deployment_success = random.random() < tactic['effectiveness']
        
        result = {
            'tactic_type': tactic_type,
            'location': location,
            'deployment_success': deployment_success,
            'description': tactic['description'],
            'expected_outcome': tactic['outcome'],
            'delay_window_hours': tactic['delay_window_hours'],
            'estimated_effectiveness': tactic['effectiveness'],
            'risk_level': tactic['risk_level'],
            'deployment_time': datetime.now().isoformat(),
            'expected_effect_time': (datetime.now() + timedelta(hours=tactic['delay_window_hours'])).isoformat()
        }
        
        self._log_operation({
            'action': 'decoy_tactic_deployed',
            'tactic_type': tactic_type,
            'location': location,
            'timestamp': datetime.now(),
            'deployment_success': deployment_success,
            'delay_window_hours': tactic['delay_window_hours']
        })
        
        return result
    
    def _initialize_countermeasure_tactics(self) -> Dict[CounterMeasureType, Dict[str, Any]]:
        """Initialize countermeasure tactics database"""
        return {
            CounterMeasureType.ROUTE_VARIATION: {
                'effectiveness': 0.7,
                'complexity': 'low',
                'time_cost': 'medium',
                'detection_risk': 'low'
            },
            CounterMeasureType.TIME_DILATION: {
                'effectiveness': 0.6,
                'complexity': 'low',
                'time_cost': 'high',
                'detection_risk': 'low'
            },
            CounterMeasureType.REFLECTIVE_AUDIT: {
                'effectiveness': 0.8,
                'complexity': 'medium',
                'time_cost': 'low',
                'detection_risk': 'medium'
            },
            CounterMeasureType.LOOP_BACK: {
                'effectiveness': 0.9,
                'complexity': 'high',
                'time_cost': 'medium',
                'detection_risk': 'high'
            },
            CounterMeasureType.TRANSPORT_VARIATION: {
                'effectiveness': 0.7,
                'complexity': 'low',
                'time_cost': 'medium',
                'detection_risk': 'low'
            },
            CounterMeasureType.DECOY_DEPLOYMENT: {
                'effectiveness': 0.8,
                'complexity': 'high',
                'time_cost': 'high',
                'detection_risk': 'high'
            }
        }
    
    def _calculate_surveillance_confidence(self, 
                                         indicators: List[str],
                                         confidence_factors: Dict[str, float]) -> float:
        """Calculate surveillance detection confidence"""
        base_confidence = len(indicators) * 0.1
        
        # Apply confidence factors
        for factor, weight in confidence_factors.items():
            base_confidence += weight
            
        return min(1.0, max(0.0, base_confidence))
    
    def _assess_threat_level(self, confidence: float, indicators: List[str]) -> SurveillanceLevel:
        """Assess threat level based on confidence and indicators"""
        if confidence >= 0.8:
            return SurveillanceLevel.HOSTILE
        elif confidence >= 0.6:
            return SurveillanceLevel.HEAVY
        elif confidence >= 0.4:
            return SurveillanceLevel.MODERATE
        elif confidence >= 0.2:
            return SurveillanceLevel.LIGHT
        else:
            return SurveillanceLevel.NONE
    
    def _recommend_countermeasures(self, 
                                 threat_level: SurveillanceLevel,
                                 indicators: List[str]) -> List[CounterMeasureType]:
        """Recommend countermeasures based on threat level"""
        recommendations = []
        
        if threat_level in [SurveillanceLevel.HOSTILE, SurveillanceLevel.HEAVY]:
            recommendations.extend([
                CounterMeasureType.LOOP_BACK,
                CounterMeasureType.DECOY_DEPLOYMENT,
                CounterMeasureType.ROUTE_VARIATION
            ])
        elif threat_level == SurveillanceLevel.MODERATE:
            recommendations.extend([
                CounterMeasureType.REFLECTIVE_AUDIT,
                CounterMeasureType.TIME_DILATION,
                CounterMeasureType.TRANSPORT_VARIATION
            ])
        elif threat_level == SurveillanceLevel.LIGHT:
            recommendations.extend([
                CounterMeasureType.ROUTE_VARIATION,
                CounterMeasureType.REFLECTIVE_AUDIT
            ])
            
        return recommendations
    
    def _get_week_usage(self, usage_frequency: Dict[str, int]) -> int:
        """Calculate route usage in the past week"""
        week_ago = datetime.now() - timedelta(days=7)
        week_usage = 0
        
        for date_str, count in usage_frequency.items():
            try:
                date_obj = datetime.strptime(date_str, '%Y-%m-%d')
                if date_obj >= week_ago:
                    week_usage += count
            except ValueError:
                continue
                
        return week_usage
    
    def _select_loopback_location(self, potential_locations: List[str]) -> str:
        """Select optimal loop-back location"""
        if not potential_locations:
            return "Next suitable narrow street or blind curve"
        
        # Simple selection logic (can be enhanced with location analysis)
        return random.choice(potential_locations)
    
    def _determine_next_actions(self, surveillance_confirmed: bool) -> List[str]:
        """Determine next actions based on surveillance confirmation"""
        if surveillance_confirmed:
            return [
                'Implement immediate evasion protocols',
                'Contact handler via emergency channel',
                'Consider operation suspension',
                'Deploy advanced counter-surveillance'
            ]
        else:
            return [
                'Continue with heightened awareness',
                'Implement preventive counter-surveillance',
                'Monitor for additional indicators',
                'Prepare contingency plans'
            ]
    
    def _calculate_expected_checkin(self, handler: HandlerProfile) -> timedelta:
        """Calculate expected checkin interval"""
        schedule = handler.communication_schedule
        frequency = schedule.get('frequency', 'weekly')
        
        intervals = {
            'daily': timedelta(days=1),
            'weekly': timedelta(days=7),
            'biweekly': timedelta(days=14),
            'monthly': timedelta(days=30)
        }
        
        return intervals.get(frequency, timedelta(days=7))
    
    def _get_missing_handler_protocols(self, handler: HandlerProfile) -> List[str]:
        """Get protocols for missing handler scenario"""
        return [
            'Deploy secondary handler if available',
            'Initiate Echo Mode (72-hour silence)',
            'Signal Drift (transmit wrong location)',
            'Proxy Bounce (reply through tertiary actor)',
            'Activate emergency extraction protocols'
        ]
    
    def _get_compromised_handler_protocols(self, handler: HandlerProfile) -> List[str]:
        """Get protocols for compromised handler scenario"""
        return [
            'Switch to backup communication methods',
            'Deploy new alias via burner network',
            'Push internal story: handler reassigned',
            'Implement communication blackout',
            'Prepare for handler replacement'
        ]
    
    def _generate_event_id(self) -> str:
        """Generate unique event identifier"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        random_hash = hashlib.md5(f"event_{timestamp}_{random.randint(1000, 9999)}".encode()).hexdigest()[:8]
        return f"EVT_{random_hash}_{timestamp}"
    
    def _log_operation(self, operation_data: Dict[str, Any]) -> None:
        """Log operation for audit trail"""
        self.operation_log.append(operation_data)


if __name__ == "__main__":
    # Example usage
    counter_surveillance = CounterSurveillanceSystem()
    
    # Surveillance detection example
    indicators = [
        'Same vehicle observed at multiple locations',
        'Individual maintaining consistent distance',
        'Anomalous pedestrian behavior'
    ]
    
    confidence_factors = {
        'visual_confirmation': 0.3,
        'pattern_matching': 0.2,
        'environmental_anomaly': 0.1
    }
    
    surveillance_event = counter_surveillance.detect_surveillance(
        "Downtown Business District",
        indicators,
        confidence_factors
    )
    
    print(f"Surveillance detected: {surveillance_event.threat_assessment.value}")
    print(f"Confidence: {surveillance_event.confidence_level:.2f}")
    print(f"Recommended countermeasures: {[cm.value for cm in surveillance_event.countermeasures_applied]}")
    
    # Route variation example
    route_usage = {'2024-11-04': 2, 'last_transport': 'car'}
    route_result = counter_surveillance.execute_route_variation("route_home_01", route_usage)
    print(f"\nRoute variation - Overuse detected: {route_result['overuse_detected']}")
    print(f"Transport recommendations: {route_result['transport_recommendations']}")
    
    # Time dilation example
    dilation_result = counter_surveillance.execute_time_dilation(
        30,  # 30 minute planned duration
        ['false_stop', 'random_pause']
    )
    print(f"\nTime dilation - Duration increased by {dilation_result['time_increase_percent']}%")
    print(f"New duration: {dilation_result['dilated_duration']} minutes")
    
    # Loop-back maneuver example
    route_data = {
        'potential_locations': ['Oak Street narrow passage', 'Mall parking structure'],
        'surveillance_confidence': 0.6
    }
    loopback_result = counter_surveillance.execute_loop_back_maneuver(route_data)
    print(f"\nLoop-back maneuver - Surveillance confirmed: {loopback_result['surveillance_confirmed']}")
    print(f"Confidence: {loopback_result['confirmation_confidence']:.2f}")
    
    # Handler monitoring example
    handler_status = counter_surveillance.monitor_handler_status("handler_001")
    print(f"\nHandler status: {handler_status['status']}")
    print(f"Alert level: {handler_status['alert_level']}")
    
    # Asset stress monitoring example
    stress_factors = {
        'handler_silence_hours': 72,  # 3 days of silence
        'personal_isolation': 60,
        'risk_perception': 70,
        'sleep_deprivation': 40,
        'moral_compromise_index': 30
    }
    
    stress_profile = counter_surveillance.calculate_asset_stress_level("asset_001", stress_factors)
    print(f"\nAsset stress level: {stress_profile.current_stress_level:.1f}")
    print(f"Loyalty score: {stress_profile.loyalty_score:.2f}")
    print(f"Collapse risk: {stress_profile.collapse_risk:.2f}")
    
    # Decoy tactics example
    decoy_result = counter_surveillance.deploy_decoy_tactics("fake_wallet", "Central Park")
    print(f"\nDecoy tactic deployed: {decoy_result['description']}")
    print(f"Success: {decoy_result['deployment_success']}")
    print(f"Expected effect in {decoy_result['delay_window_hours']} hours")