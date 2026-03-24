"""
MaySkull Preset Library v1.0.0

Pre-configured distribution presets for common deployment scenarios.
Provides ready-to-use configurations for sovereign, enterprise, developer,
edge, embedded, API, local, cloud, and hybrid deployments.
"""

import threading
from datetime import datetime
from typing import Dict, List, Optional, Any
from uuid import UUID, uuid4

from .schemas import (
    DistroPreset, DistroType, ProfileType, DeploymentTarget,
    ComponentCategory, LicenseType
)


class PresetLibrary:
    """
    MaySkull Preset Library
    
    Library of pre-configured distribution presets for various
    deployment scenarios and use cases.
    """
    
    def __init__(self):
        self._lock = threading.RLock()
        self._presets: Dict[UUID, DistroPreset] = {}
        self._presets_by_name: Dict[str, UUID] = {}
        self._presets_by_type: Dict[str, List[UUID]] = {}
        
        # Initialize all built-in presets
        self._init_sovereign_presets()
        self._init_enterprise_presets()
        self._init_developer_presets()
        self._init_edge_presets()
        self._init_embedded_presets()
        self._init_api_presets()
        self._init_local_presets()
        self._init_cloud_presets()
        self._init_hybrid_presets()
    
    # ========================================================================
    # PRESET MANAGEMENT
    # ========================================================================
    
    def get_preset(self, preset_id: UUID) -> Optional[DistroPreset]:
        """Get preset by ID"""
        with self._lock:
            return self._presets.get(preset_id)
    
    def get_preset_by_name(self, name: str) -> Optional[DistroPreset]:
        """Get preset by name"""
        with self._lock:
            preset_id = self._presets_by_name.get(name.lower())
            return self._presets.get(preset_id) if preset_id else None
    
    def list_presets(
        self,
        preset_type: Optional[str] = None,
        distro_type: Optional[DistroType] = None
    ) -> List[DistroPreset]:
        """List presets with optional filtering"""
        with self._lock:
            presets = list(self._presets.values())
            
            if preset_type:
                presets = [p for p in presets if p.preset_type == preset_type]
            
            if distro_type:
                presets = [p for p in presets if p.distro_type == distro_type]
            
            return presets
    
    def get_presets_by_type(self, preset_type: str) -> List[DistroPreset]:
        """Get all presets of a specific type"""
        with self._lock:
            ids = self._presets_by_type.get(preset_type, [])
            return [self._presets[pid] for pid in ids if pid in self._presets]
    
    def register_preset(self, preset: DistroPreset) -> None:
        """Register a custom preset"""
        with self._lock:
            self._presets[preset.preset_id] = preset
            self._presets_by_name[preset.name.lower()] = preset.preset_id
            
            if preset.preset_type not in self._presets_by_type:
                self._presets_by_type[preset.preset_type] = []
            self._presets_by_type[preset.preset_type].append(preset.preset_id)
    
    def _register_preset(
        self,
        name: str,
        preset_type: str,
        description: str,
        distro_type: DistroType,
        profile_type: ProfileType,
        default_components: List[ComponentCategory],
        optional_components: List[ComponentCategory] = None,
        excluded_components: List[ComponentCategory] = None,
        recommended_targets: List[DeploymentTarget] = None,
        min_resources: Dict[str, Any] = None,
        recommended_resources: Dict[str, Any] = None,
        features_enabled: List[str] = None,
        features_disabled: List[str] = None,
        security_level: str = "standard",
        compatible_licenses: List[LicenseType] = None
    ) -> DistroPreset:
        """Internal preset registration"""
        preset = DistroPreset(
            preset_id=uuid4(),
            name=name,
            preset_type=preset_type,
            description=description,
            distro_type=distro_type,
            profile_type=profile_type,
            default_components=default_components,
            optional_components=optional_components or [],
            excluded_components=excluded_components or [],
            recommended_targets=recommended_targets or [DeploymentTarget.CONTAINER],
            min_resources=min_resources or {"cpu": 1, "memory_gb": 2, "storage_gb": 10},
            recommended_resources=recommended_resources or {"cpu": 2, "memory_gb": 4, "storage_gb": 20},
            features_enabled=features_enabled or [],
            features_disabled=features_disabled or [],
            security_level=security_level,
            compatible_licenses=compatible_licenses or [LicenseType.SOVEREIGN],
            created_at=datetime.utcnow()
        )
        
        self.register_preset(preset)
        return preset
    
    # ========================================================================
    # SOVEREIGN PRESETS
    # ========================================================================
    
    def _init_sovereign_presets(self) -> None:
        """Initialize sovereign distribution presets"""
        # Full Sovereign - Complete air-gapped deployment
        self._register_preset(
            name="sovereign-full",
            preset_type="sovereign",
            description="Complete sovereign deployment with all components, fully air-gapped",
            distro_type=DistroType.SOVEREIGN,
            profile_type=ProfileType.FULL,
            default_components=[
                ComponentCategory.CORE,
                ComponentCategory.INTELLIGENCE,
                ComponentCategory.COGNITION,
                ComponentCategory.MEMORY,
                ComponentCategory.GOVERNANCE,
                ComponentCategory.ECONOMICS,
                ComponentCategory.AGENTS,
                ComponentCategory.LEARNING,
                ComponentCategory.IDENTITY,
                ComponentCategory.SECURITY
            ],
            optional_components=[ComponentCategory.OBSERVABILITY],
            recommended_targets=[
                DeploymentTarget.AIR_GAPPED,
                DeploymentTarget.BARE_METAL,
                DeploymentTarget.ON_PREMISES
            ],
            min_resources={"cpu": 4, "memory_gb": 8, "storage_gb": 50},
            recommended_resources={"cpu": 8, "memory_gb": 16, "storage_gb": 100},
            features_enabled=["offline_mode", "local_models", "local_memory", "zero_telemetry"],
            features_disabled=["cloud_sync", "external_apis", "telemetry"],
            security_level="hardened",
            compatible_licenses=[LicenseType.SOVEREIGN, LicenseType.GOVERNMENT]
        )
        
        # Sovereign Minimal - Lightweight air-gapped
        self._register_preset(
            name="sovereign-minimal",
            preset_type="sovereign",
            description="Minimal sovereign deployment for resource-constrained environments",
            distro_type=DistroType.SOVEREIGN,
            profile_type=ProfileType.MINIMAL,
            default_components=[
                ComponentCategory.CORE,
                ComponentCategory.INTELLIGENCE,
                ComponentCategory.MEMORY,
                ComponentCategory.IDENTITY,
                ComponentCategory.SECURITY
            ],
            recommended_targets=[
                DeploymentTarget.AIR_GAPPED,
                DeploymentTarget.EDGE_DEVICE
            ],
            min_resources={"cpu": 2, "memory_gb": 4, "storage_gb": 20},
            recommended_resources={"cpu": 4, "memory_gb": 8, "storage_gb": 50},
            features_enabled=["offline_mode", "lightweight"],
            features_disabled=["cloud_sync", "external_apis"],
            security_level="hardened",
            compatible_licenses=[LicenseType.SOVEREIGN]
        )
    
    # ========================================================================
    # ENTERPRISE PRESETS
    # ========================================================================
    
    def _init_enterprise_presets(self) -> None:
        """Initialize enterprise distribution presets"""
        # Enterprise Standard
        self._register_preset(
            name="enterprise-standard",
            preset_type="enterprise",
            description="Standard enterprise deployment with compliance and audit features",
            distro_type=DistroType.ENTERPRISE,
            profile_type=ProfileType.PRODUCTION,
            default_components=[
                ComponentCategory.CORE,
                ComponentCategory.INTELLIGENCE,
                ComponentCategory.MEMORY,
                ComponentCategory.GOVERNANCE,
                ComponentCategory.ECONOMICS,
                ComponentCategory.IDENTITY,
                ComponentCategory.SECURITY,
                ComponentCategory.OBSERVABILITY
            ],
            optional_components=[
                ComponentCategory.AGENTS,
                ComponentCategory.LEARNING
            ],
            recommended_targets=[
                DeploymentTarget.KUBERNETES,
                DeploymentTarget.CONTAINER,
                DeploymentTarget.ON_PREMISES
            ],
            min_resources={"cpu": 4, "memory_gb": 8, "storage_gb": 50},
            recommended_resources={"cpu": 8, "memory_gb": 16, "storage_gb": 100},
            features_enabled=[
                "audit_logging", "compliance_mode", "multi_tenant",
                "iam_integration", "sso", "rbac"
            ],
            security_level="hardened",
            compatible_licenses=[
                LicenseType.ENTERPRISE,
                LicenseType.GOVERNMENT
            ]
        )
        
        # Enterprise Compliance
        self._register_preset(
            name="enterprise-compliance",
            preset_type="enterprise",
            description="Enterprise deployment with SOC2/GDPR/AI Act compliance",
            distro_type=DistroType.ENTERPRISE,
            profile_type=ProfileType.SECURITY,
            default_components=[
                ComponentCategory.CORE,
                ComponentCategory.INTELLIGENCE,
                ComponentCategory.MEMORY,
                ComponentCategory.GOVERNANCE,
                ComponentCategory.IDENTITY,
                ComponentCategory.SECURITY,
                ComponentCategory.OBSERVABILITY
            ],
            recommended_targets=[
                DeploymentTarget.KUBERNETES,
                DeploymentTarget.ON_PREMISES
            ],
            min_resources={"cpu": 4, "memory_gb": 8, "storage_gb": 100},
            recommended_resources={"cpu": 8, "memory_gb": 16, "storage_gb": 200},
            features_enabled=[
                "audit_logging", "compliance_mode", "data_encryption",
                "access_logging", "data_retention", "gdpr_mode", "ai_act_mode"
            ],
            security_level="paranoid",
            compatible_licenses=[LicenseType.ENTERPRISE, LicenseType.GOVERNMENT]
        )
    
    # ========================================================================
    # DEVELOPER PRESETS
    # ========================================================================
    
    def _init_developer_presets(self) -> None:
        """Initialize developer distribution presets"""
        # Developer Full
        self._register_preset(
            name="developer-full",
            preset_type="developer",
            description="Full developer environment with SDK and all tools",
            distro_type=DistroType.DEVELOPER,
            profile_type=ProfileType.DEVELOPMENT,
            default_components=[
                ComponentCategory.CORE,
                ComponentCategory.INTELLIGENCE,
                ComponentCategory.COGNITION,
                ComponentCategory.MEMORY,
                ComponentCategory.AGENTS,
                ComponentCategory.IDENTITY,
                ComponentCategory.INTEGRATION
            ],
            optional_components=[
                ComponentCategory.GOVERNANCE,
                ComponentCategory.ECONOMICS,
                ComponentCategory.LEARNING
            ],
            recommended_targets=[
                DeploymentTarget.DESKTOP,
                DeploymentTarget.LAPTOP,
                DeploymentTarget.CONTAINER
            ],
            min_resources={"cpu": 2, "memory_gb": 4, "storage_gb": 20},
            recommended_resources={"cpu": 4, "memory_gb": 8, "storage_gb": 50},
            features_enabled=[
                "debug_mode", "hot_reload", "dev_tools", "api_explorer",
                "test_harness", "mock_providers"
            ],
            security_level="minimal",
            compatible_licenses=[
                LicenseType.DEVELOPER,
                LicenseType.COMMUNITY,
                LicenseType.ACADEMIC
            ]
        )
        
        # Developer API
        self._register_preset(
            name="developer-api",
            preset_type="developer",
            description="Developer environment focused on API development",
            distro_type=DistroType.DEVELOPER,
            profile_type=ProfileType.DEVELOPMENT,
            default_components=[
                ComponentCategory.CORE,
                ComponentCategory.INTELLIGENCE,
                ComponentCategory.IDENTITY,
                ComponentCategory.INTEGRATION
            ],
            recommended_targets=[
                DeploymentTarget.DESKTOP,
                DeploymentTarget.CONTAINER
            ],
            min_resources={"cpu": 2, "memory_gb": 2, "storage_gb": 10},
            recommended_resources={"cpu": 4, "memory_gb": 4, "storage_gb": 20},
            features_enabled=[
                "debug_mode", "api_explorer", "swagger_ui", "mock_providers"
            ],
            security_level="minimal",
            compatible_licenses=[LicenseType.DEVELOPER, LicenseType.COMMUNITY]
        )
    
    # ========================================================================
    # EDGE PRESETS
    # ========================================================================
    
    def _init_edge_presets(self) -> None:
        """Initialize edge distribution presets"""
        # Edge Standard
        self._register_preset(
            name="edge-standard",
            preset_type="edge",
            description="Standard edge deployment with offline capabilities",
            distro_type=DistroType.EDGE,
            profile_type=ProfileType.MINIMAL,
            default_components=[
                ComponentCategory.CORE,
                ComponentCategory.INTELLIGENCE,
                ComponentCategory.MEMORY,
                ComponentCategory.IDENTITY
            ],
            optional_components=[ComponentCategory.GOVERNANCE],
            recommended_targets=[
                DeploymentTarget.EDGE_DEVICE,
                DeploymentTarget.CONTAINER
            ],
            min_resources={"cpu": 1, "memory_gb": 1, "storage_gb": 5},
            recommended_resources={"cpu": 2, "memory_gb": 2, "storage_gb": 10},
            features_enabled=[
                "lightweight", "offline_capable", "low_latency",
                "local_inference"
            ],
            security_level="standard",
            compatible_licenses=[LicenseType.ENTERPRISE, LicenseType.OEM]
        )
        
        # Edge Ultra-Light
        self._register_preset(
            name="edge-ultralight",
            preset_type="edge",
            description="Ultra-lightweight edge deployment for constrained devices",
            distro_type=DistroType.EDGE,
            profile_type=ProfileType.MINIMAL,
            default_components=[
                ComponentCategory.CORE,
                ComponentCategory.INTELLIGENCE,
                ComponentCategory.IDENTITY
            ],
            recommended_targets=[DeploymentTarget.EDGE_DEVICE],
            min_resources={"cpu": 1, "memory_gb": 0.5, "storage_gb": 2},
            recommended_resources={"cpu": 1, "memory_gb": 1, "storage_gb": 5},
            features_enabled=["ultra_lightweight", "minimal_memory"],
            features_disabled=["full_memory", "learning"],
            security_level="standard",
            compatible_licenses=[LicenseType.OEM]
        )
    
    # ========================================================================
    # EMBEDDED PRESETS
    # ========================================================================
    
    def _init_embedded_presets(self) -> None:
        """Initialize embedded distribution presets"""
        # Embedded Standard
        self._register_preset(
            name="embedded-standard",
            preset_type="embedded",
            description="Standard embedded deployment for device integration",
            distro_type=DistroType.EMBEDDED,
            profile_type=ProfileType.MINIMAL,
            default_components=[
                ComponentCategory.CORE,
                ComponentCategory.INTELLIGENCE,
                ComponentCategory.IDENTITY
            ],
            recommended_targets=[DeploymentTarget.EMBEDDED_SYSTEM],
            min_resources={"cpu": 1, "memory_gb": 0.25, "storage_gb": 1},
            recommended_resources={"cpu": 1, "memory_gb": 0.5, "storage_gb": 2},
            features_enabled=[
                "hardware_bound", "identity_locked", "minimal_footprint"
            ],
            features_disabled=["hot_reload", "debug_mode"],
            security_level="hardened",
            compatible_licenses=[LicenseType.OEM]
        )
    
    # ========================================================================
    # API PRESETS
    # ========================================================================
    
    def _init_api_presets(self) -> None:
        """Initialize API distribution presets"""
        # API Standard
        self._register_preset(
            name="api-standard",
            preset_type="api",
            description="Standard API-first headless deployment",
            distro_type=DistroType.API,
            profile_type=ProfileType.STANDARD,
            default_components=[
                ComponentCategory.CORE,
                ComponentCategory.INTELLIGENCE,
                ComponentCategory.COGNITION,
                ComponentCategory.IDENTITY,
                ComponentCategory.INTEGRATION
            ],
            optional_components=[ComponentCategory.MEMORY],
            recommended_targets=[
                DeploymentTarget.CONTAINER,
                DeploymentTarget.KUBERNETES
            ],
            min_resources={"cpu": 2, "memory_gb": 2, "storage_gb": 10},
            recommended_resources={"cpu": 4, "memory_gb": 4, "storage_gb": 20},
            features_enabled=[
                "api_mode", "headless", "service_native", "rest_api", "grpc"
            ],
            security_level="standard",
            compatible_licenses=[
                LicenseType.ENTERPRISE,
                LicenseType.PROFESSIONAL
            ]
        )
        
        # API High-Performance
        self._register_preset(
            name="api-performance",
            preset_type="api",
            description="High-performance API deployment for heavy workloads",
            distro_type=DistroType.API,
            profile_type=ProfileType.PERFORMANCE,
            default_components=[
                ComponentCategory.CORE,
                ComponentCategory.INTELLIGENCE,
                ComponentCategory.IDENTITY,
                ComponentCategory.INTEGRATION
            ],
            recommended_targets=[
                DeploymentTarget.KUBERNETES,
                DeploymentTarget.BARE_METAL
            ],
            min_resources={"cpu": 4, "memory_gb": 8, "storage_gb": 20},
            recommended_resources={"cpu": 8, "memory_gb": 16, "storage_gb": 50, "gpu": 1},
            features_enabled=[
                "api_mode", "high_throughput", "connection_pooling", "caching"
            ],
            security_level="standard",
            compatible_licenses=[LicenseType.ENTERPRISE]
        )
    
    # ========================================================================
    # LOCAL PRESETS
    # ========================================================================
    
    def _init_local_presets(self) -> None:
        """Initialize local-first distribution presets"""
        # Local Desktop
        self._register_preset(
            name="local-desktop",
            preset_type="local",
            description="Desktop-native local-first deployment",
            distro_type=DistroType.LOCAL,
            profile_type=ProfileType.STANDARD,
            default_components=[
                ComponentCategory.CORE,
                ComponentCategory.INTELLIGENCE,
                ComponentCategory.COGNITION,
                ComponentCategory.MEMORY,
                ComponentCategory.AGENTS,
                ComponentCategory.LEARNING,
                ComponentCategory.IDENTITY
            ],
            optional_components=[ComponentCategory.GOVERNANCE],
            recommended_targets=[
                DeploymentTarget.DESKTOP,
                DeploymentTarget.LAPTOP
            ],
            min_resources={"cpu": 2, "memory_gb": 4, "storage_gb": 20},
            recommended_resources={"cpu": 4, "memory_gb": 8, "storage_gb": 50},
            features_enabled=[
                "local_mode", "desktop_integration", "local_memory",
                "local_agents", "local_learning"
            ],
            security_level="standard",
            compatible_licenses=[
                LicenseType.PROFESSIONAL,
                LicenseType.DEVELOPER,
                LicenseType.COMMUNITY
            ]
        )
        
        # Local Workstation
        self._register_preset(
            name="local-workstation",
            preset_type="local",
            description="High-performance local workstation deployment",
            distro_type=DistroType.LOCAL,
            profile_type=ProfileType.PERFORMANCE,
            default_components=[
                ComponentCategory.CORE,
                ComponentCategory.INTELLIGENCE,
                ComponentCategory.COGNITION,
                ComponentCategory.MEMORY,
                ComponentCategory.AGENTS,
                ComponentCategory.LEARNING,
                ComponentCategory.IDENTITY,
                ComponentCategory.GOVERNANCE
            ],
            recommended_targets=[DeploymentTarget.DESKTOP],
            min_resources={"cpu": 4, "memory_gb": 8, "storage_gb": 50},
            recommended_resources={"cpu": 8, "memory_gb": 32, "storage_gb": 200, "gpu": 1},
            features_enabled=[
                "local_mode", "gpu_acceleration", "large_models", "fast_inference"
            ],
            security_level="standard",
            compatible_licenses=[LicenseType.PROFESSIONAL, LicenseType.ENTERPRISE]
        )
    
    # ========================================================================
    # CLOUD PRESETS
    # ========================================================================
    
    def _init_cloud_presets(self) -> None:
        """Initialize cloud distribution presets"""
        # Cloud Standard
        self._register_preset(
            name="cloud-standard",
            preset_type="cloud",
            description="Standard scalable cloud deployment",
            distro_type=DistroType.CLOUD,
            profile_type=ProfileType.PRODUCTION,
            default_components=[
                ComponentCategory.CORE,
                ComponentCategory.INTELLIGENCE,
                ComponentCategory.COGNITION,
                ComponentCategory.MEMORY,
                ComponentCategory.ECONOMICS,
                ComponentCategory.IDENTITY,
                ComponentCategory.OBSERVABILITY
            ],
            optional_components=[
                ComponentCategory.AGENTS,
                ComponentCategory.LEARNING
            ],
            recommended_targets=[
                DeploymentTarget.KUBERNETES,
                DeploymentTarget.AWS,
                DeploymentTarget.AZURE,
                DeploymentTarget.GCP
            ],
            min_resources={"cpu": 2, "memory_gb": 4, "storage_gb": 20},
            recommended_resources={"cpu": 4, "memory_gb": 8, "storage_gb": 50},
            features_enabled=[
                "distributed_mode", "auto_scaling", "multi_region", "load_balancing"
            ],
            security_level="standard",
            compatible_licenses=[LicenseType.ENTERPRISE, LicenseType.PROFESSIONAL]
        )
        
        # Cloud Enterprise
        self._register_preset(
            name="cloud-enterprise",
            preset_type="cloud",
            description="Enterprise-grade cloud deployment with full features",
            distro_type=DistroType.CLOUD,
            profile_type=ProfileType.FULL,
            default_components=[
                ComponentCategory.CORE,
                ComponentCategory.INTELLIGENCE,
                ComponentCategory.COGNITION,
                ComponentCategory.MEMORY,
                ComponentCategory.GOVERNANCE,
                ComponentCategory.ECONOMICS,
                ComponentCategory.AGENTS,
                ComponentCategory.LEARNING,
                ComponentCategory.IDENTITY,
                ComponentCategory.SECURITY,
                ComponentCategory.OBSERVABILITY
            ],
            recommended_targets=[
                DeploymentTarget.KUBERNETES,
                DeploymentTarget.AWS,
                DeploymentTarget.AZURE,
                DeploymentTarget.GCP
            ],
            min_resources={"cpu": 4, "memory_gb": 8, "storage_gb": 50},
            recommended_resources={"cpu": 8, "memory_gb": 16, "storage_gb": 100},
            features_enabled=[
                "distributed_mode", "auto_scaling", "multi_region",
                "disaster_recovery", "backup", "compliance_mode"
            ],
            security_level="hardened",
            compatible_licenses=[LicenseType.ENTERPRISE]
        )
    
    # ========================================================================
    # HYBRID PRESETS
    # ========================================================================
    
    def _init_hybrid_presets(self) -> None:
        """Initialize hybrid distribution presets"""
        # Hybrid Standard
        self._register_preset(
            name="hybrid-standard",
            preset_type="hybrid",
            description="Standard hybrid deployment (local + cloud + edge)",
            distro_type=DistroType.HYBRID,
            profile_type=ProfileType.FULL,
            default_components=[
                ComponentCategory.CORE,
                ComponentCategory.INTELLIGENCE,
                ComponentCategory.COGNITION,
                ComponentCategory.MEMORY,
                ComponentCategory.AGENTS,
                ComponentCategory.LEARNING,
                ComponentCategory.IDENTITY,
                ComponentCategory.OBSERVABILITY
            ],
            optional_components=[
                ComponentCategory.GOVERNANCE,
                ComponentCategory.ECONOMICS
            ],
            recommended_targets=[
                DeploymentTarget.KUBERNETES,
                DeploymentTarget.CONTAINER,
                DeploymentTarget.EDGE_DEVICE,
                DeploymentTarget.DESKTOP
            ],
            min_resources={"cpu": 2, "memory_gb": 4, "storage_gb": 20},
            recommended_resources={"cpu": 4, "memory_gb": 8, "storage_gb": 50},
            features_enabled=[
                "hybrid_mode", "edge_sync", "cloud_backup", "offline_capable",
                "sync_on_connect"
            ],
            security_level="standard",
            compatible_licenses=[LicenseType.ENTERPRISE, LicenseType.PROFESSIONAL]
        )
        
        # Hybrid Enterprise
        self._register_preset(
            name="hybrid-enterprise",
            preset_type="hybrid",
            description="Enterprise hybrid deployment with full capabilities",
            distro_type=DistroType.HYBRID,
            profile_type=ProfileType.FULL,
            default_components=[
                ComponentCategory.CORE,
                ComponentCategory.INTELLIGENCE,
                ComponentCategory.COGNITION,
                ComponentCategory.MEMORY,
                ComponentCategory.GOVERNANCE,
                ComponentCategory.ECONOMICS,
                ComponentCategory.AGENTS,
                ComponentCategory.LEARNING,
                ComponentCategory.IDENTITY,
                ComponentCategory.SECURITY,
                ComponentCategory.OBSERVABILITY
            ],
            recommended_targets=[
                DeploymentTarget.KUBERNETES,
                DeploymentTarget.ON_PREMISES,
                DeploymentTarget.EDGE_DEVICE
            ],
            min_resources={"cpu": 4, "memory_gb": 8, "storage_gb": 50},
            recommended_resources={"cpu": 8, "memory_gb": 16, "storage_gb": 100},
            features_enabled=[
                "hybrid_mode", "edge_sync", "cloud_backup", "multi_region",
                "compliance_mode", "audit_logging"
            ],
            security_level="hardened",
            compatible_licenses=[LicenseType.ENTERPRISE]
        )
