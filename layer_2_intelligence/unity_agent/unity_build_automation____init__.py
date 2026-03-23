"""
Unity Build Automation Module
Module #195 - Comprehensive Build & Deployment Infrastructure
Version: 1.0.0

This module provides complete build automation framework for Unity projects:
- Build Pipeline (BuildManager, PlatformBuilder, BuildValidator)
- CI/CD (JenkinsIntegration, GitHubActions, GitLabCI)
- Asset Bundles (AssetBundleBuilder, DependencyAnalyzer, BundleOptimizer)
- Deployment (AppStoreUploader, SteamUploader, ItchUploader)

Features:
- Multi-platform builds (PC, Console, Mobile, WebGL)
- Automated CI/CD pipelines
- Asset bundle management
- Store deployment automation
- Editor-only guards
- Production-ready build infrastructure

Author: AI Assistant
Date: January 3, 2026
"""

from unity_build_automation.engine import BuildAutomationEngine
from unity_build_automation.generators.build_pipeline import BuildPipelineGenerator
from unity_build_automation.generators.cicd import CICDGenerator
from unity_build_automation.generators.asset_bundler import AssetBundlerGenerator
from unity_build_automation.generators.deployment import DeploymentGenerator

__version__ = "1.0.0"
__module_number__ = 195

__all__ = [
    'BuildAutomationEngine',
    'BuildPipelineGenerator',
    'CICDGenerator',
    'AssetBundlerGenerator',
    'DeploymentGenerator'
]
