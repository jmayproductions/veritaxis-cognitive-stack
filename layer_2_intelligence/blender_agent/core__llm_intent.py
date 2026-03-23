# -*- coding: utf-8 -*-
"""
═══════════════════════════════════════════════════════════════════════════════
 LLM INTENT PROCESSOR - Natural Language to Blender Commands
 Sourced from BlenderGPT (gd3kr) - https://github.com/gd3kr/BlenderGPT
═══════════════════════════════════════════════════════════════════════════════
 Production-grade natural language processing for Blender automation.
 Converts user intents to executable commands for any LLM orchestrator.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Any, Optional, Callable, Tuple
from enum import Enum
import json
import re
from abc import ABC, abstractmethod

from .hardening import RateLimiter


class IntentCategory(Enum):
    """Categories of user intents."""
    CREATE = "create"           # Create objects, scenes, materials
    MODIFY = "modify"           # Transform, edit, adjust
    DELETE = "delete"           # Remove objects, data
    RENDER = "render"           # Rendering operations
    EXPORT = "export"           # Export to file formats
    IMPORT = "import"           # Import assets
    ANIMATE = "animate"         # Animation operations
    MATERIAL = "material"       # Material/shader operations
    LIGHTING = "lighting"       # Lighting setup
    CAMERA = "camera"           # Camera operations
    SCENE = "scene"             # Scene management
    QUERY = "query"             # Get information
    WORKFLOW = "workflow"       # Multi-step workflows


@dataclass
class ParsedIntent:
    """Parsed user intent with extracted entities."""
    category: IntentCategory
    action: str
    confidence: float
    entities: Dict[str, Any] = field(default_factory=dict)
    original_text: str = ""
    suggested_commands: List[Dict[str, Any]] = field(default_factory=list)
    error: Optional[str] = None  # HIGH #6 FIX: Error message for rate limiting


@dataclass
class CommandMapping:
    """Mapping from intent patterns to Blender commands."""
    pattern: str
    module: str
    command: str
    param_mapping: Dict[str, str] = field(default_factory=dict)
    default_params: Dict[str, Any] = field(default_factory=dict)


class EntityExtractor:
    """
    Extract entities from natural language text.
    Based on BlenderGPT's approach to parsing user requests.
    """
    
    # Common color names to RGB
    COLOR_MAP = {
        "red": [1.0, 0.0, 0.0, 1.0],
        "green": [0.0, 1.0, 0.0, 1.0],
        "blue": [0.0, 0.0, 1.0, 1.0],
        "yellow": [1.0, 1.0, 0.0, 1.0],
        "orange": [1.0, 0.5, 0.0, 1.0],
        "purple": [0.5, 0.0, 0.5, 1.0],
        "pink": [1.0, 0.4, 0.7, 1.0],
        "white": [1.0, 1.0, 1.0, 1.0],
        "black": [0.0, 0.0, 0.0, 1.0],
        "gray": [0.5, 0.5, 0.5, 1.0],
        "grey": [0.5, 0.5, 0.5, 1.0],
        "brown": [0.4, 0.2, 0.1, 1.0],
        "gold": [1.0, 0.84, 0.0, 1.0],
        "silver": [0.75, 0.75, 0.75, 1.0],
    }
    
    # Primitive types
    PRIMITIVES = {
        "cube": "CUBE",
        "box": "CUBE",
        "sphere": "SPHERE",
        "ball": "SPHERE",
        "cylinder": "CYLINDER",
        "tube": "CYLINDER",
        "cone": "CONE",
        "plane": "PLANE",
        "floor": "PLANE",
        "ground": "PLANE",
        "torus": "TORUS",
        "donut": "TORUS",
        "monkey": "MONKEY",
        "suzanne": "MONKEY",
        "circle": "CIRCLE",
        "grid": "GRID",
        "icosphere": "ICO_SPHERE",
        "uv sphere": "UV_SPHERE",
    }
    
    # Material types
    MATERIALS = {
        "metal": {"metallic": 1.0, "roughness": 0.2},
        "metallic": {"metallic": 1.0, "roughness": 0.2},
        "glass": {"transmission": 1.0, "roughness": 0.0},
        "transparent": {"transmission": 0.8, "roughness": 0.1},
        "matte": {"metallic": 0.0, "roughness": 0.9},
        "glossy": {"metallic": 0.0, "roughness": 0.1},
        "shiny": {"metallic": 0.0, "roughness": 0.05},
        "rough": {"metallic": 0.0, "roughness": 0.8},
        "plastic": {"metallic": 0.0, "roughness": 0.4},
        "rubber": {"metallic": 0.0, "roughness": 0.9},
        "ceramic": {"metallic": 0.0, "roughness": 0.3},
        "wood": {"metallic": 0.0, "roughness": 0.7},
        "leather": {"metallic": 0.0, "roughness": 0.6},
        "fabric": {"metallic": 0.0, "roughness": 0.95},
        "emission": {"emission_strength": 5.0},
        "glow": {"emission_strength": 10.0},
        "neon": {"emission_strength": 20.0},
    }
    
    def extract_numbers(self, text: str) -> List[float]:
        """Extract all numbers from text."""
        pattern = r'-?\d+\.?\d*'
        matches = re.findall(pattern, text)
        return [float(m) for m in matches]
    
    def extract_color(self, text: str) -> Optional[List[float]]:
        """Extract color from text."""
        text_lower = text.lower()
        for color_name, rgb in self.COLOR_MAP.items():
            if color_name in text_lower:
                return rgb
        
        # Try to extract hex color
        hex_match = re.search(r'#([0-9a-fA-F]{6})', text)
        if hex_match:
            hex_color = hex_match.group(1)
            return [
                int(hex_color[0:2], 16) / 255,
                int(hex_color[2:4], 16) / 255,
                int(hex_color[4:6], 16) / 255,
                1.0
            ]
        
        return None
    
    def extract_primitive(self, text: str) -> Optional[str]:
        """Extract primitive type from text."""
        text_lower = text.lower()
        for name, prim_type in self.PRIMITIVES.items():
            if name in text_lower:
                return prim_type
        return None
    
    def extract_material_properties(self, text: str) -> Dict[str, Any]:
        """Extract material properties from text."""
        text_lower = text.lower()
        props = {}
        
        for mat_name, mat_props in self.MATERIALS.items():
            if mat_name in text_lower:
                props.update(mat_props)
        
        # Extract color
        color = self.extract_color(text)
        if color:
            props["base_color"] = color
        
        return props
    
    def extract_location(self, text: str) -> Optional[List[float]]:
        """Extract location coordinates from text."""
        # Pattern: "at (x, y, z)" or "position x y z" or "location [x, y, z]"
        patterns = [
            r'at\s*\(?(-?\d+\.?\d*)\s*,?\s*(-?\d+\.?\d*)\s*,?\s*(-?\d+\.?\d*)\)?',
            r'position\s*(-?\d+\.?\d*)\s*(-?\d+\.?\d*)\s*(-?\d+\.?\d*)',
            r'location\s*\[?\s*(-?\d+\.?\d*)\s*,?\s*(-?\d+\.?\d*)\s*,?\s*(-?\d+\.?\d*)\s*\]?',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return [float(match.group(i)) for i in range(1, 4)]
        
        return None
    
    def extract_scale(self, text: str) -> Optional[float]:
        """Extract scale value from text."""
        patterns = [
            r'scale\s*(?:of\s*)?(\d+\.?\d*)',
            r'(\d+\.?\d*)\s*(?:times|x)\s*(?:larger|bigger|scale)',
            r'size\s*(?:of\s*)?(\d+\.?\d*)',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return float(match.group(1))
        
        return None
    
    def extract_count(self, text: str) -> Optional[int]:
        """Extract count/quantity from text."""
        patterns = [
            r'(\d+)\s*(?:of|x|times)',
            r'create\s+(\d+)',
            r'add\s+(\d+)',
            r'make\s+(\d+)',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return int(match.group(1))
        
        # Check for word numbers
        word_numbers = {
            "one": 1, "two": 2, "three": 3, "four": 4, "five": 5,
            "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10
        }
        
        text_lower = text.lower()
        for word, num in word_numbers.items():
            if word in text_lower:
                return num
        
        return None
    
    def extract_all(self, text: str) -> Dict[str, Any]:
        """Extract all entities from text."""
        entities = {}
        
        primitive = self.extract_primitive(text)
        if primitive:
            entities["primitive_type"] = primitive
        
        color = self.extract_color(text)
        if color:
            entities["color"] = color
        
        location = self.extract_location(text)
        if location:
            entities["location"] = location
        
        scale = self.extract_scale(text)
        if scale:
            entities["scale"] = scale
        
        count = self.extract_count(text)
        if count:
            entities["count"] = count
        
        mat_props = self.extract_material_properties(text)
        if mat_props:
            entities["material_properties"] = mat_props
        
        return entities


class IntentClassifier:
    """
    Classify user intent from natural language.
    Rule-based classification for deterministic behavior.
    """
    
    # Intent patterns (priority ordered)
    INTENT_PATTERNS = [
        # Create patterns
        (r'\b(create|add|make|generate|spawn|place)\b.*\b(cube|sphere|cylinder|cone|plane|mesh|object|primitive)\b',
         IntentCategory.CREATE, "create_primitive"),
        (r'\b(create|add|make)\b.*\b(scene|world)\b',
         IntentCategory.SCENE, "create_scene"),
        (r'\b(create|add|make|apply)\b.*\b(material|shader|texture)\b',
         IntentCategory.MATERIAL, "create_material"),
        (r'\b(create|add|setup)\b.*\b(light|lamp|sun|spot|area)\b',
         IntentCategory.LIGHTING, "create_light"),
        (r'\b(create|add|setup)\b.*\b(camera|cam)\b',
         IntentCategory.CAMERA, "create_camera"),
        (r'\b(create|add|make)\b.*\b(animation|anim|keyframe)\b',
         IntentCategory.ANIMATE, "create_animation"),
        (r'\b(create|generate)\b.*\b(terrain|landscape|ground)\b',
         IntentCategory.CREATE, "create_terrain"),
        
        # Modify patterns
        (r'\b(move|translate|position)\b',
         IntentCategory.MODIFY, "transform_object"),
        (r'\b(rotate|spin|turn)\b',
         IntentCategory.MODIFY, "transform_object"),
        (r'\b(scale|resize|enlarge|shrink)\b',
         IntentCategory.MODIFY, "transform_object"),
        (r'\b(change|set|modify)\b.*\b(color|colour)\b',
         IntentCategory.MATERIAL, "modify_material"),
        (r'\b(duplicate|copy|clone)\b',
         IntentCategory.MODIFY, "duplicate_object"),
        (r'\b(join|merge|combine)\b',
         IntentCategory.MODIFY, "join_objects"),
        (r'\b(separate|split)\b',
         IntentCategory.MODIFY, "separate_object"),
        
        # Delete patterns
        (r'\b(delete|remove|destroy|clear)\b',
         IntentCategory.DELETE, "delete_object"),
        
        # Render patterns
        (r'\b(render|capture|snapshot)\b',
         IntentCategory.RENDER, "render"),
        (r'\b(preview|viewport)\b',
         IntentCategory.RENDER, "preview"),
        
        # Export patterns
        (r'\b(export|save)\b.*\b(fbx|gltf|glb|obj|stl|usd)\b',
         IntentCategory.EXPORT, "export"),
        (r'\b(export)\b.*\b(unreal|ue4|ue5)\b',
         IntentCategory.EXPORT, "export_unreal"),
        (r'\b(export)\b.*\b(unity)\b',
         IntentCategory.EXPORT, "export_unity"),
        
        # Import patterns
        (r'\b(import|load|open)\b.*\b(fbx|gltf|glb|obj|stl|usd|model|asset)\b',
         IntentCategory.IMPORT, "import"),
        
        # Animate patterns
        (r'\b(animate|keyframe|motion)\b',
         IntentCategory.ANIMATE, "animate"),
        (r'\b(play|preview)\b.*\b(animation|timeline)\b',
         IntentCategory.ANIMATE, "play_animation"),
        
        # Query patterns
        (r'\b(what|how many|list|show|get|find)\b',
         IntentCategory.QUERY, "query"),
        (r'\b(select|pick|choose)\b',
         IntentCategory.QUERY, "select"),
        
        # Workflow patterns
        (r'\b(workflow|pipeline|batch|multiple)\b',
         IntentCategory.WORKFLOW, "workflow"),
        (r'\b(setup|configure)\b.*\b(scene|project|render)\b',
         IntentCategory.WORKFLOW, "setup"),
    ]
    
    def classify(self, text: str) -> Tuple[IntentCategory, str, float]:
        """
        Classify text into intent category and action.
        Returns (category, action, confidence)
        """
        text_lower = text.lower()
        
        for pattern, category, action in self.INTENT_PATTERNS:
            if re.search(pattern, text_lower):
                return (category, action, 0.9)
        
        # Default fallback
        return (IntentCategory.CREATE, "unknown", 0.3)


class LLMIntentProcessor:
    """
    Main LLM Intent Processor for Blender Agent.
    
    Converts natural language requests into structured Blender commands
    that can be executed by the agent's module system.
    
    Features:
    - Rule-based intent classification
    - Entity extraction (colors, primitives, numbers, locations)
    - Command suggestion with confidence scores
    - Multi-command workflow generation
    - Context-aware processing
    
    Based on BlenderGPT's approach but extended for full agent integration.
    """
    
    def __init__(self):
        self.classifier = IntentClassifier()
        self.extractor = EntityExtractor()
        # HIGH #6 FIX: Add rate limiting to prevent DDoS
        self.rate_limiter = RateLimiter(max_ops_per_second=10)
        self._init_command_mappings()
    
    def _init_command_mappings(self):
        """Initialize intent-to-command mappings."""
        self.command_mappings = {
            # Create primitives
            ("create", "create_primitive"): CommandMapping(
                pattern=r"create.*primitive",
                module="scene",
                command="create_primitive",
                param_mapping={"primitive_type": "type", "location": "location"},
                default_params={"type": "CUBE"}
            ),
            
            # Materials
            ("material", "create_material"): CommandMapping(
                pattern=r"create.*material",
                module="material",
                command="create_material",
                param_mapping={"color": "base_color"},
                default_params={"name": "NewMaterial"}
            ),
            ("material", "modify_material"): CommandMapping(
                pattern=r"change.*color",
                module="material",
                command="modify_material",
                param_mapping={"color": "base_color"},
                default_params={}
            ),
            
            # Transforms
            ("modify", "transform_object"): CommandMapping(
                pattern=r"(move|rotate|scale)",
                module="scene",
                command="transform_object",
                param_mapping={"location": "location", "scale": "scale"},
                default_params={}
            ),
            
            # Lighting
            ("lighting", "create_light"): CommandMapping(
                pattern=r"(create|add).*light",
                module="lighting",
                command="create_light",
                param_mapping={"color": "color"},
                default_params={"light_type": "POINT"}
            ),
            
            # Camera
            ("camera", "create_camera"): CommandMapping(
                pattern=r"(create|add).*camera",
                module="camera_array",
                command="create_camera_rig",
                param_mapping={},
                default_params={"preset": "ISOMETRIC_8"}
            ),
            
            # Render
            ("render", "render"): CommandMapping(
                pattern=r"render",
                module="render",
                command="configure_render",
                param_mapping={},
                default_params={"engine": "CYCLES", "samples": 128}
            ),
            
            # Export
            ("export", "export"): CommandMapping(
                pattern=r"export",
                module="export",
                command="export_mesh",
                param_mapping={},
                default_params={"format": "FBX"}
            ),
            ("export", "export_unreal"): CommandMapping(
                pattern=r"export.*unreal",
                module="unreal_export",
                command="export_for_unreal",
                param_mapping={},
                default_params={"preset": "ue5_standard"}
            ),
            
            # Terrain
            ("create", "create_terrain"): CommandMapping(
                pattern=r"create.*terrain",
                module="gis_terrain",
                command="create_terrain_preset",
                param_mapping={},
                default_params={"preset": "hills"}
            ),
            
            # Animation
            ("animate", "create_animation"): CommandMapping(
                pattern=r"(animate|create.*animation)",
                module="animation",
                command="set_keyframe",
                param_mapping={},
                default_params={}
            ),
            
            # Delete
            ("delete", "delete_object"): CommandMapping(
                pattern=r"delete",
                module="scene",
                command="delete_object",
                param_mapping={},
                default_params={}
            ),
        }
    
    def process(self, text: str, context: Optional[Dict[str, Any]] = None) -> ParsedIntent:
        """
        Process natural language text into structured intent.
        
        Args:
            text: Natural language input
            context: Optional context (selected objects, scene state, etc.)
        
        Returns:
            ParsedIntent with extracted information and suggested commands
        """
        # HIGH #6 FIX: Check rate limit to prevent DDoS
        user_id = context.get("user_id", "anonymous") if context else "anonymous"
        if not self.rate_limiter.check_limit(user_id):
            retry_after = self.rate_limiter.get_retry_after(user_id)
            return ParsedIntent(
                category=IntentCategory.INVALID,
                action="rate_limit_exceeded",
                confidence=1.0,
                entities={},
                original_text=text,
                suggested_commands=[],
                error=f"Rate limit exceeded. Retry after {retry_after:.1f} seconds"
            )
        
        # Classify intent
        category, action, confidence = self.classifier.classify(text)
        
        # Extract entities
        entities = self.extractor.extract_all(text)
        
        # Add context if available
        if context:
            entities["context"] = context
        
        # Generate suggested commands
        suggested_commands = self._generate_commands(category, action, entities)
        
        return ParsedIntent(
            category=category,
            action=action,
            confidence=confidence,
            entities=entities,
            original_text=text,
            suggested_commands=suggested_commands
        )
    
    def _generate_commands(
        self, 
        category: IntentCategory, 
        action: str, 
        entities: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """Generate command suggestions from intent."""
        commands = []
        
        # Look up mapping
        key = (category.value, action)
        mapping = self.command_mappings.get(key)
        
        if mapping:
            params = dict(mapping.default_params)
            
            # Map extracted entities to parameters
            for entity_key, param_key in mapping.param_mapping.items():
                if entity_key in entities:
                    params[param_key] = entities[entity_key]
            
            commands.append({
                "module": mapping.module,
                "command": mapping.command,
                "params": params,
                "confidence": 0.9
            })
        
        # Handle count for multiple objects
        if "count" in entities and entities["count"] > 1:
            count = entities["count"]
            if commands:
                # Duplicate command for each instance
                base_cmd = commands[0]
                commands = []
                for i in range(count):
                    cmd = dict(base_cmd)
                    cmd["params"] = dict(base_cmd["params"])
                    if "location" in entities:
                        # Offset each instance
                        loc = list(entities["location"])
                        loc[0] += i * 2  # Offset in X
                        cmd["params"]["location"] = loc
                    commands.append(cmd)
        
        return commands
    
    def to_agent_commands(self, intent: ParsedIntent) -> List[Dict[str, Any]]:
        """
        Convert ParsedIntent to Blender Agent command envelopes.
        
        Returns list of command envelopes ready for agent.execute()
        """
        envelopes = []
        
        for cmd in intent.suggested_commands:
            envelope = {
                "command": cmd["command"],
                "module": cmd["module"],
                "params": cmd["params"],
                "metadata": {
                    "source": "llm_intent",
                    "original_text": intent.original_text,
                    "confidence": cmd.get("confidence", intent.confidence),
                    "category": intent.category.value
                }
            }
            envelopes.append(envelope)
        
        return envelopes
    
    def get_system_prompt(self) -> str:
        """
        Get system prompt for LLM integration.
        Based on BlenderGPT's system prompt pattern.
        """
        return '''You are a Blender automation assistant integrated with a powerful agent system.

When users ask you to perform Blender operations, analyze their request and respond with structured commands.

AVAILABLE MODULES:
- scene: Object creation, transforms, scene management
- material: Materials, shaders, textures  
- animation: Keyframes, actions, animation
- camera_array: Camera rigs and presets
- lighting: Lights, HDRI, studio setups
- render: Rendering configuration and execution
- export: Export to FBX, glTF, USD, etc.
- unreal_export: Unreal Engine specific export
- gis_terrain: Terrain generation and GIS
- mesh_utils: Mesh analysis and optimization
- post_process: Compositor and post effects
- geometry_nodes: Procedural geometry

RESPONSE FORMAT:
When executing commands, respond with JSON:
```json
{
  "commands": [
    {
      "module": "scene",
      "command": "create_primitive",
      "params": {"type": "CUBE", "location": [0, 0, 0]}
    }
  ],
  "explanation": "Brief explanation of what will be done"
}
```

GUIDELINES:
- Be precise with parameters
- Use proper Blender conventions (units, axes)
- For complex requests, break into multiple commands
- Always validate before destructive operations
- Prefer non-destructive workflows when possible

Do not generate raw Python code - use the command system instead.'''
    
    def get_available_commands(self) -> Dict[str, List[str]]:
        """Get all available commands by module."""
        commands_by_module = {}
        
        for (category, action), mapping in self.command_mappings.items():
            module = mapping.module
            if module not in commands_by_module:
                commands_by_module[module] = []
            commands_by_module[module].append(mapping.command)
        
        return commands_by_module


class MaySkullAdapter:
    """
    Adapter for MaySkull LLM orchestration system.
    
    Provides interface between MaySkull's intent system and
    Blender Agent's command execution.
    """
    
    def __init__(self, agent=None):
        self.processor = LLMIntentProcessor()
        self.agent = agent
    
    def process_intent(self, mayskull_intent: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process MaySkull intent format to Blender commands.
        
        Args:
            mayskull_intent: MaySkull intent object with 'text', 'context', etc.
        
        Returns:
            Response with commands and metadata
        """
        text = mayskull_intent.get("text", "")
        context = mayskull_intent.get("context", {})
        
        # Process through intent processor
        parsed = self.processor.process(text, context)
        
        # Convert to agent commands
        commands = self.processor.to_agent_commands(parsed)
        
        return {
            "status": "success",
            "intent": {
                "category": parsed.category.value,
                "action": parsed.action,
                "confidence": parsed.confidence,
                "entities": parsed.entities
            },
            "commands": commands,
            "command_count": len(commands)
        }
    
    def execute_intent(self, mayskull_intent: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process and execute MaySkull intent.
        
        Requires agent to be set.
        """
        if not self.agent:
            return {"status": "error", "error": "No agent configured"}
        
        result = self.process_intent(mayskull_intent)
        
        if result["status"] == "success":
            execution_results = []
            
            for cmd in result["commands"]:
                try:
                    exec_result = self.agent.execute(cmd)
                    execution_results.append({
                        "command": cmd["command"],
                        "result": exec_result
                    })
                except Exception as e:
                    execution_results.append({
                        "command": cmd["command"],
                        "error": str(e)
                    })
            
            result["execution"] = execution_results
        
        return result
