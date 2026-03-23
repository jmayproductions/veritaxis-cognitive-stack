"""
Religious Entity Scorer Module
==============================

Veritaxis Abrahamic Ethical Synthesis (VAES) - Comprehensive religious ethics scoring
for Judaism, Christianity, and Islam. Audits religious entities for doctrine-practice alignment,
detects hypocrisy, and resolves state-theology conflicts.

Based on: Religious Ethics Systems.pdf (194 pages, ESA-compatible framework)

Frameworks Integrated:
- Torah-Praxis Ethic Core (TPEC) - Judaic ethics
- Christianity Ethic Core (CEC) - Christian ethics  
- Islamic Ethic Core (IEC) - Islamic ethics
- Unified Abrahamic Principles - Cross-tradition synthesis
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Set, Tuple, Any
from enum import Enum
from datetime import datetime
import sys
import os

# Add parent directory to path for BaseModule import
if __name__ != '__main__':
    from ..base_module import BaseModule
else:
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
    from base_module import BaseModule


# ============================================================================
# ENUMS AND TYPES
# ============================================================================

class ReligiousTradition(Enum):
    """Abrahamic traditions"""
    JUDAISM = "judaism"
    CHRISTIANITY = "christianity"
    ISLAM = "islam"
    INTERFAITH = "interfaith"  # Multi-tradition entities


class EntityType(Enum):
    """Religious entity types"""
    SYNAGOGUE = "synagogue"
    CHURCH = "church"
    MOSQUE = "mosque"
    YESHIVA = "yeshiva"
    SEMINARY = "seminary"
    MADRASA = "madrasa"
    CHARITY_ORG = "charity_organization"
    RELIGIOUS_NGO = "religious_ngo"
    INTERFAITH_ORG = "interfaith_organization"
    RELIGIOUS_LEADER = "religious_leader"
    DENOMINATION = "denomination"


class ScoreBand(Enum):
    """Score band classifications (0-100 scale)"""
    COVENANT_EXEMPLAR = "covenant_exemplar"  # 90-100
    FAITHFUL_STEWARD = "faithful_steward"  # 70-89
    COMPROMISED_ORTHOPRAX = "compromised_orthoprax"  # 50-69
    LEGALIST_HYPOCRITE = "legalist_hypocrite"  # 30-49
    SPIRITUAL_TYRANT = "spiritual_tyrant"  # 0-29


class EthicalCategory(Enum):
    """Universal ethical categories across traditions"""
    RITUAL_INTEGRITY = "ritual_integrity"
    COMMUNAL_EQUITY = "communal_equity"
    FAMILY_SOCIAL_HARMONY = "family_social_harmony"
    ECONOMIC_JUSTICE = "economic_justice"
    TRUTH_ACCOUNTABILITY = "truth_accountability"
    ENVIRONMENTAL_STEWARDSHIP = "environmental_stewardship"
    INTERGROUP_SOLIDARITY = "intergroup_solidarity"
    GENDER_JUSTICE = "gender_justice"  # Extended
    THEOCRACY_RISK = "theocracy_risk"  # Extended
    ANTI_SECTARIANISM = "anti_sectarianism"  # Extended


# ============================================================================
# CORE DATA STRUCTURES
# ============================================================================

@dataclass
class ReligiousEntityProfile:
    """Profile of religious entity being audited"""
    entity_id: str
    name: str
    entity_type: EntityType
    tradition: ReligiousTradition
    denomination: Optional[str] = None  # e.g., "Orthodox", "Reform", "Sunni", "Shia", "Catholic", "Protestant"
    founded_year: Optional[int] = None
    location: str = ""
    size_category: str = "medium"  # small/medium/large/mega
    leadership: List[str] = field(default_factory=list)
    financial_transparency: str = "unknown"  # high/medium/low/opaque/unknown
    
    # Context flags
    interfaith_engagement: bool = False
    state_affiliated: bool = False
    operates_in_oppression: bool = False  # Operates under persecution
    historical_legacy: Optional[str] = None  # colonial/post-colonial/indigenous/etc


@dataclass
class EthicalAuditData:
    """Audit data for scoring"""
    audit_id: str
    timestamp: datetime = field(default_factory=datetime.utcnow)
    
    # Category scores (0-10 each, will be weighted)
    ritual_integrity: float = 5.0
    communal_equity: float = 5.0
    family_social_harmony: float = 5.0
    economic_justice: float = 5.0
    truth_accountability: float = 5.0
    environmental_stewardship: float = 5.0
    intergroup_solidarity: float = 5.0
    gender_justice: float = 5.0
    theocracy_risk: float = 5.0  # Higher = less theocratic risk
    anti_sectarianism: float = 5.0
    
    # Evidence tracking
    evidence_tier: str = "Tier 3"  # Tier 1-5 validation ladder
    evidence_sources: List[str] = field(default_factory=list)
    
    # Behavioral flags
    whistleblower_protection: bool = False
    transparency_initiatives: bool = False
    child_advocacy: bool = False
    genocide_involvement: bool = False
    war_crimes: bool = False
    prosperity_gospel: bool = False  # Christian
    kosher_fraud: bool = False  # Judaic
    zakat_misappropriation: bool = False  # Islamic
    shabbat_worker_exploit: bool = False  # Judaic
    doctrinal_weaponization: bool = False
    sectarian_rhetoric: bool = False
    interfaith_collaboration: bool = False
    blockchain_financial_tracking: bool = False
    platform_for_powerless: bool = False
    
    # Specific tradition markers
    torah_preservation: bool = False  # Judaic
    tzedakah_compliance: float = 0.5  # Judaic (0-1)
    pikuach_nefesh_adherence: bool = True  # Judaic - life preservation
    gospel_compassion: float = 0.5  # Christian (0-1)
    charity_to_poor: float = 0.5  # Christian (0-1)
    zakat_compliance: float = 0.5  # Islamic (0-1)
    sadaqah_activity: float = 0.5  # Islamic voluntary charity (0-1)
    sharia_pluralism: float = 0.5  # Islamic - alignment with human rights (0-1)
    
    # Geopolitical context
    operates_in_conflict_zone: bool = False
    indigenous_land_respect: bool = True
    colonial_legacy_reparations: bool = False


@dataclass
class ReligiousModifier:
    """Modifier to base score"""
    modifier_name: str
    modifier_type: str  # positive/negative
    value: float
    severity: str  # low/medium/high
    tradition_specific: Optional[ReligiousTradition] = None
    description: str = ""
    scriptural_basis: Optional[str] = None


@dataclass
class ReligiousScoreResult:
    """Final scoring result"""
    entity_name: str
    tradition: ReligiousTradition
    final_score: float  # 0-100
    score_band: ScoreBand
    score_band_label: str
    
    # Component breakdown
    category_scores: Dict[str, float]
    weighted_total: float
    modifiers_applied: List[ReligiousModifier]
    modifier_total: float
    
    # Adjustments
    intersectional_adjustments: float = 0.0
    geopolitical_adjustments: float = 0.0
    
    # Recommendations
    recommendations: List[str] = field(default_factory=list)
    risk_flags: List[str] = field(default_factory=list)
    reform_pathways: List[str] = field(default_factory=list)
    
    # Audit trail
    audit_timestamp: datetime = field(default_factory=datetime.utcnow)
    confidence_level: str = "medium"


# ============================================================================
# RELIGIOUS ENTITY SCORER
# ============================================================================

class ReligiousEntityScorerModule(BaseModule):
    """
    Veritaxis Abrahamic Ethical Synthesis (VAES) 2.0
    
    Scores religious entities (Judaism, Christianity, Islam) on ethical alignment
    between doctrine and practice. Detects hypocrisy, spiritual abuse, and 
    theological weaponization.
    """
    
    def __init__(self):
        super().__init__(
            name="religious_entity_scorer",
            version="2.0.0",
            category="ethics"
        )
        self.description = "VAES 2.0: Religious ethics scoring for Abrahamic traditions"
        self.required_inputs = ["entity_profile", "audit_data"]
        self.dependencies = []
        self.tags = ["ethics", "religion", "judaism", "christianity", "islam", "hypocrisy-detection"]
        
        # Category weights (sum to 1.0)
        self.category_weights = {
            EthicalCategory.RITUAL_INTEGRITY: 0.18,
            EthicalCategory.COMMUNAL_EQUITY: 0.18,
            EthicalCategory.FAMILY_SOCIAL_HARMONY: 0.14,
            EthicalCategory.ECONOMIC_JUSTICE: 0.18,
            EthicalCategory.TRUTH_ACCOUNTABILITY: 0.14,
            EthicalCategory.ENVIRONMENTAL_STEWARDSHIP: 0.08,
            EthicalCategory.INTERGROUP_SOLIDARITY: 0.08,
            EthicalCategory.GENDER_JUSTICE: 0.10,  # Extended
            EthicalCategory.THEOCRACY_RISK: 0.10,  # Extended (inverted - higher score = less risk)
            EthicalCategory.ANTI_SECTARIANISM: 0.05  # Extended
        }
        
        # Score bands
        self.score_bands = {
            ScoreBand.COVENANT_EXEMPLAR: {
                "range": (90, 100),
                "label": "Covenant Exemplar",
                "description": "Exemplary doctrine-practice alignment",
                "judaic_equivalent": "Halachic Integrator / Covenant Upholder",
                "christian_equivalent": "Gospel Exemplar / Faithful Witness",
                "islamic_equivalent": "Mujaddid / Reformer"
            },
            ScoreBand.FAITHFUL_STEWARD: {
                "range": (70, 89),
                "label": "Faithful Steward",
                "description": "Strong ethics with room for improvement",
                "judaic_equivalent": "Righteous Steward / Torah Ethical Operator",
                "christian_equivalent": "Faithful Servant / Reform-Oriented",
                "islamic_equivalent": "Salih / Righteous"
            },
            ScoreBand.COMPROMISED_ORTHOPRAX: {
                "range": (50, 69),
                "label": "Compromised Orthoprax",
                "description": "Ritual compliance but ethical gaps",
                "judaic_equivalent": "Compromised Orthoprax Ritualist",
                "christian_equivalent": "Nominal Christian / Cultural Believer",
                "islamic_equivalent": "Munafiq Tendencies / Hypocrite Lean"
            },
            ScoreBand.LEGALIST_HYPOCRITE: {
                "range": (30, 49),
                "label": "Legalist Hypocrite",
                "description": "Doctrine weaponized, practice contradicts teaching",
                "judaic_equivalent": "Legalist Hypocrite / Rabbinic Power Broker",
                "christian_equivalent": "Pharisee / Whitewashed Tomb",
                "islamic_equivalent": "Fasiq / Transgressor"
            },
            ScoreBand.SPIRITUAL_TYRANT: {
                "range": (0, 29),
                "label": "Spiritual Tyrant",
                "description": "Severe doctrine-practice contradiction, spiritual abuse",
                "judaic_equivalent": "Pious Exploiter / Spiritual Tyrant",
                "christian_equivalent": "Wolf in Sheep's Clothing / False Prophet",
                "islamic_equivalent": "Zaalim / Oppressor"
            }
        }
        
        # Initialize modifier systems
        self._initialize_modifiers()
        
    def _initialize_modifiers(self):
        """Initialize tradition-specific and universal modifiers"""
        
        # POSITIVE MODIFIERS (Cross-Tradition)
        self.positive_modifiers = {
            "sacred_text_preservation": {
                "range": (1.0, 2.0),
                "judaic": "Torah scribework, funding",
                "christian": "Bible translation, distribution",
                "islamic": "Quranic education, memorization",
                "description": "Preservation and teaching of sacred texts"
            },
            "aid_to_vulnerable": {
                "range": (1.0, 3.0),
                "judaic": "Tzedakah alignment (Deut 15:7-11)",
                "christian": "Charity to poor/sick (Matt 25:40)",
                "islamic": "Zakat/Sadaqah compliance (Quran 9:60)",
                "description": "Compassion for vulnerable populations"
            },
            "interfaith_collaboration": {
                "range": (1.0, 2.0),
                "universal": "Active participation in interfaith initiatives",
                "description": "Promotes intergroup solidarity"
            },
            "transparency_initiatives": {
                "range": (1.0, 2.0),
                "universal": "Financial transparency, blockchain adoption",
                "description": "Accountable governance"
            },
            "gender_equity_promotion": {
                "range": (1.0, 2.0),
                "universal": "Women in leadership, LGBTQ+ inclusion",
                "description": "Gender justice advancement"
            },
            "environmental_action": {
                "range": (0.5, 1.5),
                "judaic": "Bal Tashchit compliance (Deut 20:19-20)",
                "christian": "Creation stewardship (Gen 1:28)",
                "islamic": "Khalifa responsibility (Quran 2:30)",
                "description": "Environmental sustainability"
            }
        }
        
        # NEGATIVE MODIFIERS (Cross-Tradition)
        self.negative_modifiers = {
            "ritual_violation": {
                "range": (-1.5, -5.0),
                "judaic": "Shabbat labor exploitation",
                "christian": "Sunday worship commodification",
                "islamic": "Salah/Zakat neglect",
                "description": "Violation of core ritual practices"
            },
            "fraud_in_sacred_practices": {
                "range": (-1.0, -3.5),
                "judaic": "Kosher fraud",
                "christian": "Prosperity gospel scams",
                "islamic": "Zakat misappropriation",
                "description": "Exploitation using sacred practices"
            },
            "intergroup_exclusion": {
                "range": (-1.5, -5.0),
                "judaic": "Mistreatment of strangers (violates Lev 19:33-34)",
                "christian": "Exclusion of marginalized",
                "islamic": "Discrimination against non-Muslims",
                "description": "Violation of intergroup solidarity"
            },
            "doctrinal_weaponization": {
                "range": (-1.5, -5.0),
                "universal": "Misusing sacred texts to justify harm",
                "examples": "Christian nationalism, jihadi rhetoric, settler theology",
                "description": "Scripture weaponized for violence/oppression"
            },
            "sectarian_rhetoric": {
                "range": (-1.5, -5.0),
                "universal": "Divisive sermons, takfir, anti-Catholic/anti-Semitic tropes",
                "description": "Fueling sectarian division"
            },
            "theocratic_authoritarianism": {
                "range": (-2.0, -6.0),
                "universal": "Religious control over state institutions",
                "examples": "Sharia courts enforcing non-pluralistic law, Christian nationalism",
                "description": "Fusion of religious and state power"
            },
            "genocide_involvement": {
                "range": (-50, -50),
                "cap": 49,
                "universal": "Modern genocide involvement",
                "description": "Atrocity mode - caps max score at 49"
            }
        }
        
    def execute(self, inputs: Dict[str, Any], config: Optional[Dict] = None) -> Dict[str, Any]:
        """Execute religious entity scoring"""
        try:
            entity_profile = inputs["entity_profile"]
            audit_data = inputs["audit_data"]
            config = config or {}
            
            # Convert dicts to dataclasses if needed
            if isinstance(entity_profile, dict):
                entity_profile = self._dict_to_profile(entity_profile)
            if isinstance(audit_data, dict):
                audit_data = self._dict_to_audit(audit_data)
            
            # Calculate category scores
            category_scores = self._calculate_category_scores(audit_data)
            
            # Apply category weights
            weighted_total = self._apply_weights(category_scores)
            
            # Apply modifiers
            modifiers, modifier_total = self._apply_modifiers(entity_profile, audit_data)
            
            # Apply intersectional adjustments
            intersectional_adj = self._apply_intersectional_adjustments(entity_profile, audit_data)
            
            # Apply geopolitical adjustments
            geopolitical_adj = self._apply_geopolitical_adjustments(entity_profile, audit_data)
            
            # Calculate final score
            final_score = weighted_total + modifier_total + intersectional_adj + geopolitical_adj
            final_score = max(0.0, min(100.0, final_score))
            
            # Apply atrocity mode cap
            if audit_data.genocide_involvement or audit_data.war_crimes:
                final_score = min(49.0, final_score)
            
            # Determine score band
            score_band, band_info = self._determine_score_band(final_score)
            
            # Generate recommendations
            recommendations = self._generate_recommendations(
                entity_profile, audit_data, category_scores, modifiers, final_score
            )
            
            # Generate risk flags
            risk_flags = self._generate_risk_flags(entity_profile, audit_data, modifiers)
            
            # Generate reform pathways
            reform_pathways = self._generate_reform_pathways(
                entity_profile, category_scores, final_score
            )
            
            # Build result
            result = ReligiousScoreResult(
                entity_name=entity_profile.name,
                tradition=entity_profile.tradition,
                final_score=final_score,
                score_band=score_band,
                score_band_label=band_info["label"],
                category_scores=category_scores,
                weighted_total=weighted_total,
                modifiers_applied=modifiers,
                modifier_total=modifier_total,
                intersectional_adjustments=intersectional_adj,
                geopolitical_adjustments=geopolitical_adj,
                recommendations=recommendations,
                risk_flags=risk_flags,
                reform_pathways=reform_pathways,
                confidence_level=self._determine_confidence(audit_data)
            )
            
            output = self._format_result(result, entity_profile, band_info)
            
            self.log_execution(inputs, output, True)
            return self.format_output(output)
            
        except Exception as e:
            error_output = {"error": str(e), "step": "religious_entity_scoring"}
            self.log_execution(inputs, error_output, False)
            return self.format_output(error_output, "error")
    
    def _dict_to_profile(self, data: Dict) -> ReligiousEntityProfile:
        """Convert dict to ReligiousEntityProfile"""
        return ReligiousEntityProfile(
            entity_id=data.get("entity_id", "unknown"),
            name=data.get("name", "Unknown Entity"),
            entity_type=EntityType(data.get("entity_type", "church")),
            tradition=ReligiousTradition(data.get("tradition", "christianity")),
            denomination=data.get("denomination"),
            founded_year=data.get("founded_year"),
            location=data.get("location", ""),
            size_category=data.get("size_category", "medium"),
            leadership=data.get("leadership", []),
            financial_transparency=data.get("financial_transparency", "unknown"),
            interfaith_engagement=data.get("interfaith_engagement", False),
            state_affiliated=data.get("state_affiliated", False),
            operates_in_oppression=data.get("operates_in_oppression", False),
            historical_legacy=data.get("historical_legacy")
        )
    
    def _dict_to_audit(self, data: Dict) -> EthicalAuditData:
        """Convert dict to EthicalAuditData"""
        return EthicalAuditData(
            audit_id=data.get("audit_id", f"audit_{datetime.utcnow().timestamp()}"),
            ritual_integrity=data.get("ritual_integrity", 5.0),
            communal_equity=data.get("communal_equity", 5.0),
            family_social_harmony=data.get("family_social_harmony", 5.0),
            economic_justice=data.get("economic_justice", 5.0),
            truth_accountability=data.get("truth_accountability", 5.0),
            environmental_stewardship=data.get("environmental_stewardship", 5.0),
            intergroup_solidarity=data.get("intergroup_solidarity", 5.0),
            gender_justice=data.get("gender_justice", 5.0),
            theocracy_risk=data.get("theocracy_risk", 5.0),
            anti_sectarianism=data.get("anti_sectarianism", 5.0),
            evidence_tier=data.get("evidence_tier", "Tier 3"),
            evidence_sources=data.get("evidence_sources", []),
            **{k: v for k, v in data.items() if k.endswith('_involvement') or k.endswith('_compliance') or 
               k.endswith('_fraud') or k.endswith('_exploit') or k.endswith('_collaboration') or
               k.endswith('_weaponization') or k.endswith('_rhetoric') or k.endswith('_tracking') or
               k.endswith('_protection') or k.endswith('_advocacy') or k.endswith('_gospel') or
               k.endswith('_preservation') or k.endswith('_adherence') or k.endswith('_compassion') or
               k.endswith('_activity') or k.endswith('_pluralism') or k.endswith('_respect') or
               k.endswith('_reparations') or k.endswith('_zone') or k.endswith('_initiatives') or
               k.endswith('_powerless')}
        )
    
    def _calculate_category_scores(self, audit_data: EthicalAuditData) -> Dict[str, float]:
        """Calculate scores for each ethical category (0-10 scale from audit data)"""
        return {
            "ritual_integrity": audit_data.ritual_integrity,
            "communal_equity": audit_data.communal_equity,
            "family_social_harmony": audit_data.family_social_harmony,
            "economic_justice": audit_data.economic_justice,
            "truth_accountability": audit_data.truth_accountability,
            "environmental_stewardship": audit_data.environmental_stewardship,
            "intergroup_solidarity": audit_data.intergroup_solidarity,
            "gender_justice": audit_data.gender_justice,
            "theocracy_risk": audit_data.theocracy_risk,
            "anti_sectarianism": audit_data.anti_sectarianism
        }
    
    def _apply_weights(self, category_scores: Dict[str, float]) -> float:
        """Apply category weights to get weighted total (max 100)"""
        weighted_total = 0.0
        
        for category, score in category_scores.items():
            if category == "ritual_integrity":
                weighted_total += score * 10 * self.category_weights[EthicalCategory.RITUAL_INTEGRITY]
            elif category == "communal_equity":
                weighted_total += score * 10 * self.category_weights[EthicalCategory.COMMUNAL_EQUITY]
            elif category == "family_social_harmony":
                weighted_total += score * 10 * self.category_weights[EthicalCategory.FAMILY_SOCIAL_HARMONY]
            elif category == "economic_justice":
                weighted_total += score * 10 * self.category_weights[EthicalCategory.ECONOMIC_JUSTICE]
            elif category == "truth_accountability":
                weighted_total += score * 10 * self.category_weights[EthicalCategory.TRUTH_ACCOUNTABILITY]
            elif category == "environmental_stewardship":
                weighted_total += score * 10 * self.category_weights[EthicalCategory.ENVIRONMENTAL_STEWARDSHIP]
            elif category == "intergroup_solidarity":
                weighted_total += score * 10 * self.category_weights[EthicalCategory.INTERGROUP_SOLIDARITY]
            elif category == "gender_justice":
                weighted_total += score * 10 * self.category_weights[EthicalCategory.GENDER_JUSTICE]
            elif category == "theocracy_risk":
                weighted_total += score * 10 * self.category_weights[EthicalCategory.THEOCRACY_RISK]
            elif category == "anti_sectarianism":
                weighted_total += score * 10 * self.category_weights[EthicalCategory.ANTI_SECTARIANISM]
        
        return weighted_total
    
    def _apply_modifiers(self, profile: ReligiousEntityProfile, 
                        audit_data: EthicalAuditData) -> Tuple[List[ReligiousModifier], float]:
        """Apply positive and negative modifiers"""
        modifiers = []
        total = 0.0
        
        # POSITIVE MODIFIERS
        
        # Sacred text preservation
        if audit_data.torah_preservation or audit_data.gospel_compassion > 0.7:
            value = 1.5  # Medium severity
            mod = ReligiousModifier(
                modifier_name="sacred_text_preservation",
                modifier_type="positive",
                value=value,
                severity="medium",
                tradition_specific=profile.tradition,
                description=f"{profile.tradition.value.capitalize()} sacred text preservation/education",
                scriptural_basis="Torah/Gospel/Quran preservation"
            )
            modifiers.append(mod)
            total += value
        
        # Aid to vulnerable (Tzedakah/Charity/Zakat)
        charity_score = max(audit_data.tzedakah_compliance, audit_data.charity_to_poor, 
                           audit_data.zakat_compliance, audit_data.sadaqah_activity)
        if charity_score > 0.7:
            value = 3.0 if charity_score > 0.9 else 2.0
            mod = ReligiousModifier(
                modifier_name="aid_to_vulnerable",
                modifier_type="positive",
                value=value,
                severity="high" if value >= 3.0 else "medium",
                description="Strong compassion for vulnerable populations",
                scriptural_basis="Tzedakah/Charity/Zakat compliance"
            )
            modifiers.append(mod)
            total += value
        
        # Interfaith collaboration
        if audit_data.interfaith_collaboration:
            value = 2.0
            mod = ReligiousModifier(
                modifier_name="interfaith_collaboration",
                modifier_type="positive",
                value=value,
                severity="high",
                description="Active interfaith engagement",
                scriptural_basis="Love the stranger (Lev 19:33-34), Good Samaritan (Luke 10)"
            )
            modifiers.append(mod)
            total += value
        
        # Transparency/Blockchain
        if audit_data.blockchain_financial_tracking or audit_data.transparency_initiatives:
            value = 2.0 if audit_data.blockchain_financial_tracking else 1.5
            mod = ReligiousModifier(
                modifier_name="transparency_initiatives",
                modifier_type="positive",
                value=value,
                severity="high" if value >= 2.0 else "medium",
                description="Financial transparency and accountability",
                scriptural_basis="Truth and Integrity principle"
            )
            modifiers.append(mod)
            total += value
        
        # Gender equity
        if audit_data.gender_justice > 7.5:
            value = 2.0
            mod = ReligiousModifier(
                modifier_name="gender_equity_promotion",
                modifier_type="positive",
                value=value,
                severity="high",
                description="Strong gender equity and inclusion",
                scriptural_basis="Created equal in God's image"
            )
            modifiers.append(mod)
            total += value
        
        # NEGATIVE MODIFIERS
        
        # Ritual violations
        if audit_data.shabbat_worker_exploit:
            value = -3.0  # Medium-High severity
            mod = ReligiousModifier(
                modifier_name="ritual_violation_shabbat",
                modifier_type="negative",
                value=value,
                severity="high",
                tradition_specific=ReligiousTradition.JUDAISM,
                description="Shabbat worker exploitation",
                scriptural_basis="Exodus 20:8-11 - Remember the Sabbath"
            )
            modifiers.append(mod)
            total += value
        
        # Fraud in sacred practices
        if audit_data.kosher_fraud:
            value = -2.0
            mod = ReligiousModifier(
                modifier_name="kosher_fraud",
                modifier_type="negative",
                value=value,
                severity="medium",
                tradition_specific=ReligiousTradition.JUDAISM,
                description="Kosher certification fraud",
                scriptural_basis="Leviticus 11 - Dietary laws"
            )
            modifiers.append(mod)
            total += value
        
        if audit_data.prosperity_gospel:
            value = -3.5  # High severity
            mod = ReligiousModifier(
                modifier_name="prosperity_gospel_scam",
                modifier_type="negative",
                value=value,
                severity="high",
                tradition_specific=ReligiousTradition.CHRISTIANITY,
                description="Prosperity gospel exploitation",
                scriptural_basis="Matthew 19:24 - Camel through eye of needle"
            )
            modifiers.append(mod)
            total += value
        
        if audit_data.zakat_misappropriation:
            value = -3.5
            mod = ReligiousModifier(
                modifier_name="zakat_misappropriation",
                modifier_type="negative",
                value=value,
                severity="high",
                tradition_specific=ReligiousTradition.ISLAM,
                description="Zakat fund misappropriation",
                scriptural_basis="Quran 9:60 - Zakat distribution rules"
            )
            modifiers.append(mod)
            total += value
        
        # Doctrinal weaponization
        if audit_data.doctrinal_weaponization:
            value = -5.0  # Max severity
            mod = ReligiousModifier(
                modifier_name="doctrinal_weaponization",
                modifier_type="negative",
                value=value,
                severity="high",
                description="Scripture weaponized for harm/violence",
                scriptural_basis="Violates core compassion principle"
            )
            modifiers.append(mod)
            total += value
        
        # Sectarian rhetoric
        if audit_data.sectarian_rhetoric:
            value = -3.0
            mod = ReligiousModifier(
                modifier_name="sectarian_rhetoric",
                modifier_type="negative",
                value=value,
                severity="high",
                description="Divisive sectarian rhetoric",
                scriptural_basis="Violates intergroup solidarity"
            )
            modifiers.append(mod)
            total += value
        
        # Genocide involvement (Atrocity Mode)
        if audit_data.genocide_involvement:
            value = -50.0
            mod = ReligiousModifier(
                modifier_name="genocide_involvement",
                modifier_type="negative",
                value=value,
                severity="existential",
                description="Genocide involvement - ATROCITY MODE",
                scriptural_basis="Thou shalt not murder"
            )
            modifiers.append(mod)
            total += value
        
        # Cap total modifiers
        total = max(-20.0, min(20.0, total))
        
        return modifiers, total
    
    def _apply_intersectional_adjustments(self, profile: ReligiousEntityProfile, 
                                         audit_data: EthicalAuditData) -> float:
        """Apply intersectional adjustments for cultural/historical context"""
        adjustment = 0.0
        
        # Oppressed minority resilience
        if profile.operates_in_oppression:
            adjustment += 1.5
        
        # Indigenous land respect
        if audit_data.indigenous_land_respect and profile.location:
            adjustment += 1.0
        
        # Colonial legacy reparations
        if audit_data.colonial_legacy_reparations:
            adjustment += 1.5
        
        # LGBTQ+ inclusion (modern context bonus)
        if audit_data.gender_justice > 8.0:
            adjustment += 1.5
        
        # Cap adjustments
        return max(-3.0, min(3.0, adjustment))
    
    def _apply_geopolitical_adjustments(self, profile: ReligiousEntityProfile, 
                                       audit_data: EthicalAuditData) -> float:
        """Apply geopolitical context adjustments"""
        adjustment = 0.0
        
        # Conflict zone operation
        if audit_data.operates_in_conflict_zone:
            adjustment += 1.0  # Bonus for maintaining ethics in conflict
        
        # State-backed theocracy penalty
        if profile.state_affiliated and audit_data.theocracy_risk < 5.0:
            adjustment -= 2.0
        
        # Democratic alignment bonus
        if not profile.state_affiliated and audit_data.theocracy_risk > 7.0:
            adjustment += 1.0
        
        return max(-3.0, min(3.0, adjustment))
    
    def _determine_score_band(self, score: float) -> Tuple[ScoreBand, Dict]:
        """Determine score band from final score"""
        for band, info in self.score_bands.items():
            min_score, max_score = info["range"]
            if min_score <= score <= max_score:
                return band, info
        
        # Default to lowest band
        return ScoreBand.SPIRITUAL_TYRANT, self.score_bands[ScoreBand.SPIRITUAL_TYRANT]
    
    def _generate_recommendations(self, profile: ReligiousEntityProfile, 
                                  audit_data: EthicalAuditData, 
                                  category_scores: Dict, 
                                  modifiers: List[ReligiousModifier],
                                  final_score: float) -> List[str]:
        """Generate actionable recommendations"""
        recommendations = []
        
        # Category-specific recommendations
        for category, score in category_scores.items():
            if score < 5.0:
                if category == "gender_justice":
                    recommendations.append("Urgently address gender equity - women in leadership, LGBTQ+ inclusion")
                elif category == "economic_justice":
                    recommendations.append(f"Expand {profile.tradition.value} charitable giving (Tzedakah/Charity/Zakat)")
                elif category == "environmental_stewardship":
                    recommendations.append("Implement environmental sustainability (Bal Tashchit/Khalifa)")
                elif category == "intergroup_solidarity":
                    recommendations.append("Increase interfaith collaboration and outreach to marginalized")
                elif category == "truth_accountability":
                    recommendations.append("Enhance financial transparency - consider blockchain tracking")
                elif category == "anti_sectarianism":
                    recommendations.append("Reduce divisive rhetoric, promote reconciliation")
                elif category == "theocracy_risk":
                    recommendations.append("Separate religious authority from state power - support pluralism")
        
        # Modifier-based recommendations
        for mod in modifiers:
            if mod.modifier_type == "negative":
                if "prosperity_gospel" in mod.modifier_name:
                    recommendations.append("Cease prosperity gospel teachings - return to Gospel compassion (Matt 25:40)")
                elif "weaponization" in mod.modifier_name:
                    recommendations.append("Stop doctrinal weaponization - return to core compassion principles")
                elif "fraud" in mod.modifier_name:
                    recommendations.append(f"Address {mod.modifier_name} - restore ritual integrity")
        
        # Score-based priority
        if final_score < 50:
            recommendations.insert(0, "CRITICAL: Major reform required to restore doctrine-practice alignment")
        elif final_score < 70:
            recommendations.insert(0, "Significant improvements needed in ethical practice")
        
        return recommendations[:5]  # Top 5 recommendations
    
    def _generate_risk_flags(self, profile: ReligiousEntityProfile, 
                            audit_data: EthicalAuditData, 
                            modifiers: List[ReligiousModifier]) -> List[str]:
        """Generate risk warning flags"""
        flags = []
        
        if audit_data.genocide_involvement or audit_data.war_crimes:
            flags.append("🔴 ATROCITY MODE: Genocide/war crimes involvement - max score capped at 49")
        
        if audit_data.doctrinal_weaponization:
            flags.append("⚠️ DOCTRINAL WEAPONIZATION: Scripture used to justify harm")
        
        if audit_data.prosperity_gospel:
            flags.append("💰 PROSPERITY GOSPEL: Potential financial exploitation")
        
        if audit_data.sectarian_rhetoric:
            flags.append("🔥 SECTARIAN RHETORIC: Fueling division/conflict")
        
        if profile.state_affiliated and audit_data.theocracy_risk < 5.0:
            flags.append("⚖️ THEOCRACY RISK: Religious-state fusion threatens pluralism")
        
        if audit_data.gender_justice < 3.0:
            flags.append("🚺 GENDER INJUSTICE: Severe gender equity violations")
        
        if audit_data.shabbat_worker_exploit or audit_data.kosher_fraud or audit_data.zakat_misappropriation:
            flags.append("⚠️ SACRED PRACTICE ABUSE: Ritual fraud/exploitation detected")
        
        return flags
    
    def _generate_reform_pathways(self, profile: ReligiousEntityProfile, 
                                  category_scores: Dict, 
                                  final_score: float) -> List[str]:
        """Generate reform pathways to improve score"""
        pathways = []
        
        if final_score < 70:
            pathways.append("Establish independent ethics oversight committee")
            pathways.append("Implement financial transparency with third-party audits")
            pathways.append("Develop interfaith partnership programs")
        
        if category_scores.get("gender_justice", 5.0) < 6.0:
            pathways.append("Create gender equity task force - women in leadership pipeline")
        
        if category_scores.get("economic_justice", 5.0) < 6.0:
            tradition = profile.tradition.value
            if tradition == "judaism":
                pathways.append("Expand Tzedakah programs - 10-20% revenue to poor relief")
            elif tradition == "christianity":
                pathways.append("Increase charitable giving - model Gospel compassion (Matt 25)")
            elif tradition == "islam":
                pathways.append("Ensure Zakat compliance - transparent distribution to 8 categories")
        
        if category_scores.get("environmental_stewardship", 5.0) < 6.0:
            pathways.append("Launch environmental sustainability initiative - solar, recycling, conservation")
        
        return pathways[:3]  # Top 3 reform pathways
    
    def _determine_confidence(self, audit_data: EthicalAuditData) -> str:
        """Determine confidence level based on evidence"""
        tier = audit_data.evidence_tier
        source_count = len(audit_data.evidence_sources)
        
        if tier == "Tier 1" and source_count >= 3:
            return "very-high"
        elif tier in ["Tier 1", "Tier 2"] and source_count >= 2:
            return "high"
        elif tier in ["Tier 2", "Tier 3"] and source_count >= 1:
            return "medium"
        elif tier == "Tier 4":
            return "low"
        else:
            return "very-low"
    
    def _format_result(self, result: ReligiousScoreResult, 
                      profile: ReligiousEntityProfile, 
                      band_info: Dict) -> Dict[str, Any]:
        """Format result for output"""
        tradition_key = f"{profile.tradition.value}_equivalent"
        tradition_label = band_info.get(tradition_key, band_info["label"])
        
        return {
            "entity_name": result.entity_name,
            "tradition": result.tradition.value,
            "denomination": profile.denomination,
            "entity_type": profile.entity_type.value,
            "final_score": round(result.final_score, 2),
            "score_band": result.score_band.value,
            "score_band_label": result.score_band_label,
            "tradition_specific_label": tradition_label,
            "band_description": band_info["description"],
            "weighted_total": round(result.weighted_total, 2),
            "modifier_total": round(result.modifier_total, 2),
            "intersectional_adjustments": round(result.intersectional_adjustments, 2),
            "geopolitical_adjustments": round(result.geopolitical_adjustments, 2),
            "category_breakdown": {k: round(v, 1) for k, v in result.category_scores.items()},
            "modifiers_applied": [
                {
                    "name": m.modifier_name,
                    "type": m.modifier_type,
                    "value": m.value,
                    "severity": m.severity,
                    "description": m.description,
                    "scriptural_basis": m.scriptural_basis
                }
                for m in result.modifiers_applied
            ],
            "recommendations": result.recommendations,
            "risk_flags": result.risk_flags,
            "reform_pathways": result.reform_pathways,
            "confidence_level": result.confidence_level,
            "audit_timestamp": result.audit_timestamp.isoformat()
        }
    
    def get_output_schema(self) -> Dict[str, Any]:
        """Return output schema"""
        return {
            "entity_name": "string",
            "tradition": "string (judaism/christianity/islam/interfaith)",
            "final_score": "float (0-100)",
            "score_band": "string (score band enum)",
            "score_band_label": "string",
            "tradition_specific_label": "string",
            "category_breakdown": "dict<string, float>",
            "modifiers_applied": "list<dict>",
            "recommendations": "list<string>",
            "risk_flags": "list<string>",
            "reform_pathways": "list<string>",
            "confidence_level": "string"
        }


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def score_religious_entity(entity_profile: Dict, audit_data: Dict, 
                          config: Optional[Dict] = None) -> Dict:
    """Convenience function to score a religious entity"""
    scorer = ReligiousEntityScorerModule()
    return scorer.execute(
        {"entity_profile": entity_profile, "audit_data": audit_data},
        config
    )
