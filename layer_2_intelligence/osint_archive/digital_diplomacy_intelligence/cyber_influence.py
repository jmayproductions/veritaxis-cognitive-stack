"""
Cyber Influence Operations Analysis for Digital Diplomacy Intelligence

Analyzes digital propaganda, disinformation campaigns, bot networks, astroturfing,
information warfare patterns, and cyber diplomacy tactics.

Based on: The Oxford Handbook of Digital Diplomacy (Bjola & Manor, 2025)
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Dict, List, Set, Optional, Tuple
from decimal import Decimal


class DisinformationType(Enum):
    """Types of disinformation"""
    FABRICATED_CONTENT = "fabricated_content"
    MANIPULATED_CONTENT = "manipulated_content"
    IMPOSTER_CONTENT = "imposter_content"
    FALSE_CONTEXT = "false_context"
    MISLEADING_CONTENT = "misleading_content"
    SATIRE_PARODY = "satire_parody"
    DEEPFAKE = "deepfake"


class PropagandaTechnique(Enum):
    """Propaganda techniques"""
    BANDWAGON = "bandwagon"
    FEAR_MONGERING = "fear_mongering"
    NAME_CALLING = "name_calling"
    GLITTERING_GENERALITIES = "glittering_generalities"
    TRANSFER = "transfer"
    TESTIMONIAL = "testimonial"
    PLAIN_FOLKS = "plain_folks"
    CARD_STACKING = "card_stacking"
    WHATABOUTISM = "whataboutism"
    STRAWMAN = "strawman"


class BotType(Enum):
    """Types of automated accounts"""
    SIMPLE_BOT = "simple_bot"  # Basic automation
    SOPHISTICATED_BOT = "sophisticated_bot"  # AI-powered
    CYBORG = "cyborg"  # Human-bot hybrid
    TROLL = "troll"  # Human provocateur
    SOCKPUPPET = "sockpuppet"  # Fake persona
    AMPLIFIER = "amplifier"  # Content booster


class InformationWarfareTactic(Enum):
    """Information warfare tactics"""
    FLOODING = "flooding"  # Overwhelming with content
    SMOKESCREEN = "smokescreen"  # Diversion/distraction
    POLARIZATION = "polarization"  # Divide and conquer
    DISCREDITING = "discrediting"  # Undermine credibility
    TROLLING = "trolling"  # Harassment/provocation
    ASTROTURFING = "astroturfing"  # Fake grassroots
    SEO_MANIPULATION = "seo_manipulation"  # Search manipulation
    CENSORSHIP = "censorship"  # Content suppression
    DOXING = "doxing"  # Personal info exposure


class CoordinationPattern(Enum):
    """Coordinated inauthentic behavior patterns"""
    SYNCHRONIZED_POSTING = "synchronized_posting"
    IDENTICAL_CONTENT = "identical_content"
    RAPID_AMPLIFICATION = "rapid_amplification"
    COORDINATED_HASHTAGS = "coordinated_hashtags"
    NETWORK_CLUSTERING = "network_clustering"
    TEMPORAL_PATTERNS = "temporal_patterns"
    GEOGRAPHIC_ANOMALIES = "geographic_anomalies"


class AttributionConfidence(Enum):
    """Confidence in attribution"""
    CONFIRMED = "confirmed"
    HIGH_CONFIDENCE = "high_confidence"
    MEDIUM_CONFIDENCE = "medium_confidence"
    LOW_CONFIDENCE = "low_confidence"
    SUSPECTED = "suspected"
    UNKNOWN = "unknown"


@dataclass
class DisinformationCampaign:
    """Disinformation campaign"""
    campaign_id: str
    name: str
    disinformation_type: DisinformationType
    start_date: datetime
    end_date: Optional[datetime]
    target_country: str
    target_audience: List[str]
    false_narrative: str
    propaganda_techniques: List[PropagandaTechnique]
    platforms: List[str]
    estimated_reach: int = 0
    total_posts: int = 0
    unique_accounts: int = 0
    bot_percentage: Decimal = Decimal('0')
    suspected_origin: Optional[str] = None
    attribution_confidence: AttributionConfidence = AttributionConfidence.UNKNOWN
    objectives: List[str] = field(default_factory=list)
    key_narratives: List[str] = field(default_factory=list)
    detected: bool = False
    countered: bool = False
    
    def calculate_impact_score(self) -> Decimal:
        """Calculate campaign impact"""
        reach_score = min(Decimal(self.estimated_reach) / Decimal('10000000'), Decimal('40'))
        volume_score = min(Decimal(self.total_posts) / Decimal('100000'), Decimal('30'))
        bot_penalty = self.bot_percentage * Decimal('0.3')
        
        return max(reach_score + volume_score - bot_penalty, Decimal('0'))


@dataclass
class BotNetwork:
    """Bot network analysis"""
    network_id: str
    bot_type: BotType
    size: int  # Number of accounts
    creation_date_range: Tuple[datetime, datetime]
    platforms: List[str]
    activity_pattern: str
    coordination_pattern: CoordinationPattern
    target_topics: List[str]
    target_hashtags: List[str]
    total_posts: int = 0
    avg_posts_per_account: Decimal = Decimal('0')
    follower_pattern: str = ""
    linguistic_patterns: List[str] = field(default_factory=list)
    account_characteristics: Dict[str, any] = field(default_factory=dict)
    detection_confidence: Decimal = Decimal('0')
    suspected_operator: Optional[str] = None
    
    def calculate_sophistication_score(self) -> Decimal:
        """Calculate bot network sophistication"""
        base_score = {
            BotType.SIMPLE_BOT: Decimal('20'),
            BotType.SOPHISTICATED_BOT: Decimal('80'),
            BotType.CYBORG: Decimal('60'),
            BotType.TROLL: Decimal('40'),
            BotType.SOCKPUPPET: Decimal('50'),
            BotType.AMPLIFIER: Decimal('30'),
        }.get(self.bot_type, Decimal('50'))
        
        # Adjust for coordination
        if self.coordination_pattern in [CoordinationPattern.SYNCHRONIZED_POSTING, 
                                        CoordinationPattern.NETWORK_CLUSTERING]:
            base_score += Decimal('20')
        
        return min(base_score, Decimal('100'))


@dataclass
class AstroturfingCampaign:
    """Astroturfing (fake grassroots) campaign"""
    campaign_id: str
    name: str
    fake_movement_name: str
    start_date: datetime
    platforms: List[str]
    fabricated_accounts: int
    real_account_converts: int
    campaign_hashtags: List[str]
    fake_narratives: List[str]
    coordination_tactics: List[InformationWarfareTactic]
    target_policy: Optional[str] = None
    target_politician: Optional[str] = None
    funding_source: Optional[str] = None
    total_posts: int = 0
    estimated_reach: int = 0
    media_pickups: int = 0  # Times covered by real media
    effectiveness_score: Decimal = Decimal('0')
    exposed: bool = False
    
    def calculate_deception_score(self) -> Decimal:
        """Calculate deception effectiveness"""
        if self.fabricated_accounts + self.real_account_converts == 0:
            return Decimal('0')
        
        account_ratio = Decimal(self.fabricated_accounts) / Decimal(self.fabricated_accounts + self.real_account_converts)
        media_score = min(Decimal(self.media_pickups) * Decimal('10'), Decimal('50'))
        reach_score = min(Decimal(self.estimated_reach) / Decimal('1000000'), Decimal('50'))
        
        deception = (account_ratio * Decimal('30')) + media_score + reach_score
        
        # Penalty if exposed
        if self.exposed:
            deception *= Decimal('0.3')
        
        return deception


@dataclass
class InformationOperation:
    """Coordinated information operation"""
    operation_id: str
    name: str
    operator: str
    target_country: str
    objectives: List[str]
    start_date: datetime
    end_date: Optional[datetime]
    tactics: List[InformationWarfareTactic]
    platforms: List[str]
    disinformation_campaigns: List[str] = field(default_factory=list)
    bot_networks: List[str] = field(default_factory=list)
    astroturfing_campaigns: List[str] = field(default_factory=list)
    total_accounts: int = 0
    total_content: int = 0
    estimated_budget: Optional[Decimal] = None
    attribution_confidence: AttributionConfidence = AttributionConfidence.UNKNOWN
    detected_by: Optional[str] = None
    detection_date: Optional[datetime] = None
    countermeasures: List[str] = field(default_factory=list)
    
    def calculate_threat_level(self) -> str:
        """Calculate threat level"""
        scale = Decimal(self.total_accounts) + (Decimal(self.total_content) / Decimal('10'))
        
        if scale > Decimal('100000'):
            return "CRITICAL"
        elif scale > Decimal('50000'):
            return "HIGH"
        elif scale > Decimal('10000'):
            return "MEDIUM"
        else:
            return "LOW"


@dataclass
class PropagandaContent:
    """Propaganda content analysis"""
    content_id: str
    platform: str
    content_text: str
    techniques: List[PropagandaTechnique]
    target_emotion: str
    target_audience: str
    false_claims: List[str]
    manipulated_elements: List[str]
    source_credibility: Decimal  # 0-100
    viral_potential: Decimal  # 0-100
    detected_date: datetime
    engagement_metrics: Dict[str, int] = field(default_factory=dict)
    fact_check_status: Optional[str] = None
    
    def calculate_danger_score(self) -> Decimal:
        """Calculate propaganda danger level"""
        technique_weight = {
            PropagandaTechnique.FEAR_MONGERING: Decimal('20'),
            PropagandaTechnique.NAME_CALLING: Decimal('10'),
            PropagandaTechnique.BANDWAGON: Decimal('15'),
            PropagandaTechnique.WHATABOUTISM: Decimal('12'),
            PropagandaTechnique.STRAWMAN: Decimal('12'),
        }
        
        technique_score = sum(technique_weight.get(t, Decimal('8')) for t in self.techniques)
        credibility_penalty = (Decimal('100') - self.source_credibility) * Decimal('0.3')
        viral_factor = self.viral_potential * Decimal('0.4')
        
        return min(technique_score + credibility_penalty + viral_factor, Decimal('100'))


class CyberInfluenceAnalyzer:
    """
    Analyzes cyber influence operations and disinformation campaigns.
    
    Detects bot networks, disinformation, astroturfing, propaganda,
    and coordinated information warfare operations.
    """
    
    def __init__(self):
        self.disinformation_campaigns: Dict[str, DisinformationCampaign] = {}
        self.bot_networks: Dict[str, BotNetwork] = {}
        self.astroturfing: Dict[str, AstroturfingCampaign] = {}
        self.information_ops: Dict[str, InformationOperation] = {}
        self.propaganda_content: Dict[str, PropagandaContent] = {}
    
    def detect_disinformation_campaign(self, campaign: DisinformationCampaign) -> None:
        """Detect and track disinformation campaign"""
        self.disinformation_campaigns[campaign.campaign_id] = campaign
    
    def identify_bot_network(self, network: BotNetwork) -> None:
        """Identify bot network"""
        self.bot_networks[network.network_id] = network
    
    def expose_astroturfing(self, campaign: AstroturfingCampaign) -> None:
        """Expose astroturfing campaign"""
        self.astroturfing[campaign.campaign_id] = campaign
    
    def track_information_operation(self, operation: InformationOperation) -> None:
        """Track information operation"""
        self.information_ops[operation.operation_id] = operation
    
    def analyze_propaganda(self, content: PropagandaContent) -> None:
        """Analyze propaganda content"""
        self.propaganda_content[content.content_id] = content
    
    def assess_disinformation_threat(self, campaign_id: str) -> Dict[str, any]:
        """Assess disinformation campaign threat"""
        campaign = self.disinformation_campaigns.get(campaign_id)
        if not campaign:
            return {}
        
        impact = campaign.calculate_impact_score()
        
        return {
            'campaign_id': campaign_id,
            'name': campaign.name,
            'type': campaign.disinformation_type.value,
            'target_country': campaign.target_country,
            'impact_score': float(impact),
            'estimated_reach': campaign.estimated_reach,
            'bot_percentage': float(campaign.bot_percentage),
            'suspected_origin': campaign.suspected_origin,
            'attribution_confidence': campaign.attribution_confidence.value,
            'detected': campaign.detected,
            'countered': campaign.countered,
            'threat_level': 'HIGH' if impact > Decimal('60') else 'MEDIUM' if impact > Decimal('30') else 'LOW',
        }
    
    def analyze_bot_network_sophistication(self, network_id: str) -> Dict[str, any]:
        """Analyze bot network sophistication"""
        network = self.bot_networks.get(network_id)
        if not network:
            return {}
        
        sophistication = network.calculate_sophistication_score()
        
        return {
            'network_id': network_id,
            'bot_type': network.bot_type.value,
            'size': network.size,
            'sophistication_score': float(sophistication),
            'coordination_pattern': network.coordination_pattern.value,
            'total_posts': network.total_posts,
            'avg_posts_per_account': float(network.avg_posts_per_account),
            'detection_confidence': float(network.detection_confidence),
            'suspected_operator': network.suspected_operator,
            'threat_assessment': 'HIGH' if sophistication > Decimal('70') else 'MEDIUM' if sophistication > Decimal('40') else 'LOW',
        }
    
    def detect_coordinated_inauthentic_behavior(self, 
                                               min_accounts: int = 10,
                                               time_window_seconds: int = 60) -> List[Dict[str, any]]:
        """Detect coordinated inauthentic behavior patterns"""
        coordinated_activity = []
        
        # Analyze bot networks for coordination
        for network in self.bot_networks.values():
            if network.size >= min_accounts:
                coordinated_activity.append({
                    'type': 'bot_network',
                    'network_id': network.network_id,
                    'accounts': network.size,
                    'coordination_pattern': network.coordination_pattern.value,
                    'platforms': network.platforms,
                    'suspected_operator': network.suspected_operator,
                    'severity': 'high' if network.size > 1000 else 'medium',
                })
        
        # Analyze astroturfing campaigns
        for campaign in self.astroturfing.values():
            if campaign.fabricated_accounts >= min_accounts:
                coordinated_activity.append({
                    'type': 'astroturfing',
                    'campaign_id': campaign.campaign_id,
                    'accounts': campaign.fabricated_accounts,
                    'coordination_pattern': 'fake_grassroots',
                    'platforms': campaign.platforms,
                    'exposed': campaign.exposed,
                    'severity': 'high',
                })
        
        return coordinated_activity
    
    def identify_propaganda_techniques(self, content_id: str) -> Dict[str, any]:
        """Identify propaganda techniques in content"""
        content = self.propaganda_content.get(content_id)
        if not content:
            return {}
        
        danger_score = content.calculate_danger_score()
        
        return {
            'content_id': content_id,
            'platform': content.platform,
            'techniques': [t.value for t in content.techniques],
            'target_emotion': content.target_emotion,
            'false_claims': content.false_claims,
            'source_credibility': float(content.source_credibility),
            'viral_potential': float(content.viral_potential),
            'danger_score': float(danger_score),
            'fact_check_status': content.fact_check_status,
            'risk_level': 'CRITICAL' if danger_score > Decimal('75') else 'HIGH' if danger_score > Decimal('50') else 'MEDIUM',
        }
    
    def trace_information_operation(self, operation_id: str) -> Dict[str, any]:
        """Trace coordinated information operation"""
        operation = self.information_ops.get(operation_id)
        if not operation:
            return {}
        
        threat_level = operation.calculate_threat_level()
        
        # Gather component metrics
        disinfo_count = len(operation.disinformation_campaigns)
        bot_count = len(operation.bot_networks)
        astroturf_count = len(operation.astroturfing_campaigns)
        
        return {
            'operation_id': operation_id,
            'name': operation.name,
            'operator': operation.operator,
            'target_country': operation.target_country,
            'objectives': operation.objectives,
            'threat_level': threat_level,
            'tactics': [t.value for t in operation.tactics],
            'platforms': operation.platforms,
            'components': {
                'disinformation_campaigns': disinfo_count,
                'bot_networks': bot_count,
                'astroturfing_campaigns': astroturf_count,
            },
            'total_accounts': operation.total_accounts,
            'total_content': operation.total_content,
            'attribution_confidence': operation.attribution_confidence.value,
            'detected': operation.detected_by is not None,
            'countermeasures': operation.countermeasures,
        }
    
    def recommend_countermeasures(self, threat_type: str, threat_id: str) -> List[str]:
        """Recommend countermeasures for identified threat"""
        countermeasures = []
        
        if threat_type == 'disinformation':
            campaign = self.disinformation_campaigns.get(threat_id)
            if campaign:
                countermeasures.extend([
                    "Fact-checking and debunking false claims",
                    "Platform reporting and content flagging",
                    "Counter-narrative campaigns",
                    "Media literacy education",
                    "Transparency in attribution",
                ])
                
                if campaign.disinformation_type == DisinformationType.DEEPFAKE:
                    countermeasures.append("Deploy deepfake detection tools")
        
        elif threat_type == 'bot_network':
            network = self.bot_networks.get(threat_id)
            if network:
                countermeasures.extend([
                    "Platform bot detection and removal",
                    "Rate limiting and CAPTCHA implementation",
                    "Account verification requirements",
                    "Behavioral analysis and flagging",
                    "Network disruption operations",
                ])
                
                if network.bot_type == BotType.SOPHISTICATED_BOT:
                    countermeasures.append("Advanced ML-based detection")
        
        elif threat_type == 'astroturfing':
            campaign = self.astroturfing.get(threat_id)
            if campaign:
                countermeasures.extend([
                    "Public exposure and transparency reports",
                    "Account authenticity verification",
                    "Funding source disclosure requirements",
                    "Media awareness campaigns",
                    "Platform policy enforcement",
                ])
        
        elif threat_type == 'information_operation':
            operation = self.information_ops.get(threat_id)
            if operation:
                countermeasures.extend([
                    "Comprehensive attribution analysis",
                    "Multi-platform coordinated response",
                    "Government advisory and warnings",
                    "International cooperation",
                    "Legal and diplomatic actions",
                    "Platform-wide takedowns",
                ])
        
        return countermeasures
    
    def generate_threat_intelligence_report(self, country: str) -> Dict[str, any]:
        """Generate comprehensive threat intelligence report"""
        # Gather threats targeting this country
        disinformation_threats = [c for c in self.disinformation_campaigns.values() 
                                 if c.target_country == country]
        information_ops = [o for o in self.information_ops.values() 
                          if o.target_country == country]
        
        total_reach = sum(c.estimated_reach for c in disinformation_threats)
        total_bot_accounts = sum(n.size for n in self.bot_networks.values())
        
        return {
            'country': country,
            'report_date': datetime.now().isoformat(),
            'active_disinformation_campaigns': len(disinformation_threats),
            'active_information_operations': len(information_ops),
            'total_bot_networks': len(self.bot_networks),
            'total_bot_accounts': total_bot_accounts,
            'total_astroturfing_campaigns': len(self.astroturfing),
            'estimated_total_reach': total_reach,
            'top_threats': self._identify_top_threats(country),
            'recommended_actions': self._recommend_strategic_response(country),
        }
    
    def _identify_top_threats(self, country: str) -> List[Dict[str, any]]:
        """Identify top threats targeting country"""
        threats = []
        
        for campaign in self.disinformation_campaigns.values():
            if campaign.target_country == country:
                threats.append({
                    'type': 'disinformation',
                    'id': campaign.campaign_id,
                    'name': campaign.name,
                    'impact': float(campaign.calculate_impact_score()),
                })
        
        for operation in self.information_ops.values():
            if operation.target_country == country:
                threat_score = Decimal(operation.total_accounts) / Decimal('100')
                threats.append({
                    'type': 'information_operation',
                    'id': operation.operation_id,
                    'name': operation.name,
                    'impact': float(threat_score),
                })
        
        return sorted(threats, key=lambda x: x['impact'], reverse=True)[:5]
    
    def _recommend_strategic_response(self, country: str) -> List[str]:
        """Recommend strategic response"""
        return [
            "Establish national disinformation monitoring center",
            "Develop rapid response fact-checking infrastructure",
            "Enhance media literacy programs",
            "Strengthen platform cooperation agreements",
            "Build international counter-disinformation alliances",
            "Invest in AI-powered detection systems",
            "Create transparent attribution mechanisms",
            "Develop legal frameworks for information operations",
        ]


# Export classes
__all__ = [
    'DisinformationType',
    'PropagandaTechnique',
    'BotType',
    'InformationWarfareTactic',
    'CoordinationPattern',
    'AttributionConfidence',
    'DisinformationCampaign',
    'BotNetwork',
    'AstroturfingCampaign',
    'InformationOperation',
    'PropagandaContent',
    'CyberInfluenceAnalyzer',
]
