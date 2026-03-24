"""
MaySkull Enterprise Builder v1.0.0

Specialized builder for enterprise distributions with compliance,
audit, multi-tenant, and IAM integration capabilities.
"""

from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any
from uuid import UUID, uuid4

from .schemas import (
    DistroType, DistroManifest, BuildConfiguration, BuildResult,
    PackageFormat, DeploymentTarget, ComponentCategory,
    ProfileType, LicenseType, SignatureLevel
)
from .distro_builder import DistroBuilder


class EnterpriseBuilder(DistroBuilder):
    """
    MaySkull Enterprise Distribution Builder
    
    Builds enterprise-ready distributions with:
    - SOC2/GDPR/AI Act compliance
    - Audit logging and trails
    - Multi-tenant architecture
    - IAM integration (SAML, OIDC)
    - Monitoring and observability hooks
    """
    
    # Enterprise-required components
    REQUIRED_COMPONENTS = [
        ComponentCategory.CORE,
        ComponentCategory.INTELLIGENCE,
        ComponentCategory.MEMORY,
        ComponentCategory.GOVERNANCE,
        ComponentCategory.IDENTITY,
        ComponentCategory.SECURITY,
        ComponentCategory.OBSERVABILITY
    ]
    
    # Compliance frameworks supported
    COMPLIANCE_FRAMEWORKS = [
        "soc2_type1",
        "soc2_type2",
        "gdpr",
        "ccpa",
        "hipaa",
        "ai_act",
        "iso27001",
        "fedramp"
    ]
    
    def __init__(
        self,
        output_dir: str = "./dist/enterprise",
        signing_key: Optional[str] = None,
        compliance_config_path: Optional[str] = None
    ):
        super().__init__(output_dir=output_dir, signing_key=signing_key)
        self.compliance_config_path = Path(compliance_config_path) if compliance_config_path else None
    
    def build_enterprise(
        self,
        version: str = "1.0.0",
        codename: str = "Enterprise",
        compliance_frameworks: Optional[List[str]] = None,
        multi_tenant: bool = True,
        iam_integration: bool = True,
        audit_logging: bool = True,
        include_economics: bool = True,
        include_agents: bool = True,
        sign: bool = True,
        metadata: Optional[Dict[str, Any]] = None
    ) -> BuildResult:
        """Build enterprise distribution"""
        # Configure components
        components = list(self.REQUIRED_COMPONENTS)
        
        if include_economics:
            components.append(ComponentCategory.ECONOMICS)
        if include_agents:
            components.append(ComponentCategory.AGENTS)
        
        # Create enterprise-specific configuration
        config = BuildConfiguration(
            build_id=uuid4(),
            distro_type=DistroType.ENTERPRISE,
            profile=ProfileType.PRODUCTION,
            version=version,
            include_components=components,
            output_formats=[
                PackageFormat.MAYSKULL_PKG,
                PackageFormat.DOCKER,
                PackageFormat.HELM
            ],
            target_platforms=[
                DeploymentTarget.KUBERNETES,
                DeploymentTarget.CONTAINER,
                DeploymentTarget.ON_PREMISES,
                DeploymentTarget.VM
            ],
            sign=sign,
            verify=True,
            build_env={
                "MAYSKULL_ENTERPRISE": "true",
                "MAYSKULL_AUDIT_MODE": str(audit_logging).lower(),
                "MAYSKULL_MULTI_TENANT": str(multi_tenant).lower(),
                "MAYSKULL_COMPLIANCE_MODE": "true"
            },
            metadata={
                "codename": codename,
                "compliance_frameworks": compliance_frameworks or ["soc2_type2", "gdpr"],
                "multi_tenant": multi_tenant,
                "iam_integration": iam_integration,
                "audit_logging": audit_logging,
                **(metadata or {})
            }
        )
        
        # Add enterprise-specific hooks
        self.add_pre_build_hook(self._enterprise_pre_build)
        self.add_post_build_hook(self._enterprise_post_build)
        
        if audit_logging:
            self.add_component_hook(
                ComponentCategory.GOVERNANCE,
                self._configure_audit_logging
            )
        
        if iam_integration:
            self.add_component_hook(
                ComponentCategory.IDENTITY,
                self._configure_iam_integration
            )
        
        # Execute build
        return self.build(config)
    
    def _enterprise_pre_build(
        self,
        config: BuildConfiguration,
        result: BuildResult
    ) -> None:
        """Enterprise pre-build hook"""
        result.metadata["enterprise_build"] = True
        result.metadata["compliance_ready"] = True
    
    def _enterprise_post_build(
        self,
        config: BuildConfiguration,
        result: BuildResult
    ) -> None:
        """Enterprise post-build hook"""
        if result.success:
            # Generate compliance report
            result.metadata["compliance_report"] = self._generate_compliance_report(config)
    
    def _configure_audit_logging(
        self,
        component: ComponentCategory,
        config: BuildConfiguration,
        component_dir: Path
    ) -> None:
        """Configure audit logging for governance component"""
        import json
        
        audit_config = {
            "audit_logging": {
                "enabled": True,
                "log_all_actions": True,
                "log_data_access": True,
                "log_model_calls": True,
                "retention_days": 365,
                "encryption": True,
                "tamper_proof": True
            }
        }
        
        config_file = component_dir / "audit_config.json"
        with open(config_file, "w") as f:
            json.dump(audit_config, f, indent=2)
    
    def _configure_iam_integration(
        self,
        component: ComponentCategory,
        config: BuildConfiguration,
        component_dir: Path
    ) -> None:
        """Configure IAM integration for identity component"""
        import json
        
        iam_config = {
            "iam": {
                "saml": {"enabled": True},
                "oidc": {"enabled": True},
                "ldap": {"enabled": True},
                "rbac": {"enabled": True},
                "mfa": {"required": True}
            }
        }
        
        config_file = component_dir / "iam_config.json"
        with open(config_file, "w") as f:
            json.dump(iam_config, f, indent=2)
    
    def _generate_compliance_report(
        self,
        config: BuildConfiguration
    ) -> Dict[str, Any]:
        """Generate compliance status report"""
        frameworks = config.metadata.get("compliance_frameworks", [])
        
        report = {
            "generated_at": datetime.utcnow().isoformat(),
            "version": config.version,
            "frameworks": {}
        }
        
        for framework in frameworks:
            report["frameworks"][framework] = {
                "status": "ready",
                "controls_implemented": self._get_controls_for_framework(framework),
                "requires_review": False
            }
        
        return report
    
    def _get_controls_for_framework(self, framework: str) -> List[str]:
        """Get implemented controls for compliance framework"""
        controls = {
            "soc2_type1": [
                "access_control", "audit_logging", "encryption",
                "incident_response", "risk_assessment"
            ],
            "soc2_type2": [
                "access_control", "audit_logging", "encryption",
                "incident_response", "risk_assessment", "continuous_monitoring"
            ],
            "gdpr": [
                "data_protection", "consent_management", "data_portability",
                "right_to_erasure", "privacy_by_design", "dpia"
            ],
            "hipaa": [
                "phi_protection", "access_control", "audit_logging",
                "encryption", "integrity_controls"
            ],
            "ai_act": [
                "transparency", "human_oversight", "risk_management",
                "data_governance", "technical_documentation"
            ]
        }
        return controls.get(framework, [])
    
    def create_enterprise_manifest(
        self,
        version: str,
        codename: str = "Enterprise",
        compliance_frameworks: Optional[List[str]] = None
    ) -> DistroManifest:
        """Create enterprise distribution manifest"""
        return DistroManifest(
            distro_id=uuid4(),
            name="mayskull-enterprise",
            distro_type=DistroType.ENTERPRISE,
            version=version,
            codename=codename,
            description="MaySkull Enterprise Distribution - Compliance-ready AI OS",
            components=self.REQUIRED_COMPONENTS + [ComponentCategory.ECONOMICS, ComponentCategory.AGENTS],
            supported_targets=[
                DeploymentTarget.KUBERNETES,
                DeploymentTarget.CONTAINER,
                DeploymentTarget.ON_PREMISES,
                DeploymentTarget.VM
            ],
            default_target=DeploymentTarget.KUBERNETES,
            min_memory_gb=8.0,
            min_storage_gb=50.0,
            min_cpu_cores=4,
            gpu_required=False,
            network_required=True,
            license_type=LicenseType.ENTERPRISE,
            signature_level=SignatureLevel.MAYSKULL_ROOT,
            created_at=datetime.utcnow(),
            metadata={
                "compliance_frameworks": compliance_frameworks or ["soc2_type2", "gdpr"],
                "multi_tenant": True,
                "iam_integration": True,
                "audit_logging": True,
                "enterprise_support": True
            }
        )
    
    def verify_enterprise_compliance(
        self,
        manifest: DistroManifest,
        framework: str
    ) -> Dict[str, Any]:
        """Verify enterprise compliance for specific framework"""
        result = {
            "framework": framework,
            "compliant": True,
            "checks": [],
            "failures": [],
            "recommendations": []
        }
        
        # Check required components
        for component in self.REQUIRED_COMPONENTS:
            if component in manifest.components:
                result["checks"].append(f"Component {component.value}: PASS")
            else:
                result["compliant"] = False
                result["failures"].append(f"Missing component: {component.value}")
        
        # Framework-specific checks
        if framework in ["gdpr", "ccpa"]:
            if ComponentCategory.GOVERNANCE not in manifest.components:
                result["failures"].append("GDPR requires Governance component")
                result["compliant"] = False
        
        if framework in ["soc2_type2", "iso27001"]:
            if ComponentCategory.OBSERVABILITY not in manifest.components:
                result["failures"].append("SOC2 Type 2 requires Observability component")
                result["compliant"] = False
        
        # Check signature
        if manifest.signature_level == SignatureLevel.UNSIGNED:
            result["recommendations"].append("Sign distribution for production use")
        
        return result
