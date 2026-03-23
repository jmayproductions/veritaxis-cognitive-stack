"""
Geopolitics Module Collection
============================

Rule evaluation and strategy simulation modules derived from the Veritaxis
nation-state playbooks.
"""

from .geopolitical_rule_engine import GeopoliticalRuleEngineModule
from .geopolitical_catalog import GeopoliticalSystemCatalogModule
from .strategic_simulator import StrategicPolicySimulatorModule

__all__ = [
    'GeopoliticalRuleEngineModule',
    'GeopoliticalSystemCatalogModule',
    'StrategicPolicySimulatorModule',
]
