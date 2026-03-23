"""
OpenSecrets Adapter
====================
Translates OpenSecrets campaign finance data into Politigon signal dataclasses.

Live API: https://www.opensecrets.org/api/
    Env var: OPENSECRETS_API_KEY

Data sources:
    - getCandContrib — top contributors by candidate
    - candSummary    — total raised, PAC vs. individual breakdown
    - candIndustry   — industry sector contribution breakdown
    - memPFDprofile  — personal financial disclosure

In offline/mock mode (default): returns synthetic signals based on
provided scalar inputs — no network calls made.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Optional

from ..corruption_engine import CCHISignals, GFSSignals


@dataclass
class OpenSecretsRaw:
    """Raw financial data as returned by OpenSecrets API (or provided manually)."""
    candidate_id: str = ""
    cycle: str = "2024"

    # Funding breakdown (all as percentages 0-100)
    corp_pac_pct: float = 0.0          # % from corporate PACs
    leadership_pac_pct: float = 0.0   # % from leadership PACs
    small_donor_pct: float = 0.0      # % from donors < $200
    large_donor_pct: float = 0.0      # % from donors >= $200

    # Dark money signals
    outside_spending_total_m: float = 0.0  # $M total outside spending for candidate
    dark_money_groups_m: float = 0.0       # $M from 501(c)(4) dark money groups

    # Astroturf signals
    bundled_donations_m: float = 0.0       # $M in bundled donations
    llc_donor_count: int = 0              # LLC-named small donors (fake grassroots)

    # Vote alignment (manually cross-referenced or from VoteSmart)
    donor_vote_alignment_pct: float = 0.0
    vote_flips_after_donation: int = 0

    # Fundraising time (% of schedule devoted to fundraising)
    fundraising_time_pct: float = 0.0

    # Scandal
    ethics_violations: int = 0

    @property
    def dark_money_pct(self) -> float:
        """Estimate dark money % of total as outside + dark money groups proportion."""
        total_outside = self.outside_spending_total_m or 0.001
        return min(100.0, (self.dark_money_groups_m / total_outside) * 100.0)

    @property
    def llc_donor_pct(self) -> float:
        """LLC donors as percent of total donor count (rough astroturf signal)."""
        return min(100.0, self.llc_donor_count * 2.5)  # each LLC = 2.5% proxy


class OpenSecretsAdapter:
    """
    Convert OpenSecrets data to Politigon signal dataclasses.

    Usage (offline/mock):
        raw = OpenSecretsRaw(corp_pac_pct=45, dark_money_groups_m=2.1, ...)
        adapter = OpenSecretsAdapter()
        cchi, gfs = adapter.to_signals(raw)

    Usage (live API — requires OPENSECRETS_API_KEY):
        adapter = OpenSecretsAdapter(api_key=os.getenv("OPENSECRETS_API_KEY"))
        raw = adapter.fetch("N00007360", cycle="2024")  # Nancy Pelosi CID example
        cchi, gfs = adapter.to_signals(raw)
    """

    def __init__(self, api_key: Optional[str] = None):
        self._api_key = api_key or os.getenv("OPENSECRETS_API_KEY")

    def to_signals(self, raw: OpenSecretsRaw) -> tuple[CCHISignals, GFSSignals]:
        """Convert OpenSecretsRaw → (CCHISignals, GFSSignals)."""
        cchi = CCHISignals(
            corp_pac_pct=raw.corp_pac_pct,
            dark_money_pct=raw.dark_money_pct,
            small_donor_pct=raw.small_donor_pct,
            donor_vote_alignment_pct=raw.donor_vote_alignment_pct,
            vote_flips=raw.vote_flips_after_donation,
            fundraising_time_pct=raw.fundraising_time_pct,
            scandal_count=raw.ethics_violations,
        )
        gfs = GFSSignals(
            llc_donor_pct=raw.llc_donor_pct,
            dark_money_overlap_pct=raw.dark_money_pct,
            # Other GFS fields need additional data sources
        )
        return cchi, gfs

    def fetch(self, candidate_id: str, cycle: str = "2024") -> OpenSecretsRaw:
        """
        Fetch live data from OpenSecrets API.
        Requires OPENSECRETS_API_KEY environment variable.
        Returns OpenSecretsRaw populated from API responses.
        """
        if not self._api_key:
            raise EnvironmentError(
                "OPENSECRETS_API_KEY not set. "
                "Get a key at https://www.opensecrets.org/api/admin/index.php"
            )
        try:
            import urllib.request
            import json as _json

            base = "https://www.opensecrets.org/api/"

            def _get(method, extra=""):
                url = (f"{base}?method={method}&cid={candidate_id}"
                       f"&cycle={cycle}&apikey={self._api_key}&output=json{extra}")
                with urllib.request.urlopen(url, timeout=10) as r:
                    return _json.loads(r.read())

            summary = _get("candSummary")["response"]["summary"]["@attributes"]
            industries = _get("candIndustry")["response"]["industries"]["industry"]

            total_raised = float(summary.get("total", 0) or 0)
            pac_total = float(summary.get("pacs", 0) or 0)
            indiv_total = float(summary.get("indivs", 0) or 0)
            small_indiv = float(summary.get("small_indivs", 0) or 0)

            corp_pac = sum(
                float(i.get("total", 0))
                for i in (industries if isinstance(industries, list) else [industries])
                if i.get("@attributes", {}).get("real_code", "").startswith("Z")
            )

            raw = OpenSecretsRaw(
                candidate_id=candidate_id,
                cycle=cycle,
                corp_pac_pct=round(corp_pac / max(total_raised, 1) * 100, 1),
                small_donor_pct=round(small_indiv / max(total_raised, 1) * 100, 1),
                large_donor_pct=round((indiv_total - small_indiv) / max(total_raised, 1) * 100, 1),
            )
            return raw

        except Exception as e:
            raise RuntimeError(f"OpenSecrets API call failed: {e}") from e
