# MaySkull Distribution Core v1.0.0

**Complete AI OS Distribution and Packaging System for MAYSKULL**

## Overview

MaySkullDistributionCore is the official distribution and packaging system for the MAYSKULL AI Operating System. It transforms MAYSKULL from a collection of intelligent cores into:

- An installable AI OS
- A sovereign AI platform
- A distributable AI kernel
- A commercial AI operating system
- A platform-grade AI OS
- A civilization-scale AI infrastructure layer

## Features

### 9 Distribution Types

| Type | Description | Use Case |
|------|-------------|----------|
| **Sovereign** | Air-gapped, offline-first, zero external dependencies | Government, military, high-security |
| **Enterprise** | Compliance-ready, multi-tenant, IAM integration | Large organizations, regulated industries |
| **Developer** | SDK, debug mode, hot reload, mock providers | Development, testing, prototyping |
| **Edge** | Lightweight, low-latency, low-resource | IoT, edge devices, remote locations |
| **Embedded** | Device-integrated, hardware-bound, identity-locked | Hardware products, appliances |
| **API** | Headless, REST/gRPC/GraphQL, service-native | Microservices, API backends |
| **Local** | Desktop-native, workstation-first, offline-capable | Personal AI, workstations |
| **Cloud** | Scalable, elastic, multi-region, Kubernetes-native | Cloud deployments, SaaS |
| **Hybrid** | Local + cloud + edge combined, synchronized | Enterprise with edge, hybrid cloud |

### Package Formats

- **MAYSKULL_PKG** (.msk) - Native MaySkull package format
- **MAYSKULL_ISO** - Bootable ISO images
- **Docker** - Container images
- **OCI** - OCI-compliant images
- **Wheel** - Python wheel packages
- **tar.gz** - Compressed archives
- **ZIP** - ZIP archives
- **Snap** - Snap packages
- **Flatpak** - Flatpak packages
- **MSI** - Windows installers
- **DEB** - Debian packages
- **RPM** - Red Hat packages
- **APK** - Alpine packages
- **Helm** - Kubernetes Helm charts
- **Terraform** - Infrastructure as code
- **Ansible** - Configuration management

### Deployment Targets

- Bare metal servers
- Virtual machines
- Docker containers
- Kubernetes clusters
- AWS (EKS, EC2, Lambda)
- Azure (AKS, VMs)
- Google Cloud (GKE, Compute)
- Edge devices
- Embedded systems
- Desktop workstations
- Air-gapped environments

## Quick Start

### Building a Distribution

```python
from mayskull_distribution_core import (
    SovereignBuilder,
    EnterpriseBuilder,
    CloudBuilder
)

# Build sovereign distribution (air-gapped)
sovereign = SovereignBuilder()
result = sovereign.build_sovereign(
    version="1.0.0",
    codename="Fortress",
    sign=True
)

# Build enterprise distribution (compliance-ready)
enterprise = EnterpriseBuilder()
result = enterprise.build_enterprise(
    version="1.0.0",
    compliance_frameworks=["SOC2", "GDPR"],
    multi_tenant=True
)

# Build cloud distribution (Kubernetes-native)
cloud = CloudBuilder()
result = cloud.build_cloud(
    version="1.0.0",
    auto_scaling=True,
    multi_region=True
)
```

### Package Signing

```python
from mayskull_distribution_core import (
    SignaturePackager,
    KeyType,
    SignatureAlgorithm
)

# Initialize signer
signer = SignaturePackager()

# Generate platform signing key
key = signer.generate_key(
    key_type=KeyType.PLATFORM,
    algorithm=SignatureAlgorithm.RSA_SHA256,
    expires_days=365
)

# Sign a package
signature = signer.sign_package(
    package_id=package_id,
    content=package_bytes,
    manifest=manifest_dict,
    signed_by="platform"
)

# Verify signature
valid, message = signer.verify_signature(
    signature=signature,
    content=package_bytes,
    manifest=manifest_dict
)
```

### Integrity Verification

```python
from mayskull_distribution_core import (
    IntegrityVerifier,
    HashAlgorithm,
    IntegrityLevel
)
from pathlib import Path

# Initialize verifier
verifier = IntegrityVerifier(
    default_algorithm=HashAlgorithm.SHA256,
    verification_level=IntegrityLevel.STRICT
)

# Create manifest for directory
manifest = verifier.create_manifest(
    directory=Path("./dist/mayskull-1.0.0"),
    exclude_patterns=["*.log", "*.tmp"]
)

# Verify directory against manifest
report = verifier.verify_manifest(
    manifest=manifest,
    directory=Path("./dist/mayskull-1.0.0")
)

print(f"Result: {report.result.value}")
print(f"Files checked: {report.files_checked}")
print(f"Files passed: {report.files_passed}")
```

### Version Management

```python
from mayskull_distribution_core import (
    VersionPackager,
    ReleaseChannel,
    VersionBump
)

# Initialize version packager
packager = VersionPackager()

# Parse version
version = packager.parse_version("1.0.0-beta.1")

# Bump version
new_version = packager.bump_version(version, VersionBump.MINOR)
print(new_version)  # 1.1.0

# Create release
release = packager.create_release(
    version=new_version,
    channel=ReleaseChannel.STABLE,
    distro_type="enterprise",
    build_id=build_id,
    artifacts=["mayskull-enterprise-1.1.0.msk"],
    changelog="## 1.1.0\n- New features..."
)

# Calculate upgrade path
path = packager.calculate_upgrade_path(
    from_version=packager.parse_version("1.0.0"),
    to_version=packager.parse_version("2.0.0")
)
```

### Deployment Templates

```python
from mayskull_distribution_core import DeploymentTemplateGenerator

# Initialize generator
generator = DeploymentTemplateGenerator(output_dir="./templates")

# Generate Kubernetes deployment
k8s = generator.generate_kubernetes_deployment(
    name="mayskull-api",
    version="1.0.0",
    replicas=3
)

# Generate Helm chart
helm = generator.generate_helm_chart(
    name="mayskull",
    version="1.0.0",
    app_version="1.0.0"
)

# Generate Terraform for AWS
terraform = generator.generate_terraform_aws(
    name="mayskull-cloud",
    version="1.0.0",
    region="us-east-1"
)

# Generate Ansible playbook
ansible = generator.generate_ansible_playbook(
    name="mayskull-enterprise",
    version="1.0.0"
)

# Generate all templates
all_templates = generator.generate_all_templates(
    name="mayskull",
    version="1.0.0"
)
```

### Installation

```python
from mayskull_distribution_core import InstallerEngine
from pathlib import Path

# Initialize installer
installer = InstallerEngine(
    install_dir="./mayskull",
    backup_dir="./backup"
)

# Install package
record = installer.install(
    package_path=Path("./mayskull-1.0.0.msk"),
    profile="production",
    verify=True
)

# Rollback if needed
if issues_found:
    success = installer.rollback_installation(record.installation_id)
```

## Module Structure

```
mayskull_distribution_core/
├── __init__.py              # Module exports
├── schemas.py               # Type system (enums, dataclasses)
├── config.yaml              # Configuration
├── distro_registry.py       # Central registry
├── distro_builder.py        # Core build orchestrator
├── kernel_packager.py       # Kernel packaging
├── installer_engine.py      # Installation system
├── profile_manager.py       # Deployment profiles
├── preset_library.py        # Pre-configured presets
├── sovereign_builder.py     # Air-gapped builder
├── enterprise_builder.py    # Compliance builder
├── developer_builder.py     # SDK builder
├── edge_builder.py          # Lightweight builder
├── embedded_builder.py      # Device builder
├── api_builder.py           # API-first builder
├── local_builder.py         # Desktop builder
├── cloud_builder.py         # Cloud-native builder
├── hybrid_builder.py        # Hybrid builder
├── deployment_templates.py  # Template generator
├── version_packager.py      # Version management
├── signature_packager.py    # Cryptographic signing
├── integrity_verifier.py    # Integrity verification
└── README.md                # Documentation
```

## Configuration

The module is configured via `config.yaml`:

```yaml
module:
  name: "mayskull_distribution_core"
  version: "1.0.0"

platform:
  name: "MAYSKULL"
  vendor: "MaySkull AI"

distributions:
  sovereign:
    enabled: true
    air_gapped: true
  enterprise:
    enabled: true
    compliance_frameworks: ["SOC2", "GDPR"]
  # ... more distributions

build:
  default_formats: ["mayskull_pkg", "docker"]
  signing:
    enabled: true
    default_algorithm: "RSA-SHA256"

deployment:
  default_target: "container"
  kubernetes:
    min_replicas: 2
    max_replicas: 10
```

## Components

MaySkull distributions include combinations of these core components:

| Component | Category | Description |
|-----------|----------|-------------|
| Core | core | MaySkull kernel and runtime |
| Intelligence | intelligence | ModelIntelligenceCore |
| Cognition | cognition | CognitiveRouter |
| Memory | memory | MemoryCore |
| Identity | identity | PlatformIdentityCore |
| Governance | governance | GovernanceCore |
| Economics | economics | EconomicsCore |
| Agents | agents | AgentSubstrate |
| Learning | learning | LearningCore |
| Observability | observability | Monitoring and metrics |
| Integration | integration | External integrations |

## Compliance Support

Enterprise distributions support:

- **SOC2 Type 1/2** - Security controls and auditing
- **GDPR** - Data protection and privacy
- **CCPA** - California consumer privacy
- **HIPAA** - Healthcare data protection
- **AI Act** - EU AI regulation
- **ISO27001** - Information security
- **FedRAMP** - US government cloud

## License

Proprietary - MaySkull AI

## Support

- Website: https://mayskull.ai
- Email: support@mayskull.ai
- Documentation: https://docs.mayskull.ai
