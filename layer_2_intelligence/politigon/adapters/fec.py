"""
FEC (Federal Election Commission) Adapter
==========================================
Translates FEC disclosure data into Politigon signal dataclasses.

Live API: https://api.open.fec.gov/v1/
    Env var: FEC_API_KEY
    Free key: https://api.open.fec.gov/developers/

Data sources:
    - /candidate/     — candidate financial summary
    - /schedules/schedule_b/ — disbursements (shell entity detection)
    - /schedules/schedule_e/ — independent expenditures (outside spending)
    - /electioneering/  — electioneering communications (dark money proxy)

In offline mode: accepts FECRaw dataclass directly.
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from typing import Dict, List, Optional

from ..corruption_engine import CCHISignals, LPRSignals, GFSSignals


@dataclass
class IndependentExpenditure:
    """An outside spending record from FEC Schedule E."""
    committee_name: str = ""
    amount: float = 0.0
    support_oppose: str = ""   # "S" (support) or "O" (oppose)
    is_dark_money: bool = False  # True if from 501(c)(4) non-disclosing entity


@dataclass
class FECRaw:
    """
    Aggregated FEC data for a candidate + associated lobbying network.
    Values as of most recent complete cycle.
    """
    candidate_id: str = ""
    cycle: int = 2024

    # Total fundraising
    total_raised_m: float = 0.0
    total_spent_m: float = 0.0

    # PAC breakdown
    pac_contributions_m: float = 0.0
    leadership_pac_m: float = 0.0

    # Dark money / outside spending
    outside_spending_support_m: float = 0.0  # IE supporting candidate
    outside_spending_oppose_m: float = 0.0   # IE opposing candidate
    electioneering_m: float = 0.0            # electioneering comms (dark money)
    non_disclosing_groups_m: float = 0.0     # from groups not disclosing donors

    # Shell entity signals
    shell_entity_count: int = 0              # LLCs/shell corps in disbursement records
    bundler_count: int = 0                   # registered bundlers

    # Revolving door
    revolving_door_staffers: int = 0         # ex-staffers now lobbying for donors
    lobbying_expenditure_m: float = 0.0      # total lobby spend by top donors

    # Media
    media_appearances_funded: int = 0        # paid media appearances

    # Additional LPR signals
    bill_success_rate: float = 0.0           # from GovTrack cross-reference

    @property
    def corp_pac_pct(self) -> float:
        if self.total_raised_m == 0:
            return 0.0
        return min(100.0, (self.pac_contributions_m / self.total_raised_m) * 100)

    @property
    def dark_money_pct(self) -> float:
        total_outside = (
            self.outside_spending_support_m +
            self.electioneering_m +
            self.non_disclosing_groups_m
        )
        if total_outside == 0:
            return 0.0
        return min(100.0, (self.non_disclosing_groups_m / total_outside) * 100)

    @property
    def small_donor_pct(self) -> float:
        """Proxy: 100 - corp_pac_pct - large_donor_pct. Assumes large = 30%."""
        return max(0.0, 100.0 - self.corp_pac_pct - 30.0)

    @property
    def llc_donor_pct(self) -> float:
        return min(100.0, self.shell_entity_count * 3.0)

    @property
    def disclosure_gap_pct(self) -> float:
        """How much of outside spending is non-disclosing."""
        total_outside = max(
            self.outside_spending_support_m + self.electioneering_m +
            self.non_disclosing_groups_m, 0.001
        )
        return min(100.0, (self.non_disclosing_groups_m / total_outside) * 100)


class FECAdapter:
    """
    Convert FEC disclosure data to CCHISignals, LPRSignals, GFSSignals.

    Usage (offline/mock):
        raw = FECRaw(
            candidate_id="H0TX31090",
            total_raised_m=4.2, pac_contributions_m=1.8,
            non_disclosing_groups_m=0.9, shell_entity_count=12,
            revolving_door_staffers=3, lobbying_expenditure_m=2.5,
        )
        adapter = FECAdapter()
        cchi, lpr, gfs = adapter.to_signals(raw)

    Usage (live API — requires FEC_API_KEY):
        adapter = FECAdapter(api_key=os.getenv("FEC_API_KEY"))
        raw = adapter.fetch("H0TX31090", cycle=2024)
        cchi, lpr, gfs = adapter.to_signals(raw)
    """

    def __init__(self, api_key: Optional[str] = None):
        self._api_key = api_key or os.getenv("FEC_API_KEY")

    def to_signals(self, raw: FECRaw) -> tuple[CCHISignals, LPRSignals, GFSSignals]:
        """Convert FECRaw → (CCHISignals, LPRSignals, GFSSignals)."""
        cchi = CCHISignals(
            corp_pac_pct=raw.corp_pac_pct,
            dark_money_pct=raw.dark_money_pct,
            small_donor_pct=raw.small_donor_pct,
        )
        lpr = LPRSignals(
            lobbying_expenditure_m=raw.lobbying_expenditure_m,
            dark_money_pct=raw.dark_money_pct,
            bill_success_rate=raw.bill_success_rate,
            revolving_door_count=raw.revolving_door_staffers,
            shell_entity_count=raw.shell_entity_count,
            media_appearances=raw.media_appearances_funded,
        )
        gfs = GFSSignals(
            llc_donor_pct=raw.llc_donor_pct,
            dark_money_overlap_pct=raw.dark_money_pct,
            disclosure_gap_pct=raw.disclosure_gap_pct,
        )
        return cchi, lpr, gfs

    def fetch(self, candidate_id: str, cycle: int = 2024) -> FECRaw:
        """
        Fetch live data from FEC API.
        Requires FEC_API_KEY environment variable.
        """
        if not self._api_key:
            raise EnvironmentError(
                "FEC_API_KEY not set. "
                "Register at https://api.open.fec.gov/developers/ (free)"
            )
        try:
            import urllib.request
            import json as _json
            import urllib.parse

            base = "https://api.open.fec.gov/v1"

            def _get(endpoint, params: dict):
                params["api_key"] = self._api_key
                qs = urllib.parse.urlencode(params)
                url = f"{base}/{endpoint}?{qs}"
                with urllib.request.urlopen(url, timeout=15) as r:
                    return _json.loads(r.read())

            summary = _get(
                f"candidate/{candidate_id}/totals/",
                {"cycle": cycle, "per_page": 1}
            )
            results = summary.get("results", [{}])
            s = results[0] if results else {}

            total_raised = float(s.get("receipts", 0) or 0) / 1_000_000
            pac_total = float(s.get("contributions_from_other_committees", 0) or 0) / 1_000_000

            ie_data = _get(
                "schedules/schedule_e/totals/by_candidate/",
                {"candidate_id": candidate_id, "cycle": cycle, "per_page": 10}
            )
            support_m = sum(
                float(r.get("total", 0)) for r in ie_data.get("results", [])
                if r.get("support_oppose_indicator") == "S"
            ) / 1_000_000

            return FECRaw(
                candidate_id=candidate_id,
                cycle=cycle,
                total_raised_m=round(total_raised, 2),
                pac_contributions_m=round(pac_total, 2),
                outside_spending_support_m=round(support_m, 2),
            )

        except Exception as e:
            raise RuntimeError(f"FEC API call failed: {e}") from e


class AdapterPipeline:
    """
    Convenience class: combine all three adapters into a unified signal set.
    Each adapter can be provided raw data or None (its signals are skipped).
    """

    def build_all_signals(
        self,
        opensecrets_raw=None,
        govtrack_raw=None,
        fec_raw=None,
    ) -> Dict:
        """
        Returns dict with all available signal dataclasses.
        Only signals with actual data are included.
        """
        from ..corruption_engine import (
            CCHISignals, LPRSignals, PVISignals,
            VMMSignals, GFSSignals, PLSISignals, SVSSSignals
        )

        signals = {
            "cchi": CCHISignals(),
            "lpr": LPRSignals(),
            "pvi": PVISignals(),
            "vmm": VMMSignals(),
            "gfs": GFSSignals(),
            "plsi": PLSISignals(),
            "svss": SVSSSignals(),
        }

        if opensecrets_raw is not None:
            os_adapter = OpenSecretsAdapter()
            cchi_os, gfs_os = os_adapter.to_signals(opensecrets_raw)
            signals["cchi"] = cchi_os
            # GFS: merge opensecrets into gfs
            signals["gfs"].llc_donor_pct = gfs_os.llc_donor_pct
            signals["gfs"].dark_money_overlap_pct = gfs_os.dark_money_overlap_pct

        if govtrack_raw is not None:
            gt_adapter = GovTrackAdapter()
            plsi_gt, pvi_gt = gt_adapter.to_signals(govtrack_raw)
            signals["plsi"] = plsi_gt
            signals["pvi"] = pvi_gt

        if fec_raw is not None:
            fec_adapter = FECAdapter()
            cchi_fec, lpr_fec, gfs_fec = fec_adapter.to_signals(fec_raw)
            # Merge FEC cchi with opensecrets cchi (FEC fills what opensecrets doesn't)
            if opensecrets_raw is None:
                signals["cchi"] = cchi_fec
            else:
                signals["cchi"].dark_money_pct = cchi_fec.dark_money_pct
            signals["lpr"] = lpr_fec
            signals["gfs"].disclosure_gap_pct = gfs_fec.disclosure_gap_pct
            signals["gfs"].llc_donor_pct = max(
                signals["gfs"].llc_donor_pct, gfs_fec.llc_donor_pct
            )

        return signals


# Local import needed for AdapterPipeline
from .opensecrets import OpenSecretsAdapter
from .govtrack import GovTrackAdapter
