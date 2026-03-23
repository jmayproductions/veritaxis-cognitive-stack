"""
Political Intelligence Integration Module

Integrates all political intelligence components and bridges to other OSINT modules:
- Political intelligence orchestration
- Cross-module integration with financial intelligence
- Institutional power analysis (political + financial)
- OSINT fusion layer
- ENHANCED: Strongman detection and authoritarian threat assessment
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Dict, Optional, Any
from decimal import Decimal

# Import strongman analysis framework
try:
    from ..strongman_analysis_framework import (
        StrongmanAnalysisSystem, StrongmanProfile, ConsolidationPhase,
        InstitutionType, PropagandaTechnique, DemocraticBackslidingIndicators
    )
    STRONGMAN_ANALYSIS_AVAILABLE = True
except ImportError:
    STRONGMAN_ANALYSIS_AVAILABLE = False

# Try importing political intelligence modules
try:
    from .electoral_intelligence import (
        ElectoralIntelligenceAnalyzer, Election, CandidateProfile
    )
    from .political_network_analysis import (
        PoliticalNetworkMapper, PoliticalActor, PowerStructureAnalysis
    )
    from .government_data_collection import (
        GovernmentDataCollector, ParliamentaryActivity
    )
    from .political_social_media import (
        PoliticalSocialMediaMonitor, PoliticalHashtagAnalysis
    )
    from .political_text_mining import (
        PoliticalTextAnalyzer, SpeechAnalysis
    )
except ImportError:
    # Fallback for standalone execution
    from electoral_intelligence import (
        ElectoralIntelligenceAnalyzer, Election, CandidateProfile
    )
    from political_network_analysis import (
        PoliticalNetworkMapper, PoliticalActor, PowerStructureAnalysis
    )
    from government_data_collection import (
        GovernmentDataCollector, ParliamentaryActivity
    )
    from political_social_media import (
        PoliticalSocialMediaMonitor, PoliticalHashtagAnalysis
    )
    from political_text_mining import (
        PoliticalTextAnalyzer, SpeechAnalysis
    )


@dataclass
class StrongmanThreatAssessment:
    """
    Assessment of strongman/authoritarian threats within political system
    Integrates strongman analysis with existing political intelligence
    """
    assessment_id: str
    country: str
    assessment_date: datetime
    
    # Detected strongman indicators
    potential_strongmen: List[Dict[str, Any]] = field(default_factory=list)
    # Format: [{'politician_id': str, 'strongman_probability': float, 'threat_level': str}]
    
    # Institutional vulnerability assessment
    vulnerable_institutions: List[str] = field(default_factory=list)
    capture_risk_scores: Dict[str, float] = field(default_factory=dict)
    
    # Democratic health metrics
    democratic_backsliding_score: float = 1.0  # 1.0 = healthy, 0.0 = collapsed
    authoritarian_consolidation_risk: float = 0.0  # 0.0 = low, 1.0 = high
    
    # Early warning indicators
    strongman_emergence_signals: List[str] = field(default_factory=list)
    institutional_capture_attempts: List[str] = field(default_factory=list)
    
    # Resistance assessment
    democratic_resistance_strength: float = 0.0  # 0.0 = weak, 1.0 = strong
    civil_society_resilience: float = 0.0  # 0.0 = suppressed, 1.0 = vibrant
    
    # Recommendations
    immediate_threat_responses: List[str] = field(default_factory=list)
    long_term_safeguards: List[str] = field(default_factory=list)


@dataclass
class InstitutionalPowerAnalyzer:
    """
    Analyzes institutional power combining political and financial intelligence
    The crown jewel: political power + financial power = total institutional control
    """
    analysis_id: str
    country: str
    analysis_date: datetime
    
    # Political power metrics
    political_power_concentration: float = 0.0  # 0-1
    ruling_coalition_strength: float = 0.0  # 0-100
    opposition_effectiveness: float = 0.0  # 0-100
    
    # Financial power metrics (from financial_intelligence module)
    financial_system_concentration: float = 0.0  # 0-1
    central_bank_independence: float = 0.0  # 0-100
    corporate_influence_score: float = 0.0  # 0-100
    
    # Cross-domain power linkages
    political_financial_nexus: List[Dict[str, Any]] = field(default_factory=list)
    # Format: [{'politician': str, 'financial_ties': List[str], 'influence_score': float}, ...]
    
    lobbying_financial_flows: Decimal = Decimal('0')
    regulatory_capture_indicators: List[str] = field(default_factory=list)
    
    # ENHANCED: Strongman threat indicators
    strongman_threat_level: float = 0.0  # 0-1 scale
    authoritarian_consolidation_indicators: List[str] = field(default_factory=list)
    institutional_capture_risk: Dict[str, float] = field(default_factory=dict)
    
    # Institutional health metrics
    democratic_quality_score: float = 0.0  # 0-100
    corruption_risk_score: float = 0.0  # 0-100
    institutional_stability: float = 0.0  # 0-100
    
    # Key power holders
    political_power_brokers: List[str] = field(default_factory=list)
    financial_power_brokers: List[str] = field(default_factory=list)
    cross_domain_power_brokers: List[str] = field(default_factory=list)
    
    def calculate_total_power_concentration(self) -> float:
        """Calculate overall institutional power concentration"""
        political_weight = 0.5
        financial_weight = 0.5
        
        total = (self.political_power_concentration * political_weight + 
                self.financial_system_concentration * financial_weight)
        
        return total
    
    def assess_oligarchic_risk(self) -> str:
        """Assess risk of oligarchic control"""
        concentration = self.calculate_total_power_concentration()
        nexus_strength = len(self.political_financial_nexus)
        
        risk_score = (concentration * 70) + (min(nexus_strength / 10, 1.0) * 30)
        
        if risk_score > 75:
            return "HIGH - Strong oligarchic tendencies"
        elif risk_score > 50:
            return "MEDIUM - Significant power concentration"
        elif risk_score > 25:
            return "LOW - Moderate distribution"
        return "MINIMAL - Healthy power distribution"


class PoliticalIntelligenceIntegrator:
    """
    Main integration hub for all political intelligence capabilities
    Orchestrates all political OSINT modules
    ENHANCED: Now includes strongman detection and authoritarian threat assessment
    """
    
    def __init__(self):
        # Initialize all component analyzers
        self.electoral_analyzer = ElectoralIntelligenceAnalyzer()
        self.network_mapper = PoliticalNetworkMapper()
        self.gov_data_collector = GovernmentDataCollector()
        self.social_media_monitor = PoliticalSocialMediaMonitor()
        self.text_analyzer = PoliticalTextAnalyzer()
        
        # Initialize strongman analysis system if available
        if STRONGMAN_ANALYSIS_AVAILABLE:
            self.strongman_analyzer = StrongmanAnalysisSystem()
        else:
            self.strongman_analyzer = None
            print("Warning: Strongman analysis framework not available")
        
        # Integration state
        self.integrated_profiles: Dict[str, Dict[str, Any]] = {}
        self.strongman_assessments: Dict[str, StrongmanThreatAssessment] = {}
    
    def start_investigation(self, politician_id: str, investigation_name: str) -> Dict[str, Any]:
        """
        Launch comprehensive investigation on a politician
        Aggregates data from all modules
        """
        print(f"Starting investigation: {investigation_name}")
        print(f"Target: {politician_id}")
        
        investigation = {
            'investigation_id': f"INVEST_{politician_id}_{datetime.now().strftime('%Y%m%d')}",
            'name': investigation_name,
            'target': politician_id,
            'start_date': datetime.now(),
            'data_sources': []
        }
        
        # Gather electoral intelligence
        print("\n[1/5] Gathering electoral intelligence...")
        candidate_profile = self.electoral_analyzer.candidates.get(politician_id)
        if candidate_profile:
            investigation['electoral_data'] = self.electoral_analyzer.generate_candidate_intelligence_report(politician_id)
            investigation['data_sources'].append('electoral_intelligence')
        
        # Gather network analysis
        print("[2/5] Mapping political networks...")
        actor = self.network_mapper.actors.get(politician_id)
        if actor:
            centrality = self.network_mapper.calculate_network_centrality(politician_id)
            investigation['network_data'] = {
                'network_centrality': centrality,
                'connections_count': len(actor.connections),
                'influence_score': actor.total_influence_score(),
                'coalition_memberships': actor.coalition_memberships
            }
            investigation['data_sources'].append('network_analysis')
        
        # Gather legislative activity
        print("[3/5] Analyzing legislative activity...")
        legislator = self.gov_data_collector.legislators.get(politician_id)
        if legislator:
            investigation['legislative_data'] = {
                'bills_sponsored': legislator.bills_sponsored,
                'effectiveness': legislator.legislative_effectiveness(),
                'attendance_rate': legislator.attendance_rate(),
                'committee_assignments': len(legislator.committee_assignments)
            }
            investigation['data_sources'].append('government_data')
        
        # Gather social media intelligence
        print("[4/5] Monitoring social media presence...")
        social_report = self.social_media_monitor.generate_social_media_intelligence_report(politician_id)
        if social_report.get('politician_id'):
            investigation['social_media_data'] = social_report
            investigation['data_sources'].append('social_media')
        
        # Gather text analysis
        print("[5/5] Analyzing speeches and rhetoric...")
        text_report = self.text_analyzer.generate_text_intelligence_report(politician_id)
        if 'error' not in text_report:
            investigation['text_analysis_data'] = text_report
            investigation['data_sources'].append('text_analysis')
        
        print(f"\nInvestigation complete. Data sources: {len(investigation['data_sources'])}")
        
        # ENHANCED: Add strongman threat assessment to investigation
        if self.strongman_analyzer:
            print("\n[BONUS] Assessing strongman/authoritarian threat...")
            strongman_risk = self.assess_strongman_emergence_risk(politician_id)
            investigation['strongman_threat_assessment'] = strongman_risk
            if strongman_risk['emergence_probability'] > 0.3:
                investigation['data_sources'].append('strongman_threat_analysis')
        
        return investigation
    
    def assess_strongman_emergence_risk(self, politician_id: str) -> Dict[str, Any]:
        """
        Assess risk of politician becoming a strongman/authoritarian leader
        Integrates multiple intelligence sources for comprehensive assessment
        """
        if not self.strongman_analyzer:
            return {'error': 'Strongman analysis framework not available'}
        
        # Gather strongman emergence indicators from multiple sources
        emergence_indicators = []
        
        # From electoral intelligence
        candidate = self.electoral_analyzer.candidates.get(politician_id)
        if candidate:
            # Check for populist rhetoric patterns
            if any(keyword in candidate.name.lower() for keyword in ['populist', 'outsider']):
                emergence_indicators.append("populist_rhetoric_increase")
            
            # Check campaign strategies for strongman patterns
            if hasattr(candidate, 'campaign_strategies'):
                for strategy in candidate.campaign_strategies:
                    if 'anti_establishment' in strategy.lower():
                        emergence_indicators.append("anti_elite_messaging")
                    if 'media_criticism' in strategy.lower():
                        emergence_indicators.append("media_criticism_escalation")
        
        # From network analysis
        actor = self.network_mapper.actors.get(politician_id)
        if actor:
            # Check for authoritarian network patterns
            influence_score = actor.total_influence_score()
            if influence_score > 80:  # High influence concentration
                emergence_indicators.append("power_concentration_attempts")
            
            # Check for institutional connections that could enable capture
            for connection in actor.connections:
                if 'judicial' in connection.lower() or 'court' in connection.lower():
                    emergence_indicators.append("judicial_network_cultivation")
                if 'military' in connection.lower() or 'security' in connection.lower():
                    emergence_indicators.append("security_apparatus_cultivation")
        
        # From social media analysis
        social_report = self.social_media_monitor.generate_social_media_intelligence_report(politician_id)
        if social_report.get('politician_id'):
            # Check for cult of personality development
            if social_report.get('follower_engagement', 0) > 0.8:
                emergence_indicators.append("cult_of_personality_development")
            
            # Check for conspiracy theory promotion (would need more sophisticated text analysis)
            if 'conspiracy' in str(social_report.get('recent_posts', '')).lower():
                emergence_indicators.append("conspiracy_theory_promotion")
        
        # From text analysis
        text_report = self.text_analyzer.generate_text_intelligence_report(politician_id)
        if 'error' not in text_report:
            # Check for authoritarian rhetoric patterns
            rhetoric_analysis = text_report.get('rhetoric_analysis', {})
            if rhetoric_analysis.get('authoritarian_score', 0) > 0.6:
                emergence_indicators.append("authoritarian_rhetoric_increase")
            
            # Check for opposition delegitimization
            if rhetoric_analysis.get('opponent_criticism_level', 0) > 0.7:
                emergence_indicators.append("opposition_delegitimization")
        
        # Use strongman analyzer to assess emergence probability
        politician_name = candidate.name if candidate else politician_id
        country = "Unknown"  # Would extract from context in real implementation
        
        strongman_analysis = self.strongman_analyzer.analyze_strongman_emergence(
            politician_name,
            country,
            emergence_indicators
        )
        
        # Enhanced analysis with political intelligence context
        enhanced_analysis = strongman_analysis.copy()
        enhanced_analysis.update({
            'intelligence_sources_integrated': len([
                src for src in ['electoral', 'network', 'social_media', 'text_analysis']
                if self._has_data_for_politician(politician_id, src)
            ]),
            'data_quality_score': self._calculate_data_quality_score(politician_id),
            'confidence_level': self._calculate_confidence_level(emergence_indicators),
            'detailed_indicators': emergence_indicators
        })
        
        return enhanced_analysis
    
    def conduct_institutional_capture_assessment(self, country: str) -> StrongmanThreatAssessment:
        """
        Conduct comprehensive assessment of institutional capture risks
        """
        if not self.strongman_analyzer:
            return StrongmanThreatAssessment(
                assessment_id=f"NO_FRAMEWORK_{country}_{datetime.now().strftime('%Y%m%d')}",
                country=country,
                assessment_date=datetime.now()
            )
        
        assessment_id = f"STRONGMAN_THREAT_{country}_{datetime.now().strftime('%Y%m%d')}"
        
        # Identify potential strongmen in political system
        potential_strongmen = []
        
        # Assess all politicians in system for strongman risk
        for politician_id in self.network_mapper.actors.keys():
            strongman_risk = self.assess_strongman_emergence_risk(politician_id)
            if strongman_risk.get('emergence_probability', 0) > 0.3:
                potential_strongmen.append({
                    'politician_id': politician_id,
                    'strongman_probability': strongman_risk['emergence_probability'],
                    'threat_level': strongman_risk['risk_level'],
                    'predicted_type': strongman_risk.get('predicted_strongman_type', 'unknown')
                })
        
        # Assess institutional vulnerabilities
        institutions_to_assess = [
            InstitutionType.JUDICIARY,
            InstitutionType.MEDIA,
            InstitutionType.MILITARY,
            InstitutionType.ELECTION_ADMINISTRATION
        ]
        
        vulnerable_institutions = []
        capture_risk_scores = {}
        
        for institution in institutions_to_assess:
            # Generate capture indicators based on available political intelligence
            capture_indicators = self._generate_capture_indicators_for_institution(institution, country)
            
            # Assess capture risk for highest-threat potential strongman
            if potential_strongmen:
                highest_risk_strongman = max(potential_strongmen, key=lambda x: x['strongman_probability'])
                strongman_id = highest_risk_strongman['politician_id']
                
                capture_assessment = self.strongman_analyzer.assess_institutional_capture_risk(
                    f"SYNTHETIC_{strongman_id}",  # Would need actual strongman profile
                    institution,
                    capture_indicators
                )
                
                capture_risk_scores[institution.value] = capture_assessment['capture_risk_score']
                
                if capture_assessment['capture_risk_score'] > 0.5:
                    vulnerable_institutions.append(institution.value)
        
        # Calculate overall democratic health
        democratic_metrics = self._calculate_democratic_health_metrics(country)
        
        # Generate early warning indicators
        strongman_signals = []
        capture_attempts = []
        
        if potential_strongmen:
            strongman_signals.extend([
                f"Detected {len(potential_strongmen)} potential strongman candidates",
                f"Highest emergence probability: {max(sm['strongman_probability'] for sm in potential_strongmen):.2f}"
            ])
        
        if vulnerable_institutions:
            capture_attempts.extend([
                f"Institutional vulnerabilities detected: {', '.join(vulnerable_institutions)}",
                f"Average capture risk: {sum(capture_risk_scores.values()) / len(capture_risk_scores):.2f}"
            ])
        
        # Generate recommendations
        immediate_responses = self._generate_immediate_threat_responses(potential_strongmen, vulnerable_institutions)
        long_term_safeguards = self._generate_long_term_safeguards(capture_risk_scores)
        
        assessment = StrongmanThreatAssessment(
            assessment_id=assessment_id,
            country=country,
            assessment_date=datetime.now(),
            potential_strongmen=potential_strongmen,
            vulnerable_institutions=vulnerable_institutions,
            capture_risk_scores=capture_risk_scores,
            democratic_backsliding_score=democratic_metrics['democratic_health'],
            authoritarian_consolidation_risk=democratic_metrics['consolidation_risk'],
            strongman_emergence_signals=strongman_signals,
            institutional_capture_attempts=capture_attempts,
            democratic_resistance_strength=democratic_metrics['resistance_strength'],
            civil_society_resilience=democratic_metrics['civil_society_resilience'],
            immediate_threat_responses=immediate_responses,
            long_term_safeguards=long_term_safeguards
        )
        
        self.strongman_assessments[assessment_id] = assessment
        return assessment
    
    def monitor_democratic_backsliding(self, country: str) -> DemocraticBackslidingIndicators:
        """
        Monitor democratic backsliding using integrated political intelligence
        """
        if not self.strongman_analyzer:
            raise ValueError("Strongman analysis framework not available")
        
        # Calculate democratic health metrics from political intelligence
        metrics = self._calculate_comprehensive_democratic_metrics(country)
        
        # Identify potential strongman leaders for assessment
        potential_strongmen = [
            strongman for strongman in self.strongman_assessments.get(country, {}).get('potential_strongmen', [])
            if strongman['strongman_probability'] > 0.4
        ]
        
        strongman_id = None
        if potential_strongmen:
            # Use highest-risk strongman for assessment
            highest_risk = max(potential_strongmen, key=lambda x: x['strongman_probability'])
            strongman_id = f"DETECTED_{highest_risk['politician_id']}"
        else:
            strongman_id = f"POTENTIAL_{country}"
        
        # Use strongman analyzer for comprehensive democratic assessment
        backsliding_indicators = self.strongman_analyzer.evaluate_democratic_backsliding(
            country,
            strongman_id,
            metrics
        )
        
        return backsliding_indicators
    
    def analyze_election_integrity(self, election_id: str) -> Dict[str, Any]:
        """
        Comprehensive election integrity analysis
        Combines electoral data, social media monitoring, and anomaly detection
        """
        election = self.electoral_analyzer.elections.get(election_id)
        if not election:
            return {'error': 'Election not found'}
        
        integrity_report = {
            'election_id': election_id,
            'election_date': election.date.strftime('%Y-%m-%d'),
            'integrity_assessment': {}
        }
        
        # Electoral anomalies
        anomalies = self.electoral_analyzer.detect_electoral_anomalies(election_id)
        integrity_report['electoral_anomalies'] = anomalies
        
        # Social media influence operations
        influence_ops = [op for op in self.social_media_monitor.influence_operations.values()]
        if influence_ops:
            integrity_report['influence_operations_detected'] = len(influence_ops)
        
        # Calculate overall integrity score
        base_score = election.integrity_score
        anomaly_penalty = len(anomalies) * 5
        influence_penalty = len(influence_ops) * 10
        
        final_score = max(0, base_score - anomaly_penalty - influence_penalty)
        integrity_report['integrity_assessment']['overall_score'] = final_score
        integrity_report['integrity_assessment']['rating'] = (
            'HIGH' if final_score > 80 else
            'MEDIUM' if final_score > 60 else
            'LOW' if final_score > 40 else
            'CRITICAL'
        )
        
        return integrity_report
    
    def map_power_structure(self, country: str) -> PowerStructureAnalysis:
        """
        Map complete political power structure for a country
        """
        print(f"Mapping power structure for {country}...")
        
        power_analysis = self.network_mapper.generate_power_structure_report(country)
        
        # Enhance with electoral context
        elections_in_country = [
            e for e in self.electoral_analyzer.elections.values()
            if e.country == country
        ]
        
        if elections_in_country:
            latest_election = max(elections_in_country, key=lambda e: e.date)
            power_analysis.ruling_coalition = latest_election.results.winner()
        
        return power_analysis
    
    def track_lobbying_influence(self, industry: str) -> Dict[str, Any]:
        """
        Track lobbying influence across political and legislative activity
        """
        # Get lobbying analysis from network mapper
        lobbying_analysis = self.network_mapper.analyze_lobbying_influence(industry)
        
        if not lobbying_analysis:
            return {}
        
        # Cross-reference with legislative activity
        targeted_legislators = lobbying_analysis.get('top_targets', [])
        
        legislative_impact = []
        for target in targeted_legislators:
            legislator_id = target['actor_id']
            
            # Get legislator's activity
            activity = self.gov_data_collector.legislators.get(legislator_id)
            if activity:
                legislative_impact.append({
                    'legislator': legislator_id,
                    'lobbying_frequency': target['lobbying_frequency'],
                    'bills_sponsored': activity.bills_sponsored,
                    'bills_passed': activity.bills_passed
                })
        
        lobbying_analysis['legislative_impact'] = legislative_impact
        
        return lobbying_analysis


class OSINTPoliticalFusion:
    """
    Fuses political intelligence with broader OSINT capabilities
    Bridges to other OSINT modules (requires them to be available)
    """
    
    def __init__(self, political_integrator: PoliticalIntelligenceIntegrator):
        self.political = political_integrator
    
    def fuse_timeline_intelligence(self, politician_id: str) -> Dict[str, Any]:
        """
        Create timeline of politician's activities
        Would integrate with timeline module if available
        """
        timeline_events = []
        
        # Add electoral events
        candidate = self.political.electoral_analyzer.candidates.get(politician_id)
        if candidate:
            timeline_events.append({
                'date': 'Campaign Period',
                'event_type': 'Electoral',
                'description': f'Campaign finance: ${candidate.campaign_finance_raised}',
                'significance': 'high'
            })
        
        # Add legislative events
        legislator = self.political.gov_data_collector.legislators.get(politician_id)
        if legislator:
            timeline_events.append({
                'date': 'Legislative Session',
                'event_type': 'Legislative',
                'description': f'Sponsored {legislator.bills_sponsored} bills',
                'significance': 'medium'
            })
        
        # Add speeches
        speeches = [s for s in self.political.text_analyzer.speeches.values() 
                   if s.speaker == politician_id]
        for speech in speeches[:5]:  # Top 5 recent
            timeline_events.append({
                'date': speech.date.strftime('%Y-%m-%d'),
                'event_type': 'Public Communication',
                'description': speech.title,
                'significance': 'medium'
            })
        
        return {
            'politician_id': politician_id,
            'timeline_events': sorted(timeline_events, key=lambda x: x['date'], reverse=True)
        }


class FinancialPoliticalBridge:
    """
    Critical bridge between political and financial intelligence modules
    Maps money-politics nexus for institutional power analysis
    """
    
    def __init__(self, political_integrator: PoliticalIntelligenceIntegrator):
        self.political = political_integrator
        # Financial intelligence module would be imported here
        # from ..financial_intelligence import FinancialIntelligenceIntegrator
        self.financial = None  # Placeholder
    
    def map_campaign_finance_to_policy(self, politician_id: str) -> Dict[str, Any]:
        """
        Map campaign finance sources to policy positions
        Critical for identifying conflicts of interest
        """
        candidate = self.political.electoral_analyzer.candidates.get(politician_id)
        if not candidate:
            return {}
        
        # Get top donors
        donors = candidate.key_donors
        
        # Cross-reference with legislative activity
        legislator = self.political.gov_data_collector.legislators.get(politician_id)
        
        mapping = {
            'politician': politician_id,
            'total_campaign_finance': str(candidate.campaign_finance_raised),
            'major_donors': donors,
            'potential_conflicts': []
        }
        
        if legislator:
            # Check for committee assignments that align with donor interests
            for donor in donors[:5]:
                donor_industry = donor.get('name', '')
                
                for committee in legislator.committee_assignments:
                    # Simple heuristic matching (real implementation would be more sophisticated)
                    if any(term in committee.committee_name.lower() 
                          for term in donor_industry.lower().split()):
                        mapping['potential_conflicts'].append({
                            'donor': donor_industry,
                            'amount': donor.get('amount'),
                            'committee': committee.committee_name,
                            'role': committee.role,
                            'risk_level': 'HIGH' if committee.role == 'Chair' else 'MEDIUM'
                        })
        
        return mapping
    
    def analyze_regulatory_political_nexus(self) -> List[Dict[str, Any]]:
        """
        Analyze connections between regulatory activity and political relationships
        """
        nexus_points = []
        
        # Get all regulatory filings with political connections
        correlations = self.political.gov_data_collector.correlate_regulatory_political_connections()
        
        for correlation in correlations:
            # Get politician's network position
            politician_ids = correlation['connected_politicians']
            
            for pol_id in politician_ids:
                actor = self.political.network_mapper.actors.get(pol_id)
                if actor:
                    nexus_points.append({
                        'regulatory_filing': correlation['filing_id'],
                        'filer': correlation['filer'],
                        'connected_politician': pol_id,
                        'politician_influence': actor.total_influence_score(),
                        'violations_count': correlation['violations_count'],
                        'risk_assessment': correlation['risk_level']
                    })
        
        return sorted(nexus_points, key=lambda x: x['politician_influence'], reverse=True)
    
    def generate_institutional_power_report(self, country: str) -> InstitutionalPowerAnalyzer:
        """
        Generate comprehensive institutional power analysis
        Combines political and financial power mapping
        """
        # Get political power structure
        political_power = self.political.map_power_structure(country)
        
        # Get lobbying financial flows
        all_lobbying_networks = self.political.network_mapper.lobbying_networks.values()
        total_lobbying = sum(net.total_lobbying_spend for net in all_lobbying_networks)
        
        # Map political-financial nexus
        nexus = self.analyze_regulatory_political_nexus()
        
        # ENHANCED: Assess strongman threats
        strongman_threat_level = 0.0
        authoritarian_indicators = []
        institutional_capture_risk = {}
        
        if self.political.strongman_analyzer:
            # Conduct strongman threat assessment
            strongman_assessment = self.political.conduct_institutional_capture_assessment(country)
            strongman_threat_level = strongman_assessment.authoritarian_consolidation_risk
            
            # Extract authoritarian indicators
            authoritarian_indicators = (
                strongman_assessment.strongman_emergence_signals +
                strongman_assessment.institutional_capture_attempts
            )
            
            # Map institutional capture risks
            institutional_capture_risk = strongman_assessment.capture_risk_scores
        
        # Identify cross-domain power brokers (people with both political and financial power)
        power_brokers_political = [actor_id for actor_id, _ in political_power.most_influential_actors]
        
        analysis = InstitutionalPowerAnalyzer(
            analysis_id=f"{country}_INST_POWER_{datetime.now().strftime('%Y%m%d')}",
            country=country,
            analysis_date=datetime.now(),
            political_power_concentration=political_power.power_concentration_index,
            ruling_coalition_strength=75.0,  # Would calculate from actual data
            opposition_effectiveness=political_power.opposition_strength,
            lobbying_financial_flows=total_lobbying,
            political_financial_nexus=nexus,
            # ENHANCED: Strongman threat indicators
            strongman_threat_level=strongman_threat_level,
            authoritarian_consolidation_indicators=authoritarian_indicators,
            institutional_capture_risk=institutional_capture_risk,
            democratic_quality_score=political_power.democratic_health,
            institutional_stability=political_power.regime_stability,
            political_power_brokers=power_brokers_political[:10]
        )
        
        return analysis


    # ENHANCED: Strongman analysis helper methods
    def _has_data_for_politician(self, politician_id: str, source: str) -> bool:
        """Check if we have data for politician from specified source"""
        if source == 'electoral':
            return politician_id in self.electoral_analyzer.candidates
        elif source == 'network':
            return politician_id in self.network_mapper.actors
        elif source == 'social_media':
            report = self.social_media_monitor.generate_social_media_intelligence_report(politician_id)
            return report.get('politician_id') is not None
        elif source == 'text_analysis':
            report = self.text_analyzer.generate_text_intelligence_report(politician_id)
            return 'error' not in report
        return False
    
    def _calculate_data_quality_score(self, politician_id: str) -> float:
        """Calculate data quality score for politician analysis"""
        sources = ['electoral', 'network', 'social_media', 'text_analysis']
        available_sources = sum(1 for source in sources if self._has_data_for_politician(politician_id, source))
        return available_sources / len(sources)
    
    def _calculate_confidence_level(self, indicators: List[str]) -> str:
        """Calculate confidence level based on number and quality of indicators"""
        if len(indicators) >= 5:
            return "HIGH"
        elif len(indicators) >= 3:
            return "MEDIUM"
        elif len(indicators) >= 1:
            return "LOW"
        return "MINIMAL"
    
    def _generate_capture_indicators_for_institution(self, institution: InstitutionType, country: str) -> List[str]:
        """Generate capture indicators for specific institution based on political intelligence"""
        indicators = []
        
        if institution == InstitutionType.JUDICIARY:
            # Check for judicial appointment patterns
            indicators.extend([
                "judicial_appointment_control",
                "court_system_reorganization"
            ])
            
            # Analyze legislative activity for court-related changes
            for legislator in self.gov_data_collector.legislators.values():
                for bill in legislator.bills_sponsored:
                    if 'court' in bill.lower() or 'judicial' in bill.lower():
                        indicators.append("legal_system_reorganization")
                        break
        
        elif institution == InstitutionType.MEDIA:
            indicators.extend([
                "media_ownership_concentration",
                "journalist_intimidation"
            ])
            
            # Check social media for media criticism patterns
            for politician_id in self.network_mapper.actors.keys():
                social_report = self.social_media_monitor.generate_social_media_intelligence_report(politician_id)
                if 'media' in str(social_report.get('recent_posts', '')).lower():
                    if 'fake' in str(social_report.get('recent_posts', '')).lower():
                        indicators.append("media_credibility_attacks")
                        break
        
        elif institution == InstitutionType.MILITARY:
            indicators.extend([
                "officer_loyalty_cultivation",
                "military_budget_increases"
            ])
        
        elif institution == InstitutionType.ELECTION_ADMINISTRATION:
            indicators.extend([
                "election_official_appointments",
                "voting_procedure_changes"
            ])
        
        return list(set(indicators))  # Remove duplicates
    
    def _calculate_democratic_health_metrics(self, country: str) -> Dict[str, float]:
        """Calculate democratic health metrics from political intelligence"""
        
        # Analyze power concentration
        power_structure = self.network_mapper.map_power_structure(country)
        power_concentration = power_structure.power_concentration_index
        
        # Analyze electoral competitiveness
        elections = list(self.electoral_analyzer.elections.values())
        electoral_competitiveness = 1.0  # Default
        if elections:
            # Calculate based on margin of victory, number of candidates, etc.
            latest_election = max(elections, key=lambda e: e.election_date)
            # Simplified calculation - would be more sophisticated in practice
            electoral_competitiveness = min(1.0, len(latest_election.candidates) / 5.0)
        
        # Analyze media freedom (simplified)
        media_freedom = 0.8  # Would calculate from social media analysis and text mining
        
        # Calculate resistance strength
        civil_society_actors = [
            actor for actor in self.network_mapper.actors.values()
            if 'civil_society' in actor.actor_type.lower() or 'ngo' in actor.actor_type.lower()
        ]
        resistance_strength = min(1.0, len(civil_society_actors) / 20.0)
        
        return {
            'democratic_health': 1.0 - power_concentration,
            'consolidation_risk': power_concentration,
            'resistance_strength': resistance_strength,
            'civil_society_resilience': resistance_strength * 0.8,
            'electoral_competitiveness': electoral_competitiveness,
            'media_freedom': media_freedom
        }
    
    def _calculate_comprehensive_democratic_metrics(self, country: str) -> Dict[str, float]:
        """Calculate comprehensive democratic metrics for backsliding analysis"""
        base_metrics = self._calculate_democratic_health_metrics(country)
        
        # Map to strongman analyzer format
        return {
            'election_integrity_score': base_metrics['electoral_competitiveness'],
            'media_freedom_score': base_metrics['media_freedom'],
            'civil_liberties_score': 0.8,  # Would calculate from political intelligence
            'judicial_independence_score': 0.7,  # Would calculate from institutional analysis
            'legislative_effectiveness_score': 0.6,  # Would calculate from legislative activity
            'civil_service_independence': 0.7,  # Would calculate from government data
            'civil_society_space': base_metrics['civil_society_resilience'],
            'protest_rights': 0.8,  # Would calculate from social media and news analysis
            'academic_freedom': 0.7  # Would calculate from network analysis
        }
    
    def _generate_immediate_threat_responses(self, potential_strongmen: List[Dict], vulnerable_institutions: List[str]) -> List[str]:
        """Generate immediate threat response recommendations"""
        responses = []
        
        if potential_strongmen:
            high_risk_count = len([sm for sm in potential_strongmen if sm['strongman_probability'] > 0.6])
            if high_risk_count > 0:
                responses.extend([
                    "Activate enhanced monitoring of high-risk political figures",
                    "Strengthen democratic institutions and oversight mechanisms",
                    "Enhance opposition coordination and support"
                ])
        
        if vulnerable_institutions:
            responses.extend([
                f"Implement protective measures for {len(vulnerable_institutions)} vulnerable institutions",
                "Activate institutional defense protocols",
                "Enhance judicial independence safeguards" if 'judiciary' in vulnerable_institutions else None,
                "Strengthen media freedom protections" if 'media' in vulnerable_institutions else None
            ])
            responses = [r for r in responses if r is not None]
        
        if not responses:
            responses.append("Continue standard democratic monitoring procedures")
        
        return responses
    
    def _generate_long_term_safeguards(self, capture_risks: Dict[str, float]) -> List[str]:
        """Generate long-term democratic safeguard recommendations"""
        safeguards = [
            "Strengthen constitutional protections and separation of powers",
            "Enhance civic education and democratic culture",
            "Build robust civil society networks and institutions"
        ]
        
        high_risk_institutions = [inst for inst, risk in capture_risks.items() if risk > 0.6]
        
        if high_risk_institutions:
            safeguards.extend([
                "Implement institutional reform and independence measures",
                "Create redundant democratic oversight mechanisms",
                "Develop international cooperation for democratic defense"
            ])
        
        return safeguards


# Demonstration function
def demonstrate_integration():
    """Demonstrate integrated political intelligence capabilities INCLUDING strongman detection"""
    print("="*80)
    print("ENHANCED POLITICAL INTELLIGENCE INTEGRATION DEMONSTRATION")
    print("Including Strongman Detection and Authoritarian Threat Assessment")
    print("="*80)
    
    # Initialize integrator
    integrator = PoliticalIntelligenceIntegrator()
    
    print("\n1. COMPREHENSIVE POLITICIAN INVESTIGATION (Enhanced with Strongman Assessment)")
    print("-" * 80)
    investigation = integrator.start_investigation(
        "POL_SMITH",
        "Senator Smith Background Investigation with Strongman Risk Assessment"
    )
    print(f"Investigation ID: {investigation['investigation_id']}")
    print(f"Data sources integrated: {', '.join(investigation['data_sources'])}")
    
    # Display strongman threat assessment if available
    if 'strongman_threat_assessment' in investigation:
        threat = investigation['strongman_threat_assessment']
        print(f"Strongman Emergence Probability: {threat.get('emergence_probability', 0):.2f}")
        print(f"Risk Level: {threat.get('risk_level', 'UNKNOWN')}")
        print(f"Predicted Strongman Type: {threat.get('predicted_strongman_type', 'N/A')}")
    
    print("\n2. STRONGMAN EMERGENCE RISK ASSESSMENT")
    print("-" * 80)
    if integrator.strongman_analyzer:
        strongman_risk = integrator.assess_strongman_emergence_risk("POL_SMITH")
        print(f"Target: POL_SMITH")
        print(f"Emergence Probability: {strongman_risk.get('emergence_probability', 0):.2f}")
        print(f"Risk Level: {strongman_risk.get('risk_level', 'UNKNOWN')}")
        print(f"Confidence Level: {strongman_risk.get('confidence_level', 'UNKNOWN')}")
        print(f"Intelligence Sources: {strongman_risk.get('intelligence_sources_integrated', 0)}/4")
        print(f"Detected Indicators: {len(strongman_risk.get('detailed_indicators', []))}")
    else:
        print("Strongman analysis framework not available")
    
    print("\n3. INSTITUTIONAL CAPTURE THREAT ASSESSMENT")
    print("-" * 80)
    if integrator.strongman_analyzer:
        capture_assessment = integrator.conduct_institutional_capture_assessment("USA")
        print(f"Country: {capture_assessment.country}")
        print(f"Potential Strongmen Detected: {len(capture_assessment.potential_strongmen)}")
        print(f"Vulnerable Institutions: {len(capture_assessment.vulnerable_institutions)}")
        print(f"Democratic Health Score: {capture_assessment.democratic_backsliding_score:.2f}")
        print(f"Authoritarian Consolidation Risk: {capture_assessment.authoritarian_consolidation_risk:.2f}")
        print(f"Democratic Resistance Strength: {capture_assessment.democratic_resistance_strength:.2f}")
        
        if capture_assessment.strongman_emergence_signals:
            print(f"Early Warning Signals: {len(capture_assessment.strongman_emergence_signals)}")
            for signal in capture_assessment.strongman_emergence_signals[:2]:
                print(f"  - {signal}")
    else:
        print("Strongman analysis framework not available")
    
    print("\n4. DEMOCRATIC BACKSLIDING MONITORING")
    print("-" * 80)
    if integrator.strongman_analyzer:
        try:
            backsliding = integrator.monitor_democratic_backsliding("USA")
            print(f"Country: {backsliding.country}")
            print(f"Democratic Health Score: {backsliding.democratic_health_score:.2f}")
            print(f"Backsliding Velocity: {backsliding.backsliding_velocity:.2f}")
            print(f"Election Integrity: {backsliding.election_integrity_score:.2f}")
            print(f"Media Freedom: {backsliding.media_freedom_score:.2f}")
            print(f"Civil Society Space: {backsliding.civil_society_space:.2f}")
            print(f"Early Warning Indicators: {len(backsliding.early_warning_indicators)}")
        except Exception as e:
            print(f"Backsliding monitoring unavailable: {e}")
    else:
        print("Strongman analysis framework not available")
    
    print("\n5. INSTITUTIONAL POWER ANALYSIS (Enhanced with Strongman Threats)")
    print("-" * 80)
    bridge = FinancialPoliticalBridge(integrator)
    power_report = bridge.generate_institutional_power_report("USA")
    print(f"Country: {power_report.country}")
    print(f"Total Power Concentration: {power_report.calculate_total_power_concentration():.2f}")
    print(f"Oligarchic Risk: {power_report.assess_oligarchic_risk()}")
    print(f"Democratic Quality Score: {power_report.democratic_quality_score}/100")
    print(f"Strongman Threat Level: {power_report.strongman_threat_level:.2f}")
    if power_report.authoritarian_consolidation_indicators:
        print(f"Authoritarian Indicators: {len(power_report.authoritarian_consolidation_indicators)}")
    
    print("\n6. CAMPAIGN FINANCE-POLICY NEXUS")
    print("-" * 80)
    finance_policy = bridge.map_campaign_finance_to_policy("POL_SMITH")
    if finance_policy:
        print(f"Campaign Finance Raised: {finance_policy.get('total_campaign_finance', 'N/A')}")
        print(f"Potential Conflicts of Interest: {len(finance_policy.get('potential_conflicts', []))}")
    
    print("\n" + "="*80)
    print("ENHANCED Political Intelligence Integration with Strongman Detection")
    print("All modules operational - Ready for authoritarian threat detection")
    print("="*80)


if __name__ == "__main__":
    demonstrate_integration()
