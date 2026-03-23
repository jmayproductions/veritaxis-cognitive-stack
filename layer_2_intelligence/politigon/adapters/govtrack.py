"""
GovTrack Adapter
================
Translates GovTrack vote records and bill sponsorship data into
Politigon signal dataclasses.

Live API: https://www.govtrack.us/api/v2/
    No API key required — public REST API.

Data sources:
    - /vote-voter      — individual member vote records
    - /bill            — bills by sponsor
    - /committee-member — committee membership and activity

In offline/mock mode: accepts manually-provided vote statistics.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import List, Optional

from ..corruption_engine import PLSISignals, PVISignals


@dataclass
class VoteRecord:
    """A single vote cast by a member of congress."""
    bill_id: str = ""
    vote: str = ""              # "Yea", "Nay", "Not Voting", "Present"
    described_position: str = ""  # what the member said they'd do (from campaign)
    party_line: bool = True     # whether this was a party-line vote
    donor_industry: str = ""    # top donor industry for this member at vote time


@dataclass
class GovTrackRaw:
    """Aggregated GovTrack data for a single legislator."""
    member_id: str = ""
    name: str = ""
    party: str = ""
    state: str = ""

    # Bill activity
    bills_sponsored: int = 0
    bills_passed: int = 0             # of sponsored bills
    bills_cosponsored: int = 0

    # Vote analysis
    total_votes: int = 0
    votes_with_party: int = 0         # party-line votes
    votes_against_stated_position: int = 0  # said X, voted Y (manually coded)
    key_vote_absences: int = 0        # missed roll calls on major legislation
    committee_meetings_attended: int = 0
    committee_meetings_scheduled: int = 0

    # Religious/moral framing (from floor speeches — manually provided)
    religious_floor_references_monthly: float = 0.0
    evangelical_appeals: int = 0

    # Constituency flip (different position when home vs DC)
    constituency_flip_rate: float = 0.0   # 0-1

    # Scandal
    scandal_count: int = 0

    @property
    def promise_gap_pct(self) -> float:
        """Percentage of sponsored bills that failed to pass."""
        if self.bills_sponsored == 0:
            return 0.0
        failed = self.bills_sponsored - self.bills_passed
        return round((failed / self.bills_sponsored) * 100, 1)

    @property
    def vote_mismatch_pct(self) -> float:
        if self.total_votes == 0:
            return 0.0
        return round((self.votes_against_stated_position / self.total_votes) * 100, 1)

    @property
    def committee_inactivity_pct(self) -> float:
        if self.committee_meetings_scheduled == 0:
            return 0.0
        missed = self.committee_meetings_scheduled - self.committee_meetings_attended
        return round(max(0, missed / self.committee_meetings_scheduled) * 100, 1)


class GovTrackAdapter:
    """
    Convert GovTrack legislative data to PLSISignals and PVISignals.

    Usage (offline/mock):
        raw = GovTrackRaw(
            member_id="P000197",
            bills_sponsored=50, bills_passed=3,
            total_votes=1000, votes_against_stated_position=120,
            key_vote_absences=15, ...
        )
        adapter = GovTrackAdapter()
        plsi, pvi = adapter.to_signals(raw)

    Usage (live API):
        adapter = GovTrackAdapter()
        raw = adapter.fetch(member_id="P000197")
        plsi, pvi = adapter.to_signals(raw)
    """

    def to_signals(self, raw: GovTrackRaw) -> tuple[PLSISignals, PVISignals]:
        """Convert GovTrackRaw → (PLSISignals, PVISignals)."""
        plsi = PLSISignals(
            promise_gap_pct=raw.promise_gap_pct,
            vote_mismatch_pct=raw.vote_mismatch_pct,
            committee_inactivity_pct=raw.committee_inactivity_pct,
            key_vote_absences=raw.key_vote_absences,
        )
        pvi = PVISignals(
            religious_references_per_month=raw.religious_floor_references_monthly,
            evangelical_appeals=raw.evangelical_appeals,
            vote_mismatch_pct=raw.vote_mismatch_pct,
            scandal_count=raw.scandal_count,
            constituency_flip_rate=raw.constituency_flip_rate,
        )
        return plsi, pvi

    def fetch(self, member_id: str, congress: int = 118) -> GovTrackRaw:
        """
        Fetch vote data from GovTrack REST API (no key required).
        Returns GovTrackRaw with bill/vote statistics.
        """
        try:
            import urllib.request
            import json as _json

            base = "https://www.govtrack.us/api/v2"

            def _get(endpoint, params=""):
                url = f"{base}/{endpoint}?{params}&format=json&limit=100"
                with urllib.request.urlopen(url, timeout=10) as r:
                    return _json.loads(r.read())

            # Fetch bills sponsored by member
            bills_data = _get("bill", f"sponsor={member_id}&congress={congress}")
            bills_total = bills_data.get("meta", {}).get("total_count", 0)
            bills_passed = sum(
                1 for b in bills_data.get("objects", [])
                if b.get("current_status") in ("enacted_signed", "enacted_veto_override")
            )

            # Fetch vote record (last 100 votes)
            votes_data = _get("vote-voter", f"person={member_id}&congress={congress}")
            total_votes = votes_data.get("meta", {}).get("total_count", 0)
            absences = sum(
                1 for v in votes_data.get("objects", [])
                if v.get("option", {}).get("key") in (".", "0")
            )

            return GovTrackRaw(
                member_id=member_id,
                bills_sponsored=bills_total,
                bills_passed=bills_passed,
                total_votes=total_votes,
                key_vote_absences=absences,
            )

        except Exception as e:
            raise RuntimeError(f"GovTrack API call failed: {e}") from e
