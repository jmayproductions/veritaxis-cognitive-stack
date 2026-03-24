"""
Counter-Surveillance Systems - Detection evasion and physical security.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple
from enum import Enum
import random
from datetime import datetime, timedelta

from ..core.base import PsychModel


class SurveillanceType(Enum):
    FOOT = "foot_surveillance"
    VEHICLE = "vehicle_surveillance"
    STATIC = "static_surveillance"
    TECHNICAL = "technical_surveillance"
    AERIAL = "aerial_surveillance"


class CounterMeasure(Enum):
    ROUTE_VARIATION = "route_variation"
    REFLECTIVE_CHECK = "reflective_surface_check"
    LOOP_BACK = "loop_back_maneuver"
    TIMING_VARIATION = "timing_variation"
    COVER_STOP = "cover_stop"
    CHOKE_POINT = "choke_point_passage"
    PUBLIC_TRANSPORT = "public_transport_switch"


@dataclass
class SurveillanceDetection:
    """Record of potential surveillance detection."""
    timestamp: datetime
    surveillance_type: SurveillanceType
    confidence: float
    location: str
    description: str
    countermeasure_used: Optional[CounterMeasure] = None


class SurveillanceCounterplay(PsychModel):
    """
    SurveilLoop CounterSim v1.2
    Physical surveillance counterplay logic including route variation,
    reflective surface audits, and loop-back maneuvers.
    """
    
    def __init__(self):
        super().__init__()
        self.detection_log: List[SurveillanceDetection] = []
        
        self.countermeasure_effectiveness = {
            CounterMeasure.ROUTE_VARIATION: {
                SurveillanceType.FOOT: 0.6,
                SurveillanceType.VEHICLE: 0.5,
                SurveillanceType.STATIC: 0.3,
                SurveillanceType.TECHNICAL: 0.2,
                SurveillanceType.AERIAL: 0.4
            },
            CounterMeasure.REFLECTIVE_CHECK: {
                SurveillanceType.FOOT: 0.8,
                SurveillanceType.VEHICLE: 0.7,
                SurveillanceType.STATIC: 0.5,
                SurveillanceType.TECHNICAL: 0.1,
                SurveillanceType.AERIAL: 0.2
            },
            CounterMeasure.LOOP_BACK: {
                SurveillanceType.FOOT: 0.7,
                SurveillanceType.VEHICLE: 0.6,
                SurveillanceType.STATIC: 0.4,
                SurveillanceType.TECHNICAL: 0.1,
                SurveillanceType.AERIAL: 0.3
            },
            CounterMeasure.CHOKE_POINT: {
                SurveillanceType.FOOT: 0.9,
                SurveillanceType.VEHICLE: 0.8,
                SurveillanceType.STATIC: 0.6,
                SurveillanceType.TECHNICAL: 0.2,
                SurveillanceType.AERIAL: 0.5
            },
            CounterMeasure.PUBLIC_TRANSPORT: {
                SurveillanceType.FOOT: 0.5,
                SurveillanceType.VEHICLE: 0.9,
                SurveillanceType.STATIC: 0.7,
                SurveillanceType.TECHNICAL: 0.3,
                SurveillanceType.AERIAL: 0.6
            }
        }
    
    def run_sdr(
        self,
        duration_minutes: int,
        countermeasures: List[str],
        environment: str = "urban"
    ) -> Dict:
        """Run Surveillance Detection Route."""
        results = {
            "duration_minutes": duration_minutes,
            "countermeasures_used": countermeasures,
            "environment": environment,
            "detections": [],
            "confidence_clear": 0.0
        }
        
        # Simulate SDR effectiveness
        base_clearance = 0.5 + (duration_minutes / 120) * 0.3  # Longer = better
        
        # Add countermeasure bonuses
        cm_bonus = 0.0
        for cm_name in countermeasures:
            try:
                cm = CounterMeasure(cm_name)
                cm_bonus += 0.05 * len(self.countermeasure_effectiveness.get(cm, {}))
            except ValueError:
                pass
        
        # Environment factor
        env_factors = {"urban": 1.0, "suburban": 0.9, "rural": 0.7, "hostile": 0.6}
        env_mod = env_factors.get(environment, 0.8)
        
        results["confidence_clear"] = min(0.95, (base_clearance + cm_bonus) * env_mod)
        results["assessment"] = self._sdr_assessment(results["confidence_clear"])
        
        return results
    
    def _sdr_assessment(self, confidence: float) -> str:
        if confidence >= 0.9:
            return "high_confidence_clear"
        elif confidence >= 0.75:
            return "likely_clear"
        elif confidence >= 0.5:
            return "uncertain"
        else:
            return "assume_surveilled"
    
    def log_detection(
        self,
        surveillance_type: str,
        confidence: float,
        location: str,
        description: str
    ) -> Dict:
        """Log a surveillance detection event."""
        try:
            s_type = SurveillanceType(surveillance_type)
        except ValueError:
            s_type = SurveillanceType.FOOT
        
        detection = SurveillanceDetection(
            timestamp=datetime.now(),
            surveillance_type=s_type,
            confidence=confidence,
            location=location,
            description=description
        )
        
        self.detection_log.append(detection)
        
        return {
            "logged": True,
            "detection_id": len(self.detection_log),
            "type": s_type.value,
            "threat_level": self._assess_threat(confidence, len(self.detection_log))
        }
    
    def _assess_threat(self, confidence: float, total_detections: int) -> str:
        """Assess threat level based on detection patterns."""
        if total_detections > 3 and confidence > 0.6:
            return "confirmed_surveillance"
        elif total_detections > 1 or confidence > 0.7:
            return "probable_surveillance"
        elif confidence > 0.4:
            return "possible_surveillance"
        return "low_concern"
    
    def recommend_countermeasures(
        self,
        suspected_type: str,
        time_available_minutes: int
    ) -> List[Dict]:
        """Recommend countermeasures for suspected surveillance."""
        try:
            s_type = SurveillanceType(suspected_type)
        except ValueError:
            s_type = SurveillanceType.FOOT
        
        recommendations = []
        
        for cm, effectiveness_map in self.countermeasure_effectiveness.items():
            effectiveness = effectiveness_map.get(s_type, 0.0)
            
            # Estimate time required
            time_map = {
                CounterMeasure.ROUTE_VARIATION: 20,
                CounterMeasure.REFLECTIVE_CHECK: 5,
                CounterMeasure.LOOP_BACK: 15,
                CounterMeasure.CHOKE_POINT: 10,
                CounterMeasure.PUBLIC_TRANSPORT: 25
            }
            
            time_needed = time_map.get(cm, 10)
            
            if time_needed <= time_available_minutes:
                recommendations.append({
                    "countermeasure": cm.value,
                    "effectiveness": effectiveness,
                    "time_needed_minutes": time_needed,
                    "priority": "high" if effectiveness > 0.7 else "medium" if effectiveness > 0.4 else "low"
                })
        
        recommendations.sort(key=lambda x: x["effectiveness"], reverse=True)
        return recommendations[:5]
    
    def analyze(self, data: Dict) -> Dict:
        if data.get("run_sdr"):
            return self.run_sdr(
                data.get("duration", 60),
                data.get("countermeasures", []),
                data.get("environment", "urban")
            )
        return {
            "total_detections": len(self.detection_log),
            "recent_threat_level": self._assess_threat(
                max([d.confidence for d in self.detection_log[-5:]], default=0),
                len(self.detection_log)
            ) if self.detection_log else "no_data"
        }


class RouteVariationEngine(PsychModel):
    """
    Generates varied routes to avoid pattern-based surveillance.
    """
    
    def __init__(self):
        super().__init__()
        self.route_history: List[Dict] = []
        
        self.variation_techniques = [
            "different_start_time",
            "alternate_path",
            "mode_switch",
            "intermediate_stop",
            "reverse_direction",
            "different_exit",
            "random_delay"
        ]
    
    def generate_variation(
        self,
        base_route: Dict,
        variation_level: float = 0.5
    ) -> Dict:
        """Generate route variation."""
        # Select techniques based on variation level
        num_techniques = max(1, int(variation_level * len(self.variation_techniques)))
        selected = random.sample(self.variation_techniques, num_techniques)
        
        variation = {
            "base_route_id": base_route.get("route_id", "unknown"),
            "techniques_applied": selected,
            "variation_score": variation_level,
            "modifications": []
        }
        
        for technique in selected:
            if technique == "different_start_time":
                variation["modifications"].append({
                    "type": technique,
                    "delta_minutes": random.randint(-30, 30)
                })
            elif technique == "intermediate_stop":
                variation["modifications"].append({
                    "type": technique,
                    "stop_type": random.choice(["coffee", "errand", "transit_wait"])
                })
            elif technique == "mode_switch":
                variation["modifications"].append({
                    "type": technique,
                    "new_mode": random.choice(["walk", "taxi", "transit", "rideshare"])
                })
            else:
                variation["modifications"].append({"type": technique})
        
        # Store history
        self.route_history.append(variation)
        
        # Check for pattern detection risk
        variation["pattern_risk"] = self._check_pattern_risk()
        
        return variation
    
    def _check_pattern_risk(self) -> float:
        """Check if routes are becoming predictable."""
        if len(self.route_history) < 5:
            return 0.1
        
        # Analyze recent technique usage
        recent = self.route_history[-10:]
        technique_counts = {}
        for r in recent:
            for t in r.get("techniques_applied", []):
                technique_counts[t] = technique_counts.get(t, 0) + 1
        
        # High repetition = pattern risk
        max_count = max(technique_counts.values()) if technique_counts else 0
        return min(0.9, max_count / len(recent))
    
    def analyze(self, data: Dict) -> Dict:
        return self.generate_variation(
            data.get("base_route", {}),
            data.get("variation_level", 0.5)
        )


class TailDetector(PsychModel):
    """
    Analyzes observations for tail detection patterns.
    """
    
    def __init__(self):
        super().__init__()
        self.observation_log: List[Dict] = []
        
        self.tail_indicators = {
            "same_face_multiple_times": {"weight": 0.8, "threshold": 2},
            "vehicle_follows_turns": {"weight": 0.9, "threshold": 3},
            "person_mirrors_behavior": {"weight": 0.7, "threshold": 2},
            "unusual_interest": {"weight": 0.5, "threshold": 1},
            "radio_communication_observed": {"weight": 0.85, "threshold": 1},
            "team_rotation_pattern": {"weight": 0.95, "threshold": 1}
        }
    
    def log_observation(
        self,
        indicator: str,
        details: str,
        confidence: float
    ) -> Dict:
        """Log a surveillance observation."""
        observation = {
            "timestamp": datetime.now().isoformat(),
            "indicator": indicator,
            "details": details,
            "confidence": confidence
        }
        self.observation_log.append(observation)
        
        return {
            "logged": True,
            "observation_count": len(self.observation_log),
            "current_assessment": self.assess_tail()
        }
    
    def assess_tail(self) -> Dict:
        """Assess probability of being tailed."""
        if not self.observation_log:
            return {"probability": 0.0, "assessment": "no_data"}
        
        indicator_hits = {}
        for obs in self.observation_log:
            ind = obs["indicator"]
            if ind in self.tail_indicators:
                indicator_hits[ind] = indicator_hits.get(ind, 0) + 1
        
        # Calculate score
        score = 0.0
        triggered = []
        
        for indicator, count in indicator_hits.items():
            config = self.tail_indicators.get(indicator, {})
            if count >= config.get("threshold", 1):
                score += config.get("weight", 0.5) * min(count / config["threshold"], 2)
                triggered.append(indicator)
        
        probability = min(1.0, score / 3)  # Normalize
        
        return {
            "probability": probability,
            "assessment": self._tail_assessment(probability),
            "triggered_indicators": triggered,
            "observation_count": len(self.observation_log),
            "recommended_action": self._recommend_action(probability)
        }
    
    def _tail_assessment(self, prob: float) -> str:
        if prob >= 0.8:
            return "confirmed_tail"
        elif prob >= 0.5:
            return "probable_tail"
        elif prob >= 0.3:
            return "possible_tail"
        return "unlikely"
    
    def _recommend_action(self, prob: float) -> str:
        if prob >= 0.7:
            return "abort_and_evade"
        elif prob >= 0.5:
            return "extended_sdr"
        elif prob >= 0.3:
            return "confirm_with_choke_point"
        return "continue_with_awareness"
    
    def analyze(self, data: Dict) -> Dict:
        if data.get("log"):
            return self.log_observation(
                data["indicator"],
                data.get("details", ""),
                data.get("confidence", 0.5)
            )
        return self.assess_tail()


class SafeHouseManager(PsychModel):
    """
    Manages safe house network and security protocols.
    """
    
    def __init__(self):
        super().__init__()
        self.safe_houses: Dict[str, Dict] = {}
        self.usage_log: List[Dict] = []
    
    def register_location(
        self,
        location_id: str,
        location_type: str,
        security_level: float,
        capacity: int,
        amenities: List[str]
    ) -> Dict:
        """Register safe house location."""
        self.safe_houses[location_id] = {
            "type": location_type,
            "security_level": security_level,
            "capacity": capacity,
            "amenities": amenities,
            "last_used": None,
            "usage_count": 0,
            "compromised": False
        }
        return {"location_id": location_id, "registered": True}
    
    def select_location(
        self,
        required_security: float,
        required_capacity: int,
        required_amenities: List[str]
    ) -> Dict:
        """Select appropriate safe house."""
        candidates = []
        
        for loc_id, loc in self.safe_houses.items():
            if loc["compromised"]:
                continue
            if loc["security_level"] < required_security:
                continue
            if loc["capacity"] < required_capacity:
                continue
            
            amenity_match = len(set(required_amenities) & set(loc["amenities"])) / max(1, len(required_amenities))
            
            # Score based on criteria plus freshness
            days_since_use = 30  # Default if never used
            if loc["last_used"]:
                # Would calculate actual days
                days_since_use = min(30, 30 - loc["usage_count"])
            
            score = (
                loc["security_level"] * 0.4 +
                amenity_match * 0.3 +
                (days_since_use / 30) * 0.3
            )
            
            candidates.append({
                "location_id": loc_id,
                "score": score,
                "security_level": loc["security_level"],
                "usage_count": loc["usage_count"]
            })
        
        if not candidates:
            return {"error": "No suitable location found"}
        
        candidates.sort(key=lambda x: x["score"], reverse=True)
        return {
            "recommended": candidates[0],
            "alternatives": candidates[1:3] if len(candidates) > 1 else []
        }
    
    def log_usage(self, location_id: str, duration_hours: int) -> Dict:
        """Log safe house usage."""
        if location_id not in self.safe_houses:
            return {"error": "Location not found"}
        
        loc = self.safe_houses[location_id]
        loc["last_used"] = datetime.now().isoformat()
        loc["usage_count"] += 1
        
        self.usage_log.append({
            "location_id": location_id,
            "timestamp": datetime.now().isoformat(),
            "duration_hours": duration_hours
        })
        
        # Check if overused
        overuse_warning = loc["usage_count"] > 5
        
        return {
            "logged": True,
            "usage_count": loc["usage_count"],
            "overuse_warning": overuse_warning,
            "recommendation": "rotate_out" if overuse_warning else "ok"
        }
    
    def mark_compromised(self, location_id: str, reason: str) -> Dict:
        """Mark location as compromised."""
        if location_id not in self.safe_houses:
            return {"error": "Location not found"}
        
        self.safe_houses[location_id]["compromised"] = True
        
        return {
            "location_id": location_id,
            "status": "compromised",
            "reason": reason,
            "remaining_locations": len([l for l in self.safe_houses.values() if not l["compromised"]])
        }
    
    def analyze(self, data: Dict) -> Dict:
        if data.get("select"):
            return self.select_location(
                data.get("security", 0.5),
                data.get("capacity", 1),
                data.get("amenities", [])
            )
        return {
            "total_locations": len(self.safe_houses),
            "compromised": len([l for l in self.safe_houses.values() if l["compromised"]]),
            "available": len([l for l in self.safe_houses.values() if not l["compromised"]])
        }
