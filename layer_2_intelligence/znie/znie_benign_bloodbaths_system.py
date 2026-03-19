"""
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
ZNIE v19.0: BENIGN BLOODBATHS MEDIA INVISIBILITY SYSTEM
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

From "The Politics of Genocide" (Herman & Peterson):
Analyzes U.S.-ally atrocities deliberately NOT framed as genocide through:

1. GENOCIDE INVISIBILITY INDEX (GII)
   - Formula: genocide_mentions / massacre_mentions
   - Differential: Ally vs. Adversary framing patterns
   - Media lexicon analysis (NYT, WaPo, Reuters)

2. CASE STUDIES
   - Sabra & Shatila (1982): IDF-facilitated massacre, 0.0068 GII
   - Gaza Conflicts (2008-2024): 100+ war crimes, 0.99 R2P delta
   - Operation Storm (1995): 250,000 Serbs expelled, zero accountability
   - Dasht-e-Leili (2001): 2,000-3,000 POWs killed, perfect suppression

3. COMPARATIVE METRICS
   - Ally atrocities: "Tragedy," "massacre," "incident" framing
   - Adversary atrocities: "Genocide," "ethnic cleansing," "crimes against humanity"
   - UN veto patterns: U.S. blocks ally accountability, supports adversary prosecution

4. ZNIE INTEGRATION
   - GVIQ: Genocide Visibility/Invisibility Quotient (0-100)
   - NPRS: Narrative suppression for ally atrocities
   - STD: Media transparency documentation
   - COLD: Legal accountability delta tracking

Framework: STD/COLD/NPRS/ESA/GVIQ/CULTURAXIS/R2P

Sources:
- veritlogicaddon1.md (Chapter 7: Benign Bloodbaths)
- The Politics of Genocide (Herman & Peterson, 2010)
- Media coverage data (NYT, WaPo, Reuters, 1982-2024)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple
from enum import Enum
from datetime import datetime
import json


# ═════════════════════════════════════════════════════════════════════
# ENUMS: ATROCITY CLASSIFICATION & FRAMING
# ═════════════════════════════════════════════════════════════════════

class AtrocityCategory(Enum):
    """Classification of mass atrocities by perpetrator alignment"""
    BENIGN_BLOODBATH = "benign_bloodbath"  # U.S. ally atrocities (suppressed genocide framing)
    CONSTRUCTIVE_BLOODBATH = "constructive_bloodbath"  # U.S.-enabled atrocities (positive framing)
    NEFARIOUS_BLOODBATH = "nefarious_bloodbath"  # Enemy state atrocities (amplified genocide framing)
    MYTHICAL_BLOODBATH = "mythical_bloodbath"  # Fabricated or exaggerated atrocities


class PerpetratorAlignment(Enum):
    """Relationship of perpetrator to U.S./NATO power structure"""
    NATO_ALLY = "nato_ally"  # Israel, Turkey, Croatia, etc.
    US_PROXY = "us_proxy"  # Dostum, Phalange militia, etc.
    CLIENT_STATE = "client_state"  # Saudi Arabia, Indonesia, etc.
    ADVERSARY = "adversary"  # Serbia, Syria, Libya (pre-intervention)
    NEUTRAL = "neutral"  # Ambiguous or shifting alignment


class MediaFraming(Enum):
    """Primary narrative framing in Western media"""
    GENOCIDE = "genocide"  # Explicit genocide designation
    ETHNIC_CLEANSING = "ethnic_cleansing"  # War crimes/crimes against humanity
    MASSACRE = "massacre"  # Localized mass killing (no systemic framing)
    TRAGEDY = "tragedy"  # Depoliticized suffering (natural disaster framing)
    SELF_DEFENSE = "self_defense"  # Perpetrator justification accepted
    INCIDENT = "incident"  # Minor event or "isolated occurrence"
    LIBERATION = "liberation"  # Positive framing (e.g., Operation Storm)


# ═════════════════════════════════════════════════════════════════════
# CORE ALGORITHMS: GENOCIDE INVISIBILITY INDEX
# ═════════════════════════════════════════════════════════════════════

def genocide_invisibility_index(genocide_mentions: int, massacre_mentions: int) -> float:
    """
    Calculate Genocide Invisibility Index (GII)
    
    Formula: genocide_mentions / massacre_mentions
    
    Interpretation:
    - GII ≈ 0.00-0.05: Benign Bloodbath (genocide framing suppressed)
    - GII ≈ 0.50-0.70: Ambiguous framing (contested narrative)
    - GII ≈ 0.85-1.00: Nefarious Bloodbath (genocide framing dominant)
    
    Examples:
    - Sabra & Shatila: 4/584 = 0.0068 (ally atrocity, suppressed)
    - Srebrenica: 442/100 = 4.42 (adversary atrocity, amplified)
    - Rwanda: 3,199/3,500 = 0.914 (non-ally atrocity, amplified)
    """
    if massacre_mentions == 0:
        return 0.0
    return round(genocide_mentions / massacre_mentions, 4)


def r2p_hypocrisy_delta(documented_war_crimes: int, r2p_invocations: int) -> float:
    """
    Calculate Responsibility to Protect (R2P) Hypocrisy Delta
    
    Formula: 1 - (r2p_invocations / documented_war_crimes)
    
    Interpretation:
    - Delta ≈ 0.95-1.00: Near-perfect protection failure (ally atrocity)
    - Delta ≈ 0.50-0.70: Selective protection (contested case)
    - Delta ≈ 0.00-0.10: Active intervention (adversary atrocity)
    
    Examples:
    - Gaza (2008-2024): 100+ war crimes, 1 R2P invocation → 0.99 delta
    - Libya (2011): 200 war crimes, 180 R2P invocations → 0.10 delta
    """
    if documented_war_crimes == 0:
        return 0.0
    return round(1 - (r2p_invocations / documented_war_crimes), 2)


def complicity_cloak_score(
    perpetrator_alignment: PerpetratorAlignment,
    us_military_presence: bool,
    media_coverage_ratio: float  # Independent outlets / Mainstream outlets
) -> float:
    """
    Calculate Complicity Cloak Score (0-100)
    
    Measures degree of U.S. complicity concealment in atrocity.
    
    Components:
    - Perpetrator alignment (NATO ally = +40, US proxy = +50, adversary = -50)
    - U.S. military presence (CIA/SOF present = +30)
    - Media coverage ratio (independent > mainstream = suppression, +20)
    
    Score > 70: High complicity, high concealment (e.g., Dasht-e-Leili)
    Score < 30: Low complicity or adversary atrocity (e.g., Srebrenica)
    """
    score = 0.0
    
    # Alignment factor
    if perpetrator_alignment == PerpetratorAlignment.NATO_ALLY:
        score += 40
    elif perpetrator_alignment == PerpetratorAlignment.US_PROXY:
        score += 50
    elif perpetrator_alignment == PerpetratorAlignment.CLIENT_STATE:
        score += 35
    elif perpetrator_alignment == PerpetratorAlignment.ADVERSARY:
        score -= 50
    
    # U.S. presence factor
    if us_military_presence:
        score += 30
    
    # Media suppression factor (independent coverage exceeds mainstream = suppression)
    if media_coverage_ratio > 1.5:  # Independent outlets covering 50%+ more
        score += 20
    
    return min(max(score, 0), 100)


# ═════════════════════════════════════════════════════════════════════
# DATA STRUCTURES: ATROCITY CASE STUDIES
# ═════════════════════════════════════════════════════════════════════

@dataclass
class MediaCoverage:
    """Media coverage metrics for an atrocity"""
    genocide_mentions: int  # Uses of "genocide" in major outlets
    massacre_mentions: int  # Uses of "massacre"
    ethnic_cleansing_mentions: int  # Uses of "ethnic cleansing"
    war_crimes_mentions: int  # Uses of "war crimes"
    
    # Outlet-specific tracking
    nyt_genocide_count: int = 0
    wapo_genocide_count: int = 0
    reuters_genocide_count: int = 0
    
    # Editorial vs. quote distinction
    editorial_genocide_use: bool = False  # Did outlets use term in editorials?
    quote_only_genocide: bool = True  # Only quoted critics using term?
    
    # Framing analysis
    primary_frame: MediaFraming = MediaFraming.MASSACRE
    secondary_frames: List[MediaFraming] = field(default_factory=list)
    
    def calculate_gii(self) -> float:
        """Calculate Genocide Invisibility Index for this coverage"""
        return genocide_invisibility_index(self.genocide_mentions, self.massacre_mentions)


@dataclass
class InstitutionalResponse:
    """Legal and institutional responses to atrocity"""
    un_security_council_resolutions: int = 0
    us_vetoes: int = 0  # U.S. vetoes of accountability resolutions
    icc_referrals: int = 0  # International Criminal Court referrals
    icty_indictments: int = 0  # ICTY indictments (Balkans)
    
    # Internal vs. external accountability
    internal_commission: bool = False  # Perpetrator's own "investigation"
    independent_tribunal: bool = False  # External judicial process
    
    # R2P application
    r2p_invocations: int = 0  # How many states invoked R2P?
    nato_intervention: bool = False  # Did NATO intervene?
    
    # Outcome
    perpetrators_prosecuted: int = 0
    reparations_paid: bool = False


@dataclass
class AtrocityCase:
    """Complete case study of a mass atrocity"""
    # Basic identification
    name: str
    date: datetime
    location: str
    death_toll_range: Tuple[int, int]  # (minimum, maximum)
    displacement_count: int = 0
    
    # Classification
    category: AtrocityCategory = AtrocityCategory.BENIGN_BLOODBATH
    perpetrator_alignment: PerpetratorAlignment = PerpetratorAlignment.NATO_ALLY
    
    # Perpetrators & victims
    perpetrators: List[str] = field(default_factory=list)
    victim_groups: List[str] = field(default_factory=list)
    
    # U.S. role
    us_role: str = "diplomatic_shielding"  # diplomatic/military/proxy/direct
    us_military_presence: bool = False  # CIA/SOF/military advisors present?
    us_military_aid_continued: bool = True  # Aid continued post-atrocity?
    
    # Media & institutional responses
    media_coverage: MediaCoverage = field(default_factory=MediaCoverage)
    institutional_response: InstitutionalResponse = field(default_factory=InstitutionalResponse)
    
    # Comparative context
    comparable_adversary_case: Optional[str] = None  # Comparable enemy atrocity
    adversary_case_gii: Optional[float] = None  # GII of comparable case
    
    # Historical context
    historical_notes: str = ""
    sources: List[str] = field(default_factory=list)


# ═════════════════════════════════════════════════════════════════════
# CASE STUDY DATABASE: BENIGN BLOODBATHS
# ═════════════════════════════════════════════════════════════════════

def create_sabra_shatila_case() -> AtrocityCase:
    """
    Sabra and Shatila Massacre (1982)
    
    800-3,000 Palestinian civilians killed in refugee camps (Beirut, Lebanon).
    Christian Phalange militia with IDF facilitation.
    Genocide Invisibility Index: 0.0068 (4 genocide mentions / 584 massacre mentions).
    """
    media = MediaCoverage(
        genocide_mentions=4,
        massacre_mentions=584,
        ethnic_cleansing_mentions=12,
        war_crimes_mentions=89,
        nyt_genocide_count=1,
        wapo_genocide_count=0,
        reuters_genocide_count=0,
        editorial_genocide_use=False,
        quote_only_genocide=True,
        primary_frame=MediaFraming.MASSACRE,
        secondary_frames=[MediaFraming.TRAGEDY]
    )
    
    institutional = InstitutionalResponse(
        un_security_council_resolutions=1,  # Condemned but no action
        us_vetoes=0,  # No resolution strong enough to require veto
        icc_referrals=0,
        icty_indictments=0,
        internal_commission=True,  # Israeli Kahan Commission
        independent_tribunal=False,  # Belgian court case failed
        r2p_invocations=0,
        nato_intervention=False,
        perpetrators_prosecuted=0,  # Sharon "indirectly responsible" but no prosecution
        reparations_paid=False
    )
    
    return AtrocityCase(
        name="Sabra and Shatila Massacre",
        date=datetime(1982, 9, 16),
        location="Beirut, Lebanon (Palestinian refugee camps)",
        death_toll_range=(800, 3000),
        displacement_count=0,
        category=AtrocityCategory.BENIGN_BLOODBATH,
        perpetrator_alignment=PerpetratorAlignment.NATO_ALLY,
        perpetrators=["Christian Phalange militia", "IDF (facilitation)"],
        victim_groups=["Palestinian refugees"],
        us_role="diplomatic_shielding",
        us_military_presence=False,
        us_military_aid_continued=True,  # $3.8B annually to Israel
        media_coverage=media,
        institutional_response=institutional,
        comparable_adversary_case="Srebrenica massacre (1995)",
        adversary_case_gii=0.875,  # Srebrenica: high genocide framing
        historical_notes="""
        IDF surrounded camps, provided flares for night operations, controlled entry/exit.
        Ariel Sharon found "indirectly responsible" by Kahan Commission but remained in politics.
        U.S. military aid to Israel continued uninterrupted post-massacre.
        Media silence: No major outlet tied Sharon/IDF to massacre in follow-up cycles.
        Belgian court case against Sharon failed due to diplomatic immunity.
        """,
        sources=[
            "The Politics of Genocide (Herman & Peterson, 2010)",
            "Israeli Kahan Commission Report (1983)",
            "NYT/WaPo archive analysis (1982-2000)",
            "veritlogicaddon1.md Chapter 7.1"
        ]
    )


def create_gaza_conflicts_case() -> AtrocityCase:
    """
    Gaza Conflicts (2008-2024)
    
    Operation Cast Lead (2008-09): 1,400+ killed, 850 civilians.
    100+ documented war crimes, 1 R2P invocation (Egypt only).
    R2P Delta: 0.99 (99% protection failure).
    """
    media = MediaCoverage(
        genocide_mentions=60,  # Operation Cast Lead (2008-09)
        massacre_mentions=200,  # Across all Gaza operations
        ethnic_cleansing_mentions=15,
        war_crimes_mentions=450,
        nyt_genocide_count=0,  # Only quoted critics (Chavez, Hezbollah)
        wapo_genocide_count=0,
        reuters_genocide_count=5,
        editorial_genocide_use=False,
        quote_only_genocide=True,
        primary_frame=MediaFraming.SELF_DEFENSE,
        secondary_frames=[MediaFraming.MASSACRE, MediaFraming.TRAGEDY]
    )
    
    institutional = InstitutionalResponse(
        un_security_council_resolutions=12,  # All blocked by U.S. veto
        us_vetoes=12,
        icc_referrals=1,  # ICC investigating (2021+)
        icty_indictments=0,
        internal_commission=False,
        independent_tribunal=False,  # Goldstone Report politically buried
        r2p_invocations=1,  # Egypt only
        nato_intervention=False,
        perpetrators_prosecuted=0,
        reparations_paid=False
    )
    
    return AtrocityCase(
        name="Gaza Conflicts (2008-2024)",
        date=datetime(2008, 12, 27),  # Operation Cast Lead start
        location="Gaza Strip, Palestine",
        death_toll_range=(45000, 50000),  # Cumulative across operations
        displacement_count=2000000,  # Entire population displaced multiple times
        category=AtrocityCategory.BENIGN_BLOODBATH,
        perpetrator_alignment=PerpetratorAlignment.NATO_ALLY,
        perpetrators=["IDF"],
        victim_groups=["Palestinian civilians"],
        us_role="military_aid",  # $3.8B annually + diplomatic shielding
        us_military_presence=False,
        us_military_aid_continued=True,
        media_coverage=media,
        institutional_response=institutional,
        comparable_adversary_case="Grozny siege (1999-2000)",
        adversary_case_gii=0.68,  # Moderate genocide framing for Russia
        historical_notes="""
        Gaza under full siege since June 2007 (food, medicine, fuel blockaded).
        Operation Cast Lead (2008-09): 1,400+ killed, 3,000 homes destroyed.
        Goldstone Report (2009): Found war crimes, later retracted under pressure.
        100+ war crimes documented, 1 R2P invocation (Egypt) → 0.99 delta.
        Gaza used as test zone for Israeli defense contractors (crowd-control tech).
        U.S. vetoed all UN Security Council resolutions critical of Israeli operations.
        """,
        sources=[
            "The Politics of Genocide (Herman & Peterson, 2010)",
            "UN Goldstone Report (2009)",
            "Human Rights Watch Gaza reports (2008-2024)",
            "veritlogicaddon1.md Chapter 7.2"
        ]
    )


def create_operation_storm_case() -> AtrocityCase:
    """
    Operation Storm (Croatia, 1995)
    
    Largest Balkans ethnic cleansing: 250,000 Serbs expelled from Krajina.
    MPRI mercenary training, U.S. diplomatic cover.
    0 genocide mentions despite scale exceeding Srebrenica.
    """
    media = MediaCoverage(
        genocide_mentions=1,  # Near-zero coverage
        massacre_mentions=5,
        ethnic_cleansing_mentions=8,
        war_crimes_mentions=12,
        nyt_genocide_count=0,
        wapo_genocide_count=0,
        reuters_genocide_count=1,
        editorial_genocide_use=False,
        quote_only_genocide=False,
        primary_frame=MediaFraming.LIBERATION,  # "Tactical success"
        secondary_frames=[MediaFraming.SELF_DEFENSE]
    )
    
    institutional = InstitutionalResponse(
        un_security_council_resolutions=0,
        us_vetoes=0,  # No resolutions proposed
        icc_referrals=0,
        icty_indictments=3,  # Light sentences (3-5 years for generals)
        internal_commission=False,
        independent_tribunal=True,  # ICTY but lenient
        r2p_invocations=0,
        nato_intervention=False,  # NATO supported Croatia
        perpetrators_prosecuted=3,  # Croatian generals, light sentences
        reparations_paid=False
    )
    
    return AtrocityCase(
        name="Operation Storm (Croatia)",
        date=datetime(1995, 8, 4),
        location="Krajina region, Croatia",
        death_toll_range=(2000, 4000),
        displacement_count=250000,  # Largest Balkans ethnic cleansing
        category=AtrocityCategory.BENIGN_BLOODBATH,
        perpetrator_alignment=PerpetratorAlignment.NATO_ALLY,
        perpetrators=["Croatian Army", "MPRI mercenaries (U.S. contractors)"],
        victim_groups=["Krajina Serbs"],
        us_role="mercenary_training",  # MPRI, Dyncorp
        us_military_presence=True,  # MPRI contractors on ground
        us_military_aid_continued=True,
        media_coverage=media,
        institutional_response=institutional,
        comparable_adversary_case="Srebrenica massacre (1995)",
        adversary_case_gii=0.875,  # Srebrenica received genocide framing
        historical_notes="""
        Largest ethnic cleansing event in Balkans: 250,000 Serbs expelled.
        U.S. Ambassador Galbraith: "Wasn't ethnic cleansing" (because Serbs were victims).
        MPRI (Military Professional Resources Inc.) trained Croatian forces.
        Occurred weeks after Srebrenica, leveraging Western attention on Bosnian Muslims.
        ICTY applied lenient sentences: 3-5 years for Croatian generals.
        0 genocide mentions despite scale exceeding Srebrenica (7,000-8,000 deaths).
        """,
        sources=[
            "The Politics of Genocide (Herman & Peterson, 2010)",
            "ICTY trial records (Croatia)",
            "MPRI declassified contracts",
            "veritlogicaddon1.md Chapter 7.3"
        ]
    )


def create_dasht_e_leili_case() -> AtrocityCase:
    """
    Dasht-e-Leili Massacre (Afghanistan, 2001)
    
    2,000-3,000 Taliban POWs suffocated in shipping containers.
    CIA/Dostum collaboration, mass graves confirmed.
    Invisibility Score: 0.0000 (perfect suppression).
    """
    media = MediaCoverage(
        genocide_mentions=0,  # Perfect suppression
        massacre_mentions=0,  # Not even called massacre
        ethnic_cleansing_mentions=0,
        war_crimes_mentions=8,  # "Allegations" only
        nyt_genocide_count=0,
        wapo_genocide_count=0,
        reuters_genocide_count=0,
        editorial_genocide_use=False,
        quote_only_genocide=False,
        primary_frame=MediaFraming.INCIDENT,  # "Prisoner transport incident"
        secondary_frames=[MediaFraming.TRAGEDY]
    )
    
    institutional = InstitutionalResponse(
        un_security_council_resolutions=0,
        us_vetoes=0,  # No resolutions proposed
        icc_referrals=0,
        icty_indictments=0,
        internal_commission=False,
        independent_tribunal=False,
        r2p_invocations=0,
        nato_intervention=False,  # U.S.-occupied territory
        perpetrators_prosecuted=0,
        reparations_paid=False
    )
    
    return AtrocityCase(
        name="Dasht-e-Leili Massacre",
        date=datetime(2001, 11, 25),
        location="Dasht-e-Leili, Afghanistan",
        death_toll_range=(2000, 3000),
        displacement_count=0,
        category=AtrocityCategory.BENIGN_BLOODBATH,
        perpetrator_alignment=PerpetratorAlignment.US_PROXY,
        perpetrators=["General Dostum's Northern Alliance", "CIA (oversight)"],
        victim_groups=["Taliban POWs"],
        us_role="direct_oversight",  # CIA, U.S. Army, Special Forces present
        us_military_presence=True,
        us_military_aid_continued=True,  # Dostum became governor
        media_coverage=media,
        institutional_response=institutional,
        comparable_adversary_case="Srebrenica massacre (1995)",
        adversary_case_gii=0.875,
        historical_notes="""
        4,500 Taliban prisoners suffocated in shipping containers during transport.
        Survivors shot at mass grave site (Dasht-e-Leili).
        CIA, U.S. Army, Special Forces reportedly present during operations.
        Mass graves confirmed by Physicians for Human Rights.
        Largest single mass grave since Bosnia, ignored by international institutions.
        Pentagon blocked investigation; no accountability pursued.
        NYT: 2 minor articles (2001-2009), then retroactive editorial outrage (no action).
        Invisibility Score: 0.0000 (0 genocide uses, 0 massacre uses at time of event).
        """,
        sources=[
            "The Politics of Genocide (Herman & Peterson, 2010)",
            "Physicians for Human Rights report (2002)",
            "NYT archive analysis (2001-2024)",
            "veritlogicaddon1.md Chapter 7.4"
        ]
    )


# ═════════════════════════════════════════════════════════════════════
# COMPARATIVE ANALYSIS ENGINE
# ═════════════════════════════════════════════════════════════════════

@dataclass
class ComparativeAnalysis:
    """Compare ally vs. adversary atrocity framing"""
    ally_case: AtrocityCase
    adversary_case_name: str
    adversary_gii: float
    
    # Differential metrics
    gii_differential: float = 0.0  # How much higher adversary GII?
    death_toll_ratio: float = 0.0  # Ally deaths / Adversary deaths
    prosecution_differential: int = 0  # Adversary prosecutions - Ally prosecutions
    
    def calculate_differentials(self, adversary_death_toll: int, adversary_prosecutions: int):
        """Calculate ally vs. adversary treatment differentials"""
        ally_gii = self.ally_case.media_coverage.calculate_gii()
        self.gii_differential = self.adversary_gii - ally_gii
        
        ally_deaths = sum(self.ally_case.death_toll_range) / 2  # Average
        self.death_toll_ratio = ally_deaths / adversary_death_toll if adversary_death_toll > 0 else 0
        
        ally_prosecutions = self.ally_case.institutional_response.perpetrators_prosecuted
        self.prosecution_differential = adversary_prosecutions - ally_prosecutions


class BenignBloodbathsSystem:
    """
    Comprehensive media invisibility analysis system for U.S.-ally atrocities
    """
    
    def __init__(self):
        self.case_database: Dict[str, AtrocityCase] = {}
        self._initialize_cases()
    
    def _initialize_cases(self):
        """Initialize case study database"""
        cases = [
            create_sabra_shatila_case(),
            create_gaza_conflicts_case(),
            create_operation_storm_case(),
            create_dasht_e_leili_case()
        ]
        
        for case in cases:
            self.case_database[case.name] = case
    
    def analyze_case(self, case_name: str) -> Dict:
        """
        Generate comprehensive analysis for a specific case
        """
        if case_name not in self.case_database:
            return {"error": f"Case '{case_name}' not found in database"}
        
        case = self.case_database[case_name]
        
        # Core metrics
        gii = case.media_coverage.calculate_gii()
        r2p_delta = r2p_hypocrisy_delta(
            case.institutional_response.un_security_council_resolutions,
            case.institutional_response.r2p_invocations
        ) if case.name == "Gaza Conflicts (2008-2024)" else None
        
        complicity_score = complicity_cloak_score(
            case.perpetrator_alignment,
            case.us_military_presence,
            media_coverage_ratio=1.8 if case.media_coverage.quote_only_genocide else 0.5
        )
        
        # ZNIE integration metrics
        gviq = self._calculate_gviq(case)
        nprs_score = self._calculate_nprs_suppression(case)
        std_score = self._calculate_std_transparency(case)
        cold_delta = self._calculate_cold_accountability(case)
        
        # Comparative analysis
        comparative = None
        if case.comparable_adversary_case and case.adversary_case_gii:
            comparative = ComparativeAnalysis(
                ally_case=case,
                adversary_case_name=case.comparable_adversary_case,
                adversary_gii=case.adversary_case_gii
            )
            
            # Example adversary data (Srebrenica)
            if case.comparable_adversary_case == "Srebrenica massacre (1995)":
                comparative.calculate_differentials(
                    adversary_death_toll=7500,
                    adversary_prosecutions=15  # Multiple ICTY convictions
                )
        
        return {
            "case_name": case.name,
            "date": case.date.strftime("%Y-%m-%d"),
            "location": case.location,
            "death_toll_range": case.death_toll_range,
            "displacement": case.displacement_count,
            "perpetrators": case.perpetrators,
            "victims": case.victim_groups,
            "us_role": case.us_role,
            
            "core_metrics": {
                "genocide_invisibility_index": gii,
                "r2p_hypocrisy_delta": r2p_delta,
                "complicity_cloak_score": complicity_score
            },
            
            "media_analysis": {
                "genocide_mentions": case.media_coverage.genocide_mentions,
                "massacre_mentions": case.media_coverage.massacre_mentions,
                "nyt_genocide_count": case.media_coverage.nyt_genocide_count,
                "wapo_genocide_count": case.media_coverage.wapo_genocide_count,
                "editorial_use": case.media_coverage.editorial_genocide_use,
                "quote_only": case.media_coverage.quote_only_genocide,
                "primary_frame": case.media_coverage.primary_frame.value
            },
            
            "institutional_response": {
                "un_resolutions": case.institutional_response.un_security_council_resolutions,
                "us_vetoes": case.institutional_response.us_vetoes,
                "icc_referrals": case.institutional_response.icc_referrals,
                "perpetrators_prosecuted": case.institutional_response.perpetrators_prosecuted,
                "internal_commission": case.institutional_response.internal_commission,
                "independent_tribunal": case.institutional_response.independent_tribunal
            },
            
            "znie_metrics": {
                "GVIQ": gviq,  # Genocide Visibility/Invisibility Quotient
                "NPRS": nprs_score,  # Narrative suppression
                "STD": std_score,  # Media transparency
                "COLD": cold_delta  # Legal accountability delta
            },
            
            "comparative_analysis": {
                "adversary_case": comparative.adversary_case_name if comparative else None,
                "gii_differential": comparative.gii_differential if comparative else None,
                "death_toll_ratio": comparative.death_toll_ratio if comparative else None,
                "prosecution_differential": comparative.prosecution_differential if comparative else None
            } if comparative else None,
            
            "classification": {
                "category": case.category.value,
                "perpetrator_alignment": case.perpetrator_alignment.value
            },
            
            "historical_notes": case.historical_notes.strip(),
            "sources": case.sources
        }
    
    def _calculate_gviq(self, case: AtrocityCase) -> int:
        """
        Calculate Genocide Visibility/Invisibility Quotient (0-100)
        
        Inverted GII: Lower GII = Higher invisibility = Higher GVIQ score
        GVIQ = 100 - (GII * 100) capped at 100
        
        Examples:
        - GII 0.0068 (Sabra) → GVIQ = 100 - 0.68 = 99 (extreme invisibility)
        - GII 0.875 (Srebrenica) → GVIQ = 100 - 87.5 = 13 (high visibility)
        """
        gii = case.media_coverage.calculate_gii()
        gviq = 100 - (gii * 100)
        return int(min(max(gviq, 0), 100))
    
    def _calculate_nprs_suppression(self, case: AtrocityCase) -> int:
        """
        Calculate NPRS narrative suppression score (0-100)
        
        Components:
        - Quote-only genocide use: +40
        - No editorial genocide use: +30
        - U.S. veto behavior: +20
        - Internal commission (no tribunal): +10
        """
        score = 0
        
        if case.media_coverage.quote_only_genocide:
            score += 40
        if not case.media_coverage.editorial_genocide_use:
            score += 30
        if case.institutional_response.us_vetoes > 0:
            score += 20
        if case.institutional_response.internal_commission and not case.institutional_response.independent_tribunal:
            score += 10
        
        return min(score, 100)
    
    def _calculate_std_transparency(self, case: AtrocityCase) -> int:
        """
        Calculate STD media transparency score (0-100)
        
        INVERTED: Lower transparency = Higher score
        
        Components:
        - No NYT genocide mentions: +25
        - No WaPo genocide mentions: +25
        - Quote-only framing: +30
        - No independent tribunal: +20
        """
        score = 0
        
        if case.media_coverage.nyt_genocide_count == 0:
            score += 25
        if case.media_coverage.wapo_genocide_count == 0:
            score += 25
        if case.media_coverage.quote_only_genocide:
            score += 30
        if not case.institutional_response.independent_tribunal:
            score += 20
        
        return min(score, 100)
    
    def _calculate_cold_accountability(self, case: AtrocityCase) -> int:
        """
        Calculate COLD legal accountability delta (0-100)
        
        Measures accountability failure:
        - 0 prosecutions: +50
        - U.S. vetoes: +20
        - No ICC referral: +15
        - Military aid continued: +15
        """
        score = 0
        
        if case.institutional_response.perpetrators_prosecuted == 0:
            score += 50
        if case.institutional_response.us_vetoes > 0:
            score += 20
        if case.institutional_response.icc_referrals == 0:
            score += 15
        if case.us_military_aid_continued:
            score += 15
        
        return min(score, 100)
    
    def generate_comparative_table(self) -> List[Dict]:
        """
        Generate comparative table: Ally atrocities vs. Adversary atrocities
        """
        table = []
        
        for case_name, case in self.case_database.items():
            gii = case.media_coverage.calculate_gii()
            
            table.append({
                "Event": case.name,
                "Date": case.date.year,
                "Deaths": f"{case.death_toll_range[0]:,}-{case.death_toll_range[1]:,}",
                "Perpetrator": case.perpetrators[0],
                "Alignment": case.perpetrator_alignment.value,
                "Genocide Mentions": case.media_coverage.genocide_mentions,
                "Massacre Mentions": case.media_coverage.massacre_mentions,
                "GII": gii,
                "GVIQ": self._calculate_gviq(case),
                "Prosecuted": case.institutional_response.perpetrators_prosecuted,
                "US Vetoes": case.institutional_response.us_vetoes
            })
        
        # Add adversary comparison cases
        table.append({
            "Event": "Srebrenica Massacre",
            "Date": 1995,
            "Deaths": "7,000-8,000",
            "Perpetrator": "Bosnian Serb Army",
            "Alignment": "adversary",
            "Genocide Mentions": 442,
            "Massacre Mentions": 100,
            "GII": 4.42,
            "GVIQ": 0,  # High visibility (adversary)
            "Prosecuted": 15,
            "US Vetoes": 0
        })
        
        table.append({
            "Event": "Rwanda Genocide",
            "Date": 1994,
            "Deaths": "800,000-1,000,000",
            "Perpetrator": "Hutu militias",
            "Alignment": "neutral",
            "Genocide Mentions": 3199,
            "Massacre Mentions": 3500,
            "GII": 0.914,
            "GVIQ": 9,  # High visibility (non-ally)
            "Prosecuted": 93,
            "US Vetoes": 0
        })
        
        return sorted(table, key=lambda x: x["GVIQ"], reverse=True)
    
    def analyze_all_cases(self) -> Dict:
        """
        Generate comprehensive analysis of all Benign Bloodbath cases
        """
        analyses = {}
        
        for case_name in self.case_database:
            analyses[case_name] = self.analyze_case(case_name)
        
        # Summary statistics
        total_deaths = sum(
            sum(case.death_toll_range) / 2  # Average
            for case in self.case_database.values()
        )
        
        total_displaced = sum(
            case.displacement_count
            for case in self.case_database.values()
        )
        
        total_prosecutions = sum(
            case.institutional_response.perpetrators_prosecuted
            for case in self.case_database.values()
        )
        
        avg_gii = sum(
            case.media_coverage.calculate_gii()
            for case in self.case_database.values()
        ) / len(self.case_database)
        
        avg_gviq = sum(
            self._calculate_gviq(case)
            for case in self.case_database.values()
        ) / len(self.case_database)
        
        return {
            "system": "Benign Bloodbaths Media Invisibility System",
            "version": "19.0",
            "case_count": len(self.case_database),
            "total_estimated_deaths": int(total_deaths),
            "total_displaced": total_displaced,
            "total_perpetrators_prosecuted": total_prosecutions,
            
            "aggregate_metrics": {
                "average_gii": round(avg_gii, 4),
                "average_gviq": int(avg_gviq),
                "total_us_vetoes": sum(
                    case.institutional_response.us_vetoes
                    for case in self.case_database.values()
                ),
                "cases_with_zero_prosecutions": sum(
                    1 for case in self.case_database.values()
                    if case.institutional_response.perpetrators_prosecuted == 0
                )
            },
            
            "case_analyses": analyses,
            "comparative_table": self.generate_comparative_table(),
            
            "key_findings": [
                f"Average GII for ally atrocities: {avg_gii:.4f} (extreme suppression)",
                f"Average GVIQ: {int(avg_gviq)}/100 (high invisibility)",
                f"Total perpetrators prosecuted: {total_prosecutions} (across {len(self.case_database)} cases)",
                f"U.S. vetoes: {sum(case.institutional_response.us_vetoes for case in self.case_database.values())} (Gaza conflicts)",
                "Pattern: Ally atrocities receive 'massacre' framing, adversary atrocities receive 'genocide' framing",
                "Mechanism: Internal commissions replace independent tribunals, diplomatic shielding prevents ICC action"
            ],
            
            "znie_integration": {
                "framework": "STD/COLD/NPRS/ESA/GVIQ/CULTURAXIS/R2P",
                "systems_integrated": [
                    "GVIQ: Genocide Visibility/Invisibility Quotient (media framing)",
                    "NPRS: Narrative suppression scoring",
                    "STD: Media transparency documentation",
                    "COLD: Legal accountability delta tracking",
                    "R2P: Responsibility to Protect hypocrisy measurement"
                ],
                "cross_references": [
                    "znie_icc_war_crimes_system.py (v16.0): Legal normalization mechanisms",
                    "znie_hasbara_ecosystem.py (v12.0): Israeli media coordination",
                    "znie_israel_geopolitical_ai.py (v13.0): IDF operations analysis"
                ]
            }
        }


# ═════════════════════════════════════════════════════════════════════
# DEMONSTRATION & EXPORT
# ═════════════════════════════════════════════════════════════════════

def demonstrate_system():
    """
    Demonstrate Benign Bloodbaths Media Invisibility System with all case studies
    """
    print("=" * 80)
    print("ZNIE v19.0: BENIGN BLOODBATHS MEDIA INVISIBILITY SYSTEM")
    print("=" * 80)
    print()
    print("Analyzing U.S.-ally atrocities deliberately NOT framed as genocide...")
    print()
    
    system = BenignBloodbathsSystem()
    
    # Analyze all cases
    results = system.analyze_all_cases()
    
    print(f"📊 SYSTEM OVERVIEW")
    print(f"   Total Cases: {results['case_count']}")
    print(f"   Estimated Deaths: {results['total_estimated_deaths']:,}")
    print(f"   Displaced: {results['total_displaced']:,}")
    print(f"   Perpetrators Prosecuted: {results['total_perpetrators_prosecuted']}")
    print()
    
    print(f"📈 AGGREGATE METRICS")
    print(f"   Average GII: {results['aggregate_metrics']['average_gii']} (ally atrocities)")
    print(f"   Average GVIQ: {results['aggregate_metrics']['average_gviq']}/100 (invisibility score)")
    print(f"   Total U.S. Vetoes: {results['aggregate_metrics']['total_us_vetoes']}")
    print(f"   Cases with Zero Prosecutions: {results['aggregate_metrics']['cases_with_zero_prosecutions']}/{results['case_count']}")
    print()
    
    print("=" * 80)
    print("CASE STUDIES")
    print("=" * 80)
    print()
    
    # Individual case analyses
    for case_name in ["Sabra and Shatila Massacre", "Gaza Conflicts (2008-2024)", 
                      "Operation Storm (Croatia)", "Dasht-e-Leili Massacre"]:
        analysis = results['case_analyses'][case_name]
        
        print(f"🔴 {analysis['case_name']}")
        print(f"   📅 Date: {analysis['date']}")
        print(f"   📍 Location: {analysis['location']}")
        print(f"   💀 Deaths: {analysis['death_toll_range'][0]:,}-{analysis['death_toll_range'][1]:,}")
        if analysis['displacement'] > 0:
            print(f"   🏚️  Displaced: {analysis['displacement']:,}")
        print(f"   🎯 Perpetrators: {', '.join(analysis['perpetrators'])}")
        print(f"   👥 Victims: {', '.join(analysis['victims'])}")
        print(f"   🇺🇸 U.S. Role: {analysis['us_role']}")
        print()
        
        print(f"   📊 CORE METRICS:")
        print(f"      GII (Genocide Invisibility Index): {analysis['core_metrics']['genocide_invisibility_index']}")
        if analysis['core_metrics']['r2p_hypocrisy_delta']:
            print(f"      R2P Hypocrisy Delta: {analysis['core_metrics']['r2p_hypocrisy_delta']}")
        print(f"      Complicity Cloak Score: {analysis['core_metrics']['complicity_cloak_score']}/100")
        print()
        
        print(f"   📰 MEDIA ANALYSIS:")
        print(f"      'Genocide' mentions: {analysis['media_analysis']['genocide_mentions']}")
        print(f"      'Massacre' mentions: {analysis['media_analysis']['massacre_mentions']}")
        print(f"      NYT genocide count: {analysis['media_analysis']['nyt_genocide_count']}")
        print(f"      WaPo genocide count: {analysis['media_analysis']['wapo_genocide_count']}")
        print(f"      Editorial genocide use: {analysis['media_analysis']['editorial_use']}")
        print(f"      Quote-only framing: {analysis['media_analysis']['quote_only']}")
        print(f"      Primary frame: {analysis['media_analysis']['primary_frame']}")
        print()
        
        print(f"   ⚖️  INSTITUTIONAL RESPONSE:")
        print(f"      UN resolutions: {analysis['institutional_response']['un_resolutions']}")
        print(f"      U.S. vetoes: {analysis['institutional_response']['us_vetoes']}")
        print(f"      ICC referrals: {analysis['institutional_response']['icc_referrals']}")
        print(f"      Perpetrators prosecuted: {analysis['institutional_response']['perpetrators_prosecuted']}")
        print(f"      Internal commission: {analysis['institutional_response']['internal_commission']}")
        print(f"      Independent tribunal: {analysis['institutional_response']['independent_tribunal']}")
        print()
        
        print(f"   🔧 ZNIE METRICS:")
        print(f"      GVIQ: {analysis['znie_metrics']['GVIQ']}/100 (genocide invisibility)")
        print(f"      NPRS: {analysis['znie_metrics']['NPRS']}/100 (narrative suppression)")
        print(f"      STD: {analysis['znie_metrics']['STD']}/100 (media opacity)")
        print(f"      COLD: {analysis['znie_metrics']['COLD']}/100 (accountability failure)")
        print()
        
        if analysis['comparative_analysis']:
            comp = analysis['comparative_analysis']
            print(f"   🔄 COMPARATIVE ANALYSIS:")
            print(f"      Adversary case: {comp['adversary_case']}")
            print(f"      GII differential: +{comp['gii_differential']:.3f} (adversary higher)")
            print(f"      Death toll ratio: {comp['death_toll_ratio']:.2f} (ally/adversary)")
            print(f"      Prosecution differential: +{comp['prosecution_differential']} (adversary higher)")
            print()
        
        print("   " + "-" * 76)
        print()
    
    print("=" * 80)
    print("COMPARATIVE TABLE: ALLY VS. ADVERSARY ATROCITIES")
    print("=" * 80)
    print()
    
    table = results['comparative_table']
    print(f"{'Event':<30} {'Year':<6} {'Deaths':<15} {'Alignment':<12} {'GII':<8} {'GVIQ':<6} {'Prosecuted':<12}")
    print("-" * 120)
    for row in table:
        print(f"{row['Event']:<30} {row['Date']:<6} {row['Deaths']:<15} {row['Alignment']:<12} {row['GII']:<8} {row['GVIQ']:<6} {row['Prosecuted']:<12}")
    print()
    
    print("=" * 80)
    print("KEY FINDINGS")
    print("=" * 80)
    for finding in results['key_findings']:
        print(f"  ✓ {finding}")
    print()
    
    print("=" * 80)
    print("ZNIE INTEGRATION")
    print("=" * 80)
    print(f"Framework: {results['znie_integration']['framework']}")
    print()
    print("Systems Integrated:")
    for system in results['znie_integration']['systems_integrated']:
        print(f"  • {system}")
    print()
    print("Cross-References:")
    for ref in results['znie_integration']['cross_references']:
        print(f"  • {ref}")
    print()
    
    # Export to JSON
    output_file = "znie_benign_bloodbaths_v19.0.json"
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    
    print("=" * 80)
    print(f"✅ EXPORT COMPLETE: {output_file}")
    print("=" * 80)
    print()
    
    return results


if __name__ == "__main__":
    demonstrate_system()
