"""
Electoral Intelligence Module
Based on: Urdinez F. "R for Political Data Science" Ch 3, 6, 11

Provides comprehensive electoral analysis capabilities:
- Election result analysis and voting patterns
- Campaign finance tracking and donor networks
- Electoral integrity assessment
- Candidate profiling and opposition research
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import List, Dict, Optional, Set
from decimal import Decimal


class ElectionType(Enum):
    """Types of elections"""
    PRESIDENTIAL = "presidential"
    CONGRESSIONAL = "congressional"
    PARLIAMENTARY = "parliamentary"
    LOCAL = "local"
    REFERENDUM = "referendum"
    PRIMARY = "primary"


class PoliticalIdeology(Enum):
    """Political ideology classification"""
    FAR_LEFT = "far_left"
    LEFT = "left"
    CENTER_LEFT = "center_left"
    CENTER = "center"
    CENTER_RIGHT = "center_right"
    RIGHT = "right"
    FAR_RIGHT = "far_right"


@dataclass
class PoliticalParty:
    """Political party profile"""
    party_id: str
    name: str
    ideology: PoliticalIdeology
    founded_date: datetime
    country: str
    coalition_members: List[str] = field(default_factory=list)
    platform_summary: str = ""
    
    # Electoral performance
    current_seats: int = 0
    previous_seats: int = 0
    vote_share_pct: float = 0.0
    
    # Financial metrics
    annual_revenue: Decimal = Decimal('0')
    major_donors: List[str] = field(default_factory=list)
    
    def seat_change(self) -> int:
        """Calculate seat change from previous election"""
        return self.current_seats - self.previous_seats
    
    def electoral_momentum(self) -> str:
        """Assess electoral momentum"""
        change = self.seat_change()
        if change > 10:
            return "Strong Gain"
        elif change > 0:
            return "Moderate Gain"
        elif change < -10:
            return "Strong Loss"
        elif change < 0:
            return "Moderate Loss"
        return "Stable"


@dataclass
class CandidateProfile:
    """Political candidate intelligence profile"""
    candidate_id: str
    name: str
    party: str
    position: str  # office seeking
    
    # Background
    age: int
    education: List[str] = field(default_factory=list)
    previous_positions: List[str] = field(default_factory=list)
    
    # Campaign metrics
    campaign_finance_raised: Decimal = Decimal('0')
    campaign_finance_spent: Decimal = Decimal('0')
    polling_average: float = 0.0
    endorsements: List[str] = field(default_factory=list)
    
    # OSINT intelligence
    controversies: List[str] = field(default_factory=list)
    key_donors: List[Dict[str, any]] = field(default_factory=list)
    social_media_following: Dict[str, int] = field(default_factory=dict)
    
    def cash_on_hand(self) -> Decimal:
        """Calculate remaining campaign funds"""
        return self.campaign_finance_raised - self.campaign_finance_spent
    
    def burn_rate(self) -> Decimal:
        """Campaign spending rate"""
        return self.campaign_finance_spent / max(self.campaign_finance_raised, Decimal('1'))


@dataclass
class DonorAnalysis:
    """Campaign finance donor analysis"""
    donor_name: str
    donor_type: str  # individual, corporation, pac, super_pac
    total_contributions: Decimal
    recipient_candidates: List[str]
    recipient_parties: List[str]
    
    # Pattern analysis
    donation_frequency: int = 0
    geographic_origin: str = ""
    industry_sector: str = ""
    
    # Intelligence flags
    foreign_influence_flag: bool = False
    dark_money_flag: bool = False
    bundler_flag: bool = False
    
    def political_leaning(self) -> str:
        """Infer political leaning from donation patterns"""
        # Simplified heuristic
        if len(self.recipient_parties) == 1:
            return f"Partisan ({self.recipient_parties[0]})"
        return "Bipartisan"


@dataclass
class ElectionResults:
    """Election results and analysis"""
    election_id: str
    election_type: ElectionType
    date: datetime
    country: str
    region: str
    
    # Results
    total_votes_cast: int
    eligible_voters: int
    results_by_party: Dict[str, int]  # party -> votes
    results_by_candidate: Dict[str, int]  # candidate -> votes
    
    # Integrity metrics
    turnout_pct: float = 0.0
    spoiled_ballots: int = 0
    contested_results: bool = False
    
    def calculate_turnout(self) -> float:
        """Calculate voter turnout percentage"""
        if self.eligible_voters > 0:
            self.turnout_pct = (self.total_votes_cast / self.eligible_voters) * 100
        return self.turnout_pct
    
    def winner(self) -> Optional[str]:
        """Determine election winner"""
        if not self.results_by_candidate:
            return None
        return max(self.results_by_candidate, key=self.results_by_candidate.get)
    
    def margin_of_victory(self) -> int:
        """Calculate vote margin between top two candidates"""
        if len(self.results_by_candidate) < 2:
            return 0
        sorted_results = sorted(self.results_by_candidate.values(), reverse=True)
        return sorted_results[0] - sorted_results[1]


@dataclass
class VotingPatternAnalysis:
    """Analyze voting patterns and demographics"""
    region: str
    election_date: datetime
    
    # Demographic voting patterns
    voting_by_age: Dict[str, float] = field(default_factory=dict)  # age_bracket -> support_pct
    voting_by_income: Dict[str, float] = field(default_factory=dict)
    voting_by_education: Dict[str, float] = field(default_factory=dict)
    voting_by_geography: Dict[str, float] = field(default_factory=dict)  # urban/rural/suburban
    
    # Behavioral patterns
    swing_from_previous: float = 0.0  # percentage point swing
    split_ticket_voting: float = 0.0  # pct voters splitting ticket
    
    # Anomaly detection
    anomalies_detected: List[str] = field(default_factory=list)
    statistical_outliers: List[Dict] = field(default_factory=list)
    
    def identify_key_demographics(self) -> List[str]:
        """Identify demographic groups with strongest partisan lean"""
        key_demos = []
        
        for demo_dict in [self.voting_by_age, self.voting_by_income, self.voting_by_education]:
            for group, support in demo_dict.items():
                if abs(support - 50.0) > 15.0:  # >15pt deviation from 50/50
                    key_demos.append(f"{group}: {support:.1f}% support")
        
        return key_demos


@dataclass
class Election:
    """Complete election intelligence package"""
    election_id: str
    election_type: ElectionType
    date: datetime
    country: str
    
    # Core data
    results: ElectionResults
    candidates: List[CandidateProfile]
    parties: List[PoliticalParty]
    
    # Analysis
    voting_patterns: Optional[VotingPatternAnalysis] = None
    campaign_finance: List[DonorAnalysis] = field(default_factory=list)
    
    # Intelligence assessment
    integrity_score: float = 0.0  # 0-100
    foreign_interference_indicators: List[str] = field(default_factory=list)
    disinformation_campaigns: List[str] = field(default_factory=list)


class ElectoralIntelligenceAnalyzer:
    """
    Main analyzer for electoral intelligence
    Based on Urdinez Ch 3.3 (Local elections and data visualization)
    and Ch 6 (Case Selection Based on Regressions)
    """
    
    def __init__(self):
        self.elections: Dict[str, Election] = {}
        self.candidates: Dict[str, CandidateProfile] = {}
        self.parties: Dict[str, PoliticalParty] = {}
        self.donors: Dict[str, DonorAnalysis] = {}
    
    def add_election(self, election: Election):
        """Add election to intelligence database"""
        self.elections[election.election_id] = election
        
        # Index candidates and parties
        for candidate in election.candidates:
            self.candidates[candidate.candidate_id] = candidate
        for party in election.parties:
            self.parties[party.party_id] = party
    
    def analyze_campaign_finance_network(self, election_id: str) -> Dict[str, List[str]]:
        """
        Map campaign finance networks for an election
        Returns donor -> recipients mapping
        """
        election = self.elections.get(election_id)
        if not election:
            return {}
        
        network = {}
        for donor in election.campaign_finance:
            network[donor.donor_name] = donor.recipient_candidates
        
        return network
    
    def detect_electoral_anomalies(self, election_id: str) -> List[str]:
        """
        Detect statistical anomalies in election results
        Based on Urdinez Ch 6 (regression-based case selection)
        """
        election = self.elections.get(election_id)
        if not election or not election.voting_patterns:
            return []
        
        anomalies = []
        results = election.results
        
        # Turnout anomalies
        if results.turnout_pct > 95.0:
            anomalies.append(f"Unusually high turnout: {results.turnout_pct:.1f}%")
        elif results.turnout_pct < 30.0:
            anomalies.append(f"Unusually low turnout: {results.turnout_pct:.1f}%")
        
        # Vote share concentration
        if results.results_by_candidate:
            max_votes = max(results.results_by_candidate.values())
            vote_share = (max_votes / results.total_votes_cast) * 100
            if vote_share > 90.0:
                anomalies.append(f"Extreme vote concentration: {vote_share:.1f}% for winner")
        
        # Spoiled ballot rate
        spoiled_rate = (results.spoiled_ballots / results.total_votes_cast) * 100
        if spoiled_rate > 5.0:
            anomalies.append(f"High spoiled ballot rate: {spoiled_rate:.1f}%")
        
        return anomalies
    
    def track_donor_influence(self, donor_name: str) -> Dict[str, any]:
        """
        Track a donor's political influence across elections
        """
        donor_activity = {
            'total_contributions': Decimal('0'),
            'candidates_supported': [],
            'parties_supported': set(),
            'win_rate': 0.0,
            'influence_flags': []
        }
        
        for donor in self.donors.values():
            if donor.donor_name == donor_name:
                donor_activity['total_contributions'] += donor.total_contributions
                donor_activity['candidates_supported'].extend(donor.recipient_candidates)
                donor_activity['parties_supported'].update(donor.recipient_parties)
                
                if donor.foreign_influence_flag:
                    donor_activity['influence_flags'].append('Foreign Influence')
                if donor.dark_money_flag:
                    donor_activity['influence_flags'].append('Dark Money')
        
        # Calculate win rate (simplified - would need election outcome data)
        # This is a placeholder for actual implementation
        donor_activity['parties_supported'] = list(donor_activity['parties_supported'])
        
        return donor_activity
    
    def compare_elections(self, election_id_1: str, election_id_2: str) -> Dict[str, any]:
        """
        Compare two elections for pattern analysis
        """
        e1 = self.elections.get(election_id_1)
        e2 = self.elections.get(election_id_2)
        
        if not e1 or not e2:
            return {}
        
        comparison = {
            'turnout_change': e2.results.turnout_pct - e1.results.turnout_pct,
            'party_shifts': {},
            'integrity_change': e2.integrity_score - e1.integrity_score,
        }
        
        # Calculate party vote share changes
        for party in set(list(e1.results.results_by_party.keys()) + 
                        list(e2.results.results_by_party.keys())):
            votes_1 = e1.results.results_by_party.get(party, 0)
            votes_2 = e2.results.results_by_party.get(party, 0)
            
            share_1 = (votes_1 / e1.results.total_votes_cast) * 100 if e1.results.total_votes_cast else 0
            share_2 = (votes_2 / e2.results.total_votes_cast) * 100 if e2.results.total_votes_cast else 0
            
            comparison['party_shifts'][party] = share_2 - share_1
        
        return comparison
    
    def generate_candidate_intelligence_report(self, candidate_id: str) -> Dict[str, any]:
        """
        Generate comprehensive intelligence report on a candidate
        OSINT-focused opposition research
        """
        candidate = self.candidates.get(candidate_id)
        if not candidate:
            return {}
        
        report = {
            'candidate': candidate.name,
            'party': candidate.party,
            'position': candidate.position,
            'financial_strength': str(candidate.cash_on_hand()),
            'burn_rate': f"{float(candidate.burn_rate()) * 100:.1f}%",
            'polling': f"{candidate.polling_average:.1f}%",
            'endorsements_count': len(candidate.endorsements),
            'controversy_count': len(candidate.controversies),
            'major_donors': candidate.key_donors[:10],  # Top 10
            'social_media_reach': sum(candidate.social_media_following.values()),
            'risk_factors': []
        }
        
        # Risk assessment
        if candidate.burn_rate() > Decimal('0.9'):
            report['risk_factors'].append('High burn rate - cash depleting rapidly')
        if candidate.polling_average < 5.0:
            report['risk_factors'].append('Low polling - unlikely to win')
        if len(candidate.controversies) > 3:
            report['risk_factors'].append('Multiple controversies - reputational risk')
        
        return report


# Sample data for demonstration
def create_sample_election() -> Election:
    """Create sample election data for testing"""
    
    # Create parties
    party_dem = PoliticalParty(
        party_id="DEM_US",
        name="Democratic Party",
        ideology=PoliticalIdeology.CENTER_LEFT,
        founded_date=datetime(1828, 1, 8),
        country="USA",
        current_seats=220,
        previous_seats=235,
        vote_share_pct=48.5
    )
    
    party_rep = PoliticalParty(
        party_id="REP_US",
        name="Republican Party",
        ideology=PoliticalIdeology.CENTER_RIGHT,
        founded_date=datetime(1854, 3, 20),
        country="USA",
        current_seats=215,
        previous_seats=200,
        vote_share_pct=47.2
    )
    
    # Create candidates
    candidate_a = CandidateProfile(
        candidate_id="CAND_001",
        name="Jane Smith",
        party="Democratic Party",
        position="US Senate",
        age=52,
        education=["JD Harvard Law", "BA Yale"],
        previous_positions=["State Senator", "City Council"],
        campaign_finance_raised=Decimal('12500000'),
        campaign_finance_spent=Decimal('9800000'),
        polling_average=51.3,
        endorsements=["NYT", "Local Teachers Union", "Environmental Coalition"],
        key_donors=[
            {"name": "Tech Workers PAC", "amount": 500000},
            {"name": "Green Energy Fund", "amount": 350000}
        ],
        social_media_following={"twitter": 125000, "facebook": 89000}
    )
    
    candidate_b = CandidateProfile(
        candidate_id="CAND_002",
        name="John Doe",
        party="Republican Party",
        position="US Senate",
        age=58,
        education=["MBA Wharton", "BS Engineering MIT"],
        previous_positions=["Business Executive", "State Commerce Secretary"],
        campaign_finance_raised=Decimal('15200000'),
        campaign_finance_spent=Decimal('11100000'),
        polling_average=48.7,
        endorsements=["Chamber of Commerce", "Police Union"],
        key_donors=[
            {"name": "Energy Industry PAC", "amount": 750000},
            {"name": "Manufacturing Alliance", "amount": 425000}
        ],
        social_media_following={"twitter": 98000, "facebook": 134000}
    )
    
    # Create election results
    results = ElectionResults(
        election_id="ELEC_2024_SENATE_NY",
        election_type=ElectionType.CONGRESSIONAL,
        date=datetime(2024, 11, 5),
        country="USA",
        region="New York",
        total_votes_cast=5842000,
        eligible_voters=7120000,
        results_by_party={"Democratic Party": 2980000, "Republican Party": 2862000},
        results_by_candidate={"Jane Smith": 2980000, "John Doe": 2862000},
        turnout_pct=82.1,
        spoiled_ballots=12400
    )
    
    results.calculate_turnout()
    
    # Create voting pattern analysis
    voting_patterns = VotingPatternAnalysis(
        region="New York",
        election_date=datetime(2024, 11, 5),
        voting_by_age={
            "18-29": 62.5,  # % supporting Democrat
            "30-44": 54.2,
            "45-64": 48.1,
            "65+": 43.7
        },
        voting_by_geography={
            "Urban": 68.3,
            "Suburban": 51.2,
            "Rural": 35.8
        },
        swing_from_previous=2.3  # 2.3pt swing toward Democrat
    )
    
    # Create donor analysis
    donor_1 = DonorAnalysis(
        donor_name="Tech Workers PAC",
        donor_type="pac",
        total_contributions=Decimal('500000'),
        recipient_candidates=["Jane Smith"],
        recipient_parties=["Democratic Party"],
        donation_frequency=8,
        geographic_origin="California",
        industry_sector="Technology"
    )
    
    donor_2 = DonorAnalysis(
        donor_name="Energy Industry PAC",
        donor_type="super_pac",
        total_contributions=Decimal('750000'),
        recipient_candidates=["John Doe"],
        recipient_parties=["Republican Party"],
        donation_frequency=12,
        geographic_origin="Texas",
        industry_sector="Energy"
    )
    
    # Create complete election object
    election = Election(
        election_id="ELEC_2024_SENATE_NY",
        election_type=ElectionType.CONGRESSIONAL,
        date=datetime(2024, 11, 5),
        country="USA",
        results=results,
        candidates=[candidate_a, candidate_b],
        parties=[party_dem, party_rep],
        voting_patterns=voting_patterns,
        campaign_finance=[donor_1, donor_2],
        integrity_score=87.5
    )
    
    return election
