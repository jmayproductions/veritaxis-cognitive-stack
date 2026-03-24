"""
Security module for LLM Framework.

Provides secrets management, encryption, authentication, prompt injection detection,
and comprehensive security utilities for enterprise LLM applications.
"""

from .secrets import (
    SecretsProvider,
    SecretsManager,
    EnvironmentSecretsProvider,
    DotEnvSecretsProvider,
    AWSSecretsManagerProvider,
    HashiCorpVaultProvider,
    get_secrets_manager,
    set_default_secrets_manager,
    get_secret,
    get_api_key,
)

# Prompt Injection Detection (OWASP LLM Top 10 - LLM01)
from .prompt_injection import (
    PromptInjectionDetector,
    DetectorConfig,
    DetectionResult,
    ThreatLevel,
    InjectionType,
    is_prompt_injection,
    create_injection_middleware,
)

__all__ = [
    "SecretsProvider",
    "SecretsManager",
    "EnvironmentSecretsProvider",
    "DotEnvSecretsProvider",
    "AWSSecretsManagerProvider",
    "HashiCorpVaultProvider",
    "get_secrets_manager",
    "set_default_secrets_manager",
    "get_secret",
    "get_api_key",
    # Prompt Injection Detection
    "PromptInjectionDetector",
    "DetectorConfig",
    "DetectionResult",
    "ThreatLevel",
    "InjectionType",
    "is_prompt_injection",
    "create_injection_middleware",
]

__version__ = "7.1.0"
