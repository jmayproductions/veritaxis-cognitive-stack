"""
Government Data Collection Module
Based on: Urdinez F. "R for Political Data Science" Ch 12 (Web Scraping, APIs)

Provides systematic government and public records collection:
- Legislative tracking and voting record analysis
- Regulatory filing collection and analysis
- Public records aggregation
- Parliamentary activity monitoring
- Committee assignment tracking
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import List, Dict, Optional, Set


class PublicRecordType(Enum):
    """Types of public records"""
    LEGISLATIVE_VOTE = "legislative_vote"
    REGULATORY_FILING = "regulatory_filing"
    CAMPAIGN_FINANCE = "campaign_finance"
    LOBBYING_DISCLOSURE = "lobbying_disclosure"
    PROPERTY_RECORD = "property_record"
    COURT_FILING = "court_filing"
    GOVERNMENT_CONTRACT = "government_contract"
    MEETING_MINUTES = "meeting_minutes"


class VotePosition(Enum):
    """Voting positions"""
    YEA = "yea"
    NAY = "nay"
    ABSTAIN = "abstain"
    ABSENT = "absent"
    PRESENT = "present"


@dataclass
class CongressionalVotingRecord:
    """Individual congressional/parliamentary vote"""
    vote_id: str
    legislator_id: str
    legislator_name: str
    bill_id: str
    bill_title: str
    vote_date: datetime
    position: VotePosition
    
    # Context
    chamber: str  # Senate, House, etc.
    session: str
    party_line_vote: bool = False
    final_outcome: str = ""  # Passed, Failed, etc.


@dataclass
class CommitteeAssignment:
    """Legislative committee assignment"""
    committee_id: str
    committee_name: str
    legislator_id: str
    role: str  # Member, Chair, Ranking Member
    
    # Metadata
    jurisdiction: List[str] = field(default_factory=list)  # Policy areas
    assignment_date: Optional[datetime] = None
    seniority: int = 0  # Years on committee


@dataclass
class ParliamentaryActivity:
    """Track parliamentary/congressional activity"""
    legislator_id: str
    legislator_name: str
    session: str
    
    # Activity metrics
    bills_sponsored: int = 0
    bills_cosponsored: int = 0
    amendments_proposed: int = 0
    votes_cast: int = 0
    votes_missed: int = 0
    speeches_delivered: int = 0
    
    # Committee work
    committee_assignments: List[CommitteeAssignment] = field(default_factory=list)
    
    # Effectiveness
    bills_passed: int = 0
    
    def attendance_rate(self) -> float:
        """Calculate voting attendance rate"""
        total = self.votes_cast + self.votes_missed
        if total > 0:
            return (self.votes_cast / total) * 100
        return 0.0
    
    def legislative_effectiveness(self) -> float:
        """Calculate effectiveness score (bills passed / bills sponsored)"""
        if self.bills_sponsored > 0:
            return (self.bills_passed / self.bills_sponsored) * 100
        return 0.0


@dataclass
class LegislativeTracker:
    """Track legislation through the process"""
    bill_id: str
    title: str
    sponsor_id: str
    cosponsors: List[str] = field(default_factory=list)
    
    # Status
    introduced_date: datetime = None
    committee_assigned: str = ""
    current_status: str = ""  # Introduced, In Committee, Passed House, etc.
    
    # Voting history
    votes: List[CongressionalVotingRecord] = field(default_factory=list)
    
    # Content analysis
    summary: str = ""
    policy_areas: List[str] = field(default_factory=list)
    estimated_cost: Optional[float] = None
    
    # Lobbying/influence
    lobbying_groups_supporting: List[str] = field(default_factory=list)
    lobbying_groups_opposing: List[str] = field(default_factory=list)


@dataclass
class RegulatoryFilingAnalysis:
    """Analysis of regulatory filings"""
    filing_id: str
    filing_type: str  # Environmental, Financial, etc.
    filer_entity: str
    filing_date: datetime
    
    # Content
    summary: str = ""
    compliance_status: str = ""
    
    # Risk flags
    violations_noted: List[str] = field(default_factory=list)
    enforcement_actions: List[str] = field(default_factory=list)
    
    # Political connections
    related_politicians: List[str] = field(default_factory=list)  # Via donations, lobbying
    related_legislation: List[str] = field(default_factory=list)


class GovernmentDataCollector:
    """
    Main collector for government and public records
    Based on Urdinez Ch 12 (Web Scraping and APIs)
    """
    
    def __init__(self):
        self.voting_records: Dict[str, CongressionalVotingRecord] = {}
        self.legislators: Dict[str, ParliamentaryActivity] = {}
        self.legislation: Dict[str, LegislativeTracker] = {}
        self.regulatory_filings: Dict[str, RegulatoryFilingAnalysis] = {}
        self.committees: Dict[str, List[CommitteeAssignment]] = {}
    
    def add_voting_record(self, record: CongressionalVotingRecord):
        """Add voting record to database"""
        self.voting_records[record.vote_id] = record
        
        # Update legislator's activity
        if record.legislator_id in self.legislators:
            self.legislators[record.legislator_id].votes_cast += 1
    
    def track_legislator_voting_pattern(self, legislator_id: str) -> Dict[str, any]:
        """
        Analyze voting pattern for a legislator
        Returns voting statistics and patterns
        """
        legislator_votes = [
            vote for vote in self.voting_records.values()
            if vote.legislator_id == legislator_id
        ]
        
        if not legislator_votes:
            return {}
        
        # Calculate statistics
        total_votes = len(legislator_votes)
        yea_votes = sum(1 for v in legislator_votes if v.position == VotePosition.YEA)
        nay_votes = sum(1 for v in legislator_votes if v.position == VotePosition.NAY)
        party_line_votes = sum(1 for v in legislator_votes if v.party_line_vote)
        
        pattern = {
            'legislator_id': legislator_id,
            'total_votes': total_votes,
            'yea_percentage': (yea_votes / total_votes * 100) if total_votes else 0,
            'nay_percentage': (nay_votes / total_votes * 100) if total_votes else 0,
            'party_loyalty': (party_line_votes / total_votes * 100) if total_votes else 0,
            'recent_votes': [
                {
                    'bill': v.bill_title,
                    'position': v.position.value,
                    'date': v.vote_date.strftime('%Y-%m-%d')
                }
                for v in sorted(legislator_votes, key=lambda x: x.vote_date, reverse=True)[:10]
            ]
        }
        
        return pattern
    
    def analyze_bill_support_network(self, bill_id: str) -> Dict[str, any]:
        """
        Analyze the network of support/opposition for a bill
        Based on cosponsors and voting records
        """
        bill = self.legislation.get(bill_id)
        if not bill:
            return {}
        
        # Get all votes on this bill
        bill_votes = [v for v in bill.votes if v.bill_id == bill_id]
        
        support_network = {
            'bill_id': bill_id,
            'title': bill.title,
            'sponsor': bill.sponsor_id,
            'cosponsors_count': len(bill.cosponsors),
            'supporters': [v.legislator_id for v in bill_votes if v.position == VotePosition.YEA],
            'opponents': [v.legislator_id for v in bill_votes if v.position == VotePosition.NAY],
            'lobbying_support': bill.lobbying_groups_supporting,
            'lobbying_opposition': bill.lobbying_groups_opposing,
        }
        
        # Calculate support/opposition percentages
        total_votes = len(bill_votes)
        if total_votes > 0:
            support_network['support_percentage'] = (
                sum(1 for v in bill_votes if v.position == VotePosition.YEA) / total_votes * 100
            )
        
        return support_network
    
    def identify_legislative_blocs(self) -> List[Dict[str, any]]:
        """
        Identify voting blocs based on voting patterns
        Groups legislators who frequently vote together
        """
        # Create legislator pair voting agreement matrix
        legislator_ids = list(set(v.legislator_id for v in self.voting_records.values()))
        
        agreement_scores = {}
        for i, leg1 in enumerate(legislator_ids):
            for leg2 in legislator_ids[i+1:]:
                agreement = self._calculate_voting_agreement(leg1, leg2)
                if agreement > 0.75:  # >75% agreement threshold
                    pair_key = tuple(sorted([leg1, leg2]))
                    agreement_scores[pair_key] = agreement
        
        # Simple bloc identification (legislators with high mutual agreement)
        blocs = []
        processed = set()
        
        for (leg1, leg2), score in sorted(agreement_scores.items(), key=lambda x: x[1], reverse=True):
            if leg1 not in processed and leg2 not in processed:
                bloc = {'members': [leg1, leg2], 'cohesion': score}
                blocs.append(bloc)
                processed.add(leg1)
                processed.add(leg2)
        
        return blocs
    
    def _calculate_voting_agreement(self, legislator_id_1: str, legislator_id_2: str) -> float:
        """Calculate voting agreement between two legislators"""
        # Get all bills both voted on
        leg1_votes = {v.bill_id: v.position for v in self.voting_records.values() 
                     if v.legislator_id == legislator_id_1}
        leg2_votes = {v.bill_id: v.position for v in self.voting_records.values() 
                     if v.legislator_id == legislator_id_2}
        
        # Find common votes
        common_bills = set(leg1_votes.keys()) & set(leg2_votes.keys())
        
        if not common_bills:
            return 0.0
        
        # Calculate agreement
        agreements = sum(1 for bill_id in common_bills 
                        if leg1_votes[bill_id] == leg2_votes[bill_id])
        
        return agreements / len(common_bills)
    
    def track_committee_power_concentration(self) -> Dict[str, any]:
        """
        Analyze power concentration in committees
        Identifies key gatekeepers
        """
        committee_analysis = {}
        
        for committee_id, assignments in self.committees.items():
            chairs = [a for a in assignments if a.role in ["Chair", "Ranking Member"]]
            
            # Calculate average seniority
            avg_seniority = sum(a.seniority for a in assignments) / len(assignments) if assignments else 0
            
            committee_analysis[committee_id] = {
                'total_members': len(assignments),
                'chairs': [c.legislator_id for c in chairs],
                'average_seniority': avg_seniority,
                'jurisdiction': assignments[0].jurisdiction if assignments else []
            }
        
        return committee_analysis
    
    def correlate_regulatory_political_connections(self) -> List[Dict[str, any]]:
        """
        Correlate regulatory filings with political connections
        Identifies potential conflicts of interest
        """
        correlations = []
        
        for filing_id, filing in self.regulatory_filings.items():
            if filing.related_politicians:
                correlation = {
                    'filing_id': filing_id,
                    'filer': filing.filer_entity,
                    'filing_type': filing.filing_type,
                    'connected_politicians': filing.related_politicians,
                    'related_legislation': filing.related_legislation,
                    'violations_count': len(filing.violations_noted),
                    'enforcement_actions': len(filing.enforcement_actions),
                    'risk_level': 'HIGH' if filing.violations_noted else 'LOW'
                }
                correlations.append(correlation)
        
        return correlations


# Sample data for demonstration
def create_sample_government_data() -> GovernmentDataCollector:
    """Create sample government data for testing"""
    collector = GovernmentDataCollector()
    
    # Create voting records
    vote_1 = CongressionalVotingRecord(
        vote_id="VOTE_001",
        legislator_id="LEG_SMITH",
        legislator_name="Senator Smith",
        bill_id="HR_1234",
        bill_title="Infrastructure Investment Act",
        vote_date=datetime(2024, 6, 15),
        position=VotePosition.YEA,
        chamber="Senate",
        session="118th Congress",
        party_line_vote=True,
        final_outcome="Passed 65-35"
    )
    
    vote_2 = CongressionalVotingRecord(
        vote_id="VOTE_002",
        legislator_id="LEG_JONES",
        legislator_name="Senator Jones",
        bill_id="HR_1234",
        bill_title="Infrastructure Investment Act",
        vote_date=datetime(2024, 6, 15),
        position=VotePosition.NAY,
        chamber="Senate",
        session="118th Congress",
        party_line_vote=True,
        final_outcome="Passed 65-35"
    )
    
    collector.add_voting_record(vote_1)
    collector.add_voting_record(vote_2)
    
    # Create parliamentary activity
    activity_smith = ParliamentaryActivity(
        legislator_id="LEG_SMITH",
        legislator_name="Senator Smith",
        session="118th Congress",
        bills_sponsored=12,
        bills_cosponsored=45,
        amendments_proposed=8,
        votes_cast=234,
        votes_missed=6,
        speeches_delivered=23,
        bills_passed=3
    )
    
    collector.legislators["LEG_SMITH"] = activity_smith
    
    # Create legislation tracker
    bill = LegislativeTracker(
        bill_id="HR_1234",
        title="Infrastructure Investment Act",
        sponsor_id="LEG_SMITH",
        cosponsors=["LEG_DAVIS", "LEG_WILLIAMS"],
        introduced_date=datetime(2024, 3, 1),
        committee_assigned="Transportation Committee",
        current_status="Passed Senate, Awaiting House Vote",
        summary="Authorizes $500B for infrastructure improvements",
        policy_areas=["Transportation", "Infrastructure", "Public Works"],
        estimated_cost=500_000_000_000.0,
        lobbying_groups_supporting=["Construction Industry Alliance", "Labor Unions"],
        lobbying_groups_opposing=["Taxpayer Advocacy Group"]
    )
    bill.votes = [vote_1, vote_2]
    
    collector.legislation["HR_1234"] = bill
    
    # Create committee assignments
    committee_assignment = CommitteeAssignment(
        committee_id="TRANS_COMM",
        committee_name="Transportation Committee",
        legislator_id="LEG_SMITH",
        role="Chair",
        jurisdiction=["Transportation", "Infrastructure", "Rail", "Aviation"],
        assignment_date=datetime(2023, 1, 3),
        seniority=6
    )
    
    collector.committees["TRANS_COMM"] = [committee_assignment]
    
    # Create regulatory filing
    filing = RegulatoryFilingAnalysis(
        filing_id="REG_001",
        filing_type="Environmental",
        filer_entity="Acme Construction Corp",
        filing_date=datetime(2024, 8, 10),
        summary="Environmental impact assessment for highway project",
        compliance_status="Under Review",
        violations_noted=["Water quality concern"],
        related_politicians=["LEG_SMITH"],  # Smith chairs transportation committee
        related_legislation=["HR_1234"]
    )
    
    collector.regulatory_filings["REG_001"] = filing
    
    return collector
