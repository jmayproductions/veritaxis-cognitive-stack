"""
Unity Core Infrastructure Module
Module #193 - Foundation for all other Unity modules
Version: 1.0.0

This module provides the foundational infrastructure that all other Unity modules depend on:
- Event Bus System (publish/subscribe messaging)
- Service Container (dependency injection)
- Shared Interfaces (common contracts)
- Configuration Management (centralized config)

Author: AI Assistant
Date: January 3, 2026
"""

from unity_core_infrastructure.infrastructure_engine import InfrastructureEngine
from unity_core_infrastructure.generators.event_system import EventSystemGenerator
from unity_core_infrastructure.generators.service_container import ServiceContainerGenerator
from unity_core_infrastructure.generators.shared_interfaces import SharedInterfacesGenerator
from unity_core_infrastructure.generators.configuration import ConfigurationGenerator

__version__ = "1.0.0"
__module_number__ = 193
__all__ = [
    'InfrastructureEngine',
    'EventSystemGenerator',
    'ServiceContainerGenerator',
    'SharedInterfacesGenerator',
    'ConfigurationGenerator'
]
