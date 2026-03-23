"""
UAV Swarm Coordination
======================

Decentralized swarm coordination with blockchain-based consensus.
Implements concepts from "AI for Military Applications with Blockchain" (Ch. 4-5, pages 120-160)

Key capabilities:
- Decentralized swarm consensus (PBFT-based)
- Formation control algorithms
- Collision avoidance (boids algorithm)
- Sidechain technology for UAV networks
- Leader election without central authority
- Distributed decision making

Usage:
    from core.intelligence.military.uav import SwarmCoordination, FormationType

    swarm = SwarmCoordination()
    swarm.add_uav("UAV_01", position=(0, 0, 100))
    swarm.add_uav("UAV_02", position=(10, 0, 100))
    swarm.form_formation(FormationType.V_FORMATION)
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Tuple
import hashlib
import math

try:
    from ...base_module import BaseModule
    from ..blockchain.security import MilitaryBlockchainSecurity
except ImportError:
    class BaseModule:
        def __init__(self, config=None):
            self.config = config or {}
    
    class MilitaryBlockchainSecurity:
        pass


class FormationType(Enum):
    """Swarm formation patterns."""
    V_FORMATION = "v_formation"  # Aerodynamic efficiency
    LINE = "line"  # Maximum coverage
    CIRCLE = "circle"  # Surround target
    GRID = "grid"  # Area surveillance
    DIAMOND = "diamond"  # Tactical assault
    SCATTER = "scatter"  # Evasive maneuvers


class ConsensusProtocol(Enum):
    """Consensus mechanisms for swarm."""
    PBFT = "pbft"  # Practical Byzantine Fault Tolerance
    RAFT = "raft"  # Leader-based consensus
    POA = "poa"  # Proof of Authority
    VOTING = "voting"  # Simple majority voting


@dataclass
class Position3D:
    """3D position coordinates."""
    x: float
    y: float
    z: float  # Altitude
    
    def distance_to(self, other: Position3D) -> float:
        """Calculate Euclidean distance."""
        dx = self.x - other.x
        dy = self.y - other.y
        dz = self.z - other.z
        return math.sqrt(dx*dx + dy*dy + dz*dz)


@dataclass
class Velocity3D:
    """3D velocity vector."""
    vx: float
    vy: float
    vz: float
    
    def magnitude(self) -> float:
        """Calculate velocity magnitude."""
        return math.sqrt(self.vx**2 + self.vy**2 + self.vz**2)


@dataclass
class UAVAgent:
    """Individual UAV in swarm."""
    uav_id: str
    position: Position3D
    velocity: Velocity3D
    battery_level: float = 100.0  # Percentage
    is_active: bool = True
    role: str = "follower"  # leader, follower, scout
    sensor_range: float = 100.0  # Meters
    communication_range: float = 500.0  # Meters
    max_speed: float = 20.0  # m/s
    neighbors: List[str] = field(default_factory=list)


@dataclass
class SwarmFormation:
    """Formation configuration."""
    formation_type: FormationType
    formation_points: List[Position3D]
    formation_scale: float = 10.0  # Meters between UAVs
    formation_center: Position3D = field(default_factory=lambda: Position3D(0, 0, 100))


@dataclass
class SwarmDecision:
    """Collective swarm decision."""
    decision_id: str
    proposal: str
    proposer: str
    votes_for: int = 0
    votes_against: int = 0
    votes_required: int = 0
    approved: bool = False
    timestamp: datetime = field(default_factory=datetime.utcnow)


class SwarmCoordination(BaseModule):
    """
    Decentralized UAV swarm coordination.
    
    Features from book (Chapters 4-5, pages 120-160):
    1. Decentralized Consensus - PBFT for swarm decisions
    2. Formation Control - Maintain geometric patterns
    3. Collision Avoidance - Boids algorithm (separation, alignment, cohesion)
    4. Sidechain Technology - Dedicated blockchain for UAV network
    5. Adaptive Behavior - Respond to environment and threats
    """

    # Boids algorithm parameters
    SEPARATION_WEIGHT = 1.5  # Avoid crowding
    ALIGNMENT_WEIGHT = 1.0  # Match velocity
    COHESION_WEIGHT = 1.0  # Stay together
    MIN_SEPARATION = 5.0  # Meters

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        
        # Swarm agents
        self.uavs: Dict[str, UAVAgent] = {}
        self.current_formation: Optional[SwarmFormation] = None
        
        # Consensus
        self.consensus_protocol: ConsensusProtocol = ConsensusProtocol.PBFT
        self.decisions: Dict[str, SwarmDecision] = {}
        
        # Blockchain integration for sidechain
        try:
            self.sidechain = MilitaryBlockchainSecurity()
        except:
            self.sidechain = None
        
        # Swarm statistics
        self.total_decisions: int = 0
        self.formations_changed: int = 0

    def add_uav(
        self,
        uav_id: str,
        position: Tuple[float, float, float],
        velocity: Optional[Tuple[float, float, float]] = None,
        role: str = "follower",
    ) -> UAVAgent:
        """Add UAV to swarm."""
        pos = Position3D(*position)
        vel = Velocity3D(*(velocity or (0, 0, 0)))
        
        uav = UAVAgent(
            uav_id=uav_id,
            position=pos,
            velocity=vel,
            role=role,
        )
        
        self.uavs[uav_id] = uav
        
        # Update neighbors for all UAVs
        self._update_neighbors()
        
        return uav

    def _update_neighbors(self):
        """Update neighbor lists based on communication range."""
        for uav_id, uav in self.uavs.items():
            neighbors = []
            
            for other_id, other_uav in self.uavs.items():
                if other_id == uav_id:
                    continue
                
                distance = uav.position.distance_to(other_uav.position)
                
                if distance <= uav.communication_range:
                    neighbors.append(other_id)
            
            uav.neighbors = neighbors

    def propose_decision(
        self,
        proposal: str,
        proposer_id: str,
    ) -> SwarmDecision:
        """
        Propose decision to swarm for consensus.
        
        Uses PBFT-like consensus:
        1. Leader proposes
        2. All nodes vote
        3. 2/3 majority required
        """
        decision_id = self._generate_decision_id(proposal, proposer_id)
        
        # Calculate required votes (2/3 majority for PBFT)
        total_uavs = len([u for u in self.uavs.values() if u.is_active])
        votes_required = (2 * total_uavs) // 3 + 1
        
        decision = SwarmDecision(
            decision_id=decision_id,
            proposal=proposal,
            proposer=proposer_id,
            votes_required=votes_required,
        )
        
        self.decisions[decision_id] = decision
        self.total_decisions += 1
        
        return decision

    def vote_on_decision(
        self,
        decision_id: str,
        voter_id: str,
        vote: bool,
    ) -> bool:
        """Cast vote on swarm decision."""
        if decision_id not in self.decisions:
            raise ValueError(f"Unknown decision: {decision_id}")
        
        if voter_id not in self.uavs:
            raise ValueError(f"Unknown UAV: {voter_id}")
        
        decision = self.decisions[decision_id]
        
        if vote:
            decision.votes_for += 1
        else:
            decision.votes_against += 1
        
        # Check if consensus reached
        if decision.votes_for >= decision.votes_required:
            decision.approved = True
            self._record_decision_on_sidechain(decision)
            return True
        
        return False

    def _generate_decision_id(self, proposal: str, proposer: str) -> str:
        """Generate unique decision identifier."""
        content = f"{proposal}_{proposer}_{datetime.utcnow().isoformat()}"
        return hashlib.sha256(content.encode()).hexdigest()[:16]

    def _record_decision_on_sidechain(self, decision: SwarmDecision):
        """Record approved decision on UAV sidechain."""
        if not self.sidechain:
            return
        
        # In production: Record on actual blockchain sidechain
        decision_data = {
            "decision_id": decision.decision_id,
            "proposal": decision.proposal,
            "votes": decision.votes_for,
            "timestamp": decision.timestamp.isoformat(),
        }

    def form_formation(
        self,
        formation_type: FormationType,
        center: Optional[Tuple[float, float, float]] = None,
        scale: float = 10.0,
    ) -> SwarmFormation:
        """
        Form geometric pattern.
        
        Formation types:
        - V_FORMATION: Like geese, aerodynamic
        - LINE: Straight line for coverage
        - CIRCLE: Surround target
        - GRID: Square grid for area surveillance
        - DIAMOND: Tactical assault formation
        """
        center_pos = Position3D(*(center or (0, 0, 100)))
        
        # Generate formation points based on number of UAVs
        num_uavs = len(self.uavs)
        formation_points = self._generate_formation_points(
            formation_type,
            num_uavs,
            center_pos,
            scale
        )
        
        formation = SwarmFormation(
            formation_type=formation_type,
            formation_points=formation_points,
            formation_scale=scale,
            formation_center=center_pos,
        )
        
        self.current_formation = formation
        self.formations_changed += 1
        
        # Assign formation points to UAVs
        self._assign_formation_positions(formation)
        
        return formation

    def _generate_formation_points(
        self,
        formation_type: FormationType,
        num_uavs: int,
        center: Position3D,
        scale: float,
    ) -> List[Position3D]:
        """Generate formation point coordinates."""
        points = []
        
        if formation_type == FormationType.V_FORMATION:
            # V shape with leader at apex
            half = num_uavs // 2
            for i in range(num_uavs):
                if i == 0:
                    # Leader at front
                    points.append(Position3D(center.x, center.y + scale, center.z))
                elif i <= half:
                    # Right wing
                    points.append(Position3D(
                        center.x + i * scale,
                        center.y - i * scale,
                        center.z
                    ))
                else:
                    # Left wing
                    offset = i - half
                    points.append(Position3D(
                        center.x - offset * scale,
                        center.y - offset * scale,
                        center.z
                    ))
        
        elif formation_type == FormationType.LINE:
            # Straight horizontal line
            start_x = center.x - (num_uavs - 1) * scale / 2
            for i in range(num_uavs):
                points.append(Position3D(
                    start_x + i * scale,
                    center.y,
                    center.z
                ))
        
        elif formation_type == FormationType.CIRCLE:
            # Circle formation
            angle_step = 2 * math.pi / num_uavs
            radius = scale * num_uavs / (2 * math.pi)
            
            for i in range(num_uavs):
                angle = i * angle_step
                points.append(Position3D(
                    center.x + radius * math.cos(angle),
                    center.y + radius * math.sin(angle),
                    center.z
                ))
        
        elif formation_type == FormationType.GRID:
            # Square grid
            grid_size = int(math.ceil(math.sqrt(num_uavs)))
            
            for i in range(num_uavs):
                row = i // grid_size
                col = i % grid_size
                points.append(Position3D(
                    center.x + (col - grid_size/2) * scale,
                    center.y + (row - grid_size/2) * scale,
                    center.z
                ))
        
        elif formation_type == FormationType.DIAMOND:
            # Diamond shape
            if num_uavs >= 4:
                # Front
                points.append(Position3D(center.x, center.y + scale, center.z))
                # Right
                points.append(Position3D(center.x + scale, center.y, center.z))
                # Back
                points.append(Position3D(center.x, center.y - scale, center.z))
                # Left
                points.append(Position3D(center.x - scale, center.y, center.z))
                
                # Additional UAVs fill in
                for i in range(4, num_uavs):
                    points.append(Position3D(
                        center.x + (i % 2 - 0.5) * scale,
                        center.y + (i % 3 - 1) * scale,
                        center.z
                    ))
            else:
                # Fallback to line
                return self._generate_formation_points(
                    FormationType.LINE, num_uavs, center, scale
                )
        
        else:  # SCATTER
            # Random dispersed positions
            import random
            for i in range(num_uavs):
                points.append(Position3D(
                    center.x + random.uniform(-scale*2, scale*2),
                    center.y + random.uniform(-scale*2, scale*2),
                    center.z + random.uniform(-scale, scale)
                ))
        
        return points

    def _assign_formation_positions(self, formation: SwarmFormation):
        """Assign formation positions to UAVs (simplified assignment)."""
        uav_list = list(self.uavs.values())
        
        for i, uav in enumerate(uav_list):
            if i < len(formation.formation_points):
                target_pos = formation.formation_points[i]
                uav.metadata = {"target_position": target_pos}

    def update_swarm(self, dt: float = 1.0):
        """
        Update swarm positions using boids algorithm.
        
        Boids rules:
        1. Separation: Avoid crowding neighbors
        2. Alignment: Steer towards average heading
        3. Cohesion: Steer towards average position
        """
        for uav in self.uavs.values():
            if not uav.is_active:
                continue
            
            # Calculate boids forces
            separation = self._calculate_separation(uav)
            alignment = self._calculate_alignment(uav)
            cohesion = self._calculate_cohesion(uav)
            
            # Weighted sum of forces
            force_x = (separation[0] * self.SEPARATION_WEIGHT +
                      alignment[0] * self.ALIGNMENT_WEIGHT +
                      cohesion[0] * self.COHESION_WEIGHT)
            force_y = (separation[1] * self.SEPARATION_WEIGHT +
                      alignment[1] * self.ALIGNMENT_WEIGHT +
                      cohesion[1] * self.COHESION_WEIGHT)
            force_z = (separation[2] * self.SEPARATION_WEIGHT +
                      alignment[2] * self.ALIGNMENT_WEIGHT +
                      cohesion[2] * self.COHESION_WEIGHT)
            
            # Update velocity
            uav.velocity.vx += force_x * dt
            uav.velocity.vy += force_y * dt
            uav.velocity.vz += force_z * dt
            
            # Limit speed
            speed = uav.velocity.magnitude()
            if speed > uav.max_speed:
                scale = uav.max_speed / speed
                uav.velocity.vx *= scale
                uav.velocity.vy *= scale
                uav.velocity.vz *= scale
            
            # Update position
            uav.position.x += uav.velocity.vx * dt
            uav.position.y += uav.velocity.vy * dt
            uav.position.z += uav.velocity.vz * dt

    def _calculate_separation(self, uav: UAVAgent) -> Tuple[float, float, float]:
        """Avoid crowding neighbors."""
        force_x = force_y = force_z = 0.0
        
        for neighbor_id in uav.neighbors:
            neighbor = self.uavs[neighbor_id]
            
            distance = uav.position.distance_to(neighbor.position)
            
            if distance < self.MIN_SEPARATION and distance > 0:
                # Repel from neighbor
                dx = uav.position.x - neighbor.position.x
                dy = uav.position.y - neighbor.position.y
                dz = uav.position.z - neighbor.position.z
                
                strength = (self.MIN_SEPARATION - distance) / distance
                
                force_x += dx * strength
                force_y += dy * strength
                force_z += dz * strength
        
        return (force_x, force_y, force_z)

    def _calculate_alignment(self, uav: UAVAgent) -> Tuple[float, float, float]:
        """Match velocity with neighbors."""
        if not uav.neighbors:
            return (0.0, 0.0, 0.0)
        
        avg_vx = avg_vy = avg_vz = 0.0
        
        for neighbor_id in uav.neighbors:
            neighbor = self.uavs[neighbor_id]
            avg_vx += neighbor.velocity.vx
            avg_vy += neighbor.velocity.vy
            avg_vz += neighbor.velocity.vz
        
        n = len(uav.neighbors)
        avg_vx /= n
        avg_vy /= n
        avg_vz /= n
        
        # Steer towards average velocity
        force_x = avg_vx - uav.velocity.vx
        force_y = avg_vy - uav.velocity.vy
        force_z = avg_vz - uav.velocity.vz
        
        return (force_x, force_y, force_z)

    def _calculate_cohesion(self, uav: UAVAgent) -> Tuple[float, float, float]:
        """Steer towards average position of neighbors."""
        if not uav.neighbors:
            return (0.0, 0.0, 0.0)
        
        avg_x = avg_y = avg_z = 0.0
        
        for neighbor_id in uav.neighbors:
            neighbor = self.uavs[neighbor_id]
            avg_x += neighbor.position.x
            avg_y += neighbor.position.y
            avg_z += neighbor.position.z
        
        n = len(uav.neighbors)
        avg_x /= n
        avg_y /= n
        avg_z /= n
        
        # Steer towards center of mass
        force_x = (avg_x - uav.position.x) * 0.1
        force_y = (avg_y - uav.position.y) * 0.1
        force_z = (avg_z - uav.position.z) * 0.1
        
        return (force_x, force_y, force_z)

    def get_swarm_statistics(self) -> Dict[str, Any]:
        """Get swarm statistics."""
        active_uavs = [u for u in self.uavs.values() if u.is_active]
        
        if not active_uavs:
            return {}
        
        avg_battery = sum(u.battery_level for u in active_uavs) / len(active_uavs)
        
        # Calculate swarm center
        avg_x = sum(u.position.x for u in active_uavs) / len(active_uavs)
        avg_y = sum(u.position.y for u in active_uavs) / len(active_uavs)
        avg_z = sum(u.position.z for u in active_uavs) / len(active_uavs)
        
        # Calculate spread (variance)
        center = Position3D(avg_x, avg_y, avg_z)
        distances = [u.position.distance_to(center) for u in active_uavs]
        avg_spread = sum(distances) / len(distances)
        
        return {
            "total_uavs": len(self.uavs),
            "active_uavs": len(active_uavs),
            "avg_battery": avg_battery,
            "swarm_center": (avg_x, avg_y, avg_z),
            "swarm_spread": avg_spread,
            "current_formation": self.current_formation.formation_type.value if self.current_formation else None,
            "total_decisions": self.total_decisions,
            "formations_changed": self.formations_changed,
        }


# Example usage
if __name__ == "__main__":
    print("=== UAV SWARM COORDINATION DEMO ===\n")
    
    swarm = SwarmCoordination()
    
    # Add UAVs to swarm
    print("=== ADDING UAVs TO SWARM ===")
    swarm.add_uav("UAV_01", position=(0, 0, 100), role="leader")
    swarm.add_uav("UAV_02", position=(10, 0, 100))
    swarm.add_uav("UAV_03", position=(20, 0, 100))
    swarm.add_uav("UAV_04", position=(0, 10, 100))
    swarm.add_uav("UAV_05", position=(10, 10, 100))
    
    print(f"Swarm size: {len(swarm.uavs)} UAVs")
    
    # Propose swarm decision
    print("\n=== SWARM CONSENSUS (PBFT) ===")
    decision = swarm.propose_decision(
        "Change formation to V_FORMATION",
        "UAV_01"
    )
    
    print(f"Decision ID: {decision.decision_id}")
    print(f"Proposal: {decision.proposal}")
    print(f"Votes required: {decision.votes_required}")
    
    # UAVs vote
    swarm.vote_on_decision(decision.decision_id, "UAV_01", True)
    swarm.vote_on_decision(decision.decision_id, "UAV_02", True)
    swarm.vote_on_decision(decision.decision_id, "UAV_03", True)
    swarm.vote_on_decision(decision.decision_id, "UAV_04", True)
    
    print(f"Votes: {decision.votes_for}/{decision.votes_required}")
    print(f"Approved: {decision.approved}")
    
    # Form V formation
    print("\n=== FORMING V FORMATION ===")
    formation = swarm.form_formation(
        FormationType.V_FORMATION,
        center=(50, 50, 100),
        scale=15.0
    )
    
    print(f"Formation: {formation.formation_type.value}")
    print(f"Formation points: {len(formation.formation_points)}")
    print(f"Scale: {formation.formation_scale}m")
    
    # Show formation positions
    for i, point in enumerate(formation.formation_points[:3]):
        print(f"  Position {i+1}: ({point.x:.1f}, {point.y:.1f}, {point.z:.1f})")
    
    # Update swarm (boids algorithm)
    print("\n=== SWARM UPDATE (BOIDS) ===")
    for step in range(3):
        swarm.update_swarm(dt=1.0)
        stats = swarm.get_swarm_statistics()
        print(f"Step {step+1}: Center={stats['swarm_center']}, Spread={stats['swarm_spread']:.1f}m")
    
    # Statistics
    print("\n=== SWARM STATISTICS ===")
    stats = swarm.get_swarm_statistics()
    print(f"Total UAVs: {stats['total_uavs']}")
    print(f"Active UAVs: {stats['active_uavs']}")
    print(f"Avg battery: {stats['avg_battery']:.1f}%")
    print(f"Current formation: {stats['current_formation']}")
    print(f"Total decisions: {stats['total_decisions']}")
    print(f"Formations changed: {stats['formations_changed']}")
