"""
Leverage Systems - Information leverage, relationship mapping, and influence calculation.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Set, Tuple
from enum import Enum

from ..core.base import PsychModel


class LeverageType(Enum):
    INFORMATION = "information"
    RELATIONSHIP = "relationship"
    FINANCIAL = "financial"
    REPUTATIONAL = "reputational"
    LEGAL = "legal"
    EMOTIONAL = "emotional"


@dataclass
class LeverageAsset:
    """Represents a piece of leverage."""
    asset_id: str
    leverage_type: LeverageType
    target_id: str
    potency: float  # 0-1, how powerful
    volatility: float  # 0-1, how likely to expire/backfire
    disclosure_risk: float  # 0-1, risk if revealed
    description: str = ""


class InfoLeverageRetention(PsychModel):
    """
    Information-Leverage Retention System
    Manages leverage assets, their potency over time, and optimal deployment.
    """
    
    def __init__(self):
        super().__init__()
        self.leverage_inventory: Dict[str, LeverageAsset] = {}
        self.deployment_history: List[Dict] = []
        
        self.decay_rates = {
            LeverageType.INFORMATION: 0.02,  # per day
            LeverageType.RELATIONSHIP: 0.005,
            LeverageType.FINANCIAL: 0.01,
            LeverageType.REPUTATIONAL: 0.015,
            LeverageType.LEGAL: 0.001,
            LeverageType.EMOTIONAL: 0.03
        }
    
    def register_leverage(self, asset: LeverageAsset) -> Dict:
        """Register new leverage asset."""
        self.leverage_inventory[asset.asset_id] = asset
        return {
            "asset_id": asset.asset_id,
            "registered": True,
            "initial_potency": asset.potency,
            "type": asset.leverage_type.value
        }
    
    def calculate_current_value(
        self,
        asset_id: str,
        days_held: int
    ) -> Dict:
        """Calculate current value accounting for decay."""
        if asset_id not in self.leverage_inventory:
            return {"error": "Asset not found"}
        
        asset = self.leverage_inventory[asset_id]
        decay_rate = self.decay_rates[asset.leverage_type]
        
        # Exponential decay
        current_potency = asset.potency * (1 - decay_rate) ** days_held
        
        # Volatility increases over time for some types
        current_volatility = min(1.0, asset.volatility * (1 + days_held * 0.01))
        
        # Net value
        net_value = current_potency * (1 - current_volatility * 0.5)
        
        return {
            "asset_id": asset_id,
            "original_potency": asset.potency,
            "current_potency": current_potency,
            "current_volatility": current_volatility,
            "net_value": net_value,
            "days_held": days_held,
            "recommendation": self._deployment_recommendation(current_potency, current_volatility)
        }
    
    def _deployment_recommendation(self, potency: float, volatility: float) -> str:
        """Recommend deployment timing."""
        if potency < 0.3:
            return "leverage_expired"
        elif volatility > 0.7:
            return "use_immediately_high_risk"
        elif potency > 0.7 and volatility < 0.3:
            return "hold_for_optimal_moment"
        else:
            return "deploy_when_needed"
    
    def simulate_deployment(
        self,
        asset_id: str,
        target_resistance: float,
        objective_difficulty: float
    ) -> Dict:
        """Simulate leverage deployment outcome."""
        if asset_id not in self.leverage_inventory:
            return {"error": "Asset not found"}
        
        asset = self.leverage_inventory[asset_id]
        
        # Calculate success probability
        effectiveness = asset.potency * (1 - asset.volatility * 0.3)
        resistance_factor = 1 - target_resistance * 0.5
        
        success_prob = min(0.95, effectiveness * resistance_factor / max(0.1, objective_difficulty))
        
        # Calculate risks
        blowback_risk = asset.disclosure_risk * (1 - success_prob) * 0.5
        
        return {
            "asset_id": asset_id,
            "success_probability": success_prob,
            "blowback_risk": blowback_risk,
            "expected_outcome": "success" if success_prob > 0.6 else "uncertain" if success_prob > 0.4 else "risky",
            "recommendation": "proceed" if success_prob > 0.6 and blowback_risk < 0.3 else "reconsider"
        }
    
    def analyze(self, data: Dict) -> Dict:
        asset_id = data.get("asset_id")
        if asset_id:
            return self.calculate_current_value(asset_id, data.get("days_held", 0))
        return {"inventory_size": len(self.leverage_inventory)}


class RelationshipMapper(PsychModel):
    """
    Maps and analyzes relationship networks for influence operations.
    """
    
    def __init__(self):
        super().__init__()
        self.nodes: Dict[str, Dict] = {}
        self.edges: List[Dict] = []
    
    def add_node(
        self,
        node_id: str,
        node_type: str,
        attributes: Dict
    ) -> Dict:
        """Add node to relationship map."""
        self.nodes[node_id] = {
            "type": node_type,
            "attributes": attributes,
            "connections": []
        }
        return {"node_id": node_id, "added": True}
    
    def add_relationship(
        self,
        source_id: str,
        target_id: str,
        relationship_type: str,
        strength: float,
        directional: bool = False
    ) -> Dict:
        """Add relationship edge."""
        edge = {
            "source": source_id,
            "target": target_id,
            "type": relationship_type,
            "strength": strength,
            "directional": directional
        }
        self.edges.append(edge)
        
        if source_id in self.nodes:
            self.nodes[source_id]["connections"].append(target_id)
        if not directional and target_id in self.nodes:
            self.nodes[target_id]["connections"].append(source_id)
        
        return {"edge_added": True, "total_edges": len(self.edges)}
    
    def find_path(self, start_id: str, end_id: str, max_hops: int = 5) -> Dict:
        """Find influence path between nodes."""
        if start_id not in self.nodes or end_id not in self.nodes:
            return {"error": "Node not found"}
        
        # BFS for shortest path
        visited = {start_id}
        queue = [(start_id, [start_id])]
        
        while queue:
            current, path = queue.pop(0)
            
            if current == end_id:
                return {
                    "path_found": True,
                    "path": path,
                    "hops": len(path) - 1,
                    "influence_decay": 0.8 ** (len(path) - 1)
                }
            
            if len(path) > max_hops:
                continue
            
            for neighbor in self.nodes.get(current, {}).get("connections", []):
                if neighbor not in visited:
                    visited.add(neighbor)
                    queue.append((neighbor, path + [neighbor]))
        
        return {"path_found": False, "max_hops_checked": max_hops}
    
    def identify_influencers(self, top_n: int = 5) -> List[Dict]:
        """Identify most connected/influential nodes."""
        influence_scores = []
        
        for node_id, node in self.nodes.items():
            connection_count = len(node["connections"])
            
            # Weight by connection strength
            total_strength = sum(
                e["strength"] for e in self.edges 
                if e["source"] == node_id or e["target"] == node_id
            )
            
            influence_scores.append({
                "node_id": node_id,
                "connections": connection_count,
                "total_strength": total_strength,
                "influence_score": connection_count * 0.4 + total_strength * 0.6
            })
        
        influence_scores.sort(key=lambda x: x["influence_score"], reverse=True)
        return influence_scores[:top_n]
    
    def analyze(self, data: Dict) -> Dict:
        if data.get("find_path"):
            return self.find_path(data["start"], data["end"])
        return {
            "total_nodes": len(self.nodes),
            "total_edges": len(self.edges),
            "top_influencers": self.identify_influencers(3)
        }


class InfluenceCalculator(PsychModel):
    """
    Calculates influence potential and reach across networks.
    """
    
    def __init__(self):
        super().__init__()
        self.influence_factors = {
            "position_power": 0.25,
            "network_reach": 0.20,
            "expertise_authority": 0.20,
            "resource_control": 0.15,
            "relationship_depth": 0.20
        }
    
    def calculate_influence(
        self,
        actor_id: str,
        factor_scores: Dict[str, float]
    ) -> Dict:
        """Calculate overall influence score."""
        weighted_score = 0.0
        breakdown = {}
        
        for factor, weight in self.influence_factors.items():
            score = factor_scores.get(factor, 0.0)
            contribution = score * weight
            weighted_score += contribution
            breakdown[factor] = {
                "score": score,
                "weight": weight,
                "contribution": contribution
            }
        
        return {
            "actor_id": actor_id,
            "influence_score": weighted_score,
            "tier": self._influence_tier(weighted_score),
            "breakdown": breakdown,
            "leverage_potential": self._leverage_potential(breakdown)
        }
    
    def _influence_tier(self, score: float) -> str:
        if score >= 0.8:
            return "power_broker"
        elif score >= 0.6:
            return "key_influencer"
        elif score >= 0.4:
            return "notable_player"
        elif score >= 0.2:
            return "contributor"
        return "peripheral"
    
    def _leverage_potential(self, breakdown: Dict) -> str:
        """Identify best leverage approach based on profile."""
        strongest = max(breakdown, key=lambda k: breakdown[k]["contribution"])
        
        approach_map = {
            "position_power": "formal_authority_approach",
            "network_reach": "social_influence_approach",
            "expertise_authority": "credibility_approach",
            "resource_control": "economic_approach",
            "relationship_depth": "personal_trust_approach"
        }
        
        return approach_map.get(strongest, "general_approach")
    
    def compare_actors(
        self,
        actor_profiles: List[Dict]
    ) -> Dict:
        """Compare influence across multiple actors."""
        results = []
        
        for profile in actor_profiles:
            result = self.calculate_influence(
                profile.get("actor_id", "unknown"),
                profile.get("factors", {})
            )
            results.append(result)
        
        results.sort(key=lambda x: x["influence_score"], reverse=True)
        
        return {
            "rankings": results,
            "top_actor": results[0]["actor_id"] if results else None,
            "score_spread": results[0]["influence_score"] - results[-1]["influence_score"] if len(results) > 1 else 0
        }
    
    def analyze(self, data: Dict) -> Dict:
        if "actors" in data:
            return self.compare_actors(data["actors"])
        return self.calculate_influence(
            data.get("actor_id", "unknown"),
            data.get("factors", {})
        )


class CompromiseDetector(PsychModel):
    """
    Detects signs that an operation or asset may be compromised.
    """
    
    def __init__(self):
        super().__init__()
        self.compromise_indicators = {
            "communication_pattern_change": {"weight": 0.12, "severity": "medium"},
            "unexplained_knowledge": {"weight": 0.15, "severity": "high"},
            "operational_failures": {"weight": 0.13, "severity": "medium"},
            "surveillance_detected": {"weight": 0.18, "severity": "critical"},
            "asset_behavior_change": {"weight": 0.12, "severity": "medium"},
            "third_party_warnings": {"weight": 0.10, "severity": "high"},
            "timeline_coincidences": {"weight": 0.10, "severity": "medium"},
            "technical_anomalies": {"weight": 0.10, "severity": "high"}
        }
    
    def evaluate_compromise_risk(
        self,
        operation_id: str,
        indicator_observations: Dict[str, float]
    ) -> Dict:
        """Evaluate compromise risk based on indicators."""
        total_weight = 0.0
        risk_score = 0.0
        triggered = []
        
        for indicator, config in self.compromise_indicators.items():
            observed = indicator_observations.get(indicator, 0.0)
            
            if observed > 0.3:
                triggered.append({
                    "indicator": indicator,
                    "observed_level": observed,
                    "severity": config["severity"]
                })
            
            risk_score += observed * config["weight"]
            total_weight += config["weight"]
        
        normalized_risk = risk_score / total_weight if total_weight > 0 else 0
        
        # Escalate if critical indicators triggered
        critical_count = len([t for t in triggered if t["severity"] == "critical"])
        if critical_count > 0:
            normalized_risk = min(1.0, normalized_risk * 1.5)
        
        return {
            "operation_id": operation_id,
            "compromise_probability": normalized_risk,
            "assessment": self._assessment(normalized_risk),
            "triggered_indicators": triggered,
            "critical_indicators": critical_count,
            "recommended_action": self._recommend_action(normalized_risk, critical_count)
        }
    
    def _assessment(self, risk: float) -> str:
        if risk < 0.2:
            return "secure"
        elif risk < 0.4:
            return "caution"
        elif risk < 0.6:
            return "concern"
        elif risk < 0.8:
            return "likely_compromised"
        return "assume_compromised"
    
    def _recommend_action(self, risk: float, critical: int) -> str:
        if critical > 0 or risk >= 0.7:
            return "immediate_damage_control"
        elif risk >= 0.5:
            return "operational_pause_and_review"
        elif risk >= 0.3:
            return "enhanced_security_measures"
        return "continue_with_monitoring"
    
    def analyze(self, data: Dict) -> Dict:
        return self.evaluate_compromise_risk(
            data.get("operation_id", "unknown"),
            data.get("indicators", {})
        )


class ExitStrategyPlanner(PsychModel):
    """
    Plans exit strategies for operations and asset relationships.
    """
    
    def __init__(self):
        super().__init__()
        self.exit_types = {
            "clean_break": {
                "speed": "fast",
                "risk": 0.2,
                "relationship_preserved": False,
                "conditions": ["low_dependency", "no_leverage_owed"]
            },
            "gradual_fade": {
                "speed": "slow",
                "risk": 0.1,
                "relationship_preserved": True,
                "conditions": ["time_available", "no_active_operations"]
            },
            "handoff": {
                "speed": "medium",
                "risk": 0.3,
                "relationship_preserved": True,
                "conditions": ["successor_available", "asset_consent"]
            },
            "emergency_extraction": {
                "speed": "immediate",
                "risk": 0.5,
                "relationship_preserved": False,
                "conditions": ["imminent_threat"]
            },
            "dormant_placement": {
                "speed": "medium",
                "risk": 0.15,
                "relationship_preserved": True,
                "conditions": ["long_term_potential", "stable_cover"]
            }
        }
    
    def recommend_strategy(
        self,
        situation: Dict
    ) -> Dict:
        """Recommend exit strategy based on situation."""
        time_pressure = situation.get("time_pressure", 0.5)
        asset_dependency = situation.get("asset_dependency", 0.5)
        threat_level = situation.get("threat_level", 0.3)
        future_value = situation.get("future_value", 0.5)
        
        # Score each strategy
        scored_strategies = []
        
        for strategy, config in self.exit_types.items():
            score = 0.0
            
            # Speed match
            if config["speed"] == "immediate" and threat_level > 0.7:
                score += 0.3
            elif config["speed"] == "fast" and time_pressure > 0.6:
                score += 0.25
            elif config["speed"] == "slow" and time_pressure < 0.3:
                score += 0.2
            
            # Risk tolerance
            score += (1 - config["risk"]) * 0.25
            
            # Relationship preservation
            if config["relationship_preserved"] and future_value > 0.5:
                score += 0.2
            
            scored_strategies.append({
                "strategy": strategy,
                "score": score,
                "risk": config["risk"],
                "speed": config["speed"],
                "preserves_relationship": config["relationship_preserved"]
            })
        
        scored_strategies.sort(key=lambda x: x["score"], reverse=True)
        
        return {
            "recommended_strategy": scored_strategies[0]["strategy"],
            "confidence": scored_strategies[0]["score"],
            "alternatives": [s["strategy"] for s in scored_strategies[1:3]],
            "full_analysis": scored_strategies
        }
    
    def generate_exit_plan(
        self,
        strategy: str,
        timeline_days: int
    ) -> Dict:
        """Generate detailed exit plan."""
        if strategy not in self.exit_types:
            strategy = "clean_break"
        
        config = self.exit_types[strategy]
        
        if config["speed"] == "immediate":
            phases = [{"phase": "execute", "duration_days": 1}]
        elif config["speed"] == "fast":
            phases = [
                {"phase": "prepare", "duration_days": min(3, timeline_days // 4)},
                {"phase": "execute", "duration_days": 2},
                {"phase": "verify", "duration_days": 1}
            ]
        else:
            phases = [
                {"phase": "signal_reduction", "duration_days": timeline_days // 3},
                {"phase": "dependency_transfer", "duration_days": timeline_days // 3},
                {"phase": "final_separation", "duration_days": timeline_days // 3}
            ]
        
        return {
            "strategy": strategy,
            "total_duration_days": sum(p["duration_days"] for p in phases),
            "phases": phases,
            "risk_level": config["risk"],
            "success_criteria": config["conditions"]
        }
    
    def analyze(self, data: Dict) -> Dict:
        if data.get("generate_plan"):
            return self.generate_exit_plan(
                data.get("strategy", "clean_break"),
                data.get("timeline_days", 30)
            )
        return self.recommend_strategy(data)
