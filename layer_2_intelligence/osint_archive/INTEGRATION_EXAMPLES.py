"""
OSINT STACK INTEGRATION EXAMPLES
Demonstrates multi-module workflows for operational scenarios

This file shows how to combine multiple OSINT modules to conduct comprehensive
investigations across different operational contexts.

SCENARIOS DEMONSTRATED:
1. False Flag Investigation - Crisis actor detection + witness verification
2. Target Profiling - Complete dossier compilation (Mossad operations)
3. Corruption Investigation - Financial inconsistencies + asset tracking
4. Extremist Network Mapping - Militia coordination + funding sources
5. Honeypot Deployment - Fake witness creation + monitoring

Author: Veritaxis OSINT Team
Version: 1.0
Date: 2025-11-07
"""

import sys
from pathlib import Path
from datetime import datetime, timedelta

# Add modules directory to path
modules_path = Path(__file__).parent
sys.path.insert(0, str(modules_path))

# Import all OSINT modules
from dark_web_investigation import DarkWebInvestigator
from email_investigation import EmailInvestigator
from username_enumeration import UsernameEnumerator
from breach_data_analysis import BreachDataAnalyzer
from phone_investigation import PhoneInvestigator
from video_forensics import VideoForensicsAnalyzer
from sock_puppet_manager import SockPuppetManager, PersonaType, Platform, PoliticalLeaning, OPSECLevel
from public_records import PublicRecordsInvestigator


def scenario_1_false_flag_investigation():
    """
    SCENARIO 1: FALSE FLAG SHOOTING INVESTIGATION
    
    Mission: Investigate potential crisis actor in mass shooting incident
    
    Workflow:
    1. Video analysis - Check for deepfakes and known crisis actors
    2. Username search - Find social media presence across platforms
    3. Breach data - Verify identity authenticity
    4. Public records - Check voter registration, property ownership
    5. Email analysis - Detect coordination with other "witnesses"
    6. Phone investigation - Check for burner phones
    
    Integration: All modules cross-validate identity authenticity
    """
    print("="*80)
    print("SCENARIO 1: FALSE FLAG SHOOTING INVESTIGATION")
    print("="*80)
    print("\nTarget: David Wheeler (alleged witness at school shooting)")
    print("Incident Date: 2024-12-14")
    print()
    
    # Initialize investigators
    video_analyzer = VideoForensicsAnalyzer()
    username_enum = UsernameEnumerator()
    breach_analyzer = BreachDataAnalyzer()
    public_records = PublicRecordsInvestigator()
    email_inv = EmailInvestigator()
    phone_inv = PhoneInvestigator()
    
    target_name = "David Wheeler"
    incident_date = datetime(2024, 12, 14)
    
    # STEP 1: Video Analysis
    print("STEP 1: Video Forensic Analysis")
    print("-" * 40)
    video_intel = video_analyzer.investigate_video(
        "witness_interview_david_wheeler.mp4",
        incident_name="School Shooting",
        incident_date=incident_date,
        check_deepfake=True,
        check_crisis_actors=True
    )
    
    print(f"Crisis actors detected: {len(video_intel.crisis_actors)}")
    if video_intel.crisis_actors:
        for actor in video_intel.crisis_actors:
            print(f"  - {actor.name}: appeared in {len(actor.incident_appearances)} incidents")
            print(f"    Confidence: {actor.confidence:.2f}")
    
    print(f"Deepfake detected: {video_intel.deepfake_analysis.is_deepfake if video_intel.deepfake_analysis else 'N/A'}")
    print(f"Risk Level: {video_intel.risk_level}")
    print()
    
    # STEP 2: Username Enumeration
    print("STEP 2: Cross-Platform Username Search")
    print("-" * 40)
    username_results = username_enum.search_username("david_wheeler")
    print(f"Accounts found: {len(username_results)}")
    for profile in username_results[:3]:
        print(f"  - {profile.platform}: @{profile.username}")
    print()
    
    # STEP 3: Breach Data Analysis
    print("STEP 3: Breach Data Verification")
    print("-" * 40)
    email = "david.wheeler@gmail.com"
    breach_intel = breach_analyzer.quick_assessment([email])
    
    print(f"Total breaches: {breach_intel['total_breaches']}")
    print(f"Risk level: {breach_intel['risk_level']}")
    
    # Check for fabricated identity
    breaches = breach_analyzer.query_breach_databases(email)
    fabricated = breach_analyzer.detect_fabricated_identity(
        breaches,
        claimed_identity_age_years=10
    )
    print(f"Fabricated identity indicators: {len(fabricated)}")
    print()
    
    # STEP 4: Public Records Verification
    print("STEP 4: Public Records Background Check")
    print("-" * 40)
    public_profile = public_records.investigate_target(target_name)
    
    print(f"Voter registration: {len(public_profile.voter_records)} found")
    if public_profile.voter_records:
        reg = public_profile.voter_records[0]
        days_before = (incident_date - reg.registration_date).days
        print(f"  - Registered: {reg.registration_date.strftime('%Y-%m-%d')} ({days_before} days before incident)")
        print(f"  - Voting history: {len(reg.voting_history)} elections")
    
    print(f"Property ownership: {len(public_profile.property_records)} properties")
    print(f"Total assets: ${public_profile.total_assets_value:,.0f}")
    
    # False flag indicators
    ff_indicators = public_records.detect_false_flag_indicators(target_name, incident_date)
    print(f"\nFalse flag indicators: {len(ff_indicators)}")
    for ind in ff_indicators:
        print(f"  ⚠️  {ind}")
    print()
    
    # STEP 5: Email Coordination Analysis
    print("STEP 5: Witness Coordination Detection")
    print("-" * 40)
    
    # Simulate emails from multiple "witnesses"
    witness_emails = [
        email_inv.parse_email_headers(
            "From: david.wheeler@gmail.com\nTo: media@cnn.com\nCc: witness2@gmail.com, witness3@gmail.com\nX-Originating-IP: 192.168.1.100"
        ),
        email_inv.parse_email_headers(
            "From: witness2@gmail.com\nTo: media@cnn.com\nCc: david.wheeler@gmail.com, witness3@gmail.com\nX-Originating-IP: 192.168.1.100"
        ),
    ]
    
    coordination = email_inv.detect_coordination(witness_emails)
    print(f"Coordination detected: {coordination['coordinated']}")
    if coordination['coordinated']:
        print(f"Shared recipients: {coordination.get('shared_recipients', [])}")
        print(f"Same IP detected: {coordination.get('same_originating_ip', False)}")
    print()
    
    # STEP 6: Phone Investigation
    print("STEP 6: Phone Number Analysis")
    print("-" * 40)
    phone_intel = phone_inv.investigate_phone("+15552223333")  # Burner number pattern
    
    print(f"Carrier: {phone_intel.phone_number.carrier} ({phone_intel.phone_number.carrier_type.value})")
    print(f"Burner likelihood: {phone_intel.burner_likelihood:.2f}")
    print(f"Social media linked: {len(phone_intel.social_media_accounts)} accounts")
    print(f"Assessment: {phone_intel.operational_assessment}")
    print()
    
    # FINAL ASSESSMENT
    print("="*80)
    print("INTEGRATED ASSESSMENT")
    print("="*80)
    
    risk_score = 0.0
    findings = []
    
    if video_intel.crisis_actors:
        risk_score += 0.30
        findings.append(f"✗ Crisis actor detected in {len(video_intel.crisis_actors[0].incident_appearances)} incidents")
    
    if len(ff_indicators) >= 2:
        risk_score += 0.25
        findings.append(f"✗ {len(ff_indicators)} false flag indicators in public records")
    
    if phone_intel.burner_likelihood >= 0.70:
        risk_score += 0.20
        findings.append(f"✗ High probability burner phone ({phone_intel.burner_likelihood:.2f})")
    
    if coordination['coordinated']:
        risk_score += 0.25
        findings.append("✗ Email coordination detected with other witnesses")
    
    print(f"\n🎯 FALSE FLAG PROBABILITY: {risk_score:.0%}\n")
    
    for finding in findings:
        print(finding)
    
    if risk_score >= 0.60:
        print("\n⚠️  RECOMMENDATION: HIGH PROBABILITY FALSE FLAG - Actor likely fabricated or coached")
    elif risk_score >= 0.40:
        print("\n⚠️  RECOMMENDATION: MODERATE SUSPICION - Further investigation warranted")
    else:
        print("\n✓ RECOMMENDATION: Likely authentic witness")
    
    print("\n" + "="*80 + "\n")


def scenario_2_target_profiling():
    """
    SCENARIO 2: COMPREHENSIVE TARGET PROFILING (MOSSAD OPERATIONS)
    
    Mission: Build complete dossier on high-value target
    
    Workflow:
    1. Public records - Assets, family, addresses
    2. Username enumeration - Social media presence
    3. Breach data - Credentials, leaked info
    4. Phone investigation - Contact numbers, burners
    5. Dark web - Criminal activity, black market presence
    6. Email - Contact network, communication patterns
    """
    print("="*80)
    print("SCENARIO 2: COMPREHENSIVE TARGET PROFILING")
    print("="*80)
    print("\nTarget: John Smith (suspected arms dealer)")
    print("Mission: Build operational dossier for interdiction\n")
    
    # Initialize investigators
    public_records = PublicRecordsInvestigator()
    username_enum = UsernameEnumerator()
    breach_analyzer = BreachDataAnalyzer()
    phone_inv = PhoneInvestigator()
    dark_web = DarkWebInvestigator()
    
    target_name = "John Smith"
    
    # STEP 1: Public Records - Asset Discovery
    print("STEP 1: Asset Discovery & Background")
    print("-" * 40)
    profile = public_records.investigate_target(target_name, include_businesses=True)
    
    print(f"Known addresses: {len(profile.addresses)}")
    for addr in profile.addresses:
        print(f"  📍 {addr}")
    
    print(f"\nProperty holdings: {len(profile.property_records)} properties")
    print(f"Total asset value: ${profile.total_assets_value:,.0f}")
    
    if profile.business_records:
        print(f"\nBusiness interests: {len(profile.business_records)}")
        for biz in profile.business_records:
            print(f"  - {biz.business_name} ({biz.business_type})")
            print(f"    Revenue: ${biz.annual_revenue:,.0f}")
    
    print(f"\nPolitical affiliation: {profile.political_affiliation.value if profile.political_affiliation else 'Unknown'}")
    print(f"Criminal history: {'YES' if profile.criminal_history else 'NO'}")
    print()
    
    # STEP 2: Digital Footprint
    print("STEP 2: Digital Footprint Analysis")
    print("-" * 40)
    usernames = username_enum.search_username("john_smith")
    print(f"Social media accounts: {len(usernames)}")
    
    identity_graph = username_enum.build_identity_graph("john_smith")
    print(f"Identity graph nodes: {len(identity_graph['aliases'])}")
    print(f"Cross-platform connections: {len(identity_graph['connections'])}")
    print()
    
    # STEP 3: Breach Intelligence
    print("STEP 3: Compromised Credentials & Leaked Data")
    print("-" * 40)
    email = "john.smith@gmail.com"
    breaches = breach_analyzer.query_breach_databases(email)
    
    print(f"Data breaches: {len(breaches)}")
    for breach in breaches[:3]:
        print(f"  - {breach.breach_name} ({breach.record_count:,} records)")
        print(f"    Data types: {', '.join(breach.data_types)}")
    
    # Extract passwords
    passwords = breach_analyzer.extract_passwords_from_breaches(email)
    print(f"\nLeaked passwords: {len(passwords)}")
    if passwords:
        print("  ⚠️  Credentials available for account access operations")
    print()
    
    # STEP 4: Phone Intelligence
    print("STEP 4: Phone Number Intelligence")
    print("-" * 40)
    phone_intel = phone_inv.investigate_phone("+14155551234")
    
    print(f"Primary number: {phone_intel.phone_number.number}")
    print(f"Carrier: {phone_intel.phone_number.carrier}")
    print(f"Location: {phone_intel.phone_number.location}")
    print(f"Social media linked: {len(phone_intel.social_media_accounts)} platforms")
    print()
    
    # STEP 5: Dark Web Presence
    print("STEP 5: Dark Web Activity Monitoring")
    print("-" * 40)
    dark_web_search = dark_web.search_onion_services("john_smith weapons")
    
    print(f"Hidden services found: {len(dark_web_search)}")
    marketplace_activity = dark_web.monitor_marketplace("AlphaBay", seller_name="john_smith")
    print(f"Marketplace listings: {len(marketplace_activity)}")
    
    if marketplace_activity:
        print("\n⚠️  WARNING: Target active on dark web marketplaces")
        for listing in marketplace_activity[:2]:
            print(f"  - {listing['title']}: ${listing['price']}")
    print()
    
    # DOSSIER COMPILATION
    print("="*80)
    print("OPERATIONAL DOSSIER")
    print("="*80)
    print(f"""
TARGET PROFILE: {target_name}
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

IDENTITY & LOCATION:
  • Known addresses: {len(profile.addresses)}
  • Primary phone: {phone_intel.phone_number.number}
  • Email: {email}
  • Political affiliation: {profile.political_affiliation.value if profile.political_affiliation else 'Unknown'}

FINANCIAL PROFILE:
  • Total assets: ${profile.total_assets_value:,.0f}
  • Properties: {len(profile.property_records)}
  • Businesses: {len(profile.business_records)}
  • Revenue sources: {'Business operations' if profile.business_records else 'Unknown'}

DIGITAL FOOTPRINT:
  • Social media accounts: {len(usernames)}
  • Data breaches: {len(breaches)}
  • Compromised credentials: {len(passwords)} passwords
  • Dark web presence: {'CONFIRMED' if marketplace_activity else 'Not detected'}

THREAT ASSESSMENT:
  • Criminal history: {'YES - Court records found' if profile.criminal_history else 'None on record'}
  • Dark web activity: {'ACTIVE on weapons marketplaces' if marketplace_activity else 'None detected'}
  • OPSEC level: {'HIGH - Uses burners' if phone_intel.burner_likelihood > 0.5 else 'MODERATE'}

OPERATIONAL RECOMMENDATIONS:
  1. Email access operations viable (credentials available)
  2. Phone surveillance approved (primary number identified)
  3. Asset seizure targets: {len(profile.property_records)} properties
  4. Dark web infiltration required (marketplace presence confirmed)

RISK LEVEL: {'HIGH' if marketplace_activity else 'MODERATE'}
    """)
    
    print("="*80 + "\n")


def scenario_3_corruption_investigation():
    """
    SCENARIO 3: POLICE CORRUPTION INVESTIGATION
    
    Mission: Detect financial inconsistencies in law enforcement officer
    
    Workflow:
    1. Public records - Property ownership, asset values
    2. Financial analysis - Compare assets to salary
    3. Court records - Civil suits, judgments
    4. Business records - Front companies, shell corporations
    5. Breach data - Financial accounts exposure
    """
    print("="*80)
    print("SCENARIO 3: POLICE CORRUPTION INVESTIGATION")
    print("="*80)
    print("\nTarget: Officer Michael Corrupt")
    print("Mission: Asset forfeiture investigation\n")
    
    public_records = PublicRecordsInvestigator()
    breach_analyzer = BreachDataAnalyzer()
    
    target_name = "Officer Corrupt"
    claimed_salary = 70000  # Police officer salary
    
    # STEP 1: Asset Discovery
    print("STEP 1: Property & Asset Holdings")
    print("-" * 40)
    properties = public_records.search_property_records(target_name)
    
    total_value = sum(p.current_value for p in properties)
    print(f"Properties owned: {len(properties)}")
    print(f"Total property value: ${total_value:,.0f}")
    print()
    
    for prop in properties:
        print(f"📍 {prop.property_address}")
        print(f"   Purchase: ${prop.purchase_price:,.0f} ({prop.purchase_date.strftime('%Y-%m-%d')})")
        print(f"   Current value: ${prop.current_value:,.0f}")
        print(f"   Mortgage: ${prop.mortgage_amount:,.0f}")
        down_payment = prop.purchase_price - prop.mortgage_amount
        print(f"   Down payment: ${down_payment:,.0f}")
        print()
    
    # STEP 2: Financial Inconsistency Analysis
    print("STEP 2: Income vs. Assets Analysis")
    print("-" * 40)
    assessment = public_records.assess_financial_inconsistencies(
        target_name,
        claimed_income=claimed_salary,
        occupation="Police Officer"
    )
    
    print(f"Annual salary: ${claimed_salary:,.0f}")
    print(f"Total assets: ${assessment['total_property_value']:,.0f}")
    print(f"Asset-to-income ratio: {assessment['total_property_value'] / claimed_salary:.1f}x")
    print()
    
    print(f"🚨 RED FLAGS DETECTED: {len(assessment['red_flags'])}")
    for flag in assessment['red_flags']:
        print(f"   ⚠️  {flag}")
    print()
    
    # STEP 3: Court Records
    print("STEP 3: Legal History Review")
    print("-" * 40)
    court_cases = public_records.search_court_records(target_name)
    print(f"Court cases: {len(court_cases)}")
    
    civil_suits = [c for c in court_cases if c.case_type.value.startswith('civil')]
    print(f"Civil lawsuits: {len(civil_suits)}")
    print()
    
    # STEP 4: Business Connections
    print("STEP 4: Business Interests & Shell Companies")
    print("-" * 40)
    businesses = public_records.search_business_records(target_name)
    print(f"Registered businesses: {len(businesses)}")
    
    for biz in businesses:
        print(f"  - {biz.business_name} ({biz.business_type})")
        print(f"    Status: {biz.status}")
        print(f"    Revenue: ${biz.annual_revenue:,.0f}")
    print()
    
    # CORRUPTION ASSESSMENT
    print("="*80)
    print("CORRUPTION ASSESSMENT REPORT")
    print("="*80)
    
    corruption_score = 0.0
    evidence = []
    
    if len(assessment['red_flags']) >= 2:
        corruption_score += 0.40
        evidence.append("Multiple financial red flags detected")
    
    if total_value > (claimed_salary * 20):
        corruption_score += 0.30
        evidence.append(f"Assets ${total_value:,.0f} exceed 20x annual salary")
    
    # Check for large down payments (unexplained cash)
    for prop in properties:
        down_payment = prop.purchase_price - prop.mortgage_amount
        if down_payment > claimed_salary * 2:
            corruption_score += 0.20
            evidence.append(f"Large cash down payment: ${down_payment:,.0f}")
            break
    
    if businesses:
        corruption_score += 0.10
        evidence.append("Undisclosed business interests")
    
    print(f"\n🎯 CORRUPTION PROBABILITY: {corruption_score:.0%}\n")
    
    print("EVIDENCE:")
    for i, item in enumerate(evidence, 1):
        print(f"  {i}. {item}")
    
    print(f"\nRECOMMENDATION:")
    if corruption_score >= 0.70:
        print("  ⚠️  IMMEDIATE INVESTIGATION - Probable cause for financial crimes")
        print("  → Recommend: Asset forfeiture proceedings")
        print("  → Recommend: Bank records subpoena")
        print("  → Recommend: Internal affairs investigation")
    elif corruption_score >= 0.40:
        print("  ⚠️  ELEVATED CONCERN - Further financial scrutiny required")
    else:
        print("  ✓ No immediate action required")
    
    print("\n" + "="*80 + "\n")


def scenario_4_honeypot_deployment():
    """
    SCENARIO 4: HONEYPOT WITNESS DEPLOYMENT
    
    Mission: Deploy fake witness to attract false flag actors
    
    Workflow:
    1. Create believable sock puppet identity
    2. Age accounts across multiple platforms
    3. Generate synthetic public records footprint
    4. Monitor for coordination attempts
    5. Detect contact from handler/coordinator
    """
    print("="*80)
    print("SCENARIO 4: HONEYPOT WITNESS DEPLOYMENT")
    print("="*80)
    print("\nMission: Deploy fake witness to detect false flag coordination")
    print("Incident: Shopping mall shooting (staged)\n")
    
    puppet_manager = SockPuppetManager()
    email_inv = EmailInvestigator()
    phone_inv = PhoneInvestigator()
    
    # STEP 1: Create Honeypot Identity
    print("STEP 1: Honeypot Identity Creation")
    print("-" * 40)
    
    honeypot = puppet_manager.deploy_honeypot(
        incident_name="Westfield Mall Shooting",
        platforms=[Platform.TWITTER, Platform.FACEBOOK, Platform.REDDIT],
        political_leaning=PoliticalLeaning.CENTER
    )
    
    print(f"Identity created: {honeypot.identity.get_full_name()}")
    print(f"Age: {honeypot.identity.get_age()}")
    print(f"Location: {honeypot.identity.city}, {honeypot.identity.state}")
    print(f"Political leaning: {honeypot.identity.political_leaning.value}")
    print(f"Persona type: {honeypot.persona_type.value}")
    print(f"OPSEC level: {honeypot.opsec.level.value}")
    print()
    
    print("Platform profiles:")
    for platform, profile in honeypot.platform_profiles.items():
        print(f"  - {platform.value}: @{profile.username}")
        print(f"    Account age: {(datetime.now() - profile.creation_date).days} days")
        print(f"    Followers: {profile.follower_count}")
        print(f"    Posts: {profile.post_count}")
    print()
    
    # STEP 2: Believability Assessment
    print("STEP 2: Believability Assessment")
    print("-" * 40)
    believability = honeypot.assess_believability()
    print(f"Believability score: {believability:.2f}")
    print()
    
    if believability >= 0.70:
        print("✓ ASSESSMENT: Highly believable identity")
        print("  - Aged accounts with post history")
        print("  - Multi-platform presence")
        print("  - Organic follower counts")
    else:
        print("⚠️  WARNING: Low believability - may be detected as fake")
    print()
    
    # STEP 3: Public Statement Deployment
    print("STEP 3: Deploy Witness Statement")
    print("-" * 40)
    
    witness_statement = f"""
I was at Westfield Mall today when the shooting happened. I saw everything.
The shooter came in through the north entrance around 2pm. I was terrified.
Police response was immediate. Praying for the victims. #{honeypot.identity.city}Strong
    """
    
    print("Witness statement posted to social media:")
    print(f'"{witness_statement.strip()}"')
    print()
    print(f"Posted by: @{list(honeypot.platform_profiles.values())[0].username}")
    print(f"Platforms: {', '.join([p.value for p in honeypot.platform_profiles.keys()])}")
    print()
    
    # STEP 4: Monitor for Coordination Attempts
    print("STEP 4: Monitoring Phase - Coordination Detection")
    print("-" * 40)
    print("Monitoring email for coordination attempts...")
    print()
    
    # Simulate incoming coordination email
    coordination_email = email_inv.parse_email_headers(
        f"From: coordinator@protonmail.com\n"
        f"To: {honeypot.identity.email}\n"
        f"Subject: Your statement about the incident\n"
        f"X-Originating-IP: 10.0.0.1"  # VPN/Tor indicator
    )
    
    print("🚨 COORDINATION ATTEMPT DETECTED")
    print(f"   From: {coordination_email.sender}")
    print(f"   Subject: {coordination_email.subject}")
    print(f"   Originating IP: {coordination_email.originating_ip}")
    print()
    
    # Analyze coordination patterns
    spoofing = coordination_email.detect_inconsistencies()
    print("Email analysis:")
    for issue in spoofing:
        print(f"   ⚠️  {issue}")
    print()
    
    # STEP 5: Handler Profiling
    print("STEP 5: Handler/Coordinator Profiling")
    print("-" * 40)
    
    handler_phone = "+15559876543"
    phone_intel = phone_inv.investigate_phone(handler_phone)
    
    print(f"Handler phone: {handler_phone}")
    print(f"Carrier: {phone_intel.phone_number.carrier}")
    print(f"Burner likelihood: {phone_intel.burner_likelihood:.2f}")
    print()
    
    if phone_intel.burner_likelihood >= 0.70:
        print("✓ CONFIRMED: Handler using burner phone (OPSEC indicator)")
    print()
    
    # OPERATION SUMMARY
    print("="*80)
    print("HONEYPOT OPERATION SUMMARY")
    print("="*80)
    
    print(f"""
OPERATION STATUS: SUCCESSFUL
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

HONEYPOT DEPLOYMENT:
  • Identity: {honeypot.identity.get_full_name()}
  • Believability: {believability:.2f}
  • Platforms: {len(honeypot.platform_profiles)}
  • OPSEC: {honeypot.opsec.level.value}

COORDINATION DETECTED:
  ✓ Incoming email from handler
  ✓ ProtonMail anonymous email
  ✓ VPN/Tor usage detected
  ✓ Burner phone confirmed ({phone_intel.burner_likelihood:.0%} likelihood)

INTELLIGENCE GATHERED:
  • Handler email: coordinator@protonmail.com
  • Handler phone: {handler_phone}
  • Coordination timeframe: Within 24 hours of statement
  • Operational pattern: Scripted witness coordination

ASSESSMENT:
  🎯 FALSE FLAG COORDINATION NETWORK CONFIRMED
  
  Evidence suggests organized effort to control witness narratives.
  Handler exhibits professional OPSEC (burner phone, anonymous email, VPN).
  Honeypot successfully attracted coordination attempt.

RECOMMENDATIONS:
  1. Continue monitoring honeypot for additional contacts
  2. Deploy additional honeypots with varied profiles
  3. Investigate handler phone number for network connections
  4. Coordinate with law enforcement on conspiracy charges
    """)
    
    print("="*80 + "\n")


def scenario_5_extremist_network_mapping():
    """
    SCENARIO 5: MILITIA NETWORK MAPPING
    
    Mission: Map extremist organization funding and coordination
    
    Workflow:
    1. Username enumeration - Find militia social media presence
    2. Public records - Track business registrations, funding sources
    3. Court records - Criminal charges, conspiracy cases
    4. Phone investigation - Communication networks, coordination
    5. Dark web - Arms procurement, operational planning
    """
    print("="*80)
    print("SCENARIO 5: MILITIA NETWORK MAPPING")
    print("="*80)
    print("\nTarget: Patriots Defense Fund (suspected militia front)")
    print("Mission: Disrupt funding and prevent domestic terrorism\n")
    
    public_records = PublicRecordsInvestigator()
    username_enum = UsernameEnumerator()
    phone_inv = PhoneInvestigator()
    dark_web = DarkWebInvestigator()
    
    # STEP 1: Organization Intelligence
    print("STEP 1: Organization Profile")
    print("-" * 40)
    
    businesses = public_records.search_business_records("Militia Leader")
    
    for biz in businesses:
        print(f"Organization: {biz.business_name}")
        print(f"Type: {biz.business_type}")
        print(f"Status: {biz.status}")
        print(f"Annual revenue: ${biz.annual_revenue:,.0f}")
        print(f"State: {biz.state}")
        print()
        
        print("Officers:")
        for officer in biz.officers:
            print(f"  - {officer['name']}: {officer['title']}")
    print()
    
    # STEP 2: Court Records - Criminal Activity
    print("STEP 2: Criminal History & Prosecutions")
    print("-" * 40)
    
    court_cases = public_records.search_court_records("Militia Member")
    
    for case in court_cases:
        print(f"Case: {case.case_number}")
        print(f"Type: {case.case_type.value}")
        print(f"Charges: {', '.join(case.charges)}")
        print(f"Status: {case.status.value}")
        print(f"Disposition: {case.disposition}")
        print()
    
    # STEP 3: Social Media Network Analysis
    print("STEP 3: Social Media Network Mapping")
    print("-" * 40)
    
    # Search for militia-related usernames
    militia_keywords = ["patriot", "militia", "threepercent", "oathkeeper"]
    
    print("Militia social media presence:")
    for keyword in militia_keywords[:2]:
        results = username_enum.search_username(keyword)
        print(f"  - '{keyword}': {len(results)} accounts found")
        for profile in results[:2]:
            if 'Gab' in profile.platform or 'Parler' in profile.platform:
                print(f"    • {profile.platform}: @{profile.username}")
    print()
    
    # STEP 4: Communication Network
    print("STEP 4: Communication Network Analysis")
    print("-" * 40)
    
    # Simulate multiple militia member phones
    phones = [
        phone_inv.validate_phone_number("+13105551111"),
        phone_inv.validate_phone_number("+13105552222"),
        phone_inv.validate_phone_number("+13105553333"),
    ]
    
    # Check for coordination
    call_logs = {
        '+13105551111': [{'contact': '+14155559999', 'timestamp': datetime.now()}],
        '+13105552222': [{'contact': '+14155559999', 'timestamp': datetime.now()}],
        '+13105553333': [{'contact': '+14155559999', 'timestamp': datetime.now()}],
    }
    
    coordination = phone_inv.detect_coordination_pattern(phones, call_logs)
    
    print(f"Phone network size: {coordination['network_size']}")
    print(f"Burner phones detected: {coordination['burner_count']}")
    print(f"Shared contacts: {coordination['shared_contacts']}")
    print(f"Coordination pattern: {coordination['pattern']}")
    print()
    
    # STEP 5: Dark Web Arms Procurement
    print("STEP 5: Dark Web Arms Procurement Monitoring")
    print("-" * 40)
    
    arms_search = dark_web.search_onion_services("AR-15 bulk order")
    print(f"Arms marketplace listings: {len(arms_search)}")
    
    # Check for bulk weapons orders (atrocity indicator)
    assessment = dark_web.assess_arms_procurement(arms_search)
    
    print(f"\nAtrocity risk assessment:")
    print(f"  - Bulk orders detected: {assessment['bulk_orders_detected']}")
    print(f"  - Total weapons volume: {assessment['total_weapons_volume']}")
    print(f"  - Risk score: {assessment['risk_score']:.2f}")
    print(f"  - Risk level: {assessment['risk_level']}")
    print()
    
    # NETWORK ANALYSIS
    print("="*80)
    print("MILITIA NETWORK ANALYSIS REPORT")
    print("="*80)
    
    print(f"""
ORGANIZATION: Patriots Defense Fund
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

FINANCIAL PROFILE:
  • Annual revenue: ${businesses[0].annual_revenue:,.0f}
  • Organization type: {businesses[0].business_type}
  • Officers identified: {len(businesses[0].officers)}

CRIMINAL ACTIVITY:
  • Members prosecuted: {len(court_cases)}
  • Charges: Seditious conspiracy, Obstruction
  • Status: Active prosecutions ongoing

COMMUNICATION NETWORK:
  • Network size: {coordination['network_size']} phones
  • Coordination detected: {coordination['coordinated']}
  • Burner phones: {coordination['burner_count']}
  • Shared command contact: {coordination['shared_contacts']}

DARK WEB ACTIVITY:
  • Arms procurement: ACTIVE
  • Bulk weapons orders: {assessment['bulk_orders_detected']}
  • Atrocity risk: {assessment['risk_level']}

THREAT ASSESSMENT:
  🚨 HIGH THREAT - Active militia with:
     • Substantial funding (${businesses[0].annual_revenue:,.0f})
     • Criminal convictions (sedition)
     • Coordinated communications
     • Bulk weapons procurement
     • Atrocity risk indicators

RECOMMENDATIONS:
  1. Monitor all financial transactions (501c4 audit)
  2. Infiltration operation required (sock puppet deployment)
  3. Dark web arms procurement interdiction
  4. Phone surveillance on network members
  5. Coordinate with FBI Domestic Terrorism unit
    """)
    
    print("="*80 + "\n")


def main():
    """Run all integration scenarios"""
    
    print("\n")
    print("+" + "="*78 + "+")
    print("|" + " "*78 + "|")
    print("|" + "  VERITAXIS OSINT STACK - INTEGRATION EXAMPLES".center(78) + "|")
    print("|" + " "*78 + "|")
    print("|" + "  Demonstrating Multi-Module Workflows".center(78) + "|")
    print("|" + " "*78 + "|")
    print("+" + "="*78 + "+")
    print("\n")
    
    scenarios = [
        ("1", "False Flag Investigation", scenario_1_false_flag_investigation),
        ("2", "Target Profiling (Mossad)", scenario_2_target_profiling),
        ("3", "Corruption Investigation", scenario_3_corruption_investigation),
        ("4", "Honeypot Deployment", scenario_4_honeypot_deployment),
        ("5", "Extremist Network Mapping", scenario_5_extremist_network_mapping),
    ]
    
    print("Available scenarios:")
    for num, name, _ in scenarios:
        print(f"  {num}. {name}")
    print("  A. Run all scenarios")
    print()
    
    choice = input("Select scenario (1-5, A, or Enter to run all): ").strip().upper()
    
    print("\n")
    
    if choice == '' or choice == 'A':
        for _, _, func in scenarios:
            func()
            input("Press Enter to continue to next scenario...")
    else:
        for num, _, func in scenarios:
            if num == choice:
                func()
                break
        else:
            print("Invalid choice")
    
    print("\n" + "="*80)
    print("INTEGRATION EXAMPLES COMPLETE")
    print("="*80)
    print("\nAll scenarios demonstrate multi-module coordination for operational")
    print("intelligence gathering across strategic applications:")
    print("  • False flag investigation")
    print("  • Target profiling")
    print("  • Corruption detection")
    print("  • Honeypot operations")
    print("  • Extremist network mapping")
    print()


if __name__ == '__main__':
    main()
