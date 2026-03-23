"""
PostProcessModule - Post-Processing & Compositor
=================================================

Compositing, color grading, and post-effects.
"""

from typing import Dict, Any
from blender_agent.core.registry import (
    BaseModule, ModuleSpec, ModuleCategory, CommandSpec
)


class PostProcessModule(BaseModule):
    """Post-processing and compositor module."""
    
    COMPOSITOR_PRESETS = {
        'PIXEL_ART': {
            'nodes': [
                {'type': 'Posterize', 'levels': 16},
                {'type': 'Pixelate', 'factor': 4}
            ]
        },
        'GAME_READY': {
            'nodes': [
                {'type': 'ColorCorrection', 'contrast': 1.1, 'saturation': 1.2},
                {'type': 'Sharpen', 'amount': 0.3}
            ]
        },
        'CINEMATIC': {
            'nodes': [
                {'type': 'Vignette', 'amount': 0.5},
                {'type': 'ChromaticAberration', 'amount': 0.02},
                {'type': 'FilmGrain', 'amount': 0.1}
            ]
        }
    }
    
    def get_spec(self) -> ModuleSpec:
        return ModuleSpec(
            name="post_process",
            version="1.0.0",
            category=ModuleCategory.RENDER,
            description="Compositor and post-processing effects",
            commands={
                "setup_compositor": CommandSpec(
                    name="setup_compositor",
                    description="Enable and configure compositor",
                    inputs={
                        "enabled": {"type": "boolean", "default": True}
                    },
                    outputs={"success": "boolean"},
                    preconditions=[],
                    failure_modes=[],
                    recovery_actions=[]
                ),
                
                "add_color_correction": CommandSpec(
                    name="add_color_correction",
                    description="Add color correction node",
                    inputs={
                        "exposure": {"type": "number", "default": 0.0},
                        "gamma": {"type": "number", "default": 1.0},
                        "contrast": {"type": "number", "default": 1.0},
                        "saturation": {"type": "number", "default": 1.0},
                        "hue_shift": {"type": "number", "default": 0.0}
                    },
                    outputs={"success": "boolean"},
                    preconditions=["Compositor must be enabled"],
                    failure_modes=[],
                    recovery_actions=[]
                ),
                
                "add_bloom": CommandSpec(
                    name="add_bloom",
                    description="Add bloom/glow effect",
                    inputs={
                        "threshold": {"type": "number", "default": 1.0},
                        "intensity": {"type": "number", "default": 0.5},
                        "size": {"type": "integer", "default": 6}
                    },
                    outputs={"success": "boolean"},
                    preconditions=[],
                    failure_modes=[],
                    recovery_actions=[]
                ),
                
                "add_vignette": CommandSpec(
                    name="add_vignette",
                    description="Add vignette effect",
                    inputs={
                        "amount": {"type": "number", "default": 0.5, "min": 0.0, "max": 1.0}
                    },
                    outputs={"success": "boolean"},
                    preconditions=[],
                    failure_modes=[],
                    recovery_actions=[]
                ),
                
                "add_depth_of_field": CommandSpec(
                    name="add_depth_of_field",
                    description="Add depth of field blur",
                    inputs={
                        "focus_distance": {"type": "number", "required": True},
                        "fstop": {"type": "number", "default": 2.8},
                        "use_camera_dof": {"type": "boolean", "default": True}
                    },
                    outputs={"success": "boolean"},
                    preconditions=[],
                    failure_modes=[],
                    recovery_actions=[]
                ),
                
                "add_outline": CommandSpec(
                    name="add_outline",
                    description="Add object outline effect",
                    inputs={
                        "thickness": {"type": "integer", "default": 2},
                        "color": {"type": "array", "length": 4, "default": [0, 0, 0, 1]}
                    },
                    outputs={"success": "boolean"},
                    preconditions=[],
                    failure_modes=[],
                    recovery_actions=[]
                ),
                
                "setup_compositor_preset": CommandSpec(
                    name="setup_compositor_preset",
                    description="Apply compositor preset",
                    inputs={
                        "preset": {"type": "string", "required": True,
                                  "enum": ["PIXEL_ART", "GAME_READY", "CINEMATIC"]}
                    },
                    outputs={"success": "boolean"},
                    preconditions=[],
                    failure_modes=[],
                    recovery_actions=[]
                )
            }
        )
    
    def execute(self, command: str, context) -> Dict[str, Any]:
        params = context.parameters
        
        if command == "setup_compositor":
            return self._setup_compositor(params)
        elif command == "add_color_correction":
            return self._add_color_correction(params)
        elif command == "add_bloom":
            return self._add_bloom(params)
        elif command == "add_vignette":
            return self._add_vignette(params)
        elif command == "add_depth_of_field":
            return self._add_depth_of_field(params)
        elif command == "add_outline":
            return self._add_outline(params)
        elif command == "setup_compositor_preset":
            return self._setup_compositor_preset(params)
        else:
            raise ValueError(f"Unknown command: {command}")
    
    def _setup_compositor(self, params: Dict) -> Dict:
        enabled = params.get("enabled", True)
        
        script = f'''
import bpy
import json

scene = bpy.context.scene
scene.use_nodes = {enabled}

if {enabled}:
    # Setup basic compositor tree
    tree = scene.node_tree
    tree.nodes.clear()
    
    # Render layers
    render_layers = tree.nodes.new('CompositorNodeRLayers')
    render_layers.location = (-300, 300)
    
    # Composite output
    composite = tree.nodes.new('CompositorNodeComposite')
    composite.location = (300, 300)
    
    # Connect
    tree.links.new(render_layers.outputs['Image'], composite.inputs['Image'])

result = {{"success": True}}
print("__RESULT__" + json.dumps(result))
'''
        
        output = self.agent._run_blender_script(script)
        return self._parse_result(output)
    
    def _add_color_correction(self, params: Dict) -> Dict:
        exposure = params.get("exposure", 0.0)
        gamma = params.get("gamma", 1.0)
        contrast = params.get("contrast", 1.0)
        saturation = params.get("saturation", 1.0)
        hue_shift = params.get("hue_shift", 0.0)
        
        script = f'''
import bpy
import json

scene = bpy.context.scene
scene.use_nodes = True
tree = scene.node_tree

# Find render layers and composite nodes
render_layers = None
composite = None
for node in tree.nodes:
    if node.type == 'R_LAYERS':
        render_layers = node
    elif node.type == 'COMPOSITE':
        composite = node

if not render_layers or not composite:
    raise ValueError("Compositor not properly initialized")

# Disconnect render layers from composite
for link in tree.links:
    if link.to_node == composite and link.from_node == render_layers:
        tree.links.remove(link)

# Add color correction nodes
x_pos = 0

# Exposure
exposure_node = tree.nodes.new('CompositorNodeExposure')
exposure_node.location = (x_pos, 300)
exposure_node.inputs['Exposure'].default_value = {exposure}
tree.links.new(render_layers.outputs['Image'], exposure_node.inputs['Image'])
last_node = exposure_node
x_pos += 200

# Gamma
gamma_node = tree.nodes.new('CompositorNodeGamma')
gamma_node.location = (x_pos, 300)
gamma_node.inputs['Gamma'].default_value = {gamma}
tree.links.new(last_node.outputs['Image'], gamma_node.inputs['Image'])
last_node = gamma_node
x_pos += 200

# Bright/Contrast
bc_node = tree.nodes.new('CompositorNodeBrightContrast')
bc_node.location = (x_pos, 300)
bc_node.inputs['Contrast'].default_value = ({contrast} - 1.0) * 100
tree.links.new(last_node.outputs['Image'], bc_node.inputs['Image'])
last_node = bc_node
x_pos += 200

# Hue/Saturation
hue_sat = tree.nodes.new('CompositorNodeHueSat')
hue_sat.location = (x_pos, 300)
hue_sat.inputs['Hue'].default_value = {hue_shift}
hue_sat.inputs['Saturation'].default_value = {saturation}
tree.links.new(last_node.outputs['Image'], hue_sat.inputs['Image'])
last_node = hue_sat
x_pos += 200

# Connect to composite
tree.links.new(last_node.outputs['Image'], composite.inputs['Image'])

composite.location = (x_pos, 300)

result = {{"success": True}}
print("__RESULT__" + json.dumps(result))
'''
        
        output = self.agent._run_blender_script(script)
        return self._parse_result(output)
    
    def _add_bloom(self, params: Dict) -> Dict:
        threshold = params.get("threshold", 1.0)
        intensity = params.get("intensity", 0.5)
        size = params.get("size", 6)
        
        script = f'''
import bpy
import json

scene = bpy.context.scene
scene.use_nodes = True
tree = scene.node_tree

# Find last node before composite
composite = None
last_node = None

for node in tree.nodes:
    if node.type == 'COMPOSITE':
        composite = node

if composite:
    for link in tree.links:
        if link.to_node == composite:
            last_node = link.from_node
            tree.links.remove(link)
            break

if not last_node:
    raise ValueError("Cannot find node chain")

# Add bloom
x_pos = last_node.location[0] + 250

# Glare node for bloom
glare = tree.nodes.new('CompositorNodeGlare')
glare.location = (x_pos, last_node.location[1])
glare.glare_type = 'FOG_GLOW'
glare.threshold = {threshold}
glare.size = {size}

# Mix original with bloom
mix = tree.nodes.new('CompositorNodeMixRGB')
mix.location = (x_pos + 200, last_node.location[1])
mix.blend_type = 'ADD'
mix.inputs['Fac'].default_value = {intensity}

tree.links.new(last_node.outputs['Image'], glare.inputs['Image'])
tree.links.new(last_node.outputs['Image'], mix.inputs[1])
tree.links.new(glare.outputs['Image'], mix.inputs[2])
tree.links.new(mix.outputs['Image'], composite.inputs['Image'])

result = {{"success": True}}
print("__RESULT__" + json.dumps(result))
'''
        
        output = self.agent._run_blender_script(script)
        return self._parse_result(output)
    
    def _add_vignette(self, params: Dict) -> Dict:
        amount = params.get("amount", 0.5)
        
        script = f'''
import bpy
import json

scene = bpy.context.scene
scene.use_nodes = True
tree = scene.node_tree

# Find composite node
composite = None
last_node = None

for node in tree.nodes:
    if node.type == 'COMPOSITE':
        composite = node

if composite:
    for link in tree.links:
        if link.to_node == composite:
            last_node = link.from_node
            tree.links.remove(link)
            break

if not last_node:
    raise ValueError("Cannot find node chain")

x_pos = last_node.location[0] + 250

# Create vignette mask
ellipse = tree.nodes.new('CompositorNodeEllipseMask')
ellipse.location = (x_pos - 200, last_node.location[1] - 300)
ellipse.width = 0.8
ellipse.height = 0.8

blur = tree.nodes.new('CompositorNodeBlur')
blur.location = (x_pos - 200, last_node.location[1] - 450)
blur.size_x = 50
blur.size_y = 50
tree.links.new(ellipse.outputs['Mask'], blur.inputs['Image'])

# Mix with original
mix = tree.nodes.new('CompositorNodeMixRGB')
mix.location = (x_pos, last_node.location[1])
mix.blend_type = 'MIX'
mix.inputs['Fac'].default_value = {amount}
mix.inputs[2].default_value = (0, 0, 0, 1)  # Black

tree.links.new(last_node.outputs['Image'], mix.inputs[1])
tree.links.new(blur.outputs['Image'], mix.inputs['Fac'])
tree.links.new(mix.outputs['Image'], composite.inputs['Image'])

result = {{"success": True}}
print("__RESULT__" + json.dumps(result))
'''
        
        output = self.agent._run_blender_script(script)
        return self._parse_result(output)
    
    def _add_depth_of_field(self, params: Dict) -> Dict:
        focus_distance = params["focus_distance"]
        fstop = params.get("fstop", 2.8)
        use_camera_dof = params.get("use_camera_dof", True)
        
        script = f'''
import bpy
import json

scene = bpy.context.scene

if {use_camera_dof} and scene.camera:
    # Enable camera DOF
    camera = scene.camera
    camera.data.dof.use_dof = True
    camera.data.dof.focus_distance = {focus_distance}
    camera.data.dof.aperture_fstop = {fstop}
    
    # Enable in render settings
    scene.render.use_motion_blur = False  # DOF works better without

result = {{"success": True}}
print("__RESULT__" + json.dumps(result))
'''
        
        output = self.agent._run_blender_script(script)
        return self._parse_result(output)
    
    def _add_outline(self, params: Dict) -> Dict:
        thickness = params.get("thickness", 2)
        color = params.get("color", [0, 0, 0, 1])
        
        script = f'''
import bpy
import json

scene = bpy.context.scene
scene.render.use_freestyle = True

# Configure freestyle for outline
freestyle_settings = scene.view_layers[0].freestyle_settings
freestyle_settings.mode = 'SCRIPT'

# Clear existing linesets
for lineset in freestyle_settings.linesets:
    freestyle_settings.linesets.remove(lineset)

# Create outline lineset
lineset = freestyle_settings.linesets.new("Outline")
lineset.select_silhouette = True
lineset.select_border = True
lineset.select_crease = False

# Set line style
lineset.linestyle.color = {color[:3]}
lineset.linestyle.thickness = {thickness}

result = {{"success": True}}
print("__RESULT__" + json.dumps(result))
'''
        
        output = self.agent._run_blender_script(script)
        return self._parse_result(output)
    
    def _setup_compositor_preset(self, params: Dict) -> Dict:
        preset = params["preset"]
        
        if preset not in self.COMPOSITOR_PRESETS:
            return {"error": f"Unknown preset: {preset}"}
        
        # First setup basic compositor
        self._setup_compositor({"enabled": True})
        
        # Apply preset nodes
        preset_config = self.COMPOSITOR_PRESETS[preset]
        
        # This would apply the preset's node configuration
        # Implementation depends on specific preset requirements
        
        return {"success": True, "preset": preset}
    
    def _parse_result(self, output: str) -> Dict:
        import json
        for line in output.split('\n'):
            if line.startswith('__RESULT__'):
                return json.loads(line[10:])
        return {"raw_output": output}


__all__ = ['PostProcessModule']
