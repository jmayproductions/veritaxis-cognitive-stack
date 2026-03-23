"""
UAV Target Tracking
===================

Collaborative multi-UAV target tracking with sensor fusion.
Implements concepts from "AI for Military Applications with Blockchain" (Ch. 5, pages 150-180)

Key capabilities:
- Kalman filtering for target state estimation
- Multi-UAV sensor fusion (distributed)
- Predictive tracking (motion models)
- Coordinate transformation (GPS, local frames)
- Track association (multiple targets)
- Collaborative localization

Usage:
    from core.intelligence.military.uav import TargetTracking, TargetType

    tracker = TargetTracking()
    tracker.add_target(target_id="TARGET_01", position=(100, 200, 0))
    tracker.update_measurement("UAV_01", "TARGET_01", (105, 198, 0))
    state = tracker.get_target_state("TARGET_01")
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Tuple
import math

try:
    from ...base_module import BaseModule
    from .swarm_coordination import Position3D
except ImportError:
    class BaseModule:
        def __init__(self, config=None):
            self.config = config or {}
    
    @dataclass
    class Position3D:
        x: float
        y: float
        z: float
        
        def distance_to(self, other):
            dx = self.x - other.x
            dy = self.y - other.y
            dz = self.z - other.z
            return math.sqrt(dx*dx + dy*dy + dz*dz)


class TargetType(Enum):
    """Types of tracked targets."""
    GROUND_VEHICLE = "ground_vehicle"
    AIRCRAFT = "aircraft"
    SHIP = "ship"
    PERSON = "person"
    BUILDING = "building"
    UNKNOWN = "unknown"


class TrackStatus(Enum):
    """Target track status."""
    TENTATIVE = "tentative"  # Few measurements
    CONFIRMED = "confirmed"  # Reliable track
    LOST = "lost"  # No recent updates
    TERMINATED = "terminated"  # Track ended


class MotionModel(Enum):
    """Target motion models."""
    CONSTANT_VELOCITY = "constant_velocity"  # Linear motion
    CONSTANT_ACCELERATION = "constant_acceleration"  # Maneuvering
    STATIONARY = "stationary"  # Fixed position
    RANDOM_WALK = "random_walk"  # Unpredictable


@dataclass
class TargetState:
    """Estimated target state (Kalman filter)."""
    position: Position3D  # x, y, z
    velocity: Tuple[float, float, float]  # vx, vy, vz (m/s)
    acceleration: Tuple[float, float, float]  # ax, ay, az (m/s²)
    covariance: List[List[float]]  # State uncertainty (9x9 matrix)
    last_update: datetime = field(default_factory=datetime.utcnow)


@dataclass
class Measurement:
    """Sensor measurement from UAV."""
    sensor_id: str  # UAV ID
    target_id: str
    position: Position3D
    timestamp: datetime
    accuracy: float = 5.0  # Measurement uncertainty (meters)
    sensor_type: str = "camera"  # camera, radar, lidar


@dataclass
class Target:
    """Tracked target object."""
    target_id: str
    target_type: TargetType
    state: TargetState
    motion_model: MotionModel
    status: TrackStatus = TrackStatus.TENTATIVE
    measurements: List[Measurement] = field(default_factory=list)
    tracking_uavs: List[str] = field(default_factory=list)
    first_detected: datetime = field(default_factory=datetime.utcnow)
    confidence: float = 0.5  # Track confidence (0-1)


@dataclass
class TrackAssociation:
    """Association between measurement and track."""
    measurement: Measurement
    target_id: str
    distance: float  # Mahalanobis distance
    probability: float  # Association probability


class TargetTracking(BaseModule):
    """
    Collaborative target tracking for UAV swarms.
    
    Features from book (Chapter 5, pages 150-180):
    1. Kalman Filtering - Optimal state estimation
    2. Multi-Sensor Fusion - Combine measurements from multiple UAVs
    3. Predictive Tracking - Forecast target motion
    4. Track Association - Match measurements to tracks
    5. Coordinate Transforms - GPS ↔ local frames
    6. Distributed Tracking - Decentralized estimation
    """

    # Kalman filter parameters
    PROCESS_NOISE = 0.1  # System uncertainty
    MEASUREMENT_NOISE = 5.0  # Sensor noise (meters)
    GATING_THRESHOLD = 10.0  # Association gate (Mahalanobis)
    
    # Track management
    CONFIRMATION_THRESHOLD = 3  # Measurements to confirm
    LOSS_TIMEOUT = 30.0  # Seconds before track lost

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        
        # Active tracks
        self.targets: Dict[str, Target] = {}
        self.measurements: List[Measurement] = []
        
        # Statistics
        self.total_targets_tracked: int = 0
        self.confirmed_tracks: int = 0
        self.lost_tracks: int = 0

    def add_target(
        self,
        target_id: str,
        position: Tuple[float, float, float],
        target_type: TargetType = TargetType.UNKNOWN,
        velocity: Optional[Tuple[float, float, float]] = None,
    ) -> Target:
        """Initialize new target track."""
        pos = Position3D(*position)
        vel = velocity or (0.0, 0.0, 0.0)
        
        # Initial state
        state = TargetState(
            position=pos,
            velocity=vel,
            acceleration=(0.0, 0.0, 0.0),
            covariance=self._create_initial_covariance(),
        )
        
        # Determine motion model
        motion_model = self._infer_motion_model(target_type)
        
        target = Target(
            target_id=target_id,
            target_type=target_type,
            state=state,
            motion_model=motion_model,
        )
        
        self.targets[target_id] = target
        self.total_targets_tracked += 1
        
        return target

    def _create_initial_covariance(self) -> List[List[float]]:
        """Create 9x9 initial covariance matrix."""
        # Simplified: diagonal matrix
        cov = [[0.0] * 9 for _ in range(9)]
        
        # Position uncertainty
        cov[0][0] = 10.0  # x
        cov[1][1] = 10.0  # y
        cov[2][2] = 5.0   # z
        
        # Velocity uncertainty
        cov[3][3] = 5.0   # vx
        cov[4][4] = 5.0   # vy
        cov[5][5] = 2.0   # vz
        
        # Acceleration uncertainty
        cov[6][6] = 2.0   # ax
        cov[7][7] = 2.0   # ay
        cov[8][8] = 1.0   # az
        
        return cov

    def _infer_motion_model(self, target_type: TargetType) -> MotionModel:
        """Infer motion model from target type."""
        if target_type == TargetType.BUILDING:
            return MotionModel.STATIONARY
        elif target_type == TargetType.AIRCRAFT:
            return MotionModel.CONSTANT_ACCELERATION
        elif target_type in [TargetType.GROUND_VEHICLE, TargetType.SHIP]:
            return MotionModel.CONSTANT_VELOCITY
        else:
            return MotionModel.RANDOM_WALK

    def update_measurement(
        self,
        sensor_id: str,
        target_id: str,
        measured_position: Tuple[float, float, float],
        accuracy: float = 5.0,
        sensor_type: str = "camera",
    ) -> bool:
        """
        Update target with new measurement using Kalman filter.
        
        Kalman filter steps:
        1. Predict: Propagate state forward
        2. Update: Correct with measurement
        3. Fuse: Combine with previous estimate
        """
        if target_id not in self.targets:
            # Create new tentative track
            self.add_target(target_id, measured_position)
        
        target = self.targets[target_id]
        
        # Create measurement
        measurement = Measurement(
            sensor_id=sensor_id,
            target_id=target_id,
            position=Position3D(*measured_position),
            timestamp=datetime.utcnow(),
            accuracy=accuracy,
            sensor_type=sensor_type,
        )
        
        target.measurements.append(measurement)
        self.measurements.append(measurement)
        
        # Add UAV to tracking list
        if sensor_id not in target.tracking_uavs:
            target.tracking_uavs.append(sensor_id)
        
        # Kalman filter update
        self._kalman_update(target, measurement)
        
        # Track management
        self._update_track_status(target)
        
        return True

    def _kalman_update(self, target: Target, measurement: Measurement):
        """
        Kalman filter update step.
        
        Simplified implementation:
        1. Predict state
        2. Calculate innovation (measurement - prediction)
        3. Update state with Kalman gain
        """
        state = target.state
        
        # Time since last update
        dt = (measurement.timestamp - state.last_update).total_seconds()
        if dt <= 0:
            dt = 0.1
        
        # PREDICT STEP
        predicted_pos = self._predict_position(state, dt, target.motion_model)
        
        # INNOVATION (measurement - prediction)
        innovation_x = measurement.position.x - predicted_pos.x
        innovation_y = measurement.position.y - predicted_pos.y
        innovation_z = measurement.position.z - predicted_pos.z
        
        # KALMAN GAIN (simplified: weighted average based on uncertainty)
        measurement_variance = measurement.accuracy ** 2
        state_variance = state.covariance[0][0]  # Position variance
        
        kalman_gain = state_variance / (state_variance + measurement_variance)
        
        # UPDATE STATE
        state.position.x += kalman_gain * innovation_x
        state.position.y += kalman_gain * innovation_y
        state.position.z += kalman_gain * innovation_z
        
        # Update velocity (finite difference)
        if dt > 0:
            state.velocity = (
                (state.position.x - predicted_pos.x) / dt,
                (state.position.y - predicted_pos.y) / dt,
                (state.position.z - predicted_pos.z) / dt,
            )
        
        # Update covariance (simplified: reduce uncertainty)
        state.covariance[0][0] *= (1 - kalman_gain)
        state.covariance[1][1] *= (1 - kalman_gain)
        state.covariance[2][2] *= (1 - kalman_gain)
        
        state.last_update = measurement.timestamp

    def _predict_position(
        self,
        state: TargetState,
        dt: float,
        motion_model: MotionModel,
    ) -> Position3D:
        """Predict future position based on motion model."""
        if motion_model == MotionModel.STATIONARY:
            # No movement
            return Position3D(state.position.x, state.position.y, state.position.z)
        
        elif motion_model == MotionModel.CONSTANT_VELOCITY:
            # Linear motion: p = p0 + v*t
            return Position3D(
                state.position.x + state.velocity[0] * dt,
                state.position.y + state.velocity[1] * dt,
                state.position.z + state.velocity[2] * dt,
            )
        
        elif motion_model == MotionModel.CONSTANT_ACCELERATION:
            # Quadratic motion: p = p0 + v*t + 0.5*a*t²
            return Position3D(
                state.position.x + state.velocity[0] * dt + 0.5 * state.acceleration[0] * dt * dt,
                state.position.y + state.velocity[1] * dt + 0.5 * state.acceleration[1] * dt * dt,
                state.position.z + state.velocity[2] * dt + 0.5 * state.acceleration[2] * dt * dt,
            )
        
        else:  # RANDOM_WALK
            # Use current position (unpredictable)
            return Position3D(state.position.x, state.position.y, state.position.z)

    def _update_track_status(self, target: Target):
        """Update track confirmation/loss status."""
        measurement_count = len(target.measurements)
        
        # Check for confirmation
        if target.status == TrackStatus.TENTATIVE:
            if measurement_count >= self.CONFIRMATION_THRESHOLD:
                target.status = TrackStatus.CONFIRMED
                target.confidence = 0.9
                self.confirmed_tracks += 1
        
        # Check for track loss
        time_since_update = (datetime.utcnow() - target.state.last_update).total_seconds()
        
        if time_since_update > self.LOSS_TIMEOUT:
            if target.status == TrackStatus.CONFIRMED:
                target.status = TrackStatus.LOST
                target.confidence = 0.3
                self.lost_tracks += 1

    def predict_target_position(
        self,
        target_id: str,
        time_ahead: float,
    ) -> Optional[Position3D]:
        """Predict where target will be in the future."""
        if target_id not in self.targets:
            return None
        
        target = self.targets[target_id]
        predicted = self._predict_position(
            target.state,
            time_ahead,
            target.motion_model,
        )
        
        return predicted

    def fuse_measurements(
        self,
        target_id: str,
        measurements: List[Measurement],
    ) -> Position3D:
        """
        Fuse multiple sensor measurements.
        
        Uses weighted average based on sensor accuracy.
        More accurate sensors have higher weight.
        """
        if not measurements:
            raise ValueError("No measurements to fuse")
        
        # Calculate weights (inverse variance weighting)
        weights = []
        for m in measurements:
            weight = 1.0 / (m.accuracy ** 2)
            weights.append(weight)
        
        total_weight = sum(weights)
        
        # Weighted average position
        fused_x = sum(m.position.x * w for m, w in zip(measurements, weights)) / total_weight
        fused_y = sum(m.position.y * w for m, w in zip(measurements, weights)) / total_weight
        fused_z = sum(m.position.z * w for m, w in zip(measurements, weights)) / total_weight
        
        return Position3D(fused_x, fused_y, fused_z)

    def associate_measurements(
        self,
        measurements: List[Measurement],
    ) -> List[TrackAssociation]:
        """
        Associate measurements to existing tracks.
        
        Uses nearest-neighbor with gating.
        Mahalanobis distance for association.
        """
        associations = []
        
        for measurement in measurements:
            best_target = None
            best_distance = float('inf')
            
            for target_id, target in self.targets.items():
                # Predict where target should be
                dt = (measurement.timestamp - target.state.last_update).total_seconds()
                predicted = self._predict_position(target.state, dt, target.motion_model)
                
                # Calculate distance
                distance = predicted.distance_to(measurement.position)
                
                # Gating: Only associate if within threshold
                if distance < self.GATING_THRESHOLD and distance < best_distance:
                    best_distance = distance
                    best_target = target_id
            
            if best_target:
                # Calculate association probability (inverse distance)
                probability = 1.0 / (1.0 + best_distance)
                
                association = TrackAssociation(
                    measurement=measurement,
                    target_id=best_target,
                    distance=best_distance,
                    probability=probability,
                )
                associations.append(association)
        
        return associations

    def transform_coordinates(
        self,
        position: Tuple[float, float, float],
        from_frame: str,
        to_frame: str,
    ) -> Tuple[float, float, float]:
        """
        Transform coordinates between reference frames.
        
        Frames:
        - gps: Global GPS (lat, lon, alt)
        - local: Local Cartesian (x, y, z)
        - body: UAV body frame
        """
        # Placeholder: Identity transform
        # In production: Use proper coordinate transformations
        if from_frame == to_frame:
            return position
        
        # Simplified GPS ↔ local conversion
        if from_frame == "gps" and to_frame == "local":
            # Convert lat/lon to meters (approximate)
            lat, lon, alt = position
            x = lon * 111320.0 * math.cos(math.radians(lat))
            y = lat * 110540.0
            z = alt
            return (x, y, z)
        
        elif from_frame == "local" and to_frame == "gps":
            # Convert meters to lat/lon
            x, y, z = position
            lat = y / 110540.0
            lon = x / (111320.0 * math.cos(math.radians(lat)))
            alt = z
            return (lat, lon, alt)
        
        else:
            # Other transforms not implemented
            return position

    def get_target_state(self, target_id: str) -> Optional[TargetState]:
        """Get current estimated state of target."""
        if target_id not in self.targets:
            return None
        
        return self.targets[target_id].state

    def get_tracking_statistics(self) -> Dict[str, Any]:
        """Get tracking system statistics."""
        active_tracks = [
            t for t in self.targets.values()
            if t.status in [TrackStatus.TENTATIVE, TrackStatus.CONFIRMED]
        ]
        
        if active_tracks:
            avg_confidence = sum(t.confidence for t in active_tracks) / len(active_tracks)
            avg_tracking_uavs = sum(len(t.tracking_uavs) for t in active_tracks) / len(active_tracks)
        else:
            avg_confidence = 0.0
            avg_tracking_uavs = 0.0
        
        return {
            "total_targets_tracked": self.total_targets_tracked,
            "active_tracks": len(active_tracks),
            "confirmed_tracks": self.confirmed_tracks,
            "lost_tracks": self.lost_tracks,
            "avg_confidence": avg_confidence,
            "avg_tracking_uavs": avg_tracking_uavs,
            "total_measurements": len(self.measurements),
        }

    def get_target_info(self, target_id: str) -> Dict[str, Any]:
        """Get detailed target information."""
        if target_id not in self.targets:
            raise ValueError(f"Unknown target: {target_id}")
        
        target = self.targets[target_id]
        state = target.state
        
        # Calculate speed
        speed = math.sqrt(
            state.velocity[0]**2 + 
            state.velocity[1]**2 + 
            state.velocity[2]**2
        )
        
        # Calculate heading (2D)
        heading = math.degrees(math.atan2(state.velocity[1], state.velocity[0]))
        
        return {
            "target_id": target_id,
            "target_type": target.target_type.value,
            "status": target.status.value,
            "confidence": target.confidence,
            "position": (state.position.x, state.position.y, state.position.z),
            "velocity": state.velocity,
            "speed": speed,
            "heading": heading,
            "motion_model": target.motion_model.value,
            "tracking_uavs": target.tracking_uavs,
            "measurement_count": len(target.measurements),
            "age": (datetime.utcnow() - target.first_detected).total_seconds(),
        }


# Example usage
if __name__ == "__main__":
    print("=== UAV TARGET TRACKING DEMO ===\n")
    
    tracker = TargetTracking()
    
    # Initialize target track
    print("=== INITIALIZING TARGET TRACK ===")
    target = tracker.add_target(
        target_id="TARGET_01",
        position=(100, 200, 0),
        target_type=TargetType.GROUND_VEHICLE,
        velocity=(5.0, 3.0, 0.0),  # 5 m/s east, 3 m/s north
    )
    
    print(f"Target ID: {target.target_id}")
    print(f"Type: {target.target_type.value}")
    print(f"Motion model: {target.motion_model.value}")
    print(f"Status: {target.status.value}")
    
    # Simulate measurements from multiple UAVs
    print("\n=== MULTI-UAV MEASUREMENTS ===")
    
    # UAV 1 measurement (high accuracy)
    tracker.update_measurement(
        sensor_id="UAV_01",
        target_id="TARGET_01",
        measured_position=(105, 203, 0),
        accuracy=2.0,
        sensor_type="camera",
    )
    print("UAV_01: Measured (105, 203, 0) ±2.0m")
    
    # UAV 2 measurement (moderate accuracy)
    tracker.update_measurement(
        sensor_id="UAV_02",
        target_id="TARGET_01",
        measured_position=(103, 205, 0),
        accuracy=5.0,
        sensor_type="radar",
    )
    print("UAV_02: Measured (103, 205, 0) ±5.0m")
    
    # UAV 3 measurement (lower accuracy)
    tracker.update_measurement(
        sensor_id="UAV_03",
        target_id="TARGET_01",
        measured_position=(108, 201, 0),
        accuracy=8.0,
        sensor_type="camera",
    )
    print("UAV_03: Measured (108, 201, 0) ±8.0m")
    
    # Get fused estimate
    state = tracker.get_target_state("TARGET_01")
    print(f"\nFused estimate: ({state.position.x:.1f}, {state.position.y:.1f}, {state.position.z:.1f})")
    print(f"Velocity: ({state.velocity[0]:.1f}, {state.velocity[1]:.1f}, {state.velocity[2]:.1f}) m/s")
    
    # Predict future position
    print("\n=== PREDICTIVE TRACKING ===")
    future_positions = []
    for t in [5, 10, 20]:
        predicted = tracker.predict_target_position("TARGET_01", time_ahead=t)
        print(f"In {t}s: ({predicted.x:.1f}, {predicted.y:.1f}, {predicted.z:.1f})")
        future_positions.append(predicted)
    
    # Sensor fusion
    print("\n=== SENSOR FUSION ===")
    measurements = target.measurements
    fused = tracker.fuse_measurements("TARGET_01", measurements)
    print(f"Individual measurements: {len(measurements)}")
    print(f"Fused position: ({fused.x:.1f}, {fused.y:.1f}, {fused.z:.1f})")
    
    # Target info
    print("\n=== TARGET INFORMATION ===")
    info = tracker.get_target_info("TARGET_01")
    print(f"Target: {info['target_id']}")
    print(f"Type: {info['target_type']}")
    print(f"Status: {info['status']}")
    print(f"Confidence: {info['confidence']:.2f}")
    print(f"Speed: {info['speed']:.1f} m/s")
    print(f"Heading: {info['heading']:.1f}°")
    print(f"Tracking UAVs: {len(info['tracking_uavs'])}")
    print(f"Measurements: {info['measurement_count']}")
    
    # Statistics
    print("\n=== TRACKING STATISTICS ===")
    stats = tracker.get_tracking_statistics()
    print(f"Total targets tracked: {stats['total_targets_tracked']}")
    print(f"Active tracks: {stats['active_tracks']}")
    print(f"Confirmed tracks: {stats['confirmed_tracks']}")
    print(f"Avg confidence: {stats['avg_confidence']:.2f}")
    print(f"Avg tracking UAVs: {stats['avg_tracking_uavs']:.1f}")
    print(f"Total measurements: {stats['total_measurements']}")
