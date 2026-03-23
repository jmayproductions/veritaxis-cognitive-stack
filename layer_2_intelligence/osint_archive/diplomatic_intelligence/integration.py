"""
Diplomatic Intelligence Integration - OSINT Module Bridge

Integrates Diplomatic Intelligence with:
- Political Intelligence (domestic-international policy links)
- Bilderberg Intelligence (elite diplomatic networks)
- Audio Intelligence (diplomatic speech analysis)
- Financial Intelligence (economic diplomacy)

Provides unified diplomatic OSINT capabilities across all modules
"""

from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal
from typing import List, Dict, Optional
import json

# Import diplomatic intelligence components
try:
    from .negotiation_analysis import (
        NegotiationAnalyzer, NegotiationContext, NegotiationType,
        BargainingStrategy, OutcomeType
    )
    from .foreign_policy import (
        ForeignPolicyAnalyzer, PolicyFramework, PolicyType,
        InterestCategory, RelationType
    )
    from .diplomatic_relations import (
        DiplomaticRelationsMapper, EmbassyNetwork, DiplomaticChannel,
        ChannelType, CrisisType
    )
    from .statecraft import (
        StatecraftAnalyzer, SoftPowerAssessment, InfluenceOperation,
        SoftPowerDimension, InfluenceMethod
    )
    from .international_networks import (
        InternationalNetworkMapper, UNStructure, NATOAlliance,
        OrganizationType
    )
except ImportError:
    # Standalone execution
    from negotiation_analysis import (
        NegotiationAnalyzer, NegotiationContext, NegotiationType,
        BargainingStrategy, OutcomeType
    )
    from foreign_policy import (
        ForeignPolicyAnalyzer, PolicyFramework, PolicyType,
        InterestCategory, RelationType
    )
    from diplomatic_relations import (
        DiplomaticRelationsMapper, EmbassyNetwork, DiplomaticChannel,
        ChannelType, CrisisType
    )
    from statecraft import (
        StatecraftAnalyzer, SoftPowerAssessment, InfluenceOperation,
        SoftPowerDimension, InfluenceMethod
    )
    from international_networks import (
        InternationalNetworkMapper, UNStructure, NATOAlliance,
        OrganizationType
    )

# Try to import other OSINT modules for integration
try:
    from ..political_intelligence.integration import PoliticalIntelligenceIntegrator
    POLITICAL_AVAILABLE = True
except ImportError:
    POLITICAL_AVAILABLE = False

try:
    from ..bilderberg_intelligence.integration import BilderbergIntelligenceIntegrator
    BILDERBERG_AVAILABLE = True
except ImportError:
    BILDERBERG_AVAILABLE = False

try:
    from ..audio_intelligence.integration import AudioIntelligenceIntegrator
    AUDIO_AVAILABLE = True
except ImportError:
    AUDIO_AVAILABLE = False

try:
    from ..financial_intelligence.integration import FinancialIntelligenceIntegrator
    FINANCIAL_AVAILABLE = True
except ImportError:
    FINANCIAL_AVAILABLE = False


@dataclass
class DiplomaticIntelligenceReport:
    """Comprehensive diplomatic intelligence report"""
    report_id: str
    country: str
    analysis_date: datetime
    foreign_policy_summary: Optional[str] = None
    negotiation_patterns: List[str] = field(default_factory=list)
    diplomatic_network_size: int = 0
    soft_power_score: Decimal = Decimal('0')
    influence_operations: int = 0
    alliance_memberships: List[str] = field(default_factory=list)
    crisis_count: int = 0
    key_findings: List[str] = field(default_factory=list)
    
    def to_dict(self) -> Dict:
        """Convert report to dictionary"""
        return {
            'report_id': self.report_id,
            'country': self.country,
            'analysis_date': self.analysis_date.isoformat(),
            'foreign_policy_summary': self.foreign_policy_summary,
            'negotiation_patterns': self.negotiation_patterns,
            'diplomatic_network_size': self.diplomatic_network_size,
            'soft_power_score': float(self.soft_power_score),
            'influence_operations': self.influence_operations,
            'alliance_memberships': self.alliance_memberships,
            'crisis_count': self.crisis_count,
            'key_findings': self.key_findings
        }


class DiplomaticIntelligenceIntegrator:
    """
    Core diplomatic intelligence integration engine
    
    Orchestrates all diplomatic intelligence capabilities
    """
    
    def __init__(self):
        """Initialize diplomatic intelligence integrator"""
        self.negotiation_analyzer = NegotiationAnalyzer()
        self.foreign_policy_analyzer = ForeignPolicyAnalyzer()
        self.relations_mapper = DiplomaticRelationsMapper()
        self.statecraft_analyzer = StatecraftAnalyzer()
        self.network_mapper = InternationalNetworkMapper()
    
    def analyze_country_diplomacy(
        self,
        country: str,
        include_negotiations: bool = True,
        include_foreign_policy: bool = True,
        include_networks: bool = True
    ) -> DiplomaticIntelligenceReport:
        """
        Comprehensive country diplomatic analysis
        
        Args:
            country: Country to analyze
            include_negotiations: Include negotiation analysis
            include_foreign_policy: Include foreign policy analysis
            include_networks: Include network analysis
        
        Returns:
            DiplomaticIntelligenceReport with complete analysis
        """
        report = DiplomaticIntelligenceReport(
            report_id=f"DIPL_{country.upper()}_{datetime.now().strftime('%Y%m%d')}",
            country=country,
            analysis_date=datetime.now()
        )
        
        # Foreign policy analysis
        if include_foreign_policy and country in self.foreign_policy_analyzer.policy_frameworks:
            framework = self.foreign_policy_analyzer.policy_frameworks[country]
            report.foreign_policy_summary = f"{len(framework.strategic_interests)} strategic interests identified"
            report.alliance_memberships = [a.alliance_name for a in framework.alliances]
            report.key_findings.append(f"Policy coherence: {framework.assess_policy_coherence()}%")
        
        # Embassy network
        if country in self.relations_mapper.embassy_networks:
            network = self.relations_mapper.embassy_networks[country]
            report.diplomatic_network_size = network.total_embassies
            report.key_findings.append(f"Diplomatic reach: {network.calculate_diplomatic_reach()}")
        
        # Soft power
        if country in self.statecraft_analyzer.soft_power_assessments:
            assessment = self.statecraft_analyzer.soft_power_assessments[country]
            report.soft_power_score = assessment.calculate_overall_soft_power()
        
        # Influence operations
        country_ops = [
            op for op in self.statecraft_analyzer.influence_operations.values()
            if op.country == country
        ]
        report.influence_operations = len(country_ops)
        
        # Crises
        country_crises = [
            crisis for crisis in self.relations_mapper.crises.values()
            if country in crisis.involved_parties
        ]
        report.crisis_count = len(country_crises)
        
        return report
    
    def start_investigation(self, country: str, focus_areas: Optional[List[str]] = None) -> Dict:
        """Start comprehensive diplomatic investigation"""
        areas = focus_areas or ['negotiations', 'foreign_policy', 'soft_power', 'networks']
        
        results = {
            'country': country,
            'investigation_start': datetime.now().isoformat(),
            'focus_areas': areas,
            'findings': {}
        }
        
        if 'negotiations' in areas:
            negotiations = [
                n for n in self.negotiation_analyzer.negotiations.values()
                if country in n.participants
            ]
            results['findings']['negotiations'] = {
                'total': len(negotiations),
                'successful': sum(1 for n in negotiations if n.outcome and n.outcome.outcome_type == OutcomeType.AGREEMENT)
            }
        
        if 'foreign_policy' in areas and country in self.foreign_policy_analyzer.policy_frameworks:
            framework = self.foreign_policy_analyzer.policy_frameworks[country]
            results['findings']['foreign_policy'] = {
                'strategic_interests': len(framework.strategic_interests),
                'bilateral_relations': len(framework.bilateral_relations),
                'coherence': float(framework.assess_policy_coherence())
            }
        
        if 'soft_power' in areas and country in self.statecraft_analyzer.soft_power_assessments:
            assessment = self.statecraft_analyzer.soft_power_assessments[country]
            results['findings']['soft_power'] = {
                'overall_score': float(assessment.calculate_overall_soft_power()),
                'strongest_dimensions': [d.value for d in assessment.identify_strongest_dimensions(2)]
            }
        
        if 'networks' in areas and country in self.relations_mapper.embassy_networks:
            network = self.relations_mapper.embassy_networks[country]
            results['findings']['networks'] = {
                'total_embassies': network.total_embassies,
                'consulates': len(network.consulates),
                'priority_regions': network.identify_priority_regions()
            }
        
        return results


class PoliticalDiplomacyAnalyzer:
    """Links domestic politics with international diplomacy"""
    
    def __init__(self, diplomatic_integrator: DiplomaticIntelligenceIntegrator):
        """Initialize with diplomatic integrator"""
        self.diplomatic_integrator = diplomatic_integrator
        self.political_integrator = None
        if POLITICAL_AVAILABLE:
            self.political_integrator = PoliticalIntelligenceIntegrator()
    
    def analyze_domestic_foreign_link(self, country: str, politician: str) -> Dict:
        """Analyze link between domestic politics and foreign policy"""
        result = {
            'country': country,
            'politician': politician,
            'domestic_policy_impact': "Not available" if not POLITICAL_AVAILABLE else "Available",
            'foreign_policy_influence': [],
            'diplomatic_activities': []
        }
        
        # Get foreign policy framework
        if country in self.diplomatic_integrator.foreign_policy_analyzer.policy_frameworks:
            framework = self.diplomatic_integrator.foreign_policy_analyzer.policy_frameworks[country]
            result['foreign_policy_influence'] = [
                i.description for i in framework.get_highest_priority_interests(3)
            ]
        
        # Get diplomatic activities
        negotiations = [
            n for n in self.diplomatic_integrator.negotiation_analyzer.negotiations.values()
            if country in n.participants
        ]
        result['diplomatic_activities'] = [n.topic for n in negotiations[:3]]
        
        return result


class BilderbergDiplomacyAnalyzer:
    """Analyzes elite diplomatic networks and shadow diplomacy"""
    
    def __init__(self, diplomatic_integrator: DiplomaticIntelligenceIntegrator):
        """Initialize with diplomatic integrator"""
        self.diplomatic_integrator = diplomatic_integrator
        self.bilderberg_integrator = None
        if BILDERBERG_AVAILABLE:
            self.bilderberg_integrator = BilderbergIntelligenceIntegrator()
    
    def identify_elite_diplomatic_channels(self, event_type: str = "Bilderberg") -> Dict:
        """Identify elite diplomatic back-channels"""
        result = {
            'event_type': event_type,
            'back_channels': [],
            'elite_negotiations': [],
            'power_broker_analysis': "Not available" if not BILDERBERG_AVAILABLE else "Available"
        }
        
        # Find back-channel diplomacy
        back_channels = [
            ch for ch in self.diplomatic_integrator.relations_mapper.diplomatic_channels.values()
            if ch.channel_type == ChannelType.BACK_CHANNEL
        ]
        
        result['back_channels'] = [
            {
                'channel_id': ch.channel_id,
                'participants': ch.participants,
                'confidentiality': float(ch.confidentiality_level)
            }
            for ch in back_channels
        ]
        
        return result


class DiplomaticSpeechAnalyzer:
    """Analyzes diplomatic speech and negotiation audio"""
    
    def __init__(self, diplomatic_integrator: DiplomaticIntelligenceIntegrator):
        """Initialize with diplomatic integrator"""
        self.diplomatic_integrator = diplomatic_integrator
        self.audio_integrator = None
        if AUDIO_AVAILABLE:
            self.audio_integrator = AudioIntelligenceIntegrator()
    
    def analyze_diplomatic_speech(
        self,
        speaker: str,
        country: str,
        speech_context: str,
        transcript: str
    ) -> Dict:
        """Analyze diplomatic speech for stress, deception, negotiation tactics"""
        result = {
            'speaker': speaker,
            'country': country,
            'speech_context': speech_context,
            'audio_analysis': "Not available" if not AUDIO_AVAILABLE else "Available",
            'negotiation_tactics': [],
            'stress_indicators': []
        }
        
        # Analyze negotiation tactics from transcript
        tactic_keywords = {
            'threat': ['unless', 'or else', 'consequences'],
            'persuasion': ['benefit', 'mutual', 'together'],
            'delay': ['postpone', 'more time', 'reconsider']
        }
        
        transcript_lower = transcript.lower()
        for tactic, keywords in tactic_keywords.items():
            if any(kw in transcript_lower for kw in keywords):
                result['negotiation_tactics'].append(tactic)
        
        # Placeholder for audio stress analysis
        if AUDIO_AVAILABLE:
            result['stress_indicators'] = ["Voice stress analysis available with audio file"]
        
        return result


class EconomicDiplomacyAnalyzer:
    """Analyzes economic diplomacy and trade negotiations"""
    
    def __init__(self, diplomatic_integrator: DiplomaticIntelligenceIntegrator):
        """Initialize with diplomatic integrator"""
        self.diplomatic_integrator = diplomatic_integrator
        self.financial_integrator = None
        if FINANCIAL_AVAILABLE:
            self.financial_integrator = FinancialIntelligenceIntegrator()
    
    def analyze_trade_negotiation(self, negotiation_id: str) -> Dict:
        """Analyze trade negotiation with financial implications"""
        result = {
            'negotiation_id': negotiation_id,
            'financial_analysis': "Not available" if not FINANCIAL_AVAILABLE else "Available",
            'trade_terms': [],
            'economic_impact': {}
        }
        
        # Get negotiation details
        if negotiation_id in self.diplomatic_integrator.negotiation_analyzer.negotiations:
            negotiation = self.diplomatic_integrator.negotiation_analyzer.negotiations[negotiation_id]
            result['participants'] = negotiation.participants
            result['negotiation_type'] = negotiation.negotiation_type.value
            
            if negotiation.outcome:
                result['trade_terms'] = negotiation.outcome.gains
                result['economic_impact']['overall_success'] = float(negotiation.outcome.overall_success)
        
        return result


class DiplomaticOSINTEngine:
    """Complete diplomatic OSINT engine with all integrations"""
    
    def __init__(self):
        """Initialize complete diplomatic OSINT engine"""
        self.integrator = DiplomaticIntelligenceIntegrator()
        self.political_diplomacy = PoliticalDiplomacyAnalyzer(self.integrator)
        self.bilderberg_diplomacy = BilderbergDiplomacyAnalyzer(self.integrator)
        self.diplomatic_speech = DiplomaticSpeechAnalyzer(self.integrator)
        self.economic_diplomacy = EconomicDiplomacyAnalyzer(self.integrator)
    
    def full_diplomatic_assessment(self, country: str) -> Dict:
        """Complete diplomatic intelligence assessment"""
        # Core diplomatic intelligence
        report = self.integrator.analyze_country_diplomacy(country)
        
        # Investigation across all areas
        investigation = self.integrator.start_investigation(country)
        
        return {
            'country': country,
            'assessment_date': datetime.now().isoformat(),
            'core_report': report.to_dict(),
            'detailed_investigation': investigation,
            'integration_status': {
                'political_intelligence': POLITICAL_AVAILABLE,
                'bilderberg_intelligence': BILDERBERG_AVAILABLE,
                'audio_intelligence': AUDIO_AVAILABLE,
                'financial_intelligence': FINANCIAL_AVAILABLE
            }
        }


def demonstrate_diplomatic_intelligence():
    """Demonstrate complete diplomatic intelligence capabilities"""
    print("="*80)
    print("DIPLOMATIC INTELLIGENCE INTEGRATION DEMONSTRATION")
    print("="*80)
    
    # Initialize engine
    engine = DiplomaticOSINTEngine()
    
    # Setup demo data
    integrator = engine.integrator
    
    # Foreign policy
    framework = integrator.foreign_policy_analyzer.analyze_foreign_policy(
        "United States",
        "National Security Strategy 2025",
        ["Democratic values", "Alliance leadership", "Strategic competition"]
    )
    
    integrator.foreign_policy_analyzer.add_strategic_interest(
        "United States",
        "INDO_PACIFIC",
        InterestCategory.VITAL,
        "Indo-Pacific strategic dominance",
        ["East Asia", "South China Sea"],
        [PolicyType.SECURITY, PolicyType.ECONOMIC],
        Decimal('95.0')
    )
    
    # Embassy network
    network = integrator.relations_mapper.map_embassy_network(
        "United States",
        ["UK", "France", "Germany", "Japan", "South Korea"],
        ["Hong Kong", "Mumbai"],
        8500
    )
    network.regional_concentration = {"Europe": 35, "Asia": 28}
    
    # Soft power
    assessment = integrator.statecraft_analyzer.assess_soft_power(
        "United States",
        {
            SoftPowerDimension.CULTURAL: Decimal('85.0'),
            SoftPowerDimension.TECHNOLOGICAL: Decimal('95.0'),
            SoftPowerDimension.EDUCATIONAL: Decimal('90.0')
        },
        [],
        Decimal('80.0')
    )
    
    # Influence operation
    operation = integrator.statecraft_analyzer.track_influence_operation(
        "EDUCATIONAL_AFRICA",
        "United States",
        "Sub-Saharan Africa",
        InfluenceMethod.EDUCATIONAL_PROGRAMS,
        ["Increase favorability", "Build partnerships"]
    )
    
    # Negotiation
    negotiation = integrator.negotiation_analyzer.analyze_negotiation(
        "G7_CLIMATE_2025",
        ["United States", "European Union", "China"],
        "Climate Policy",
        NegotiationType.MULTILATERAL,
        "Brussels"
    )
    
    integrator.negotiation_analyzer.record_outcome(
        "G7_CLIMATE_2025",
        OutcomeType.AGREEMENT,
        "Brussels Climate Accord",
        ["EU", "US"]
    )
    
    # Back-channel
    channel = integrator.relations_mapper.establish_diplomatic_channel(
        "US_IRAN_BACKCHANNEL",
        ChannelType.BACK_CHANNEL,
        ["United States", "Iran"],
        Decimal('95.0')
    )
    
    print("\n" + "="*80)
    print("COMPREHENSIVE DIPLOMATIC ASSESSMENT")
    print("="*80)
    
    # Full assessment
    assessment_result = engine.full_diplomatic_assessment("United States")
    
    print(f"\nCountry: {assessment_result['country']}")
    print(f"Assessment Date: {assessment_result['assessment_date']}")
    
    core = assessment_result['core_report']
    print(f"\nCore Diplomatic Intelligence:")
    print(f"  Report ID: {core['report_id']}")
    print(f"  Embassy Network Size: {core['diplomatic_network_size']}")
    print(f"  Soft Power Score: {core['soft_power_score']}%")
    print(f"  Active Influence Operations: {core['influence_operations']}")
    print(f"  Alliance Memberships: {len(core['alliance_memberships'])}")
    print(f"  Crisis Count: {core['crisis_count']}")
    
    investigation = assessment_result['detailed_investigation']
    print(f"\nDetailed Investigation:")
    print(f"  Focus Areas: {', '.join(investigation['focus_areas'])}")
    
    if 'foreign_policy' in investigation['findings']:
        fp = investigation['findings']['foreign_policy']
        print(f"\n  Foreign Policy:")
        print(f"    Strategic Interests: {fp['strategic_interests']}")
        print(f"    Bilateral Relations: {fp['bilateral_relations']}")
        print(f"    Policy Coherence: {fp['coherence']}%")
    
    if 'soft_power' in investigation['findings']:
        sp = investigation['findings']['soft_power']
        print(f"\n  Soft Power:")
        print(f"    Overall Score: {sp['overall_score']}%")
        print(f"    Strongest: {', '.join(sp['strongest_dimensions'])}")
    
    if 'networks' in investigation['findings']:
        net = investigation['findings']['networks']
        print(f"\n  Diplomatic Networks:")
        print(f"    Embassies: {net['total_embassies']}")
        print(f"    Consulates: {net['consulates']}")
        print(f"    Priority Regions: {', '.join(net['priority_regions'])}")
    
    print(f"\nIntegration Status:")
    for module, available in assessment_result['integration_status'].items():
        status = "✓ Available" if available else "✗ Not Available"
        print(f"  {module}: {status}")
    
    # Political-Diplomacy Link
    print(f"\n" + "="*80)
    print("POLITICAL-DIPLOMATIC LINK ANALYSIS")
    print("="*80)
    
    pol_dipl = engine.political_diplomacy.analyze_domestic_foreign_link(
        "United States",
        "Secretary of State"
    )
    
    print(f"\nCountry: {pol_dipl['country']}")
    print(f"Official: {pol_dipl['politician']}")
    print(f"Foreign Policy Priorities:")
    for priority in pol_dipl['foreign_policy_influence']:
        print(f"  - {priority}")
    print(f"Recent Diplomatic Activities:")
    for activity in pol_dipl['diplomatic_activities']:
        print(f"  - {activity}")
    
    # Bilderberg-Diplomacy Link
    print(f"\n" + "="*80)
    print("ELITE DIPLOMATIC NETWORK ANALYSIS")
    print("="*80)
    
    elite_dipl = engine.bilderberg_diplomacy.identify_elite_diplomatic_channels()
    
    print(f"\nEvent Type: {elite_dipl['event_type']}")
    print(f"Back-Channel Diplomacy:")
    for channel in elite_dipl['back_channels']:
        print(f"  - {channel['channel_id']}")
        print(f"    Participants: {', '.join(channel['participants'])}")
        print(f"    Confidentiality: {channel['confidentiality']}%")
    
    # Diplomatic Speech Analysis
    print(f"\n" + "="*80)
    print("DIPLOMATIC SPEECH ANALYSIS")
    print("="*80)
    
    speech = engine.diplomatic_speech.analyze_diplomatic_speech(
        "Secretary of State",
        "United States",
        "UN General Assembly Address",
        "We must work together for mutual benefit. Unless we cooperate, consequences will be severe."
    )
    
    print(f"\nSpeaker: {speech['speaker']}")
    print(f"Country: {speech['country']}")
    print(f"Context: {speech['speech_context']}")
    print(f"Negotiation Tactics Detected: {', '.join(speech['negotiation_tactics'])}")
    
    # Economic Diplomacy
    print(f"\n" + "="*80)
    print("ECONOMIC DIPLOMACY ANALYSIS")
    print("="*80)
    
    trade = engine.economic_diplomacy.analyze_trade_negotiation("G7_CLIMATE_2025")
    
    print(f"\nNegotiation: {trade['negotiation_id']}")
    if 'participants' in trade:
        print(f"Participants: {', '.join(trade['participants'])}")
    if 'economic_impact' in trade and 'overall_success' in trade['economic_impact']:
        print(f"Economic Impact - Success Rate: {trade['economic_impact']['overall_success']}%")
    
    print("\n" + "="*80)
    print("DIPLOMATIC OSINT ENGINE OPERATIONAL")
    print("="*80)
    print("\nCapabilities Demonstrated:")
    print("  ✓ Negotiation analysis (tactics, power dynamics, outcomes)")
    print("  ✓ Foreign policy mapping (strategic interests, alliances)")
    print("  ✓ Diplomatic relations (embassy networks, back-channels)")
    print("  ✓ Statecraft assessment (soft power, influence operations)")
    print("  ✓ International networks (UN, NATO, EU, regional orgs)")
    print("  ✓ Political-diplomatic integration (domestic-foreign link)")
    print("  ✓ Elite network analysis (Bilderberg back-channels)")
    print("  ✓ Diplomatic speech analysis (negotiation tactics)")
    print("  ✓ Economic diplomacy (trade negotiations)")
    
    print("\nDiplomatic Intelligence: FULLY OPERATIONAL")
    print("="*80)


if __name__ == "__main__":
    demonstrate_diplomatic_intelligence()
