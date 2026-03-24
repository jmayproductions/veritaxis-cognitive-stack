"""
Core Infrastructure Generators Package

Provides generators for foundational Unity systems:
- EventSystemGenerator: Event bus, queue, and logging
- ServiceContainerGenerator: Service locator and dependency injection
- SharedInterfacesGenerator: Common interfaces used across modules
- ConfigurationGenerator: Configuration management and feature flags
"""

from unity_core_infrastructure.generators.event_system import EventSystemGenerator
from unity_core_infrastructure.generators.service_container import ServiceContainerGenerator
from unity_core_infrastructure.generators.shared_interfaces import SharedInterfacesGenerator
from unity_core_infrastructure.generators.configuration import ConfigurationGenerator

__all__ = [
    'EventSystemGenerator',
    'ServiceContainerGenerator',
    'SharedInterfacesGenerator',
    'ConfigurationGenerator'
]
