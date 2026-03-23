"""
EntityLogic Suite v1.0
======================
Agent behavior modeling for 12 specific political/governmental entities.

Source: polalgo.md — EntityLogic Systems (lines 51500-60000)

Architecture per entity:
  1. Data Pipes    — collection from live APIs or synthetic mock data
  2. Normalization — raw → 0..1 signals
  3. Action Catalog — entity-specific response options
  4. ILP Optimizer  — Integer Linear Programming selects optimal action set
  5. Signal formula — weighted sum of normalized inputs (0.35/0.30/0.20/0.15)

Entities implemented:
  NRA, AIPAC, DNC, RNC, US_SENATE, US_CONGRESS, US_SUPREME_COURT,
  CIA, FBI, NSA, DHS, MOSSAD

Cross-integration:
  - Politigon CCHI     : entity capture scores feed donor_vote_alignment
  - ESA                : fabricated_evidence, abuse_of_power modifiers
  - ZNIE               : intelligence agency mindset alignment scores
  - VeritaxisBridge    : entity risk scores as actor evaluation input
  - FFPDS              : entity action patterns → P5 prior warnings signals
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional, Tuple


# ── Enums ─────────────────────────────────────────────────────────────────────

class EntityType(Enum):
    LOBBY_ORG      = "lobby_organization"
    POLITICAL_PARTY= "political_party"
    LEGISLATURE    = "legislature"
    JUDICIARY      = "judiciary"
    INTELLIGENCE   = "intelligence_agency"
    LAW_ENFORCEMENT= "law_enforcement"
    SURVEILLANCE   = "surveillance_agency"
    SECURITY       = "homeland_security"
    FOREIGN_INTEL  = "foreign_intelligence"


class ActionCategory(Enum):
    LEGISLATIVE    = "legislative"
    MEDIA          = "media"
    LEGAL          = "legal"
    FINANCIAL      = "financial"
    GOVERNANCE     = "governance"
    OPERATIONAL    = "operational"
    COMMUNICATION  = "communication"


# ── Core Data Classes ──────────────────────────────────────────────────────────

@dataclass
class EntitySignal:
    """A single normalized input signal (0..1)."""
    name:   str
    value:  float      # 0..1
    weight: float      # contribution to composite
    source: str = ""   # data source / API

    @property
    def weighted(self) -> float:
        return self.value * self.weight


@dataclass
class EntityAction:
    """A possible action the entity can take."""
    action_id:    str
    description:  str
    category:     ActionCategory
    cost:         float          # resource cost (0..1)
    impact:       float          # expected impact (0..1)
    constraints:  List[str] = field(default_factory=list)  # prerequisite conditions
    selected:     bool = False

    @property
    def roi(self) -> float:
        """Return on investment proxy."""
        return self.impact / max(self.cost, 0.01)


@dataclass
class EntityLogicResult:
    """Output of an EntityLogic run."""
    entity_id:          str
    entity_type:        EntityType
    composite_score:    float              # 0..1 weighted signal composite
    selected_actions:   List[EntityAction]
    signals:            List[EntitySignal]
    risk_tier:          str
    recommendation:     str
    esa_modifiers:      List[str] = field(default_factory=list)
    ffpds_signals:      List[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "entity_id":       self.entity_id,
            "entity_type":     self.entity_type.value,
            "composite_score": round(self.composite_score, 3),
            "risk_tier":       self.risk_tier,
            "selected_actions": [
                {"id": a.action_id, "category": a.category.value, "impact": a.impact}
                for a in self.selected_actions
            ],
            "signals": {s.name: round(s.value, 3) for s in self.signals},
            "recommendation": self.recommendation,
            "esa_modifiers":  self.esa_modifiers,
            "ffpds_signals":  self.ffpds_signals,
        }


# ── ILP Optimizer (pure Python, no external deps required) ────────────────────

class ILPOptimizer:
    """
    Greedy ILP approximation — selects highest-ROI actions within budget.

    For production, replace with PuLP or scipy.optimize.milp.
    Greedy is sufficient for 5-20 action catalogs.
    """

    def __init__(self, budget: float = 0.6, max_actions: int = 4):
        self.budget = budget
        self.max_actions = max_actions

    def optimize(self, actions: List[EntityAction], signal_score: float) -> List[EntityAction]:
        """Select optimal action subset given budget and composite signal score."""
        # Weight impact by signal score — high signal → prefer high-impact actions
        candidates = sorted(
            actions,
            key=lambda a: a.impact * (1 + signal_score) - a.cost,
            reverse=True,
        )
        selected = []
        remaining_budget = self.budget
        for action in candidates:
            if len(selected) >= self.max_actions:
                break
            if action.cost <= remaining_budget:
                action.selected = True
                selected.append(action)
                remaining_budget -= action.cost
        return selected


# ── Base Entity Class ──────────────────────────────────────────────────────────

class EntityLogicBase:
    """
    Abstract base for all EntityLogic implementations.

    Subclasses must implement:
      - entity_id: str
      - entity_type: EntityType
      - _build_signals(data: dict) -> List[EntitySignal]
      - _action_catalog() -> List[EntityAction]
      - _recommend(score: float, actions: List[EntityAction]) -> str
      - _esa_modifiers(score: float, signals: List[EntitySignal]) -> List[str]
    """

    entity_id:   str = "base"
    entity_type: EntityType = EntityType.LOBBY_ORG

    _RISK_TIERS = [
        (0.80, "CRITICAL"),
        (0.60, "HIGH"),
        (0.40, "ELEVATED"),
        (0.20, "MODERATE"),
        (0.00, "LOW"),
    ]

    def __init__(self, budget: float = 0.6, max_actions: int = 4):
        self._optimizer = ILPOptimizer(budget=budget, max_actions=max_actions)

    def analyze(self, data: Optional[dict] = None) -> EntityLogicResult:
        """Run full EntityLogic pipeline: signals → composite → ILP → result."""
        data = data or self._mock_data()
        signals = self._build_signals(data)
        composite = self._composite(signals)
        actions = self._action_catalog()
        selected = self._optimizer.optimize(actions, composite)
        return EntityLogicResult(
            entity_id       = self.entity_id,
            entity_type     = self.entity_type,
            composite_score = composite,
            selected_actions= selected,
            signals         = signals,
            risk_tier       = self._risk_tier(composite),
            recommendation  = self._recommend(composite, selected),
            esa_modifiers   = self._esa_modifiers(composite, signals),
            ffpds_signals   = self._ffpds_signals(composite, signals),
        )

    def _composite(self, signals: List[EntitySignal]) -> float:
        total_weight = sum(s.weight for s in signals)
        if total_weight == 0:
            return 0.0
        return min(sum(s.weighted for s in signals) / total_weight, 1.0)

    def _risk_tier(self, score: float) -> str:
        for threshold, label in self._RISK_TIERS:
            if score >= threshold:
                return label
        return "LOW"

    def _mock_data(self) -> dict:
        """Default synthetic data — subclasses override with realistic mocks."""
        return {}

    def _build_signals(self, data: dict) -> List[EntitySignal]:
        raise NotImplementedError

    def _action_catalog(self) -> List[EntityAction]:
        raise NotImplementedError

    def _recommend(self, score: float, actions: List[EntityAction]) -> str:
        raise NotImplementedError

    def _esa_modifiers(self, score: float, signals: List[EntitySignal]) -> List[str]:
        return []

    def _ffpds_signals(self, score: float, signals: List[EntitySignal]) -> List[str]:
        return []


# ── Entity Implementations ─────────────────────────────────────────────────────

class EntityLogic_NRA(EntityLogicBase):
    """NRA — Legislative + Media + Litigation ILP."""
    entity_id   = "NRA"
    entity_type = EntityType.LOBBY_ORG

    def _build_signals(self, data: dict) -> List[EntitySignal]:
        return [
            EntitySignal("vote_alignment",    data.get("vote_alignment",    0.85), 0.35, "VoteSmart"),
            EntitySignal("donor_sentiment",   data.get("donor_sentiment",   0.70), 0.30, "OpenSecrets"),
            EntitySignal("member_activity",   data.get("member_activity",   0.60), 0.20, "NRA_internal"),
            EntitySignal("media_presence",    data.get("media_presence",    0.75), 0.15, "MediaCloud"),
        ]

    def _action_catalog(self) -> List[EntityAction]:
        return [
            EntityAction("lobby_bill",     "Oppose gun-control legislation",      ActionCategory.LEGISLATIVE, 0.30, 0.90),
            EntityAction("litigation",     "File Second Amendment lawsuit",        ActionCategory.LEGAL,       0.40, 0.75),
            EntityAction("media_blitz",    "Launch pro-gun media campaign",        ActionCategory.MEDIA,       0.25, 0.65),
            EntityAction("donor_rally",    "Mobilize donor base / PAC funding",    ActionCategory.FINANCIAL,   0.20, 0.70),
            EntityAction("grade_members",  "Update legislator A-F rating grades",  ActionCategory.COMMUNICATION,0.10, 0.55),
        ]

    def _recommend(self, score: float, actions: List[EntityAction]) -> str:
        if score > 0.75:
            return "High engagement: coordinate multi-front legislative + litigation response."
        if score > 0.50:
            return "Moderate threat: focus media + donor mobilization."
        return "Monitor: low immediate action required."

    def _esa_modifiers(self, score, signals):
        mods = []
        if score > 0.70: mods.append("abuse_of_power")
        if any(s.name == "donor_sentiment" and s.value > 0.80 for s in signals):
            mods.append("donor_vote_alignment")
        return mods

    def _mock_data(self):
        return {"vote_alignment": 0.88, "donor_sentiment": 0.72,
                "member_activity": 0.65, "media_presence": 0.80}


class EntityLogic_AIPAC(EntityLogicBase):
    """AIPAC — Lobbying + Funding + Rhetoric ILP."""
    entity_id   = "AIPAC"
    entity_type = EntityType.LOBBY_ORG

    def _build_signals(self, data: dict) -> List[EntitySignal]:
        return [
            EntitySignal("political_engagement", data.get("political_engagement", 0.90), 0.35, "OpenSecrets"),
            EntitySignal("funding_ties",          data.get("funding_ties",         0.85), 0.30, "FEC"),
            EntitySignal("rhetoric_alignment",    data.get("rhetoric_alignment",   0.80), 0.20, "MediaCloud"),
            EntitySignal("member_network",        data.get("member_network",       0.75), 0.15, "AIPAC_internal"),
        ]

    def _action_catalog(self) -> List[EntityAction]:
        return [
            EntityAction("pac_funding",       "Direct PAC contributions to candidates",  ActionCategory.FINANCIAL,   0.40, 0.95),
            EntityAction("lobby_congress",    "Congressional lobbying on Israel aid",     ActionCategory.LEGISLATIVE, 0.35, 0.90),
            EntityAction("antisemitism_flag", "Deploy antisemitism narrative shield",     ActionCategory.MEDIA,       0.15, 0.80),
            EntityAction("conference",        "Organize AIPAC annual conference",         ActionCategory.COMMUNICATION,0.30, 0.70),
            EntityAction("opposition_research","Target anti-AIPAC candidates",            ActionCategory.OPERATIONAL, 0.25, 0.85),
        ]

    def _recommend(self, score, actions):
        if score > 0.80:
            return "Critical: activate full funding + antisemitism shield + legislative coordination."
        if score > 0.60:
            return "Elevated: increase lobbying intensity and PAC deployment."
        return "Maintain standard engagement posture."

    def _esa_modifiers(self, score, signals):
        mods = ["donor_vote_alignment", "financial_opacity"]
        if score > 0.75: mods.append("suppression_of_evidence")
        return mods

    def _ffpds_signals(self, score, signals):
        if score > 0.70:
            return ["prior_coordination_detected", "narrative_control_speed"]
        return []

    def _mock_data(self):
        return {"political_engagement": 0.92, "funding_ties": 0.88,
                "rhetoric_alignment": 0.82, "member_network": 0.78}


class EntityLogic_DNC(EntityLogicBase):
    """Democratic National Committee — Campaign Strategy ILP."""
    entity_id   = "DNC"
    entity_type = EntityType.POLITICAL_PARTY

    def _build_signals(self, data: dict) -> List[EntitySignal]:
        return [
            EntitySignal("member_alignment",  data.get("member_alignment",  0.70), 0.35, "VoteSmart"),
            EntitySignal("donor_interests",   data.get("donor_interests",   0.65), 0.30, "OpenSecrets"),
            EntitySignal("messaging_cohesion",data.get("messaging_cohesion",0.60), 0.20, "MediaCloud"),
            EntitySignal("voter_sentiment",   data.get("voter_sentiment",   0.55), 0.15, "PollAggregator"),
        ]

    def _action_catalog(self) -> List[EntityAction]:
        return [
            EntityAction("fundraise",       "Launch targeted fundraising campaign",     ActionCategory.FINANCIAL,   0.20, 0.75),
            EntityAction("messaging",       "Coordinate party messaging / spin",         ActionCategory.MEDIA,       0.15, 0.70),
            EntityAction("coalition",       "Build progressive coalition outreach",      ActionCategory.OPERATIONAL, 0.25, 0.80),
            EntityAction("voter_turnout",   "Voter registration / GOTV effort",         ActionCategory.OPERATIONAL, 0.30, 0.85),
            EntityAction("opposition_ads",  "Run opposition research ads",              ActionCategory.MEDIA,       0.35, 0.65),
        ]

    def _recommend(self, score, actions):
        if score > 0.70: return "Strong position: maximize GOTV and coalition building."
        if score > 0.50: return "Competitive: focus fundraising and messaging coherence."
        return "Defensive: consolidate base, reduce messaging fragmentation."

    def _mock_data(self):
        return {"member_alignment": 0.68, "donor_interests": 0.62,
                "messaging_cohesion": 0.58, "voter_sentiment": 0.52}


class EntityLogic_RNC(EntityLogicBase):
    """Republican National Committee — Campaign Strategy ILP."""
    entity_id   = "RNC"
    entity_type = EntityType.POLITICAL_PARTY

    def _build_signals(self, data: dict) -> List[EntitySignal]:
        return [
            EntitySignal("member_alignment",  data.get("member_alignment",  0.75), 0.35, "VoteSmart"),
            EntitySignal("donor_interests",   data.get("donor_interests",   0.80), 0.30, "OpenSecrets"),
            EntitySignal("messaging_cohesion",data.get("messaging_cohesion",0.70), 0.20, "MediaCloud"),
            EntitySignal("voter_sentiment",   data.get("voter_sentiment",   0.65), 0.15, "PollAggregator"),
        ]

    def _action_catalog(self) -> List[EntityAction]:
        return [
            EntityAction("fundraise",         "Maximize small-dollar / major donor fundraising",ActionCategory.FINANCIAL,   0.20, 0.80),
            EntityAction("voter_suppression", "Voter ID / ballot access legal challenges",      ActionCategory.LEGAL,       0.30, 0.70),
            EntityAction("media_network",     "Coordinate with conservative media ecosystem",   ActionCategory.MEDIA,       0.15, 0.75),
            EntityAction("gotv",              "Targeted GOTV in swing districts",               ActionCategory.OPERATIONAL, 0.25, 0.85),
            EntityAction("litigation",        "Election integrity litigation",                  ActionCategory.LEGAL,       0.35, 0.65),
        ]

    def _recommend(self, score, actions):
        if score > 0.75: return "Dominant position: press GOTV and consolidate media advantage."
        if score > 0.55: return "Competitive: maximize donor activation and swing district outreach."
        return "Defensive: focus base consolidation and litigation protection."

    def _mock_data(self):
        return {"member_alignment": 0.78, "donor_interests": 0.82,
                "messaging_cohesion": 0.72, "voter_sentiment": 0.68}


class EntityLogic_USSenate(EntityLogicBase):
    """US Senate — Bicameral legislative ILP."""
    entity_id   = "US_SENATE"
    entity_type = EntityType.LEGISLATURE

    def _build_signals(self, data: dict) -> List[EntitySignal]:
        return [
            EntitySignal("commitment_alignment", data.get("commitment_alignment", 0.65), 0.35, "Congress.gov"),
            EntitySignal("party_pressure",       data.get("party_pressure",       0.70), 0.30, "VoteSmart"),
            EntitySignal("donor_influence",      data.get("donor_influence",      0.75), 0.20, "OpenSecrets"),
            EntitySignal("public_pressure",      data.get("public_pressure",      0.55), 0.15, "PollAggregator"),
        ]

    def _action_catalog(self) -> List[EntityAction]:
        return [
            EntityAction("advance_bill",      "Advance priority legislation to floor vote",  ActionCategory.LEGISLATIVE, 0.30, 0.85),
            EntityAction("filibuster",        "Deploy/threaten filibuster",                  ActionCategory.LEGISLATIVE, 0.15, 0.70),
            EntityAction("coalition_build",   "Form cross-party voting coalition",           ActionCategory.OPERATIVE,   0.25, 0.80),
            EntityAction("committee_block",   "Block in committee",                          ActionCategory.LEGISLATIVE, 0.20, 0.65),
            EntityAction("public_statement",  "Issue coordinated public statements",         ActionCategory.COMMUNICATION,0.10, 0.55),
        ]

    def _recommend(self, score, actions):
        if score > 0.70: return "Majority positioned: advance legislative agenda aggressively."
        if score > 0.50: return "Competitive: prioritize coalition building and committee strategy."
        return "Minority position: use delay tactics and public pressure."

    def _esa_modifiers(self, score, signals):
        mods = []
        donor_sig = next((s for s in signals if s.name == "donor_influence"), None)
        if donor_sig and donor_sig.value > 0.70:
            mods.extend(["donor_vote_alignment", "conflict_of_interest"])
        return mods

    def _mock_data(self):
        return {"commitment_alignment": 0.62, "party_pressure": 0.68,
                "donor_influence": 0.78, "public_pressure": 0.52}


class EntityLogic_USCongress(EntityLogicBase):
    """US Congress (House) — Bicameral + Joint ILP."""
    entity_id   = "US_CONGRESS"
    entity_type = EntityType.LEGISLATURE

    def _build_signals(self, data: dict) -> List[EntitySignal]:
        return [
            EntitySignal("intra_chamber",        data.get("intra_chamber",        0.68), 0.35, "Congress.gov"),
            EntitySignal("inter_chamber",        data.get("inter_chamber",        0.60), 0.30, "Congress.gov"),
            EntitySignal("donor_influence",      data.get("donor_influence",      0.72), 0.20, "OpenSecrets"),
            EntitySignal("constituent_pressure", data.get("constituent_pressure", 0.50), 0.15, "PollAggregator"),
        ]

    def _action_catalog(self) -> List[EntityAction]:
        return [
            EntityAction("joint_legislation",   "Coordinate joint House/Senate bill",       ActionCategory.LEGISLATIVE, 0.35, 0.90),
            EntityAction("budget_allocation",   "Steer budget appropriations",              ActionCategory.FINANCIAL,   0.30, 0.85),
            EntityAction("oversight_hearing",   "Launch committee oversight hearing",       ActionCategory.GOVERNANCE,  0.20, 0.70),
            EntityAction("rider_attach",        "Attach policy rider to must-pass bill",    ActionCategory.LEGISLATIVE, 0.15, 0.75),
            EntityAction("discharge_petition",  "File discharge petition on stalled bill",  ActionCategory.LEGISLATIVE, 0.25, 0.60),
        ]

    def _recommend(self, score, actions):
        if score > 0.70: return "Bicameral alignment achieved: push joint legislation."
        if score > 0.50: return "Partial alignment: use budget riders and hearings."
        return "Divided Congress: focus oversight and delay."

    def _esa_modifiers(self, score, signals):
        mods = []
        if any(s.name == "donor_influence" and s.value > 0.70 for s in signals):
            mods.extend(["donor_vote_alignment", "financial_opacity"])
        return mods

    def _mock_data(self):
        return {"intra_chamber": 0.65, "inter_chamber": 0.58,
                "donor_influence": 0.74, "constituent_pressure": 0.48}


class EntityLogic_SCOTUS(EntityLogicBase):
    """US Supreme Court — Docket + Judicial ILP."""
    entity_id   = "US_SUPREME_COURT"
    entity_type = EntityType.JUDICIARY

    def _build_signals(self, data: dict) -> List[EntitySignal]:
        return [
            EntitySignal("ideological_alignment", data.get("ideological_alignment", 0.72), 0.35, "SCOTUSblog"),
            EntitySignal("precedent_sensitivity", data.get("precedent_sensitivity", 0.65), 0.30, "Westlaw"),
            EntitySignal("public_pressure",       data.get("public_pressure",       0.40), 0.20, "PollAggregator"),
            EntitySignal("cert_petition_load",    data.get("cert_petition_load",    0.55), 0.15, "SCOTUS_docket"),
        ]

    def _action_catalog(self) -> List[EntityAction]:
        return [
            EntityAction("grant_cert",       "Grant certiorari to priority case",          ActionCategory.LEGAL,       0.20, 0.90),
            EntityAction("deny_cert",        "Deny cert — preserve lower court ruling",    ActionCategory.LEGAL,       0.10, 0.60),
            EntityAction("narrow_ruling",    "Issue narrow opinion avoiding broad holding",ActionCategory.LEGAL,       0.25, 0.70),
            EntityAction("broad_ruling",     "Issue landmark broad constitutional ruling", ActionCategory.LEGAL,       0.35, 0.95),
            EntityAction("opinion_timing",   "Delay opinion to post-election cycle",       ActionCategory.GOVERNANCE,  0.15, 0.65),
        ]

    def _recommend(self, score, actions):
        if score > 0.70: return "Conservative majority: likely to issue broad rightward rulings."
        if score > 0.50: return "Split court: expect narrow or per curiam decisions."
        return "Liberal alignment: focus on preserving precedent."

    def _mock_data(self):
        return {"ideological_alignment": 0.75, "precedent_sensitivity": 0.62,
                "public_pressure": 0.38, "cert_petition_load": 0.58}


class EntityLogic_CIA(EntityLogicBase):
    """CIA — Transparency + Compliance + Analysis ILP."""
    entity_id   = "CIA"
    entity_type = EntityType.INTELLIGENCE

    def _build_signals(self, data: dict) -> List[EntitySignal]:
        return [
            EntitySignal("accountability_score",  data.get("accountability_score",  0.35), 0.35, "FOIA_requests"),
            EntitySignal("transparency_level",    data.get("transparency_level",    0.28), 0.30, "Declassified_docs"),
            EntitySignal("compliance_rating",     data.get("compliance_rating",     0.55), 0.20, "DoJ_oversight"),
            EntitySignal("congressional_trust",   data.get("congressional_trust",   0.48), 0.15, "Senate_Intel"),
        ]

    def _action_catalog(self) -> List[EntityAction]:
        return [
            EntityAction("classify_report",    "Classify/delay release of operations report", ActionCategory.OPERATIONAL, 0.10, 0.80),
            EntityAction("covert_op",          "Authorize covert operation",                  ActionCategory.OPERATIONAL, 0.50, 0.90),
            EntityAction("congressional_brief","Provide classified congressional briefing",   ActionCategory.GOVERNANCE,  0.15, 0.70),
            EntityAction("narrative_shape",    "Shape media narrative around operation",      ActionCategory.COMMUNICATION,0.20, 0.75),
            EntityAction("whistleblower_supp", "Suppress internal whistleblower disclosure",  ActionCategory.GOVERNANCE,  0.25, 0.60),
        ]

    def _recommend(self, score, actions):
        if score > 0.60: return "High operational capacity: proceed with covert agenda."
        if score > 0.40: return "Moderate: balance transparency demands with operational security."
        return "Under scrutiny: increase congressional engagement and disclosure compliance."

    def _esa_modifiers(self, score, signals):
        mods = ["suppression_of_evidence", "financial_opacity"]
        if score > 0.60: mods.append("abuse_of_power")
        if any(s.name == "transparency_level" and s.value < 0.35 for s in signals):
            mods.append("fabricated_evidence")
        return mods

    def _ffpds_signals(self, score, signals):
        return ["prior_coordination_detected", "narrative_control_speed"] if score > 0.55 else []

    def _mock_data(self):
        return {"accountability_score": 0.32, "transparency_level": 0.25,
                "compliance_rating": 0.52, "congressional_trust": 0.45}


class EntityLogic_FBI(EntityLogicBase):
    """FBI — Governance + Compliance + Public Safety ILP."""
    entity_id   = "FBI"
    entity_type = EntityType.LAW_ENFORCEMENT

    def _build_signals(self, data: dict) -> List[EntitySignal]:
        return [
            EntitySignal("compliance_score",  data.get("compliance_score",  0.60), 0.35, "DoJ_oversight"),
            EntitySignal("enforcement_fair",  data.get("enforcement_fair",  0.55), 0.30, "Civil_rights_data"),
            EntitySignal("public_trust",      data.get("public_trust",      0.48), 0.20, "Gallup"),
            EntitySignal("cybersec_posture",  data.get("cybersec_posture",  0.70), 0.15, "CISA_reports"),
        ]

    def _action_catalog(self) -> List[EntityAction]:
        return [
            EntityAction("cointelpro_style",  "Disrupt targeted political organization",     ActionCategory.OPERATIONAL, 0.40, 0.80),
            EntityAction("investigation",     "Open formal criminal investigation",          ActionCategory.LEGAL,       0.25, 0.85),
            EntityAction("pr_campaign",       "Launch public trust campaign",                ActionCategory.COMMUNICATION,0.15, 0.60),
            EntityAction("congressional_test","Testify before Congress",                     ActionCategory.GOVERNANCE,  0.10, 0.65),
            EntityAction("leak_manage",       "Manage/shape media leaks",                   ActionCategory.MEDIA,       0.20, 0.70),
        ]

    def _recommend(self, score, actions):
        if score > 0.65: return "High institutional capacity: proceed with priority investigations."
        if score > 0.45: return "Moderate: balance enforcement with civil rights compliance."
        return "Trust deficit: prioritize public engagement and reform signals."

    def _esa_modifiers(self, score, signals):
        mods = []
        if any(s.name == "enforcement_fair" and s.value < 0.50 for s in signals):
            mods.extend(["community_exploitation", "abuse_of_power"])
        return mods

    def _mock_data(self):
        return {"compliance_score": 0.58, "enforcement_fair": 0.52,
                "public_trust": 0.45, "cybersec_posture": 0.72}


class EntityLogic_NSA(EntityLogicBase):
    """NSA — Governance + Privacy + Transparency ILP."""
    entity_id   = "NSA"
    entity_type = EntityType.SURVEILLANCE

    def _build_signals(self, data: dict) -> List[EntitySignal]:
        return [
            EntitySignal("privacy_protection", data.get("privacy_protection", 0.30), 0.35, "EFF_reports"),
            EntitySignal("governance_score",   data.get("governance_score",   0.45), 0.30, "PCLOB_reports"),
            EntitySignal("transparency_level", data.get("transparency_level", 0.22), 0.20, "Transparency_reports"),
            EntitySignal("compliance_score",   data.get("compliance_score",   0.55), 0.15, "FISA_court"),
        ]

    def _action_catalog(self) -> List[EntityAction]:
        return [
            EntityAction("mass_surveillance",  "Expand bulk collection program",             ActionCategory.OPERATIONAL, 0.40, 0.90),
            EntityAction("backdoor_push",      "Push for encryption backdoor mandate",       ActionCategory.LEGISLATIVE, 0.30, 0.80),
            EntityAction("fisa_renewal",       "Lobby for FISA Section 702 renewal",        ActionCategory.LEGISLATIVE, 0.25, 0.85),
            EntityAction("transparency_report","Release limited transparency report",        ActionCategory.COMMUNICATION,0.10, 0.55),
            EntityAction("whistleblower_supp", "Pursue whistleblower criminally",           ActionCategory.LEGAL,       0.35, 0.70),
        ]

    def _recommend(self, score, actions):
        if score > 0.65: return "Operational dominance: expand collection and legislative protections."
        if score > 0.45: return "Contested: maintain posture while managing public/legal pressure."
        return "Reform pressure high: issue transparency reports to reduce exposure."

    def _esa_modifiers(self, score, signals):
        return ["suppression_of_evidence", "financial_opacity", "abuse_of_power"]

    def _mock_data(self):
        return {"privacy_protection": 0.28, "governance_score": 0.42,
                "transparency_level": 0.20, "compliance_score": 0.52}


class EntityLogic_DHS(EntityLogicBase):
    """DHS — Governance + Transparency + Public Safety ILP."""
    entity_id   = "DHS"
    entity_type = EntityType.SECURITY

    def _build_signals(self, data: dict) -> List[EntitySignal]:
        return [
            EntitySignal("public_safety_score", data.get("public_safety_score", 0.65), 0.35, "CISA_reports"),
            EntitySignal("civil_rights_score",  data.get("civil_rights_score",  0.50), 0.30, "ACLU_reports"),
            EntitySignal("transparency_score",  data.get("transparency_score",  0.42), 0.20, "FOIA_compliance"),
            EntitySignal("resource_efficiency", data.get("resource_efficiency", 0.58), 0.15, "DHS_OIG"),
        ]

    def _action_catalog(self) -> List[EntityAction]:
        return [
            EntityAction("border_enforcement",  "Increase border enforcement operations",   ActionCategory.OPERATIONAL, 0.35, 0.80),
            EntityAction("surveillance_expand", "Expand domestic surveillance programs",     ActionCategory.OPERATIONAL, 0.30, 0.75),
            EntityAction("civil_rights_review", "Commission civil rights compliance review", ActionCategory.GOVERNANCE,  0.15, 0.60),
            EntityAction("cisa_expand",         "Expand CISA cybersecurity mandate",        ActionCategory.LEGISLATIVE, 0.25, 0.85),
            EntityAction("comms",               "Issue public safety communications",       ActionCategory.COMMUNICATION,0.10, 0.50),
        ]

    def _recommend(self, score, actions):
        if score > 0.65: return "Strong mandate: expand operational and cyber security programs."
        if score > 0.45: return "Moderate: balance security with civil liberties compliance."
        return "Accountability gap: prioritize transparency and civil rights review."

    def _mock_data(self):
        return {"public_safety_score": 0.62, "civil_rights_score": 0.48,
                "transparency_score": 0.40, "resource_efficiency": 0.55}


class EntityLogic_MOSSAD(EntityLogicBase):
    """MOSSAD — Ethics + Governance + Risk ILP."""
    entity_id   = "MOSSAD"
    entity_type = EntityType.FOREIGN_INTEL

    def _build_signals(self, data: dict) -> List[EntitySignal]:
        return [
            EntitySignal("risk_assessment",    data.get("risk_assessment",    0.80), 0.35, "Intel_reports"),
            EntitySignal("ethical_compliance", data.get("ethical_compliance", 0.35), 0.30, "HRW_reports"),
            EntitySignal("governance_score",   data.get("governance_score",   0.45), 0.20, "Knesset_oversight"),
            EntitySignal("operational_success",data.get("operational_success",0.78), 0.15, "Classified"),
        ]

    def _action_catalog(self) -> List[EntityAction]:
        return [
            EntityAction("targeted_killing",  "Execute targeted assassination",            ActionCategory.OPERATIONAL, 0.50, 0.90),
            EntityAction("cyber_op",          "Deploy Pegasus-class cyber weapon",         ActionCategory.OPERATIONAL, 0.45, 0.88),
            EntityAction("narrative_op",      "Run hasbara narrative operation",           ActionCategory.MEDIA,       0.20, 0.80),
            EntityAction("diaspora_intel",    "Activate diaspora intelligence network",    ActionCategory.OPERATIONAL, 0.30, 0.75),
            EntityAction("false_flag",        "Deploy false flag operation",               ActionCategory.OPERATIONAL, 0.60, 0.85),
        ]

    def _recommend(self, score, actions):
        if score > 0.75: return "High threat assessment: likely to authorize kinetic or cyber operation."
        if score > 0.55: return "Elevated: expect intelligence + narrative operations."
        return "Monitoring phase: routine intelligence collection."

    def _esa_modifiers(self, score, signals):
        mods = ["fabricated_evidence", "suppression_of_evidence", "abuse_of_power"]
        if score > 0.75: mods.append("community_exploitation")
        return mods

    def _ffpds_signals(self, score, signals):
        if score > 0.70:
            return ["prior_coordination_detected", "narrative_control_speed",
                    "beneficiary_clear", "historical_pattern_match"]
        return []

    def _mock_data(self):
        return {"risk_assessment": 0.82, "ethical_compliance": 0.30,
                "governance_score": 0.42, "operational_success": 0.80}


# ── Factory ────────────────────────────────────────────────────────────────────

_ENTITY_REGISTRY: Dict[str, type] = {
    "NRA":              EntityLogic_NRA,
    "AIPAC":            EntityLogic_AIPAC,
    "DNC":              EntityLogic_DNC,
    "RNC":              EntityLogic_RNC,
    "US_SENATE":        EntityLogic_USSenate,
    "US_CONGRESS":      EntityLogic_USCongress,
    "US_SUPREME_COURT": EntityLogic_SCOTUS,
    "CIA":              EntityLogic_CIA,
    "FBI":              EntityLogic_FBI,
    "NSA":              EntityLogic_NSA,
    "DHS":              EntityLogic_DHS,
    "MOSSAD":           EntityLogic_MOSSAD,
}


def get_entity(entity_id: str, **kwargs) -> EntityLogicBase:
    """Factory: instantiate an EntityLogic by ID."""
    cls = _ENTITY_REGISTRY.get(entity_id.upper())
    if not cls:
        raise ValueError(f"Unknown entity: {entity_id}. Available: {list(_ENTITY_REGISTRY)}")
    return cls(**kwargs)


def analyze_entity(entity_id: str, data: Optional[dict] = None, **kwargs) -> EntityLogicResult:
    """One-call convenience: get entity + run analysis."""
    return get_entity(entity_id, **kwargs).analyze(data)


def analyze_all(data_map: Optional[Dict[str, dict]] = None) -> Dict[str, EntityLogicResult]:
    """Run all 12 entities and return results dict."""
    data_map = data_map or {}
    return {
        eid: get_entity(eid).analyze(data_map.get(eid))
        for eid in _ENTITY_REGISTRY
    }


ENTITY_IDS = list(_ENTITY_REGISTRY.keys())
