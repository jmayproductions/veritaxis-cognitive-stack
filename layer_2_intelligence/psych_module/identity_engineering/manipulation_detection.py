# Advanced Manipulation Detection and Dark Psychology Classes
"""
Gaslighting, strategic vulnerability, impression management, and manipulation detection systems.
Extracted from embedded Python classes in psychological operations research.
"""

from ..core.base_model import PsychModel
from typing import Dict, List, Tuple, Optional, Any
import numpy as np
from dataclasses import dataclass


@dataclass
class ManipulationSignature:
    manipulation_type: str
    intensity: float
    confidence: float
    indicators: List[str]
    risk_level: str


class GaslightingEngine(PsychModel):
    """
    Gaslighting Recognition and Analysis Engine
    Logs contradictory statements and flags repeated distortion attempts.
    """
    
    def __init__(self):
        super().__init__()
        self.statements = []
        self.contradictions = []
        
    def log_statement(self, statement: str, timestamp: Optional[str] = None):
        """Log a statement for gaslighting pattern analysis."""
        self.statements.append({
            "text": statement,
            "timestamp": timestamp or self._get_timestamp()
        })
    
    def detect_distortion(self) -> bool:
        """Detect gaslighting patterns through contradictory statements."""
        contradictions = 0
        
        for stmt in self.statements:
            text = stmt["text"].lower()
            # Check for absolute contradictions
            if 'never' in text and 'always' in text:
                contradictions += 1
            # Check for reality denial patterns
            if any(phrase in text for phrase in ['you never said', 'that didn\'t happen', 'you\'re imagining']):
                contradictions += 1
        
        return contradictions > 1
    
    def analyze(self, statement_history: List[str]) -> ManipulationSignature:
        """Comprehensive gaslighting pattern analysis."""
        for stmt in statement_history:
            self.log_statement(stmt)
        
        # Detect patterns
        has_contradictions = self.detect_distortion()
        reality_denial_count = sum(1 for s in self.statements 
                                  if any(phrase in s["text"].lower() 
                                        for phrase in ['never happened', 'imagining things', 'making it up']))
        
        projection_count = sum(1 for s in self.statements
                             if 'you\'re the one' in s["text"].lower() or 'actually you' in s["text"].lower())
        
        # Calculate intensity
        intensity = min(1.0, (reality_denial_count * 0.3 + projection_count * 0.2 + 
                             (1.0 if has_contradictions else 0.0) * 0.5))
        
        # Determine risk level
        if intensity > 0.7:
            risk_level = "CRITICAL"
        elif intensity > 0.5:
            risk_level = "HIGH"
        elif intensity > 0.3:
            risk_level = "MEDIUM"
        else:
            risk_level = "LOW"
        
        indicators = []
        if has_contradictions:
            indicators.append("Contradictory absolute statements")
        if reality_denial_count > 0:
            indicators.append(f"Reality denial ({reality_denial_count} instances)")
        if projection_count > 0:
            indicators.append(f"Projection tactics ({projection_count} instances)")
        
        return ManipulationSignature(
            manipulation_type="gaslighting",
            intensity=intensity,
            confidence=0.8 if len(indicators) > 1 else 0.5,
            indicators=indicators,
            risk_level=risk_level
        )
    
    def train(self, training_data: List[Dict], epochs: int = 10):
        """Train gaslighting detection patterns."""
        # In production, this would update pattern recognition
        pass
    
    def export(self) -> Dict:
        """Export gaslighting analysis results."""
        return {
            "total_statements": len(self.statements),
            "detected_contradictions": len(self.contradictions),
            "distortion_detected": self.detect_distortion(),
            "statements": self.statements
        }
    
    def reset(self):
        """Reset statement logs."""
        self.statements.clear()
        self.contradictions.clear()


class MirrorGaslighting(PsychModel):
    """
    Mirror Gaslighting Cycle Detector
    Models feedback loop where manipulator reflects accusations back onto target.
    """
    
    def __init__(self):
        super().__init__()
        self.cycles = 0
        self.reflection_patterns = []
        
    def reflect_accusation(self, original_accusation: str, reflected_version: str):
        """Log an accusation reflection cycle."""
        self.cycles += 1
        self.reflection_patterns.append({
            "original": original_accusation,
            "reflected": reflected_version,
            "cycle": self.cycles
        })
    
    def destabilization_index(self) -> float:
        """Calculate perceptual destabilization index."""
        return min(1.0, self.cycles * 0.25)
    
    def analyze(self, accusation_pairs: List[Tuple[str, str]]) -> Dict[str, float]:
        """Analyze mirror gaslighting patterns."""
        for original, reflected in accusation_pairs:
            self.reflect_accusation(original, reflected)
        
        destabilization = self.destabilization_index()
        
        return {
            "total_cycles": self.cycles,
            "destabilization_index": destabilization,
            "sanity_erosion_risk": destabilization,
            "double_bind_intensity": min(1.0, self.cycles * 0.15)
        }
    
    def train(self, training_data: List[Dict], epochs: int = 10):
        """Train reflection pattern recognition."""
        pass
    
    def export(self) -> Dict:
        """Export mirror gaslighting analysis."""
        return {
            "cycles": self.cycles,
            "destabilization_index": self.destabilization_index(),
            "reflection_patterns": self.reflection_patterns
        }
    
    def reset(self):
        """Reset cycle tracking."""
        self.cycles = 0
        self.reflection_patterns.clear()


class StrategicVulnerability(PsychModel):
    """
    Strategic Vulnerability Disclosure Tracker
    Encodes logic for weaponized self-disclosure to extract empathy, trust, or compliance.
    """
    
    def __init__(self):
        super().__init__()
        self.vulnerabilities = []
        
    def disclose(self, vulnerability_item: str, context: str = ""):
        """Log a strategic vulnerability disclosure."""
        self.vulnerabilities.append({
            "item": vulnerability_item,
            "context": context,
            "timestamp": self._get_timestamp()
        })
    
    def leverage_score(self) -> float:
        """Calculate manipulation leverage from vulnerability disclosures."""
        return min(1.0, len(self.vulnerabilities) * 0.3)
    
    def analyze(self, disclosures: List[Dict[str, str]]) -> Dict[str, float]:
        """Analyze strategic vulnerability patterns."""
        for disclosure in disclosures:
            self.disclose(disclosure.get("item", ""), disclosure.get("context", ""))
        
        leverage = self.leverage_score()
        
        # Analyze timing patterns (rapid disclosures = higher manipulation risk)
        if len(self.vulnerabilities) > 3:
            timing_risk = 0.8
        elif len(self.vulnerabilities) > 1:
            timing_risk = 0.5
        else:
            timing_risk = 0.2
        
        return {
            "leverage_score": leverage,
            "disclosure_count": len(self.vulnerabilities),
            "timing_risk": timing_risk,
            "manipulation_likelihood": (leverage + timing_risk) / 2.0
        }
    
    def train(self, training_data: List[Dict], epochs: int = 10):
        """Train vulnerability pattern recognition."""
        pass
    
    def export(self) -> Dict:
        """Export vulnerability analysis."""
        return {
            "vulnerabilities": self.vulnerabilities,
            "leverage_score": self.leverage_score(),
            "total_disclosures": len(self.vulnerabilities)
        }
    
    def reset(self):
        """Reset vulnerability tracking."""
        self.vulnerabilities.clear()


class ImpressionLoop(PsychModel):
    """
    Impression Management Loop Tracker
    Models cycles of social performance to control others' perceptions.
    """
    
    def __init__(self):
        super().__init__()
        self.cycles = 0
        self.performances = []
        
    def perform(self, performance_type: str, context: str = ""):
        """Log an impression management performance."""
        self.cycles += 1
        self.performances.append({
            "type": performance_type,
            "context": context,
            "cycle": self.cycles,
            "timestamp": self._get_timestamp()
        })
    
    def strain_score(self) -> float:
        """Calculate social strain from sustained impression management."""
        return min(1.0, self.cycles * 0.1)
    
    def analyze(self, performance_history: List[Dict[str, str]]) -> Dict[str, float]:
        """Analyze impression management patterns."""
        for perf in performance_history:
            self.perform(perf.get("type", "unknown"), perf.get("context", ""))
        
        strain = self.strain_score()
        
        # Calculate performance fatigue
        fatigue = min(1.0, self.cycles * 0.08)
        
        # Authenticity erosion
        authenticity = max(0.0, 1.0 - (self.cycles * 0.12))
        
        return {
            "performance_cycles": self.cycles,
            "strain_score": strain,
            "performance_fatigue": fatigue,
            "authenticity_erosion": 1.0 - authenticity,
            "persona_rigidity": strain * 0.8
        }
    
    def train(self, training_data: List[Dict], epochs: int = 10):
        """Train performance pattern recognition."""
        pass
    
    def export(self) -> Dict:
        """Export impression management analysis."""
        return {
            "cycles": self.cycles,
            "strain_score": self.strain_score(),
            "performances": self.performances
        }
    
    def reset(self):
        """Reset performance tracking."""
        self.cycles = 0
        self.performances.clear()


class RewardSubstitution(PsychModel):
    """
    Reward Substitution Modeling System
    Models behavioral continuation when original rewards are replaced with substitutes.
    """
    
    def __init__(self):
        super().__init__()
        self.original_rewards = {}
        self.substitutes = {}
        
    def define_reward(self, behavior: str, reward: Any):
        """Define original reward for a behavior."""
        self.original_rewards[behavior] = reward
    
    def define_substitute(self, behavior: str, substitute: Any):
        """Define substitute reward for a behavior."""
        self.substitutes[behavior] = substitute
    
    def get_current_reward(self, behavior: str) -> Optional[Any]:
        """Get current reward (substitute if available, otherwise original)."""
        return self.substitutes.get(behavior, self.original_rewards.get(behavior))
    
    def analyze(self, behavior_reward_map: Dict[str, Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze reward substitution patterns."""
        for behavior, rewards in behavior_reward_map.items():
            if "original" in rewards:
                self.define_reward(behavior, rewards["original"])
            if "substitute" in rewards:
                self.define_substitute(behavior, rewards["substitute"])
        
        substitution_rate = len(self.substitutes) / max(len(self.original_rewards), 1)
        
        return {
            "total_behaviors": len(self.original_rewards),
            "substituted_behaviors": len(self.substitutes),
            "substitution_rate": substitution_rate,
            "compliance_maintenance": substitution_rate,
            "habit_resilience": substitution_rate * 0.8
        }
    
    def train(self, training_data: List[Dict], epochs: int = 10):
        """Train substitution pattern recognition."""
        pass
    
    def export(self) -> Dict:
        """Export reward substitution analysis."""
        return {
            "original_rewards": self.original_rewards,
            "substitutes": self.substitutes,
            "substitution_map": {
                behavior: {
                    "original": self.original_rewards.get(behavior),
                    "substitute": self.substitutes.get(behavior)
                }
                for behavior in set(list(self.original_rewards.keys()) + list(self.substitutes.keys()))
            }
        }
    
    def reset(self):
        """Reset reward tracking."""
        self.original_rewards.clear()
        self.substitutes.clear()


class EmpathyInterrupt(PsychModel):
    """
    Empathy Interruption Detector
    Models intentional interruption of empathy response through cognitive override.
    """
    
    def __init__(self):
        super().__init__()
        self.active = True
        self.override_history = []
        
    def override(self, reason: str):
        """Override empathy response for strategic reasons."""
        if reason in ['self-protection', 'tactical decision', 'emotional detachment', 'manipulation']:
            self.active = False
            self.override_history.append({
                "reason": reason,
                "timestamp": self._get_timestamp()
            })
    
    def restore(self):
        """Restore empathy response."""
        self.active = True
    
    def is_active(self) -> bool:
        """Check if empathy is currently active."""
        return self.active
    
    def analyze(self, empathy_events: List[Dict[str, str]]) -> Dict[str, Any]:
        """Analyze empathy interruption patterns."""
        for event in empathy_events:
            if event.get("action") == "override":
                self.override(event.get("reason", "unknown"))
            elif event.get("action") == "restore":
                self.restore()
        
        override_count = len(self.override_history)
        
        # Calculate empathy suppression index
        suppression_index = min(1.0, override_count * 0.2)
        
        # Categorize reasons
        reason_categories = {}
        for override in self.override_history:
            reason = override["reason"]
            reason_categories[reason] = reason_categories.get(reason, 0) + 1
        
        return {
            "empathy_active": self.active,
            "override_count": override_count,
            "suppression_index": suppression_index,
            "reason_categories": reason_categories,
            "manipulation_risk": suppression_index if "manipulation" in reason_categories else 0.0
        }
    
    def train(self, training_data: List[Dict], epochs: int = 10):
        """Train empathy pattern recognition."""
        pass
    
    def export(self) -> Dict:
        """Export empathy interruption analysis."""
        return {
            "active": self.active,
            "override_history": self.override_history,
            "total_overrides": len(self.override_history)
        }
    
    def reset(self):
        """Reset empathy tracking."""
        self.active = True
        self.override_history.clear()


class DoubleBindDetector(PsychModel):
    """
    Double Bind Detection System
    Flags conflicting messages where one negates the other.
    """
    
    def __init__(self):
        super().__init__()
        self.messages = []
        
    def log_message(self, message: str):
        """Log a message for double bind analysis."""
        self.messages.append(message)
    
    def detect(self) -> bool:
        """Detect double bind patterns in logged messages."""
        conflicts = []
        
        for msg in self.messages:
            msg_lower = msg.lower()
            # Check for conflicting imperatives
            if 'not' in msg_lower and any(word in msg_lower for word in ['yes', 'always', 'must']):
                conflicts.append(msg)
            # Check for contradictory requirements
            if 'but' in msg_lower and any(word in msg_lower for word in ['should', 'need', 'have to']):
                conflicts.append(msg)
        
        return len(conflicts) > 0
    
    def analyze(self, message_history: List[str]) -> Dict[str, Any]:
        """Analyze double bind patterns."""
        for msg in message_history:
            self.log_message(msg)
        
        has_double_bind = self.detect()
        
        # Calculate double bind intensity
        conflict_count = sum(1 for msg in self.messages 
                           if 'not' in msg.lower() and any(word in msg.lower() 
                           for word in ['yes', 'always', 'must', 'should']))
        
        intensity = min(1.0, conflict_count * 0.3)
        
        return {
            "double_bind_detected": has_double_bind,
            "conflict_count": conflict_count,
            "intensity": intensity,
            "relational_dysfunction_risk": intensity,
            "gaslighting_component": intensity * 0.7
        }
    
    def train(self, training_data: List[Dict], epochs: int = 10):
        """Train double bind detection."""
        pass
    
    def export(self) -> Dict:
        """Export double bind analysis."""
        return {
            "messages": self.messages,
            "double_bind_detected": self.detect(),
            "total_messages": len(self.messages)
        }
    
    def reset(self):
        """Reset message tracking."""
        self.messages.clear()


class DissonanceResolver(PsychModel):
    """
    Cognitive Dissonance Resolution Engine
    Models avoidance behaviors triggered by internal inconsistency.
    """
    
    def __init__(self):
        super().__init__()
        self.beliefs = set()
        self.actions = set()
        self.conflicts = []
        
    def register_belief(self, belief: str):
        """Register a stated belief."""
        self.beliefs.add(belief)
    
    def register_action(self, action: str):
        """Register an observed action."""
        self.actions.add(action)
    
    def check_conflict(self) -> bool:
        """Check for conflicts between beliefs and actions."""
        # Check for direct contradictions
        for belief in self.beliefs:
            for action in self.actions:
                if belief.lower() in action.lower() and 'not' in action.lower():
                    return True
                # Semantic opposites (simplified)
                opposites = {
                    'honesty': 'deception', 'loyalty': 'betrayal', 
                    'peace': 'violence', 'truth': 'lies'
                }
                for positive, negative in opposites.items():
                    if positive in belief.lower() and negative in action.lower():
                        return True
        
        return False
    
    def switch_behavior(self) -> str:
        """Recommend behavior switch to resolve dissonance."""
        if self.check_conflict():
            return 'Switch to alignment behavior'
        return 'No conflict detected'
    
    def analyze(self, belief_action_map: Dict[str, List[str]]) -> Dict[str, Any]:
        """Analyze cognitive dissonance patterns."""
        for belief in belief_action_map.get("beliefs", []):
            self.register_belief(belief)
        for action in belief_action_map.get("actions", []):
            self.register_action(action)
        
        has_conflict = self.check_conflict()
        
        if has_conflict:
            self.conflicts.append({
                "beliefs": list(self.beliefs),
                "actions": list(self.actions),
                "timestamp": self._get_timestamp()
            })
        
        dissonance_level = min(1.0, len(self.conflicts) * 0.25)
        
        return {
            "conflict_detected": has_conflict,
            "total_conflicts": len(self.conflicts),
            "dissonance_level": dissonance_level,
            "resolution_required": has_conflict,
            "vulnerability_to_manipulation": dissonance_level * 0.8
        }
    
    def train(self, training_data: List[Dict], epochs: int = 10):
        """Train dissonance detection."""
        pass
    
    def export(self) -> Dict:
        """Export dissonance analysis."""
        return {
            "beliefs": list(self.beliefs),
            "actions": list(self.actions),
            "conflicts": self.conflicts,
            "conflict_detected": self.check_conflict()
        }
    
    def reset(self):
        """Reset tracking."""
        self.beliefs.clear()
        self.actions.clear()
        self.conflicts.clear()