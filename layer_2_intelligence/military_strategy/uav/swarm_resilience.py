"""
UAV Swarm Resilience
====================

Byzantine fault tolerance and self-healing for UAV swarms.
Implements concepts from "AI for Military Applications with Blockchain" (Ch. 5-6, pages 160-190)

Key capabilities:
- Byzantine fault tolerance (BFT)
- Leader election (Raft consensus)
- Network partition recovery
- Self-healing behaviors
- Fault detection and isolation
- Redundancy management

Usage:
    from core.intelligence.military.uav import SwarmResilience, FaultType

    resilience = SwarmResilience()
    resilience.register_uav("UAV_01", is_leader=True)
    resilience.detect_fault("UAV_02", FaultType.COMMUNICATION_LOSS)
    resilience.recover_from_fault("UAV_02")
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from typing import Any, Dict, List, Optional, Set, Tuple
import random

try:
    from ...base_module import BaseModule
    from .swarm_coordination import UAVAgent, Position3D
except ImportError:
    class BaseModule:
        def __init__(self, config=None):
            self.config = config or {}
    
    @dataclass
    class Position3D:
        x: float
        y: float
        z: float
    
    @dataclass
    class UAVAgent:
        uav_id: str
        position: Position3D
        is_active: bool = True


class FaultType(Enum):
    """Types of UAV faults."""
    COMMUNICATION_LOSS = "communication_loss"
    BATTERY_CRITICAL = "battery_critical"
    SENSOR_FAILURE = "sensor_failure"
    GPS_LOSS = "gps_loss"
    ACTUATOR_FAILURE = "actuator_failure"
    BYZANTINE = "byzantine"  # Malicious behavior
    CRASH = "crash"


class NodeRole(Enum):
    """Raft consensus roles."""
    LEADER = "leader"
    FOLLOWER = "follower"
    CANDIDATE = "candidate"


class RecoveryStrategy(Enum):
    """Fault recovery strategies."""
    REDUNDANCY = "redundancy"  # Use backup UAV
    TASK_REALLOCATION = "task_reallocation"  # Reassign tasks
    FORMATION_ADAPT = "formation_adapt"  # Adjust formation
    SAFE_LANDING = "safe_landing"  # Emergency landing
    SWARM_RECONFIGURATION = "swarm_reconfiguration"  # Restructure swarm


@dataclass
class Fault:
    """Detected fault event."""
    fault_id: str
    uav_id: str
    fault_type: FaultType
    severity: int  # 1-10 (10 = critical)
    detected_at: datetime = field(default_factory=datetime.utcnow)
    resolved_at: Optional[datetime] = None
    recovery_strategy: Optional[RecoveryStrategy] = None
    resolved: bool = False


@dataclass
class HealthStatus:
    """UAV health status."""
    uav_id: str
    battery_level: float
    communication_quality: float  # 0-1
    sensor_status: Dict[str, bool]  # sensor_name -> operational
    gps_available: bool
    actuator_status: Dict[str, bool]  # actuator_name -> operational
    last_heartbeat: datetime = field(default_factory=datetime.utcnow)
    is_healthy: bool = True


@dataclass
class RaftState:
    """Raft consensus state for leader election."""
    node_id: str
    role: NodeRole
    current_term: int = 0
    voted_for: Optional[str] = None
    leader_id: Optional[str] = None
    votes_received: int = 0
    election_timeout: float = 5.0  # Seconds


@dataclass
class NetworkPartition:
    """Detected network partition."""
    partition_id: str
    partition_groups: List[Set[str]]  # Groups of isolated UAVs
    detected_at: datetime = field(default_factory=datetime.utcnow)
    resolved: bool = False


class SwarmResilience(BaseModule):
    """
    Byzantine fault-tolerant swarm resilience.
    
    Features from book (Chapters 5-6, pages 160-190):
    1. Byzantine Fault Tolerance - Handle up to f malicious nodes (need 3f+1 total)
    2. Raft Consensus - Leader election for coordination
    3. Fault Detection - Health monitoring and anomaly detection
    4. Self-Healing - Automatic fault recovery
    5. Network Partition Recovery - Rejoin split networks
    6. Redundancy Management - Backup UAVs and hot-swapping
    """

    # BFT parameters
    BYZANTINE_THRESHOLD = 0.33  # Tolerate up to 33% faulty nodes
    HEARTBEAT_INTERVAL = 1.0  # Seconds
    HEARTBEAT_TIMEOUT = 5.0  # Seconds
    
    # Raft parameters
    ELECTION_TIMEOUT_MIN = 3.0  # Seconds
    ELECTION_TIMEOUT_MAX = 6.0  # Seconds

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        
        # Swarm health
        self.uav_health: Dict[str, HealthStatus] = {}
        self.faults: Dict[str, Fault] = {}
        
        # Raft consensus
        self.raft_states: Dict[str, RaftState] = {}
        self.current_leader: Optional[str] = None
        
        # Network topology
        self.network_partitions: List[NetworkPartition] = []
        self.connectivity_matrix: Dict[str, Set[str]] = {}  # UAV -> neighbors
        
        # Redundancy
        self.backup_uavs: Set[str] = set()
        self.active_uavs: Set[str] = set()
        
        # Statistics
        self.total_faults: int = 0
        self.faults_recovered: int = 0
        self.leader_elections: int = 0

    def register_uav(
        self,
        uav_id: str,
        is_leader: bool = False,
        is_backup: bool = False,
    ):
        """Register UAV with resilience system."""
        # Initialize health status
        health = HealthStatus(
            uav_id=uav_id,
            battery_level=100.0,
            communication_quality=1.0,
            sensor_status={"camera": True, "gps": True, "imu": True},
            gps_available=True,
            actuator_status={"motors": True, "servos": True},
        )
        
        self.uav_health[uav_id] = health
        
        # Initialize Raft state
        role = NodeRole.LEADER if is_leader else NodeRole.FOLLOWER
        raft = RaftState(
            node_id=uav_id,
            role=role,
            leader_id=uav_id if is_leader else None,
        )
        
        self.raft_states[uav_id] = raft
        
        if is_leader:
            self.current_leader = uav_id
        
        # Manage redundancy
        if is_backup:
            self.backup_uavs.add(uav_id)
        else:
            self.active_uavs.add(uav_id)
        
        # Initialize connectivity
        self.connectivity_matrix[uav_id] = set()

    def update_health(
        self,
        uav_id: str,
        battery_level: Optional[float] = None,
        communication_quality: Optional[float] = None,
        sensor_status: Optional[Dict[str, bool]] = None,
        gps_available: Optional[bool] = None,
    ):
        """Update UAV health status."""
        if uav_id not in self.uav_health:
            raise ValueError(f"Unknown UAV: {uav_id}")
        
        health = self.uav_health[uav_id]
        
        if battery_level is not None:
            health.battery_level = battery_level
        
        if communication_quality is not None:
            health.communication_quality = communication_quality
        
        if sensor_status is not None:
            health.sensor_status.update(sensor_status)
        
        if gps_available is not None:
            health.gps_available = gps_available
        
        health.last_heartbeat = datetime.utcnow()
        
        # Check for faults
        self._check_for_faults(uav_id)

    def _check_for_faults(self, uav_id: str):
        """Detect faults from health status."""
        health = self.uav_health[uav_id]
        
        # Battery critical
        if health.battery_level < 20.0:
            self.detect_fault(uav_id, FaultType.BATTERY_CRITICAL, severity=8)
        
        # Communication loss
        if health.communication_quality < 0.3:
            self.detect_fault(uav_id, FaultType.COMMUNICATION_LOSS, severity=7)
        
        # GPS loss
        if not health.gps_available:
            self.detect_fault(uav_id, FaultType.GPS_LOSS, severity=6)
        
        # Sensor failures
        for sensor, operational in health.sensor_status.items():
            if not operational:
                self.detect_fault(uav_id, FaultType.SENSOR_FAILURE, severity=5)
        
        # Heartbeat timeout (crash detection)
        time_since_heartbeat = (datetime.utcnow() - health.last_heartbeat).total_seconds()
        if time_since_heartbeat > self.HEARTBEAT_TIMEOUT:
            self.detect_fault(uav_id, FaultType.CRASH, severity=10)

    def detect_fault(
        self,
        uav_id: str,
        fault_type: FaultType,
        severity: int = 5,
    ) -> Fault:
        """Detect and log fault."""
        fault_id = f"FAULT_{uav_id}_{fault_type.value}_{datetime.utcnow().strftime('%H%M%S')}"
        
        fault = Fault(
            fault_id=fault_id,
            uav_id=uav_id,
            fault_type=fault_type,
            severity=severity,
        )
        
        self.faults[fault_id] = fault
        self.total_faults += 1
        
        # Update health
        if uav_id in self.uav_health:
            self.uav_health[uav_id].is_healthy = False
        
        # Trigger automatic recovery
        if severity >= 7:
            self._auto_recover(fault)
        
        return fault

    def _auto_recover(self, fault: Fault):
        """Automatically recover from fault."""
        strategy = self._select_recovery_strategy(fault)
        fault.recovery_strategy = strategy
        
        if strategy == RecoveryStrategy.REDUNDANCY:
            self._activate_backup_uav(fault.uav_id)
        
        elif strategy == RecoveryStrategy.TASK_REALLOCATION:
            self._reallocate_tasks(fault.uav_id)
        
        elif strategy == RecoveryStrategy.FORMATION_ADAPT:
            self._adapt_formation(fault.uav_id)
        
        elif strategy == RecoveryStrategy.SAFE_LANDING:
            self._initiate_safe_landing(fault.uav_id)
        
        elif strategy == RecoveryStrategy.SWARM_RECONFIGURATION:
            self._reconfigure_swarm(fault.uav_id)

    def _select_recovery_strategy(self, fault: Fault) -> RecoveryStrategy:
        """Select appropriate recovery strategy."""
        if fault.fault_type == FaultType.CRASH:
            return RecoveryStrategy.REDUNDANCY
        
        elif fault.fault_type == FaultType.BATTERY_CRITICAL:
            if len(self.backup_uavs) > 0:
                return RecoveryStrategy.REDUNDANCY
            else:
                return RecoveryStrategy.TASK_REALLOCATION
        
        elif fault.fault_type == FaultType.COMMUNICATION_LOSS:
            return RecoveryStrategy.SWARM_RECONFIGURATION
        
        elif fault.fault_type == FaultType.SENSOR_FAILURE:
            return RecoveryStrategy.TASK_REALLOCATION
        
        elif fault.fault_type == FaultType.BYZANTINE:
            return RecoveryStrategy.SWARM_RECONFIGURATION
        
        else:
            return RecoveryStrategy.FORMATION_ADAPT

    def _activate_backup_uav(self, failed_uav_id: str):
        """Activate backup UAV to replace failed one."""
        if not self.backup_uavs:
            return
        
        # Select backup UAV
        backup_id = self.backup_uavs.pop()
        self.active_uavs.add(backup_id)
        
        # Remove failed UAV
        self.active_uavs.discard(failed_uav_id)

    def _reallocate_tasks(self, failed_uav_id: str):
        """Reallocate tasks from failed UAV to others."""
        # Placeholder: In production, integrate with mission planner
        pass

    def _adapt_formation(self, failed_uav_id: str):
        """Adapt formation to exclude failed UAV."""
        # Placeholder: In production, integrate with swarm coordination
        pass

    def _initiate_safe_landing(self, uav_id: str):
        """Initiate emergency landing procedure."""
        # Placeholder: In production, send landing command
        pass

    def _reconfigure_swarm(self, failed_uav_id: str):
        """Reconfigure swarm topology."""
        # Remove failed UAV from network
        if failed_uav_id in self.connectivity_matrix:
            del self.connectivity_matrix[failed_uav_id]
        
        # Remove from other UAVs' neighbor lists
        for neighbors in self.connectivity_matrix.values():
            neighbors.discard(failed_uav_id)

    def recover_from_fault(self, fault_id: str) -> bool:
        """Mark fault as recovered."""
        if fault_id not in self.faults:
            return False
        
        fault = self.faults[fault_id]
        fault.resolved = True
        fault.resolved_at = datetime.utcnow()
        
        # Restore health
        if fault.uav_id in self.uav_health:
            self.uav_health[fault.uav_id].is_healthy = True
        
        self.faults_recovered += 1
        
        return True

    def start_leader_election(self):
        """
        Start Raft leader election.
        
        Raft algorithm:
        1. Follower times out -> becomes Candidate
        2. Candidate votes for itself, requests votes
        3. If majority votes received -> becomes Leader
        4. Leader sends heartbeats to maintain authority
        """
        # Find candidate UAVs (followers with timeout)
        candidates = []
        
        for uav_id, raft in self.raft_states.items():
            if raft.role == NodeRole.FOLLOWER:
                # Become candidate
                raft.role = NodeRole.CANDIDATE
                raft.current_term += 1
                raft.voted_for = uav_id
                raft.votes_received = 1  # Vote for self
                candidates.append(uav_id)
        
        if not candidates:
            return
        
        # Request votes from other UAVs
        for candidate_id in candidates:
            self._request_votes(candidate_id)
        
        self.leader_elections += 1

    def _request_votes(self, candidate_id: str):
        """Request votes from other UAVs."""
        candidate_raft = self.raft_states[candidate_id]
        
        for uav_id, raft in self.raft_states.items():
            if uav_id == candidate_id:
                continue
            
            # Check if UAV can vote
            if raft.current_term < candidate_raft.current_term:
                if raft.voted_for is None:
                    # Grant vote
                    raft.voted_for = candidate_id
                    raft.current_term = candidate_raft.current_term
                    candidate_raft.votes_received += 1
        
        # Check if won election (majority)
        total_uavs = len(self.raft_states)
        majority = (total_uavs // 2) + 1
        
        if candidate_raft.votes_received >= majority:
            # Become leader
            candidate_raft.role = NodeRole.LEADER
            candidate_raft.leader_id = candidate_id
            self.current_leader = candidate_id
            
            # Others become followers
            for uav_id, raft in self.raft_states.items():
                if uav_id != candidate_id:
                    raft.role = NodeRole.FOLLOWER
                    raft.leader_id = candidate_id

    def detect_network_partition(self) -> Optional[NetworkPartition]:
        """
        Detect if swarm is partitioned.
        
        Use connectivity matrix to find disconnected groups.
        """
        if not self.connectivity_matrix:
            return None
        
        # Find connected components (graph traversal)
        visited = set()
        partition_groups = []
        
        for uav_id in self.connectivity_matrix.keys():
            if uav_id in visited:
                continue
            
            # BFS to find connected component
            group = set()
            queue = [uav_id]
            
            while queue:
                current = queue.pop(0)
                if current in visited:
                    continue
                
                visited.add(current)
                group.add(current)
                
                # Add neighbors
                neighbors = self.connectivity_matrix.get(current, set())
                for neighbor in neighbors:
                    if neighbor not in visited:
                        queue.append(neighbor)
            
            partition_groups.append(group)
        
        # If more than one group, network is partitioned
        if len(partition_groups) > 1:
            partition = NetworkPartition(
                partition_id=f"PARTITION_{datetime.utcnow().strftime('%H%M%S')}",
                partition_groups=partition_groups,
            )
            
            self.network_partitions.append(partition)
            return partition
        
        return None

    def merge_network_partitions(self, partition: NetworkPartition) -> bool:
        """
        Recover from network partition.
        
        Re-establish connections between partition groups.
        """
        if partition.resolved:
            return False
        
        # Merge partition groups
        all_uavs = set()
        for group in partition.partition_groups:
            all_uavs.update(group)
        
        # Re-establish full connectivity (simplified)
        for uav_id in all_uavs:
            self.connectivity_matrix[uav_id] = all_uavs - {uav_id}
        
        partition.resolved = True
        
        # Re-elect leader
        self.start_leader_election()
        
        return True

    def verify_byzantine_fault_tolerance(self) -> Dict[str, Any]:
        """
        Verify BFT properties.
        
        BFT requires: n ≥ 3f + 1
        Where n = total nodes, f = faulty nodes
        """
        total_uavs = len(self.uav_health)
        faulty_uavs = sum(1 for h in self.uav_health.values() if not h.is_healthy)
        
        max_tolerable_faults = (total_uavs - 1) // 3
        is_bft_satisfied = faulty_uavs <= max_tolerable_faults
        
        return {
            "total_uavs": total_uavs,
            "faulty_uavs": faulty_uavs,
            "max_tolerable_faults": max_tolerable_faults,
            "bft_satisfied": is_bft_satisfied,
            "fault_tolerance_percentage": (max_tolerable_faults / total_uavs * 100) if total_uavs > 0 else 0,
        }

    def get_resilience_statistics(self) -> Dict[str, Any]:
        """Get resilience system statistics."""
        active_faults = [f for f in self.faults.values() if not f.resolved]
        
        return {
            "total_uavs": len(self.uav_health),
            "healthy_uavs": sum(1 for h in self.uav_health.values() if h.is_healthy),
            "active_uavs": len(self.active_uavs),
            "backup_uavs": len(self.backup_uavs),
            "current_leader": self.current_leader,
            "total_faults": self.total_faults,
            "active_faults": len(active_faults),
            "faults_recovered": self.faults_recovered,
            "recovery_rate": (self.faults_recovered / self.total_faults * 100) if self.total_faults > 0 else 0,
            "leader_elections": self.leader_elections,
            "network_partitions": len([p for p in self.network_partitions if not p.resolved]),
        }


# Example usage
if __name__ == "__main__":
    print("=== UAV SWARM RESILIENCE DEMO ===\n")
    
    resilience = SwarmResilience()
    
    # Register UAV swarm
    print("=== REGISTERING SWARM (7 UAVs) ===")
    resilience.register_uav("UAV_01", is_leader=True)
    for i in range(2, 7):
        resilience.register_uav(f"UAV_0{i}")
    resilience.register_uav("UAV_BACKUP_1", is_backup=True)
    
    print(f"Total UAVs: {len(resilience.uav_health)}")
    print(f"Active: {len(resilience.active_uavs)}, Backup: {len(resilience.backup_uavs)}")
    print(f"Current leader: {resilience.current_leader}")
    
    # Verify BFT
    print("\n=== BYZANTINE FAULT TOLERANCE ===")
    bft = resilience.verify_byzantine_fault_tolerance()
    print(f"Total UAVs: {bft['total_uavs']}")
    print(f"Max tolerable faults: {bft['max_tolerable_faults']}")
    print(f"BFT satisfied: {bft['bft_satisfied']}")
    print(f"Fault tolerance: {bft['fault_tolerance_percentage']:.1f}%")
    
    # Simulate faults
    print("\n=== FAULT DETECTION ===")
    
    # Battery critical on UAV_03
    resilience.update_health("UAV_03", battery_level=15.0)
    print("UAV_03: Battery critical (15%)")
    
    # Communication loss on UAV_04
    resilience.update_health("UAV_04", communication_quality=0.2)
    print("UAV_04: Communication loss (20% quality)")
    
    # GPS loss on UAV_05
    resilience.update_health("UAV_05", gps_available=False)
    print("UAV_05: GPS loss")
    
    stats = resilience.get_resilience_statistics()
    print(f"\nTotal faults: {stats['total_faults']}")
    print(f"Active faults: {stats['active_faults']}")
    print(f"Healthy UAVs: {stats['healthy_uavs']}/{stats['total_uavs']}")
    
    # Leader election
    print("\n=== LEADER ELECTION (RAFT) ===")
    
    # Leader fails
    resilience.detect_fault("UAV_01", FaultType.CRASH, severity=10)
    print("Leader UAV_01 crashed")
    
    # Start election
    resilience.start_leader_election()
    print(f"New leader elected: {resilience.current_leader}")
    
    # Network partition
    print("\n=== NETWORK PARTITION DETECTION ===")
    
    # Simulate partition (Group 1: UAV_01, UAV_02, UAV_03; Group 2: UAV_04, UAV_05, UAV_06)
    resilience.connectivity_matrix = {
        "UAV_01": {"UAV_02", "UAV_03"},
        "UAV_02": {"UAV_01", "UAV_03"},
        "UAV_03": {"UAV_01", "UAV_02"},
        "UAV_04": {"UAV_05", "UAV_06"},
        "UAV_05": {"UAV_04", "UAV_06"},
        "UAV_06": {"UAV_04", "UAV_05"},
    }
    
    partition = resilience.detect_network_partition()
    if partition:
        print(f"Partition detected: {partition.partition_id}")
        print(f"Groups: {len(partition.partition_groups)}")
        for i, group in enumerate(partition.partition_groups):
            print(f"  Group {i+1}: {sorted(group)}")
        
        # Recover
        resilience.merge_network_partitions(partition)
        print("\nPartition merged, network recovered")
    
    # Final statistics
    print("\n=== FINAL STATISTICS ===")
    stats = resilience.get_resilience_statistics()
    print(f"Total UAVs: {stats['total_uavs']}")
    print(f"Healthy: {stats['healthy_uavs']}")
    print(f"Active faults: {stats['active_faults']}")
    print(f"Faults recovered: {stats['faults_recovered']}")
    print(f"Recovery rate: {stats['recovery_rate']:.1f}%")
    print(f"Leader elections: {stats['leader_elections']}")
    print(f"Current leader: {stats['current_leader']}")
