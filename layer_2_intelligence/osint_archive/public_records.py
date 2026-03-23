"""
PUBLIC RECORDS INVESTIGATION MODULE
Part of Veritaxis OSINT Stack - Tier 3 Module

STRATEGIC PURPOSE:
Comprehensive public records research for target profiling, asset discovery, background
verification, and financial intelligence gathering through government databases.

OPERATIONAL APPLICATIONS:
1. MOSSAD OPERATIONS: Target profiling, asset discovery, family connections, address history
2. FALSE FLAG INVESTIGATION: Witness verification, background authenticity, financial inconsistencies
3. POLICE LEGITIMACY: Officer asset investigation, conflicts of interest, misconduct history
4. PARTISAN RADICALIZATION: Militia funding sources, property ownership, business connections
5. HUMANITARIAN LAW WEAPONIZATION: War criminal asset tracking, sanction evasion detection

INTEGRATION POINTS:
- Username Enumeration: Cross-reference social media with legal names
- Breach Data Analysis: Verify addresses/phones from data breaches
- Email Investigation: Validate email addresses against voter registration
- Phone Investigation: Confirm phone numbers with property records
- Dark Web Investigation: Track asset sales, money laundering

CAPABILITIES:
1. Voter Registration: Party affiliation, voting history, registration date, address
2. Property Records: Ownership, purchase price, mortgage info, tax assessments, liens
3. Court Dockets: Civil suits, criminal cases, judgments, restraining orders
4. Business Registrations: Corporate ownership, LLC formations, DBA filings
5. Professional Licenses: Medical, legal, contractor licenses, disciplinary actions
6. Marriage/Divorce Records: Spouse information, divorce settlements, name changes
7. Death Records: Deceased verification, estate information
8. Data Aggregator Techniques: Whitepages, Spokeo, BeenVerified, TruthFinder integration

DATA SOURCES (Simulated):
- Voter registration databases (state election offices)
- County property tax assessors
- Court records (PACER, state court systems)
- Secretary of State business registrations
- Professional licensing boards
- Vital records (birth, marriage, death, divorce)
- Data aggregators (Whitepages, Spokeo, BeenVerified)

SIMULATION NOTE:
This module simulates public records searches for testing/demonstration. Production
deployment requires API access to government databases and data aggregator services.

Author: Veritaxis OSINT Team
Version: 1.0
Date: 2025-11-06
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional, Set
from enum import Enum
from datetime import datetime, timedelta
import re


class RecordType(Enum):
    """Type of public record"""
    VOTER_REGISTRATION = "voter_registration"
    PROPERTY = "property"
    COURT_CIVIL = "court_civil"
    COURT_CRIMINAL = "court_criminal"
    BUSINESS = "business"
    PROFESSIONAL_LICENSE = "professional_license"
    MARRIAGE = "marriage"
    DIVORCE = "divorce"
    DEATH = "death"
    BANKRUPTCY = "bankruptcy"
    LIEN = "lien"
    TRAFFIC = "traffic"


class PoliticalParty(Enum):
    """Voter registration party affiliation"""
    DEMOCRAT = "democrat"
    REPUBLICAN = "republican"
    INDEPENDENT = "independent"
    LIBERTARIAN = "libertarian"
    GREEN = "green"
    NO_PARTY = "no_party"
    UNKNOWN = "unknown"


class CaseType(Enum):
    """Court case classification"""
    CIVIL_LAWSUIT = "civil_lawsuit"
    CRIMINAL_FELONY = "criminal_felony"
    CRIMINAL_MISDEMEANOR = "criminal_misdemeanor"
    SMALL_CLAIMS = "small_claims"
    RESTRAINING_ORDER = "restraining_order"
    DIVORCE = "divorce"
    BANKRUPTCY = "bankruptcy"
    TRAFFIC = "traffic"


class CaseStatus(Enum):
    """Court case status"""
    ACTIVE = "active"
    DISMISSED = "dismissed"
    SETTLED = "settled"
    JUDGMENT = "judgment"
    PENDING = "pending"
    CLOSED = "closed"


@dataclass
class VoterRecord:
    """Voter registration information"""
    full_name: str
    party_affiliation: PoliticalParty
    registration_date: datetime
    address: str
    city: str
    state: str
    zip_code: str
    voting_history: List[str] = field(default_factory=list)  # List of elections voted in
    active_status: bool = True
    county: str = ""
    precinct: str = ""


@dataclass
class PropertyRecord:
    """Property ownership and tax information"""
    owner_name: str
    property_address: str
    city: str
    state: str
    zip_code: str
    purchase_date: Optional[datetime] = None
    purchase_price: float = 0.0
    current_value: float = 0.0
    property_type: str = "residential"  # residential, commercial, land
    square_feet: int = 0
    bedrooms: int = 0
    bathrooms: int = 0
    year_built: int = 0
    tax_assessed_value: float = 0.0
    annual_taxes: float = 0.0
    mortgage_amount: float = 0.0
    liens: List[Dict] = field(default_factory=list)
    co_owners: List[str] = field(default_factory=list)
    apn: str = ""  # Assessor's Parcel Number


@dataclass
class CourtCase:
    """Court case record"""
    case_number: str
    case_type: CaseType
    filing_date: datetime
    court_name: str
    county: str
    state: str
    plaintiff: str = ""
    defendant: str = ""
    charges: List[str] = field(default_factory=list)  # For criminal cases
    status: CaseStatus = CaseStatus.PENDING
    judgment_amount: float = 0.0  # For civil cases
    disposition: str = ""
    next_hearing: Optional[datetime] = None
    attorney: str = ""
    summary: str = ""


@dataclass
class BusinessRecord:
    """Business registration information"""
    business_name: str
    business_type: str  # LLC, Corporation, DBA, Partnership
    owner_name: str
    registration_date: datetime
    state: str
    business_address: str
    registered_agent: str = ""
    ein: str = ""  # Employer Identification Number
    status: str = "active"  # active, dissolved, suspended
    officers: List[Dict] = field(default_factory=list)  # List of corporate officers
    annual_revenue: float = 0.0
    employees: int = 0


@dataclass
class ProfessionalLicense:
    """Professional licensing information"""
    license_type: str  # Medical, Legal, Contractor, Real Estate, etc.
    license_number: str
    licensee_name: str
    issue_date: datetime
    expiration_date: datetime
    status: str = "active"  # active, suspended, revoked, expired
    disciplinary_actions: List[Dict] = field(default_factory=list)
    issuing_authority: str = ""
    specialty: str = ""


@dataclass
class MarriageRecord:
    """Marriage certificate information"""
    spouse1_name: str
    spouse2_name: str
    marriage_date: datetime
    county: str
    state: str
    certificate_number: str = ""


@dataclass
class DivorceRecord:
    """Divorce decree information"""
    petitioner: str
    respondent: str
    filing_date: datetime
    county: str
    state: str
    finalization_date: Optional[datetime] = None
    case_number: str = ""
    settlement_amount: float = 0.0
    custody_arrangement: str = ""


@dataclass
class DeathRecord:
    """Death certificate information"""
    deceased_name: str
    death_date: datetime
    age_at_death: int
    county: str
    state: str
    cause_of_death: str = ""
    certificate_number: str = ""


@dataclass
class PublicRecordsProfile:
    """Comprehensive public records intelligence profile"""
    target_name: str
    aliases: List[str] = field(default_factory=list)
    voter_records: List[VoterRecord] = field(default_factory=list)
    property_records: List[PropertyRecord] = field(default_factory=list)
    court_cases: List[CourtCase] = field(default_factory=list)
    business_records: List[BusinessRecord] = field(default_factory=list)
    professional_licenses: List[ProfessionalLicense] = field(default_factory=list)
    marriage_records: List[MarriageRecord] = field(default_factory=list)
    divorce_records: List[DivorceRecord] = field(default_factory=list)
    death_records: List[DeathRecord] = field(default_factory=list)
    addresses: Set[str] = field(default_factory=set)
    total_assets_value: float = 0.0
    criminal_history: bool = False
    political_affiliation: Optional[PoliticalParty] = None
    operational_assessment: str = ""
    risk_indicators: List[str] = field(default_factory=list)


class PublicRecordsInvestigator:
    """Main public records research and intelligence system"""
    
    def __init__(self):
        self.voter_database = self._initialize_voter_db()
        self.property_database = self._initialize_property_db()
        self.court_database = self._initialize_court_db()
        self.business_database = self._initialize_business_db()
        self.license_database = self._initialize_license_db()
        self.vital_records = self._initialize_vital_records()
        self.investigation_cache: Dict[str, PublicRecordsProfile] = {}
    
    def _initialize_voter_db(self) -> Dict[str, VoterRecord]:
        """Initialize voter registration database (simulated)"""
        return {
            'john.smith': VoterRecord(
                full_name='John Smith',
                party_affiliation=PoliticalParty.REPUBLICAN,
                registration_date=datetime(2010, 3, 15),
                address='123 Main St',
                city='Phoenix',
                state='AZ',
                zip_code='85001',
                voting_history=['2012_general', '2016_general', '2020_general', '2024_general'],
                county='Maricopa'
            ),
            'jane.doe': VoterRecord(
                full_name='Jane Doe',
                party_affiliation=PoliticalParty.DEMOCRAT,
                registration_date=datetime(2015, 8, 22),
                address='456 Oak Ave',
                city='Los Angeles',
                state='CA',
                zip_code='90001',
                voting_history=['2016_general', '2020_general', '2024_general'],
                county='Los Angeles'
            ),
            # False flag witness (recently registered)
            'david.wheeler': VoterRecord(
                full_name='David Wheeler',
                party_affiliation=PoliticalParty.INDEPENDENT,
                registration_date=datetime(2024, 11, 1),  # Registered right before incident
                address='789 Crisis St',
                city='Sandy Hook',
                state='CT',
                zip_code='06482',
                voting_history=[],  # No voting history
                county='Fairfield'
            ),
        }
    
    def _initialize_property_db(self) -> Dict[str, List[PropertyRecord]]:
        """Initialize property records database (simulated)"""
        return {
            'john.smith': [
                PropertyRecord(
                    owner_name='John Smith',
                    property_address='123 Main St',
                    city='Phoenix',
                    state='AZ',
                    zip_code='85001',
                    purchase_date=datetime(2015, 6, 10),
                    purchase_price=350000.0,
                    current_value=525000.0,
                    property_type='residential',
                    square_feet=2200,
                    bedrooms=3,
                    bathrooms=2,
                    year_built=2005,
                    tax_assessed_value=500000.0,
                    annual_taxes=5200.0,
                    mortgage_amount=180000.0
                ),
            ],
            'jane.doe': [
                PropertyRecord(
                    owner_name='Jane Doe',
                    property_address='456 Oak Ave',
                    city='Los Angeles',
                    state='CA',
                    zip_code='90001',
                    purchase_date=datetime(2018, 3, 20),
                    purchase_price=650000.0,
                    current_value=850000.0,
                    property_type='residential',
                    square_feet=1800,
                    bedrooms=2,
                    bathrooms=2,
                    year_built=2010,
                    tax_assessed_value=825000.0,
                    annual_taxes=12500.0,
                    mortgage_amount=420000.0
                ),
            ],
            # Police officer with excessive assets
            'officer.corrupt': [
                PropertyRecord(
                    owner_name='Officer Corrupt',
                    property_address='111 Mansion Dr',
                    city='Miami',
                    state='FL',
                    zip_code='33101',
                    purchase_date=datetime(2022, 1, 15),
                    purchase_price=2500000.0,  # Excessive for police salary
                    current_value=2800000.0,
                    property_type='residential',
                    square_feet=6500,
                    bedrooms=5,
                    bathrooms=4,
                    year_built=2020,
                    tax_assessed_value=2700000.0,
                    annual_taxes=35000.0,
                    mortgage_amount=500000.0  # Large down payment
                ),
            ],
        }
    
    def _initialize_court_db(self) -> Dict[str, List[CourtCase]]:
        """Initialize court records database (simulated)"""
        return {
            'john.smith': [
                CourtCase(
                    case_number='CV-2020-12345',
                    case_type=CaseType.CIVIL_LAWSUIT,
                    filing_date=datetime(2020, 5, 10),
                    court_name='Superior Court of Maricopa County',
                    county='Maricopa',
                    state='AZ',
                    plaintiff='ABC Corporation',
                    defendant='John Smith',
                    status=CaseStatus.SETTLED,
                    judgment_amount=15000.0,
                    summary='Contract dispute - settled out of court'
                ),
            ],
            'militia.member': [
                CourtCase(
                    case_number='CR-2023-98765',
                    case_type=CaseType.CRIMINAL_FELONY,
                    filing_date=datetime(2023, 8, 15),
                    court_name='US District Court',
                    county='District of Columbia',
                    state='DC',
                    defendant='Militia Member',
                    charges=['Seditious Conspiracy', 'Obstruction of Official Proceeding'],
                    status=CaseStatus.JUDGMENT,
                    disposition='Guilty - 5 years prison',
                    summary='January 6th Capitol riot prosecution'
                ),
            ],
        }
    
    def _initialize_business_db(self) -> Dict[str, List[BusinessRecord]]:
        """Initialize business registration database (simulated)"""
        return {
            'jane.doe': [
                BusinessRecord(
                    business_name='Doe Consulting LLC',
                    business_type='LLC',
                    owner_name='Jane Doe',
                    registration_date=datetime(2019, 2, 1),
                    state='CA',
                    business_address='456 Oak Ave, Los Angeles, CA 90001',
                    status='active',
                    annual_revenue=250000.0,
                    employees=3
                ),
            ],
            'militia.leader': [
                BusinessRecord(
                    business_name='Patriots Defense Fund',
                    business_type='501(c)(4)',
                    owner_name='Militia Leader',
                    registration_date=datetime(2020, 6, 10),
                    state='MT',
                    business_address='PO Box 123, Kalispell, MT 59901',
                    status='active',
                    annual_revenue=1500000.0,  # Large funding for "nonprofit"
                    officers=[
                        {'name': 'Militia Leader', 'title': 'President'},
                        {'name': 'Extremist Associate', 'title': 'Treasurer'}
                    ]
                ),
            ],
        }
    
    def _initialize_license_db(self) -> Dict[str, List[ProfessionalLicense]]:
        """Initialize professional licensing database (simulated)"""
        return {
            'dr.fraud': [
                ProfessionalLicense(
                    license_type='Medical Doctor',
                    license_number='MD-12345',
                    licensee_name='Dr. Fraud',
                    issue_date=datetime(2005, 7, 1),
                    expiration_date=datetime(2026, 7, 1),
                    status='suspended',
                    disciplinary_actions=[
                        {
                            'date': datetime(2023, 3, 15),
                            'action': 'Suspension - 2 years',
                            'reason': 'Overprescribing opioids, Medicare fraud'
                        }
                    ],
                    issuing_authority='State Medical Board',
                    specialty='Pain Management'
                ),
            ],
        }
    
    def _initialize_vital_records(self) -> Dict[str, Dict]:
        """Initialize vital records (marriage, divorce, death)"""
        return {
            'marriages': {
                'john.smith_mary.jones': MarriageRecord(
                    spouse1_name='John Smith',
                    spouse2_name='Mary Jones',
                    marriage_date=datetime(2010, 6, 15),
                    county='Maricopa',
                    state='AZ'
                ),
            },
            'divorces': {
                'witness.fake': DivorceRecord(
                    petitioner='Witness Fake',
                    respondent='Spouse Name',
                    filing_date=datetime(2024, 10, 1),  # Recent divorce (stress indicator)
                    finalization_date=datetime(2024, 11, 1),
                    county='Fairfield',
                    state='CT',
                    case_number='DR-2024-11111',
                    settlement_amount=50000.0
                ),
            },
            'deaths': {
                'target.deceased': DeathRecord(
                    deceased_name='Target Deceased',
                    death_date=datetime(2023, 5, 10),
                    age_at_death=65,
                    county='Los Angeles',
                    state='CA',
                    cause_of_death='Natural causes'
                ),
            },
        }
    
    def search_voter_records(self, full_name: str, state: Optional[str] = None) -> List[VoterRecord]:
        """
        Search voter registration records
        
        Args:
            full_name: Full legal name
            state: Optional state filter
        
        Returns:
            List of matching voter records
        """
        search_key = full_name.lower().replace(' ', '.')
        
        records = []
        if search_key in self.voter_database:
            record = self.voter_database[search_key]
            if not state or record.state == state:
                records.append(record)
        
        return records
    
    def search_property_records(self, owner_name: str, state: Optional[str] = None) -> List[PropertyRecord]:
        """
        Search property ownership records
        
        Args:
            owner_name: Property owner name
            state: Optional state filter
        
        Returns:
            List of owned properties
        """
        search_key = owner_name.lower().replace(' ', '.')
        
        properties = self.property_database.get(search_key, [])
        
        if state:
            properties = [p for p in properties if p.state == state]
        
        return properties
    
    def search_court_records(self, name: str, case_type: Optional[CaseType] = None) -> List[CourtCase]:
        """
        Search court case records
        
        Args:
            name: Person's name (plaintiff or defendant)
            case_type: Optional case type filter
        
        Returns:
            List of court cases
        """
        search_key = name.lower().replace(' ', '.')
        
        cases = self.court_database.get(search_key, [])
        
        if case_type:
            cases = [c for c in cases if c.case_type == case_type]
        
        return cases
    
    def search_business_records(self, owner_name: str) -> List[BusinessRecord]:
        """
        Search business registration records
        
        Args:
            owner_name: Business owner name
        
        Returns:
            List of registered businesses
        """
        search_key = owner_name.lower().replace(' ', '.')
        return self.business_database.get(search_key, [])
    
    def search_professional_licenses(self, name: str) -> List[ProfessionalLicense]:
        """
        Search professional licensing records
        
        Args:
            name: Licensee name
        
        Returns:
            List of professional licenses
        """
        # Normalize: remove periods, convert to lowercase, replace spaces with periods
        search_key = name.lower().replace('.', '').replace(' ', '.')
        return self.license_database.get(search_key, [])
    
    def verify_death(self, name: str) -> Optional[DeathRecord]:
        """
        Check if person is deceased
        
        Args:
            name: Person's name
        
        Returns:
            Death record if found, None otherwise
        """
        search_key = name.lower().replace(' ', '.')
        return self.vital_records['deaths'].get(search_key)
    
    def assess_financial_inconsistencies(self, name: str, claimed_income: float,
                                        occupation: str) -> Dict:
        """
        Detect financial inconsistencies (assets vs. income)
        
        Args:
            name: Person's name
            claimed_income: Annual income
            occupation: Job title
        
        Returns:
            Assessment with red flags
        """
        properties = self.search_property_records(name)
        businesses = self.search_business_records(name)
        
        # Calculate total assets
        total_property_value = sum([p.current_value for p in properties])
        total_business_revenue = sum([b.annual_revenue for b in businesses])
        
        assessment = {
            'total_property_value': total_property_value,
            'total_business_revenue': total_business_revenue,
            'claimed_income': claimed_income,
            'red_flags': []
        }
        
        # Police officer salary expectations
        if 'officer' in occupation.lower() or 'police' in occupation.lower():
            expected_income = 70000  # Average police salary
            
            if total_property_value > (expected_income * 10):
                assessment['red_flags'].append(
                    f"Property value ${total_property_value:,.0f} excessive for police salary (expected ~${expected_income * 3:,.0f})"
                )
            
            if total_property_value > 1000000:
                assessment['red_flags'].append("Million-dollar+ assets on public servant salary (corruption indicator)")
        
        # General income vs. assets
        if total_property_value > (claimed_income * 15):
            assessment['red_flags'].append(
                f"Assets ${total_property_value:,.0f} far exceed income ${claimed_income:,.0f} (15x ratio)"
            )
        
        return assessment
    
    def detect_false_flag_indicators(self, name: str, incident_date: datetime) -> List[str]:
        """
        Detect indicators suggesting fabricated witness/actor
        
        Args:
            name: Person's name
            incident_date: Date of incident
        
        Returns:
            List of false flag indicators
        """
        indicators = []
        
        # Check voter registration (recently registered = suspicious)
        voter_records = self.search_voter_records(name)
        if voter_records:
            registration = voter_records[0].registration_date
            days_before_incident = (incident_date - registration).days
            
            if days_before_incident <= 30:
                indicators.append(f"Voter registration {days_before_incident} days before incident (newly established identity)")
            
            if not voter_records[0].voting_history:
                indicators.append("No voting history despite being registered (inactive/fake identity)")
        else:
            indicators.append("No voter registration found (identity not verifiable)")
        
        # Check property records (no address = suspicious)
        properties = self.search_property_records(name)
        if not properties:
            indicators.append("No property ownership (transient/fabricated identity)")
        
        # Check court records (clean = possibly fabricated)
        court_cases = self.search_court_records(name)
        if not court_cases:
            # Actually normal for most people, but combined with other factors...
            pass
        
        # Check recent divorce (stress/coercion indicator)
        search_key = name.lower().replace(' ', '.')
        if search_key in self.vital_records['divorces']:
            divorce = self.vital_records['divorces'][search_key]
            if divorce.finalization_date:
                days_since_divorce = (incident_date - divorce.finalization_date).days
                if days_since_divorce < 60:
                    indicators.append(f"Recent divorce ({days_since_divorce} days ago) - potential coercion/stress factor")
        
        return indicators
    
    def investigate_target(self, name: str, 
                          include_businesses: bool = True,
                          include_licenses: bool = True) -> PublicRecordsProfile:
        """
        Comprehensive public records investigation
        
        Args:
            name: Target's full name
            include_businesses: Search business records
            include_licenses: Search professional licenses
        
        Returns:
            Complete public records profile
        """
        profile = PublicRecordsProfile(target_name=name)
        
        # Voter records
        profile.voter_records = self.search_voter_records(name)
        if profile.voter_records:
            profile.political_affiliation = profile.voter_records[0].party_affiliation
            profile.addresses.add(profile.voter_records[0].address)
        
        # Property records
        profile.property_records = self.search_property_records(name)
        for prop in profile.property_records:
            profile.addresses.add(prop.property_address)
            profile.total_assets_value += prop.current_value
        
        # Court records
        profile.court_cases = self.search_court_records(name)
        profile.criminal_history = any(
            c.case_type in [CaseType.CRIMINAL_FELONY, CaseType.CRIMINAL_MISDEMEANOR] 
            for c in profile.court_cases
        )
        
        # Business records
        if include_businesses:
            profile.business_records = self.search_business_records(name)
        
        # Professional licenses
        if include_licenses:
            profile.professional_licenses = self.search_professional_licenses(name)
        
        # Death verification
        death_record = self.verify_death(name)
        if death_record:
            profile.death_records = [death_record]
            profile.risk_indicators.append(f"DECEASED as of {death_record.death_date.strftime('%Y-%m-%d')}")
        
        # Risk assessment
        if profile.criminal_history:
            profile.risk_indicators.append("Criminal history detected")
        
        if profile.total_assets_value > 2000000:
            profile.risk_indicators.append(f"High net worth: ${profile.total_assets_value:,.0f}")
        
        # Operational assessment
        if profile.death_records:
            profile.operational_assessment = "DECEASED - Identity potentially being misused"
        elif profile.criminal_history:
            profile.operational_assessment = "Criminal background - Exercise caution"
        elif profile.total_assets_value > 1000000:
            profile.operational_assessment = f"High-value target - ${profile.total_assets_value:,.0f} in assets"
        elif not profile.voter_records and not profile.property_records:
            profile.operational_assessment = "Minimal public footprint - Possible OPSEC or fabricated identity"
        else:
            profile.operational_assessment = "Standard public records profile"
        
        return profile


def test_public_records():
    """Comprehensive test suite for public records module"""
    
    print("="*80)
    print("PUBLIC RECORDS INVESTIGATION MODULE - TEST SUITE")
    print("="*80)
    
    investigator = PublicRecordsInvestigator()
    
    # TEST 1: Voter registration search
    print("\nTEST 1: Voter Registration Search", end=" - ")
    voter_records = investigator.search_voter_records("John Smith", state="AZ")
    
    assert len(voter_records) == 1, f"Should find 1 record, found {len(voter_records)}"
    assert voter_records[0].party_affiliation == PoliticalParty.REPUBLICAN, "Should be Republican"
    assert len(voter_records[0].voting_history) >= 4, "Should have voting history"
    print("✓ PASSED")
    print(f"  - Name: {voter_records[0].full_name}")
    print(f"  - Party: {voter_records[0].party_affiliation.value}")
    print(f"  - Registered: {voter_records[0].registration_date.strftime('%Y-%m-%d')}")
    print(f"  - Voting history: {len(voter_records[0].voting_history)} elections")
    
    # TEST 2: Property records search
    print("\nTEST 2: Property Records Search", end=" - ")
    properties = investigator.search_property_records("John Smith")
    
    assert len(properties) >= 1, f"Should find property, found {len(properties)}"
    assert properties[0].current_value > properties[0].purchase_price, "Property should have appreciated"
    assert properties[0].mortgage_amount > 0, "Should have mortgage info"
    print("✓ PASSED")
    print(f"  - Address: {properties[0].property_address}")
    print(f"  - Purchase price: ${properties[0].purchase_price:,.0f}")
    print(f"  - Current value: ${properties[0].current_value:,.0f}")
    print(f"  - Appreciation: ${properties[0].current_value - properties[0].purchase_price:,.0f}")
    
    # TEST 3: Court records search
    print("\nTEST 3: Court Records Search (Criminal)", end=" - ")
    court_cases = investigator.search_court_records("Militia Member", case_type=CaseType.CRIMINAL_FELONY)
    
    assert len(court_cases) >= 1, f"Should find criminal case, found {len(court_cases)}"
    assert court_cases[0].case_type == CaseType.CRIMINAL_FELONY, "Should be felony"
    assert 'Seditious Conspiracy' in court_cases[0].charges, "Should include sedition charge"
    assert court_cases[0].status == CaseStatus.JUDGMENT, "Should have judgment"
    print("✓ PASSED")
    print(f"  - Case: {court_cases[0].case_number}")
    print(f"  - Charges: {', '.join(court_cases[0].charges)}")
    print(f"  - Disposition: {court_cases[0].disposition}")
    
    # TEST 4: Business records search
    print("\nTEST 4: Business Records Search (Militia Funding)", end=" - ")
    businesses = investigator.search_business_records("Militia Leader")
    
    assert len(businesses) >= 1, f"Should find business, found {len(businesses)}"
    assert businesses[0].annual_revenue >= 1000000, "Should have significant revenue"
    assert len(businesses[0].officers) >= 2, "Should have officers listed"
    print("✓ PASSED")
    print(f"  - Business: {businesses[0].business_name}")
    print(f"  - Type: {businesses[0].business_type}")
    print(f"  - Revenue: ${businesses[0].annual_revenue:,.0f}")
    print(f"  - Officers: {len(businesses[0].officers)}")
    
    # TEST 5: Professional license search (disciplinary action)
    print("\nTEST 5: Professional License Search (Disciplinary Action)", end=" - ")
    licenses = investigator.search_professional_licenses("Dr. Fraud")
    
    assert len(licenses) >= 1, f"Should find license, found {len(licenses)}"
    assert licenses[0].status == "suspended", f"Should be suspended, got {licenses[0].status}"
    assert len(licenses[0].disciplinary_actions) >= 1, "Should have disciplinary actions"
    print("✓ PASSED")
    print(f"  - License: {licenses[0].license_type}")
    print(f"  - Status: {licenses[0].status}")
    print(f"  - Discipline: {licenses[0].disciplinary_actions[0]['reason']}")
    
    # TEST 6: Financial inconsistency detection (corrupt officer)
    print("\nTEST 6: Financial Inconsistency Detection (Police Officer)", end=" - ")
    assessment = investigator.assess_financial_inconsistencies(
        "Officer Corrupt",
        claimed_income=70000,  # Police salary
        occupation="Police Officer"
    )
    
    assert len(assessment['red_flags']) >= 1, f"Should detect red flags, found {len(assessment['red_flags'])}"
    assert assessment['total_property_value'] > 2000000, "Should have excessive property value"
    assert any('excessive' in flag.lower() or 'corruption' in flag.lower() for flag in assessment['red_flags']), \
        "Should flag corruption indicators"
    print("✓ PASSED")
    print(f"  - Property value: ${assessment['total_property_value']:,.0f}")
    print(f"  - Claimed income: ${assessment['claimed_income']:,.0f}")
    print(f"  - Red flags: {len(assessment['red_flags'])}")
    for flag in assessment['red_flags']:
        print(f"    • {flag}")
    
    # TEST 7: False flag witness detection
    print("\nTEST 7: False Flag Witness Detection", end=" - ")
    incident_date = datetime(2024, 12, 1)
    indicators = investigator.detect_false_flag_indicators("David Wheeler", incident_date)
    
    assert len(indicators) >= 2, f"Should detect multiple indicators, found {len(indicators)}"
    assert any('voter registration' in ind.lower() for ind in indicators), "Should flag recent registration"
    assert any('voting history' in ind.lower() for ind in indicators), "Should flag no voting history"
    print("✓ PASSED")
    print(f"  - False flag indicators: {len(indicators)}")
    for ind in indicators:
        print(f"    • {ind}")
    
    # TEST 8: Comprehensive investigation
    print("\nTEST 8: Comprehensive Public Records Investigation", end=" - ")
    profile = investigator.investigate_target("John Smith", include_businesses=True, include_licenses=True)
    
    assert len(profile.voter_records) >= 1, "Should have voter records"
    assert len(profile.property_records) >= 1, "Should have property records"
    assert len(profile.addresses) >= 1, "Should collect addresses"
    assert profile.total_assets_value > 0, "Should calculate total assets"
    assert profile.political_affiliation == PoliticalParty.REPUBLICAN, "Should detect party affiliation"
    print("✓ PASSED")
    print(f"  - Addresses found: {len(profile.addresses)}")
    print(f"  - Total assets: ${profile.total_assets_value:,.0f}")
    print(f"  - Political party: {profile.political_affiliation.value if profile.political_affiliation else 'Unknown'}")
    print(f"  - Criminal history: {profile.criminal_history}")
    print(f"  - Assessment: {profile.operational_assessment}")
    
    print("\n" + "="*80)
    print("ALL TESTS PASSED ✓")
    print("="*80)


if __name__ == '__main__':
    test_public_records()
