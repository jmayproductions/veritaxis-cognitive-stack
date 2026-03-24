"""
MarketplaceLicensingLayer Package
================================

Economic infrastructure for licensing and distributing MaySkull assets,
datasets, pipelines, and modules.

Public API:
    - LicenseEngine: Core license validation and enforcement
    - LicenseVault: Local license storage
    - FingerprintGenerator: Entity fingerprint computation
    - validate_license_or_block: High-level validation API

Example:
    >>> from marketplace_licensing import validate_license_or_block, EntityType
    >>> outcome = validate_license_or_block(
    ...     entity_path=Path("./dataset.json"),
    ...     entity_type=EntityType.DATASET,
    ...     usage_context="local"
    ... )
    >>> if outcome.granted:
    ...     print("License valid")
    ... else:
    ...     print(f"License denied: {outcome.denial_reason}")
"""

from .license_engine import (
    LicenseEngine,
    LicenseVault,
    FingerprintGenerator,
    LicenseToken,
    LicenseType,
    EntityType,
    EntityReference,
    LicenseTerms,
    ValidationResult,
    ValidationOutcome,
    validate_license_or_block,
    LicenseViolationError
)

__version__ = "1.0.0"
__author__ = "MaySkull Marketplace Infrastructure"

__all__ = [
    # Core classes
    "LicenseEngine",
    "LicenseVault",
    "FingerprintGenerator",
    
    # Data models
    "LicenseToken",
    "EntityReference",
    "LicenseTerms",
    "ValidationOutcome",
    
    # Enums
    "LicenseType",
    "EntityType",
    "ValidationResult",
    
    # High-level API
    "validate_license_or_block",
    
    # Exceptions
    "LicenseViolationError",
]

# Module initialization
def initialize():
    """Initialize marketplace licensing system"""
    print(f"MarketplaceLicensingLayer v{__version__}")
    print("Economic infrastructure for MaySkull ecosystem")

# Auto-initialize on import (can be disabled)
# initialize()
