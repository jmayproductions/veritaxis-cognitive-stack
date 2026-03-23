"""
BSEWS Data Loader — 5 seeded signals with all 8 record tables.

Pre-computed values (engines will reconfirm on load):

  Signal              | anomaly | CGI   | CPDS  | SLM   | BSL   | Alert
  emerging_pathogen   | 81.67   | 49.5  | 85.0  | 58.63 | 73.63 | ELEVATED
  financial_contagion | 71.67   | 38.25 | 85.71 | 62.74 | 62.13 | ELEVATED
  supply_chain        | 61.67   | 28.0  | 53.33 | 40.33 | 52.0  | WATCH
  political_realign   | 51.67   | 6.0   | 25.0  | 17.25 | 40.13 | WATCH
  disinformation      | 85.33   | 71.25 | 93.75 | 77.5  | 84.67 | CRITICAL

Formulas:
  anomaly_score  = (content + engagement + source_rarity) / 3
  CGI            = (expected - observed) * impact_weight   [clamped 0–100]
  CPDS_raw       = mentions_t3_t5/total  – mentions_t1_t2/total  [-1..+1]
  CPDS_norm      = (cpds_raw + 1) / 2 * 100
  SLM            = (CGI + CPDS_norm + topic_sensitivity + affiliation_exposure) / 4
  BSL            = (anomaly + CGI + CPDS_norm + early_velocity + cross_domain_links) / 5

Archetype rules:
  affiliation >= 60              → RISK_AVERSION
  topic_sens >= 70 & content >= 80 → COMPLEXITY_LAG
  cpds_norm >= 80 & CGI >= 40   → VERIFICATION_DELAY
  40 <= cpds_norm < 80 & CGI<40  → AGENDA_DISPLACEMENT
  else                           → STRUCTURAL_BLIND_SPOT
"""
from __future__ import annotations

from layer_2_intelligence.bsews.models import (
    BSEWSRegistry,
    SignalRecord, AnomalyRecord, CGIRecord, CPDSRecord,
    SLMRecord, BSLRecord, ArchetypeRecord, AuditRecord,
    BSLLevel, SLMLevel, CGILevel, AlertStatus, UndercoverageArchetype,
)


def _anom(ca: float, ea: float, sr: float) -> float:
    return round((ca + ea + sr) / 3.0, 2)


def _cgi(exp: float, obs: float, w: float) -> float:
    return round(max(0.0, min(100.0, (exp - obs) * w)), 2)


def _cpds(t35: int, t12: int, total: int):
    raw  = t35 / total - t12 / total
    norm = (raw + 1.0) / 2.0 * 100.0
    return round(raw, 4), round(norm, 2)


def _slm(cgi: float, cpds_n: float, ts: float, ae: float) -> float:
    return round((cgi + cpds_n + ts + ae) / 4.0, 2)


def _bsl(anom: float, cgi: float, cpds_n: float, vel: float, cdl: float) -> float:
    return round((anom + cgi + cpds_n + vel + cdl) / 5.0, 2)


def _cgi_level(score: float) -> CGILevel:
    if score > 80: return CGILevel.EXTREME_GAP
    if score > 50: return CGILevel.SIGNIFICANT_GAP
    if score > 20: return CGILevel.MODERATE_GAP
    return CGILevel.NO_GAP


def _slm_level(score: float) -> SLMLevel:
    if score > 80: return SLMLevel.HIGH_LIKELIHOOD
    if score > 50: return SLMLevel.ELEVATED_LIKELIHOOD
    if score > 20: return SLMLevel.POSSIBLE
    return SLMLevel.UNLIKELY


def _bsl_level(score: float) -> BSLLevel:
    if score > 80: return BSLLevel.CRITICAL
    if score > 50: return BSLLevel.ELEVATED
    if score > 20: return BSLLevel.WATCH
    return BSLLevel.LOW


def _alert(score: float) -> AlertStatus:
    if score >= 80: return AlertStatus.CRITICAL
    if score >= 60: return AlertStatus.ELEVATED
    if score >= 40: return AlertStatus.WATCH
    return AlertStatus.NONE


def populate_bsews_registry() -> BSEWSRegistry:
    reg = BSEWSRegistry()

    # ── SignalRecords ──────────────────────────────────────────────────────────
    reg.signals["emerging_pathogen"] = SignalRecord(
        signal_id      = "emerging_pathogen",
        title          = "Emerging Pathogen Early Signal",
        topic_domain   = "public_health",
        domains_linked = 4,   # health, economics, politics, security
        notes          = "Rare early signal: few mainstream outlets; heavy academic + fringe discussion",
        flags          = ["LOW_MAINSTREAM_COVERAGE"],
    )
    reg.signals["financial_contagion"] = SignalRecord(
        signal_id      = "financial_contagion",
        title          = "Cross-Border Financial Contagion Signal",
        topic_domain   = "finance",
        domains_linked = 3,   # finance, economics, politics
        notes          = "Stress signals in niche finance channels; limited Tier-1 coverage",
        flags          = ["NICHE_DISCUSSION_SPIKE"],
    )
    reg.signals["supply_chain_collapse"] = SignalRecord(
        signal_id      = "supply_chain_collapse",
        title          = "Multi-Sector Supply Chain Disruption",
        topic_domain   = "trade",
        domains_linked = 5,   # trade, manufacturing, retail, food, energy
        notes          = "Distributed disruption; agenda crowded by higher-salience events",
    )
    reg.signals["political_realignment"] = SignalRecord(
        signal_id      = "political_realignment",
        title          = "Regional Political Realignment Shift",
        topic_domain   = "politics",
        domains_linked = 2,   # politics, economics
        notes          = "Mainstream well-covered; niche discussion low; structural norm gap",
    )
    reg.signals["disinformation_campaign"] = SignalRecord(
        signal_id      = "disinformation_campaign",
        title          = "Coordinated Disinformation Campaign",
        topic_domain   = "media",
        domains_linked = 4,   # media, politics, health, social
        notes          = "High non-mainstream velocity; very low Tier-1 recognition; affiliation risk",
        flags          = ["CRITICAL_BSL", "HIGH_SLM"],
    )

    # ── AnomalyRecords ─────────────────────────────────────────────────────────
    # anomaly_score = (content_anomaly + engagement_anomaly + source_rarity) / 3
    reg.anomaly_records["emerging_pathogen"] = AnomalyRecord(
        signal_id          = "emerging_pathogen",
        content_anomaly    = 85.0,
        engagement_anomaly = 78.0,
        source_rarity      = 82.0,
        raw_anomaly_score  = _anom(85.0, 78.0, 82.0),   # 81.67
        flags              = ["HIGH_ANOMALY"],
    )
    reg.anomaly_records["financial_contagion"] = AnomalyRecord(
        signal_id          = "financial_contagion",
        content_anomaly    = 78.0,
        engagement_anomaly = 65.0,
        source_rarity      = 72.0,
        raw_anomaly_score  = _anom(78.0, 65.0, 72.0),   # 71.67
        flags              = ["MODERATE_ANOMALY"],
    )
    reg.anomaly_records["supply_chain_collapse"] = AnomalyRecord(
        signal_id          = "supply_chain_collapse",
        content_anomaly    = 62.0,
        engagement_anomaly = 55.0,
        source_rarity      = 68.0,
        raw_anomaly_score  = _anom(62.0, 55.0, 68.0),   # 61.67
        flags              = ["MODERATE_ANOMALY"],
    )
    reg.anomaly_records["political_realignment"] = AnomalyRecord(
        signal_id          = "political_realignment",
        content_anomaly    = 45.0,
        engagement_anomaly = 72.0,
        source_rarity      = 38.0,
        raw_anomaly_score  = _anom(45.0, 72.0, 38.0),   # 51.67
    )
    reg.anomaly_records["disinformation_campaign"] = AnomalyRecord(
        signal_id          = "disinformation_campaign",
        content_anomaly    = 92.0,
        engagement_anomaly = 88.0,
        source_rarity      = 76.0,
        raw_anomaly_score  = _anom(92.0, 88.0, 76.0),   # 85.33
        flags              = ["HIGH_ANOMALY"],
    )

    # ── CGIRecords ─────────────────────────────────────────────────────────────
    # CGI = (expected – observed) * impact_weight
    _ep_cgi   = _cgi(75.0, 20.0, 0.90)   # 49.5
    _fc_cgi   = _cgi(70.0, 25.0, 0.85)   # 38.25
    _sc_cgi   = _cgi(65.0, 30.0, 0.80)   # 28.0
    _pr_cgi   = _cgi(80.0, 70.0, 0.60)   # 6.0
    _dis_cgi  = _cgi(90.0, 15.0, 0.95)   # 71.25

    reg.cgi_records["emerging_pathogen"] = CGIRecord(
        signal_id         = "emerging_pathogen",
        expected_coverage = 75.0,
        observed_coverage = 20.0,
        impact_weight     = 0.90,
        raw_cgi           = _ep_cgi,
        cgi_level         = _cgi_level(_ep_cgi),   # MODERATE_GAP
    )
    reg.cgi_records["financial_contagion"] = CGIRecord(
        signal_id         = "financial_contagion",
        expected_coverage = 70.0,
        observed_coverage = 25.0,
        impact_weight     = 0.85,
        raw_cgi           = _fc_cgi,
        cgi_level         = _cgi_level(_fc_cgi),   # MODERATE_GAP
    )
    reg.cgi_records["supply_chain_collapse"] = CGIRecord(
        signal_id         = "supply_chain_collapse",
        expected_coverage = 65.0,
        observed_coverage = 30.0,
        impact_weight     = 0.80,
        raw_cgi           = _sc_cgi,
        cgi_level         = _cgi_level(_sc_cgi),   # MODERATE_GAP
    )
    reg.cgi_records["political_realignment"] = CGIRecord(
        signal_id         = "political_realignment",
        expected_coverage = 80.0,
        observed_coverage = 70.0,
        impact_weight     = 0.60,
        raw_cgi           = _pr_cgi,
        cgi_level         = _cgi_level(_pr_cgi),   # NO_GAP
        notes             = "Mainstream coverage adequate; gap negligible",
    )
    reg.cgi_records["disinformation_campaign"] = CGIRecord(
        signal_id         = "disinformation_campaign",
        expected_coverage = 90.0,
        observed_coverage = 15.0,
        impact_weight     = 0.95,
        raw_cgi           = _dis_cgi,
        cgi_level         = _cgi_level(_dis_cgi),  # SIGNIFICANT_GAP
        flags             = ["SIGNIFICANT_UNDERREPORTING"],
    )

    # ── CPDSRecords ────────────────────────────────────────────────────────────
    # CPDS_raw = T3-5/total – T1-2/total  [-1..+1]
    # CPDS_norm = (raw + 1) / 2 * 100     [0..100]
    _ep_cr,  _ep_cn  = _cpds(850,  150,  1000)   # raw=0.70,  norm=85.0
    _fc_cr,  _fc_cn  = _cpds(600,  100,   700)   # raw=0.7143, norm=85.71
    _sc_cr,  _sc_cn  = _cpds(400,  350,   750)   # raw=0.0667, norm=53.33
    _pr_cr,  _pr_cn  = _cpds(300,  900,  1200)   # raw=-0.5,   norm=25.0
    _dis_cr, _dis_cn = _cpds(1200,  80,  1280)   # raw=0.875,  norm=93.75

    reg.cpds_records["emerging_pathogen"] = CPDSRecord(
        signal_id       = "emerging_pathogen",
        mentions_t3_t5  = 850,
        mentions_t1_t2  = 150,
        total_mentions  = 1000,
        cpds_raw        = _ep_cr,
        cpds_normalized = _ep_cn,
        flags           = ["HIGH_NONMAINSTREAM_VOLUME"],
    )
    reg.cpds_records["financial_contagion"] = CPDSRecord(
        signal_id       = "financial_contagion",
        mentions_t3_t5  = 600,
        mentions_t1_t2  = 100,
        total_mentions  = 700,
        cpds_raw        = _fc_cr,
        cpds_normalized = _fc_cn,
        flags           = ["HIGH_NONMAINSTREAM_VOLUME"],
    )
    reg.cpds_records["supply_chain_collapse"] = CPDSRecord(
        signal_id       = "supply_chain_collapse",
        mentions_t3_t5  = 400,
        mentions_t1_t2  = 350,
        total_mentions  = 750,
        cpds_raw        = _sc_cr,
        cpds_normalized = _sc_cn,
    )
    reg.cpds_records["political_realignment"] = CPDSRecord(
        signal_id       = "political_realignment",
        mentions_t3_t5  = 300,
        mentions_t1_t2  = 900,
        total_mentions  = 1200,
        cpds_raw        = _pr_cr,
        cpds_normalized = _pr_cn,
        flags           = ["MAINSTREAM_DOMINATED"],
    )
    reg.cpds_records["disinformation_campaign"] = CPDSRecord(
        signal_id       = "disinformation_campaign",
        mentions_t3_t5  = 1200,
        mentions_t1_t2  = 80,
        total_mentions  = 1280,
        cpds_raw        = _dis_cr,
        cpds_normalized = _dis_cn,
        flags           = ["EXTREME_NONMAINSTREAM_SKEW"],
    )

    # ── SLMRecords ─────────────────────────────────────────────────────────────
    # SLM = (CGI + CPDS_norm + topic_sensitivity + affiliation_exposure) / 4
    _ep_slm  = _slm(_ep_cgi,  _ep_cn,  70.0, 30.0)   # (49.5+85+70+30)/4 = 58.63
    _fc_slm  = _slm(_fc_cgi,  _fc_cn,  65.0, 62.0)   # (38.25+85.71+65+62)/4 = 62.74
    _sc_slm  = _slm(_sc_cgi,  _sc_cn,  45.0, 35.0)   # (28+53.33+45+35)/4 = 40.33
    _pr_slm  = _slm(_pr_cgi,  _pr_cn,  22.0, 16.0)   # (6+25+22+16)/4 = 17.25
    _dis_slm = _slm(_dis_cgi, _dis_cn, 80.0, 65.0)   # (71.25+93.75+80+65)/4 = 77.5

    reg.slm_records["emerging_pathogen"] = SLMRecord(
        signal_id                 = "emerging_pathogen",
        cgi_input                 = _ep_cgi,
        cross_platform_divergence = _ep_cn,
        topic_sensitivity         = 70.0,
        affiliation_exposure      = 30.0,
        raw_slm                   = _ep_slm,
        slm_level                 = _slm_level(_ep_slm),   # ELEVATED_LIKELIHOOD
        confidence                = 0.72,
        notes                     = "Early signal — confidence grows with additional sources",
    )
    reg.slm_records["financial_contagion"] = SLMRecord(
        signal_id                 = "financial_contagion",
        cgi_input                 = _fc_cgi,
        cross_platform_divergence = _fc_cn,
        topic_sensitivity         = 65.0,
        affiliation_exposure      = 62.0,
        raw_slm                   = _fc_slm,
        slm_level                 = _slm_level(_fc_slm),   # ELEVATED_LIKELIHOOD
        confidence                = 0.68,
        flags                     = ["HIGH_AFFILIATION_EXPOSURE"],
    )
    reg.slm_records["supply_chain_collapse"] = SLMRecord(
        signal_id                 = "supply_chain_collapse",
        cgi_input                 = _sc_cgi,
        cross_platform_divergence = _sc_cn,
        topic_sensitivity         = 45.0,
        affiliation_exposure      = 35.0,
        raw_slm                   = _sc_slm,
        slm_level                 = _slm_level(_sc_slm),   # POSSIBLE
        confidence                = 0.75,
    )
    reg.slm_records["political_realignment"] = SLMRecord(
        signal_id                 = "political_realignment",
        cgi_input                 = _pr_cgi,
        cross_platform_divergence = _pr_cn,
        topic_sensitivity         = 22.0,
        affiliation_exposure      = 16.0,
        raw_slm                   = _pr_slm,
        slm_level                 = _slm_level(_pr_slm),   # UNLIKELY
        confidence                = 0.82,
        notes                     = "Structural blind spot; suppression unlikely given adequate mainstream coverage",
    )
    reg.slm_records["disinformation_campaign"] = SLMRecord(
        signal_id                 = "disinformation_campaign",
        cgi_input                 = _dis_cgi,
        cross_platform_divergence = _dis_cn,
        topic_sensitivity         = 80.0,
        affiliation_exposure      = 65.0,
        raw_slm                   = _dis_slm,
        slm_level                 = _slm_level(_dis_slm),  # ELEVATED_LIKELIHOOD
        confidence                = 0.85,
        flags                     = ["HIGH_AFFILIATION_EXPOSURE", "AUDIT_REQUIRED"],
        notes                     = "Correlational — requires multi-source corroboration before attribution",
    )

    # ── BSLRecords ─────────────────────────────────────────────────────────────
    # BSL = (anomaly + CGI + CPDS_norm + early_velocity + cross_domain_links) / 5
    # cross_domain_links: 0–100 score derived from domain count and connection density
    _ep_bsl  = _bsl(81.67, _ep_cgi,  _ep_cn,  72.0, 80.0)   # 73.63
    _fc_bsl  = _bsl(71.67, _fc_cgi,  _fc_cn,  55.0, 60.0)   # 62.13
    _sc_bsl  = _bsl(61.67, _sc_cgi,  _sc_cn,  42.0, 75.0)   # 52.0
    _pr_bsl  = _bsl(51.67, _pr_cgi,  _pr_cn,  68.0, 50.0)   # 40.13
    _dis_bsl = _bsl(85.33, _dis_cgi, _dis_cn, 88.0, 85.0)   # 84.67

    reg.bsl_records["emerging_pathogen"] = BSLRecord(
        signal_id          = "emerging_pathogen",
        anomaly_score      = 81.67,
        cgi_score          = _ep_cgi,
        cpds_score         = _ep_cn,
        early_velocity     = 72.0,
        cross_domain_links = 80.0,
        raw_bsl            = _ep_bsl,
        bsl_level          = _bsl_level(_ep_bsl),    # ELEVATED
        confidence         = 0.74,
        alert_status       = _alert(_ep_bsl),         # ELEVATED
        flags              = ["EARLY_DETECTION_WINDOW"],
    )
    reg.bsl_records["financial_contagion"] = BSLRecord(
        signal_id          = "financial_contagion",
        anomaly_score      = 71.67,
        cgi_score          = _fc_cgi,
        cpds_score         = _fc_cn,
        early_velocity     = 55.0,
        cross_domain_links = 60.0,
        raw_bsl            = _fc_bsl,
        bsl_level          = _bsl_level(_fc_bsl),    # ELEVATED
        confidence         = 0.70,
        alert_status       = _alert(_fc_bsl),         # ELEVATED
    )
    reg.bsl_records["supply_chain_collapse"] = BSLRecord(
        signal_id          = "supply_chain_collapse",
        anomaly_score      = 61.67,
        cgi_score          = _sc_cgi,
        cpds_score         = _sc_cn,
        early_velocity     = 42.0,
        cross_domain_links = 75.0,
        raw_bsl            = _sc_bsl,
        bsl_level          = _bsl_level(_sc_bsl),    # ELEVATED
        confidence         = 0.72,
        alert_status       = _alert(_sc_bsl),         # WATCH
    )
    reg.bsl_records["political_realignment"] = BSLRecord(
        signal_id          = "political_realignment",
        anomaly_score      = 51.67,
        cgi_score          = _pr_cgi,
        cpds_score         = _pr_cn,
        early_velocity     = 68.0,
        cross_domain_links = 50.0,
        raw_bsl            = _pr_bsl,
        bsl_level          = _bsl_level(_pr_bsl),    # WATCH
        confidence         = 0.80,
        alert_status       = _alert(_pr_bsl),         # WATCH
    )
    reg.bsl_records["disinformation_campaign"] = BSLRecord(
        signal_id          = "disinformation_campaign",
        anomaly_score      = 85.33,
        cgi_score          = _dis_cgi,
        cpds_score         = _dis_cn,
        early_velocity     = 88.0,
        cross_domain_links = 85.0,
        raw_bsl            = _dis_bsl,
        bsl_level          = _bsl_level(_dis_bsl),   # CRITICAL
        confidence         = 0.88,
        alert_status       = _alert(_dis_bsl),        # CRITICAL
        flags              = ["CRITICAL_ALERT_TRIGGERED"],
    )

    # ── ArchetypeRecords ───────────────────────────────────────────────────────
    # Logic (see _classify in ArchetypeEngine):
    #   affil >= 60                      → RISK_AVERSION
    #   ts >= 70 & content >= 80         → COMPLEXITY_LAG
    #   cpds_norm >= 80 & CGI >= 40      → VERIFICATION_DELAY
    #   40 <= cpds_norm < 80 & CGI < 40  → AGENDA_DISPLACEMENT
    #   else                             → STRUCTURAL_BLIND_SPOT

    reg.archetype_records["emerging_pathogen"] = ArchetypeRecord(
        signal_id  = "emerging_pathogen",
        archetype  = UndercoverageArchetype.COMPLEXITY_LAG,
        confidence = 0.80,
        evidence   = "topic_sensitivity=70, content_anomaly=85 — early outbreak complexity exceeds editorial capacity",
    )
    reg.archetype_records["financial_contagion"] = ArchetypeRecord(
        signal_id  = "financial_contagion",
        archetype  = UndercoverageArchetype.RISK_AVERSION,
        confidence = 0.76,
        evidence   = "affiliation_exposure=62 — legal/brand concerns about reporting banking stress",
    )
    reg.archetype_records["supply_chain_collapse"] = ArchetypeRecord(
        signal_id  = "supply_chain_collapse",
        archetype  = UndercoverageArchetype.AGENDA_DISPLACEMENT,
        confidence = 0.74,
        evidence   = "cpds_norm=53.33 (40–80) & CGI=28 (<40) — crowded out by higher-salience events",
    )
    reg.archetype_records["political_realignment"] = ArchetypeRecord(
        signal_id  = "political_realignment",
        archetype  = UndercoverageArchetype.STRUCTURAL_BLIND_SPOT,
        confidence = 0.82,
        evidence   = "cpds_norm=25 (<40) — mainstream norm misalignment; not suppression",
    )
    reg.archetype_records["disinformation_campaign"] = ArchetypeRecord(
        signal_id  = "disinformation_campaign",
        archetype  = UndercoverageArchetype.RISK_AVERSION,
        confidence = 0.85,
        evidence   = "affiliation_exposure=65 — outlet affiliations intersect with implicated entities",
    )

    # ── AuditRecords ───────────────────────────────────────────────────────────
    reg.audit_records["emerging_pathogen"] = AuditRecord(
        signal_id           = "emerging_pathogen",
        bias_flags          = ["NOVELTY_BIAS"],
        counter_hypotheses  = [
            "Normal seasonal variance in pathogen discussion",
            "Measurement artifact from new reporting infrastructure",
        ],
        provenance_sources  = ["who_epidemiology_alerts", "local_health_authority_reports",
                               "academic_preprints"],
        corroboration_count = 3,
        audit_passed        = True,
        notes               = "Early signal — confidence grows with maturation of case data",
    )
    reg.audit_records["financial_contagion"] = AuditRecord(
        signal_id           = "financial_contagion",
        bias_flags          = ["RECENCY_BIAS", "AVAILABILITY_BIAS"],
        counter_hypotheses  = [
            "Market correction unrelated to contagion dynamics",
            "Regulatory intervention pending — outlet waiting for confirmation",
        ],
        provenance_sources  = ["bis_quarterly_reports", "hedge_fund_risk_alerts",
                               "academic_finance_journals"],
        corroboration_count = 3,
        audit_passed        = True,
    )
    reg.audit_records["supply_chain_collapse"] = AuditRecord(
        signal_id           = "supply_chain_collapse",
        bias_flags          = ["AVAILABILITY_BIAS"],
        counter_hypotheses  = [
            "Temporary disruption self-resolving without systemic impact",
            "Sector-specific issue not indicative of broader collapse",
        ],
        provenance_sources  = ["logistics_tracker_data", "industry_association_reports"],
        corroboration_count = 2,
        audit_passed        = True,
    )
    reg.audit_records["political_realignment"] = AuditRecord(
        signal_id           = "political_realignment",
        bias_flags          = ["CONFIRMATION_BIAS"],
        counter_hypotheses  = [
            "Polling noise within margin of error",
            "Temporary regional shift — reverts to baseline",
        ],
        provenance_sources  = ["academic_polling_aggregators", "niche_regional_analysis_blogs"],
        corroboration_count = 2,
        audit_passed        = True,
        notes               = "Adequately covered by mainstream; no suppression indicators",
    )
    reg.audit_records["disinformation_campaign"] = AuditRecord(
        signal_id           = "disinformation_campaign",
        bias_flags          = ["ATTRIBUTION_BIAS", "AGENCY_ATTRIBUTION_RISK"],
        counter_hypotheses  = [
            "Organic grassroots emergence without central coordination",
            "Parallel independent narrative development across communities",
            "Platform algorithm amplification not actor-driven",
        ],
        provenance_sources  = ["social_listening_platforms", "academic_disinfo_research",
                               "ngids_injection_scores", "msis_credibility_analysis"],
        corroboration_count = 4,
        audit_passed        = True,
        notes               = "Correlational findings only; causation and intent require additional corroboration",
    )

    return reg
