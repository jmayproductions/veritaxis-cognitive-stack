# Combat Styles Adapter
# blender_agent/motion_adapters/combat_adapter.py
#
# Integrate combat_styles.json, fighting_styles.json, wrestling_styles.json
# with PixelSynth pipeline for action/fighting game sprite generation.

import json
from pathlib import Path
from typing import Dict, List, Optional, Any
from dataclasses import dataclass
import math

# =============================================================================
# COMBAT MOVE SCHEMA
# =============================================================================

@dataclass
class CombatMove:
    """Single combat move definition"""
    name: str
    style: str
    move_type: str  # attack, defense, movement, special
    phases: List[Dict]  # List of phase data
    frame_count: int
    damage: float = 0.0
    range: float = 1.0

@dataclass
class CombatPhase:
    """Single phase within a combat move"""
    name: str
    duration_frames: int
    bone_transforms: Dict
    hitbox_active: bool = False
    invincible: bool = False

# =============================================================================
# COMBAT STYLES ADAPTER
# =============================================================================

class CombatStylesAdapter:
    """
    Adapter for integrating combat/fighting/wrestling style libraries.
    
    Loads from:
    - combat_styles.json
    - fighting_styles.json
    - wrestling_styles.json
    
    Provides:
    - Move extraction
    - Phase decomposition
    - PoseLibrary conversion
    - Hitbox/timing data
    """
    
    def __init__(self, modules_dir: str = None):
        if modules_dir:
            self.modules_dir = Path(modules_dir)
        else:
            self.modules_dir = Path(__file__).parent.parent.parent
        
        # Load style files
        self.combat_styles = self._load_json("combat_styles.json")
        self.fighting_styles = self._load_json("fighting_styles.json")
        self.wrestling_styles = self._load_json("wrestling_styles.json")
        
        # Build unified move registry
        self.move_registry = self._build_move_registry()
    
    def _load_json(self, filename: str) -> Dict:
        """Load JSON file from modules directory"""
        filepath = self.modules_dir / filename
        if filepath.exists():
            try:
                with open(filepath, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                print(f"[CombatAdapter] Error loading {filename}: {e}")
        return {}
    
    def _build_move_registry(self) -> Dict[str, CombatMove]:
        """Build unified registry of all combat moves"""
        registry = {}
        
        # Process combat styles
        for style_name, style_data in self.combat_styles.items():
            if isinstance(style_data, dict):
                moves = style_data.get("moves", [])
                for move in moves:
                    move_id = f"combat_{style_name}_{move.get('name', 'unknown')}"
                    registry[move_id] = self._parse_move(move, style_name, "combat")
        
        # Process fighting styles
        for style_name, style_data in self.fighting_styles.items():
            if isinstance(style_data, dict):
                moves = style_data.get("moves", [])
                for move in moves:
                    move_id = f"fighting_{style_name}_{move.get('name', 'unknown')}"
                    registry[move_id] = self._parse_move(move, style_name, "fighting")
        
        # Process wrestling styles
        for style_name, style_data in self.wrestling_styles.items():
            if isinstance(style_data, dict):
                moves = style_data.get("moves", [])
                for move in moves:
                    move_id = f"wrestling_{style_name}_{move.get('name', 'unknown')}"
                    registry[move_id] = self._parse_move(move, style_name, "wrestling")
        
        return registry
    
    def _parse_move(self, move_data: Dict, style_name: str, category: str) -> CombatMove:
        """Parse move data into CombatMove object"""
        
        name = move_data.get("name", "unknown")
        move_type = move_data.get("type", "attack")
        phases = move_data.get("phases", [])
        
        # Calculate total frame count
        frame_count = sum(p.get("duration", 4) for p in phases) if phases else 12
        
        return CombatMove(
            name=name,
            style=style_name,
            move_type=move_type,
            phases=phases,
            frame_count=frame_count,
            damage=move_data.get("damage", 0.0),
            range=move_data.get("range", 1.0)
        )
    
    def get_available_styles(self) -> Dict[str, List[str]]:
        """Get available styles by category"""
        return {
            "combat": list(self.combat_styles.keys()),
            "fighting": list(self.fighting_styles.keys()),
            "wrestling": list(self.wrestling_styles.keys())
        }
    
    def get_moves_for_style(self, style: str, category: str = None) -> List[str]:
        """Get move names for a style"""
        prefix = f"{category}_{style}_" if category else ""
        return [
            move_id.replace(prefix, "") 
            for move_id in self.move_registry.keys()
            if prefix in move_id or (not category and style in move_id)
        ]
    
    def get_move(self, move_id: str) -> Optional[CombatMove]:
        """Get move by ID"""
        return self.move_registry.get(move_id)
    
    def convert_to_pose_sequence(
        self,
        move_id: str,
        interpolate: bool = True
    ) -> List[Dict]:
        """
        Convert combat move to pose sequence for PixelSynth.
        
        Args:
            move_id: Move identifier
            interpolate: Whether to interpolate between phases
            
        Returns:
            List of pose dictionaries
        """
        move = self.move_registry.get(move_id)
        if not move:
            return []
        
        poses = []
        frame_index = 0
        
        for phase_idx, phase in enumerate(move.phases):
            phase_name = phase.get("name", f"phase_{phase_idx}")
            duration = phase.get("duration", 4)
            
            # Generate poses for this phase
            for i in range(duration):
                t = i / duration  # Normalized time within phase
                
                pose = {
                    "pose_id": f"{move_id}_frame_{frame_index:03d}",
                    "semantic_type": "PHASED",
                    "phase_index": phase_idx,
                    "phase_count": len(move.phases),
                    "phase_name": phase_name,
                    "phase_progress": t,
                    "bone_transforms": self._generate_phase_bones(phase, t, interpolate),
                    "metadata": {
                        "move_id": move_id,
                        "move_name": move.name,
                        "style": move.style,
                        "move_type": move.move_type,
                        "frame_index": frame_index,
                        "hitbox_active": phase.get("hitbox_active", False),
                        "invincible": phase.get("invincible", False),
                        "damage": move.damage if phase.get("hitbox_active") else 0
                    }
                }
                
                poses.append(pose)
                frame_index += 1
        
        return poses
    
    def _generate_phase_bones(
        self,
        phase: Dict,
        t: float,
        interpolate: bool
    ) -> Dict:
        """Generate bone transforms for a phase at time t"""
        
        bone_transforms = {}
        
        # Get target positions from phase
        positions = phase.get("positions", {})
        rotations = phase.get("rotations", {})
        
        # Map phase properties to bones
        bone_mapping = {
            "stance": "Pelvis",
            "torso_lean": "Spine_01",
            "torso_twist": "Spine_02",
            "head_angle": "Head",
            "lead_arm": "UpperArm_L",
            "rear_arm": "UpperArm_R",
            "lead_leg": "Thigh_L",
            "rear_leg": "Thigh_R",
            "lead_hand": "Hand_L",
            "rear_hand": "Hand_R",
            "lead_foot": "Foot_L",
            "rear_foot": "Foot_R"
        }
        
        for prop_name, bone_name in bone_mapping.items():
            if prop_name in positions:
                pos = positions[prop_name]
                if isinstance(pos, dict):
                    location = [
                        pos.get("x", 0) * (1 - t) + pos.get("x_end", pos.get("x", 0)) * t if interpolate else pos.get("x", 0),
                        pos.get("y", 0) * (1 - t) + pos.get("y_end", pos.get("y", 0)) * t if interpolate else pos.get("y", 0),
                        pos.get("z", 0) * (1 - t) + pos.get("z_end", pos.get("z", 0)) * t if interpolate else pos.get("z", 0)
                    ]
                elif isinstance(pos, (list, tuple)) and len(pos) >= 3:
                    location = list(pos[:3])
                else:
                    location = [0, 0, 0]
                
                bone_transforms[bone_name] = {
                    "location": location,
                    "rotation_quaternion": [1, 0, 0, 0],
                    "scale": [1, 1, 1]
                }
            
            if prop_name in rotations:
                rot = rotations[prop_name]
                if isinstance(rot, dict):
                    rotation = [
                        rot.get("rx", 0) * (1 - t) + rot.get("rx_end", rot.get("rx", 0)) * t if interpolate else rot.get("rx", 0),
                        rot.get("ry", 0) * (1 - t) + rot.get("ry_end", rot.get("ry", 0)) * t if interpolate else rot.get("ry", 0),
                        rot.get("rz", 0) * (1 - t) + rot.get("rz_end", rot.get("rz", 0)) * t if interpolate else rot.get("rz", 0)
                    ]
                elif isinstance(rot, (int, float)):
                    rotation = [0, 0, rot]
                else:
                    rotation = [0, 0, 0]
                
                if bone_name not in bone_transforms:
                    bone_transforms[bone_name] = {
                        "location": [0, 0, 0],
                        "scale": [1, 1, 1]
                    }
                bone_transforms[bone_name]["rotation_euler"] = rotation
        
        # Generate fallback poses if no data
        if not bone_transforms:
            bone_transforms = self._generate_fallback_combat_pose(phase, t)
        
        return bone_transforms
    
    def _generate_fallback_combat_pose(self, phase: Dict, t: float) -> Dict:
        """Generate fallback combat pose based on phase type"""
        
        phase_name = phase.get("name", "").lower()
        
        # Default fighting stance
        bone_transforms = {
            "Pelvis": {
                "location": [0, 0, 0],
                "rotation_euler": [0, 0, 0],
                "scale": [1, 1, 1]
            },
            "Spine_01": {
                "location": [0, 0, 0],
                "rotation_euler": [0.1, 0, 0],
                "scale": [1, 1, 1]
            }
        }
        
        # Modify based on phase type
        if "wind" in phase_name or "startup" in phase_name:
            # Windup phase - pull back
            bone_transforms["UpperArm_R"] = {
                "location": [0, 0, 0],
                "rotation_euler": [0, 0, -1.0 - t * 0.5],
                "scale": [1, 1, 1]
            }
        elif "active" in phase_name or "strike" in phase_name:
            # Active/strike phase - extend
            bone_transforms["UpperArm_R"] = {
                "location": [0, 0, 0],
                "rotation_euler": [0, 0, 0.5 + t * 0.5],
                "scale": [1, 1, 1]
            }
        elif "recovery" in phase_name:
            # Recovery - return to neutral
            bone_transforms["UpperArm_R"] = {
                "location": [0, 0, 0],
                "rotation_euler": [0, 0, 0.5 * (1 - t)],
                "scale": [1, 1, 1]
            }
        
        return bone_transforms
    
    def generate_combo_sequence(
        self,
        move_ids: List[str],
        transition_frames: int = 4
    ) -> List[Dict]:
        """
        Generate pose sequence for a combo of moves.
        
        Args:
            move_ids: List of move IDs to chain
            transition_frames: Frames between moves
            
        Returns:
            Combined pose sequence
        """
        all_poses = []
        
        for i, move_id in enumerate(move_ids):
            move_poses = self.convert_to_pose_sequence(move_id)
            
            # Add transition frames if not first move
            if i > 0 and transition_frames > 0 and all_poses:
                last_pose = all_poses[-1]
                first_pose = move_poses[0] if move_poses else None
                
                if first_pose:
                    transitions = self._generate_transitions(
                        last_pose, first_pose, transition_frames
                    )
                    all_poses.extend(transitions)
            
            all_poses.extend(move_poses)
        
        # Re-index all poses
        for i, pose in enumerate(all_poses):
            pose["pose_id"] = f"combo_frame_{i:03d}"
            pose["metadata"]["combo_frame_index"] = i
        
        return all_poses
    
    def _generate_transitions(
        self,
        start_pose: Dict,
        end_pose: Dict,
        frame_count: int
    ) -> List[Dict]:
        """Generate transition poses between two poses"""
        
        transitions = []
        
        for i in range(frame_count):
            t = (i + 1) / (frame_count + 1)  # Exclude endpoints
            
            # Interpolate bone transforms
            interp_bones = {}
            
            start_bones = start_pose.get("bone_transforms", {})
            end_bones = end_pose.get("bone_transforms", {})
            
            all_bones = set(start_bones.keys()) | set(end_bones.keys())
            
            for bone in all_bones:
                start_xform = start_bones.get(bone, {})
                end_xform = end_bones.get(bone, {})
                
                interp_bones[bone] = {
                    "location": self._lerp_list(
                        start_xform.get("location", [0, 0, 0]),
                        end_xform.get("location", [0, 0, 0]),
                        t
                    ),
                    "rotation_euler": self._lerp_list(
                        start_xform.get("rotation_euler", [0, 0, 0]),
                        end_xform.get("rotation_euler", [0, 0, 0]),
                        t
                    ),
                    "scale": [1, 1, 1]
                }
            
            transitions.append({
                "pose_id": f"transition_{i:03d}",
                "semantic_type": "TRANSITION",
                "bone_transforms": interp_bones,
                "metadata": {
                    "transition_progress": t,
                    "from_pose": start_pose.get("pose_id"),
                    "to_pose": end_pose.get("pose_id")
                }
            })
        
        return transitions
    
    def _lerp_list(self, a: List[float], b: List[float], t: float) -> List[float]:
        """Linear interpolation between two lists"""
        return [a[i] * (1 - t) + b[i] * t for i in range(min(len(a), len(b)))]
    
    def get_move_metadata(self, move_id: str) -> Dict:
        """Get metadata for a move"""
        move = self.move_registry.get(move_id)
        if not move:
            return {}
        
        return {
            "name": move.name,
            "style": move.style,
            "move_type": move.move_type,
            "frame_count": move.frame_count,
            "phase_count": len(move.phases),
            "damage": move.damage,
            "range": move.range
        }
