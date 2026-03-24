"""
Integration adapter for Universal System Scaffolding.

Provides unified interface for generating system architecture and scaffolding.
"""

try:
    from .core import SystemGenerator
    HAS_CORE = True
except ImportError:
    HAS_CORE = False


class UniversalSystemScaffoldingAdapter:
    """Integration adapter for system scaffolding."""
    
    def __init__(self):
        self.generator = SystemGenerator() if HAS_CORE else None
    
    def generate_scaffold(self, 
                         system_name: str,
                         system_type: str,
                         requirements: dict) -> dict:
        """Generate system scaffold from requirements."""
        if not HAS_CORE:
            return {"error": "Generator not initialized"}
        
        try:
            scaffold = {
                "name": system_name,
                "type": system_type,
                "requirements": requirements,
                "structure": self._build_structure(system_type, requirements)
            }
            return {
                "status": "success",
                "scaffold": scaffold
            }
        except Exception as e:
            return {"error": str(e), "status": "failed"}
    
    def _build_structure(self, system_type: str, requirements: dict) -> dict:
        """Build system structure."""
        structure = {
            "architecture": {
                "layers": ["presentation", "business", "data"],
                "modules": [],
                "interfaces": []
            },
            "components": [],
            "dependencies": []
        }
        
        # Populate based on type and requirements
        if "modules" in requirements:
            structure["architecture"]["modules"] = requirements["modules"]
        
        if "components" in requirements:
            structure["components"] = requirements["components"]
        
        return structure
    
    def validate_scaffold(self, scaffold: dict) -> dict:
        """Validate generated scaffold."""
        issues = []
        
        # Check required fields
        if "name" not in scaffold:
            issues.append("Missing system name")
        if "structure" not in scaffold:
            issues.append("Missing structure definition")
        
        return {
            "valid": len(issues) == 0,
            "issues": issues,
            "status": "success"
        }


def get_system_generator():
    """Get system scaffolding adapter."""
    return UniversalSystemScaffoldingAdapter()
