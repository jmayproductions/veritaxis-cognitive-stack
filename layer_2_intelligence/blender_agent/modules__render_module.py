"""
RenderModule - Rendering and Output Management
===============================================

Provides render configuration, frame rendering, and animation rendering.

Commands:
- configure_render: Set up render engine and settings
- render_frame: Render single frame
- render_animation: Render animation sequence
- render_from_cameras: Render from multiple cameras
"""

from typing import Dict, Any, List
from pathlib import Path
from blender_agent.core.registry import (
    BaseModule, ModuleSpec, ModuleCategory, CommandSpec
)


class RenderModule(BaseModule):
    """
    Rendering and output management module.
    
    Handles render engine configuration, single frame rendering,
    animation sequences, and batch rendering from camera arrays.
    """
    
    def get_spec(self) -> ModuleSpec:
        return ModuleSpec(
            name="render",
            version="1.0.0",
            category=ModuleCategory.RENDER,
            description="Render engine configuration and image/animation output",
            commands={
                "configure_render": CommandSpec(
                    name="configure_render",
                    description="Configure render engine and settings",
                    inputs={
                        "engine": {"type": "string", "enum": ["CYCLES", "BLENDER_EEVEE", "BLENDER_WORKBENCH"], "default": "CYCLES"},
                        "device": {"type": "string", "enum": ["GPU", "CPU"], "default": "GPU"},
                        "samples": {"type": "integer", "default": 128},
                        "resolution_x": {"type": "integer", "default": 1920},
                        "resolution_y": {"type": "integer", "default": 1080},
                        "resolution_percentage": {"type": "integer", "min": 1, "max": 100, "default": 100},
                        "film_transparent": {"type": "boolean", "default": True, "description": "Transparent background"},
                        "use_denoising": {"type": "boolean", "default": True},
                        "pixel_filter": {"type": "string", "enum": ["BOX", "GAUSSIAN", "BLACKMAN_HARRIS"], "default": "GAUSSIAN"}
                    },
                    outputs={"success": "boolean", "settings": "object"},
                    preconditions=[],
                    failure_modes=["Invalid engine", "GPU not available"],
                    recovery_actions=["Fallback to CPU"]
                ),
                
                "render_frame": CommandSpec(
                    name="render_frame",
                    description="Render a single frame",
                    inputs={
                        "output_path": {"type": "string", "required": True},
                        "frame": {"type": "integer", "default": 1},
                        "format": {"type": "string", "enum": ["PNG", "JPEG", "TIFF", "EXR", "BMP", "WEBP"], "default": "PNG"},
                        "color_depth": {"type": "integer", "enum": [8, 16, 32], "default": 8},
                        "compression": {"type": "integer", "min": 0, "max": 100, "default": 15},
                        "color_mode": {"type": "string", "enum": ["BW", "RGB", "RGBA"], "default": "RGBA"}
                    },
                    outputs={"output_file": "string", "render_time_seconds": "float"},
                    preconditions=["Active camera must exist"],
                    failure_modes=["No camera", "Invalid path", "Render failed"],
                    recovery_actions=["Create default camera"]
                ),
                
                "render_animation": CommandSpec(
                    name="render_animation",
                    description="Render animation frame sequence",
                    inputs={
                        "output_dir": {"type": "string", "required": True},
                        "frame_start": {"type": "integer", "required": True},
                        "frame_end": {"type": "integer", "required": True},
                        "format": {"type": "string", "enum": ["PNG", "JPEG", "FFMPEG"], "default": "PNG"},
                        "filename_template": {"type": "string", "default": "frame_####"},
                        "fps": {"type": "integer", "default": 24}
                    },
                    outputs={"output_files": "array", "frame_count": "integer", "total_time_seconds": "float"},
                    preconditions=["Active camera must exist"],
                    failure_modes=["Invalid frame range", "Disk full"],
                    recovery_actions=["Reduce resolution"]
                ),
                
                "render_from_cameras": CommandSpec(
                    name="render_from_cameras",
                    description="Render from multiple cameras (for dataset generation)",
                    inputs={
                        "camera_names": {"type": "array", "items": "string", "required": True},
                        "output_dir": {"type": "string", "required": True},
                        "frame": {"type": "integer", "default": 1},
                        "format": {"type": "string", "enum": ["PNG", "JPEG"], "default": "PNG"},
                        "naming_template": {"type": "string", "default": "{camera}_{frame:04d}"}
                    },
                    outputs={"output_files": "array", "render_count": "integer"},
                    preconditions=["Cameras must exist"],
                    failure_modes=["Camera not found"],
                    recovery_actions=["Skip missing cameras"]
                ),
                
                "configure_pixel_art": CommandSpec(
                    name="configure_pixel_art",
                    description="Configure render settings for pixel art output",
                    inputs={
                        "resolution": {"type": "integer", "required": True, "description": "Base resolution (e.g., 64, 128)"},
                        "upscale_factor": {"type": "integer", "default": 1, "description": "Render at higher res then downscale"},
                        "use_freestyle": {"type": "boolean", "default": False},
                        "edge_thickness": {"type": "float", "default": 1.0}
                    },
                    outputs={"settings": "object"},
                    preconditions=[],
                    failure_modes=[],
                    recovery_actions=[]
                ),
                
                "get_render_info": CommandSpec(
                    name="get_render_info",
                    description="Get current render settings information",
                    inputs={},
                    outputs={"render_info": "object"},
                    preconditions=[],
                    failure_modes=[],
                    recovery_actions=[]
                )
            }
        )
    
    def execute(self, command: str, context) -> Dict[str, Any]:
        """Execute a render command"""
        params = context.parameters
        
        if command == "configure_render":
            return self._configure_render(params)
        elif command == "render_frame":
            return self._render_frame(params)
        elif command == "render_animation":
            return self._render_animation(params)
        elif command == "render_from_cameras":
            return self._render_from_cameras(params)
        elif command == "configure_pixel_art":
            return self._configure_pixel_art(params)
        elif command == "get_render_info":
            return self._get_render_info(params)
        else:
            raise ValueError(f"Unknown command: {command}")
    
    def _configure_render(self, params: Dict) -> Dict:
        """Configure render settings"""
        engine = params.get("engine", "CYCLES")
        device = params.get("device", "GPU")
        samples = params.get("samples", 128)
        resolution_x = params.get("resolution_x", 1920)
        resolution_y = params.get("resolution_y", 1080)
        resolution_percentage = params.get("resolution_percentage", 100)
        film_transparent = params.get("film_transparent", True)
        use_denoising = params.get("use_denoising", True)
        pixel_filter = params.get("pixel_filter", "GAUSSIAN")
        
        script = f'''
import bpy
import json

scene = bpy.context.scene
render = scene.render

# Set engine
render.engine = "{engine}"

# Resolution
render.resolution_x = {resolution_x}
render.resolution_y = {resolution_y}
render.resolution_percentage = {resolution_percentage}

# Transparency
render.film_transparent = {film_transparent}

# Engine-specific settings
if "{engine}" == "CYCLES":
    scene.cycles.device = "{device}"
    scene.cycles.samples = {samples}
    scene.cycles.use_denoising = {use_denoising}
    scene.cycles.pixel_filter_type = "{pixel_filter}"
    
    # Enable GPU if specified
    if "{device}" == "GPU":
        prefs = bpy.context.preferences.addons['cycles'].preferences
        prefs.compute_device_type = 'CUDA'  # or 'OPTIX', 'HIP', 'METAL'
        for device in prefs.devices:
            device.use = True
            
elif "{engine}" == "BLENDER_EEVEE":
    scene.eevee.taa_render_samples = {samples}
    
settings = {{
    "engine": render.engine,
    "resolution": [render.resolution_x, render.resolution_y],
    "samples": {samples},
    "transparent": render.film_transparent
}}

result = {{"success": True, "settings": settings}}
print("__RESULT__" + json.dumps(result))
'''
        
        output = self.agent._run_blender_script(script)
        return self._parse_result(output)
    
    def _render_frame(self, params: Dict) -> Dict:
        """Render a single frame"""
        output_path = params["output_path"].replace('\\', '/')
        frame = params.get("frame", 1)
        format = params.get("format", "PNG")
        color_depth = params.get("color_depth", 8)
        compression = params.get("compression", 15)
        color_mode = params.get("color_mode", "RGBA")
        
        script = f'''
import bpy
import json
import time
import os

scene = bpy.context.scene
render = scene.render

# Check for camera
if not scene.camera:
    raise ValueError("No active camera in scene")

# Set frame
scene.frame_set({frame})

# Configure output
render.image_settings.file_format = "{format}"
render.image_settings.color_mode = "{color_mode}"
render.image_settings.color_depth = str({color_depth})
render.image_settings.compression = {compression}

# Set output path
output_path = r"{output_path}"
os.makedirs(os.path.dirname(output_path), exist_ok=True)
render.filepath = output_path

# Render
start_time = time.time()
bpy.ops.render.render(write_still=True)
render_time = time.time() - start_time

result = {{
    "output_file": render.filepath,
    "render_time_seconds": round(render_time, 2)
}}
print("__RESULT__" + json.dumps(result))
'''
        
        output = self.agent._run_blender_script(script)
        return self._parse_result(output)
    
    def _render_animation(self, params: Dict) -> Dict:
        """Render animation sequence"""
        output_dir = params["output_dir"].replace('\\', '/')
        frame_start = params["frame_start"]
        frame_end = params["frame_end"]
        format = params.get("format", "PNG")
        filename_template = params.get("filename_template", "frame_####")
        fps = params.get("fps", 24)
        
        script = f'''
import bpy
import json
import time
import os

scene = bpy.context.scene
render = scene.render

# Check for camera
if not scene.camera:
    raise ValueError("No active camera in scene")

# Set frame range
scene.frame_start = {frame_start}
scene.frame_end = {frame_end}
render.fps = {fps}

# Configure output
output_dir = r"{output_dir}"
os.makedirs(output_dir, exist_ok=True)

render.filepath = os.path.join(output_dir, "{filename_template}")

if "{format}" == "FFMPEG":
    render.image_settings.file_format = 'FFMPEG'
    render.ffmpeg.format = 'MPEG4'
    render.ffmpeg.codec = 'H264'
else:
    render.image_settings.file_format = "{format}"

# Render animation
start_time = time.time()
bpy.ops.render.render(animation=True)
total_time = time.time() - start_time

# Collect output files
output_files = []
for f in range({frame_start}, {frame_end} + 1):
    if "{format}" != "FFMPEG":
        frame_path = os.path.join(output_dir, "{filename_template}".replace("####", f"{{f:04d}}") + ".{format.lower()}")
        if os.path.exists(frame_path):
            output_files.append(frame_path)

result = {{
    "output_files": output_files,
    "frame_count": {frame_end} - {frame_start} + 1,
    "total_time_seconds": round(total_time, 2)
}}
print("__RESULT__" + json.dumps(result))
'''
        
        output = self.agent._run_blender_script(script)
        return self._parse_result(output)
    
    def _render_from_cameras(self, params: Dict) -> Dict:
        """Render from multiple cameras"""
        camera_names = params["camera_names"]
        output_dir = params["output_dir"].replace('\\', '/')
        frame = params.get("frame", 1)
        format = params.get("format", "PNG")
        naming_template = params.get("naming_template", "{camera}_{frame:04d}")
        
        script = f'''
import bpy
import json
import os
import time

scene = bpy.context.scene
render = scene.render
camera_names = {camera_names}
output_dir = r"{output_dir}"
frame = {frame}

os.makedirs(output_dir, exist_ok=True)

scene.frame_set(frame)
render.image_settings.file_format = "{format}"
render.image_settings.color_mode = 'RGBA'

output_files = []
start_time = time.time()

for cam_name in camera_names:
    cam_obj = bpy.data.objects.get(cam_name)
    if not cam_obj or cam_obj.type != 'CAMERA':
        continue
    
    # Set active camera
    scene.camera = cam_obj
    
    # Generate filename
    filename = "{naming_template}".format(camera=cam_name, frame=frame)
    filepath = os.path.join(output_dir, filename + ".{format.lower()}")
    render.filepath = filepath
    
    # Render
    bpy.ops.render.render(write_still=True)
    output_files.append(filepath)

total_time = time.time() - start_time

result = {{
    "output_files": output_files,
    "render_count": len(output_files),
    "total_time_seconds": round(total_time, 2)
}}
print("__RESULT__" + json.dumps(result))
'''
        
        output = self.agent._run_blender_script(script)
        return self._parse_result(output)
    
    def _configure_pixel_art(self, params: Dict) -> Dict:
        """Configure for pixel art rendering"""
        resolution = params["resolution"]
        upscale_factor = params.get("upscale_factor", 1)
        use_freestyle = params.get("use_freestyle", False)
        edge_thickness = params.get("edge_thickness", 1.0)
        
        render_res = resolution * upscale_factor
        
        script = f'''
import bpy
import json

scene = bpy.context.scene
render = scene.render

# Set resolution
render.resolution_x = {render_res}
render.resolution_y = {render_res}
render.resolution_percentage = 100

# Transparent background
render.film_transparent = True

# Disable anti-aliasing for crisp pixels
if render.engine == 'CYCLES':
    scene.cycles.pixel_filter_type = 'BOX'
    scene.cycles.filter_width = 1.0

# Freestyle edges if requested
{f"""
scene.render.use_freestyle = True
scene.render.line_thickness = {edge_thickness}
""" if use_freestyle else """
scene.render.use_freestyle = False
"""}

settings = {{
    "resolution": {resolution},
    "render_resolution": {render_res},
    "upscale_factor": {upscale_factor},
    "freestyle": {use_freestyle}
}}

result = {{"settings": settings}}
print("__RESULT__" + json.dumps(result))
'''
        
        output = self.agent._run_blender_script(script)
        return self._parse_result(output)
    
    def _get_render_info(self, params: Dict) -> Dict:
        """Get current render settings"""
        script = '''
import bpy
import json

scene = bpy.context.scene
render = scene.render

info = {
    "engine": render.engine,
    "resolution_x": render.resolution_x,
    "resolution_y": render.resolution_y,
    "resolution_percentage": render.resolution_percentage,
    "film_transparent": render.film_transparent,
    "fps": render.fps,
    "frame_start": scene.frame_start,
    "frame_end": scene.frame_end,
    "active_camera": scene.camera.name if scene.camera else None,
    "output_path": render.filepath,
    "file_format": render.image_settings.file_format
}

# Engine-specific
if render.engine == 'CYCLES':
    info["cycles"] = {
        "samples": scene.cycles.samples,
        "device": scene.cycles.device,
        "denoising": scene.cycles.use_denoising
    }
elif render.engine == 'BLENDER_EEVEE':
    info["eevee"] = {
        "samples": scene.eevee.taa_render_samples
    }

result = {"render_info": info}
print("__RESULT__" + json.dumps(result))
'''
        
        output = self.agent._run_blender_script(script)
        return self._parse_result(output)
    
    def _parse_result(self, output: str) -> Dict:
        """Parse __RESULT__ from output"""
        import json
        for line in output.split('\n'):
            if line.startswith('__RESULT__'):
                return json.loads(line[10:])
        return {"raw_output": output}


__all__ = ['RenderModule']
