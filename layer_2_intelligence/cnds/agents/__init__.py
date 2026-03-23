"""CNDS agents — 7 specialized agents for narrative defense analysis."""
from typing import Dict, List, Any
from ..models import CNDSRegistry, NTSLevel, CNESLevel, TSSLevel, BCPLevel, RSLevel
from ..scoring_engine import CNDSEngine


class ThreatDetectionAgent:
    """Agent that computes NTS and flags narrative threats."""
    
    def __init__(self, engine: CNDSEngine):
        self.engine = engine
    
    def analyze(self) -> Dict[str, Any]:
        critical_threats = self.engine.critical_threat_scenarios()
        high_risks = [sid for sid, rec in self.engine.registry.nts_records.items() 
                     if rec.nts_level == NTSLevel.HIGH_RISK]
        threat_rankings = self.engine.rank_by_nts()
        
        return {
            "agent": "threat_detection",
            "critical_threats": critical_threats,
            "high_risk_scenarios": high_risks,
            "threat_count_critical": len(critical_threats),
            "threat_count_high": len(high_risks),
            "top_threat": threat_rankings[0] if threat_rankings else None,
            "threat_distribution": {
                level.name: len([s for s, r in self.engine.registry.nts_records.items() 
                               if r.nts_level == level])
                for level in NTSLevel
            },
        }


class StrategyAgent:
    """Agent that selects optimal counter-narrative archetypes."""
    
    ARCHETYPE_MAP = {
        "health_fear_campaign": "Direct Debunk + Authority Reinforcement",
        "legitimacy_undermining": "Prebunking + Community-Based Correction",
        "science_denial": "Narrative Reframe + Authority Reinforcement",
        "coordinated_inauthentic_behavior": "Direct Debunk + Platform Removal",
        "financial_panic_induction": "Prebunking + Authority Reinforcement",
        "technology_fear_narrative": "Narrative Reframe + Humor/Meme Counter",
        "divide_and_conquer": "Community-Based Correction + Narrative Reframe",
        "synthetic_media_attack": "Direct Debunk + Authority Reinforcement",
    }
    
    def __init__(self, engine: CNDSEngine):
        self.engine = engine
    
    def analyze(self) -> Dict[str, Any]:
        strategy_recommendations = {}
        effectiveness_by_archetype = {}
        
        for sid, scenario in self.engine.registry.scenarios.items():
            archetype = scenario.archetype
            recommended_strategy = self.ARCHETYPE_MAP.get(archetype, "Direct Debunk")
            cnes_score = self.engine.registry.cnes_records[sid].cnes
            
            strategy_recommendations[sid] = {
                "scenario": scenario.name,
                "archetype": archetype,
                "recommended_strategy": recommended_strategy,
                "current_effectiveness": cnes_score,
            }
            
            if archetype not in effectiveness_by_archetype:
                effectiveness_by_archetype[archetype] = []
            effectiveness_by_archetype[archetype].append(cnes_score)
        
        # Average effectiveness by archetype
        archetype_avg_effectiveness = {
            archetype: sum(scores) / len(scores)
            for archetype, scores in effectiveness_by_archetype.items()
        }
        
        return {
            "agent": "strategy_selection",
            "strategy_recommendations": strategy_recommendations,
            "archetype_effectiveness": archetype_avg_effectiveness,
            "most_effective_archetype": max(archetype_avg_effectiveness.items(), key=lambda x: x[1])[0],
            "least_effective_archetype": min(archetype_avg_effectiveness.items(), key=lambda x: x[1])[0],
        }


class TruthAgent:
    """Agent that computes TSS and gathers evidence strength."""
    
    def __init__(self, engine: CNDSEngine):
        self.engine = engine
    
    def analyze(self) -> Dict[str, Any]:
        verified_truth = self.engine.verified_truth_scenarios()
        strong_signals = [sid for sid, rec in self.engine.registry.tss_records.items() 
                         if rec.tss_level == TSSLevel.STRONG_SIGNAL]
        truth_rankings = self.engine.rank_by_tss()
        
        evidence_quality_analysis = {}
        for sid, rec in self.engine.registry.tss_records.items():
            evidence_quality_analysis[sid] = {
                "evidence_quality": rec.evidence_quality,
                "source_credibility": rec.source_credibility,
                "cross_verification": rec.cross_verification,
                "transparency": rec.transparency,
                "overall_tss": rec.tss,
                "weakest_component": min([
                    ("evidence", rec.evidence_quality),
                    ("credibility", rec.source_credibility),
                    ("verification", rec.cross_verification),
                    ("transparency", rec.transparency)
                ], key=lambda x: x[1])[0]
            }
        
        return {
            "agent": "truth_verification",
            "verified_truth_scenarios": verified_truth,
            "strong_signal_scenarios": strong_signals,
            "verified_count": len(verified_truth),
            "strong_count": len(strong_signals),
            "strongest_truth_signal": truth_rankings[0] if truth_rankings else None,
            "evidence_analysis": evidence_quality_analysis,
            "truth_distribution": {
                level.name: len([s for s, r in self.engine.registry.tss_records.items() 
                               if r.tss_level == level])
                for level in TSSLevel
            },
        }


class NarrativeGeneratorAgent:
    """Agent that creates counter-narratives."""
    
    def __init__(self, engine: CNDSEngine):
        self.engine = engine
    
    def analyze(self) -> Dict[str, Any]:
        narrative_templates = {}
        generation_priorities = []
        
        for sid, scenario in self.engine.registry.scenarios.items():
            nts_score = self.engine.registry.nts_records[sid].nts
            cnes_score = self.engine.registry.cnes_records[sid].cnes
            
            # Priority = high threat + low effectiveness
            priority_score = nts_score - cnes_score
            
            generation_priorities.append((sid, priority_score, scenario.name))
            
            narrative_templates[sid] = {
                "scenario": scenario.name,
                "threat_level": self.engine.registry.nts_records[sid].nts_level.value,
                "current_effectiveness": cnes_score,
                "priority_score": priority_score,
                "template_type": self._get_template_type(scenario.scenario_type.value),
            }
        
        generation_priorities.sort(key=lambda x: x[1], reverse=True)
        
        return {
            "agent": "narrative_generation",
            "narrative_templates": narrative_templates,
            "generation_priorities": generation_priorities[:5],  # Top 5 priorities
            "high_priority_count": len([p for p in generation_priorities if p[1] > 20]),
            "templates_by_type": self._count_templates_by_type(narrative_templates),
        }
    
    def _get_template_type(self, scenario_type: str) -> str:
        template_map = {
            "Health Misinformation": "Scientific Evidence Template",
            "Electoral Fraud": "Democratic Process Template",
            "Climate Change Denial": "Scientific Consensus Template",
            "Foreign Influence Operation": "Attribution Template",
            "Economic Fear/Uncertainty": "Economic Stability Template",
            "Conspiracy Theory": "Logical Reasoning Template",
            "Political Polarization": "Unity Building Template",
            "Disinformation Campaign": "Fact Check Template",
        }
        return template_map.get(scenario_type, "General Counter-Narrative Template")
    
    def _count_templates_by_type(self, templates: Dict) -> Dict[str, int]:
        type_counts = {}
        for template in templates.values():
            template_type = template["template_type"]
            type_counts[template_type] = type_counts.get(template_type, 0) + 1
        return type_counts


class DistributionAgent:
    """Agent that optimizes deployment channels."""
    
    def __init__(self, engine: CNDSEngine):
        self.engine = engine
    
    def analyze(self) -> Dict[str, Any]:
        distribution_strategy = {}
        channel_effectiveness = {}
        
        for sid, scenario in self.engine.registry.scenarios.items():
            cnes_rec = self.engine.registry.cnes_records[sid]
            
            # Analyze distribution components
            reach_score = cnes_rec.reach
            engagement_score = cnes_rec.engagement
            
            optimal_channels = self._get_optimal_channels(scenario.scenario_type.value, reach_score, engagement_score)
            
            distribution_strategy[sid] = {
                "scenario": scenario.name,
                "reach_score": reach_score,
                "engagement_score": engagement_score,
                "optimal_channels": optimal_channels,
                "distribution_effectiveness": cnes_rec.cnes,
            }
        
        return {
            "agent": "distribution_optimization",
            "distribution_strategies": distribution_strategy,
            "average_reach": sum(d["reach_score"] for d in distribution_strategy.values()) / len(distribution_strategy),
            "average_engagement": sum(d["engagement_score"] for d in distribution_strategy.values()) / len(distribution_strategy),
            "channel_recommendations": self._aggregate_channel_recommendations(distribution_strategy),
        }
    
    def _get_optimal_channels(self, scenario_type: str, reach: float, engagement: float) -> List[str]:
        channels = []
        
        if reach > 70:
            channels.append("Mass Media")
        if engagement > 70:
            channels.append("Social Media")
        if scenario_type in ["Health Misinformation", "Climate Change Denial"]:
            channels.append("Scientific Community")
        if scenario_type in ["Electoral Fraud", "Political Polarization"]:
            channels.append("Government/Official Sources")
        if scenario_type in ["Foreign Influence Operation", "Disinformation Campaign"]:
            channels.append("Platform Moderation")
        
        if not channels:
            channels.append("Community Networks")
            
        return channels
    
    def _aggregate_channel_recommendations(self, strategies: Dict) -> Dict[str, int]:
        channel_counts = {}
        for strategy in strategies.values():
            for channel in strategy["optimal_channels"]:
                channel_counts[channel] = channel_counts.get(channel, 0) + 1
        return channel_counts


class ImpactAgent:
    """Agent that computes CNES and BCP to measure intervention impact."""
    
    def __init__(self, engine: CNDSEngine):
        self.engine = engine
    
    def analyze(self) -> Dict[str, Any]:
        impact_analysis = {}
        correction_probabilities = self.engine.rank_by_bcp()
        effectiveness_rankings = self.engine.rank_by_cnes()
        
        for sid, scenario in self.engine.registry.scenarios.items():
            cnes_rec = self.engine.registry.cnes_records[sid]
            bcp_rec = self.engine.registry.bcp_records[sid]
            
            impact_analysis[sid] = {
                "scenario": scenario.name,
                "effectiveness_score": cnes_rec.cnes,
                "effectiveness_level": cnes_rec.cnes_level.value,
                "correction_probability": bcp_rec.bcp,
                "correction_level": bcp_rec.bcp_level.value,
                "belief_shift": cnes_rec.belief_shift,
                "narrative_disruption": cnes_rec.narrative_disruption,
                "impact_rating": self._calculate_impact_rating(cnes_rec.cnes, bcp_rec.bcp),
            }
        
        high_impact = [sid for sid, analysis in impact_analysis.items() if analysis["impact_rating"] > 70]
        low_impact = [sid for sid, analysis in impact_analysis.items() if analysis["impact_rating"] < 40]
        
        return {
            "agent": "impact_measurement",
            "impact_analysis": impact_analysis,
            "high_impact_interventions": high_impact,
            "low_impact_interventions": low_impact,
            "most_effective_intervention": effectiveness_rankings[0] if effectiveness_rankings else None,
            "highest_correction_probability": correction_probabilities[0] if correction_probabilities else None,
            "average_effectiveness": sum(a["effectiveness_score"] for a in impact_analysis.values()) / len(impact_analysis),
            "average_correction_probability": sum(a["correction_probability"] for a in impact_analysis.values()) / len(impact_analysis),
        }
    
    def _calculate_impact_rating(self, effectiveness: float, correction_prob: float) -> float:
        return round((effectiveness + correction_prob) / 2, 2)


class ResilienceAgent:
    """Agent that tracks RS over time and system resilience."""
    
    def __init__(self, engine: CNDSEngine):
        self.engine = engine
    
    def analyze(self) -> Dict[str, Any]:
        resilience_analysis = {}
        max_resilience = self.engine.maximum_resilience_scenarios()
        resilience_rankings = self.engine.rank_by_rs()
        
        for sid, scenario in self.engine.registry.scenarios.items():
            rs_rec = self.engine.registry.rs_records[sid]
            
            resilience_analysis[sid] = {
                "scenario": scenario.name,
                "resilience_score": rs_rec.rs,
                "resilience_level": rs_rec.rs_level.value,
                "media_literacy": rs_rec.media_literacy,
                "source_diversity": rs_rec.source_diversity,
                "cognitive_flexibility": rs_rec.cognitive_flexibility,
                "platform_transparency": rs_rec.platform_transparency,
                "weakest_component": self._identify_weakest_component(rs_rec),
            }
        
        vulnerable_scenarios = [sid for sid, rec in self.engine.registry.rs_records.items() 
                               if rec.rs_level == RSLevel.VULNERABLE]
        
        return {
            "agent": "resilience_monitoring",
            "resilience_analysis": resilience_analysis,
            "maximum_resilience_scenarios": max_resilience,
            "vulnerable_scenarios": vulnerable_scenarios,
            "most_resilient": resilience_rankings[0] if resilience_rankings else None,
            "least_resilient": resilience_rankings[-1] if resilience_rankings else None,
            "average_resilience": sum(a["resilience_score"] for a in resilience_analysis.values()) / len(resilience_analysis),
            "resilience_distribution": {
                level.name: len([s for s, r in self.engine.registry.rs_records.items() 
                               if r.rs_level == level])
                for level in RSLevel
            },
        }
    
    def _identify_weakest_component(self, rs_rec) -> str:
        components = [
            ("media_literacy", rs_rec.media_literacy),
            ("source_diversity", rs_rec.source_diversity),
            ("cognitive_flexibility", rs_rec.cognitive_flexibility),
            ("platform_transparency", rs_rec.platform_transparency),
        ]
        return min(components, key=lambda x: x[1])[0]