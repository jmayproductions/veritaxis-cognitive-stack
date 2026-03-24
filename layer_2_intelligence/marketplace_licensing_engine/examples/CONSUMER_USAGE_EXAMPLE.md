# MarketplaceLicensingLayer - Consumer Usage Example

This example demonstrates the complete workflow for consumers to discover, purchase, and use licensed entities from the MaySkull marketplace.

## Example 1: Discovering & Using a Free Dataset (Open Attribution)

### Step 1: Search Marketplace

```bash
# Search for combat datasets
marketplace-licensing search \
  --type DATASET \
  --tags combat,animation \
  --license-type OPEN_ATTRIBUTION

# Output:
# ┌────────────────────────────────────────────────────────────┐
# │ Search Results: Datasets (3 found)                         │
# ├────────────────────────────────────────────────────────────┤
# │ 1. Combat Training Dataset v1.0.0                   FREE   │
# │    By YourStudio · 512 MB · ⭐ 4.8 (19 reviews)            │
# │    1000+ annotated combat poses                            │
# │    License: OPEN_ATTRIBUTION                               │
# │    lst_combat_training_v1                                  │
# │                                                            │
# │ 2. Fighting Moves Dataset v2.3.0                    FREE   │
# │    By FightAnimStudio · 1.2 GB · ⭐ 4.6 (34 reviews)       │
# │    2500+ fighting animations                               │
# │    License: OPEN_ATTRIBUTION                               │
# │    lst_fighting_moves_v2                                   │
# │                                                            │
# │ 3. Martial Arts Poses v1.5.0                        FREE   │
# │    By AnimationHub · 256 MB · ⭐ 4.9 (12 reviews)          │
# │    500+ martial arts poses                                 │
# │    License: OPEN_ATTRIBUTION                               │
# │    lst_martial_arts_poses                                  │
# └────────────────────────────────────────────────────────────┘
```

### Step 2: View Listing Details

```bash
marketplace-licensing show \
  --listing-id lst_combat_training_v1

# Output:
# ┌────────────────────────────────────────────────────────────┐
# │ Combat Training Dataset                                    │
# │ v1.0.0 · By YourStudio                                     │
# ├────────────────────────────────────────────────────────────┤
# │ Description:                                               │
# │ High-quality combat motion dataset with 1000+ annotated    │
# │ frames for ML training and game development.               │
# │                                                            │
# │ Includes:                                                  │
# │  • 1000+ PNG frames (1920x1080)                           │
# │  • JSON pose annotations                                   │
# │  • Blender source files                                    │
# │  • Documentation & examples                                │
# │                                                            │
# │ License Options:                                           │
# │  1. OPEN_ATTRIBUTION                             FREE      │
# │     ✓ Commercial use allowed                              │
# │     ✓ Modifications allowed                               │
# │     ✓ Attribution required                                │
# │     ✗ Redistribution not allowed                          │
# │                                                            │
# │  2. COMMERCIAL_PER_PROJECT                      $299.00    │
# │     ✓ Commercial use                                      │
# │     ✓ Single project                                      │
# │     ✓ Attribution required                                │
# │     ⚠ Industry restrictions apply                         │
# │                                                            │
# │  3. COMMERCIAL_STANDARD                         $799.00    │
# │     ✓ Commercial use                                      │
# │     ✓ Unlimited projects                                  │
# │     ✗ Attribution optional                                │
# │                                                            │
# │ Restrictions:                                              │
# │  ⚠ Not for use in: gambling, adult, weapons_training      │
# │                                                            │
# │ Documentation: https://yourstudio.io/docs/combat_dataset   │
# │ Preview: https://yourstudio.io/previews/combat            │
# └────────────────────────────────────────────────────────────┘
```

### Step 3: Acquire Free License

```bash
# Acquire open attribution license (free)
marketplace-licensing acquire \
  --listing-id lst_combat_training_v1 \
  --license-type OPEN_ATTRIBUTION \
  --accept-terms

# Output:
# ✓ License acquired successfully
#
# License Details:
#   License ID: lic_a8f3c9d2e1b4f5a6
#   Type: OPEN_ATTRIBUTION
#   Entity: Combat Training Dataset v1.0.0
#   Cost: FREE
#
# ⚠ IMPORTANT: Attribution Required
#   Include in your game credits:
#   "Combat Training Dataset by YourStudio (yourstudio.io)"
#
# License stored in: ~/.mayskull/licenses.vault
```

### Step 4: Download Dataset

```bash
# Download dataset artifacts
marketplace-licensing download \
  --license-id lic_a8f3c9d2e1b4f5a6 \
  --output ./datasets/combat_training/

# Output:
# ✓ Verifying license...
# ✓ Downloading Combat Training Dataset v1.0.0...
#   [████████████████████████████████] 100% (512 MB / 512 MB)
# ✓ Verifying fingerprint...
# ✓ Fingerprint matches: 8a3f2b7c...5f6a
# ✓ Download complete
# ✓ Dataset extracted to: ./datasets/combat_training/
#
# Next steps:
#   1. Review README.md for usage instructions
#   2. Include attribution in your project
#   3. Start building!
```

### Step 5: Use Dataset in Your Project

```python
# your_ml_training.py
from marketplace_licensing import validate_license_or_block, EntityType
from pathlib import Path

# Validate license before using dataset
dataset_path = Path("./datasets/combat_training/dataset_v1.0.0.json")

outcome = validate_license_or_block(
    entity_path=dataset_path,
    entity_type=EntityType.DATASET,
    usage_context="local"
)

if outcome.granted:
    print("✓ License valid - proceeding with training")
    
    # Display compliance notes
    for note in outcome.compliance_notes:
        print(f"  ⚠ {note}")
    
    # Your ML training code here
    train_model(dataset_path)
else:
    print(f"✗ License denied: {outcome.denial_reason}")
    print(f"  Acquire license at: {outcome.purchase_url}")
```

**Output**:
```
✓ License valid - proceeding with training
  ⚠ Attribution required: Combat Training Dataset by YourStudio (yourstudio.io)
```

---

## Example 2: Purchasing a Commercial License (Per-Project)

### Step 1: Purchase License

```bash
# Purchase commercial per-project license
marketplace-licensing purchase \
  --listing-id lst_combat_training_v1 \
  --license-type COMMERCIAL_PER_PROJECT \
  --project-id my_indie_game \
  --project-name "Blade Warriors"

# Output:
# ┌────────────────────────────────────────────────────────────┐
# │ Purchase Summary                                           │
# ├────────────────────────────────────────────────────────────┤
# │ Entity: Combat Training Dataset v1.0.0                     │
# │ License: COMMERCIAL_PER_PROJECT                            │
# │ Project: Blade Warriors (my_indie_game)                    │
# │                                                            │
# │ Price: $299.00 USD                                         │
# │ Tax: $0.00                                                 │
# │ Total: $299.00 USD                                         │
# │                                                            │
# │ Terms:                                                     │
# │  ✓ Commercial use allowed                                 │
# │  ✓ Modifications allowed                                  │
# │  ✓ Bound to single project                                │
# │  ✓ Attribution required                                   │
# │  ✓ CI/CD allowed                                          │
# │  ✓ Offline usage allowed                                  │
# │                                                            │
# │ Restrictions:                                              │
# │  ⚠ Cannot be used in: gambling, adult, weapons_training   │
# │                                                            │
# │ Proceed with purchase? [y/N]:
```

```bash
# Confirm purchase
y

# Output:
# ✓ Processing payment...
# ✓ Payment successful (Transaction: txn_8a3f2b7c)
# ✓ License issued: lic_b9d4e1a2f3c5b6a7
# ✓ License activated for project: Blade Warriors
# ✓ License stored in vault
#
# Receipt: https://marketplace.mayskull.io/receipts/txn_8a3f2b7c
```

### Step 2: Activate License for Your Project

```bash
# Activate license (already done during purchase)
marketplace-licensing activate \
  --license-id lic_b9d4e1a2f3c5b6a7 \
  --entity-path ./datasets/combat_training/

# Output:
# ✓ License activated
# ✓ Bound to project: Blade Warriors (my_indie_game)
# ✓ Ready to use in local and CI/CD environments
```

### Step 3: Use in CI/CD Pipeline

```yaml
# .github/workflows/build.yml
name: Build Game

on: [push]

jobs:
  build:
    runs-on: ubuntu-latest
    
    steps:
      - uses: actions/checkout@v3
      
      # Activate MaySkull licenses for CI/CD
      - name: Activate Licenses
        env:
          MAYSKULL_LICENSE_TOKEN: ${{ secrets.MAYSKULL_LICENSE_TOKEN }}
        run: |
          marketplace-licensing activate \
            --token $MAYSKULL_LICENSE_TOKEN \
            --context ci_cd \
            --machine-id ${{ runner.name }}
      
      # Verify license
      - name: Verify Dataset License
        run: |
          marketplace-licensing verify \
            --entity-path ./datasets/combat_training/dataset_v1.0.0.json \
            --context ci_cd
      
      # Build game (license automatically validated)
      - name: Build Game
        run: |
          python build_game.py \
            --dataset ./datasets/combat_training/ \
            --output ./build/
```

**GitHub Actions Output**:
```
✓ License activated for CI/CD
✓ License: lic_b9d4e1a2f3c5b6a7
✓ Type: COMMERCIAL_PER_PROJECT
✓ Project: Blade Warriors (my_indie_game)
✓ Context: ci_cd
✓ Machine: github-runner-42
✓ License valid - build can proceed
```

---

## Example 3: Using Subscription License (Monthly)

### Step 1: Subscribe to Pipeline

```bash
# Subscribe to PixelSynth pipeline
marketplace-licensing subscribe \
  --listing-id lst_pixelsynth_sidescroller \
  --license-type SUBSCRIPTION_MONTHLY \
  --payment-method card_1234

# Output:
# ┌────────────────────────────────────────────────────────────┐
# │ Subscription Summary                                       │
# ├────────────────────────────────────────────────────────────┤
# │ Pipeline: Sidescroller Character Pipeline v2.1.0           │
# │ License: SUBSCRIPTION_MONTHLY                              │
# │                                                            │
# │ Price: $49.00 USD/month                                    │
# │ Billing: Monthly (auto-renew)                              │
# │ First charge: Today                                        │
# │ Next charge: 2026-02-04                                    │
# │                                                            │
# │ Includes:                                                  │
# │  ✓ Full pipeline access                                   │
# │  ✓ Unlimited builds                                       │
# │  ✓ CI/CD support                                          │
# │  ✓ Priority support                                       │
# │  ✓ Auto-updates                                           │
# │                                                            │
# │ Confirm subscription? [y/N]:
```

```bash
y

# Output:
# ✓ Subscription created: sub_pixelsynth_monthly_a8f3
# ✓ Initial payment processed: $49.00
# ✓ License issued: lic_c1d2e3f4a5b6c7d8
# ✓ Pipeline downloaded to: ~/.mayskull/pipelines/sidescroller_v2.1.0/
# ✓ Ready to use
#
# Next billing: 2026-02-04
# Manage subscription: https://marketplace.mayskull.io/subscriptions
```

### Step 2: Use Pipeline

```bash
# Run pipeline with subscription license
blender --background --python run_pipeline.py -- \
  --pipeline ~/.mayskull/pipelines/sidescroller_v2.1.0/config.json \
  --character ./characters/hero.blend \
  --output ./sprites/

# Output:
# ✓ Validating pipeline license...
# ✓ Subscription active: sub_pixelsynth_monthly_a8f3
# ✓ Valid until: 2026-02-04
# ✓ License valid - starting pipeline...
#
# [Pipeline executes...]
```

### Step 3: Monitor Subscription

```bash
# View subscription details
marketplace-licensing subscription-info \
  --subscription-id sub_pixelsynth_monthly_a8f3

# Output:
# ┌────────────────────────────────────────────────────────────┐
# │ Subscription: Sidescroller Character Pipeline              │
# │ sub_pixelsynth_monthly_a8f3                                │
# ├────────────────────────────────────────────────────────────┤
# │ Status: Active                                             │
# │ Started: 2026-01-04                                        │
# │ Current period: 2026-01-04 to 2026-02-04                   │
# │ Auto-renew: Enabled                                        │
# │                                                            │
# │ Usage this period:                                         │
# │  Builds: 23 / unlimited                                    │
# │  Last used: 2026-01-10 14:32                               │
# │                                                            │
# │ Billing:                                                   │
# │  Amount: $49.00 USD/month                                  │
# │  Payment method: •••• 1234                                 │
# │  Next charge: 2026-02-04 ($49.00)                          │
# │                                                            │
# │ Actions:                                                   │
# │  • Update payment method                                   │
# │  • Cancel subscription                                     │
# │  • Upgrade to annual (save 20%)                            │
# └────────────────────────────────────────────────────────────┘
```

---

## Example 4: Enterprise Site License

### Step 1: Request Enterprise License

```bash
# Contact sales for enterprise license
marketplace-licensing request-enterprise \
  --listing-id lst_combat_training_v1 \
  --organization "ACME Game Studios" \
  --seats 50 \
  --sites 1 \
  --email enterprise@acmegames.com

# Output:
# ✓ Enterprise inquiry submitted
# ✓ Sales team will contact you within 24 hours
# ✓ Inquiry ID: inq_enterprise_a8f3c9d2
#
# Or contact directly:
#   Email: enterprise@mayskull.io
#   Phone: +1 (555) 123-4567
```

### Step 2: Activate Site License (After Purchase)

```bash
# IT admin activates site license
marketplace-licensing activate-site-license \
  --license-id lic_enterprise_site_acme \
  --site-id acme_studio_hq \
  --site-name "ACME HQ - San Francisco" \
  --network-cidr 10.0.0.0/24

# Output:
# ✓ Site license activated
# ✓ Site: ACME HQ - San Francisco
# ✓ Network: 10.0.0.0/24
# ✓ Max seats: Unlimited
# ✓ Coverage: All MaySkull entities
#
# Employee machines on network 10.0.0.0/24 will
# automatically discover and use this license.
```

### Step 3: Employee Auto-Discovery

```bash
# Employee workstation (on 10.0.0.0/24 network)
# Automatically discovers site license

marketplace-licensing status

# Output:
# ✓ Connected to site license: ACME HQ - San Francisco
# ✓ License type: ENTERPRISE_SITE
# ✓ Coverage: All MaySkull entities
# ✓ Unlimited seats (47 active)
# ✓ Expires: 2027-01-04
#
# Available entities:
#  • Combat Training Dataset v1.0.0
#  • Sidescroller Character Pipeline v2.1.0
#  • Custom Asset Validator v1.0.0
#  • ... (all marketplace entities)
```

---

## Example 5: Offline Usage (Grace Period)

### Scenario: Working on a plane without internet

```bash
# Before going offline, sync licenses
marketplace-licensing sync

# Output:
# ✓ Syncing licenses from remote...
# ✓ Downloaded 3 license updates
# ✓ Verified 5 active licenses
# ✓ Last sync: 2026-01-10 08:00:00 UTC
#
# ⚠ Offline grace period: 30 days
#   You can work offline for 30 days before
#   re-validation is required.
```

```bash
# Later: Working offline
# Use entity normally

blender --background --python build_dataset.py -- \
  --dataset ./datasets/combat_training/

# Output:
# ⚠ Offline mode detected
# ✓ Validating license offline...
# ✓ License: lic_b9d4e1a2f3c5b6a7
# ✓ Grace period remaining: 28 days
# ✓ License valid - proceeding
#
# [Build continues normally]
```

```bash
# Check offline status
marketplace-licensing offline-status

# Output:
# ⚠ Offline Mode Active
#
# Last online sync: 2026-01-10 08:00:00 UTC (2 days ago)
# Grace period remaining: 28 days
#
# Active licenses (offline):
#  1. lic_b9d4e1a2f3c5b6a7 (Combat Training Dataset)
#     Grace remaining: 28 days
#
#  2. lic_c1d2e3f4a5b6c7d8 (Sidescroller Pipeline)
#     Grace remaining: 28 days
#
# ⚠ Reconnect to internet within 28 days to avoid
#   license validation failures.
#
# Queued usage logs: 5 (will sync when online)
```

---

## Managing Your Licenses

### List All Owned Licenses

```bash
marketplace-licensing list-licenses

# Output:
# ┌────────────────────────────────────────────────────────────┐
# │ Your Licenses (3)                                          │
# ├────────────────────────────────────────────────────────────┤
# │ 1. Combat Training Dataset v1.0.0                          │
# │    lic_b9d4e1a2f3c5b6a7                                    │
# │    Type: COMMERCIAL_PER_PROJECT                            │
# │    Project: Blade Warriors                                 │
# │    Status: Active · Expires: Never                         │
# │    Used: 23 times · Last: 2026-01-10                       │
# │                                                            │
# │ 2. Sidescroller Character Pipeline v2.1.0                  │
# │    lic_c1d2e3f4a5b6c7d8                                    │
# │    Type: SUBSCRIPTION_MONTHLY                              │
# │    Status: Active · Renews: 2026-02-04                     │
# │    Used: 47 times · Last: 2026-01-10                       │
# │                                                            │
# │ 3. Custom Asset Validator v1.0.0                           │
# │    lic_d2e3f4a5b6c7d8e9                                    │
# │    Type: COMMERCIAL_PER_SEAT                               │
# │    Seats: 1 / 5                                            │
# │    Status: Active · Expires: Never                         │
# │    Used: 12 times · Last: 2026-01-08                       │
# └────────────────────────────────────────────────────────────┘
```

### Export License Vault (Backup)

```bash
# Export licenses for backup
marketplace-licensing export-vault \
  --output ./backups/licenses_backup_20260110.vault \
  --encrypt \
  --password

# Output:
# Enter encryption password: ********
# Confirm password: ********
#
# ✓ Exporting 3 licenses...
# ✓ Encrypting vault...
# ✓ Vault exported: ./backups/licenses_backup_20260110.vault
#
# ⚠ Store this file securely
#   It contains your license tokens
```

### Import License Vault (Restore)

```bash
# Restore licenses from backup
marketplace-licensing import-vault \
  --input ./backups/licenses_backup_20260110.vault \
  --decrypt \
  --password

# Output:
# Enter decryption password: ********
#
# ✓ Decrypting vault...
# ✓ Importing 3 licenses...
# ✓ Verifying licenses online...
# ✓ Licenses restored successfully
```

---

## Troubleshooting

### License Not Found

```bash
marketplace-licensing verify \
  --entity-path ./datasets/combat_training/

# Output:
# ✗ License Violation
#
# Entity: Combat Training Dataset v1.0.0
# Fingerprint: 8a3f2b7c...5f6a
# Error: No valid license found
#
# Acquire license at:
# https://marketplace.mayskull.io/datasets/combat_training
#
# Options:
#  1. FREE: Open Attribution License
#  2. $299: Commercial Per-Project License
#  3. $799: Commercial Standard License
```

### License Expired (Subscription)

```bash
# Subscription expired
marketplace-licensing verify \
  --entity-path ~/.mayskull/pipelines/sidescroller_v2.1.0/

# Output:
# ✗ License Expired
#
# Subscription: sub_pixelsynth_monthly_a8f3
# Expired: 2026-02-04
# Reason: Payment failed
#
# Renew subscription at:
# https://marketplace.mayskull.io/subscriptions/sub_pixelsynth_monthly_a8f3
#
# Or contact support: support@mayskull.io
```

---

**Support**:
- Email: support@mayskull.io
- Discord: https://discord.gg/mayskull
- Documentation: https://docs.mayskull.io/marketplace
