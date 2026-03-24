"""
MaySkull Modal Processor Base

Abstract base class and registry for modality-specific processors.
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional, Type, Set
from uuid import UUID
import logging
import time

from .modality import ModalityType, ModalityCapability, ModalityProfile
from .schemas import (
    MultimodalInput,
    ProcessedModal,
    ModalEmbedding,
    ModalityMetadata,
    ModalityConfig
)

logger = logging.getLogger(__name__)


class ModalProcessor(ABC):
    """
    Abstract base class for modality-specific processors.
    
    Each processor handles a specific modality (image, audio, video, etc.)
    and provides capabilities like embedding, feature extraction, and analysis.
    """
    
    def __init__(
        self,
        config: Optional[ModalityConfig] = None,
        modality_type: ModalityType = ModalityType.UNKNOWN
    ):
        self.config = config or ModalityConfig()
        self.modality_type = modality_type
        self._initialized = False
        self._capabilities: Set[ModalityCapability] = set()
        self._model = None
        
    @abstractmethod
    def initialize(self) -> bool:
        """
        Initialize the processor (load models, allocate resources).
        
        Returns:
            bool: True if initialization successful
        """
        pass
    
    @abstractmethod
    def can_process(self, data: Any, metadata: Optional[ModalityMetadata] = None) -> bool:
        """
        Check if this processor can handle the given data.
        
        Args:
            data: Input data to check
            metadata: Optional metadata about the data
            
        Returns:
            bool: True if processor can handle this data
        """
        pass
    
    @abstractmethod
    def process(
        self,
        data: Any,
        input_id: UUID,
        metadata: Optional[ModalityMetadata] = None
    ) -> ProcessedModal:
        """
        Process the input data and return results.
        
        Args:
            data: Input data to process
            input_id: UUID of the multimodal input
            metadata: Optional metadata about the data
            
        Returns:
            ProcessedModal: Processing results including embeddings and features
        """
        pass
    
    @abstractmethod
    def embed(self, data: Any) -> Optional[ModalEmbedding]:
        """
        Generate embedding for the input data.
        
        Args:
            data: Input data to embed
            
        Returns:
            Optional[ModalEmbedding]: Embedding vector or None if failed
        """
        pass
    
    def get_capabilities(self) -> Set[ModalityCapability]:
        """Get the capabilities this processor provides"""
        return self._capabilities.copy()
    
    def has_capability(self, capability: ModalityCapability) -> bool:
        """Check if processor has a specific capability"""
        return capability in self._capabilities
    
    def validate_input(
        self,
        data: Any,
        metadata: Optional[ModalityMetadata] = None
    ) -> tuple[bool, Optional[str]]:
        """
        Validate input data.
        
        Args:
            data: Input data to validate
            metadata: Optional metadata
            
        Returns:
            tuple: (is_valid, error_message)
        """
        if data is None:
            return False, "Data is None"
        
        if metadata and not metadata.is_valid():
            return False, "Invalid metadata"
        
        return True, None
    
    def extract_features(self, data: Any) -> Dict[str, Any]:
        """
        Extract features from the data.
        Default implementation returns empty dict.
        
        Args:
            data: Input data
            
        Returns:
            Dict[str, Any]: Extracted features
        """
        return {}
    
    def cleanup(self):
        """Cleanup resources (models, memory, etc.)"""
        self._model = None
        self._initialized = False
    
    def __repr__(self) -> str:
        return (
            f"{self.__class__.__name__}("
            f"modality={self.modality_type.value}, "
            f"initialized={self._initialized}, "
            f"capabilities={len(self._capabilities)})"
        )


class ProcessorRegistry:
    """
    Registry for managing modality processors.
    
    Allows registration and lookup of processors by modality type.
    """
    
    def __init__(self):
        self._processors: Dict[ModalityType, Type[ModalProcessor]] = {}
        self._instances: Dict[ModalityType, ModalProcessor] = {}
        self._config: Optional[ModalityConfig] = None
        
    def register(
        self,
        modality_type: ModalityType,
        processor_class: Type[ModalProcessor]
    ):
        """
        Register a processor class for a modality type.
        
        Args:
            modality_type: The modality this processor handles
            processor_class: The processor class (not instance)
        """
        if not issubclass(processor_class, ModalProcessor):
            raise TypeError(f"{processor_class} must be subclass of ModalProcessor")
        
        self._processors[modality_type] = processor_class
        logger.info(f"Registered processor {processor_class.__name__} for {modality_type.value}")
    
    def get_processor(
        self,
        modality_type: ModalityType,
        config: Optional[ModalityConfig] = None
    ) -> Optional[ModalProcessor]:
        """
        Get a processor instance for a modality type.
        
        Args:
            modality_type: The modality type
            config: Optional configuration (uses registry config if not provided)
            
        Returns:
            Optional[ModalProcessor]: Processor instance or None if not found
        """
        # Return cached instance if available
        if modality_type in self._instances:
            return self._instances[modality_type]
        
        # Create new instance
        processor_class = self._processors.get(modality_type)
        if not processor_class:
            logger.warning(f"No processor registered for {modality_type.value}")
            return None
        
        config = config or self._config or ModalityConfig()
        
        try:
            processor = processor_class(config=config, modality_type=modality_type)
            
            # Initialize processor
            if processor.initialize():
                self._instances[modality_type] = processor
                logger.info(f"Initialized processor for {modality_type.value}")
                return processor
            else:
                logger.error(f"Failed to initialize processor for {modality_type.value}")
                return None
                
        except Exception as e:
            logger.error(f"Error creating processor for {modality_type.value}: {e}")
            return None
    
    def set_config(self, config: ModalityConfig):
        """Set default configuration for all processors"""
        self._config = config
    
    def is_registered(self, modality_type: ModalityType) -> bool:
        """Check if a processor is registered for a modality type"""
        return modality_type in self._processors
    
    def get_supported_modalities(self) -> List[ModalityType]:
        """Get list of all supported modality types"""
        return list(self._processors.keys())
    
    def cleanup_all(self):
        """Cleanup all processor instances"""
        for processor in self._instances.values():
            try:
                processor.cleanup()
            except Exception as e:
                logger.error(f"Error cleaning up processor: {e}")
        
        self._instances.clear()
        logger.info("Cleaned up all processors")
    
    def __repr__(self) -> str:
        return (
            f"ProcessorRegistry("
            f"registered={len(self._processors)}, "
            f"initialized={len(self._instances)})"
        )


# Global registry instance
_global_registry = ProcessorRegistry()


def get_global_registry() -> ProcessorRegistry:
    """Get the global processor registry"""
    return _global_registry


def register_processor(
    modality_type: ModalityType,
    processor_class: Type[ModalProcessor]
):
    """
    Convenience function to register a processor in the global registry.
    
    Args:
        modality_type: The modality this processor handles
        processor_class: The processor class
    """
    _global_registry.register(modality_type, processor_class)
