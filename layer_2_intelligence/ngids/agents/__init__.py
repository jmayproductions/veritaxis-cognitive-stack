"""NGIDS Agent swarm — 6 specialist agents."""
from layer_2_intelligence.ngids.agents.first_signal_agent import FirstSignalAgent
from layer_2_intelligence.ngids.agents.injection_analysis_agent import InjectionAnalysisAgent
from layer_2_intelligence.ngids.agents.pathway_agent import PathwayAgent
from layer_2_intelligence.ngids.agents.adoption_agent import AdoptionAgent
from layer_2_intelligence.ngids.agents.origin_credibility_agent import OriginCredibilityAgent
from layer_2_intelligence.ngids.agents.archetype_classifier_agent import ArchetypeClassifierAgent

__all__ = [
    "FirstSignalAgent",
    "InjectionAnalysisAgent",
    "PathwayAgent",
    "AdoptionAgent",
    "OriginCredibilityAgent",
    "ArchetypeClassifierAgent",
]
