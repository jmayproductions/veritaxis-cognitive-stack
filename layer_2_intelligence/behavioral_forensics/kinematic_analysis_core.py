"""
Core Kinematic Analysis Framework

Advanced biomechanical modeling and movement analysis based on 
"Human Pose Analysis: Deep Learning Meets Human Kinematics" research.

Provides foundational kinematic validation, constraint modeling, and 
temporal dynamics analysis for enhanced behavioral assessment.

Author: Veritaxis Kinematic Intelligence
Version: 1.0
Domain: Biomechanical Analysis / Movement Validation
"""

import numpy as np
import cv2
from typing import Dict, List, Tuple, Optional, Any, Union
from dataclasses import dataclass, field
from enum import Enum
import math
from datetime import datetime, timedelta
import json

class KinematicConstraintType(Enum):
    """Types of biomechanical constraints"""
    JOINT_ANGLE = "joint_angle"
    BONE_LENGTH = "bone_length"
    VELOCITY_LIMIT = "velocity_limit"
    ACCELERATION_LIMIT = "acceleration_limit"
    ANATOMICAL_RANGE = "anatomical_range"
    TEMPORAL_COHERENCE = "temporal_coherence"

class MovementPhase(Enum):
    """Phases of human movement"""
    PREPARATION = "preparation"
    EXECUTION = "execution"
    FOLLOW_THROUGH = "follow_through"
    RECOVERY = "recovery"

@dataclass
class JointConstraints:
    """Biomechanical constraints for human joints"""
    name: str
    min_angle: float  # degrees
    max_angle: float  # degrees
    max_velocity: float  # degrees/second
    max_acceleration: float  # degrees/second²
    comfort_range: Tuple[float, float]  # comfortable movement range
    
@dataclass
class KinematicViolation:
    """Detected violation of biomechanical constraints"""
    constraint_type: KinematicConstraintType
    joint_name: str
    severity: float  # 0-1
    timestamp: float
    measured_value: float
    expected_range: Tuple[float, float]
    description: str
    confidence: float

@dataclass
class MovementSignature:
    """Characteristic movement pattern signature"""
    pattern_id: str
    joint_sequence: List[str]
    timing_profile: List[float]
    velocity_profile: List[float]
    acceleration_profile: List[float]
    characteristic_angles: Dict[str, float]
    complexity_score: float
    naturalness_score: float

class BiomechanicalValidator:
    """Validates movement against human biomechanical constraints"""
    
    def __init__(self):
        self.joint_constraints = self._initialize_joint_constraints()
        self.bone_length_ratios = self._initialize_bone_ratios()
        self.movement_patterns = {}
        
    def _initialize_joint_constraints(self) -> Dict[str, JointConstraints]:
        """Initialize anatomically accurate joint constraints"""
        return {
            # Shoulder joints
            "left_shoulder": JointConstraints(
                name="left_shoulder",
                min_angle=-180, max_angle=180,
                max_velocity=500, max_acceleration=2000,
                comfort_range=(-120, 120)
            ),
            "right_shoulder": JointConstraints(
                name="right_shoulder", 
                min_angle=-180, max_angle=180,
                max_velocity=500, max_acceleration=2000,
                comfort_range=(-120, 120)
            ),
            
            # Elbow joints
            "left_elbow": JointConstraints(
                name="left_elbow",
                min_angle=0, max_angle=150,
                max_velocity=400, max_acceleration=1500,
                comfort_range=(10, 140)
            ),
            "right_elbow": JointConstraints(
                name="right_elbow",
                min_angle=0, max_angle=150, 
                max_velocity=400, max_acceleration=1500,
                comfort_range=(10, 140)
            ),
            
            # Hip joints
            "left_hip": JointConstraints(
                name="left_hip",
                min_angle=-30, max_angle=120,
                max_velocity=300, max_acceleration=1000,
                comfort_range=(0, 90)
            ),
            "right_hip": JointConstraints(
                name="right_hip",
                min_angle=-30, max_angle=120,
                max_velocity=300, max_acceleration=1000, 
                comfort_range=(0, 90)
            ),
            
            # Knee joints
            "left_knee": JointConstraints(
                name="left_knee",
                min_angle=0, max_angle=140,
                max_velocity=350, max_acceleration=1200,
                comfort_range=(5, 130)
            ),
            "right_knee": JointConstraints(
                name="right_knee",
                min_angle=0, max_angle=140,
                max_velocity=350, max_acceleration=1200,
                comfort_range=(5, 130)
            ),
            
            # Neck/Head
            "neck": JointConstraints(
                name="neck",
                min_angle=-45, max_angle=45,
                max_velocity=180, max_acceleration=600,
                comfort_range=(-30, 30)
            ),
            
            # Wrist joints
            "left_wrist": JointConstraints(
                name="left_wrist",
                min_angle=-90, max_angle=90,
                max_velocity=300, max_acceleration=1000,
                comfort_range=(-60, 60)
            ),
            "right_wrist": JointConstraints(
                name="right_wrist",
                min_angle=-90, max_angle=90,
                max_velocity=300, max_acceleration=1000,
                comfort_range=(-60, 60)
            )
        }
    
    def _initialize_bone_ratios(self) -> Dict[str, Dict[str, float]]:
        """Initialize anatomically correct bone length ratios"""
        return {
            "arm_ratios": {
                "upper_arm_to_forearm": 1.2,  # humerus to radius ratio
                "shoulder_width_to_arm": 0.8,
                "arm_span_to_height": 1.0
            },
            "leg_ratios": {
                "thigh_to_shin": 1.1,  # femur to tibia ratio
                "leg_length_to_height": 0.5,
                "hip_width_to_shoulder": 0.9
            },
            "torso_ratios": {
                "head_to_body": 0.125,  # head is ~1/8 of body height
                "shoulder_to_hip": 1.2,
                "torso_to_total_height": 0.6
            }
        }
    
    def validate_pose_sequence(self, pose_sequence: List[Dict], 
                             frame_rate: float = 30.0) -> List[KinematicViolation]:
        """Validate a sequence of poses for biomechanical violations"""
        violations = []
        
        if len(pose_sequence) < 2:
            return violations
            
        # Calculate temporal metrics
        dt = 1.0 / frame_rate
        
        for i in range(1, len(pose_sequence)):
            current_pose = pose_sequence[i]
            previous_pose = pose_sequence[i-1]
            timestamp = i * dt
            
            # Validate joint angles
            angle_violations = self._validate_joint_angles(current_pose, timestamp)
            violations.extend(angle_violations)
            
            # Validate velocities
            velocity_violations = self._validate_velocities(
                previous_pose, current_pose, dt, timestamp
            )
            violations.extend(velocity_violations)
            
            # Validate bone length consistency
            if i % 5 == 0:  # Check every 5 frames for efficiency
                bone_violations = self._validate_bone_lengths(current_pose, timestamp)
                violations.extend(bone_violations)
        
        # Validate acceleration (requires 3+ frames)
        if len(pose_sequence) >= 3:
            for i in range(2, len(pose_sequence)):
                acceleration_violations = self._validate_accelerations(
                    pose_sequence[i-2:i+1], dt, i * dt
                )
                violations.extend(acceleration_violations)
        
        return violations
    
    def _validate_joint_angles(self, pose: Dict, timestamp: float) -> List[KinematicViolation]:
        """Validate joint angles against anatomical constraints"""
        violations = []
        
        # Calculate joint angles from pose keypoints
        joint_angles = self._calculate_joint_angles(pose)
        
        for joint_name, angle in joint_angles.items():
            if joint_name in self.joint_constraints:
                constraint = self.joint_constraints[joint_name]
                
                # Check hard anatomical limits
                if angle < constraint.min_angle or angle > constraint.max_angle:
                    severity = min(1.0, abs(angle - np.clip(angle, constraint.min_angle, constraint.max_angle)) / 30.0)
                    violations.append(KinematicViolation(
                        constraint_type=KinematicConstraintType.JOINT_ANGLE,
                        joint_name=joint_name,
                        severity=severity,
                        timestamp=timestamp,
                        measured_value=angle,
                        expected_range=(constraint.min_angle, constraint.max_angle),
                        description=f"Joint angle {angle:.1f}° exceeds anatomical limits for {joint_name}",
                        confidence=0.95
                    ))
                
                # Check comfort range (lower severity)
                elif angle < constraint.comfort_range[0] or angle > constraint.comfort_range[1]:
                    severity = 0.3  # Lower severity for comfort violations
                    violations.append(KinematicViolation(
                        constraint_type=KinematicConstraintType.ANATOMICAL_RANGE,
                        joint_name=joint_name,
                        severity=severity,
                        timestamp=timestamp,
                        measured_value=angle,
                        expected_range=constraint.comfort_range,
                        description=f"Joint angle {angle:.1f}° outside comfort range for {joint_name}",
                        confidence=0.7
                    ))
        
        return violations
    
    def _calculate_joint_angles(self, pose: Dict) -> Dict[str, float]:
        """Calculate joint angles from pose keypoints"""
        angles = {}
        
        # Extract keypoints (assuming MediaPipe format)
        keypoints = pose.get('keypoints', {})
        
        # Shoulder angles (simplified 2D calculation)
        if all(k in keypoints for k in ['left_shoulder', 'left_elbow', 'left_wrist']):
            angles['left_shoulder'] = self._calculate_angle_3points(
                keypoints['left_shoulder'], keypoints['left_elbow'], keypoints['left_wrist']
            )
        
        if all(k in keypoints for k in ['right_shoulder', 'right_elbow', 'right_wrist']):
            angles['right_shoulder'] = self._calculate_angle_3points(
                keypoints['right_shoulder'], keypoints['right_elbow'], keypoints['right_wrist']
            )
        
        # Elbow angles
        if all(k in keypoints for k in ['left_shoulder', 'left_elbow', 'left_wrist']):
            angles['left_elbow'] = self._calculate_angle_3points(
                keypoints['left_shoulder'], keypoints['left_elbow'], keypoints['left_wrist']
            )
        
        if all(k in keypoints for k in ['right_shoulder', 'right_elbow', 'right_wrist']):
            angles['right_elbow'] = self._calculate_angle_3points(
                keypoints['right_shoulder'], keypoints['right_elbow'], keypoints['right_wrist']
            )
        
        # Hip angles
        if all(k in keypoints for k in ['left_hip', 'left_knee', 'left_ankle']):
            angles['left_hip'] = self._calculate_angle_3points(
                keypoints['left_hip'], keypoints['left_knee'], keypoints['left_ankle']
            )
        
        if all(k in keypoints for k in ['right_hip', 'right_knee', 'right_ankle']):
            angles['right_hip'] = self._calculate_angle_3points(
                keypoints['right_hip'], keypoints['right_knee'], keypoints['right_ankle']
            )
        
        # Knee angles
        if all(k in keypoints for k in ['left_hip', 'left_knee', 'left_ankle']):
            angles['left_knee'] = self._calculate_angle_3points(
                keypoints['left_hip'], keypoints['left_knee'], keypoints['left_ankle']
            )
        
        if all(k in keypoints for k in ['right_hip', 'right_knee', 'right_ankle']):
            angles['right_knee'] = self._calculate_angle_3points(
                keypoints['right_hip'], keypoints['right_knee'], keypoints['right_ankle']
            )
        
        return angles
    
    def _calculate_angle_3points(self, p1: Tuple[float, float], 
                               p2: Tuple[float, float], 
                               p3: Tuple[float, float]) -> float:
        """Calculate angle at p2 formed by p1-p2-p3"""
        # Vector from p2 to p1
        v1 = np.array([p1[0] - p2[0], p1[1] - p2[1]])
        # Vector from p2 to p3
        v2 = np.array([p3[0] - p2[0], p3[1] - p2[1]])
        
        # Calculate angle using dot product
        cos_angle = np.dot(v1, v2) / (np.linalg.norm(v1) * np.linalg.norm(v2))
        cos_angle = np.clip(cos_angle, -1.0, 1.0)  # Handle numerical errors
        angle = math.degrees(math.acos(cos_angle))
        
        return angle
    
    def _validate_velocities(self, prev_pose: Dict, curr_pose: Dict, 
                           dt: float, timestamp: float) -> List[KinematicViolation]:
        """Validate joint angular velocities"""
        violations = []
        
        prev_angles = self._calculate_joint_angles(prev_pose)
        curr_angles = self._calculate_joint_angles(curr_pose)
        
        for joint_name in prev_angles:
            if joint_name in curr_angles and joint_name in self.joint_constraints:
                constraint = self.joint_constraints[joint_name]
                
                # Calculate angular velocity
                angle_diff = curr_angles[joint_name] - prev_angles[joint_name]
                velocity = abs(angle_diff) / dt
                
                if velocity > constraint.max_velocity:
                    severity = min(1.0, velocity / constraint.max_velocity - 1.0)
                    violations.append(KinematicViolation(
                        constraint_type=KinematicConstraintType.VELOCITY_LIMIT,
                        joint_name=joint_name,
                        severity=severity,
                        timestamp=timestamp,
                        measured_value=velocity,
                        expected_range=(0, constraint.max_velocity),
                        description=f"Angular velocity {velocity:.1f}°/s exceeds limit for {joint_name}",
                        confidence=0.85
                    ))
        
        return violations
    
    def _validate_accelerations(self, pose_triplet: List[Dict], 
                              dt: float, timestamp: float) -> List[KinematicViolation]:
        """Validate joint angular accelerations"""
        violations = []
        
        if len(pose_triplet) != 3:
            return violations
        
        # Calculate angles for all three poses
        angles = [self._calculate_joint_angles(pose) for pose in pose_triplet]
        
        for joint_name in angles[0]:
            if all(joint_name in angle_set for angle_set in angles):
                if joint_name in self.joint_constraints:
                    constraint = self.joint_constraints[joint_name]
                    
                    # Calculate acceleration using finite differences
                    v1 = (angles[1][joint_name] - angles[0][joint_name]) / dt
                    v2 = (angles[2][joint_name] - angles[1][joint_name]) / dt
                    acceleration = abs(v2 - v1) / dt
                    
                    if acceleration > constraint.max_acceleration:
                        severity = min(1.0, acceleration / constraint.max_acceleration - 1.0)
                        violations.append(KinematicViolation(
                            constraint_type=KinematicConstraintType.ACCELERATION_LIMIT,
                            joint_name=joint_name,
                            severity=severity,
                            timestamp=timestamp,
                            measured_value=acceleration,
                            expected_range=(0, constraint.max_acceleration),
                            description=f"Angular acceleration {acceleration:.1f}°/s² exceeds limit for {joint_name}",
                            confidence=0.8
                        ))
        
        return violations
    
    def _validate_bone_lengths(self, pose: Dict, timestamp: float) -> List[KinematicViolation]:
        """Validate bone length consistency"""
        violations = []
        
        keypoints = pose.get('keypoints', {})
        
        # Calculate bone lengths
        bone_lengths = self._calculate_bone_lengths(keypoints)
        
        # Check ratios against expected anatomical proportions
        for category, ratios in self.bone_length_ratios.items():
            ratio_violations = self._check_bone_ratios(
                bone_lengths, ratios, category, timestamp
            )
            violations.extend(ratio_violations)
        
        return violations
    
    def _calculate_bone_lengths(self, keypoints: Dict) -> Dict[str, float]:
        """Calculate lengths of major bones"""
        lengths = {}
        
        # Arm bones
        if all(k in keypoints for k in ['left_shoulder', 'left_elbow']):
            lengths['left_upper_arm'] = self._distance_2d(
                keypoints['left_shoulder'], keypoints['left_elbow']
            )
        
        if all(k in keypoints for k in ['left_elbow', 'left_wrist']):
            lengths['left_forearm'] = self._distance_2d(
                keypoints['left_elbow'], keypoints['left_wrist']
            )
        
        if all(k in keypoints for k in ['right_shoulder', 'right_elbow']):
            lengths['right_upper_arm'] = self._distance_2d(
                keypoints['right_shoulder'], keypoints['right_elbow']
            )
        
        if all(k in keypoints for k in ['right_elbow', 'right_wrist']):
            lengths['right_forearm'] = self._distance_2d(
                keypoints['right_elbow'], keypoints['right_wrist']
            )
        
        # Leg bones
        if all(k in keypoints for k in ['left_hip', 'left_knee']):
            lengths['left_thigh'] = self._distance_2d(
                keypoints['left_hip'], keypoints['left_knee']
            )
        
        if all(k in keypoints for k in ['left_knee', 'left_ankle']):
            lengths['left_shin'] = self._distance_2d(
                keypoints['left_knee'], keypoints['left_ankle']
            )
        
        if all(k in keypoints for k in ['right_hip', 'right_knee']):
            lengths['right_thigh'] = self._distance_2d(
                keypoints['right_hip'], keypoints['right_knee']
            )
        
        if all(k in keypoints for k in ['right_knee', 'right_ankle']):
            lengths['right_shin'] = self._distance_2d(
                keypoints['right_knee'], keypoints['right_ankle']
            )
        
        # Torso measurements
        if all(k in keypoints for k in ['left_shoulder', 'right_shoulder']):
            lengths['shoulder_width'] = self._distance_2d(
                keypoints['left_shoulder'], keypoints['right_shoulder']
            )
        
        if all(k in keypoints for k in ['left_hip', 'right_hip']):
            lengths['hip_width'] = self._distance_2d(
                keypoints['left_hip'], keypoints['right_hip']
            )
        
        return lengths
    
    def _distance_2d(self, p1: Tuple[float, float], p2: Tuple[float, float]) -> float:
        """Calculate 2D Euclidean distance"""
        return math.sqrt((p1[0] - p2[0])**2 + (p1[1] - p2[1])**2)
    
    def _check_bone_ratios(self, bone_lengths: Dict[str, float], 
                          expected_ratios: Dict[str, float],
                          category: str, timestamp: float) -> List[KinematicViolation]:
        """Check bone length ratios against anatomical norms"""
        violations = []
        
        # Implementation would check specific ratios based on category
        # This is a simplified version
        
        if category == "arm_ratios" and "upper_arm_to_forearm" in expected_ratios:
            # Check left arm ratio
            if 'left_upper_arm' in bone_lengths and 'left_forearm' in bone_lengths:
                if bone_lengths['left_forearm'] > 0:
                    ratio = bone_lengths['left_upper_arm'] / bone_lengths['left_forearm']
                    expected = expected_ratios["upper_arm_to_forearm"]
                    
                    if abs(ratio - expected) > 0.3:  # Allow 30% deviation
                        severity = min(1.0, abs(ratio - expected) / expected)
                        violations.append(KinematicViolation(
                            constraint_type=KinematicConstraintType.BONE_LENGTH,
                            joint_name="left_arm",
                            severity=severity,
                            timestamp=timestamp,
                            measured_value=ratio,
                            expected_range=(expected - 0.3, expected + 0.3),
                            description=f"Left arm bone ratio {ratio:.2f} deviates from anatomical norm {expected:.2f}",
                            confidence=0.75
                        ))
        
        return violations

class TemporalDynamicsAnalyzer:
    """Analyzes temporal patterns and dynamics in movement sequences"""
    
    def __init__(self):
        self.movement_models = {}
        self.baseline_patterns = {}
        
    def analyze_movement_sequence(self, pose_sequence: List[Dict], 
                                frame_rate: float = 30.0) -> Dict[str, Any]:
        """Analyze temporal dynamics of movement sequence"""
        
        if len(pose_sequence) < 3:
            return {"error": "Insufficient frames for temporal analysis"}
        
        # Extract movement phases
        phases = self._identify_movement_phases(pose_sequence, frame_rate)
        
        # Calculate temporal metrics
        temporal_metrics = self._calculate_temporal_metrics(pose_sequence, frame_rate)
        
        # Detect temporal anomalies
        anomalies = self._detect_temporal_anomalies(pose_sequence, frame_rate)
        
        # Generate movement signature
        signature = self._generate_movement_signature(pose_sequence, frame_rate)
        
        return {
            "movement_phases": phases,
            "temporal_metrics": temporal_metrics,
            "temporal_anomalies": anomalies,
            "movement_signature": signature,
            "sequence_length": len(pose_sequence),
            "duration": len(pose_sequence) / frame_rate
        }
    
    def _identify_movement_phases(self, pose_sequence: List[Dict], 
                                frame_rate: float) -> List[Dict[str, Any]]:
        """Identify phases of movement (preparation, execution, follow-through, recovery)"""
        phases = []
        
        # Calculate velocity profile for overall movement
        velocities = self._calculate_overall_velocity_profile(pose_sequence, frame_rate)
        
        # Simple phase detection based on velocity patterns
        dt = 1.0 / frame_rate
        velocity_threshold = np.percentile(velocities, 25)  # Low velocity threshold
        
        current_phase = MovementPhase.PREPARATION
        phase_start = 0
        
        for i, velocity in enumerate(velocities):
            timestamp = i * dt
            
            # Phase transition logic (simplified)
            if current_phase == MovementPhase.PREPARATION and velocity > velocity_threshold * 2:
                # End preparation, start execution
                phases.append({
                    "phase": current_phase.value,
                    "start_time": phase_start * dt,
                    "end_time": timestamp,
                    "duration": (i - phase_start) * dt,
                    "avg_velocity": np.mean(velocities[phase_start:i]) if i > phase_start else 0
                })
                current_phase = MovementPhase.EXECUTION
                phase_start = i
                
            elif current_phase == MovementPhase.EXECUTION and velocity < velocity_threshold:
                # End execution, start follow-through
                phases.append({
                    "phase": current_phase.value,
                    "start_time": phase_start * dt,
                    "end_time": timestamp,
                    "duration": (i - phase_start) * dt,
                    "avg_velocity": np.mean(velocities[phase_start:i]) if i > phase_start else 0
                })
                current_phase = MovementPhase.FOLLOW_THROUGH
                phase_start = i
        
        # Add final phase
        if phase_start < len(velocities):
            phases.append({
                "phase": current_phase.value,
                "start_time": phase_start * dt,
                "end_time": (len(velocities) - 1) * dt,
                "duration": (len(velocities) - phase_start) * dt,
                "avg_velocity": np.mean(velocities[phase_start:]) if len(velocities) > phase_start else 0
            })
        
        return phases
    
    def _calculate_overall_velocity_profile(self, pose_sequence: List[Dict], 
                                          frame_rate: float) -> List[float]:
        """Calculate overall movement velocity profile"""
        if len(pose_sequence) < 2:
            return [0.0]
        
        velocities = []
        dt = 1.0 / frame_rate
        
        for i in range(1, len(pose_sequence)):
            # Calculate displacement between consecutive poses
            displacement = self._calculate_pose_displacement(
                pose_sequence[i-1], pose_sequence[i]
            )
            velocity = displacement / dt
            velocities.append(velocity)
        
        return velocities
    
    def _calculate_pose_displacement(self, pose1: Dict, pose2: Dict) -> float:
        """Calculate overall displacement between two poses"""
        keypoints1 = pose1.get('keypoints', {})
        keypoints2 = pose2.get('keypoints', {})
        
        total_displacement = 0.0
        point_count = 0
        
        for joint_name in keypoints1:
            if joint_name in keypoints2:
                p1 = keypoints1[joint_name]
                p2 = keypoints2[joint_name]
                displacement = math.sqrt((p1[0] - p2[0])**2 + (p1[1] - p2[1])**2)
                total_displacement += displacement
                point_count += 1
        
        return total_displacement / point_count if point_count > 0 else 0.0
    
    def _calculate_temporal_metrics(self, pose_sequence: List[Dict], 
                                  frame_rate: float) -> Dict[str, float]:
        """Calculate various temporal movement metrics"""
        velocities = self._calculate_overall_velocity_profile(pose_sequence, frame_rate)
        
        if not velocities:
            return {}
        
        # Calculate accelerations
        accelerations = []
        dt = 1.0 / frame_rate
        for i in range(1, len(velocities)):
            accel = (velocities[i] - velocities[i-1]) / dt
            accelerations.append(accel)
        
        return {
            "avg_velocity": np.mean(velocities),
            "max_velocity": np.max(velocities),
            "velocity_variance": np.var(velocities),
            "avg_acceleration": np.mean(accelerations) if accelerations else 0.0,
            "max_acceleration": np.max(np.abs(accelerations)) if accelerations else 0.0,
            "movement_smoothness": 1.0 / (1.0 + np.var(accelerations)) if accelerations else 1.0,
            "movement_efficiency": np.mean(velocities) / np.max(velocities) if np.max(velocities) > 0 else 0.0
        }
    
    def _detect_temporal_anomalies(self, pose_sequence: List[Dict], 
                                 frame_rate: float) -> List[Dict[str, Any]]:
        """Detect temporal anomalies in movement"""
        anomalies = []
        
        velocities = self._calculate_overall_velocity_profile(pose_sequence, frame_rate)
        
        if len(velocities) < 3:
            return anomalies
        
        # Detect sudden velocity changes (jerky movements)
        dt = 1.0 / frame_rate
        velocity_threshold = np.std(velocities) * 2  # 2 standard deviations
        
        for i in range(1, len(velocities)):
            velocity_change = abs(velocities[i] - velocities[i-1])
            
            if velocity_change > velocity_threshold:
                anomalies.append({
                    "type": "sudden_velocity_change",
                    "timestamp": i * dt,
                    "severity": min(1.0, velocity_change / velocity_threshold),
                    "description": f"Sudden velocity change: {velocity_change:.2f}",
                    "confidence": 0.8
                })
        
        # Detect unnatural pauses
        pause_threshold = np.percentile(velocities, 10)  # Very low velocity
        min_pause_duration = 0.5  # seconds
        
        in_pause = False
        pause_start = 0
        
        for i, velocity in enumerate(velocities):
            timestamp = i * dt
            
            if velocity < pause_threshold and not in_pause:
                in_pause = True
                pause_start = i
            elif velocity >= pause_threshold and in_pause:
                in_pause = False
                pause_duration = (i - pause_start) * dt
                
                if pause_duration > min_pause_duration:
                    anomalies.append({
                        "type": "unnatural_pause",
                        "timestamp": pause_start * dt,
                        "duration": pause_duration,
                        "severity": min(1.0, pause_duration / 2.0),
                        "description": f"Unnatural pause: {pause_duration:.2f}s",
                        "confidence": 0.7
                    })
        
        return anomalies
    
    def _generate_movement_signature(self, pose_sequence: List[Dict], 
                                   frame_rate: float) -> MovementSignature:
        """Generate a characteristic signature for the movement"""
        
        # Extract key joint sequence
        joint_sequence = self._extract_dominant_joints(pose_sequence)
        
        # Calculate timing profile
        velocities = self._calculate_overall_velocity_profile(pose_sequence, frame_rate)
        timing_profile = self._normalize_profile(velocities)
        
        # Calculate acceleration profile
        dt = 1.0 / frame_rate
        accelerations = []
        for i in range(1, len(velocities)):
            accel = (velocities[i] - velocities[i-1]) / dt
            accelerations.append(accel)
        
        acceleration_profile = self._normalize_profile(accelerations)
        
        # Calculate characteristic angles
        characteristic_angles = self._extract_characteristic_angles(pose_sequence)
        
        # Calculate complexity and naturalness scores
        complexity_score = self._calculate_complexity_score(pose_sequence)
        naturalness_score = self._calculate_naturalness_score(pose_sequence, frame_rate)
        
        return MovementSignature(
            pattern_id=f"movement_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            joint_sequence=joint_sequence,
            timing_profile=timing_profile,
            velocity_profile=self._normalize_profile(velocities),
            acceleration_profile=acceleration_profile,
            characteristic_angles=characteristic_angles,
            complexity_score=complexity_score,
            naturalness_score=naturalness_score
        )
    
    def _extract_dominant_joints(self, pose_sequence: List[Dict]) -> List[str]:
        """Extract joints that contribute most to the movement"""
        joint_movements = {}
        
        for i in range(1, len(pose_sequence)):
            curr_pose = pose_sequence[i]
            prev_pose = pose_sequence[i-1]
            
            curr_keypoints = curr_pose.get('keypoints', {})
            prev_keypoints = prev_pose.get('keypoints', {})
            
            for joint_name in curr_keypoints:
                if joint_name in prev_keypoints:
                    displacement = self._distance_2d(
                        prev_keypoints[joint_name], curr_keypoints[joint_name]
                    )
                    
                    if joint_name not in joint_movements:
                        joint_movements[joint_name] = 0.0
                    joint_movements[joint_name] += displacement
        
        # Sort joints by total movement
        sorted_joints = sorted(joint_movements.items(), key=lambda x: x[1], reverse=True)
        
        # Return top 5 most active joints
        return [joint for joint, _ in sorted_joints[:5]]
    
    def _normalize_profile(self, profile: List[float]) -> List[float]:
        """Normalize a profile to 0-1 range"""
        if not profile:
            return []
        
        min_val = min(profile)
        max_val = max(profile)
        
        if max_val == min_val:
            return [0.5] * len(profile)
        
        return [(val - min_val) / (max_val - min_val) for val in profile]
    
    def _extract_characteristic_angles(self, pose_sequence: List[Dict]) -> Dict[str, float]:
        """Extract characteristic joint angles from the sequence"""
        validator = BiomechanicalValidator()
        all_angles = {}
        
        for pose in pose_sequence:
            angles = validator._calculate_joint_angles(pose)
            for joint, angle in angles.items():
                if joint not in all_angles:
                    all_angles[joint] = []
                all_angles[joint].append(angle)
        
        # Calculate representative angles (median)
        characteristic_angles = {}
        for joint, angles in all_angles.items():
            characteristic_angles[joint] = np.median(angles)
        
        return characteristic_angles
    
    def _calculate_complexity_score(self, pose_sequence: List[Dict]) -> float:
        """Calculate movement complexity score (0-1)"""
        if len(pose_sequence) < 2:
            return 0.0
        
        # Factors contributing to complexity:
        # 1. Number of active joints
        # 2. Coordination between joints
        # 3. Temporal variation
        
        active_joints = len(self._extract_dominant_joints(pose_sequence))
        max_joints = 10  # Reasonable maximum for complex movements
        
        joint_complexity = min(1.0, active_joints / max_joints)
        
        # Temporal complexity based on velocity variance
        velocities = self._calculate_overall_velocity_profile(pose_sequence, 30.0)
        temporal_complexity = min(1.0, np.var(velocities) / 100.0) if velocities else 0.0
        
        # Combined complexity score
        complexity_score = (joint_complexity + temporal_complexity) / 2.0
        
        return complexity_score
    
    def _calculate_naturalness_score(self, pose_sequence: List[Dict], 
                                   frame_rate: float) -> float:
        """Calculate movement naturalness score (0-1)"""
        if len(pose_sequence) < 2:
            return 0.0
        
        # Factors contributing to naturalness:
        # 1. Smoothness of movement
        # 2. Adherence to biomechanical constraints
        # 3. Temporal coherence
        
        # Smoothness based on acceleration variance
        velocities = self._calculate_overall_velocity_profile(pose_sequence, frame_rate)
        if len(velocities) < 2:
            return 0.5
        
        dt = 1.0 / frame_rate
        accelerations = [(velocities[i] - velocities[i-1]) / dt for i in range(1, len(velocities))]
        
        smoothness = 1.0 / (1.0 + np.var(accelerations)) if accelerations else 1.0
        
        # Biomechanical constraint adherence
        validator = BiomechanicalValidator()
        violations = validator.validate_pose_sequence(pose_sequence, frame_rate)
        
        violation_penalty = sum(v.severity for v in violations) / max(1, len(pose_sequence))
        constraint_adherence = max(0.0, 1.0 - violation_penalty)
        
        # Combined naturalness score
        naturalness_score = (smoothness + constraint_adherence) / 2.0
        
        return naturalness_score
    
    def _distance_2d(self, p1: Tuple[float, float], p2: Tuple[float, float]) -> float:
        """Calculate 2D Euclidean distance"""
        return math.sqrt((p1[0] - p2[0])**2 + (p1[1] - p2[1])**2)

# Example usage and testing functions
def example_usage():
    """Example usage of the kinematic analysis framework"""
    
    # Initialize components
    validator = BiomechanicalValidator()
    temporal_analyzer = TemporalDynamicsAnalyzer()
    
    # Example pose sequence (simplified format)
    pose_sequence = [
        {
            "keypoints": {
                "left_shoulder": (100, 150),
                "left_elbow": (120, 200),
                "left_wrist": (140, 240),
                "right_shoulder": (200, 150),
                "right_elbow": (180, 200),
                "right_wrist": (160, 240),
                "left_hip": (110, 300),
                "left_knee": (115, 400),
                "left_ankle": (120, 500),
                "right_hip": (190, 300),
                "right_knee": (185, 400),
                "right_ankle": (180, 500)
            }
        },
        # Add more poses for a complete sequence...
    ]
    
    # Validate biomechanical constraints
    violations = validator.validate_pose_sequence(pose_sequence, frame_rate=30.0)
    
    print(f"Detected {len(violations)} biomechanical violations:")
    for violation in violations:
        print(f"  - {violation.description} (Severity: {violation.severity:.2f})")
    
    # Analyze temporal dynamics
    if len(pose_sequence) > 2:
        temporal_analysis = temporal_analyzer.analyze_movement_sequence(pose_sequence)
        print(f"\nTemporal Analysis:")
        print(f"  Movement phases: {len(temporal_analysis['movement_phases'])}")
        print(f"  Temporal anomalies: {len(temporal_analysis['temporal_anomalies'])}")
        print(f"  Naturalness score: {temporal_analysis['movement_signature'].naturalness_score:.3f}")

if __name__ == "__main__":
    example_usage()