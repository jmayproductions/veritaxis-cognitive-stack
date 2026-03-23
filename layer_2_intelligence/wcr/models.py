"""
WCR-100 v1.0 (Warfare Confidence Rating System) — Data Models
===============================================================

Quantifies a nation's perceived + structural likelihood of "winning" conflict.

7 CORE COMPONENTS (weighted):
1. NI (Narrative Invincibility) — 20% — "We win because we're us"
2. AS (Ally Shield Strength) — 20% — "If we fight, others fight for us"
3. PR (Proxy Network Reach) — 15% — "We don't fight directly"
4. RC (Resource Control) — 15% — Energy + food + materials independence
5. ML (Military Logistics) — 10% — Supply chains + deployment + sustainment
6. EI (Economic Insulation) — 10% — Sanction resistance + currency dominance
7. GI (Geographic Insulation) — 10% — Natural protection + distance from enemies

FORMULA:
WCR = (NI × 0.20) + (AS × 0.20) + (PR × 0.15) + (RC × 0.15) +
      (ML × 0.10) + (EI × 0.10) + (GI × 0.10)

FAILSAFE MODIFIERS:
- Overconfidence Penalty: If NI > ML by 30+, subtract 10-20
- Isolation Penalty: If AS < 30, cap WCR at 65
- Multi-Front Risk: If surrounded by threats, subtract 5-15

OUTPUT TIERS:
0-30   → Fragile / collapse risk
30-50  → Defensive only
50-70  → Regional contender
70-85  → Major power confidence
85-100 → Global dominance confidence
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional
from enum import Enum
from datetime import datetime


# ============================================================================
# ENUMERATIONS
# ============================================================================

class ConfidenceTier(Enum):
    """WCR confidence tier classification."""
    FRAGILE = "fragile"                    # 0-30: Collapse risk
    DEFENSIVE_ONLY = "defensive_only"      # 30-50: Can defend, not project
    REGIONAL_CONTENDER = "regional_contender"  # 50-70: Regional power
    MAJOR_POWER = "major_power"            # 70-85: High confidence
    GLOBAL_DOMINANCE = "global_dominance"  # 85-100: Superpower confidence


class ComponentCategory(Enum):
    """WCR component classification."""
    PSYCHOLOGICAL = "psychological"      # NI
    STRUCTURAL = "structural"            # AS, PR, RC, ML, EI, GI
    MATERIAL = "material"                # RC, ML
    DIPLOMATIC = "diplomatic"            # AS, PR
    GEOGRAPHIC = "geographic"            # GI


# ============================================================================
# CORE COMPONENTS (7 SCORES)
# ============================================================================

@dataclass
class WCRComponents:
    """
    7 core confidence components (all 0-100).
    
    Attributes:
        ni: Narrative Invincibility (20% weight)
        as_score: Ally Shield Strength (20% weight)
        pr: Proxy Network Reach (15% weight)
        rc: Resource Control (15% weight)
        ml: Military Logistics (10% weight)
        ei: Economic Insulation (10% weight)
        gi: Geographic Insulation (10% weight)
    """
    ni: float = 0.0    # Narrative Invincibility
    as_score: float = 0.0  # Ally Shield (renamed to avoid Python keyword)
    pr: float = 0.0    # Proxy Network
    rc: float = 0.0    # Resource Control
    ml: float = 0.0    # Military Logistics
    ei: float = 0.0    # Economic Insulation
    gi: float = 0.0    # Geographic Insulation
    
    def __post_init__(self):
        """Validate all scores are 0-100."""
        for field_name in ['ni', 'as_score', 'pr', 'rc', 'ml', 'ei', 'gi']:
            value = getattr(self, field_name)
            if not 0 <= value <= 100:
                raise ValueError(f"{field_name} must be 0-100, got {value}")
    
    def calculate_raw_wcr(self) -> float:
        """
        Calculate raw WCR before modifiers.
        
        Formula:
        WCR = (NI × 0.20) + (AS × 0.20) + (PR × 0.15) + (RC × 0.15) +
              (ML × 0.10) + (EI × 0.10) + (GI × 0.10)
        
        Returns:
            Raw WCR score (0-100)
        """
        return (
            self.ni * 0.20 +
            self.as_score * 0.20 +
            self.pr * 0.15 +
            self.rc * 0.15 +
            self.ml * 0.10 +
            self.ei * 0.10 +
            self.gi * 0.10
        )
    
    def get_breakdown(self) -> Dict[str, float]:
        """Get weighted contribution of each component."""
        return {
            "ni": self.ni * 0.20,
            "ally_shield": self.as_score * 0.20,
            "proxy_network": self.pr * 0.15,
            "resource_control": self.rc * 0.15,
            "military_logistics": self.ml * 0.10,
            "economic_insulation": self.ei * 0.10,
            "geographic_insulation": self.gi * 0.10
        }
    
    def get_strongest_component(self) -> str:
        """Identify primary confidence driver."""
        components = {
            "narrative": self.ni,
            "allies": self.as_score,
            "proxies": self.pr,
            "resources": self.rc,
            "logistics": self.ml,
            "economy": self.ei,
            "geography": self.gi
        }
        return max(components, key=components.get)
    
    def get_weakest_component(self) -> str:
        """Identify primary vulnerability."""
        components = {
            "narrative": self.ni,
            "allies": self.as_score,
            "proxies": self.pr,
            "resources": self.rc,
            "logistics": self.ml,
            "economy": self.ei,
            "geography": self.gi
        }
        return min(components, key=components.get)


# ============================================================================
# NARRATIVE INVINCIBILITY (NI) SUB-COMPONENTS
# ============================================================================

@dataclass
class NarrativeProfile:
    """
    Breakdown of Narrative Invincibility score.
    
    Sub-factors:
    - National myth of superiority
    - Media narrative control
    - Historical victory framing
    - Public morale under war
    """
    national_myth_strength: float = 0.0       # 0-100
    media_control_level: float = 0.0          # 0-100
    historical_victory_framing: float = 0.0   # 0-100
    public_morale_resilience: float = 0.0     # 0-100
    
    primary_narrative: str = ""               # e.g., "Divine mission", "Never defeated"
    mythologized_victories: List[str] = field(default_factory=list)
    narrative_weakness: Optional[str] = None  # e.g., "Recent defeats", "Internal division"
    
    def calculate_ni(self) -> float:
        """Calculate aggregate NI score."""
        return (
            self.national_myth_strength * 0.30 +
            self.media_control_level * 0.25 +
            self.historical_victory_framing * 0.25 +
            self.public_morale_resilience * 0.20
        )


# ============================================================================
# ALLY SHIELD (AS) SUB-COMPONENTS
# ============================================================================

@dataclass
class AllyShield:
    """
    Breakdown of Ally Shield Strength score.
    
    Sub-factors:
    - Formal military alliances (NATO-level)
    - Defense treaties
    - Nuclear umbrella access
    - Alliance reliability
    """
    formal_alliances: List[str] = field(default_factory=list)  # NATO, AUKUS, etc
    defense_treaties: List[str] = field(default_factory=list)   # Bilateral defense pacts
    nuclear_umbrella: bool = False                              # Protected by nuclear power
    alliance_reliability_score: float = 0.0                     # 0-100
    
    treaty_obligations_count: int = 0                           # Number of binding treaties
    major_ally_count: int = 0                                   # Allies with >70 SCIPS
    
    def calculate_as(self) -> float:
        """
        Calculate Ally Shield score.
        
        Tiers:
        0   → Isolated
        50  → Loose alliances
        80+ → Strong defense bloc
        100 → Global alliance backbone (NATO core, US)
        """
        score = 0.0
        
        # Formal alliances (40 points max)
        if "NATO" in self.formal_alliances or "AUKUS" in self.formal_alliances:
            score += 40.0
        elif self.formal_alliances:
            score += 20.0
        
        # Defense treaties (20 points max)
        score += min(20.0, self.treaty_obligations_count * 5.0)
        
        # Nuclear umbrella (20 points)
        if self.nuclear_umbrella:
            score += 20.0
        
        # Alliance reliability (20 points max)
        score += self.alliance_reliability_score * 0.20
        
        return min(100.0, score)


# ============================================================================
# PROXY NETWORK (PR) SUB-COMPONENTS
# ============================================================================

@dataclass
class ProxyNetwork:
    """
    Breakdown of Proxy Network Reach score.
    
    Sub-factors:
    - Militia groups controlled
    - Foreign influence operations
    - Intelligence reach
    - Ability to destabilize others indirectly
    """
    militia_groups: List[str] = field(default_factory=list)      # Hezbollah, Wagner, etc
    influence_operations_count: int = 0                          # Active ops globally
    intelligence_reach_score: float = 0.0                        # 0-100
    destabilization_capability: float = 0.0                      # 0-100
    
    regional_proxies: List[str] = field(default_factory=list)    # Regional influence
    global_networks: List[str] = field(default_factory=list)     # Global reach
    
    def calculate_pr(self) -> float:
        """
        Calculate Proxy Network score.
        
        Tiers:
        0   → None
        50  → Regional proxies
        80+ → Global proxy capability
        """
        score = 0.0
        
        # Militia groups (30 points max)
        score += min(30.0, len(self.militia_groups) * 10.0)
        
        # Influence operations (25 points max)
        score += min(25.0, self.influence_operations_count * 2.5)
        
        # Intelligence reach (25 points max)
        score += self.intelligence_reach_score * 0.25
        
        # Destabilization capability (20 points max)
        score += self.destabilization_capability * 0.20
        
        return min(100.0, score)


# ============================================================================
# FAILSAFE MODIFIERS
# ============================================================================

@dataclass
class WCRModifiers:
    """
    Failsafe modifiers to prevent inflated confidence ratings.
    
    Attributes:
        overconfidence_penalty: If NI > ML by 30+, subtract 10-20
        isolation_penalty: If AS < 30, cap WCR at 65
        multifront_risk_penalty: If surrounded by threats, subtract 5-15
    """
    overconfidence_penalty: float = 0.0       # 0-20 (subtracted from WCR)
    isolation_penalty: bool = False           # Caps WCR at 65 if True
    multifront_risk_penalty: float = 0.0      # 0-15 (subtracted from WCR)
    
    # Justifications
    overconfidence_reason: str = ""
    isolation_reason: str = ""
    multifront_reason: str = ""
    
    def total_penalty(self) -> float:
        """Calculate total penalty to subtract from raw WCR."""
        return self.overconfidence_penalty + self.multifront_risk_penalty
    
    def apply_cap(self, score: float) -> float:
        """Apply isolation cap if needed."""
        if self.isolation_penalty:
            return min(65.0, score)
        return score


# ============================================================================
# COMPLETE WCR RATING
# ============================================================================

@dataclass
class WCRRating:
    """
    Complete Warfare Confidence Rating result.
    
    Attributes:
        country_name: Nation being rated
        components: 7 component scores
        modifiers: Failsafe penalties
        raw_score: Pre-modifier WCR (0-100)
        adjusted_score: Final WCR after modifiers (0-100)
        tier: Confidence tier classification
        generated_at: Timestamp
    """
    country_name: str
    iso_code: str
    
    # Core data
    components: WCRComponents
    modifiers: WCRModifiers
    
    # Calculated scores
    raw_score: float = 0.0
    adjusted_score: float = 0.0
    
    # Classification
    tier: ConfidenceTier = ConfidenceTier.FRAGILE
    
    # Metadata
    generated_at: datetime = field(default_factory=datetime.now)
    confidence_level: float = 0.0  # Data quality confidence (0-100)
    
    def __post_init__(self):
        """Calculate scores if not already set."""
        if self.raw_score == 0.0:
            self.raw_score = self.components.calculate_raw_wcr()
        
        if self.adjusted_score == 0.0:
            # Apply penalties
            score = self.raw_score - self.modifiers.total_penalty()
            # Apply isolation cap
            score = self.modifiers.apply_cap(score)
            self.adjusted_score = max(0.0, min(100.0, score))
        
        # Classify tier
        self.tier = self._classify_tier(self.adjusted_score)
    
    def _classify_tier(self, score: float) -> ConfidenceTier:
        """Classify WCR score into tier."""
        if score >= 85:
            return ConfidenceTier.GLOBAL_DOMINANCE
        elif score >= 70:
            return ConfidenceTier.MAJOR_POWER
        elif score >= 50:
            return ConfidenceTier.REGIONAL_CONTENDER
        elif score >= 30:
            return ConfidenceTier.DEFENSIVE_ONLY
        else:
            return ConfidenceTier.FRAGILE
    
    def summary(self) -> str:
        """Generate one-line summary."""
        strongest = self.components.get_strongest_component()
        weakest = self.components.get_weakest_component()
        
        return (
            f"{self.country_name} — WCR {self.adjusted_score:.1f}/100 ({self.tier.value.upper()}), "
            f"strongest: {strongest}, weakest: {weakest}, "
            f"penalties: {self.modifiers.total_penalty():.0f}"
        )
    
    def to_dict(self) -> Dict:
        """Export rating as dictionary."""
        return {
            "country_name": self.country_name,
            "iso_code": self.iso_code,
            "wcr_score": {
                "raw": round(self.raw_score, 1),
                "adjusted": round(self.adjusted_score, 1),
                "tier": self.tier.value
            },
            "components": {
                "narrative_invincibility": self.components.ni,
                "ally_shield": self.components.as_score,
                "proxy_network": self.components.pr,
                "resource_control": self.components.rc,
                "military_logistics": self.components.ml,
                "economic_insulation": self.components.ei,
                "geographic_insulation": self.components.gi
            },
            "breakdown": self.components.get_breakdown(),
            "modifiers": {
                "overconfidence_penalty": self.modifiers.overconfidence_penalty,
                "isolation_penalty": self.modifiers.isolation_penalty,
                "multifront_risk_penalty": self.modifiers.multifront_risk_penalty,
                "total_penalty": self.modifiers.total_penalty()
            },
            "strengths": self.components.get_strongest_component(),
            "weaknesses": self.components.get_weakest_component(),
            "generated_at": self.generated_at.isoformat(),
            "confidence": self.confidence_level
        }
    
    def get_interpretation(self) -> str:
        """Get tactical interpretation of WCR score."""
        tier_interpretations = {
            ConfidenceTier.FRAGILE: "High collapse risk. Cannot sustain conflict. Victory unlikely unless purely defensive.",
            ConfidenceTier.DEFENSIVE_ONLY: "Can defend borders but not project power. Long conflicts drain rapidly.",
            ConfidenceTier.REGIONAL_CONTENDER: "Can fight regional conflicts with moderate confidence. Limited global reach.",
            ConfidenceTier.MAJOR_POWER: "High confidence in conventional victory. Can sustain prolonged conflict.",
            ConfidenceTier.GLOBAL_DOMINANCE: "Superpower confidence. Believes it can win any conflict. Backed by systems."
        }
        return tier_interpretations[self.tier]
