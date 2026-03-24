# MarketplaceLicensingLayer - Creator Publishing Example

This example demonstrates the complete workflow for creators to publish entities to the MaySkull marketplace.

## Example: Publishing a Combat Training Dataset

### Step 1: Prepare Your Dataset

```bash
# Directory structure
combat_training_dataset/
├── dataset_v1.0.0.json          # Dataset manifest
├── frames/                       # Training frames
│   ├── frame_0000.png
│   ├── frame_0001.png
│   └── ...
├── annotations/                  # Pose annotations
│   ├── frame_0000.json
│   └── ...
├── README.md                     # Documentation
└── preview/                      # Preview images
    ├── sample_01.png
    └── sample_02.png
```

### Step 2: Initialize Marketplace Listing

```bash
# Navigate to your dataset directory
cd combat_training_dataset/

# Initialize new listing
marketplace-licensing create-listing \
  --type DATASET \
  --entity-path . \
  --manifest ./dataset_v1.0.0.json \
  --name "Combat Training Dataset" \
  --description "High-quality combat motion dataset with 1000+ annotated frames"

# Output:
# ✓ Listing created: lst_combat_training_v1
# ✓ Computing fingerprint...
# ✓ Fingerprint: 8a3f2b7c9d1e5f6a4b8c2d9e1f3a5b7c9d1e5f6a4b8c2d9e1f3a5b7c9d1e5f6a
# ✓ Listing ID: lst_combat_training_v1
```

### Step 3: Configure License Options

```bash
# Add open attribution license (free)
marketplace-licensing add-license \
  --listing-id lst_combat_training_v1 \
  --license-type OPEN_ATTRIBUTION \
  --price 0.00 \
  --attribution-required \
  --attribution-text "Combat Training Dataset by YourStudio (yourstudio.io)"

# Add commercial per-project license
marketplace-licensing add-license \
  --listing-id lst_combat_training_v1 \
  --license-type COMMERCIAL_PER_PROJECT \
  --price 299.00 \
  --currency USD \
  --commercial-use \
  --modification-allowed \
  --max-projects 1

# Add commercial standard license (higher price, more freedom)
marketplace-licensing add-license \
  --listing-id lst_combat_training_v1 \
  --license-type COMMERCIAL_STANDARD \
  --price 799.00 \
  --currency USD \
  --commercial-use \
  --modification-allowed \
  --max-projects null  # Unlimited

# Output:
# ✓ Added license: OPEN_ATTRIBUTION (FREE)
# ✓ Added license: COMMERCIAL_PER_PROJECT ($299.00)
# ✓ Added license: COMMERCIAL_STANDARD ($799.00)
```

### Step 4: Add Restrictions

```bash
# Add industry restrictions
marketplace-licensing add-restriction \
  --listing-id lst_combat_training_v1 \
  --restriction-type industry \
  --values gambling,adult,weapons_training

# Add geographic restrictions (if needed)
marketplace-licensing add-restriction \
  --listing-id lst_combat_training_v1 \
  --restriction-type geographic \
  --values CN,RU

# Output:
# ✓ Added restriction: industry (gambling, adult, weapons_training)
# ✓ Added restriction: geographic (CN, RU)
```

### Step 5: Add Metadata & Tags

```bash
# Add tags for discoverability
marketplace-licensing set-tags \
  --listing-id lst_combat_training_v1 \
  --tags combat,animation,training,ml,dataset,poses

# Set category
marketplace-licensing set-category \
  --listing-id lst_combat_training_v1 \
  --category Datasets_Training

# Add preview images
marketplace-licensing add-preview \
  --listing-id lst_combat_training_v1 \
  --image-url https://yourstudio.io/previews/combat_sample_01.png \
  --image-url https://yourstudio.io/previews/combat_sample_02.png

# Add documentation
marketplace-licensing set-documentation \
  --listing-id lst_combat_training_v1 \
  --url https://yourstudio.io/docs/combat_training_dataset

# Output:
# ✓ Tags set: combat, animation, training, ml, dataset, poses
# ✓ Category set: Datasets_Training
# ✓ Preview images added: 2
# ✓ Documentation URL set
```

### Step 6: Upload Artifacts

```bash
# Package dataset for upload
marketplace-licensing package \
  --listing-id lst_combat_training_v1 \
  --output ./combat_training_v1.0.0.zip

# Upload to marketplace (with progress)
marketplace-licensing upload \
  --listing-id lst_combat_training_v1 \
  --package ./combat_training_v1.0.0.zip

# Output:
# ✓ Packaging dataset... (512 MB)
# ✓ Uploading to marketplace...
#   [████████████████████████████████] 100% (512 MB / 512 MB)
# ✓ Upload complete
# ✓ Artifact URL: https://cdn.mayskull.io/datasets/combat_training_v1.0.0.zip
```

### Step 7: Review & Publish

```bash
# Review listing before publishing
marketplace-licensing show \
  --listing-id lst_combat_training_v1

# Output:
# ┌─────────────────────────────────────────────────────────┐
# │ Combat Training Dataset                                 │
# │ lst_combat_training_v1 · v1.0.0                        │
# ├─────────────────────────────────────────────────────────┤
# │ Type: DATASET                                           │
# │ Creator: YourStudio                                     │
# │ Size: 512 MB                                            │
# │ Fingerprint: 8a3f2b7c...5f6a                           │
# ├─────────────────────────────────────────────────────────┤
# │ License Options:                                        │
# │  • OPEN_ATTRIBUTION (FREE)                             │
# │  • COMMERCIAL_PER_PROJECT ($299.00)                    │
# │  • COMMERCIAL_STANDARD ($799.00)                       │
# ├─────────────────────────────────────────────────────────┤
# │ Tags: combat, animation, training, ml                   │
# │ Category: Datasets_Training                             │
# └─────────────────────────────────────────────────────────┘

# Publish listing
marketplace-licensing publish \
  --listing-id lst_combat_training_v1 \
  --version v1.0.0 \
  --release-notes "Initial release of Combat Training Dataset with 1000+ frames"

# Output:
# ✓ Publishing listing...
# ✓ License templates generated
# ✓ Marketplace page created
# ✓ Published successfully!
#
# Your listing is now live at:
# https://marketplace.mayskull.io/datasets/combat_training
#
# Share your listing:
#   Twitter: [Share on Twitter]
#   Discord: [Share on Discord]
```

---

## Example: Publishing a PixelSynth Pipeline

### Step 1: Prepare Pipeline Configuration

```python
# pixelsynth_sidescroller_config.json
{
  "pipeline_type": "pixelsynth_capture",
  "version": "v2.1.0",
  "name": "Sidescroller Character Capture",
  "description": "Optimized pipeline for capturing sidescroller character sprites",
  "modules": [
    "PixelSynthCaptureModule",
    "AssetQALintModule",
    "GameEngineValidationAgent"
  ],
  "configuration": {
    "camera_angles": [0, 45, 90, 135, 180, 225, 270, 315],
    "poses": ["idle", "walk", "run", "jump", "attack", "hurt", "death"],
    "output_format": "png",
    "resolution": [128, 128],
    "background": "transparent"
  }
}
```

### Step 2: Create Listing

```bash
marketplace-licensing create-listing \
  --type PIPELINE \
  --entity-path ./pixelsynth_sidescroller_config.json \
  --name "Sidescroller Character Pipeline" \
  --description "Production-ready pipeline for generating sidescroller character sprites"

# Add subscription license
marketplace-licensing add-license \
  --listing-id lst_pixelsynth_sidescroller \
  --license-type SUBSCRIPTION_MONTHLY \
  --price 49.00 \
  --currency USD \
  --commercial-use \
  --ci-cd-allowed

# Publish
marketplace-licensing publish \
  --listing-id lst_pixelsynth_sidescroller \
  --version v2.1.0
```

---

## Example: Publishing a Blender Module

### Step 1: Package Module

```bash
# Directory structure
custom_validator_module/
├── __init__.py
├── validator.py
├── config/
│   └── validation_rules.json
├── README.md
├── LICENSE.txt
└── module_manifest.json
```

### Step 2: Create Listing

```bash
marketplace-licensing create-listing \
  --type MODULE \
  --entity-path ./custom_validator_module/ \
  --manifest ./custom_validator_module/module_manifest.json \
  --name "Custom Asset Validator"

# Add commercial per-seat license
marketplace-licensing add-license \
  --listing-id lst_custom_validator \
  --license-type COMMERCIAL_PER_SEAT \
  --price 99.00 \
  --max-users 5

# Add enterprise site license
marketplace-licensing add-license \
  --listing-id lst_custom_validator \
  --license-type ENTERPRISE_SITE \
  --price 2999.00 \
  --max-users null  # Unlimited

marketplace-licensing publish \
  --listing-id lst_custom_validator \
  --version v1.0.0
```

---

## Managing Your Listings

### View All Your Listings

```bash
marketplace-licensing list-my-listings

# Output:
# ┌────────────────────────────────────────────────────────────┐
# │ Your Listings (3)                                          │
# ├────────────────────────────────────────────────────────────┤
# │ 1. Combat Training Dataset                    512 MB       │
# │    lst_combat_training_v1 · v1.0.0                        │
# │    Downloads: 47 · Revenue: $3,283.00                     │
# │                                                            │
# │ 2. Sidescroller Character Pipeline            2 MB        │
# │    lst_pixelsynth_sidescroller · v2.1.0                   │
# │    Subscribers: 12 · MRR: $588.00                         │
# │                                                            │
# │ 3. Custom Asset Validator                     156 KB      │
# │    lst_custom_validator · v1.0.0                          │
# │    Licenses: 8 · Revenue: $1,192.00                       │
# └────────────────────────────────────────────────────────────┘
```

### Update Listing (Version 2.0)

```bash
# Update dataset with new version
marketplace-licensing update-listing \
  --listing-id lst_combat_training_v1 \
  --entity-path ./combat_training_dataset_v2/ \
  --manifest ./dataset_v2.0.0.json \
  --version v2.0.0 \
  --upgrade-policy FREE_FOR_V1_HOLDERS \
  --release-notes "Added 500 new frames, improved annotations"

# Output:
# ✓ New version created: v2.0.0
# ✓ Upgrade policy: FREE_FOR_V1_HOLDERS
# ✓ All v1.0.0 license holders will be notified
```

### Deprecate Old Version

```bash
marketplace-licensing deprecate-version \
  --listing-id lst_combat_training_v1 \
  --version v1.0.0 \
  --sunset-date 2027-06-01 \
  --reason "Superseded by v2.0.0"

# Output:
# ⚠ Version v1.0.0 marked as deprecated
# ✓ Sunset date: 2027-06-01
# ✓ Users will be notified to upgrade
```

### View Analytics

```bash
marketplace-licensing analytics \
  --listing-id lst_combat_training_v1 \
  --period 30d

# Output:
# ┌────────────────────────────────────────────────────────────┐
# │ Analytics: Combat Training Dataset (Last 30 Days)          │
# ├────────────────────────────────────────────────────────────┤
# │ Downloads:             23                                  │
# │ Active Licenses:       47 (total)                          │
# │ Revenue:               $1,197.00                           │
# │ Avg. Rating:           4.8 / 5.0 (19 reviews)              │
# │                                                            │
# │ License Breakdown:                                         │
# │  • OPEN_ATTRIBUTION:            15 (free)                  │
# │  • COMMERCIAL_PER_PROJECT:      28 ($299 each)             │
# │  • COMMERCIAL_STANDARD:          4 ($799 each)             │
# │                                                            │
# │ Top Countries:                                             │
# │  1. United States (12)                                     │
# │  2. United Kingdom (4)                                     │
# │  3. Germany (3)                                            │
# │                                                            │
# │ Usage Contexts:                                            │
# │  • Local builds: 68%                                       │
# │  • CI/CD: 27%                                              │
# │  • Cloud: 5%                                               │
# └────────────────────────────────────────────────────────────┘
```

---

## Complete Listing Configuration (JSON)

```json
{
  "listing_id": "lst_combat_training_v1",
  "version": "v1.0.0",
  "entity": {
    "type": "DATASET",
    "fingerprint": "8a3f2b7c9d1e5f6a4b8c2d9e1f3a5b7c9d1e5f6a4b8c2d9e1f3a5b7c9d1e5f6a",
    "name": "Combat Training Dataset",
    "description": "High-quality combat motion dataset with 1000+ annotated frames for ML training",
    "version": "v1.0.0",
    "file_size_bytes": 536870912,
    "artifact_url": "https://cdn.mayskull.io/datasets/combat_training_v1.0.0.zip"
  },
  "creator": {
    "creator_id": "creator_yourstudio",
    "name": "YourStudio",
    "url": "https://yourstudio.io",
    "email": "contact@yourstudio.io",
    "reputation_score": 92.5,
    "verified": true
  },
  "license_options": [
    {
      "license_type": "OPEN_ATTRIBUTION",
      "pricing": {
        "model": "free",
        "amount": 0.00,
        "currency": "USD"
      },
      "terms": {
        "commercial_use": true,
        "modification_allowed": true,
        "redistribution_allowed": false,
        "attribution_required": true,
        "usage_restrictions": {},
        "technical_restrictions": {
          "offline_allowed": true,
          "ci_cd_allowed": true
        }
      }
    },
    {
      "license_type": "COMMERCIAL_PER_PROJECT",
      "pricing": {
        "model": "one_time",
        "amount": 299.00,
        "currency": "USD"
      },
      "terms": {
        "commercial_use": true,
        "modification_allowed": true,
        "redistribution_allowed": false,
        "attribution_required": true,
        "usage_restrictions": {
          "max_projects": 1,
          "industry_restrictions": ["gambling", "adult", "weapons_training"]
        },
        "technical_restrictions": {
          "offline_allowed": true,
          "ci_cd_allowed": true
        }
      }
    },
    {
      "license_type": "COMMERCIAL_STANDARD",
      "pricing": {
        "model": "one_time",
        "amount": 799.00,
        "currency": "USD"
      },
      "terms": {
        "commercial_use": true,
        "modification_allowed": true,
        "redistribution_allowed": false,
        "attribution_required": false,
        "usage_restrictions": {
          "max_projects": null,
          "industry_restrictions": ["gambling", "adult"]
        },
        "technical_restrictions": {
          "offline_allowed": true,
          "ci_cd_allowed": true
        }
      }
    }
  ],
  "pricing": {
    "starting_price": 0.00,
    "currency": "USD"
  },
  "metadata": {
    "tags": ["combat", "animation", "training", "ml", "dataset", "poses"],
    "category": "Datasets_Training",
    "preview_images": [
      "https://yourstudio.io/previews/combat_sample_01.png",
      "https://yourstudio.io/previews/combat_sample_02.png"
    ],
    "documentation_url": "https://yourstudio.io/docs/combat_training_dataset",
    "compatible_engines": ["Blender", "Unity", "Godot", "Unreal"],
    "blender_version_min": "3.6",
    "quality_rating": 4.8,
    "total_downloads": 47,
    "total_reviews": 19
  },
  "publishing": {
    "published_at": "2026-01-04T15:00:00Z",
    "updated_at": "2026-01-04T15:00:00Z",
    "status": "published"
  }
}
```

---

**Next Steps**:
1. Create your entity (asset/dataset/pipeline/module)
2. Use `marketplace-licensing create-listing` to initialize
3. Configure licenses and pricing
4. Add metadata and previews
5. Upload and publish
6. Monitor analytics and iterate

**Support**: support@mayskull.io  
**Documentation**: https://docs.mayskull.io/marketplace
