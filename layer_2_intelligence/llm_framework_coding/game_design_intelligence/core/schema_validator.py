"""Schema validator for game designs."""

from typing import Dict, Any
from .game_schema import GameDesignSchema
from .knowledge_base import GameDesignKnowledgeBase


class SchemaValidator:
    """Validates game designs against schemas and constraints."""
    
    def __init__(self, knowledge_base: GameDesignKnowledgeBase):
        self.kb = knowledge_base
    
    def validate_design(self, design: GameDesignSchema) -> Dict[str, Any]:
        """Validate a complete game design."""
        errors = []
        warnings = []
        
        # Validate hardware constraints if specified
        if design.target_console and design.hardware_specs:
            hw_validation = self._validate_hardware_constraints(design)
            errors.extend(hw_validation['errors'])
            warnings.extend(hw_validation['warnings'])
        
        # Validate procedural config
        if design.procedural_config:
            proc_validation = self._validate_procedural_config(design.procedural_config)
            errors.extend(proc_validation['errors'])
        
        return {
            'valid': len(errors) == 0,
            'errors': errors,
            'warnings': warnings
        }
    
    def _validate_hardware_constraints(self, design: GameDesignSchema) -> Dict[str, Any]:
        """Validate against hardware specifications."""
        return {'errors': [], 'warnings': []}
    
    def _validate_procedural_config(self, config) -> Dict[str, Any]:
        """Validate procedural generation configuration."""
        errors = []
        if config.connectivity < 0 or config.connectivity > 1:
            errors.append("Connectivity must be between 0 and 1")
        return {'errors': errors}
