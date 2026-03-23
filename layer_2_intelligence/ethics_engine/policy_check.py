# policy_check.py

import json
import requests
from typing import List, Dict
from supplemental import ListingPack

# Example banned keywords per platform (expand as needed)
BANNED_WORDS = {
    "ebay": ["ivory", "tobacco", "firearm", "replica", "counterfeit"],
    "etsy": ["ivory", "tobacco", "drug paraphernalia"],
    "poshmark": ["counterfeit", "replica", "fake"],
    "mercari": ["ivory", "tobacco", "weapon"]
}

CPSC_RECALL_URL = "https://www.saferproducts.gov/RestWebServices/Recall?format=json"

def check_banned_keywords(listing: ListingPack) -> Dict[str, List[str]]:
    """
    Check listing titles/descriptions for banned keywords per platform.
    Returns {platform: [violations]}.
    """
    violations = {}
    for platform, banned_list in BANNED_WORDS.items():
        combined_text = (listing.titles.get(platform, "") + " " + listing.descriptions.get(platform, "")).lower()
        found = [word for word in banned_list if word in combined_text]
        if found:
            violations[platform] = found
    return violations

def fetch_cpsc_recalls(limit: int = 500) -> List[Dict]:
    """
    Fetch recent recall data from CPSC.
    """
    try:
        resp = requests.get(CPSC_RECALL_URL, timeout=10)
        if resp.status_code == 200:
            recalls = resp.json()
            return recalls[:limit]
    except Exception as e:
        print("Error fetching CPSC recalls:", e)
    return []

def check_recalls(listing: ListingPack, recalls_data: List[Dict]) -> List[str]:
    """
    Check if listing title/description matches recalled items.
    """
    matches = []
    combined_text = (listing.titles.get("default", "") + " " + listing.descriptions.get("default", "")).lower()
    for recall in recalls_data:
        prod_name = recall.get("ProductName", "").lower()
        if prod_name and prod_name in combined_text:
            matches.append(prod_name)
    return matches

def policy_scan(listing: ListingPack) -> Dict[str, List[str]]:
    """
    Run all policy checks and return results.
    """
    results = {}
    # Check banned keywords
    banned_hits = check_banned_keywords(listing)
    if banned_hits:
        results["banned_keywords"] = banned_hits

    # Check CPSC recalls
    recalls = fetch_cpsc_recalls()
    recall_hits = check_recalls(listing, recalls)
    if recall_hits:
        results["recall_matches"] = recall_hits

    return results
