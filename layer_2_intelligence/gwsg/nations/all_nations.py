"""
Unified Nations Analysis Module
===============================

Comprehensive access module for all Veritaxis nation analysis systems.
Provides unified interface for multi-nation analysis, comparison capabilities,
and integrated scenario modeling.

Available Nation Systems:
- Israel: Complete geopolitical analysis with narrative, doctrine, and historical memory systems
- China: Strategic analysis with doctrine, historical, security, military, and Taiwan systems  
- United States: Hegemonic analysis with cultural, strategic, historical, and media systems
- Russia: Great power analysis with cultural, media influence, and alliance resource systems
- Iran: Regional power analysis with hegemony, nuclear, proxy, and sanctions resistance systems

Framework: Veritaxis Nations Module
Version: 1.0.0
Status: Production Ready
"""

from typing import Dict, List, Any, Optional, Tuple
from .israel import IsraelAnalysisSystem, create_israel_analyzer, quick_israel_assessment
from .china import ChinaAnalysisSystem, create_china_analyzer, quick_china_assessment
from .united_states import USAnalysisSystem, create_us_analyzer, quick_us_assessment
from .russia import RussiaAnalysisSystem, create_russia_analyzer, quick_russia_assessment
from .iran import IranAnalysisSystem, create_iran_analyzer, quick_iran_assessment
from dataclasses import dataclass
from enum import Enum


class AnalysisScope(Enum):
    """Analysis scope options."""
    BILATERAL = "bilateral"
    REGIONAL = "regional"
    GLOBAL = "global"
    MULTI_NATION = "multi_nation"


class ComparisonMetric(Enum):
    """Nation comparison metrics."""
    MILITARY_CAPABILITY = "military_capability"
    ECONOMIC_POWER = "economic_power"
    REGIONAL_INFLUENCE = "regional_influence"
    ALLIANCE_STRENGTH = "alliance_strength"
    INFORMATION_WARFARE = "information_warfare"
    NUCLEAR_CAPABILITY = "nuclear_capability"
    DOMESTIC_STABILITY = "domestic_stability"
    STRATEGIC_CULTURE = "strategic_culture"


@dataclass
class NationComparison:
    """Nation-to-nation comparison result."""
    nation_a: str
    nation_b: str
    comparison_metrics: Dict[str, float]  # Metric -> score difference (A - B)
    relative_advantages: Dict[str, str]  # Metric -> which nation has advantage
    strategic_implications: List[str]
    confidence_scores: Dict[str, float]


@dataclass
class RegionalAnalysis:
    """Regional geopolitical analysis."""
    region: str
    primary_powers: List[str]
    secondary_actors: List[str]
    power_balance: Dict[str, float]
    competition_dynamics: Dict[Tuple[str, str], str]  # (nation1, nation2) -> relationship type
    stability_assessment: float
    conflict_risk_areas: List[str]
    strategic_trends: List[str]


class UnifiedNationsAnalyzer:
    """Unified analyzer for all nation systems."""
    
    def __init__(self):
        """Initialize all nation analyzers."""
        self.analyzers = {
            "israel": create_israel_analyzer(),
            "china": create_china_analyzer(), 
            "united_states": create_us_analyzer(),
            "russia": create_russia_analyzer(),
            "iran": create_iran_analyzer()
        }
        
        self.available_nations = list(self.analyzers.keys())
    
    def analyze_nation(self, nation: str, parameters: Dict[str, Any] = None) -> Dict[str, Any]:
        """Analyze a specific nation with optional parameters."""
        if nation.lower() not in self.analyzers:
            available = ", ".join(self.available_nations)
            raise ValueError(f"Nation '{nation}' not available. Available: {available}")
        
        analyzer = self.analyzers[nation.lower()]
        
        if parameters is None:
            parameters = {}
        
        # Use nation-specific quick assessment methods with parameters
        if nation.lower() == "israel":
            return quick_israel_assessment(**parameters)
        elif nation.lower() == "china":
            return quick_china_assessment(**parameters)
        elif nation.lower() == "united_states":
            return quick_us_assessment(**parameters)
        elif nation.lower() == "russia":
            return quick_russia_assessment(**parameters)
        elif nation.lower() == "iran":
            return quick_iran_assessment(**parameters)
    
    def compare_nations(self, nation_a: str, nation_b: str, metrics: List[ComparisonMetric] = None) -> NationComparison:
        """Compare two nations across specified metrics."""
        if metrics is None:
            metrics = list(ComparisonMetric)
        
        # Get analysis for both nations
        analysis_a = self.analyze_nation(nation_a)
        analysis_b = self.analyze_nation(nation_b)
        
        comparison_metrics = {}
        relative_advantages = {}
        confidence_scores = {}
        
        for metric in metrics:
            score_a, score_b, confidence = self._extract_metric_scores(
                analysis_a, analysis_b, metric, nation_a, nation_b
            )
            
            comparison_metrics[metric.value] = score_a - score_b
            relative_advantages[metric.value] = nation_a if score_a > score_b else nation_b
            confidence_scores[metric.value] = confidence
        
        # Generate strategic implications
        implications = self._generate_strategic_implications(
            nation_a, nation_b, comparison_metrics, relative_advantages
        )
        
        return NationComparison(
            nation_a=nation_a,
            nation_b=nation_b,
            comparison_metrics=comparison_metrics,
            relative_advantages=relative_advantages,
            strategic_implications=implications,
            confidence_scores=confidence_scores
        )
    
    def analyze_region(self, region: str, nations: List[str] = None) -> RegionalAnalysis:
        """Analyze regional dynamics and power balance."""
        regional_configs = {
            "middle_east": {
                "primary_powers": ["israel", "iran"],
                "secondary_actors": [],
                "focus_areas": ["nuclear_capability", "regional_influence", "military_capability"]
            },
            "east_asia": {
                "primary_powers": ["china", "united_states"],
                "secondary_actors": [],
                "focus_areas": ["military_capability", "economic_power", "alliance_strength"]
            },
            "europe": {
                "primary_powers": ["russia", "united_states"],
                "secondary_actors": [],
                "focus_areas": ["military_capability", "alliance_strength", "information_warfare"]
            },
            "global": {
                "primary_powers": ["united_states", "china", "russia"],
                "secondary_actors": ["iran", "israel"],
                "focus_areas": ["military_capability", "economic_power", "nuclear_capability", "alliance_strength"]
            }
        }
        
        if region not in regional_configs:
            raise ValueError(f"Region '{region}' not configured. Available: {list(regional_configs.keys())}")
        
        config = regional_configs[region]
        analysis_nations = nations or (config["primary_powers"] + config["secondary_actors"])
        
        # Filter to only available nations
        analysis_nations = [n for n in analysis_nations if n in self.available_nations]
        
        # Analyze each nation
        nation_analyses = {}
        for nation in analysis_nations:
            nation_analyses[nation] = self.analyze_nation(nation)
        
        # Calculate power balance
        power_balance = {}
        for nation in analysis_nations:
            power_scores = []
            for metric in config["focus_areas"]:
                score, _, _ = self._extract_single_metric_score(
                    nation_analyses[nation], ComparisonMetric(metric), nation
                )
                power_scores.append(score)
            power_balance[nation] = sum(power_scores) / len(power_scores)
        
        # Analyze competition dynamics
        competition_dynamics = {}
        for i, nation_a in enumerate(analysis_nations):
            for nation_b in analysis_nations[i+1:]:
                relationship = self._assess_bilateral_relationship(nation_a, nation_b)
                competition_dynamics[(nation_a, nation_b)] = relationship
        
        # Assess stability and conflict risks
        stability_score = self._calculate_regional_stability(power_balance, competition_dynamics)
        conflict_risks = self._identify_conflict_risks(competition_dynamics, nation_analyses)
        strategic_trends = self._identify_strategic_trends(nation_analyses, region)
        
        return RegionalAnalysis(
            region=region,
            primary_powers=config["primary_powers"],
            secondary_actors=config["secondary_actors"],
            power_balance=power_balance,
            competition_dynamics=competition_dynamics,
            stability_assessment=stability_score,
            conflict_risk_areas=conflict_risks,
            strategic_trends=strategic_trends
        )
    
    def simulate_scenario(self, scenario_name: str, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Simulate multi-nation scenarios."""
        scenarios = {
            "great_power_competition": {
                "participants": ["united_states", "china", "russia"],
                "focus": ["military_modernization", "alliance_building", "economic_competition"]
            },
            "middle_east_crisis": {
                "participants": ["israel", "iran", "united_states"],
                "focus": ["nuclear_escalation", "proxy_warfare", "regional_influence"]
            },
            "taiwan_crisis": {
                "participants": ["china", "united_states"],
                "focus": ["military_capability", "alliance_response", "economic_warfare"]
            },
            "ukraine_prolonged": {
                "participants": ["russia", "united_states"],
                "focus": ["energy_diplomacy", "alliance_cohesion", "sanctions_resistance"]
            },
            "nuclear_threshold": {
                "participants": ["iran", "israel", "united_states"],
                "focus": ["nuclear_capability", "deterrence_strategies", "regional_stability"]
            }
        }
        
        if scenario_name not in scenarios:
            raise ValueError(f"Scenario '{scenario_name}' not defined. Available: {list(scenarios.keys())}")
        
        scenario = scenarios[scenario_name]
        results = {}
        
        # Run scenario-specific analysis for each participant
        for nation in scenario["participants"]:
            if nation in self.analyzers:
                # Get nation-specific scenario parameters
                nation_params = parameters.get(nation, {})
                
                # Run specialized scenario methods where available
                if scenario_name == "great_power_competition" and nation == "united_states":
                    competitor = parameters.get("primary_competitor", "china")
                    results[nation] = self.analyzers[nation].simulate_great_power_competition(
                        competitor, nation_params
                    )
                elif scenario_name == "ukraine_prolonged" and nation == "russia":
                    results[nation] = self.analyzers[nation].simulate_ukraine_conflict(nation_params)
                elif scenario_name in ["middle_east_crisis", "nuclear_threshold"] and nation == "iran":
                    nuclear_params = nation_params.copy()
                    nuclear_params["scenario"] = "threshold_state" if "nuclear" in scenario_name else "maximum_pressure"
                    results[nation] = self.analyzers[nation].simulate_nuclear_scenarios(nuclear_params)
                else:
                    results[nation] = self.analyze_nation(nation, nation_params)
        
        # Add scenario-level analysis
        results["scenario_analysis"] = {
            "scenario_name": scenario_name,
            "participants": scenario["participants"],
            "focus_areas": scenario["focus"],
            "escalation_potential": self._assess_escalation_potential(results),
            "stability_impact": self._assess_stability_impact(results),
            "strategic_recommendations": self._generate_scenario_recommendations(scenario_name, results)
        }
        
        return results
    
    def _extract_metric_scores(self, analysis_a: Dict, analysis_b: Dict, metric: ComparisonMetric, 
                              nation_a: str, nation_b: str) -> Tuple[float, float, float]:
        """Extract comparison scores for a specific metric."""
        score_a, confidence_a = self._extract_single_metric_score(analysis_a, metric, nation_a)
        score_b, confidence_b = self._extract_single_metric_score(analysis_b, metric, nation_b)
        
        return score_a, score_b, (confidence_a + confidence_b) / 2
    
    def _extract_single_metric_score(self, analysis: Dict, metric: ComparisonMetric, nation: str) -> Tuple[float, float]:
        """Extract score for a single metric from nation analysis."""
        # Default confidence
        confidence = 0.8
        
        if metric == ComparisonMetric.MILITARY_CAPABILITY:
            if nation == "united_states":
                return analysis.get("hegemonic_assessment", {}).get("overall_hegemony_strength", 0.8), confidence
            elif nation == "china":
                return analysis.get("strategic_assessment", {}).get("overall_strategic_position", 0.7), confidence
            elif nation == "russia":
                return analysis.get("strategic_assessment", {}).get("overall_power_projection", 0.6), confidence
            elif nation == "iran":
                return analysis.get("strategic_assessment", {}).get("escalation_potential", 0.5), confidence
            elif nation == "israel":
                return analysis.get("strategic_assessment", {}).get("overall_strategic_strength", 0.7), confidence
        
        elif metric == ComparisonMetric.REGIONAL_INFLUENCE:
            if nation == "china":
                return analysis.get("strategic_assessment", {}).get("regional_dominance", 0.8), confidence
            elif nation == "iran":
                return analysis.get("strategic_assessment", {}).get("overall_regional_power", 0.7), confidence
            elif nation == "united_states":
                return analysis.get("hegemonic_assessment", {}).get("alliance_reliability", 0.8), confidence
            elif nation == "russia":
                return analysis.get("strategic_assessment", {}).get("overall_power_projection", 0.6), confidence
            elif nation == "israel":
                return analysis.get("strategic_assessment", {}).get("regional_partnership_strength", 0.6), confidence
        
        elif metric == ComparisonMetric.NUCLEAR_CAPABILITY:
            if nation == "united_states":
                return 0.95, confidence
            elif nation == "russia":
                return 0.9, confidence
            elif nation == "china":
                return 0.8, confidence
            elif nation == "iran":
                return analysis.get("strategic_assessment", {}).get("escalation_potential", 0.3), confidence
            elif nation == "israel":
                return 0.7, confidence  # Estimated
        
        # Default fallback
        return 0.5, 0.5
    
    def _assess_bilateral_relationship(self, nation_a: str, nation_b: str) -> str:
        """Assess bilateral relationship type."""
        rivalry_pairs = {
            ("united_states", "china"): "strategic_rivalry",
            ("united_states", "russia"): "adversarial",
            ("united_states", "iran"): "hostile",
            ("china", "russia"): "strategic_partnership", 
            ("israel", "iran"): "adversarial",
            ("russia", "iran"): "alignment_of_convenience"
        }
        
        pair = tuple(sorted([nation_a, nation_b]))
        for key, relationship in rivalry_pairs.items():
            if set(pair) == set(key):
                return relationship
        
        return "neutral"
    
    def _calculate_regional_stability(self, power_balance: Dict[str, float], 
                                    competition_dynamics: Dict[Tuple[str, str], str]) -> float:
        """Calculate regional stability score."""
        # Check power balance distribution
        power_values = list(power_balance.values())
        power_variance = sum((x - sum(power_values)/len(power_values))**2 for x in power_values) / len(power_values)
        
        # Count hostile relationships
        hostile_count = sum(1 for rel in competition_dynamics.values() 
                           if rel in ["adversarial", "hostile"])
        
        # Higher variance and more hostility = lower stability
        stability = 1.0 - (power_variance + hostile_count * 0.1)
        return max(0.0, min(1.0, stability))
    
    def _identify_conflict_risks(self, competition_dynamics: Dict[Tuple[str, str], str], 
                               nation_analyses: Dict[str, Dict]) -> List[str]:
        """Identify areas of potential conflict."""
        risks = []
        
        for (nation_a, nation_b), relationship in competition_dynamics.items():
            if relationship in ["adversarial", "hostile"]:
                risks.append(f"{nation_a}-{nation_b} tensions")
        
        # Check for nuclear-related risks
        nuclear_nations = ["united_states", "russia", "china", "iran", "israel"]
        for nation in nuclear_nations:
            if nation in nation_analyses:
                analysis = nation_analyses[nation]
                # Look for nuclear escalation indicators
                if "nuclear" in str(analysis).lower():
                    risks.append(f"{nation} nuclear escalation risk")
        
        return risks[:5]  # Limit to top 5 risks
    
    def _identify_strategic_trends(self, nation_analyses: Dict[str, Dict], region: str) -> List[str]:
        """Identify strategic trends in the region."""
        trends = []
        
        if region == "global":
            trends.extend([
                "Great power competition intensification",
                "Nuclear proliferation concerns",
                "Information warfare expansion",
                "Alliance system restructuring"
            ])
        elif region == "east_asia":
            trends.extend([
                "China military modernization",
                "US alliance strengthening", 
                "Taiwan crisis risk",
                "Economic competition"
            ])
        elif region == "middle_east":
            trends.extend([
                "Iran nuclear threshold approach",
                "Proxy conflict proliferation",
                "Regional realignment",
                "Energy security concerns"
            ])
        elif region == "europe":
            trends.extend([
                "Russia isolation and sanctions",
                "NATO expansion and strengthening",
                "Energy dependency reduction",
                "Hybrid warfare normalization"
            ])
        
        return trends
    
    def _assess_escalation_potential(self, scenario_results: Dict[str, Any]) -> float:
        """Assess escalation potential from scenario results."""
        escalation_indicators = 0
        total_nations = len([k for k in scenario_results.keys() if k != "scenario_analysis"])
        
        for nation, result in scenario_results.items():
            if nation == "scenario_analysis":
                continue
                
            # Look for escalation indicators in results
            if isinstance(result, dict):
                # Check for high threat levels, military mobilization, etc.
                for key, value in result.items():
                    if isinstance(value, dict):
                        if "escalation" in str(value).lower() or "threat" in str(value).lower():
                            if isinstance(value, dict):
                                for subkey, subvalue in value.items():
                                    if isinstance(subvalue, (int, float)) and subvalue > 0.7:
                                        escalation_indicators += 1
        
        return min(1.0, escalation_indicators / (total_nations * 3))  # Normalize
    
    def _assess_stability_impact(self, scenario_results: Dict[str, Any]) -> float:
        """Assess stability impact from scenario results."""
        stability_factors = []
        
        for nation, result in scenario_results.items():
            if nation == "scenario_analysis":
                continue
                
            if isinstance(result, dict):
                # Look for stability-related metrics
                if "strategic_assessment" in result:
                    assessment = result["strategic_assessment"]
                    if "domestic_stability" in assessment:
                        stability_factors.append(assessment["domestic_stability"])
                    if "overall_strategic_strength" in assessment:
                        stability_factors.append(assessment["overall_strategic_strength"])
        
        if stability_factors:
            return sum(stability_factors) / len(stability_factors)
        return 0.5  # Default neutral stability
    
    def _generate_scenario_recommendations(self, scenario_name: str, results: Dict[str, Any]) -> List[str]:
        """Generate strategic recommendations for scenario."""
        recommendations = []
        
        if scenario_name == "great_power_competition":
            recommendations.extend([
                "Strengthen alliance systems and burden-sharing",
                "Invest in emerging technologies and military modernization",
                "Develop economic resilience and supply chain security",
                "Enhance strategic communication and narrative competition"
            ])
        elif scenario_name == "middle_east_crisis":
            recommendations.extend([
                "Maintain nuclear deterrence credibility",
                "Strengthen regional partnerships and coalition building",
                "Develop cyber and information warfare capabilities",
                "Prepare for proxy conflict escalation management"
            ])
        elif scenario_name == "taiwan_crisis":
            recommendations.extend([
                "Enhance military readiness and rapid response capabilities",
                "Strengthen regional alliance coordination",
                "Develop economic warfare countermeasures",
                "Prepare for information operations and narrative warfare"
            ])
        elif scenario_name == "ukraine_prolonged":
            recommendations.extend([
                "Maintain sanctions regime coordination",
                "Develop energy security alternatives",
                "Counter disinformation and hybrid warfare",
                "Strengthen NATO unity and burden-sharing"
            ])
        elif scenario_name == "nuclear_threshold":
            recommendations.extend([
                "Enhance nuclear deterrence credibility",
                "Strengthen non-proliferation regimes",
                "Develop crisis escalation management protocols",
                "Coordinate international pressure and sanctions"
            ])
        
        return recommendations


# Convenience functions
def create_unified_analyzer() -> UnifiedNationsAnalyzer:
    """Create unified nations analyzer."""
    return UnifiedNationsAnalyzer()

def quick_comparison(nation_a: str, nation_b: str) -> NationComparison:
    """Quick comparison between two nations."""
    analyzer = create_unified_analyzer()
    return analyzer.compare_nations(nation_a, nation_b)

def quick_regional_analysis(region: str) -> RegionalAnalysis:
    """Quick regional analysis."""
    analyzer = create_unified_analyzer()
    return analyzer.analyze_region(region)

def available_nations() -> List[str]:
    """Get list of available nations for analysis."""
    return ["israel", "china", "united_states", "russia", "iran"]

def available_scenarios() -> List[str]:
    """Get list of available scenarios."""
    return [
        "great_power_competition",
        "middle_east_crisis", 
        "taiwan_crisis",
        "ukraine_prolonged",
        "nuclear_threshold"
    ]


# Export classes and functions
__all__ = [
    'UnifiedNationsAnalyzer',
    'NationComparison',
    'RegionalAnalysis',
    'AnalysisScope',
    'ComparisonMetric',
    'create_unified_analyzer',
    'quick_comparison',
    'quick_regional_analysis',
    'available_nations',
    'available_scenarios',
    # Re-export individual nation analyzers
    'create_israel_analyzer',
    'create_china_analyzer', 
    'create_us_analyzer',
    'create_russia_analyzer',
    'create_iran_analyzer',
    'quick_israel_assessment',
    'quick_china_assessment',
    'quick_us_assessment', 
    'quick_russia_assessment',
    'quick_iran_assessment'
]