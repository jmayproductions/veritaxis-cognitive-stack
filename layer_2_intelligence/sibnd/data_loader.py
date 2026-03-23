"""SIBND — Data Loader."""
from __future__ import annotations
from .models import SIBNDRegistry, NetworkRecord, BPSRecord, CIRecord, NDRecord, NetworkOrigin


def populate_sibnd_registry(r: SIBNDRegistry) -> None:
    _seed_networks(r); _seed_bps(r); _seed_ci(r); _seed_nd(r)


def _seed_networks(r: SIBNDRegistry) -> None:
    for n in [
        NetworkRecord("ira_2016",             "IRA 2016 US Election Operation",     NetworkOrigin.STATE_SPONSORED, "Russian Internet Research Agency interference in 2016 US election.", 3814,  "Twitter/Facebook"),
        NetworkRecord("pro_china_twitter",    "Pro-China Twitter Network",           NetworkOrigin.STATE_SPONSORED, "CCP-linked accounts promoting Chinese state narratives globally.",   150000,"Twitter"),
        NetworkRecord("anti_ukraine_telegram","Anti-Ukraine Telegram Bot Network",   NetworkOrigin.STATE_SPONSORED, "Coordinated Russian/proxy bot network pushing anti-Ukraine content.", 50000, "Telegram"),
        NetworkRecord("election_astroturf",   "Election Integrity Astroturf",        NetworkOrigin.DOMESTIC,        "Domestic political astroturfing around election integrity claims.",  25000, "Twitter"),
        NetworkRecord("covid_disinfo",        "COVID Disinformation Network",        NetworkOrigin.COMMERCIAL,      "Commercially-motivated anti-vaccine/COVID disinfo amplification.",  80000, "Facebook"),
        NetworkRecord("climate_denial_bots",  "Climate Denial Bot Cluster",         NetworkOrigin.UNKNOWN,         "Automated accounts pushing climate denial and delay narratives.",    12000, "Twitter"),
    ]:
        r.networks[n.network_id] = n


def _seed_bps(r: SIBNDRegistry) -> None:
    for rec in [
        BPSRecord("ira_2016",             88, 82, 90),
        BPSRecord("pro_china_twitter",    78, 75, 80),
        BPSRecord("anti_ukraine_telegram",82, 85, 78),
        BPSRecord("election_astroturf",   65, 70, 62),
        BPSRecord("covid_disinfo",        72, 68, 75),
        BPSRecord("climate_denial_bots",  55, 58, 60),
    ]:
        rec.derive(); r.bps_records[rec.network_id] = rec


def _seed_ci(r: SIBNDRegistry) -> None:
    for rec in [
        CIRecord("ira_2016",             85, 88, 82),
        CIRecord("pro_china_twitter",    72, 78, 70),
        CIRecord("anti_ukraine_telegram",80, 82, 85),
        CIRecord("election_astroturf",   60, 65, 68),
        CIRecord("covid_disinfo",        65, 70, 62),
        CIRecord("climate_denial_bots",  50, 55, 48),
    ]:
        rec.derive(); r.ci_records[rec.network_id] = rec


def _seed_nd(r: SIBNDRegistry) -> None:
    for rec in [
        NDRecord("ira_2016",             72, 78, 75),
        NDRecord("pro_china_twitter",    65, 70, 68),
        NDRecord("anti_ukraine_telegram",80, 85, 78),
        NDRecord("election_astroturf",   55, 58, 52),
        NDRecord("covid_disinfo",        60, 65, 58),
        NDRecord("climate_denial_bots",  45, 48, 42),
    ]:
        rec.derive(); r.nd_records[rec.network_id] = rec
