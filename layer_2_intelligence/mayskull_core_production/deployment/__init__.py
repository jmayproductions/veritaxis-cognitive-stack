"""
MaySkull Deployment Module
==========================

Deployment management including rollback, disaster recovery,
and multi-region support.

Usage:
    from mayskull.deployment import (
        RollbackManager,
        DisasterRecoveryManager,
        get_region_manager
    )
"""

from .rollback import RollbackManager, DeploymentSnapshot
from .disaster_recovery import DisasterRecoveryManager, BackupType, RecoveryObjective
from .multi_region import (
    MultiRegionManager,
    RegionEndpoint,
    Region,
    HealthStatus,
    get_region_manager,
)

__all__ = [
    # Rollback
    "RollbackManager",
    "DeploymentSnapshot",
    # Disaster Recovery
    "DisasterRecoveryManager",
    "BackupType",
    "RecoveryObjective",
    # Multi-Region
    "MultiRegionManager",
    "RegionEndpoint",
    "Region",
    "HealthStatus",
    "get_region_manager",
]
