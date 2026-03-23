# Physics Motion Adapter
# blender_agent/motion_adapters/physics_adapter.py
#
# Integrate soft-body physics systems from nsfw_soft_body_animation.py and
# character physics modules (ms_kitty, luna_okko, etc.) with PixelSynth pipeline.

import json
import math
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass, field

# =============================================================================
# PHYSICS SIMULATION PARAMETERS
# =============================================================================

@dataclass
class PhysicsParams:
    """Physics simulation parameters"""
    timestep: float = 1.0 / 60.0  # 60 FPS
    gravity: Tuple[float, float, float] = (0.0, 0.0, -9.81)
    damping: float = 0.98
    stiffness: float = 100.0
    mass_distribution: str = "uniform"  # uniform, top_heavy, bottom_heavy
    volume_preservation: float = 0.95  # 0-1, how much to preserve volume

@dataclass
class SoftBodyConfig:
    """Soft body simulation configuration"""
    enabled: bool = True
    regions: List[str] = field(default_factory=list)  # Body regions to simulate
    spring_stiffness: float = 50.0
    spring_damping: float = 0.1
    max_deformation: float = 0.2  # Max deformation as fraction of size
    collision_enabled: bool = True

# =============================================================================
# SPRING-MASS SIMULATION
# =============================================================================

class Particle:
    """Single particle in mass-spring system"""
    
    def __init__(
        self,
        position: List[float],
        mass: float = 1.0,
        fixed: bool = False
    ):
        self.position = list(position)
        self.velocity = [0.0, 0.0, 0.0]
        self.acceleration = [0.0, 0.0, 0.0]
        self.mass = mass
        self.fixed = fixed
        self.force = [0.0, 0.0, 0.0]
    
    def apply_force(self, force: List[float]):
        """Apply force to particle"""
        for i in range(3):
            self.force[i] += force[i]
    
    def integrate(self, dt: float, gravity: Tuple[float, float, float], damping: float):
        """Verlet integration step"""
        if self.fixed:
            return
        
        # Apply gravity
        for i in range(3):
            self.force[i] += gravity[i] * self.mass
        
        # Calculate acceleration
        for i in range(3):
            self.acceleration[i] = self.force[i] / self.mass
        
        # Update velocity
        for i in range(3):
            self.velocity[i] = (self.velocity[i] + self.acceleration[i] * dt) * damping
        
        # Update position
        for i in range(3):
            self.position[i] += self.velocity[i] * dt
        
        # Clear forces
        self.force = [0.0, 0.0, 0.0]

class Spring:
    """Spring connecting two particles"""
    
    def __init__(
        self,
        p1_idx: int,
        p2_idx: int,
        rest_length: float,
        stiffness: float,
        damping: float
    ):
        self.p1_idx = p1_idx
        self.p2_idx = p2_idx
        self.rest_length = rest_length
        self.stiffness = stiffness
        self.damping = damping
    
    def apply_force(self, particles: List[Particle]):
        """Apply spring force to connected particles"""
        p1 = particles[self.p1_idx]
        p2 = particles[self.p2_idx]
        
        # Calculate displacement
        delta = [p2.position[i] - p1.position[i] for i in range(3)]
        length = math.sqrt(sum(d * d for d in delta))
        
        if length < 0.0001:
            return
        
        # Spring force (Hooke's law)
        displacement = length - self.rest_length
        force_magnitude = self.stiffness * displacement
        
        # Damping force
        rel_velocity = [p2.velocity[i] - p1.velocity[i] for i in range(3)]
        velocity_along_spring = sum(rel_velocity[i] * delta[i] / length for i in range(3))
        damping_force = self.damping * velocity_along_spring
        
        # Total force
        total_force = force_magnitude + damping_force
        
        # Apply forces
        force = [total_force * delta[i] / length for i in range(3)]
        
        p1.apply_force(force)
        p2.apply_force([-f for f in force])

class SoftBodySimulator:
    """Mass-spring soft body simulator"""
    
    def __init__(self, config: SoftBodyConfig, physics: PhysicsParams):
        self.config = config
        self.physics = physics
        self.particles: List[Particle] = []
        self.springs: List[Spring] = []
        self.time = 0.0
    
    def create_region(
        self,
        base_position: List[float],
        size: float,
        resolution: int = 3,
        fixed_base: bool = True
    ):
        """Create soft body region as particle grid"""
        
        # Create particle grid
        start_idx = len(self.particles)
        
        for z in range(resolution):
            for y in range(resolution):
                for x in range(resolution):
                    pos = [
                        base_position[0] + (x / (resolution - 1) - 0.5) * size,
                        base_position[1] + (y / (resolution - 1) - 0.5) * size,
                        base_position[2] + (z / (resolution - 1)) * size
                    ]
                    
                    # Fix bottom layer if requested
                    fixed = fixed_base and z == 0
                    
                    self.particles.append(Particle(pos, mass=1.0, fixed=fixed))
        
        # Create springs between adjacent particles
        for z in range(resolution):
            for y in range(resolution):
                for x in range(resolution):
                    idx = start_idx + z * resolution * resolution + y * resolution + x
                    
                    # Structural springs (adjacent)
                    if x < resolution - 1:
                        neighbor_idx = idx + 1
                        self._add_spring(idx, neighbor_idx, "structural")
                    if y < resolution - 1:
                        neighbor_idx = idx + resolution
                        self._add_spring(idx, neighbor_idx, "structural")
                    if z < resolution - 1:
                        neighbor_idx = idx + resolution * resolution
                        self._add_spring(idx, neighbor_idx, "structural")
                    
                    # Shear springs (diagonal)
                    if x < resolution - 1 and y < resolution - 1:
                        self._add_spring(idx, idx + resolution + 1, "shear")
                        self._add_spring(idx + 1, idx + resolution, "shear")
                    
                    # Bend springs (skip one)
                    if x < resolution - 2:
                        self._add_spring(idx, idx + 2, "bend")
                    if y < resolution - 2:
                        self._add_spring(idx, idx + 2 * resolution, "bend")
    
    def _add_spring(self, p1_idx: int, p2_idx: int, spring_type: str):
        """Add spring between particles"""
        p1 = self.particles[p1_idx]
        p2 = self.particles[p2_idx]
        
        rest_length = math.sqrt(sum(
            (p2.position[i] - p1.position[i])**2 for i in range(3)
        ))
        
        # Different stiffness for different spring types
        stiffness_mult = {
            "structural": 1.0,
            "shear": 0.8,
            "bend": 0.5
        }
        
        stiffness = self.config.spring_stiffness * stiffness_mult.get(spring_type, 1.0)
        
        self.springs.append(Spring(
            p1_idx, p2_idx, rest_length, stiffness, self.config.spring_damping
        ))
    
    def step(self, external_motion: Dict[str, List[float]] = None):
        """Advance simulation by one timestep"""
        
        # Apply external motion to fixed particles
        if external_motion:
            for i, particle in enumerate(self.particles):
                if particle.fixed:
                    region_key = f"particle_{i}"
                    if region_key in external_motion:
                        particle.position = external_motion[region_key]
        
        # Apply spring forces
        for spring in self.springs:
            spring.apply_force(self.particles)
        
        # Integrate particles
        for particle in self.particles:
            particle.integrate(
                self.physics.timestep,
                self.physics.gravity,
                self.physics.damping
            )
        
        # Volume preservation (simple constraint)
        self._enforce_volume_preservation()
        
        self.time += self.physics.timestep
    
    def _enforce_volume_preservation(self):
        """Simple volume preservation constraint"""
        if not self.particles or self.physics.volume_preservation <= 0:
            return
        
        # Calculate center of mass
        com = [0.0, 0.0, 0.0]
        free_count = 0
        
        for p in self.particles:
            if not p.fixed:
                for i in range(3):
                    com[i] += p.position[i]
                free_count += 1
        
        if free_count == 0:
            return
        
        for i in range(3):
            com[i] /= free_count
        
        # Push particles outward to preserve volume
        for p in self.particles:
            if p.fixed:
                continue
            
            delta = [p.position[i] - com[i] for i in range(3)]
            dist = math.sqrt(sum(d * d for d in delta))
            
            if dist > 0.0001:
                # Apply volume preservation force
                scale = 1.0 + (1.0 - self.physics.volume_preservation) * 0.1
                for i in range(3):
                    p.position[i] = com[i] + delta[i] * scale
    
    def get_deformation_data(self) -> Dict:
        """Get current deformation state"""
        return {
            "time": self.time,
            "particles": [
                {
                    "position": p.position.copy(),
                    "velocity": p.velocity.copy(),
                    "fixed": p.fixed
                }
                for p in self.particles
            ],
            "spring_count": len(self.springs)
        }

# =============================================================================
# PHYSICS MOTION ADAPTER
# =============================================================================

class PhysicsMotionAdapter:
    """
    Adapter for integrating physics-based motion with PixelSynth pipeline.
    
    Provides:
    - Soft body simulation integration
    - Character physics modules
    - Motion-driven deformation
    - Bone offset generation
    """
    
    def __init__(self, modules_dir: str = None):
        if modules_dir:
            self.modules_dir = Path(modules_dir)
        else:
            self.modules_dir = Path(__file__).parent.parent.parent
        
        self.simulators: Dict[str, SoftBodySimulator] = {}
        self.character_modules: Dict[str, Any] = {}
        
        self._load_character_modules()
    
    def _load_character_modules(self):
        """Load character-specific physics modules"""
        
        module_files = [
            "ms_kitty_physics_module.py",
            "luna_okko_physics_module.py",
            "keilani_kei_physics_module.py",
            "juliana_vega_physics_module.py",
            "daniela_andrea_physics_module.py"
        ]
        
        for filename in module_files:
            filepath = self.modules_dir / filename
            if filepath.exists():
                try:
                    import importlib.util
                    module_name = filename.replace(".py", "")
                    spec = importlib.util.spec_from_file_location(module_name, filepath)
                    module = importlib.util.module_from_spec(spec)
                    spec.loader.exec_module(module)
                    self.character_modules[module_name] = module
                except Exception as e:
                    print(f"[PhysicsAdapter] Error loading {filename}: {e}")
    
    def create_soft_body_region(
        self,
        region_id: str,
        base_position: List[float],
        size: float = 0.1,
        config: SoftBodyConfig = None,
        physics: PhysicsParams = None
    ):
        """Create a new soft body simulation region"""
        
        if config is None:
            config = SoftBodyConfig()
        if physics is None:
            physics = PhysicsParams()
        
        simulator = SoftBodySimulator(config, physics)
        simulator.create_region(base_position, size)
        
        self.simulators[region_id] = simulator
        
        return region_id
    
    def simulate_motion_sequence(
        self,
        base_poses: List[Dict],
        soft_body_regions: List[str] = None,
        substeps: int = 4
    ) -> List[Dict]:
        """
        Apply physics simulation to a motion sequence.
        
        Args:
            base_poses: Base pose sequence from motion library
            soft_body_regions: Regions to simulate (or all if None)
            substeps: Physics substeps per frame
            
        Returns:
            Enhanced pose sequence with physics offsets
        """
        
        if not self.simulators:
            return base_poses
        
        regions = soft_body_regions or list(self.simulators.keys())
        
        enhanced_poses = []
        
        for pose in base_poses:
            # Run physics simulation for this frame
            for _ in range(substeps):
                # Get motion from pose for driving simulation
                motion_data = self._extract_motion_data(pose)
                
                for region_id in regions:
                    if region_id in self.simulators:
                        self.simulators[region_id].step(motion_data)
            
            # Generate physics offsets
            physics_offsets = {}
            for region_id in regions:
                if region_id in self.simulators:
                    deform = self.simulators[region_id].get_deformation_data()
                    physics_offsets[region_id] = deform
            
            # Create enhanced pose
            enhanced_pose = pose.copy()
            enhanced_pose["physics_offsets"] = physics_offsets
            enhanced_pose["metadata"] = {
                **pose.get("metadata", {}),
                "physics_enabled": True,
                "physics_regions": regions
            }
            
            enhanced_poses.append(enhanced_pose)
        
        return enhanced_poses
    
    def _extract_motion_data(self, pose: Dict) -> Dict[str, List[float]]:
        """Extract motion data from pose for physics simulation"""
        
        motion = {}
        bone_transforms = pose.get("bone_transforms", {})
        
        # Map relevant bones to physics regions
        for bone_name, transform in bone_transforms.items():
            location = transform.get("location", [0, 0, 0])
            motion[f"bone_{bone_name}"] = location
        
        return motion
    
    def generate_jiggle_motion(
        self,
        base_motion: Dict,
        region: str = "chest",
        amplitude: float = 0.02,
        frequency: float = 2.0,
        damping: float = 0.9
    ) -> Dict:
        """
        Generate secondary jiggle motion for a region.
        
        Args:
            base_motion: Base motion to apply jiggle to
            region: Body region (chest, hip, etc.)
            amplitude: Maximum displacement
            frequency: Oscillation frequency
            damping: Decay factor
            
        Returns:
            Motion with added jiggle offsets
        """
        
        frames = base_motion.get("frames", [])
        enhanced_frames = []
        
        velocity = [0.0, 0.0, 0.0]
        offset = [0.0, 0.0, 0.0]
        
        for i, frame in enumerate(frames):
            # Calculate jiggle based on acceleration
            if i > 0:
                prev_frame = frames[i - 1]
                acceleration = self._calculate_acceleration(prev_frame, frame)
                
                # Spring-damper response
                for j in range(3):
                    spring_force = -frequency * frequency * offset[j]
                    damping_force = -2 * damping * frequency * velocity[j]
                    external_force = -acceleration[j] * amplitude
                    
                    total_force = spring_force + damping_force + external_force
                    velocity[j] += total_force * (1.0 / 60.0)
                    offset[j] += velocity[j] * (1.0 / 60.0)
            
            # Apply offset to frame
            enhanced_frame = frame.copy()
            enhanced_frame[f"{region}_jiggle"] = {
                "offset": offset.copy(),
                "velocity": velocity.copy()
            }
            
            enhanced_frames.append(enhanced_frame)
        
        return {
            **base_motion,
            "frames": enhanced_frames,
            "jiggle_config": {
                "region": region,
                "amplitude": amplitude,
                "frequency": frequency,
                "damping": damping
            }
        }
    
    def _calculate_acceleration(self, prev_frame: Dict, curr_frame: Dict) -> List[float]:
        """Calculate acceleration between frames"""
        
        prev_pos = prev_frame.get("pelvis", {})
        curr_pos = curr_frame.get("pelvis", {})
        
        if isinstance(prev_pos, dict) and isinstance(curr_pos, dict):
            return [
                (curr_pos.get("dx", 0) - prev_pos.get("dx", 0)) * 60.0,
                (curr_pos.get("dy", 0) - prev_pos.get("dy", 0)) * 60.0,
                (curr_pos.get("dz", 0) - prev_pos.get("dz", 0)) * 60.0
            ]
        
        return [0.0, 0.0, 0.0]
    
    def apply_physique_constraints(
        self,
        poses: List[Dict],
        physique_profile: Dict
    ) -> List[Dict]:
        """
        Apply physique-based constraints to poses.
        
        Adjusts motion based on body proportions from physique profile.
        """
        
        height_scale = physique_profile.get("height", 1.8) / 1.8
        hip_scale = physique_profile.get("hip_scale", 1.0)
        chest_scale = physique_profile.get("chest_scale", 1.0)
        
        modified_poses = []
        
        for pose in poses:
            modified = pose.copy()
            bone_transforms = modified.get("bone_transforms", {}).copy()
            
            # Scale movements based on physique
            for bone_name, transform in bone_transforms.items():
                location = transform.get("location", [0, 0, 0]).copy()
                
                # Height affects vertical movements
                location[2] *= height_scale
                
                # Hip scale affects lower body
                if "Thigh" in bone_name or "Calf" in bone_name or "Pelvis" in bone_name:
                    location[0] *= hip_scale
                    location[1] *= hip_scale
                
                bone_transforms[bone_name] = {
                    **transform,
                    "location": location
                }
            
            modified["bone_transforms"] = bone_transforms
            modified["metadata"] = {
                **modified.get("metadata", {}),
                "physique_applied": True,
                "physique_profile": physique_profile
            }
            
            modified_poses.append(modified)
        
        return modified_poses
    
    def get_available_character_profiles(self) -> List[str]:
        """Get list of available character physics profiles"""
        return list(self.character_modules.keys())
