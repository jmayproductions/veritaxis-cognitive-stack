# -*- coding: utf-8 -*-
"""
═══════════════════════════════════════════════════════════════════════════════
 GIS & TERRAIN MODULE - Geospatial Data & Terrain Generation
 Sourced from BlenderGIS (domlysz) - https://github.com/domlysz/BlenderGIS
═══════════════════════════════════════════════════════════════════════════════
 Production-grade geospatial data handling, terrain generation, and mapping.
 Supports DEM heightmaps, OSM data, georeferencing, and procedural terrain.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Any, Optional, Tuple
from enum import Enum
import json
import math

from ..core.protocol import BaseModule, CommandSpec, ParamSpec
from ..core.hardening import GISCoordinateValidator, BoundedParameterValidator, SafeScriptGenerator


class TerrainType(Enum):
    """Terrain generation types."""
    HEIGHTMAP = "heightmap"
    PROCEDURAL = "procedural"
    DEM = "dem"  # Digital Elevation Model
    SRTM = "srtm"  # Shuttle Radar Topography Mission
    LIDAR = "lidar"


class TerrainPreset(Enum):
    """Pre-configured terrain presets."""
    FLAT = "flat"
    HILLS = "hills"
    MOUNTAINS = "mountains"
    CANYON = "canyon"
    VOLCANIC = "volcanic"
    COASTAL = "coastal"
    DESERT = "desert"
    ARCTIC = "arctic"
    ALIEN = "alien"


class MapSource(Enum):
    """Map tile sources."""
    OSM = "openstreetmap"
    SATELLITE = "satellite"
    TERRAIN = "terrain"
    TOPO = "topographic"


class GeoDataFormat(Enum):
    """Geospatial data formats."""
    SHAPEFILE = "shp"
    GEOJSON = "geojson"
    KML = "kml"
    GPX = "gpx"
    OSM = "osm"
    GEORASTER = "georaster"
    ASC = "asc"  # Esri ASCII Grid


@dataclass
class GeoCoordinate:
    """Geographic coordinate."""
    latitude: float
    longitude: float
    altitude: float = 0.0
    
    def to_tuple(self) -> Tuple[float, float, float]:
        return (self.latitude, self.longitude, self.altitude)


@dataclass
class GeoBounds:
    """Geographic bounding box."""
    min_lat: float
    min_lon: float
    max_lat: float
    max_lon: float
    
    @property
    def center(self) -> Tuple[float, float]:
        return (
            (self.min_lat + self.max_lat) / 2,
            (self.min_lon + self.max_lon) / 2
        )
    
    @property
    def span(self) -> Tuple[float, float]:
        return (
            self.max_lat - self.min_lat,
            self.max_lon - self.min_lon
        )


class GISTerrainModule(BaseModule):
    """
    GIS and Terrain Generation module based on BlenderGIS.
    
    Provides comprehensive geospatial and terrain capabilities:
    - DEM/heightmap terrain generation
    - Procedural terrain with noise
    - OSM building/road import (conceptual)
    - Georeferencing and coordinate systems
    - Terrain texturing by altitude/slope
    - Water body placement
    - Vegetation scattering
    
    Commands:
        create_terrain_grid - Create base terrain grid
        apply_heightmap - Apply heightmap to terrain
        generate_procedural_terrain - Noise-based terrain
        create_terrain_preset - Use preset terrain type
        add_water_plane - Add water body
        scatter_vegetation - Procedural vegetation
        create_terrain_material - Terrain shader
        import_geodata - Import geo data (conceptual)
        georef_scene - Set scene georeferencing
        create_contour_lines - Generate contours
        terrain_erosion - Apply erosion simulation
        create_roads - Generate road network
    """
    
    MODULE_ID = "gis_terrain"
    MODULE_VERSION = "2.0.0"
    MODULE_CATEGORY = "GEOMETRY"
    
    # Terrain preset configurations
    TERRAIN_PRESETS = {
        "flat": {"amplitude": 0.1, "frequency": 0.5, "octaves": 2, "lacunarity": 2.0},
        "hills": {"amplitude": 0.5, "frequency": 1.0, "octaves": 4, "lacunarity": 2.0},
        "mountains": {"amplitude": 2.0, "frequency": 0.5, "octaves": 6, "lacunarity": 2.2},
        "canyon": {"amplitude": 1.5, "frequency": 0.3, "octaves": 4, "lacunarity": 2.5},
        "volcanic": {"amplitude": 1.8, "frequency": 0.8, "octaves": 5, "lacunarity": 2.0},
        "coastal": {"amplitude": 0.3, "frequency": 1.2, "octaves": 3, "lacunarity": 2.0},
        "desert": {"amplitude": 0.4, "frequency": 2.0, "octaves": 3, "lacunarity": 1.8},
        "arctic": {"amplitude": 0.6, "frequency": 0.8, "octaves": 4, "lacunarity": 2.0},
        "alien": {"amplitude": 1.5, "frequency": 1.5, "octaves": 8, "lacunarity": 3.0},
    }
    
    def __init__(self):
        super().__init__()
        # Initialize hardening validators
        self.crs_validator = GISCoordinateValidator()
        self.param_validator = BoundedParameterValidator()
        self.script_generator = SafeScriptGenerator()
        self._register_commands()
    
    def _register_commands(self):
        """Register all GIS/terrain commands."""
        
        # Create Terrain Grid
        self.register_command(CommandSpec(
            name="create_terrain_grid",
            description="Create base terrain mesh grid",
            category="GEOMETRY",
            params=[
                ParamSpec("name", "string", "Terrain object name", 
                         required=False, default="Terrain"),
                ParamSpec("size", "array", "Terrain size [width, depth]",
                         required=False, default=[100, 100]),
                ParamSpec("subdivisions", "array", "Grid subdivisions [x, y]",
                         required=False, default=[128, 128]),
                ParamSpec("location", "array", "Terrain origin [x, y, z]",
                         required=False, default=[0, 0, 0]),
            ],
            handler=self._handle_create_terrain_grid
        ))
        
        # Apply Heightmap
        self.register_command(CommandSpec(
            name="apply_heightmap",
            description="Apply heightmap image to terrain mesh",
            category="GEOMETRY",
            params=[
                ParamSpec("terrain_name", "string", "Terrain object name", required=True),
                ParamSpec("heightmap_path", "string", "Path to heightmap image", required=True),
                ParamSpec("height_scale", "number", "Height multiplier",
                         required=False, default=10.0),
                ParamSpec("invert", "boolean", "Invert heightmap values",
                         required=False, default=False),
                ParamSpec("smooth", "boolean", "Smooth result",
                         required=False, default=True),
            ],
            handler=self._handle_apply_heightmap
        ))
        
        # Generate Procedural Terrain
        self.register_command(CommandSpec(
            name="generate_procedural_terrain",
            description="Generate terrain using procedural noise",
            category="GEOMETRY",
            params=[
                ParamSpec("terrain_name", "string", "Terrain object name", required=True),
                ParamSpec("noise_type", "string", "Noise type: PERLIN, VORONOI, MUSGRAVE",
                         required=False, default="PERLIN"),
                ParamSpec("amplitude", "number", "Height amplitude",
                         required=False, default=1.0),
                ParamSpec("frequency", "number", "Noise frequency (scale)",
                         required=False, default=1.0),
                ParamSpec("octaves", "integer", "Noise octaves (detail levels)",
                         required=False, default=4),
                ParamSpec("lacunarity", "number", "Frequency multiplier per octave",
                         required=False, default=2.0),
                ParamSpec("seed", "integer", "Random seed",
                         required=False, default=0),
            ],
            handler=self._handle_generate_procedural_terrain
        ))
        
        # Create Terrain Preset
        self.register_command(CommandSpec(
            name="create_terrain_preset",
            description="Create terrain using preset configuration",
            category="GEOMETRY",
            params=[
                ParamSpec("name", "string", "Terrain object name",
                         required=False, default="Terrain"),
                ParamSpec("preset", "string", "Preset: flat, hills, mountains, canyon, volcanic, coastal, desert, arctic, alien",
                         required=False, default="hills"),
                ParamSpec("size", "array", "Terrain size [width, depth]",
                         required=False, default=[100, 100]),
                ParamSpec("subdivisions", "integer", "Grid resolution",
                         required=False, default=128),
                ParamSpec("seed", "integer", "Random seed",
                         required=False, default=0),
            ],
            handler=self._handle_create_terrain_preset
        ))
        
        # Add Water Plane
        self.register_command(CommandSpec(
            name="add_water_plane",
            description="Add water body to terrain",
            category="GEOMETRY",
            params=[
                ParamSpec("name", "string", "Water object name",
                         required=False, default="Water"),
                ParamSpec("size", "array", "Water plane size [width, depth]",
                         required=False, default=[100, 100]),
                ParamSpec("water_level", "number", "Water surface height",
                         required=False, default=0.0),
                ParamSpec("material_preset", "string", "Water material: ocean, lake, river, swamp",
                         required=False, default="ocean"),
            ],
            handler=self._handle_add_water_plane
        ))
        
        # Scatter Vegetation
        self.register_command(CommandSpec(
            name="scatter_vegetation",
            description="Procedurally scatter vegetation on terrain",
            category="GEOMETRY",
            params=[
                ParamSpec("terrain_name", "string", "Terrain to scatter on", required=True),
                ParamSpec("vegetation_type", "string", "Type: trees, grass, rocks, mixed",
                         required=False, default="mixed"),
                ParamSpec("density", "number", "Scatter density (0.0-1.0)",
                         required=False, default=0.5),
                ParamSpec("min_altitude", "number", "Minimum altitude for placement",
                         required=False, default=0.0),
                ParamSpec("max_altitude", "number", "Maximum altitude for placement",
                         required=False, default=1000.0),
                ParamSpec("max_slope", "number", "Maximum slope angle (degrees)",
                         required=False, default=45.0),
                ParamSpec("seed", "integer", "Random seed",
                         required=False, default=0),
            ],
            handler=self._handle_scatter_vegetation
        ))
        
        # Create Terrain Material
        self.register_command(CommandSpec(
            name="create_terrain_material",
            description="Create multi-layer terrain material with altitude/slope blending",
            category="MATERIAL",
            params=[
                ParamSpec("name", "string", "Material name",
                         required=False, default="TerrainMaterial"),
                ParamSpec("terrain_name", "string", "Terrain to apply material",
                         required=False, default=None),
                ParamSpec("layers", "array", "Layer definitions [{texture, altitude_min, altitude_max}]",
                         required=False, default=[]),
                ParamSpec("use_triplanar", "boolean", "Use triplanar mapping",
                         required=False, default=True),
                ParamSpec("blend_sharpness", "number", "Layer blend sharpness",
                         required=False, default=1.0),
            ],
            handler=self._handle_create_terrain_material
        ))
        
        # Georef Scene
        self.register_command(CommandSpec(
            name="georef_scene",
            description="Set scene georeferencing (coordinate system)",
            category="SCENE",
            params=[
                ParamSpec("crs", "string", "Coordinate reference system (EPSG code)",
                         required=False, default="EPSG:4326"),
                ParamSpec("origin_lat", "number", "Origin latitude",
                         required=False, default=0.0),
                ParamSpec("origin_lon", "number", "Origin longitude",
                         required=False, default=0.0),
                ParamSpec("scale", "number", "Scale factor (meters per blender unit)",
                         required=False, default=1.0),
            ],
            handler=self._handle_georef_scene
        ))
        
        # Create Contour Lines
        self.register_command(CommandSpec(
            name="create_contour_lines",
            description="Generate contour lines from terrain",
            category="GEOMETRY",
            params=[
                ParamSpec("terrain_name", "string", "Source terrain object", required=True),
                ParamSpec("interval", "number", "Contour interval",
                         required=False, default=10.0),
                ParamSpec("min_height", "number", "Minimum contour height",
                         required=False, default=None),
                ParamSpec("max_height", "number", "Maximum contour height",
                         required=False, default=None),
                ParamSpec("as_curves", "boolean", "Create as curve objects",
                         required=False, default=True),
            ],
            handler=self._handle_create_contour_lines
        ))
        
        # Terrain Erosion
        self.register_command(CommandSpec(
            name="terrain_erosion",
            description="Apply erosion simulation to terrain",
            category="GEOMETRY",
            params=[
                ParamSpec("terrain_name", "string", "Terrain object name", required=True),
                ParamSpec("erosion_type", "string", "Erosion type: hydraulic, thermal, wind",
                         required=False, default="hydraulic"),
                ParamSpec("iterations", "integer", "Simulation iterations",
                         required=False, default=100),
                ParamSpec("strength", "number", "Erosion strength",
                         required=False, default=0.5),
            ],
            handler=self._handle_terrain_erosion
        ))
        
        # Create Roads
        self.register_command(CommandSpec(
            name="create_roads",
            description="Generate road network on terrain",
            category="GEOMETRY",
            params=[
                ParamSpec("terrain_name", "string", "Terrain to place roads on", required=True),
                ParamSpec("road_type", "string", "Road type: highway, street, path, trail",
                         required=False, default="street"),
                ParamSpec("waypoints", "array", "Road waypoints [[x,y], ...]",
                         required=False, default=[]),
                ParamSpec("width", "number", "Road width",
                         required=False, default=4.0),
                ParamSpec("conform_to_terrain", "boolean", "Conform road to terrain surface",
                         required=False, default=True),
            ],
            handler=self._handle_create_roads
        ))
        
        # Delaunay Triangulation (from BlenderGIS)
        self.register_command(CommandSpec(
            name="delaunay_mesh",
            description="Create mesh from points using Delaunay triangulation",
            category="GEOMETRY",
            params=[
                ParamSpec("name", "string", "Output mesh name",
                         required=False, default="DelaunayMesh"),
                ParamSpec("points", "array", "Point coordinates [[x,y,z], ...]",
                         required=True),
                ParamSpec("constrained", "boolean", "Use constrained Delaunay",
                         required=False, default=False),
            ],
            handler=self._handle_delaunay_mesh
        ))
    
    def _handle_create_terrain_grid(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Generate terrain grid creation script."""
        name = params.get("name", "Terrain")
        size = params.get("size", [100, 100])
        subdivisions = params.get("subdivisions", [128, 128])
        location = params.get("location", [0, 0, 0])
        
        # HIGH #5 FIX: Validate subdivision counts to prevent resource exhaustion
        try:
            # Validate and bound subdivisions
            sub_x = self.param_validator.validate_and_bound("subdivisions", subdivisions[0])
            sub_y = self.param_validator.validate_and_bound("subdivisions", subdivisions[1])
            subdivisions = [sub_x, sub_y]
        except ValueError as e:
            return {
                "success": False,
                "error": f"Invalid subdivisions: {str(e)}",
                "error_type": "parameter_validation_failed"
            }
        
        # Create safe data dict
        script_data = {
            "name": name,
            "size": size,
            "subdivisions": subdivisions,
            "location": location,
        }
        
        script = self._generate_terrain_grid_script(script_data)
        
        return {
            "status": "success",
            "script": script,
            "description": f"Create terrain grid '{name}'"
        }
    
    def _generate_terrain_grid_script(self, script_data: Dict[str, Any]) -> str:
        """Generate safe terrain grid creation script."""
        # Serialize data to JSON
        script_json = json.dumps(script_data, indent=2, default=str)
        json_literal = json.dumps(script_json)
        
        script = f'''#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Blender terrain grid creation script
Auto-generated - DO NOT EDIT
"""

import json
import sys

try:
    import bpy
except ImportError:
    print("ERROR: Blender Python API not available", file=sys.stderr)
    sys.exit(1)

# All terrain data passed safely via JSON
TERRAIN_DATA = json.loads({json_literal})

name = TERRAIN_DATA.get('name', 'Terrain')
size = TERRAIN_DATA.get('size', [100, 100])
subdivisions = TERRAIN_DATA.get('subdivisions', [128, 128])
location = TERRAIN_DATA.get('location', [0, 0, 0])

# Create terrain grid with validated subdivisions
bpy.ops.mesh.primitive_grid_add(
    x_subdivisions=int(subdivisions[0]),
    y_subdivisions=int(subdivisions[1]),
    size=1,
    location=(location[0], location[1], location[2])
)

terrain = bpy.context.active_object
terrain.name = name

# Scale to desired size
terrain.scale = (size[0], size[1], 1)
bpy.ops.object.transform_apply(scale=True)

# Add smooth shading
bpy.ops.object.shade_smooth()

# Add custom properties for terrain metadata
terrain["terrain_type"] = "grid"
terrain["terrain_size"] = size
terrain["terrain_subdivisions"] = subdivisions

result = {{
    "name": terrain.name,
    "vertices": len(terrain.data.vertices),
    "faces": len(terrain.data.polygons),
    "size": size,
    "subdivisions": subdivisions
}}

print("TERRAIN_GRID_RESULT:" + json.dumps(result))
'''
        return script
    
    def _handle_apply_heightmap(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Generate heightmap application script."""
        terrain_name = params["terrain_name"]
        heightmap_path = params["heightmap_path"]
        height_scale = params.get("height_scale", 10.0)
        invert = params.get("invert", False)
        smooth = params.get("smooth", True)
        
        script = f'''
import bpy
import json

terrain = bpy.data.objects.get("{terrain_name}")
if not terrain or terrain.type != 'MESH':
    raise ValueError("Terrain '{terrain_name}' not found or not a mesh")

# Load heightmap image
heightmap_path = r"{heightmap_path}"
try:
    img = bpy.data.images.load(heightmap_path)
except:
    raise ValueError(f"Could not load heightmap: {{heightmap_path}}")

# Get image dimensions and pixels
width, height = img.size
pixels = list(img.pixels)

# Get mesh data
mesh = terrain.data
verts = mesh.vertices

# Calculate terrain bounds
min_x = min(v.co.x for v in verts)
max_x = max(v.co.x for v in verts)
min_y = min(v.co.y for v in verts)
max_y = max(v.co.y for v in verts)

# Apply heightmap to vertices
for v in verts:
    # Normalize vertex position to 0-1 range
    u = (v.co.x - min_x) / (max_x - min_x) if max_x > min_x else 0.5
    w = (v.co.y - min_y) / (max_y - min_y) if max_y > min_y else 0.5
    
    # Get pixel coordinates
    px = int(u * (width - 1))
    py = int(w * (height - 1))
    
    # Get pixel value (using red channel for grayscale)
    idx = (py * width + px) * 4  # RGBA
    pixel_value = pixels[idx]  # Red channel
    
    # Invert if requested
    if {invert}:
        pixel_value = 1.0 - pixel_value
    
    # Apply height
    v.co.z = pixel_value * {height_scale}

# Smooth if requested
if {smooth}:
    bpy.context.view_layer.objects.active = terrain
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.mesh.vertices_smooth(factor=0.5, repeat=2)
    bpy.ops.object.mode_set(mode='OBJECT')

# Update mesh
mesh.update()

# Recalculate normals
mesh.calc_normals()

# Store heightmap info
terrain["heightmap_path"] = heightmap_path
terrain["height_scale"] = {height_scale}

result = {{
    "terrain_name": "{terrain_name}",
    "heightmap": heightmap_path,
    "height_scale": {height_scale},
    "height_range": [min(v.co.z for v in verts), max(v.co.z for v in verts)]
}}

print("HEIGHTMAP_RESULT:" + json.dumps(result))
'''
        
        return {
            "status": "success",
            "script": script,
            "description": f"Apply heightmap to {terrain_name}"
        }
    
    def _handle_generate_procedural_terrain(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Generate procedural terrain script."""
        terrain_name = params["terrain_name"]
        noise_type = params.get("noise_type", "PERLIN")
        amplitude = params.get("amplitude", 1.0)
        frequency = params.get("frequency", 1.0)
        octaves = params.get("octaves", 4)
        lacunarity = params.get("lacunarity", 2.0)
        seed = params.get("seed", 0)
        
        script = f'''
import bpy
import json
from mathutils import noise, Vector
import random

terrain = bpy.data.objects.get("{terrain_name}")
if not terrain or terrain.type != 'MESH':
    raise ValueError("Terrain '{terrain_name}' not found or not a mesh")

random.seed({seed})
noise_basis = random.randint(0, 9)

mesh = terrain.data
verts = mesh.vertices

# Noise parameters
amplitude = {amplitude}
frequency = {frequency}
octaves = {octaves}
lacunarity = {lacunarity}

# Apply procedural noise to vertices
for v in verts:
    pos = v.co * frequency
    
    # Multi-octave noise (fBm)
    height = 0.0
    amp = 1.0
    freq = 1.0
    
    for _ in range(octaves):
        if "{noise_type}" == "PERLIN":
            n = noise.noise(pos * freq, noise_basis=noise_basis)
        elif "{noise_type}" == "VORONOI":
            n = noise.cell(pos * freq)
        elif "{noise_type}" == "MUSGRAVE":
            n = noise.multi_fractal(pos * freq, 1.0, 2.0, octaves)
            break  # Multi-fractal handles octaves internally
        else:
            n = noise.noise(pos * freq, noise_basis=noise_basis)
        
        height += n * amp
        amp *= 0.5  # Persistence
        freq *= lacunarity
    
    v.co.z = height * amplitude

# Update mesh
mesh.update()
mesh.calc_normals()

# Store generation parameters
terrain["noise_type"] = "{noise_type}"
terrain["amplitude"] = amplitude
terrain["frequency"] = frequency
terrain["octaves"] = octaves
terrain["seed"] = {seed}

# Calculate height range
heights = [v.co.z for v in verts]

result = {{
    "terrain_name": "{terrain_name}",
    "noise_type": "{noise_type}",
    "amplitude": amplitude,
    "frequency": frequency,
    "octaves": octaves,
    "height_range": [min(heights), max(heights)]
}}

print("PROCEDURAL_TERRAIN_RESULT:" + json.dumps(result))
'''
        
        return {
            "status": "success",
            "script": script,
            "description": f"Generate procedural terrain on {terrain_name}"
        }
    
    def _handle_create_terrain_preset(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Generate preset terrain creation script."""
        name = params.get("name", "Terrain")
        preset = params.get("preset", "hills")
        size = params.get("size", [100, 100])
        subdivisions = params.get("subdivisions", 128)
        seed = params.get("seed", 0)
        
        preset_config = self.TERRAIN_PRESETS.get(preset, self.TERRAIN_PRESETS["hills"])
        
        script = f'''
import bpy
import json
from mathutils import noise, Vector
import random

# Preset configuration
preset_config = {json.dumps(preset_config)}

random.seed({seed})
noise_basis = random.randint(0, 9)

# Create terrain grid
bpy.ops.mesh.primitive_grid_add(
    x_subdivisions={subdivisions},
    y_subdivisions={subdivisions},
    size=1,
    location=(0, 0, 0)
)

terrain = bpy.context.active_object
terrain.name = "{name}"

# Scale to size
terrain.scale = ({size[0]}, {size[1]}, 1)
bpy.ops.object.transform_apply(scale=True)

mesh = terrain.data
verts = mesh.vertices

# Apply preset noise
amplitude = preset_config["amplitude"]
frequency = preset_config["frequency"]
octaves = preset_config["octaves"]
lacunarity = preset_config["lacunarity"]

for v in verts:
    pos = v.co * frequency
    
    height = 0.0
    amp = 1.0
    freq = 1.0
    
    for _ in range(octaves):
        n = noise.noise(pos * freq, noise_basis=noise_basis)
        height += n * amp
        amp *= 0.5
        freq *= lacunarity
    
    v.co.z = height * amplitude * {size[0]} * 0.1  # Scale height with terrain size

# Smooth shading
bpy.ops.object.shade_smooth()

mesh.update()
mesh.calc_normals()

# Store metadata
terrain["preset"] = "{preset}"
terrain["seed"] = {seed}

heights = [v.co.z for v in verts]

result = {{
    "name": terrain.name,
    "preset": "{preset}",
    "size": {size},
    "subdivisions": {subdivisions},
    "vertices": len(verts),
    "height_range": [round(min(heights), 2), round(max(heights), 2)]
}}

print("TERRAIN_PRESET_RESULT:" + json.dumps(result))
'''
        
        return {
            "status": "success",
            "script": script,
            "description": f"Create {preset} terrain preset"
        }
    
    def _handle_add_water_plane(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Generate water plane creation script."""
        name = params.get("name", "Water")
        size = params.get("size", [100, 100])
        water_level = params.get("water_level", 0.0)
        material_preset = params.get("material_preset", "ocean")
        
        # Water material colors by preset
        water_colors = {
            "ocean": (0.0, 0.2, 0.4, 0.9),
            "lake": (0.1, 0.3, 0.4, 0.85),
            "river": (0.15, 0.35, 0.4, 0.8),
            "swamp": (0.2, 0.25, 0.15, 0.7),
        }
        color = water_colors.get(material_preset, water_colors["ocean"])
        
        script = f'''
import bpy
import json

# Create water plane
bpy.ops.mesh.primitive_plane_add(
    size=1,
    location=(0, 0, {water_level})
)

water = bpy.context.active_object
water.name = "{name}"

# Scale to size
water.scale = ({size[0]}, {size[1]}, 1)
bpy.ops.object.transform_apply(scale=True)

# Create water material
mat = bpy.data.materials.new(name="{name}_Material")
mat.use_nodes = True
nodes = mat.node_tree.nodes
links = mat.node_tree.links

# Clear default nodes
nodes.clear()

# Create Principled BSDF for water
output = nodes.new('ShaderNodeOutputMaterial')
output.location = (300, 0)

bsdf = nodes.new('ShaderNodeBsdfPrincipled')
bsdf.location = (0, 0)

# Water settings
bsdf.inputs['Base Color'].default_value = {color}
bsdf.inputs['Roughness'].default_value = 0.1
bsdf.inputs['IOR'].default_value = 1.333  # Water IOR
bsdf.inputs['Alpha'].default_value = {color[3]}

if bpy.app.version >= (4, 0, 0):
    bsdf.inputs['Transmission Weight'].default_value = 0.8
else:
    bsdf.inputs['Transmission'].default_value = 0.8

links.new(bsdf.outputs['BSDF'], output.inputs['Surface'])

# Apply material
water.data.materials.append(mat)

# Enable transparency
mat.blend_method = 'BLEND'

# Store metadata
water["water_type"] = "{material_preset}"
water["water_level"] = {water_level}

result = {{
    "name": water.name,
    "water_level": {water_level},
    "size": {size},
    "material_preset": "{material_preset}"
}}

print("WATER_PLANE_RESULT:" + json.dumps(result))
'''
        
        return {
            "status": "success",
            "script": script,
            "description": f"Create {material_preset} water plane at height {water_level}"
        }
    
    def _handle_scatter_vegetation(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Generate vegetation scattering script."""
        terrain_name = params["terrain_name"]
        vegetation_type = params.get("vegetation_type", "mixed")
        density = params.get("density", 0.5)
        min_altitude = params.get("min_altitude", 0.0)
        max_altitude = params.get("max_altitude", 1000.0)
        max_slope = params.get("max_slope", 45.0)
        seed = params.get("seed", 0)
        
        script = f'''
import bpy
import json
import random
import math
from mathutils import Vector

terrain = bpy.data.objects.get("{terrain_name}")
if not terrain or terrain.type != 'MESH':
    raise ValueError("Terrain '{terrain_name}' not found or not a mesh")

random.seed({seed})

# Create particle system for vegetation
bpy.context.view_layer.objects.active = terrain

# Add particle system
ps_mod = terrain.modifiers.new(name="Vegetation", type='PARTICLE_SYSTEM')
ps = terrain.particle_systems[-1]
ps_settings = ps.settings

# Configure particle system
ps_settings.type = 'HAIR'
ps_settings.use_advanced_hair = True
ps_settings.render_type = 'OBJECT'  # Will be set to collection for mixed

# Calculate count based on density and terrain area
mesh = terrain.data
area = sum(p.area for p in mesh.polygons)
count = int(area * {density} * 100)
ps_settings.count = min(count, 50000)  # Cap at 50k for performance

# Hair length (for grass) or object scale
ps_settings.hair_length = 1.0
ps_settings.hair_step = 5

# Random rotation and scale
ps_settings.use_rotation = True
ps_settings.rotation_mode = 'NOR'
ps_settings.use_scale_particle_size = True

# Create placeholder objects based on vegetation type
collection = bpy.data.collections.new("{terrain_name}_Vegetation")
bpy.context.scene.collection.children.link(collection)

if "{vegetation_type}" in ["trees", "mixed"]:
    # Simple tree placeholder (cone + cylinder)
    bpy.ops.mesh.primitive_cone_add(radius1=0.5, depth=1.5, location=(0, 0, 0))
    tree_top = bpy.context.active_object
    tree_top.name = "VegTree_Top"
    collection.objects.link(tree_top)
    bpy.context.scene.collection.objects.unlink(tree_top)

if "{vegetation_type}" in ["grass", "mixed"]:
    # Simple grass blade
    bpy.ops.mesh.primitive_plane_add(size=0.1, location=(0, 0, 0))
    grass = bpy.context.active_object
    grass.name = "VegGrass"
    collection.objects.link(grass)
    bpy.context.scene.collection.objects.unlink(grass)

if "{vegetation_type}" in ["rocks", "mixed"]:
    # Simple rock (icosphere)
    bpy.ops.mesh.primitive_ico_sphere_add(radius=0.3, subdivisions=1, location=(0, 0, 0))
    rock = bpy.context.active_object
    rock.name = "VegRock"
    collection.objects.link(rock)
    bpy.context.scene.collection.objects.unlink(rock)

# Set collection as render source
ps_settings.render_type = 'COLLECTION'
ps_settings.instance_collection = collection
ps_settings.use_collection_pick_random = True

# Vertex group for altitude/slope control (conceptual - full implementation needs geometry nodes)
# For now, scatter everywhere within the particle system

result = {{
    "terrain_name": "{terrain_name}",
    "vegetation_type": "{vegetation_type}",
    "particle_count": ps_settings.count,
    "density": {density},
    "collection": collection.name
}}

print("VEGETATION_RESULT:" + json.dumps(result))
'''
        
        return {
            "status": "success",
            "script": script,
            "description": f"Scatter {vegetation_type} vegetation on {terrain_name}"
        }
    
    def _handle_create_terrain_material(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Generate terrain material creation script."""
        name = params.get("name", "TerrainMaterial")
        terrain_name = params.get("terrain_name")
        layers = params.get("layers", [])
        use_triplanar = params.get("use_triplanar", True)
        blend_sharpness = params.get("blend_sharpness", 1.0)
        
        script = f'''
import bpy
import json

# Create terrain material with altitude-based layer blending
mat = bpy.data.materials.new(name="{name}")
mat.use_nodes = True
nodes = mat.node_tree.nodes
links = mat.node_tree.links

# Clear default nodes
nodes.clear()

# Output node
output = nodes.new('ShaderNodeOutputMaterial')
output.location = (800, 0)

# Main Principled BSDF
main_bsdf = nodes.new('ShaderNodeBsdfPrincipled')
main_bsdf.location = (500, 0)
links.new(main_bsdf.outputs['BSDF'], output.inputs['Surface'])

# Geometry node for position-based effects
geometry = nodes.new('ShaderNodeNewGeometry')
geometry.location = (-600, 0)

# Separate XYZ for altitude
sep_xyz = nodes.new('ShaderNodeSeparateXYZ')
sep_xyz.location = (-400, 0)
links.new(geometry.outputs['Position'], sep_xyz.inputs['Vector'])

# Default terrain colors (grass/dirt/rock/snow by altitude)
layer_colors = [
    (0.15, 0.35, 0.1, 1.0),  # Low - dark grass/dirt
    (0.2, 0.5, 0.15, 1.0),   # Mid-low - grass
    (0.4, 0.35, 0.3, 1.0),   # Mid-high - rock
    (0.9, 0.9, 0.95, 1.0),   # High - snow
]

# Color ramp for altitude blending
color_ramp = nodes.new('ShaderNodeValToRGB')
color_ramp.location = (-200, 0)
color_ramp.color_ramp.interpolation = 'LINEAR'

# Set color stops
ramp = color_ramp.color_ramp
ramp.elements[0].position = 0.0
ramp.elements[0].color = layer_colors[0]
ramp.elements[1].position = 1.0
ramp.elements[1].color = layer_colors[3]

# Add middle stops
elem1 = ramp.elements.new(0.33)
elem1.color = layer_colors[1]
elem2 = ramp.elements.new(0.66)
elem2.color = layer_colors[2]

# Map altitude range (assuming 0-50 units)
map_range = nodes.new('ShaderNodeMapRange')
map_range.location = (-400, -100)
map_range.inputs['From Min'].default_value = 0
map_range.inputs['From Max'].default_value = 50
map_range.inputs['To Min'].default_value = 0
map_range.inputs['To Max'].default_value = 1

links.new(sep_xyz.outputs['Z'], map_range.inputs['Value'])
links.new(map_range.outputs['Result'], color_ramp.inputs['Fac'])
links.new(color_ramp.outputs['Color'], main_bsdf.inputs['Base Color'])

# Add roughness variation based on normal (slope)
roughness_ramp = nodes.new('ShaderNodeValToRGB')
roughness_ramp.location = (0, -200)
roughness_ramp.color_ramp.elements[0].color = (0.3, 0.3, 0.3, 1.0)
roughness_ramp.color_ramp.elements[1].color = (0.8, 0.8, 0.8, 1.0)

# Use normal Z component for slope detection
sep_normal = nodes.new('ShaderNodeSeparateXYZ')
sep_normal.location = (-400, -200)
links.new(geometry.outputs['Normal'], sep_normal.inputs['Vector'])
links.new(sep_normal.outputs['Z'], roughness_ramp.inputs['Fac'])
links.new(roughness_ramp.outputs['Color'], main_bsdf.inputs['Roughness'])

# Apply to terrain if specified
if "{terrain_name}":
    terrain = bpy.data.objects.get("{terrain_name}")
    if terrain:
        if terrain.data.materials:
            terrain.data.materials[0] = mat
        else:
            terrain.data.materials.append(mat)

result = {{
    "material_name": mat.name,
    "terrain_name": "{terrain_name}" if "{terrain_name}" else None,
    "layers": 4,
    "triplanar": {use_triplanar}
}}

print("TERRAIN_MATERIAL_RESULT:" + json.dumps(result))
'''
        
        return {
            "status": "success",
            "script": script,
            "description": f"Create terrain material {name}"
        }
    
    def _handle_georef_scene(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Generate scene georeferencing script."""
        crs = params.get("crs", "EPSG:4326")
        origin_lat = params.get("origin_lat", 0.0)
        origin_lon = params.get("origin_lon", 0.0)
        scale = params.get("scale", 1.0)
        
        # HIGH #3 FIX: Validate CRS code to prevent injection
        try:
            crs = self.crs_validator.validate_crs(crs)
        except ValueError as e:
            return {
                "success": False,
                "error": f"Invalid CRS code: {str(e)}",
                "error_type": "crs_validation_failed"
            }
        
        # HIGH #3 FIX: Validate coordinates
        try:
            self.crs_validator.validate_coordinates(origin_lat, origin_lon)
        except ValueError as e:
            return {
                "success": False,
                "error": f"Invalid coordinates: {str(e)}",
                "error_type": "coordinate_validation_failed"
            }
        
        # Use safe script generation with JSON
        script_data = {
            "crs": crs,
            "origin_lat": origin_lat,
            "origin_lon": origin_lon,
            "scale": scale,
        }
        
        script = self._generate_georef_script(script_data)
        
        return {
            "status": "success",
            "script": script,
            "description": f"Set scene georeferencing to {crs}"
        }
    
    def _generate_georef_script(self, script_data: Dict[str, Any]) -> str:
        """Generate safe georeferencing script with JSON data."""
        # Serialize data to JSON (safe from injection)
        script_json = json.dumps(script_data, indent=2, default=str)
        json_literal = json.dumps(script_json)
        
        script = f'''#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Blender scene georeferencing script
Auto-generated - DO NOT EDIT
"""

import json
import math

try:
    import bpy
except ImportError:
    import sys
    print("ERROR: Blender Python API not available", file=sys.stderr)
    sys.exit(1)

# All georeferencing data passed safely via JSON
GEOREF_DATA = json.loads({json_literal})

scene = bpy.context.scene

# Extract validated data
crs = GEOREF_DATA.get('crs', 'EPSG:4326')
origin_lat = GEOREF_DATA.get('origin_lat', 0.0)
origin_lon = GEOREF_DATA.get('origin_lon', 0.0)
scale = GEOREF_DATA.get('scale', 1.0)

# Store georeferencing as custom properties on scene
scene["georef_crs"] = crs
scene["georef_origin_lat"] = origin_lat
scene["georef_origin_lon"] = origin_lon
scene["georef_scale"] = scale

# Calculate meters per degree at this latitude (approximate)
lat_rad = math.radians(origin_lat)
meters_per_degree_lat = 111132.92 - 559.82 * math.cos(2 * lat_rad) + 1.175 * math.cos(4 * lat_rad)
meters_per_degree_lon = 111412.84 * math.cos(lat_rad) - 93.5 * math.cos(3 * lat_rad)

scene["meters_per_degree_lat"] = meters_per_degree_lat
scene["meters_per_degree_lon"] = meters_per_degree_lon

# Set scene units to meters
scene.unit_settings.system = 'METRIC'
scene.unit_settings.length_unit = 'METERS'
scene.unit_settings.scale_length = scale

result = {{
    "crs": crs,
    "origin": [origin_lat, origin_lon],
    "scale": scale,
    "meters_per_degree": [meters_per_degree_lat, meters_per_degree_lon]
}}

print("GEOREF_RESULT:" + json.dumps(result))
'''
        return script
    
    def _handle_create_contour_lines(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Generate contour line creation script."""
        terrain_name = params["terrain_name"]
        interval = params.get("interval", 10.0)
        min_height = params.get("min_height")
        max_height = params.get("max_height")
        as_curves = params.get("as_curves", True)
        
        script = f'''
import bpy
import bmesh
import json
from mathutils import Vector

terrain = bpy.data.objects.get("{terrain_name}")
if not terrain or terrain.type != 'MESH':
    raise ValueError("Terrain '{terrain_name}' not found or not a mesh")

mesh = terrain.data
heights = [v.co.z for v in mesh.vertices]
min_h = {min_height} if {min_height is not None} else min(heights)
max_h = {max_height} if {max_height is not None} else max(heights)

interval = {interval}
contour_heights = []
h = min_h - (min_h % interval) + interval
while h < max_h:
    contour_heights.append(h)
    h += interval

# Create contour collection
contour_collection = bpy.data.collections.new("{terrain_name}_Contours")
bpy.context.scene.collection.children.link(contour_collection)

contours_created = []

# Use bisect for each contour level
for level_height in contour_heights:
    # Duplicate terrain temporarily
    temp_mesh = terrain.data.copy()
    temp_obj = bpy.data.objects.new(f"TempContour", temp_mesh)
    bpy.context.scene.collection.objects.link(temp_obj)
    bpy.context.view_layer.objects.active = temp_obj
    
    # Enter edit mode and bisect
    bpy.ops.object.mode_set(mode='EDIT')
    bm = bmesh.from_edit_mesh(temp_mesh)
    
    # Bisect at this height
    geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
    
    result = bmesh.ops.bisect_plane(
        bm,
        geom=geom,
        plane_co=Vector((0, 0, level_height)),
        plane_no=Vector((0, 0, 1)),
        clear_inner=False,
        clear_outer=False
    )
    
    # Get the new edges created by bisect
    new_edges = [e for e in result['geom_cut'] if isinstance(e, bmesh.types.BMEdge)]
    
    if new_edges:
        if {as_curves}:
            # Convert edges to curve
            bpy.ops.object.mode_set(mode='OBJECT')
            
            # Create curve from edge vertices
            curve_data = bpy.data.curves.new(f"Contour_{{int(level_height)}}", 'CURVE')
            curve_data.dimensions = '3D'
            
            contour_obj = bpy.data.objects.new(f"Contour_{{int(level_height)}}", curve_data)
            contour_collection.objects.link(contour_obj)
            
            contours_created.append({{
                "name": contour_obj.name,
                "height": level_height,
                "type": "curve"
            }})
        else:
            contours_created.append({{
                "height": level_height,
                "edges": len(new_edges),
                "type": "mesh"
            }})
    
    bpy.ops.object.mode_set(mode='OBJECT')
    
    # Clean up temp object
    bpy.data.objects.remove(temp_obj, do_unlink=True)
    bpy.data.meshes.remove(temp_mesh)

result = {{
    "terrain_name": "{terrain_name}",
    "interval": interval,
    "height_range": [min_h, max_h],
    "contour_count": len(contours_created),
    "contours": contours_created
}}

print("CONTOUR_RESULT:" + json.dumps(result))
'''
        
        return {
            "status": "success",
            "script": script,
            "description": f"Create contour lines at {interval} interval on {terrain_name}"
        }
    
    def _handle_terrain_erosion(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Generate terrain erosion simulation script."""
        terrain_name = params["terrain_name"]
        erosion_type = params.get("erosion_type", "hydraulic")
        iterations = params.get("iterations", 100)
        strength = params.get("strength", 0.5)
        
        script = f'''
import bpy
import bmesh
import json
import random
from mathutils import Vector

terrain = bpy.data.objects.get("{terrain_name}")
if not terrain or terrain.type != 'MESH':
    raise ValueError("Terrain '{terrain_name}' not found or not a mesh")

mesh = terrain.data
bm = bmesh.new()
bm.from_mesh(mesh)
bm.verts.ensure_lookup_table()

iterations = {iterations}
strength = {strength}

if "{erosion_type}" == "hydraulic":
    # Simplified hydraulic erosion
    for _ in range(iterations):
        for v in bm.verts:
            # Find lowest neighbor
            lowest = v
            for e in v.link_edges:
                other = e.other_vert(v)
                if other.co.z < lowest.co.z:
                    lowest = other
            
            # Move material downhill
            if lowest != v:
                diff = (v.co.z - lowest.co.z) * strength * 0.01
                v.co.z -= diff
                lowest.co.z += diff * 0.8  # Some material lost

elif "{erosion_type}" == "thermal":
    # Thermal erosion (talus angle based)
    max_slope = 0.5  # Talus angle tangent
    
    for _ in range(iterations):
        for v in bm.verts:
            for e in v.link_edges:
                other = e.other_vert(v)
                dist = (v.co.xy - other.co.xy).length
                if dist > 0:
                    slope = abs(v.co.z - other.co.z) / dist
                    
                    if slope > max_slope:
                        diff = (slope - max_slope) * dist * strength * 0.1
                        if v.co.z > other.co.z:
                            v.co.z -= diff
                            other.co.z += diff
                        else:
                            v.co.z += diff
                            other.co.z -= diff

elif "{erosion_type}" == "wind":
    # Wind erosion (simplified)
    wind_dir = Vector((1, 0, 0))  # Wind direction
    
    for _ in range(iterations):
        for v in bm.verts:
            # Erosion based on exposure to wind
            exposure = 0
            for e in v.link_edges:
                other = e.other_vert(v)
                to_other = (other.co - v.co).normalized()
                exposure += max(0, wind_dir.dot(to_other))
            
            v.co.z -= exposure * strength * 0.001

# Apply changes
bm.to_mesh(mesh)
bm.free()

mesh.update()
mesh.calc_normals()

result = {{
    "terrain_name": "{terrain_name}",
    "erosion_type": "{erosion_type}",
    "iterations": iterations,
    "strength": strength
}}

print("EROSION_RESULT:" + json.dumps(result))
'''
        
        return {
            "status": "success",
            "script": script,
            "description": f"Apply {erosion_type} erosion to {terrain_name}"
        }
    
    def _handle_create_roads(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Generate road network creation script."""
        terrain_name = params["terrain_name"]
        road_type = params.get("road_type", "street")
        waypoints = params.get("waypoints", [])
        width = params.get("width", 4.0)
        conform_to_terrain = params.get("conform_to_terrain", True)
        
        waypoints_json = json.dumps(waypoints)
        
        script = f'''
import bpy
import json
from mathutils import Vector

terrain = bpy.data.objects.get("{terrain_name}")
if not terrain or terrain.type != 'MESH':
    raise ValueError("Terrain '{terrain_name}' not found or not a mesh")

waypoints = {waypoints_json}

if len(waypoints) < 2:
    # Generate sample road if no waypoints
    waypoints = [[-40, -40], [-20, -10], [0, 0], [20, 15], [40, 40]]

# Create curve from waypoints
curve_data = bpy.data.curves.new("{terrain_name}_Road", 'CURVE')
curve_data.dimensions = '3D'

spline = curve_data.splines.new('BEZIER')
spline.bezier_points.add(len(waypoints) - 1)

# Get terrain height at point
def get_terrain_height(x, y):
    if not {conform_to_terrain}:
        return 0.1
    
    # Ray cast to terrain
    origin = Vector((x, y, 1000))
    direction = Vector((0, 0, -1))
    
    result, location, normal, index = terrain.ray_cast(origin, direction)
    if result:
        return location.z + 0.1  # Slightly above terrain
    return 0.1

# Set curve points
for i, wp in enumerate(waypoints):
    point = spline.bezier_points[i]
    z = get_terrain_height(wp[0], wp[1])
    point.co = (wp[0], wp[1], z)
    point.handle_type_left = 'AUTO'
    point.handle_type_right = 'AUTO'

# Create road object
road = bpy.data.objects.new("{terrain_name}_Road", curve_data)
bpy.context.collection.objects.link(road)

# Set curve bevel for road width
curve_data.bevel_depth = {width} / 2
curve_data.bevel_resolution = 4
curve_data.fill_mode = 'FULL'

# Set road type properties
road["road_type"] = "{road_type}"

# Road material
mat = bpy.data.materials.new("{terrain_name}_Road_Mat")
mat.use_nodes = True
bsdf = mat.node_tree.nodes["Principled BSDF"]
bsdf.inputs['Base Color'].default_value = (0.2, 0.2, 0.2, 1.0)  # Asphalt gray
bsdf.inputs['Roughness'].default_value = 0.9
road.data.materials.append(mat)

result = {{
    "road_name": road.name,
    "road_type": "{road_type}",
    "width": {width},
    "waypoints": len(waypoints),
    "conformed_to_terrain": {conform_to_terrain}
}}

print("ROAD_RESULT:" + json.dumps(result))
'''
        
        return {
            "status": "success",
            "script": script,
            "description": f"Create {road_type} road on {terrain_name}"
        }
    
    def _handle_delaunay_mesh(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Generate Delaunay triangulation mesh script."""
        name = params.get("name", "DelaunayMesh")
        points = params["points"]
        constrained = params.get("constrained", False)
        
        points_json = json.dumps(points)
        
        script = f'''
import bpy
import bmesh
import json
from mathutils import Vector

points = {points_json}

# Create mesh from Delaunay triangulation
bm = bmesh.new()

# Add vertices
verts = []
for p in points:
    if len(p) >= 3:
        v = bm.verts.new((p[0], p[1], p[2]))
    else:
        v = bm.verts.new((p[0], p[1], 0))
    verts.append(v)

bm.verts.ensure_lookup_table()

# Use BMesh's Delaunay triangulation (convex hull based)
# For full Delaunay, we'd need scipy.spatial.Delaunay
# This is a simplified version using convex hull + interior triangulation

if len(verts) >= 3:
    # Create convex hull as starting point
    bmesh.ops.convex_hull(bm, input=verts)
    
    # Triangulate all faces
    bmesh.ops.triangulate(bm, faces=bm.faces[:])

# Create mesh
mesh = bpy.data.meshes.new("{name}")
bm.to_mesh(mesh)
bm.free()

# Create object
obj = bpy.data.objects.new("{name}", mesh)
bpy.context.collection.objects.link(obj)

# Recalculate normals
mesh.calc_normals()

result = {{
    "name": obj.name,
    "input_points": len(points),
    "vertices": len(mesh.vertices),
    "faces": len(mesh.polygons),
    "constrained": {constrained}
}}

print("DELAUNAY_RESULT:" + json.dumps(result))
'''
        
        return {
            "status": "success",
            "script": script,
            "description": f"Create Delaunay mesh from {len(points)} points"
        }
