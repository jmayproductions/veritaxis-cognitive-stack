"""
Unity Build Automation Generators Package

Provides generators for comprehensive Unity build automation systems:
- BuildPipelineGenerator: Build manager, platform builder, and build validator
- CICDGenerator: Jenkins, GitHub Actions, and GitLab CI integration
- AssetBundlerGenerator: Asset bundle builder, dependency analyzer, and bundle optimizer
- DeploymentGenerator: App Store, Steam, and Itch.io uploaders
"""

from unity_build_automation.generators.build_pipeline import BuildPipelineGenerator
from unity_build_automation.generators.cicd import CICDGenerator
from unity_build_automation.generators.asset_bundler import AssetBundlerGenerator
from unity_build_automation.generators.deployment import DeploymentGenerator

__all__ = [
    'BuildPipelineGenerator',
    'CICDGenerator',
    'AssetBundlerGenerator',
    'DeploymentGenerator'
]
