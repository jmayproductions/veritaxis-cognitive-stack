"""
Unity Implementation Intelligence

Transform game design concepts into production-ready Unity C# projects.

Integrates with:
- game_design_intelligence (conceptual game design)
- physics_math_intelligence (real physics calculations)

Generates:
- Complete Unity project structure
- C# MonoBehaviour scripts
- ScriptableObjects for data
- Input System configurations
- Component architecture recommendations
"""

from .engine import UnityImplementationEngine
from .generators.csharp_generator import CSharpGenerator, UnityScript
from .generators.project_scaffolder import ProjectScaffolder
from .mappers.component_mapper import ComponentMapper, ComponentMapping, ComponentPattern

__version__ = "1.0.0"
__author__ = "Unity Implementation Intelligence Team"

__all__ = [
    # Main engine
    'UnityImplementationEngine',
    
    # Generators
    'CSharpGenerator',
    'ProjectScaffolder',
    'UnityScript',
    
    # Mappers
    'ComponentMapper',
    'ComponentMapping',
    'ComponentPattern',
]
