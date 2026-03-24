import os
from dotenv import load_dotenv

# Load environment variables (if a .env exists, great; otherwise we use fallbacks below)
load_dotenv()

# Core paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
OUTPUT_DIR = os.path.join(BASE_DIR, "output")
CACHE_DIR = os.path.join(BASE_DIR, "cache")

for d in [DATA_DIR, OUTPUT_DIR, CACHE_DIR]:
    os.makedirs(d, exist_ok=True)

# --- eBay API Credentials ---
# Hardcoded fallback App ID (Finding API key) — used if no env var is set
# (This is your Sandbox App ID)
DEFAULT_EBAY_APP_ID = "JordanMa-GrandmaM-SBX-c815b7b88-0729d905"

EBAY_APP_ID = (os.getenv("EBAY_APP_ID") or DEFAULT_EBAY_APP_ID).strip()

# Optional: other platform keys (leave empty if not used)
ETSY_API_KEY = os.getenv("ETSY_API_KEY", "")
MERCARI_API_KEY = os.getenv("MERCARI_API_KEY", "")
POSHMARK_API_KEY = os.getenv("POSHMARK_API_KEY", "")

# Debug confirmation (mask most of the ID)
if EBAY_APP_ID:
    masked = EBAY_APP_ID[:10] + "****"
    print(f"[EBAY API] ✅ App ID set: {masked}")
    if "SBX" in EBAY_APP_ID:
        print("[EBAY API] ℹ️ Detected Sandbox App ID (SBX). Using eBay SANDBOX endpoints.")
else:
    print("[EBAY API] ❌ No App ID set — live comps will NOT work.")

# Feature Flags
ENABLE_BG_REMOVAL = True           # Remove backgrounds from item photos
ENABLE_LABEL_OCR = True            # OCR to read brand/size from labels
ENABLE_PHOTO_CAPTION = True        # AI description from photo
ENABLE_TREND_KEYWORDS = True       # Boost tags with trending search terms

ENABLE_POLICY_CHECK = True
ENABLE_IMAGE_BG_REMOVAL = ENABLE_BG_REMOVAL
