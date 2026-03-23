"""MWVPS — Data Loader: seeds MWVPSRegistry with pre-computed memetic records."""
from __future__ import annotations
from .models import MWVPSRegistry, MemeRecord, VCRecord, MRRecord, CPSRecord, CPRecord, MemeType


def populate_mwvps_registry(r: MWVPSRegistry) -> None:
    _seed_memes(r); _seed_vc(r); _seed_mr(r); _seed_cps(r); _seed_cp(r)


def _seed_memes(r: MWVPSRegistry) -> None:
    for m in [
        MemeRecord("stop_the_steal",    "Stop the Steal",              MemeType.POLITICAL,  "Mass coordinated hashtag denying 2020 election results.",    "Twitter",   2020),
        MemeRecord("dark_brandon",      "Dark Brandon",                MemeType.POLITICAL,  "Ironic pro-Biden power meme reclaimed from opposition.",     "Reddit",    2022),
        MemeRecord("dont_tread_on_me",  "Don't Tread on Me Revival",   MemeType.IDENTITY,   "Gadsden flag imagery re-emerging as liberty/anti-govt meme.","Twitter",   2020),
        MemeRecord("clown_world",       "Clown World",                 MemeType.CULTURAL,   "Nihilistic meme signaling societal absurdity.",              "4chan",     2018),
        MemeRecord("based_redpilled",   "Based & Redpilled",           MemeType.IDENTITY,   "Counter-culture status signal for breaking from consensus.",  "4chan",     2017),
        MemeRecord("let_that_sink_in",  "Let That Sink In",            MemeType.CONTEXTUAL, "Elon carrying sink into Twitter HQ — platform joke.",        "Twitter",   2022),
        MemeRecord("occupy_wall_st",    "Occupy Wall Street Slogan",   MemeType.HISTORICAL, "99% vs 1% framing — historical remnant with low current use.","Twitter",   2011),
    ]:
        r.memes[m.meme_id] = m


def _seed_vc(r: MWVPSRegistry) -> None:
    for rec in [
        VCRecord("stop_the_steal",   78, 82, 75),
        VCRecord("dark_brandon",     55, 60, 52),
        VCRecord("dont_tread_on_me", 45, 48, 42),
        VCRecord("clown_world",      72, 78, 82),
        VCRecord("based_redpilled",  62, 65, 58),
        VCRecord("let_that_sink_in", 35, 42, 30),
        VCRecord("occupy_wall_st",   22, 18, 20),
    ]:
        rec.derive(); r.vc_records[rec.meme_id] = rec


def _seed_mr(r: MWVPSRegistry) -> None:
    for rec in [
        MRRecord("stop_the_steal",   72, 80, 68),
        MRRecord("dark_brandon",     65, 62, 70),
        MRRecord("dont_tread_on_me", 35, 30, 40),
        MRRecord("clown_world",      88, 85, 90),
        MRRecord("based_redpilled",  70, 75, 68),
        MRRecord("let_that_sink_in", 25, 28, 22),
        MRRecord("occupy_wall_st",   30, 25, 28),
    ]:
        rec.derive(); r.mr_records[rec.meme_id] = rec


def _seed_cps(r: MWVPSRegistry) -> None:
    for rec in [
        CPSRecord("stop_the_steal",   70, 75, 72),
        CPSRecord("dark_brandon",     60, 58, 65),
        CPSRecord("dont_tread_on_me", 55, 50, 52),
        CPSRecord("clown_world",      80, 85, 78),
        CPSRecord("based_redpilled",  65, 68, 62),
        CPSRecord("let_that_sink_in", 45, 40, 38),
        CPSRecord("occupy_wall_st",   25, 22, 20),
    ]:
        rec.derive(); r.cps_records[rec.meme_id] = rec


def _seed_cp(r: MWVPSRegistry) -> None:
    for rec in [
        CPRecord("stop_the_steal",   65, 58, 60),
        CPRecord("dark_brandon",     50, 55, 48),
        CPRecord("dont_tread_on_me", 55, 60, 58),
        CPRecord("clown_world",      42, 38, 45),
        CPRecord("based_redpilled",  48, 45, 50),
        CPRecord("let_that_sink_in", 28, 32, 25),
        CPRecord("occupy_wall_st",   38, 42, 35),
    ]:
        rec.derive(); r.cp_records[rec.meme_id] = rec
