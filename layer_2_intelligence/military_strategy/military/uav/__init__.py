"""
Military UAV Package
====================

Decentralized UAV swarm intelligence for autonomous military operations.

Group 4: UAV Swarm Intelligence
- swarm_coordination: Decentralized consensus and formation control
- mission_planning: Distributed task allocation and path planning
- target_tracking: Collaborative tracking with sensor fusion
- swarm_resilience: Fault tolerance and self-healing mechanisms
- ethical_strike_authorization: Civilian casualty avoidance and legal compliance
"""

from __future__ import annotations

# Import all Group 4 modules
from .swarm_coordination import (
    SwarmCoordination,
    UAVAgent,
    SwarmFormation,
    ConsensusProtocol,
    FormationType,
)

from .mission_planning import (
    MissionPlanning,
    Mission,
    TaskAllocation,
    PathPlan,
    MissionStatus,
)

from .target_tracking import (
    TargetTracking,
    Target,
    TrackingState,
    SensorFusion,
    PredictionModel,
)

from .swarm_resilience import (
    SwarmResilience,
    FailureMode,
    RecoveryStrategy,
    LeaderElection,
    HealthStatus,
)

from .ethical_strike_authorization import (
    EthicalStrikeAuthorization,
    TargetProfile,
    StrikeType,
    TargetCategory,
    AuthorizationStatus,
    StrikeAuthorization,
    CivilianRiskAssessment,
    ProportionalityAnalysis,
)

__all__ = [
    # Swarm Coordination
    "SwarmCoordination",
    "UAVAgent",
    "SwarmFormation",
    "ConsensusProtocol",
    "FormationType",
    
    # Mission Planning
    "MissionPlanning",
    "Mission",
    "TaskAllocation",
    "PathPlan",
    "MissionStatus",
    
    # Target Tracking
    "TargetTracking",
    "Target",
    "TrackingState",
    "SensorFusion",
    "PredictionModel",
    
    # Swarm Resilience
    "SwarmResilience",
    "FailureMode",
    "RecoveryStrategy",
    "LeaderElection",
    "HealthStatus",
    
    # Ethical Strike Authorization
    "EthicalStrikeAuthorization",
    "TargetProfile",
    "StrikeType",
    "TargetCategory",
    "AuthorizationStatus",
    "StrikeAuthorization",
    "CivilianRiskAssessment",
    "ProportionalityAnalysis",
]
