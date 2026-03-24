"""
Capability Registry - Explicit optional dependency management

Replaces scattered "except ImportError: X = None" patterns with:
- Centralized capability detection
- Clear error messages with installation instructions
- Runtime capability queries
- Explicit fail-fast on missing required dependencies

This is the enforcement-level dependency management system.
"""

import importlib
import sys
from typing import Dict, Set, Optional, List, Callable, Any
from dataclasses import dataclass
from enum import Enum


class CapabilityLevel(Enum):
    """Capability importance levels"""
    REQUIRED = "required"      # Framework cannot function without it
    RECOMMENDED = "recommended"  # Major features disabled without it
    OPTIONAL = "optional"      # Nice-to-have, graceful degradation


@dataclass
class Capability:
    """
    Definition of a framework capability and its dependencies.
    
    Attributes:
        name: Capability identifier (e.g., 'multimodal', 'vectorstore')
        packages: Required pip packages
        level: Importance level (REQUIRED, RECOMMENDED, OPTIONAL)
        description: What this capability enables
        install_command: How to install (e.g., 'pip install llm-framework[multimodal]')
        test_import: Import statement to test availability
    """
    name: str
    packages: List[str]
    level: CapabilityLevel
    description: str
    install_command: str
    test_import: Optional[str] = None  # Module to test import


class MissingCapabilityError(ImportError):
    """
    Raised when required capability is missing.
    
    Provides clear instructions for installation.
    """
    
    def __init__(self, capability: Capability):
        self.capability = capability
        message = (
            f"Missing required capability: '{capability.name}'\n"
            f"Description: {capability.description}\n"
            f"Required packages: {', '.join(capability.packages)}\n"
            f"Install with: {capability.install_command}"
        )
        super().__init__(message)


class CapabilityRegistry:
    """
    Centralized registry for optional dependencies.
    
    Replaces pattern:
        ```python
        try:
            from heavy_package import Feature
        except ImportError:
            Feature = None  # Silent degradation
        ```
    
    With explicit pattern:
        ```python
        from core.capability_registry import capabilities
        
        if capabilities.has('feature'):
            Feature = capabilities.import_module('feature', 'heavy_package')
        else:
            # Explicit handling or fail-fast
            capabilities.require('feature')  # Raises with install instructions
        ```
    
    Benefits:
    - No silent degradation
    - Clear error messages
    - Centralized capability definitions
    - Runtime capability introspection
    """
    
    def __init__(self):
        self._capabilities: Dict[str, Capability] = {}
        self._available: Dict[str, bool] = {}
        self._initialized = False
    
    def register(self, capability: Capability) -> None:
        """
        Register a capability.
        
        Args:
            capability: Capability definition
        """
        self._capabilities[capability.name] = capability
        # Don't check availability yet (lazy)
    
    def _check_availability(self, name: str) -> bool:
        """
        Check if capability is available (cached).
        
        Args:
            name: Capability name
            
        Returns:
            True if all required packages are importable
        """
        if name in self._available:
            return self._available[name]
        
        capability = self._capabilities.get(name)
        if not capability:
            raise KeyError(f"Unknown capability: '{name}'")
        
        # Try test import if specified
        if capability.test_import:
            try:
                importlib.import_module(capability.test_import)
                self._available[name] = True
                return True
            except ImportError:
                self._available[name] = False
                return False
        
        # Otherwise check all packages
        available = all(
            importlib.util.find_spec(pkg) is not None
            for pkg in capability.packages
        )
        self._available[name] = available
        return available
    
    def has(self, name: str) -> bool:
        """
        Check if capability is available.
        
        Args:
            name: Capability name
            
        Returns:
            True if capability is available
            
        Example:
            ```python
            if capabilities.has('multimodal'):
                # Safe to use multimodal features
                from modules.multimodal import ImageEncoder
            else:
                # Graceful degradation
                logger.warning("Multimodal features disabled")
            ```
        """
        try:
            return self._check_availability(name)
        except KeyError:
            return False
    
    def require(self, name: str) -> None:
        """
        Require a capability (fail-fast if missing).
        
        Args:
            name: Capability name
            
        Raises:
            MissingCapabilityError: If capability is not available
            
        Example:
            ```python
            # At module entry point
            capabilities.require('vectorstore')
            
            # Guaranteed: vectorstore is available
            from vectorstore import FAISSStore
            ```
        """
        if not self.has(name):
            capability = self._capabilities.get(name)
            if not capability:
                raise KeyError(f"Unknown capability: '{name}'")
            raise MissingCapabilityError(capability)
    
    def import_module(self, capability_name: str, module_name: str) -> Any:
        """
        Import a module if capability is available.
        
        Args:
            capability_name: Capability name
            module_name: Module to import
            
        Returns:
            Imported module
            
        Raises:
            MissingCapabilityError: If capability is not available
            
        Example:
            ```python
            # Fail-fast import
            PIL = capabilities.import_module('multimodal', 'PIL')
            
            # Now safe to use
            img = PIL.Image.open('test.jpg')
            ```
        """
        self.require(capability_name)
        return importlib.import_module(module_name)
    
    def get_missing_capabilities(self, level: Optional[CapabilityLevel] = None) -> List[Capability]:
        """
        Get list of missing capabilities.
        
        Args:
            level: Filter by importance level (None = all)
            
        Returns:
            List of missing Capability objects
            
        Example:
            ```python
            # Check for missing required capabilities
            missing = capabilities.get_missing_capabilities(CapabilityLevel.REQUIRED)
            if missing:
                print("ERROR: Missing required capabilities:")
                for cap in missing:
                    print(f"  - {cap.name}: {cap.install_command}")
                sys.exit(1)
            ```
        """
        missing = []
        for name, capability in self._capabilities.items():
            if level and capability.level != level:
                continue
            if not self.has(name):
                missing.append(capability)
        return missing
    
    def get_available_capabilities(self) -> List[str]:
        """
        Get list of available capability names.
        
        Returns:
            List of available capability names
        """
        return [
            name for name in self._capabilities.keys()
            if self.has(name)
        ]
    
    def check_all(self, fail_on_required: bool = True) -> Dict[str, bool]:
        """
        Check all registered capabilities.
        
        Args:
            fail_on_required: Raise error if REQUIRED capability is missing
            
        Returns:
            Dict mapping capability name to availability
            
        Raises:
            MissingCapabilityError: If required capability missing and fail_on_required=True
        """
        results = {}
        for name in self._capabilities.keys():
            available = self.has(name)
            results[name] = available
            
            if not available and fail_on_required:
                capability = self._capabilities[name]
                if capability.level == CapabilityLevel.REQUIRED:
                    raise MissingCapabilityError(capability)
        
        return results


# ============================================================================
# Global Registry Instance
# ============================================================================

capabilities = CapabilityRegistry()


# ============================================================================
# Standard Framework Capabilities
# ============================================================================

# Core capabilities
capabilities.register(Capability(
    name='multimodal',
    packages=['PIL', 'opencv-python', 'pdf2image'],
    level=CapabilityLevel.OPTIONAL,
    description='Image, video, and document processing',
    install_command='pip install llm-framework[multimodal]',
    test_import='PIL'
))

capabilities.register(Capability(
    name='vectorstore',
    packages=['faiss', 'chromadb'],
    level=CapabilityLevel.OPTIONAL,
    description='Vector database integrations (FAISS, ChromaDB)',
    install_command='pip install llm-framework[vectorstore]',
    test_import='faiss'
))

capabilities.register(Capability(
    name='monitoring',
    packages=['prometheus_client', 'opentelemetry'],
    level=CapabilityLevel.RECOMMENDED,
    description='Production monitoring and observability',
    install_command='pip install llm-framework[monitoring]',
    test_import='prometheus_client'
))

capabilities.register(Capability(
    name='advanced_nlp',
    packages=['spacy', 'transformers'],
    level=CapabilityLevel.OPTIONAL,
    description='Advanced NLP features (NER, embeddings, etc.)',
    install_command='pip install llm-framework[nlp]',
    test_import='spacy'
))

capabilities.register(Capability(
    name='enterprise',
    packages=['kubernetes', 'redis'],
    level=CapabilityLevel.OPTIONAL,
    description='Enterprise features (K8s orchestration, Redis caching)',
    install_command='pip install llm-framework[enterprise]',
    test_import='kubernetes'
))

capabilities.register(Capability(
    name='audio',
    packages=['whisper', 'pydub'],
    level=CapabilityLevel.OPTIONAL,
    description='Audio transcription and processing',
    install_command='pip install llm-framework[audio]',
    test_import='whisper'
))


# ============================================================================
# Utility Functions
# ============================================================================

def check_framework_capabilities() -> None:
    """
    Check all framework capabilities and warn about missing ones.
    
    Call this at framework initialization to provide clear feedback
    about available features.
    """
    import logging
    logger = logging.getLogger(__name__)
    
    missing_required = capabilities.get_missing_capabilities(CapabilityLevel.REQUIRED)
    if missing_required:
        for cap in missing_required:
            logger.error(f"REQUIRED capability missing: {cap.name}")
            logger.error(f"  Install: {cap.install_command}")
        raise RuntimeError("Missing required framework capabilities")
    
    missing_recommended = capabilities.get_missing_capabilities(CapabilityLevel.RECOMMENDED)
    if missing_recommended:
        for cap in missing_recommended:
            logger.warning(f"Recommended capability missing: {cap.name}")
            logger.warning(f"  Install: {cap.install_command}")
    
    available = capabilities.get_available_capabilities()
    logger.info(f"Available capabilities: {', '.join(available)}")
