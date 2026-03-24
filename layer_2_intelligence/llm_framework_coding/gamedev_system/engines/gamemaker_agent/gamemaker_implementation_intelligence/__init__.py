"""
GameMaker Implementation Intelligence

Transform game design concepts into production-ready GameMaker Studio projects with GML code.

Integrates with:
- game_design_intelligence (conceptual game design)
- physics_math_intelligence (real physics calculations)

Generates:
- Complete GameMaker project structure (.yyp)
- GML scripts for objects and events
- Room layouts
- Object architecture recommendations
"""

from .engine import GameMakerImplementationEngine
from .generators.gml_generator import GMLGenerator, GMLScript
from .generators.project_scaffolder import ProjectScaffolder
from .mappers.object_mapper import ObjectMapper, ObjectMapping, ObjectPattern

__version__ = "1.0.0"
__author__ = "GameMaker Implementation Intelligence Team"

__all__ = [
    # Main engine
    'GameMakerImplementationEngine',
    
    # Generators
    'GMLGenerator',
    'ProjectScaffolder',
    'GMLScript',
    
    # Mappers
    'ObjectMapper',
    'ObjectMapping',
    'ObjectPattern',
]
