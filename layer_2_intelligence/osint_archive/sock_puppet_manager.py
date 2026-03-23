"""
SOCK PUPPET MANAGER MODULE
Part of Veritaxis OSINT Stack - Tier 2 Module

STRATEGIC PURPOSE:
Comprehensive fake identity creation and persona management for undercover operations,
infiltration, honeypot deployment, and OPSEC-hardened social engineering.

OPERATIONAL APPLICATIONS:
1. MOSSAD OPERATIONS: Deep cover identity creation, long-term persona aging, target infiltration
2. FALSE FLAG INVESTIGATION: Honeypot deployment, agent provocateur detection, false witness creation
3. POLICE LEGITIMACY: Undercover profiles, online sting operations, extremist infiltration
4. PARTISAN RADICALIZATION: Militia network infiltration, recruitment monitoring, insider intelligence
5. HUMANITARIAN LAW WEAPONIZATION: NGO infiltration, activist network monitoring

INTEGRATION POINTS:
- Username Enumeration: Generate realistic usernames for sock puppet accounts
- Breach Data Analysis: Use leaked credentials to bootstrap believable identities
- Email Investigation: Create email infrastructure for sock puppets
- Phone Investigation: Burner phone integration, VOIP number generation
- Dark Web Investigation: Establish dark web personas for marketplace infiltration

CAPABILITIES:
1. Identity Generation: Realistic names, birthdates, addresses, employment history
2. Persona Development: Interests, political views, social connections, posting patterns
3. Profile Aging: Gradual account buildup, organic growth simulation, backdating content
4. Platform-Specific Tactics: Facebook, Twitter, Gab, Parler, Telegram, Reddit customization
5. OPSEC Management: VPN rotation, browser fingerprint masking, timezone consistency
6. Content Generation: Automated posting, engagement simulation, comment templates
7. Network Building: Friend/follower acquisition, community infiltration, trust building
8. Honeypot Deployment: Fake witness accounts, agent provocateur profiles, informant traps

SECURITY FEATURES:
- VPN rotation per platform
- Browser fingerprint randomization
- Burner email/phone integration
- Metadata scrubbing
- Timezone consistency enforcement
- Activity pattern randomization

SIMULATION NOTE:
This module generates fake identities for OSINT operations. All personas are fictional.
Use responsibly and in compliance with applicable laws and platform ToS.

Author: Veritaxis OSINT Team
Version: 1.0
Date: 2025-11-06
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional, Set
from enum import Enum
from datetime import datetime, timedelta
import random
import hashlib


class Platform(Enum):
    """Social media and communication platforms"""
    FACEBOOK = "facebook"
    TWITTER = "twitter"
    INSTAGRAM = "instagram"
    REDDIT = "reddit"
    LINKEDIN = "linkedin"
    GAB = "gab"
    PARLER = "parler"
    TELEGRAM = "telegram"
    SIGNAL = "signal"
    DISCORD = "discord"
    YOUTUBE = "youtube"
    TIKTOK = "tiktok"
    TRUTH_SOCIAL = "truth_social"
    MASTODON = "mastodon"


class PersonaType(Enum):
    """Operational purpose of sock puppet"""
    HONEYPOT = "honeypot"  # Fake witness, target for false flag actors
    INFILTRATOR = "infiltrator"  # Deep cover in extremist groups
    AGENT_PROVOCATEUR = "agent_provocateur"  # Incite illegal activity for exposure
    INTELLIGENCE_GATHERER = "intelligence_gatherer"  # Passive monitoring
    INFLUENCER = "influencer"  # Shape narratives, spread counter-propaganda
    DECOY = "decoy"  # Distraction, draw out adversaries


class PoliticalLeaning(Enum):
    """Political alignment for persona"""
    FAR_LEFT = "far_left"
    LEFT = "left"
    CENTER_LEFT = "center_left"
    CENTER = "center"
    CENTER_RIGHT = "center_right"
    RIGHT = "right"
    FAR_RIGHT = "far_right"
    LIBERTARIAN = "libertarian"
    APOLITICAL = "apolitical"


class OPSECLevel(Enum):
    """Operational security rigor"""
    MINIMAL = "minimal"  # Basic pseudonym, same IP
    MODERATE = "moderate"  # VPN, separate email
    HIGH = "high"  # VPN rotation, burner phone, browser fingerprint masking
    MAXIMUM = "maximum"  # Tor, air-gapped device, complete identity lifecycle


@dataclass
class Identity:
    """Core fake identity details"""
    first_name: str
    last_name: str
    birth_date: datetime
    gender: str
    nationality: str = "US"
    city: str = ""
    state: str = ""
    postal_code: str = ""
    phone_number: str = ""  # From phone_investigation module (burner)
    email: str = ""
    employment: str = ""
    education: str = ""
    interests: List[str] = field(default_factory=list)
    political_leaning: PoliticalLeaning = PoliticalLeaning.CENTER
    
    def get_full_name(self) -> str:
        return f"{self.first_name} {self.last_name}"
    
    def get_age(self) -> int:
        return (datetime.now() - self.birth_date).days // 365


@dataclass
class PlatformProfile:
    """Account profile for specific platform"""
    platform: Platform
    username: str
    display_name: str
    bio: str = ""
    avatar_url: str = ""
    banner_url: str = ""
    creation_date: datetime = field(default_factory=datetime.now)
    follower_count: int = 0
    following_count: int = 0
    post_count: int = 0
    verification_status: bool = False
    profile_url: str = ""
    activity_pattern: Dict = field(default_factory=dict)  # posting frequency, times
    last_post_date: Optional[datetime] = None


@dataclass
class PostingPattern:
    """Organic posting behavior simulation"""
    posts_per_day: float = 2.0  # Average posts per day
    peak_hours: List[int] = field(default_factory=lambda: [9, 12, 18, 21])  # Active hours
    timezone: str = "America/New_York"
    content_themes: List[str] = field(default_factory=list)
    engagement_rate: float = 0.05  # % of followers who engage
    reply_probability: float = 0.30  # Chance of replying to comments


@dataclass
class OPSECConfiguration:
    """Operational security settings"""
    level: OPSECLevel
    vpn_provider: str = ""
    vpn_exit_country: str = "US"
    browser_fingerprint: Dict = field(default_factory=dict)
    user_agent: str = ""
    timezone_mask: str = "America/New_York"
    language: str = "en-US"
    burner_phone_enabled: bool = False
    metadata_scrubbing: bool = True
    activity_randomization: bool = True


@dataclass
class SockPuppet:
    """Complete sock puppet persona"""
    puppet_id: str
    identity: Identity
    persona_type: PersonaType
    platform_profiles: Dict[Platform, PlatformProfile] = field(default_factory=dict)
    posting_pattern: PostingPattern = field(default_factory=PostingPattern)
    opsec: OPSECConfiguration = field(default_factory=lambda: OPSECConfiguration(level=OPSECLevel.MODERATE))
    creation_date: datetime = field(default_factory=datetime.now)
    operational_notes: str = ""
    mission_objective: str = ""
    infiltration_targets: List[str] = field(default_factory=list)  # Groups/accounts to infiltrate
    intelligence_gathered: List[Dict] = field(default_factory=list)
    cover_story: str = ""
    
    def assess_believability(self) -> float:
        """Calculate how believable/realistic this persona is"""
        score = 0.0
        
        # Age of accounts (older = more believable)
        avg_account_age = sum([
            (datetime.now() - profile.creation_date).days 
            for profile in self.platform_profiles.values()
        ]) / max(len(self.platform_profiles), 1)
        
        if avg_account_age > 365:
            score += 0.25
        elif avg_account_age > 180:
            score += 0.15
        
        # Multiple platforms (cross-platform presence = real person)
        if len(self.platform_profiles) >= 3:
            score += 0.20
        elif len(self.platform_profiles) >= 2:
            score += 0.10
        
        # Posting history (regular activity = organic)
        total_posts = sum([p.post_count for p in self.platform_profiles.values()])
        if total_posts >= 100:
            score += 0.20
        elif total_posts >= 50:
            score += 0.10
        
        # Followers/engagement (social proof)
        total_followers = sum([p.follower_count for p in self.platform_profiles.values()])
        if total_followers >= 500:
            score += 0.20
        elif total_followers >= 100:
            score += 0.10
        
        # Complete profile (bio, avatar, etc.)
        complete_profiles = sum([
            1 for p in self.platform_profiles.values() 
            if p.bio and p.avatar_url
        ])
        if complete_profiles == len(self.platform_profiles):
            score += 0.15
        
        return min(score, 1.0)


class SockPuppetManager:
    """Main sock puppet creation and management system"""
    
    def __init__(self):
        self.name_database = self._initialize_names()
        self.username_patterns = self._initialize_username_patterns()
        self.bio_templates = self._initialize_bio_templates()
        self.interest_categories = self._initialize_interests()
        self.puppet_registry: Dict[str, SockPuppet] = {}
    
    def _initialize_names(self) -> Dict:
        """Initialize realistic name database"""
        return {
            'male_first': ['James', 'John', 'Robert', 'Michael', 'William', 'David', 'Richard', 'Joseph', 'Thomas', 'Charles'],
            'female_first': ['Mary', 'Patricia', 'Jennifer', 'Linda', 'Elizabeth', 'Barbara', 'Susan', 'Jessica', 'Sarah', 'Karen'],
            'last': ['Smith', 'Johnson', 'Williams', 'Brown', 'Jones', 'Garcia', 'Miller', 'Davis', 'Rodriguez', 'Martinez',
                    'Anderson', 'Taylor', 'Thomas', 'Moore', 'Jackson', 'Martin', 'Lee', 'Thompson', 'White', 'Harris']
        }
    
    def _initialize_username_patterns(self) -> List[str]:
        """Username generation patterns"""
        return [
            '{first}{last}',
            '{first}_{last}',
            '{first}.{last}',
            '{first}{last}{year}',
            '{first}_{number}',
            '{last}{first}',
            '{adjective}_{noun}',
            '{first}{number}'
        ]
    
    def _initialize_bio_templates(self) -> Dict[PoliticalLeaning, List[str]]:
        """Bio templates by political leaning"""
        return {
            PoliticalLeaning.FAR_RIGHT: [
                "Proud American patriot 🇺🇸 | Family values | 2A supporter | MAGA",
                "Constitutional conservative | God, family, country | Don't tread on me 🐍",
                "America First 🇺🇸 | Veteran | Defend the Republic | #MAGA",
            ],
            PoliticalLeaning.FAR_LEFT: [
                "Democratic socialist ✊ | BLM | ACAB | Eat the rich",
                "Antifascist | Climate justice | Housing is a human right 🏠",
                "Abolish ICE | Defund police | Universal healthcare | #Resistance",
            ],
            PoliticalLeaning.CENTER: [
                "Parent of 2 | Coffee addict ☕ | Moderate views | Just trying to make sense of it all",
                "Small business owner | Independent voter | Dog lover 🐕",
                "Teacher | Reader | Hiker | Politics is complicated",
            ],
            PoliticalLeaning.LIBERTARIAN: [
                "Libertarian | Individual freedom | Small government | Don't tread on me 🐍",
                "Free markets, free people | Taxation is theft | Live and let live",
            ],
        }
    
    def _initialize_interests(self) -> Dict[str, List[str]]:
        """Interest categories for persona depth"""
        return {
            'sports': ['football', 'baseball', 'basketball', 'soccer', 'hockey', 'MMA'],
            'hobbies': ['fishing', 'hunting', 'hiking', 'camping', 'photography', 'cooking', 'gardening'],
            'entertainment': ['movies', 'TV shows', 'music', 'gaming', 'reading'],
            'political': ['politics', 'current events', 'history', 'economics'],
            'family': ['parenting', 'family time', 'kids activities'],
            'professional': ['business', 'entrepreneurship', 'investing', 'technology'],
        }
    
    def generate_identity(self, gender: str = "random", 
                         age_range: tuple = (25, 55),
                         political_leaning: Optional[PoliticalLeaning] = None) -> Identity:
        """
        Generate realistic fake identity
        
        Args:
            gender: 'male', 'female', or 'random'
            age_range: (min_age, max_age)
            political_leaning: Political alignment
        
        Returns:
            Identity object
        """
        # Gender selection
        if gender == "random":
            gender = random.choice(['male', 'female'])
        
        # Name selection
        first_name = random.choice(self.name_database[f'{gender}_first'])
        last_name = random.choice(self.name_database['last'])
        
        # Birth date (for specified age range)
        age = random.randint(age_range[0], age_range[1])
        birth_year = datetime.now().year - age
        birth_date = datetime(birth_year, random.randint(1, 12), random.randint(1, 28))
        
        # Location (US cities)
        cities = [
            ('New York', 'NY', '10001'),
            ('Los Angeles', 'CA', '90001'),
            ('Chicago', 'IL', '60601'),
            ('Houston', 'TX', '77001'),
            ('Phoenix', 'AZ', '85001'),
            ('Philadelphia', 'PA', '19019'),
            ('San Antonio', 'TX', '78201'),
            ('Dallas', 'TX', '75201'),
        ]
        city, state, postal = random.choice(cities)
        
        # Political leaning
        if not political_leaning:
            political_leaning = random.choice(list(PoliticalLeaning))
        
        # Interests (3-5 random)
        all_interests = []
        for category in self.interest_categories.values():
            all_interests.extend(category)
        interests = random.sample(all_interests, k=random.randint(3, 5))
        
        # Employment/education
        jobs = ['Teacher', 'Sales', 'Manager', 'Engineer', 'Nurse', 'Veteran', 'Retired', 'Small business owner']
        employment = random.choice(jobs)
        
        # Email (will be generated separately)
        email = f"{first_name.lower()}.{last_name.lower()}@gmail.com"
        
        return Identity(
            first_name=first_name,
            last_name=last_name,
            birth_date=birth_date,
            gender=gender,
            city=city,
            state=state,
            postal_code=postal,
            email=email,
            employment=employment,
            interests=interests,
            political_leaning=political_leaning
        )
    
    def generate_username(self, identity: Identity, platform: Platform) -> str:
        """
        Generate platform-appropriate username
        
        Args:
            identity: Identity object
            platform: Target platform
        
        Returns:
            Username string
        """
        pattern = random.choice(self.username_patterns)
        
        # Variable substitution
        username = pattern.format(
            first=identity.first_name.lower(),
            last=identity.last_name.lower(),
            year=str(identity.birth_date.year)[-2:],
            number=random.randint(1, 999),
            adjective=random.choice(['cool', 'real', 'actual', 'the']),
            noun=random.choice(['patriot', 'american', 'citizen', 'voter'])
        )
        
        # Platform-specific adjustments
        if platform == Platform.TWITTER:
            username = f"@{username}"
        elif platform == Platform.REDDIT:
            username = f"u/{username}"
        
        return username
    
    def generate_bio(self, identity: Identity, platform: Platform) -> str:
        """
        Generate platform bio/description
        
        Args:
            identity: Identity object
            platform: Target platform
        
        Returns:
            Bio text
        """
        # Get template for political leaning
        templates = self.bio_templates.get(identity.political_leaning, 
                                           self.bio_templates[PoliticalLeaning.CENTER])
        bio = random.choice(templates)
        
        # Add location for some platforms
        if platform in [Platform.TWITTER, Platform.FACEBOOK]:
            bio += f" | {identity.city}, {identity.state}"
        
        return bio
    
    def age_account(self, profile: PlatformProfile, 
                   months_old: int = 12,
                   posts_per_month: int = 10) -> PlatformProfile:
        """
        Simulate account aging with gradual buildup
        
        Args:
            profile: Platform profile to age
            months_old: How many months to backdate
            posts_per_month: Average posts per month
        
        Returns:
            Aged profile with post history
        """
        # Backdate creation
        profile.creation_date = datetime.now() - timedelta(days=months_old * 30)
        
        # Simulate post accumulation
        profile.post_count = months_old * posts_per_month
        
        # Simulate follower growth (starts slow, builds over time)
        # Month 1-3: 10-50 followers
        # Month 4-6: 50-100
        # Month 7-12: 100-500
        if months_old <= 3:
            profile.follower_count = random.randint(10, 50)
        elif months_old <= 6:
            profile.follower_count = random.randint(50, 100)
        else:
            profile.follower_count = random.randint(100, 500)
        
        # Following count (typically higher than followers for new accounts)
        profile.following_count = int(profile.follower_count * random.uniform(1.2, 2.5))
        
        # Last post (within last week)
        profile.last_post_date = datetime.now() - timedelta(days=random.randint(1, 7))
        
        return profile
    
    def create_platform_profile(self, identity: Identity, 
                                platform: Platform,
                                age_months: int = 0) -> PlatformProfile:
        """
        Create profile for specific platform
        
        Args:
            identity: Base identity
            platform: Platform to create profile for
            age_months: How old to make the account
        
        Returns:
            Complete platform profile
        """
        username = self.generate_username(identity, platform)
        bio = self.generate_bio(identity, platform)
        
        profile = PlatformProfile(
            platform=platform,
            username=username,
            display_name=identity.get_full_name(),
            bio=bio,
            avatar_url=f"https://avatar.placeholder/{username}",
            profile_url=f"https://{platform.value}.com/{username}"
        )
        
        # Age the account if specified
        if age_months > 0:
            profile = self.age_account(profile, months_old=age_months)
        
        return profile
    
    def create_sock_puppet(self, persona_type: PersonaType,
                          platforms: List[Platform],
                          political_leaning: Optional[PoliticalLeaning] = None,
                          opsec_level: OPSECLevel = OPSECLevel.MODERATE,
                          age_accounts: bool = True,
                          mission_objective: str = "") -> SockPuppet:
        """
        Create complete sock puppet persona
        
        Args:
            persona_type: Operational purpose
            platforms: Platforms to create profiles on
            political_leaning: Political alignment
            opsec_level: Security rigor level
            age_accounts: Whether to backdate accounts (recommended)
            mission_objective: Operational goal
        
        Returns:
            Complete SockPuppet
        """
        # Generate base identity
        identity = self.generate_identity(political_leaning=political_leaning)
        
        # Create puppet ID
        puppet_id = hashlib.md5(f"{identity.get_full_name()}{datetime.now()}".encode()).hexdigest()[:12]
        
        # Create platform profiles
        platform_profiles = {}
        for platform in platforms:
            # Age accounts 6-18 months for believability
            age_months = random.randint(6, 18) if age_accounts else 0
            profile = self.create_platform_profile(identity, platform, age_months)
            platform_profiles[platform] = profile
        
        # OPSEC configuration
        opsec = OPSECConfiguration(
            level=opsec_level,
            vpn_provider="NordVPN" if opsec_level != OPSECLevel.MINIMAL else "",
            vpn_exit_country="US",
            burner_phone_enabled=(opsec_level in [OPSECLevel.HIGH, OPSECLevel.MAXIMUM]),
            metadata_scrubbing=(opsec_level != OPSECLevel.MINIMAL),
            activity_randomization=True
        )
        
        # Cover story generation
        cover_stories = {
            PersonaType.HONEYPOT: f"Concerned citizen from {identity.city}, witnessed recent events",
            PersonaType.INFILTRATOR: f"{identity.employment} from {identity.state}, interested in {identity.interests[0]}",
            PersonaType.AGENT_PROVOCATEUR: f"Activist and organizer, passionate about change",
            PersonaType.INTELLIGENCE_GATHERER: f"Just a regular person trying to understand what's happening",
        }
        cover_story = cover_stories.get(persona_type, f"{identity.employment} from {identity.city}")
        
        puppet = SockPuppet(
            puppet_id=puppet_id,
            identity=identity,
            persona_type=persona_type,
            platform_profiles=platform_profiles,
            opsec=opsec,
            mission_objective=mission_objective,
            cover_story=cover_story
        )
        
        # Register puppet
        self.puppet_registry[puppet_id] = puppet
        
        return puppet
    
    def deploy_honeypot(self, incident_name: str, 
                       platforms: List[Platform],
                       political_leaning: PoliticalLeaning) -> SockPuppet:
        """
        Deploy honeypot account (fake witness for false flag detection)
        
        Args:
            incident_name: Incident to pose as witness for
            platforms: Platforms to deploy on
            political_leaning: Political alignment
        
        Returns:
            Honeypot sock puppet
        """
        puppet = self.create_sock_puppet(
            persona_type=PersonaType.HONEYPOT,
            platforms=platforms,
            political_leaning=political_leaning,
            opsec_level=OPSECLevel.HIGH,
            mission_objective=f"Pose as witness to {incident_name}, attract false flag actors"
        )
        
        # Honeypot-specific setup
        puppet.operational_notes = f"HONEYPOT - Monitor for coordination attempts, false narrative injection"
        
        return puppet
    
    def create_infiltrator(self, target_group: str,
                          platforms: List[Platform],
                          political_leaning: PoliticalLeaning) -> SockPuppet:
        """
        Create deep cover infiltrator for extremist groups
        
        Args:
            target_group: Group/community to infiltrate
            platforms: Platforms where group is active
            political_leaning: Political alignment to match group
        
        Returns:
            Infiltrator sock puppet
        """
        puppet = self.create_sock_puppet(
            persona_type=PersonaType.INFILTRATOR,
            platforms=platforms,
            political_leaning=political_leaning,
            opsec_level=OPSECLevel.MAXIMUM,
            age_accounts=True,  # Critical for infiltration
            mission_objective=f"Infiltrate {target_group}, gather intelligence on activities and members"
        )
        
        puppet.infiltration_targets = [target_group]
        puppet.operational_notes = f"DEEP COVER - Build trust gradually, avoid agent provocateur behavior"
        
        return puppet
    
    def assess_puppet_network(self, puppet_ids: List[str]) -> Dict:
        """
        Assess network of sock puppets for operational security
        
        Args:
            puppet_ids: List of puppet IDs to analyze
        
        Returns:
            Network assessment report
        """
        puppets = [self.puppet_registry[pid] for pid in puppet_ids if pid in self.puppet_registry]
        
        assessment = {
            'total_puppets': len(puppets),
            'avg_believability': sum([p.assess_believability() for p in puppets]) / max(len(puppets), 1),
            'opsec_levels': {},
            'platform_coverage': {},
            'vulnerabilities': []
        }
        
        # OPSEC distribution
        for puppet in puppets:
            level = puppet.opsec.level.value
            assessment['opsec_levels'][level] = assessment['opsec_levels'].get(level, 0) + 1
        
        # Platform coverage
        for puppet in puppets:
            for platform in puppet.platform_profiles.keys():
                platform_name = platform.value
                assessment['platform_coverage'][platform_name] = assessment['platform_coverage'].get(platform_name, 0) + 1
        
        # Vulnerability detection
        low_believability = [p for p in puppets if p.assess_believability() < 0.50]
        if low_believability:
            assessment['vulnerabilities'].append(f"{len(low_believability)} puppets with low believability (<0.50)")
        
        same_location = {}
        for puppet in puppets:
            loc = puppet.identity.city
            same_location[loc] = same_location.get(loc, 0) + 1
        if any(count >= 3 for count in same_location.values()):
            assessment['vulnerabilities'].append("3+ puppets from same location (pattern detection risk)")
        
        return assessment


def test_sock_puppet_manager():
    """Comprehensive test suite for sock puppet manager"""
    
    print("="*80)
    print("SOCK PUPPET MANAGER - TEST SUITE")
    print("="*80)
    
    manager = SockPuppetManager()
    
    # TEST 1: Identity generation
    print("\nTEST 1: Identity Generation", end=" - ")
    identity = manager.generate_identity(gender='male', age_range=(30, 40), 
                                        political_leaning=PoliticalLeaning.FAR_RIGHT)
    
    assert identity.first_name in manager.name_database['male_first'], "Should use male first name"
    assert identity.last_name in manager.name_database['last'], "Should use common last name"
    assert 30 <= identity.get_age() <= 40, f"Age should be 30-40, got {identity.get_age()}"
    assert identity.political_leaning == PoliticalLeaning.FAR_RIGHT, "Should match specified leaning"
    assert len(identity.interests) >= 3, "Should have at least 3 interests"
    print("✓ PASSED")
    print(f"  - Name: {identity.get_full_name()}")
    print(f"  - Age: {identity.get_age()}")
    print(f"  - Location: {identity.city}, {identity.state}")
    print(f"  - Politics: {identity.political_leaning.value}")
    
    # TEST 2: Username generation
    print("\nTEST 2: Username Generation", end=" - ")
    username_twitter = manager.generate_username(identity, Platform.TWITTER)
    username_reddit = manager.generate_username(identity, Platform.REDDIT)
    
    assert username_twitter.startswith('@'), "Twitter username should start with @"
    assert username_reddit.startswith('u/'), "Reddit username should start with u/"
    print("✓ PASSED")
    print(f"  - Twitter: {username_twitter}")
    print(f"  - Reddit: {username_reddit}")
    
    # TEST 3: Bio generation
    print("\nTEST 3: Bio Generation (Political Alignment)", end=" - ")
    bio = manager.generate_bio(identity, Platform.TWITTER)
    
    assert len(bio) > 0, "Bio should not be empty"
    # Far-right bio should contain patriotic language
    assert any(word in bio.lower() for word in ['america', 'patriot', 'maga', 'constitution']), \
        "Far-right bio should contain relevant keywords"
    print("✓ PASSED")
    print(f"  - Bio: {bio}")
    
    # TEST 4: Account aging
    print("\nTEST 4: Account Aging (Believability)", end=" - ")
    profile = PlatformProfile(
        platform=Platform.FACEBOOK,
        username="john.smith",
        display_name="John Smith"
    )
    aged_profile = manager.age_account(profile, months_old=12, posts_per_month=15)
    
    days_old = (datetime.now() - aged_profile.creation_date).days
    assert days_old >= 350, f"Should be ~12 months old, got {days_old} days"
    assert aged_profile.post_count >= 100, f"Should have ~180 posts, got {aged_profile.post_count}"
    assert aged_profile.follower_count >= 100, f"Should have followers, got {aged_profile.follower_count}"
    assert aged_profile.last_post_date is not None, "Should have recent activity"
    print("✓ PASSED")
    print(f"  - Account age: {days_old} days")
    print(f"  - Posts: {aged_profile.post_count}")
    print(f"  - Followers: {aged_profile.follower_count}")
    
    # TEST 5: Complete sock puppet creation
    print("\nTEST 5: Sock Puppet Creation (Multi-Platform)", end=" - ")
    puppet = manager.create_sock_puppet(
        persona_type=PersonaType.INFILTRATOR,
        platforms=[Platform.GAB, Platform.PARLER, Platform.TELEGRAM],
        political_leaning=PoliticalLeaning.FAR_RIGHT,
        opsec_level=OPSECLevel.HIGH,
        age_accounts=True,
        mission_objective="Infiltrate militia network"
    )
    
    assert len(puppet.platform_profiles) == 3, f"Should have 3 platforms, got {len(puppet.platform_profiles)}"
    assert Platform.GAB in puppet.platform_profiles, "Should have Gab profile"
    assert puppet.opsec.level == OPSECLevel.HIGH, "Should have HIGH OPSEC"
    assert puppet.opsec.burner_phone_enabled == True, "HIGH OPSEC should enable burner phone"
    assert puppet.persona_type == PersonaType.INFILTRATOR, "Should be infiltrator type"
    print("✓ PASSED")
    print(f"  - Puppet ID: {puppet.puppet_id}")
    print(f"  - Platforms: {[p.value for p in puppet.platform_profiles.keys()]}")
    print(f"  - OPSEC: {puppet.opsec.level.value}")
    
    # TEST 6: Believability assessment
    print("\nTEST 6: Believability Assessment", end=" - ")
    believability = puppet.assess_believability()
    
    # Aged accounts with multiple platforms should be highly believable
    assert believability >= 0.50, f"Believability should be >=0.50, got {believability:.2f}"
    print("✓ PASSED")
    print(f"  - Believability score: {believability:.2f}")
    print(f"  - Total posts: {sum([p.post_count for p in puppet.platform_profiles.values()])}")
    print(f"  - Total followers: {sum([p.follower_count for p in puppet.platform_profiles.values()])}")
    
    # TEST 7: Honeypot deployment
    print("\nTEST 7: Honeypot Deployment (False Flag Detection)", end=" - ")
    honeypot = manager.deploy_honeypot(
        incident_name="School Shooting ABC",
        platforms=[Platform.TWITTER, Platform.FACEBOOK],
        political_leaning=PoliticalLeaning.CENTER
    )
    
    assert honeypot.persona_type == PersonaType.HONEYPOT, "Should be honeypot type"
    assert honeypot.opsec.level == OPSECLevel.HIGH, "Honeypots should have HIGH OPSEC"
    assert "HONEYPOT" in honeypot.operational_notes, "Should have honeypot notes"
    assert "witness" in honeypot.mission_objective.lower(), "Mission should involve witness role"
    print("✓ PASSED")
    print(f"  - Incident: {honeypot.mission_objective}")
    print(f"  - Platforms: {[p.value for p in honeypot.platform_profiles.keys()]}")
    print(f"  - Notes: {honeypot.operational_notes}")
    
    # TEST 8: Network assessment
    print("\nTEST 8: Puppet Network Assessment", end=" - ")
    # Create 3 more puppets
    puppet2 = manager.create_sock_puppet(PersonaType.INTELLIGENCE_GATHERER, [Platform.REDDIT], 
                                        opsec_level=OPSECLevel.MODERATE)
    puppet3 = manager.create_sock_puppet(PersonaType.INFILTRATOR, [Platform.GAB, Platform.PARLER],
                                        opsec_level=OPSECLevel.MAXIMUM)
    
    assessment = manager.assess_puppet_network([puppet.puppet_id, honeypot.puppet_id, 
                                                puppet2.puppet_id, puppet3.puppet_id])
    
    assert assessment['total_puppets'] == 4, f"Should assess 4 puppets, got {assessment['total_puppets']}"
    assert assessment['avg_believability'] > 0.0, "Should calculate average believability"
    assert len(assessment['platform_coverage']) > 0, "Should track platform coverage"
    print("✓ PASSED")
    print(f"  - Total puppets: {assessment['total_puppets']}")
    print(f"  - Avg believability: {assessment['avg_believability']:.2f}")
    print(f"  - Platform coverage: {assessment['platform_coverage']}")
    print(f"  - Vulnerabilities: {assessment['vulnerabilities'] or 'None detected'}")
    
    print("\n" + "="*80)
    print("ALL TESTS PASSED ✓")
    print("="*80)


if __name__ == '__main__':
    test_sock_puppet_manager()
