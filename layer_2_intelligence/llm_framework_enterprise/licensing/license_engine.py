"""
MarketplaceLicensingLayer - License Engine
=========================================

Core cryptographic license validation, token generation, and enforcement.

Author: MaySkull Marketplace Infrastructure
Version: 1.0.0
"""

import hashlib
import jwt
import uuid
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, field
from enum import Enum
import json
import secrets


class LicenseType(Enum):
    """Supported license types"""
    OPEN_PUBLIC = "OPEN_PUBLIC"
    OPEN_ATTRIBUTION = "OPEN_ATTRIBUTION"
    COMMERCIAL_STANDARD = "COMMERCIAL_STANDARD"
    COMMERCIAL_PER_SEAT = "COMMERCIAL_PER_SEAT"
    COMMERCIAL_PER_PROJECT = "COMMERCIAL_PER_PROJECT"
    COMMERCIAL_PER_BUILD = "COMMERCIAL_PER_BUILD"
    SUBSCRIPTION_MONTHLY = "SUBSCRIPTION_MONTHLY"
    SUBSCRIPTION_ANNUAL = "SUBSCRIPTION_ANNUAL"
    ENTERPRISE_SITE = "ENTERPRISE_SITE"
    ENTERPRISE_GLOBAL = "ENTERPRISE_GLOBAL"
    NON_COMMERCIAL = "NON_COMMERCIAL"
    EVALUATION = "EVALUATION"
    INTERNAL_ONLY = "INTERNAL_ONLY"


class EntityType(Enum):
    """Entity types that can be licensed"""
    ASSET = "ASSET"
    DATASET = "DATASET"
    PIPELINE = "PIPELINE"
    MODULE = "MODULE"


class ValidationResult(Enum):
    """License validation outcomes"""
    GRANTED = "GRANTED"
    DENIED_NO_LICENSE = "DENIED_NO_LICENSE"
    DENIED_EXPIRED = "DENIED_EXPIRED"
    DENIED_REVOKED = "DENIED_REVOKED"
    DENIED_FINGERPRINT_MISMATCH = "DENIED_FINGERPRINT_MISMATCH"
    DENIED_USAGE_LIMIT = "DENIED_USAGE_LIMIT"
    DENIED_RESTRICTION = "DENIED_RESTRICTION"
    GRACE_PERIOD = "GRACE_PERIOD"


@dataclass
class EntityReference:
    """Reference to a licensed entity"""
    entity_type: EntityType
    entity_id: str
    fingerprint: str  # SHA-256 hash
    version: str
    
    def to_dict(self) -> Dict:
        return {
            "type": self.entity_type.value,
            "entity_id": self.entity_id,
            "fingerprint": self.fingerprint,
            "version": self.version
        }


@dataclass
class LicenseTerms:
    """License terms and restrictions"""
    commercial_use: bool = False
    modification_allowed: bool = False
    redistribution_allowed: bool = False
    attribution_required: bool = False
    source_disclosure_required: bool = False
    
    # Usage restrictions
    max_projects: Optional[int] = None
    max_builds: Optional[int] = None
    max_users: Optional[int] = None
    geographic_restrictions: List[str] = field(default_factory=list)
    industry_restrictions: List[str] = field(default_factory=list)
    
    # Technical restrictions
    watermark_required: bool = False
    drm_required: bool = False
    offline_allowed: bool = True
    ci_cd_allowed: bool = True
    
    def to_dict(self) -> Dict:
        return {
            "commercial_use": self.commercial_use,
            "modification_allowed": self.modification_allowed,
            "redistribution_allowed": self.redistribution_allowed,
            "attribution_required": self.attribution_required,
            "source_disclosure_required": self.source_disclosure_required,
            "usage_restrictions": {
                "max_projects": self.max_projects,
                "max_builds": self.max_builds,
                "max_users": self.max_users,
                "geographic_restrictions": self.geographic_restrictions,
                "industry_restrictions": self.industry_restrictions
            },
            "technical_restrictions": {
                "watermark_required": self.watermark_required,
                "drm_required": self.drm_required,
                "offline_allowed": self.offline_allowed,
                "ci_cd_allowed": self.ci_cd_allowed
            }
        }


@dataclass
class LicenseToken:
    """Cryptographic license token"""
    license_id: str
    license_type: LicenseType
    entity: EntityReference
    terms: LicenseTerms
    
    # Parties
    licensor_id: str
    licensor_name: str
    licensee_id: str
    attribution_text: Optional[str] = None
    licensee_organization: Optional[str] = None
    
    # Validity
    issued_at: datetime = field(default_factory=datetime.utcnow)
    expires_at: Optional[datetime] = None
    revocable: bool = True
    transferable: bool = False
    
    # Cryptographic
    token_jwt: Optional[str] = None
    signature: Optional[str] = None
    public_key_id: str = "pubkey_mayskull_2026"
    
    # Tracking
    usage_count: int = 0
    last_validated: Optional[datetime] = None
    
    def is_expired(self) -> bool:
        """Check if license is expired"""
        if self.expires_at is None:
            return False
        return datetime.utcnow() > self.expires_at
    
    def to_dict(self) -> Dict:
        return {
            "license_id": self.license_id,
            "license_type": self.license_type.value,
            "version": "1.0.0",
            "issued_at": self.issued_at.isoformat() + "Z",
            "entity": self.entity.to_dict(),
            "licensor": {
                "creator_id": self.licensor_id,
                "name": self.licensor_name,
                "attribution_required": self.terms.attribution_required,
                "attribution_text": self.attribution_text
            },
            "licensee": {
                "user_id": self.licensee_id,
                "organization": self.licensee_organization
            },
            "terms": self.terms.to_dict(),
            "validity": {
                "issued_at": self.issued_at.isoformat() + "Z",
                "expires_at": self.expires_at.isoformat() + "Z" if self.expires_at else None,
                "revocable": self.revocable,
                "transferable": self.transferable
            },
            "cryptographic": {
                "token": self.token_jwt,
                "signature": self.signature,
                "public_key_id": self.public_key_id
            }
        }


@dataclass
class ValidationOutcome:
    """Result of license validation"""
    result: ValidationResult
    license: Optional[LicenseToken] = None
    denial_reason: Optional[str] = None
    warnings: List[str] = field(default_factory=list)
    compliance_notes: List[str] = field(default_factory=list)
    grace_period_remaining: int = 0  # days
    purchase_url: Optional[str] = None
    
    @property
    def granted(self) -> bool:
        return self.result in (ValidationResult.GRANTED, ValidationResult.GRACE_PERIOD)


class FingerprintGenerator:
    """Generate cryptographic fingerprints for entities"""
    
    @staticmethod
    def compute_file_fingerprint(file_path: Path) -> str:
        """Compute SHA-256 hash of file"""
        sha256_hash = hashlib.sha256()
        
        with open(file_path, "rb") as f:
            # Read in 64kb chunks for memory efficiency
            for byte_block in iter(lambda: f.read(65536), b""):
                sha256_hash.update(byte_block)
        
        return sha256_hash.hexdigest()
    
    @staticmethod
    def compute_manifest_fingerprint(manifest: Dict) -> str:
        """Compute fingerprint from JSON manifest"""
        # Serialize manifest deterministically
        manifest_json = json.dumps(manifest, sort_keys=True, indent=None)
        
        # Hash serialized JSON
        return hashlib.sha256(manifest_json.encode('utf-8')).hexdigest()
    
    @staticmethod
    def compute_pipeline_fingerprint(pipeline_spec: Dict) -> str:
        """Compute fingerprint from pipeline specification"""
        # Extract deterministic components
        deterministic_spec = {
            "pipeline_type": pipeline_spec.get("pipeline_type"),
            "version": pipeline_spec.get("version"),
            "modules": pipeline_spec.get("modules", []),
            "configuration": pipeline_spec.get("configuration", {})
        }
        
        # Hash specification
        spec_json = json.dumps(deterministic_spec, sort_keys=True)
        return hashlib.sha256(spec_json.encode('utf-8')).hexdigest()


class LicenseEngine:
    """Core license validation and enforcement engine"""
    
    def __init__(self, 
                 marketplace_url: str = "https://marketplace.mayskull.io",
                 private_key: Optional[str] = None,
                 public_key: Optional[str] = None):
        self.marketplace_url = marketplace_url
        self.private_key = private_key  # For signing (marketplace only)
        self.public_key = public_key    # For verification
        self.fingerprint_gen = FingerprintGenerator()
        
        # Revocation list (should be synced from remote)
        self.revocation_list: set = set()
        
        # Usage tracking
        self.usage_log: List[Dict] = []
    
    def generate_license(self,
                        entity: EntityReference,
                        license_type: LicenseType,
                        terms: LicenseTerms,
                        licensor_id: str,
                        licensor_name: str,
                        licensee_id: str,
                        licensee_org: Optional[str] = None,
                        duration_days: Optional[int] = None) -> LicenseToken:
        """Generate a new license token (marketplace operation)"""
        
        if not self.private_key:
            raise ValueError("Private key required for license generation")
        
        # Generate unique license ID
        license_id = f"lic_{secrets.token_hex(8)}"
        
        # Calculate expiration
        expires_at = None
        if duration_days:
            expires_at = datetime.utcnow() + timedelta(days=duration_days)
        
        # Create license token
        license_token = LicenseToken(
            license_id=license_id,
            license_type=license_type,
            entity=entity,
            terms=terms,
            licensor_id=licensor_id,
            licensor_name=licensor_name,
            attribution_text=f"{entity.entity_id} by {licensor_name}",
            licensee_id=licensee_id,
            licensee_organization=licensee_org,
            expires_at=expires_at
        )
        
        # Generate JWT
        jwt_payload = {
            "lic": license_id,
            "typ": license_type.value,
            "ent": entity.fingerprint,
            "usr": licensee_id,
            "iat": int(license_token.issued_at.timestamp()),
            "exp": int(expires_at.timestamp()) if expires_at else None,
            "jti": str(uuid.uuid4())  # Unique token ID
        }
        
        # Sign JWT with ECDSA (simulated here, use actual crypto library)
        license_token.token_jwt = self._sign_jwt(jwt_payload)
        license_token.signature = self._compute_signature(license_token.token_jwt)
        
        return license_token
    
    def validate_license(self,
                        entity_fingerprint: str,
                        license_token: LicenseToken,
                        usage_context: str = "local",
                        machine_id: Optional[str] = None,
                        project_id: Optional[str] = None) -> ValidationOutcome:
        """Validate a license token"""
        
        # 1. Check if revoked
        if license_token.license_id in self.revocation_list:
            return ValidationOutcome(
                result=ValidationResult.DENIED_REVOKED,
                denial_reason="License has been revoked",
                purchase_url=f"{self.marketplace_url}/support"
            )
        
        # 2. Check expiration
        if license_token.is_expired():
            return ValidationOutcome(
                result=ValidationResult.DENIED_EXPIRED,
                denial_reason=f"License expired on {license_token.expires_at.isoformat()}",
                purchase_url=f"{self.marketplace_url}/renew/{license_token.license_id}"
            )
        
        # 3. Verify fingerprint match
        if entity_fingerprint != license_token.entity.fingerprint:
            return ValidationOutcome(
                result=ValidationResult.DENIED_FINGERPRINT_MISMATCH,
                denial_reason="Entity fingerprint does not match license",
                warnings=[
                    f"Expected: {license_token.entity.fingerprint}",
                    f"Got: {entity_fingerprint}"
                ]
            )
        
        # 4. Verify JWT signature
        if not self._verify_jwt_signature(license_token.token_jwt):
            return ValidationOutcome(
                result=ValidationResult.DENIED_NO_LICENSE,
                denial_reason="Invalid license signature"
            )
        
        # 5. Check usage restrictions
        usage_check = self._check_usage_restrictions(
            license_token,
            usage_context,
            project_id
        )
        
        if not usage_check[0]:
            return ValidationOutcome(
                result=ValidationResult.DENIED_USAGE_LIMIT,
                denial_reason=usage_check[1]
            )
        
        # 6. All checks passed
        license_token.usage_count += 1
        license_token.last_validated = datetime.utcnow()
        
        # Build compliance notes
        compliance_notes = []
        if license_token.terms.attribution_required:
            compliance_notes.append(
                f"Attribution required: {license_token.attribution_text}"
            )
        
        if license_token.terms.industry_restrictions:
            compliance_notes.append(
                f"Prohibited industries: {', '.join(license_token.terms.industry_restrictions)}"
            )
        
        return ValidationOutcome(
            result=ValidationResult.GRANTED,
            license=license_token,
            compliance_notes=compliance_notes
        )
    
    def validate_offline(self,
                        entity_fingerprint: str,
                        license_token: LicenseToken,
                        last_online_check: Optional[datetime] = None) -> ValidationOutcome:
        """Validate license in offline mode with grace period"""
        
        # Check if offline mode is allowed
        if not license_token.terms.offline_allowed:
            return ValidationOutcome(
                result=ValidationResult.DENIED_RESTRICTION,
                denial_reason="License does not support offline usage"
            )
        
        # Calculate grace period
        grace_days = 30
        if last_online_check:
            days_offline = (datetime.utcnow() - last_online_check).days
            grace_remaining = max(0, grace_days - days_offline)
        else:
            grace_remaining = grace_days
        
        # Perform basic validation (skip revocation check)
        if license_token.is_expired():
            return ValidationOutcome(
                result=ValidationResult.DENIED_EXPIRED,
                denial_reason="License expired"
            )
        
        if entity_fingerprint != license_token.entity.fingerprint:
            return ValidationOutcome(
                result=ValidationResult.DENIED_FINGERPRINT_MISMATCH,
                denial_reason="Entity fingerprint mismatch"
            )
        
        # Grant with grace period warning
        outcome = ValidationOutcome(
            result=ValidationResult.GRACE_PERIOD if grace_remaining > 0 else ValidationResult.GRANTED,
            license=license_token,
            grace_period_remaining=grace_remaining
        )
        
        if grace_remaining > 0:
            outcome.warnings.append(
                f"Offline validation - grace period: {grace_remaining} days remaining"
            )
        
        return outcome
    
    def log_usage(self, license_id: str, usage_event: Dict):
        """Log license usage event"""
        self.usage_log.append({
            "license_id": license_id,
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "event": usage_event
        })
    
    def export_usage_logs(self, output_path: Path):
        """Export usage logs for audit"""
        with open(output_path, 'w') as f:
            json.dump(self.usage_log, f, indent=2)
    
    # Private helper methods
    
    def _sign_jwt(self, payload: Dict) -> str:
        """Sign JWT with private key (simulated)"""
        # In production, use actual ECDSA signing
        # jwt.encode(payload, self.private_key, algorithm='ES256')
        return f"eyJ0eXAiOiJKV1QiLCJhbGciOiJFUzI1NiJ9.{secrets.token_urlsafe(64)}"
    
    def _compute_signature(self, jwt_token: str) -> str:
        """Compute ECDSA signature of JWT (simulated)"""
        # In production, use actual ECDSA signing
        return hashlib.sha256(jwt_token.encode()).hexdigest()
    
    def _verify_jwt_signature(self, jwt_token: str) -> bool:
        """Verify JWT signature with public key"""
        # In production, use actual ECDSA verification
        # try:
        #     jwt.decode(jwt_token, self.public_key, algorithms=['ES256'])
        #     return True
        # except jwt.InvalidSignatureError:
        #     return False
        return True  # Simulated for now
    
    def _check_usage_restrictions(self,
                                  license_token: LicenseToken,
                                  context: str,
                                  project_id: Optional[str]) -> Tuple[bool, Optional[str]]:
        """Check if usage complies with license restrictions"""
        terms = license_token.terms
        
        # Check CI/CD restriction
        if context == "ci_cd" and not terms.ci_cd_allowed:
            return False, "License does not permit CI/CD usage"
        
        # Check project limit (simplified - would track in DB)
        if terms.max_projects and project_id:
            # In production: query database for project count
            # For now, assume compliant
            pass
        
        # Check build limit
        if terms.max_builds:
            if license_token.usage_count >= terms.max_builds:
                return False, f"Build limit exceeded ({terms.max_builds} builds)"
        
        return True, None


class LicenseVault:
    """Local storage for license tokens"""
    
    def __init__(self, vault_path: Path):
        self.vault_path = vault_path
        self.vault_path.parent.mkdir(parents=True, exist_ok=True)
        self.licenses: Dict[str, LicenseToken] = {}
        self._load_vault()
    
    def _load_vault(self):
        """Load licenses from vault file"""
        if not self.vault_path.exists():
            return
        
        with open(self.vault_path, 'r') as f:
            vault_data = json.load(f)
        
        for lic_data in vault_data.get("licenses", []):
            # Reconstruct LicenseToken from dict
            # (Simplified - full implementation would use proper deserialization)
            self.licenses[lic_data["license_id"]] = lic_data
    
    def _save_vault(self):
        """Save licenses to vault file"""
        vault_data = {
            "version": "1.0.0",
            "licenses": [
                lic.to_dict() if isinstance(lic, LicenseToken) else lic
                for lic in self.licenses.values()
            ]
        }
        
        with open(self.vault_path, 'w') as f:
            json.dump(vault_data, f, indent=2)
    
    def add_license(self, license_token: LicenseToken):
        """Add license to vault"""
        self.licenses[license_token.license_id] = license_token
        self._save_vault()
    
    def get_license(self, license_id: str) -> Optional[LicenseToken]:
        """Retrieve license from vault"""
        return self.licenses.get(license_id)
    
    def find_license_for_entity(self, entity_fingerprint: str) -> Optional[LicenseToken]:
        """Find license matching entity fingerprint"""
        for license_token in self.licenses.values():
            if isinstance(license_token, LicenseToken):
                if license_token.entity.fingerprint == entity_fingerprint:
                    return license_token
        return None
    
    def list_licenses(self) -> List[LicenseToken]:
        """List all licenses in vault"""
        return [lic for lic in self.licenses.values() if isinstance(lic, LicenseToken)]


# Public API

def validate_license_or_block(entity_path: Path,
                               entity_type: EntityType,
                               usage_context: str = "local",
                               vault_path: Optional[Path] = None) -> ValidationOutcome:
    """
    High-level API: Validate license for entity or raise exception
    
    Args:
        entity_path: Path to entity (asset file, dataset manifest, etc.)
        entity_type: Type of entity
        usage_context: Usage context (local, ci_cd, cloud)
        vault_path: Path to license vault (default: ~/.mayskull/licenses.vault)
    
    Returns:
        ValidationOutcome with grant/denial result
    
    Raises:
        LicenseViolationError if license is denied
    """
    # Default vault location
    if vault_path is None:
        vault_path = Path.home() / ".mayskull" / "licenses.vault"
    
    # Initialize components
    engine = LicenseEngine()
    vault = LicenseVault(vault_path)
    
    # Compute entity fingerprint
    if entity_type == EntityType.ASSET:
        fingerprint = engine.fingerprint_gen.compute_file_fingerprint(entity_path)
    elif entity_type == EntityType.DATASET:
        with open(entity_path, 'r') as f:
            manifest = json.load(f)
        fingerprint = engine.fingerprint_gen.compute_manifest_fingerprint(manifest)
    else:
        fingerprint = engine.fingerprint_gen.compute_file_fingerprint(entity_path)
    
    # Find license in vault
    license_token = vault.find_license_for_entity(fingerprint)
    
    if not license_token:
        return ValidationOutcome(
            result=ValidationResult.DENIED_NO_LICENSE,
            denial_reason=f"No valid license found for {entity_path.name}",
            purchase_url=f"https://marketplace.mayskull.io/search?fp={fingerprint[:16]}"
        )
    
    # Validate license
    outcome = engine.validate_license(
        entity_fingerprint=fingerprint,
        license_token=license_token,
        usage_context=usage_context
    )
    
    # Log usage if granted
    if outcome.granted:
        engine.log_usage(license_token.license_id, {
            "entity": str(entity_path),
            "context": usage_context
        })
    
    return outcome


class LicenseViolationError(Exception):
    """Raised when license validation fails"""
    pass


if __name__ == "__main__":
    # Example usage
    print("MarketplaceLicensingLayer - License Engine")
    print("=" * 60)
    
    # Create sample entity
    entity = EntityReference(
        entity_type=EntityType.DATASET,
        entity_id="combat_training_v1",
        fingerprint="8a3f2b7c9d1e5f6a4b8c2d9e1f3a5b7c" + "0" * 32,
        version="v1.0.0"
    )
    
    # Create license terms
    terms = LicenseTerms(
        commercial_use=True,
        modification_allowed=True,
        redistribution_allowed=False,
        attribution_required=True,
        max_projects=1
    )
    
    # Generate license
    engine = LicenseEngine(private_key="dummy_key", public_key="dummy_pub_key")
    license = engine.generate_license(
        entity=entity,
        license_type=LicenseType.COMMERCIAL_PER_PROJECT,
        terms=terms,
        licensor_id="creator_mayskull",
        licensor_name="MaySkull Studios",
        licensee_id="user_indie_studio",
        licensee_org="Indie Game Studio LLC"
    )
    
    print(f"✓ Generated license: {license.license_id}")
    print(f"  Type: {license.license_type.value}")
    print(f"  Entity: {entity.entity_id}")
    print(f"  Licensee: {license.licensee_organization}")
    
    # Validate license
    outcome = engine.validate_license(
        entity_fingerprint=entity.fingerprint,
        license_token=license,
        usage_context="local"
    )
    
    print(f"\n✓ Validation result: {outcome.result.value}")
    if outcome.granted:
        print("  License GRANTED")
        for note in outcome.compliance_notes:
            print(f"  - {note}")
    else:
        print(f"  License DENIED: {outcome.denial_reason}")
