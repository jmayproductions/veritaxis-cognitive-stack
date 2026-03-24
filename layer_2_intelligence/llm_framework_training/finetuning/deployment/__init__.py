"""
Deployment Strategies for Fine-Tuned Models

Production-safe deployment with:
- Shadow deployment (0% traffic, monitoring only)
- Canary rollout (progressive traffic ramping)
- Traffic splitting with health monitoring
- Automatic rollback triggers
- Human approval hooks
"""

from .shadow import (
    ShadowDeployment, ShadowConfig, ShadowMetrics, ShadowMode, run_shadow_deployment
)
from .canary import (
    CanaryDeployment, CanaryConfig, CanaryPhase, CanaryPhaseStatus, 
    CanaryMetrics, run_canary_deployment
)
from .traffic import (
    TrafficRouter, TrafficSplit, RoutingStrategy, RoutingDecision, GradualRampController
)
from .rollback import (
    RollbackController, RollbackTrigger, RollbackReason, RollbackEvent,
    AutoRollbackMonitor, HealthSnapshot, setup_auto_rollback
)
from .approval import (
    ApprovalController, ApprovalRequest, ApprovalPolicy, ApprovalStatus,
    ApprovalDecisionType, DeploymentGateIntegration, create_approval_cli_handler
)

__all__ = [
    # Shadow deployment
    'ShadowDeployment',
    'ShadowConfig',
    'ShadowMetrics',
    'ShadowMode',
    'run_shadow_deployment',
    
    # Canary deployment
    'CanaryDeployment',
    'CanaryConfig',
    'CanaryPhase',
    'CanaryPhaseStatus',
    'CanaryMetrics',
    'run_canary_deployment',
    
    # Traffic routing
    'TrafficRouter',
    'TrafficSplit',
    'RoutingStrategy',
    'RoutingDecision',
    'GradualRampController',
    
    # Rollback
    'RollbackController',
    'RollbackTrigger',
    'RollbackReason',
    'RollbackEvent',
    'AutoRollbackMonitor',
    'HealthSnapshot',
    'setup_auto_rollback',
    
    # Approval
    'ApprovalController',
    'ApprovalRequest',
    'ApprovalPolicy',
    'ApprovalStatus',
    'ApprovalDecisionType',
    'DeploymentGateIntegration',
    'create_approval_cli_handler',
]
