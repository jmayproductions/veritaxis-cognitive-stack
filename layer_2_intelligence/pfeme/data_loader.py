"""PFEME — Data Loader."""
from __future__ import annotations
from .models import PFEMERegistry, NarrativeRecord, EIRecord, PSRecord, FBRecord, NarrativeType


def populate_pfeme_registry(r: PFEMERegistry) -> None:
    _seed_narratives(r); _seed_ei(r); _seed_ps(r); _seed_fb(r)


def _seed_narratives(r: PFEMERegistry) -> None:
    for n in [
        NarrativeRecord("jan6_rally_coverage",       "Jan 6 Rally Coverage",             NarrativeType.POLITICAL,     "Media framing Jan 6 as a constitutionally-protected rally.",              "Right-wing media",    2021),
        NarrativeRecord("jan6_insurrection_framing", "Jan 6 Insurrection Framing",       NarrativeType.POLITICAL,     "Media framing Jan 6 as an attempted coup requiring criminal prosecution.", "Mainstream media",    2021),
        NarrativeRecord("inflation_fear_framing",    "Inflation Fear Framing",            NarrativeType.ECONOMIC,      "Cost-of-living crisis coverage emphasizing household economic anxiety.",   "Cable news",          2022),
        NarrativeRecord("covid_mandate_anger",       "COVID Mandate Anger Framing",       NarrativeType.HEALTH_POLICY, "Anti-mandate content framing COVID policy as government overreach.",       "Social media",        2021),
        NarrativeRecord("trump_persecution_narrative","Trump Persecution Narrative",       NarrativeType.POLITICAL,     "Framing of Trump prosecutions as political targeting of opponents.",        "Right-wing media",    2023),
        NarrativeRecord("climate_hope_content",      "Climate Hope Messaging",            NarrativeType.ENVIRONMENTAL, "Optimistic framing of climate solutions, renewable energy progress.",      "Progressive media",   2023),
        NarrativeRecord("immigration_crisis_coverage","Immigration Crisis Coverage",       NarrativeType.SOCIAL,        "Crisis framing of immigration emphasizing disorder and threat.",           "Cable/social media",  2023),
    ]:
        r.narratives[n.narrative_id] = n


def _seed_ei(r: PFEMERegistry) -> None:
    # EI = (emotional_amplitude + activation_strength + cognitive_bypass) / 3
    for rec in [
        EIRecord("jan6_rally_coverage",       48, 52, 55),  # 51.67 HIGH
        EIRecord("jan6_insurrection_framing", 78, 82, 80),  # 80.00 EXTREME
        EIRecord("inflation_fear_framing",    68, 72, 65),  # 68.33 HIGH
        EIRecord("covid_mandate_anger",       75, 80, 78),  # 77.67 EXTREME
        EIRecord("trump_persecution_narrative",70,75, 72),  # 72.33 HIGH
        EIRecord("climate_hope_content",      28, 32, 30),  # 30.00 MODERATE
        EIRecord("immigration_crisis_coverage",72,78, 75),  # 75.00 HIGH
    ]:
        rec.derive(); r.ei_records[rec.narrative_id] = rec


def _seed_ps(r: PFEMERegistry) -> None:
    # PS = (partisan_framing + binary_opposition + us_vs_them) / 3
    for rec in [
        PSRecord("jan6_rally_coverage",       62, 68, 65),  # 65.00 HIGH
        PSRecord("jan6_insurrection_framing", 85, 88, 82),  # 85.00 EXTREME
        PSRecord("inflation_fear_framing",    52, 48, 55),  # 51.67 HIGH
        PSRecord("covid_mandate_anger",       78, 82, 80),  # 80.00 EXTREME
        PSRecord("trump_persecution_narrative",80,85, 82),  # 82.33 EXTREME
        PSRecord("climate_hope_content",      22, 25, 20),  # 22.33 LOW
        PSRecord("immigration_crisis_coverage",75,78, 72),  # 75.00 HIGH
    ]:
        rec.derive(); r.ps_records[rec.narrative_id] = rec


def _seed_fb(r: PFEMERegistry) -> None:
    # FB = (fear_amplification + anger_channeling + narrative_simplification) / 3
    for rec in [
        FBRecord("jan6_rally_coverage",       45, 50, 52),  # 49.00 MODERATE
        FBRecord("jan6_insurrection_framing", 75, 78, 80),  # 77.67 EXTREME
        FBRecord("inflation_fear_framing",    65, 70, 68),  # 67.67 HIGH
        FBRecord("covid_mandate_anger",       72, 75, 78),  # 75.00 HIGH
        FBRecord("trump_persecution_narrative",68,72, 70),  # 70.00 HIGH
        FBRecord("climate_hope_content",      20, 25, 22),  # 22.33 LOW
        FBRecord("immigration_crisis_coverage",70,75, 72),  # 72.33 HIGH
    ]:
        rec.derive(); r.fb_records[rec.narrative_id] = rec
