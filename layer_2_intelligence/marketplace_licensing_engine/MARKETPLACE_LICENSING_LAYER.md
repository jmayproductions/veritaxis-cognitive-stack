# MarketplaceLicensingLayer
## Production-Grade Economic Infrastructure for MaySkull

**System Role**: Principal Platform Component  
**Version**: 1.0.0  
**Status**: Architecture Design  
**Owner**: MaySkull Marketplace Infrastructure  

---

## EXECUTIVE SUMMARY

`MarketplaceLicensingLayer` is the **economic infrastructure layer** of MaySkull. It transforms the ecosystem from a production tool into a **licensed infrastructure marketplace** where assets, datasets, pipelines, and modules are distributed with machine-readable, cryptographically-enforced licenses.

**Core Principle**: *This is NOT a content store. This is a LICENSED INFRASTRUCTURE MARKET.*

Everything distributed is:
- **Deterministic**: Reproducible builds
- **Versioned**: Semantic versioning with lineage
- **Auditable**: Complete usage logs
- **Traceable**: Fingerprint-based tracking

**Licensing is enforced at the SYSTEM LEVEL**, not via trust.

---

## A) MARKETPLACE ARCHITECTURE OVERVIEW

### System Layers

```
┌──────────────────────────────────────────────────────────┐
│         MarketplaceLicensingLayer (NEW)                  │
│                                                           │
│  License Enforcement • Access Control • Attribution      │
│  Pricing • Distribution • Compliance • Audit             │
└───────────────────────┬──────────────────────────────────┘
                        ↓
┌──────────────────────────────────────────────────────────┐
│         DeterministicDatasetCICDMode                     │
│         IntentPlanExecuteOrchestrator                    │
│         PixelSynthCaptureModule                          │
│         AssetQALintModule                                │
└──────────────────────────────────────────────────────────┘
```

### Marketplace Entities

The system governs four entity types:

#### 1️⃣ ASSETS
- 3D models (.blend, .fbx, .gltf)
- Sprite sheets (.png, .aseprite)
- Animations (skeletal, pose libraries)
- Materials (procedural, PBR)
- Rigs (character, prop, vehicle)

**License Binding**: SHA-256 hash of asset file

#### 2️⃣ DATASETS
- ML training datasets (frames + annotations)
- Pose libraries (rigged character poses)
- Multi-angle sprite datasets
- Engine-specific asset packs (Unity, Godot, Unreal)

**License Binding**: Dataset manifest hash + version

#### 3️⃣ PIPELINES
- PixelSynth capture configurations
- Dataset generation recipes
- Engine export workflows
- CI/CD build pipelines

**License Binding**: Pipeline spec hash + module versions

#### 4️⃣ MODULES
- Blender Python modules
- Validation profiles
- Engine adapters
- Orchestrator extensions

**License Binding**: Module signature + version

### Architecture Components

```
MarketplaceLicensingLayer/
├── License Engine
│   ├── Token Generator
│   ├── Token Validator
│   ├── Fingerprint Binder
│   └── Revocation Manager
│
├── Access Controller
│   ├── Execution Gate
│   ├── CI/CD Hooks
│   ├── Offline Validator
│   └── Usage Tracker
│
├── Creator Portal
│   ├── Publishing API
│   ├── License Builder
│   ├── Pricing Manager
│   └── Analytics Dashboard
│
├── Consumer Portal
│   ├── Discovery API
│   ├── Purchase Manager
│   ├── License Activator
│   └── Receipt Vault
│
└── Audit System
    ├── Usage Logger
    ├── Compliance Reporter
    ├── Revenue Calculator
    └── Attribution Tracker
```

---

## B) LICENSE TAXONOMY & SCHEMA

### License Types

The system supports a comprehensive license taxonomy:

#### Open Licenses
```
OPEN_PUBLIC
├─ No restrictions
├─ Attribution optional
└─ Use: Community contributions, demos

OPEN_ATTRIBUTION
├─ Attribution required
├─ Modification allowed
└─ Use: Open-source projects, research
```

#### Commercial Licenses
```
COMMERCIAL_STANDARD
├─ Perpetual license
├─ Single entity use
└─ Use: Small studios, individuals

COMMERCIAL_PER_SEAT
├─ Per-user licensing
├─ Seat pooling allowed
└─ Use: Medium studios

COMMERCIAL_PER_PROJECT
├─ Per-title licensing
├─ Unlimited team size
└─ Use: Game development, films

COMMERCIAL_PER_BUILD
├─ Per-deployment licensing
├─ CI/CD integrated
└─ Use: SaaS, continuous deployment
```

#### Subscription Licenses
```
SUBSCRIPTION_MONTHLY
├─ Monthly access
├─ Auto-renewal
└─ Use: Active development

SUBSCRIPTION_ANNUAL
├─ Annual access
├─ Discount vs monthly
└─ Use: Long-term projects
```

#### Enterprise Licenses
```
ENTERPRISE_SITE
├─ Unlimited seats
├─ Single location
└─ Use: Large studios, universities

ENTERPRISE_GLOBAL
├─ Unlimited seats/locations
├─ Custom terms
└─ Use: AAA studios, corporations
```

#### Restrictive Licenses
```
NON_COMMERCIAL
├─ No commercial use
├─ Attribution required
└─ Use: Education, research

EVALUATION
├─ Time-limited (30 days)
├─ Watermarked outputs
└─ Use: Trial/demo

INTERNAL_ONLY
├─ Organization-internal use
├─ No redistribution
└─ Use: Corporate tools
```

### License Schema

```json
{
  "license_id": "lic_8a3f2b7c9d1e5f6a",
  "license_type": "COMMERCIAL_PER_PROJECT",
  "version": "1.0.0",
  "
": "2026-01-04T15:00:00Z",
  
  "entity": {
    "type": "DATASET",
    "entity_id": "dataset_combat_training_v1.0.0",
    "fingerprint": "8a3f2b7c9d1e5f6a4b8c2d9e1f3a5b7c",
    "version": "v1.0.0-20260104T153022Z"
  },
  
  "licensor": {
    "creator_id": "creator_mayskull_studios",
    "name": "MaySkull Studios",
    "attribution_required": true,
    "attribution_text": "Dataset by MaySkull Studios (mayskull.io)"
  },
  
  "licensee": {
    "user_id": "user_indie_game_studio",
    "organization": "Indie Game Studio LLC",
    "email": "contact@indiegame.com"
  },
  
  "terms": {
    "commercial_use": true,
    "modification_allowed": true,
    "redistribution_allowed": false,
    "attribution_required": true,
    "source_disclosure_required": false,
    
    "usage_restrictions": {
      "max_projects": 1,
      "max_builds": null,
      "max_users": null,
      "geographic_restrictions": [],
      "industry_restrictions": ["gambling", "adult"]
    },
    
    "technical_restrictions": {
      "watermark_required": false,
      "drm_required": false,
      "offline_allowed": true,
      "ci_cd_allowed": true
    }
  },
  
  "pricing": {
    "model": "one_time",
    "amount": 299.00,
    "currency": "USD",
    "revenue_share": null
  },
  
  "validity": {
    "issued_at": "2026-01-04T15:30:00Z",
    "expires_at": null,
    "revocable": true,
    "transferable": false
  },
  
  "cryptographic": {
    "token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJFUzI1NiJ9...",
    "signature": "304502210...",
    "public_key_id": "pubkey_mayskull_2026",
    "verification_url": "https://marketplace.mayskull.io/verify"
  }
}
```

---

## C) ENFORCEMENT FLOW (LOCAL + CI)

### Enforcement Model

Licensing is enforced through **cryptographic tokens** bound to **entity fingerprints**.

```
┌─────────────────────────────────────────────────────────┐
│ 1. USER REQUESTS ASSET/DATASET/PIPELINE                │
└─────────────────┬───────────────────────────────────────┘
                  ↓
┌─────────────────────────────────────────────────────────┐
│ 2. LICENSE ENGINE: Compute Entity Fingerprint          │
│    • SHA-256 of asset file                             │
│    • OR manifest hash for datasets                     │
│    • OR pipeline spec hash                             │
└─────────────────┬───────────────────────────────────────┘
                  ↓
┌─────────────────────────────────────────────────────────┐
│ 3. LICENSE ENGINE: Lookup License Token                │
│    • Check local license vault                         │
│    • Check remote registry (if online)                 │
│    • Validate token signature                          │
└─────────────────┬───────────────────────────────────────┘
                  ↓
┌─────────────────────────────────────────────────────────┐
│ 4. LICENSE ENGINE: Validate License                    │
│    • Token not expired?                                │
│    • Fingerprint matches?                              │
│    • User authorized?                                  │
│    • Usage within limits?                              │
│    • Not revoked?                                      │
└─────────────────┬───────────────────────────────────────┘
                  ↓
          ┌───────┴────────┐
          │                │
      ✓ GRANT          ✗ DENY
          │                │
          ↓                ↓
┌──────────────┐  ┌──────────────────┐
│ 5. LOG GRANT │  │ 5. LOG DENIAL    │
│ 6. ALLOW     │  │ 6. BLOCK         │
│    EXECUTION │  │    EXECUTION     │
└──────────────┘  └──────────────────┘
```

### Local Enforcement

**Scenario**: User runs dataset build locally

```python
# In cicd_pipeline.py
def _stage_3_asset_ingestion(self):
    for asset in self.spec.get("source_assets", []):
        # Compute fingerprint
        fingerprint = self._compute_fingerprint(asset["path"])
        
        # Validate license
        license_result = marketplace_licensing.validate_license(
            entity_type="ASSET",
            entity_id=asset["path"],
            fingerprint=fingerprint,
            usage_context="local_build"
        )
        
        if not license_result.granted:
            raise LicenseViolationError(
                f"License required for asset: {asset['path']}\n"
                f"Reason: {license_result.denial_reason}\n"
                f"Acquire at: {license_result.purchase_url}"
            )
        
        # Log usage
        marketplace_licensing.log_usage(license_result.license_id, {
            "entity": asset["path"],
            "operation": "asset_ingestion",
            "timestamp": datetime.utcnow().isoformat()
        })
```

**Output (Denial)**:
```
✗ License Violation: combat_rig.fbx

Reason: No valid license found
Entity: combat_rig.fbx
Fingerprint: 8a3f2b7c9d1e5f6a4b8c2d9e1f3a5b7c
Required License: COMMERCIAL_STANDARD or higher

Acquire license at:
https://marketplace.mayskull.io/assets/combat_rig.fbx

Or use with attribution:
--license-override OPEN_ATTRIBUTION \
--attribution "Model by OriginalCreator (creator.io)"
```

### CI/CD Enforcement

**Scenario**: GitHub Actions builds dataset

```yaml
# .github/workflows/dataset_build.yml
- name: Activate Licenses
  env:
    MAYSKULL_LICENSE_TOKEN: ${{ secrets.MAYSKULL_LICENSE_TOKEN }}
  run: |
    marketplace-licensing activate \
      --token $MAYSKULL_LICENSE_TOKEN \
      --context ci_cd \
      --machine-id ${{ runner.name }}

- name: Build Dataset
  run: |
    blender --background --python cicd_pipeline.py -- \
      --spec dataset_spec.json \
      --output ./artifacts/ \
      --ci
```

**Token Contents**:
```json
{
  "token_type": "CI_CD_BUNDLE",
  "issued_to": "Indie Game Studio LLC",
  "machine_id_pattern": "github-runner-*",
  "valid_contexts": ["ci_cd", "cloud_build"],
  "licenses": [
    "lic_asset_combat_rig",
    "lic_dataset_training_pack",
    "lic_pipeline_pixelsynth_config"
  ],
  "expires_at": "2027-01-04T00:00:00Z"
}
```

### Offline Enforcement

**Scenario**: Air-gapped studio environment

```python
# License vault stored locally
license_vault = LicenseVault("/secure/licenses/vault.db")

# Validate without internet
result = license_vault.validate_offline(
    entity_fingerprint="8a3f2b7c9d1e5f6a4b8c2d9e1f3a5b7c",
    usage_context="local_build"
)

if result.granted:
    # Allow execution
    # Queue usage log for later sync
    license_vault.queue_usage_log(result.license_id)
else:
    # Check grace period
    if result.grace_period_remaining > 0:
        print(f"⚠ License verification pending (grace: {result.grace_period_remaining} days)")
        # Allow with warning
    else:
        raise LicenseViolationError(result.denial_reason)
```

**Grace Period Rules**:
- 30 days after last successful online verification
- Allows continued work during internet outages
- Logs queued for batch sync
- Warning displayed but execution allowed

---

## D) CREATOR PUBLISHING WORKFLOW

### Publishing Lifecycle

```
┌──────────────────────────────────────────────────────────┐
│ 1. CREATOR: Prepare Entity                              │
│    • Build asset/dataset/pipeline                       │
│    • Run quality checks                                 │
│    • Generate documentation                             │
└─────────────────┬────────────────────────────────────────┘
                  ↓
┌──────────────────────────────────────────────────────────┐
│ 2. CREATOR: Define Listing                              │
│    • Choose license type                                │
│    • Set pricing model                                  │
│    • Configure restrictions                             │
│    • Write description                                  │
└─────────────────┬────────────────────────────────────────┘
                  ↓
┌──────────────────────────────────────────────────────────┐
│ 3. MARKETPLACE: Validate Submission                     │
│    • Compute entity fingerprint                         │
│    • Verify creator identity                            │
│    • Run automated QA                                   │
│    • Check for conflicts                                │
└─────────────────┬────────────────────────────────────────┘
                  ↓
┌──────────────────────────────────────────────────────────┐
│ 4. MARKETPLACE: Generate License Template               │
│    • Create license ID                                  │
│    • Sign with marketplace key                          │
│    • Register in directory                              │
└─────────────────┬────────────────────────────────────────┘
                  ↓
┌──────────────────────────────────────────────────────────┐
│ 5. MARKETPLACE: Publish                                 │
│    • Upload entity artifacts                            │
│    • Publish listing page                               │
│    • Enable discovery                                   │
│    • Notify subscribers                                 │
└──────────────────────────────────────────────────────────┘
```

### Creator CLI

```bash
# Initialize new listing
marketplace-licensing create-listing \
  --type DATASET \
  --entity-path ./combat_training_dataset/ \
  --manifest ./dataset_v1.0.0.json

# Configure license
marketplace-licensing set-license \
  --listing-id lst_combat_training \
  --license-type COMMERCIAL_PER_PROJECT \
  --price 299.00 \
  --attribution-required

# Add restrictions
marketplace-licensing add-restriction \
  --listing-id lst_combat_training \
  --restriction industry \
  --values gambling,adult

# Publish
marketplace-licensing publish \
  --listing-id lst_combat_training \
  --version v1.0.0 \
  --release-notes "Initial release"

# Output
✓ Listing created: lst_combat_training
✓ Fingerprint: 8a3f2b7c9d1e5f6a4b8c2d9e1f3a5b7c
✓ License template generated
✓ Published to marketplace
✓ Available at: https://marketplace.mayskull.io/datasets/combat_training
```

### Versioning & Updates

```bash
# Update existing listing
marketplace-licensing update-listing \
  --listing-id lst_combat_training \
  --entity-path ./combat_training_dataset_v2/ \
  --manifest ./dataset_v2.0.0.json \
  --version v2.0.0 \
  --upgrade-policy FREE_FOR_V1_HOLDERS

# Deprecate old version
marketplace-licensing deprecate-version \
  --listing-id lst_combat_training \
  --version v1.0.0 \
  --sunset-date 2027-01-04 \
  --reason "Superseded by v2.0.0"
```

---

## E) CONSUMER USAGE WORKFLOW

### Discovery & Purchase

```
┌──────────────────────────────────────────────────────────┐
│ 1. CONSUMER: Discover Entity                            │
│    • Browse marketplace                                 │
│    • Search by category/tags                            │
│    • View listing details                               │
└─────────────────┬────────────────────────────────────────┘
                  ↓
┌──────────────────────────────────────────────────────────┐
│ 2. CONSUMER: Review License Terms                       │
│    • Check license type                                 │
│    • Review restrictions                                │
│    • Confirm pricing                                    │
└─────────────────┬────────────────────────────────────────┘
                  ↓
┌──────────────────────────────────────────────────────────┐
│ 3. CONSUMER: Purchase/Acquire                           │
│    • Complete payment (if commercial)                   │
│    • Accept license terms                               │
│    • Provide identity info                              │
└─────────────────┬────────────────────────────────────────┘
                  ↓
┌──────────────────────────────────────────────────────────┐
│ 4. MARKETPLACE: Issue License Token                     │
│    • Generate unique token                              │
│    • Bind to entity fingerprint                         │
│    • Sign with marketplace key                          │
│    • Store in consumer vault                            │
└─────────────────┬────────────────────────────────────────┘
                  ↓
┌──────────────────────────────────────────────────────────┐
│ 5. CONSUMER: Download & Activate                        │
│    • Download entity artifacts                          │
│    • Verify fingerprint matches                         │
│    • Activate license locally                           │
│    • Ready to use                                       │
└──────────────────────────────────────────────────────────┘
```

### Consumer CLI

```bash
# Search marketplace
marketplace-licensing search \
  --type DATASET \
  --tag combat \
  --license COMMERCIAL

# View listing
marketplace-licensing show \
  --listing-id lst_combat_training

# Purchase
marketplace-licensing purchase \
  --listing-id lst_combat_training \
  --license-type COMMERCIAL_PER_PROJECT \
  --project "My Indie Game"

# Activate locally
marketplace-licensing activate \
  --license-id lic_8a3f2b7c9d1e5f6a \
  --entity-path ./combat_training_dataset/

# Verify activation
marketplace-licensing verify \
  --entity-path ./combat_training_dataset/

# Output
✓ License active: lic_8a3f2b7c9d1e5f6a
✓ Type: COMMERCIAL_PER_PROJECT
✓ Valid until: Perpetual
✓ Attribution: "Dataset by MaySkull Studios (mayskull.io)"
✓ Usage: 15 builds remaining (unlimited)
```

### License Management

```bash
# List owned licenses
marketplace-licensing list-licenses

# View license details
marketplace-licensing license-info \
  --license-id lic_8a3f2b7c9d1e5f6a

# Transfer license (if allowed)
marketplace-licensing transfer \
  --license-id lic_8a3f2b7c9d1e5f6a \
  --to-user user_new_studio \
  --reason "Studio acquisition"

# Export license vault (for backup)
marketplace-licensing export-vault \
  --output ./licenses_backup.vault \
  --encrypt
```

---

## F) JSON SCHEMAS

### Marketplace Listing Schema

```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "title": "MarketplaceListing",
  "type": "object",
  "required": ["listing_id", "entity", "license_options", "pricing"],
  "properties": {
    "listing_id": {
      "type": "string",
      "pattern": "^lst_[a-z0-9_]+$"
    },
    "version": {
      "type": "string",
      "pattern": "^v\\d+\\.\\d+\\.\\d+$"
    },
    "entity": {
      "type": "object",
      "required": ["type", "fingerprint"],
      "properties": {
        "type": {
          "enum": ["ASSET", "DATASET", "PIPELINE", "MODULE"]
        },
        "fingerprint": {
          "type": "string",
          "pattern": "^[a-f0-9]{64}$"
        },
        "name": {"type": "string"},
        "description": {"type": "string"},
        "version": {"type": "string"},
        "file_size_bytes": {"type": "integer"},
        "artifact_url": {"type": "string", "format": "uri"}
      }
    },
    "creator": {
      "type": "object",
      "properties": {
        "creator_id": {"type": "string"},
        "name": {"type": "string"},
        "url": {"type": "string", "format": "uri"},
        "reputation_score": {"type": "number"}
      }
    },
    "license_options": {
      "type": "array",
      "items": {
        "type": "object",
        "properties": {
          "license_type": {"type": "string"},
          "pricing": {"type": "object"},
          "restrictions": {"type": "object"}
        }
      }
    },
    "metadata": {
      "type": "object",
      "properties": {
        "tags": {"type": "array", "items": {"type": "string"}},
        "category": {"type": "string"},
        "preview_images": {"type": "array"},
        "documentation_url": {"type": "string", "format": "uri"}
      }
    }
  }
}
```

See [schemas/marketplace_listing.schema.json](schemas/marketplace_listing.schema.json) for complete schema.

### License Token Schema

```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "title": "LicenseToken",
  "type": "object",
  "required": ["license_id", "entity", "licensee", "terms", "cryptographic"],
  "properties": {
    "license_id": {
      "type": "string",
      "pattern": "^lic_[a-f0-9]{16}$"
    },
    "license_type": {
      "enum": [
        "OPEN_PUBLIC",
        "OPEN_ATTRIBUTION",
        "COMMERCIAL_STANDARD",
        "COMMERCIAL_PER_SEAT",
        "COMMERCIAL_PER_PROJECT",
        "SUBSCRIPTION_MONTHLY",
        "ENTERPRISE_SITE"
      ]
    },
    "entity": {
      "type": "object",
      "required": ["type", "entity_id", "fingerprint"],
      "properties": {
        "type": {"enum": ["ASSET", "DATASET", "PIPELINE", "MODULE"]},
        "entity_id": {"type": "string"},
        "fingerprint": {"type": "string"},
        "version": {"type": "string"}
      }
    },
    "cryptographic": {
      "type": "object",
      "required": ["token", "signature", "public_key_id"],
      "properties": {
        "token": {
          "type": "string",
          "description": "JWT token containing license claims"
        },
        "signature": {
          "type": "string",
          "description": "ECDSA signature of token"
        },
        "public_key_id": {
          "type": "string",
          "description": "Key ID for verification"
        }
      }
    }
  }
}
```

### Usage Receipt Schema

```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "title": "UsageReceipt",
  "type": "object",
  "required": ["receipt_id", "license_id", "usage_event", "compliance"],
  "properties": {
    "receipt_id": {
      "type": "string",
      "format": "uuid"
    },
    "license_id": {
      "type": "string"
    },
    "usage_event": {
      "type": "object",
      "properties": {
        "event_type": {
          "enum": ["execution", "build", "export", "training"]
        },
        "timestamp": {"type": "string", "format": "date-time"},
        "context": {
          "enum": ["local", "ci_cd", "cloud", "offline"]
        },
        "machine_id": {"type": "string"},
        "user_id": {"type": "string"}
      }
    },
    "compliance": {
      "type": "object",
      "properties": {
        "license_valid": {"type": "boolean"},
        "fingerprint_verified": {"type": "boolean"},
        "attribution_included": {"type": "boolean"},
        "usage_within_limits": {"type": "boolean"}
      }
    }
  }
}
```

---

## G) EXAMPLE LICENSE ENFORCEMENT SCENARIOS

### Scenario 1: Open Attribution Asset

**Entity**: Warrior character rig (asset)  
**License**: OPEN_ATTRIBUTION  
**Requirements**: Attribution in credits  

```python
# User downloads rig
marketplace.download("warrior_rig.fbx")

# Automatic license check
result = marketplace.validate_license(
    entity="warrior_rig.fbx",
    usage_context="game_development"
)

# Result
{
    "granted": True,
    "license_type": "OPEN_ATTRIBUTION",
    "attribution_required": True,
    "attribution_text": "Warrior Rig by ArtistName (artist.io)",
    "compliance_notes": "Include attribution in game credits"
}
```

**Build Output**:
```
✓ License validated: warrior_rig.fbx
⚠ Attribution required in final product:
  "Warrior Rig by ArtistName (artist.io)"
```

### Scenario 2: Per-Project Dataset

**Entity**: Combat training dataset  
**License**: COMMERCIAL_PER_PROJECT  
**Restrictions**: Max 1 project  

```python
# User activates license for project
marketplace.activate_license(
    license_id="lic_8a3f2b7c9d1e5f6a",
    project_id="my_indie_game",
    project_name="Blade Warriors"
)

# Later: User tries to use in second project
result = marketplace.validate_license(
    entity="combat_training_dataset",
    project_id="my_second_game"
)

# Result
{
    "granted": False,
    "denial_reason": "License restricted to project: Blade Warriors",
    "resolution": "Purchase additional per-project license",
    "purchase_url": "https://marketplace.mayskull.io/purchase/..."
}
```

**Error Output**:
```
✗ License Violation

Dataset: combat_training_dataset
License: COMMERCIAL_PER_PROJECT
Bound Project: Blade Warriors (my_indie_game)
Attempted Project: my_second_game

This license is restricted to a single project.
Purchase additional license for new project at:
https://marketplace.mayskull.io/purchase/combat_training_dataset
```

### Scenario 3: CI/CD Build with Subscription

**Entity**: PixelSynth pipeline  
**License**: SUBSCRIPTION_MONTHLY  
**Context**: GitHub Actions  

```yaml
# GitHub Actions workflow
- name: Validate Subscription
  run: |
    marketplace-licensing validate-subscription \
      --subscription-id sub_pixelsynth_monthly \
      --entity pixelsynth_pipeline_v2
```

**Subscription Status**:
```json
{
  "subscription_id": "sub_pixelsynth_monthly",
  "status": "active",
  "current_period_end": "2026-02-04T00:00:00Z",
  "renewal_status": "auto_renew",
  "entities_included": [
    "pixelsynth_pipeline_v2",
    "asset_qa_lint_module",
    "game_engine_validation_agent"
  ],
  "usage_this_period": {
    "builds": 147,
    "limit": 1000
  }
}
```

### Scenario 4: Enterprise Site License

**Entity**: Full MaySkull toolkit  
**License**: ENTERPRISE_SITE  
**Restrictions**: Single physical location  

```python
# Studio activates site license
marketplace.activate_site_license(
    license_id="lic_enterprise_site_acme",
    site_id="acme_studio_hq",
    site_address="123 Game Street, San Francisco, CA"
)

# Employee machines auto-discover license
result = marketplace.validate_license(
    entity="any_mayskull_module",
    machine_id="workstation_042",
    site_id="acme_studio_hq"
)

# Result: Granted (within site network)
{
    "granted": True,
    "license_type": "ENTERPRISE_SITE",
    "site_name": "ACME Studio HQ",
    "unlimited_seats": True,
    "active_seats": 47,
    "compliance": True
}
```

### Scenario 5: Revoked License

**Entity**: Premium asset pack  
**License**: COMMERCIAL_STANDARD (revoked)  
**Reason**: Chargeback / Terms violation  

```python
# User attempts to use revoked license
result = marketplace.validate_license(
    entity="premium_asset_pack",
    license_id="lic_revoked_example"
)

# Result
{
    "granted": False,
    "denial_reason": "License has been revoked",
    "revoked_at": "2026-01-03T10:00:00Z",
    "revocation_reason": "Payment dispute",
    "contact_support": "support@mayskull.io"
}
```

**Error Output**:
```
✗ License Revoked

Entity: premium_asset_pack
License ID: lic_revoked_example
Revoked: 2026-01-03 10:00:00 UTC
Reason: Payment dispute

Contact support: support@mayskull.io
```

---

## H) EXTENSION HOOKS

### Asset Store Integration

```python
class UnityAssetStoreAdapter:
    """Publish MaySkull entities to Unity Asset Store"""
    
    def publish_to_unity_store(self, listing_id: str):
        # Get MaySkull listing
        listing = marketplace.get_listing(listing_id)
        
        # Convert license to Unity Asset Store format
        unity_license = self._convert_license_format(
            listing.license_options[0]
        )
        
        # Package for Unity
        unity_package = self._package_for_unity(listing.entity)
        
        # Upload to Unity Asset Store API
        unity_store_api.upload(
            package=unity_package,
            license=unity_license,
            metadata=listing.metadata
        )
        
        # Link licenses (cross-platform)
        marketplace.link_external_listing(
            mayskull_listing_id=listing_id,
            external_store="unity_asset_store",
            external_listing_id=unity_response.asset_id
        )
```

### Dataset Marketplace Integration

```python
class KaggleDatasetAdapter:
    """Publish MaySkull datasets to Kaggle"""
    
    def publish_to_kaggle(self, dataset_id: str):
        # Get dataset from MaySkull
        dataset = marketplace.get_entity(dataset_id)
        manifest = load_manifest(dataset.manifest_path)
        
        # Convert to Kaggle format
        kaggle_metadata = {
            "title": dataset.name,
            "id": f"mayskull/{dataset.name}",
            "licenses": [self._convert_license(dataset.license)],
            "keywords": dataset.tags
        }
        
        # Upload via Kaggle API
        kaggle.api.dataset_create_new(
            folder=dataset.artifact_path,
            metadata=kaggle_metadata
        )
        
        # Track external usage
        marketplace.register_external_consumer(
            entity_id=dataset_id,
            platform="kaggle",
            tracking_url=f"https://kaggle.com/datasets/mayskull/{dataset.name}"
        )
```

### Enterprise Deployment Hook

```python
class EnterpriseDeploymentManager:
    """Manage enterprise license deployments"""
    
    def provision_site_license(self, 
                               organization_id: str,
                               site_config: Dict):
        # Create enterprise license bundle
        bundle = marketplace.create_license_bundle(
            bundle_type="ENTERPRISE_SITE",
            organization_id=organization_id,
            entities=site_config["included_entities"],
            max_seats=site_config.get("max_seats", -1),  # -1 = unlimited
            site_restrictions=site_config["sites"]
        )
        
        # Generate site activation tokens
        activation_tokens = []
        for site in site_config["sites"]:
            token = marketplace.generate_site_token(
                bundle_id=bundle.bundle_id,
                site_id=site["site_id"],
                site_network=site["network_cidr"]
            )
            activation_tokens.append(token)
        
        # Deploy to enterprise key management system
        self._deploy_to_kms(
            organization_id=organization_id,
            tokens=activation_tokens
        )
        
        return bundle
```

### Revenue Sharing System

```python
class RevenueShareCalculator:
    """Calculate and distribute revenue shares"""
    
    def calculate_share(self, sale_event: Dict):
        listing = marketplace.get_listing(sale_event["listing_id"])
        
        # Get revenue share configuration
        share_config = listing.revenue_share_config or DEFAULT_SHARE
        
        # Calculate splits
        splits = {
            "creator": sale_event["amount"] * share_config["creator_percentage"],
            "marketplace": sale_event["amount"] * share_config["marketplace_percentage"],
            "platform": sale_event["amount"] * share_config["platform_percentage"]
        }
        
        # If asset uses dependencies, share with dependencies
        if listing.dependencies:
            dependency_pool = splits["creator"] * share_config["dependency_percentage"]
            splits["creator"] -= dependency_pool
            
            for dep in listing.dependencies:
                dep_share = dependency_pool / len(listing.dependencies)
                splits[f"dependency_{dep.entity_id}"] = dep_share
        
        # Execute payouts
        self._execute_payouts(splits)
        
        # Log for audit
        marketplace.log_revenue_event({
            "sale_event_id": sale_event["id"],
            "splits": splits,
            "timestamp": datetime.utcnow().isoformat()
        })
```

---

## INTEGRATION WITH MAYSKULL SYSTEMS

### Integration Points

```python
# 1. DeterministicDatasetCICDMode Integration
class DatasetCICDPipeline:
    def _stage_3_asset_ingestion(self):
        # License validation before using assets
        for asset in self.spec.get("source_assets", []):
            marketplace_licensing.validate_or_block(
                entity=asset,
                context="dataset_generation"
            )

# 2. IntentPlanExecuteOrchestrator Integration
class IntentPlanExecuteOrchestrator:
    def execute_module(self, module_name, config):
        # License check before module execution
        marketplace_licensing.validate_module_license(
            module_name=module_name,
            user_id=current_user,
            context=execution_context
        )

# 3. PixelSynthCaptureModule Integration
class PixelSynthCaptureModule:
    def initialize(self, config):
        # Validate pipeline license
        marketplace_licensing.validate_pipeline_license(
            pipeline_config=config,
            usage_context="capture"
        )
```

### Non-Breaking Integration

**Key Principle**: Licensing does NOT break determinism

```python
# License validation happens BEFORE deterministic execution
def build_dataset_with_licensing(spec_path: Path):
    # 1. Validate all licenses FIRST
    license_check = marketplace_licensing.pre_validate_all(spec_path)
    
    if not license_check.all_valid:
        # Fail fast before any computation
        raise LicenseViolationError(license_check.violations)
    
    # 2. Proceed with deterministic build
    # Licenses are now "invisible" to deterministic layer
    pipeline = DatasetCICDPipeline(spec_path, ...)
    exit_code = pipeline.run()
    
    # 3. Log usage AFTER build
    marketplace_licensing.log_successful_usage(
        licenses=license_check.validated_licenses,
        build_result=exit_code
    )
```

---

## SECURITY & TRUST MODEL

### Cryptographic Foundation

**Token Generation**:
```
1. Marketplace generates JWT with license claims
2. Sign JWT with ECDSA private key (P-256)
3. Include public key ID for verification
4. Bind to entity fingerprint (SHA-256)
```

**Token Verification**:
```
1. Extract JWT from license file
2. Lookup public key by key ID
3. Verify ECDSA signature
4. Check expiration and revocation status
5. Validate entity fingerprint match
```

**No DRM Lock-In**:
- Tokens are JWT (standard, inspectable)
- Public keys are published
- Offline verification supported
- Grace periods for connectivity issues
- Export/backup allowed

### Threat Model & Mitigations

| Threat | Mitigation |
|--------|-----------|
| **License Spoofing** | Cryptographic signatures (ECDSA) |
| **Replay Attacks** | Nonce + timestamp validation |
| **Token Sharing** | Machine ID binding (optional) |
| **Fingerprint Manipulation** | SHA-256 of immutable artifacts |
| **Revocation Bypass** | Grace period + online checks |
| **Time Bomb Attacks** | Graceful degradation, warnings |

### Audit Trail

Every licensing operation is logged:

```json
{
  "event_id": "evt_a8f3c9d2e1b4",
  "event_type": "license_validation",
  "timestamp": "2026-01-04T15:30:22Z",
  "entity_id": "dataset_combat_training",
  "entity_fingerprint": "8a3f2b7c9d1e5f6a",
  "license_id": "lic_8a3f2b7c9d1e5f6a",
  "user_id": "user_indie_studio",
  "machine_id": "workstation_042",
  "context": "local_build",
  "result": "granted",
  "compliance": {
    "fingerprint_verified": true,
    "expiration_valid": true,
    "usage_within_limits": true
  }
}
```

---

## IMPLEMENTATION ROADMAP

### Phase 1: Core Licensing (Weeks 1-3)
- [ ] License token generator (JWT + ECDSA)
- [ ] License validator (offline + online)
- [ ] Fingerprint binder
- [ ] Local license vault

### Phase 2: Marketplace API (Weeks 4-6)
- [ ] Creator publishing API
- [ ] Consumer purchase flow
- [ ] License activation system
- [ ] Usage tracking

### Phase 3: Integration (Weeks 7-9)
- [ ] DeterministicDatasetCICDMode hooks
- [ ] Orchestrator integration
- [ ] CI/CD enforcement
- [ ] Audit logging

### Phase 4: Extensions (Weeks 10-12)
- [ ] External marketplace adapters
- [ ] Revenue sharing system
- [ ] Enterprise provisioning
- [ ] Analytics dashboard

---

## SUCCESS METRICS

| Metric | Target |
|--------|--------|
| **License Validation Time** | < 50ms (offline) |
| **False Denial Rate** | < 0.1% |
| **Creator Adoption** | > 80% of public assets |
| **Offline Grace Period** | 30 days minimum |
| **Audit Completeness** | 100% of operations logged |

---

## CONCLUSION

`MarketplaceLicensingLayer` provides **production-grade economic infrastructure** for the MaySkull ecosystem. It transforms MaySkull from a production tool into a **licensed infrastructure marketplace** where creators can monetize their work and consumers can access high-quality, auditable, deterministic assets and datasets.

**Key Achievements**:
✅ Machine-readable, cryptographically-enforced licenses  
✅ Support for all entity types (assets, datasets, pipelines, modules)  
✅ Comprehensive license taxonomy (open to enterprise)  
✅ Non-breaking integration with deterministic systems  
✅ Offline-friendly with grace periods  
✅ Complete audit trail  
✅ No DRM lock-in  

**Status**: ✅ **READY FOR IMPLEMENTATION**

---

**Document Version**: 1.0.0  
**Last Updated**: 2026-01-04  
**Next Review**: 2026-02-04
