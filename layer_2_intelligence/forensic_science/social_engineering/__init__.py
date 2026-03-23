"""
Social Engineering Detection & Prevention Framework
====================================================

Advanced social engineering attack detection, analysis, and prevention
based on real-world patterns and tactics.

Based on: "Social Engineering: Hacking Systems, Nations, and Societies"
          By Michael Erbschloe (CRC Press, 2020, 244 pages)

Author's Background:
- 30+ years analyzing cybersecurity and information technology
- Multiple published books on security and social engineering
- University-level curriculum development
- Public policy analysis and program evaluation

Core Areas:
- Phishing and pretexting detection
- Business Email Compromise (BEC) analysis
- Identity theft and PII exploitation
- Affinity fraud and investment scams
- Insider threat assessment
- Democratic electoral process attacks
- Educational and awareness programs

Key Concepts:
- 80%+ of cyber attacks exploit humans, not technology
- 70%+ of nation-state attacks use social engineering
- Trust exploitation through identity theft/co-option
- Manipulation via urgency, fear, authority, or greed
- Multi-channel attacks (email, phone, social media, in-person)

Real-World Attack Types:
- Phishing: Fake emails from trusted sources
- Spear phishing: Targeted attacks on specific individuals
- Business Email Compromise: Executive impersonation
- Tech support scams: Fake technical assistance
- Affinity fraud: Exploiting group trust (religious, ethnic, military)
- Investment scams: Binary options, microcap stocks, pre-IPO fraud
- Doxxing: Harassment via PII disclosure
- Insider threats: Employee/contractor exploitation

Attack Vectors:
- Email (most common)
- Telephone (vishing - voice phishing)
- SMS/Text (smishing)
- Social media platforms
- In-person observation
- Dumpster diving/trash picking
- Gaming platforms
- Postal delivery theft
"""

from __future__ import annotations

__all__ = [
    # Attack Detection
    "PhishingDetector",
    "BECAnalyzer",
    "FraudAnalyzer",
    "InsiderThreatAnalyzer",
    "PIIProtectionAnalyzer",
    "SecurityAwarenessTrainer",
    "AttackPreventionFramework",
    
    # Phishing Components
    "PhishingEmail",
    "PhishingIndicators",
    "URLAnalysis",
    
    # BEC Components
    "BECAttack",
    "BECIndicators",
    "BECType",
    
    # Fraud Components
    "FraudSchemeAnalysis",
    "InvestmentScamIndicators",
    "FraudScheme",
    "AffinityGroup",
    
    # Insider Threat Components
    "InsiderProfile",
    "InsiderIncident",
    "InsiderType",
    "ThreatMotivation",
    "BehavioralIndicators",
    "TechnicalIndicators",
    "AccessEvent",
    "AccessType",
    "DataClassification",
    
    # PII Protection Components
    "PIIExposure",
    "PIIType",
    "IdentityProfile",
    "IdentityTheftIncident",
    "DoxxingIncident",
    "CredentialExposure",
    "PIICategory",
    "PIIElement",
    "ExposureChannel",
    "IdentityTheftType",
    "DoxxingIntent",
    
    # Security Awareness Components
    "TrainingModule",
    "PhishingSimulation",
    "UserTrainingProfile",
    "SecurityCultureMetrics",
    "TrainingTopic",
    "TrainingMethod",
    "SkillLevel",
    
    # Attack Prevention Components
    "SecurityControl",
    "SecurityPolicy",
    "AttackSurface",
    "DefenseLayer",
    "NISTFunction",
    "ControlType",
    "ControlCategory",
    "MaturityLevel",
    
    # Attack Types
    "AttackType",
    "TargetType",
]
    "TargetType",
]

# Import modules
try:
    from .phishing_detection import (
        PhishingDetector,
        PhishingEmail,
        PhishingIndicators,
        URLAnalysis,
    )
except ImportError:
    pass

try:
    from .bec_fraud_analysis import (
        BECAnalyzer,
        FraudAnalyzer,
        BECAttack,
        BECIndicators,
        BECType,
        FraudSchemeAnalysis,
        InvestmentScamIndicators,
        FraudScheme,
        AffinityGroup,
        PIIExposure,
        PIIType,
    )
except ImportError:
    pass

try:
    from .insider_threat import (
        InsiderThreatAnalyzer,
        InsiderProfile,
        InsiderIncident,
        InsiderType,
        ThreatMotivation,
        BehavioralIndicators,
        TechnicalIndicators,
        AccessEvent,
        AccessType,
        DataClassification,
    )
except ImportError:
    pass

try:
    from .pii_protection import (
        PIIProtectionAnalyzer,
        IdentityProfile,
        IdentityTheftIncident,
        DoxxingIncident,
        CredentialExposure,
        PIICategory,
        PIIElement,
        ExposureChannel,
        IdentityTheftType,
        DoxxingIntent,
    )
except ImportError:
    pass

try:
    from .security_awareness import (
        SecurityAwarenessTrainer,
        TrainingModule,
        PhishingSimulation,
        UserTrainingProfile,
        SecurityCultureMetrics,
        TrainingTopic,
        TrainingMethod,
        SkillLevel,
    )
except ImportError:
    pass

try:
    from .attack_prevention import (
        AttackPreventionFramework,
        SecurityControl,
        SecurityPolicy,
        AttackSurface,
        DefenseLayer,
        NISTFunction,
        ControlType,
        ControlCategory,
        MaturityLevel,
    )
except ImportError:
    pass

# Framework metadata
__version__ = "1.0.0"
__author__ = "Based on Michael Erbschloe methodology"
__source__ = "Social Engineering: Hacking Systems, Nations, and Societies (CRC Press, 2020)"

SOCIAL_ENGINEERING_PRINCIPLES = """
===============================================================================
         SOCIAL ENGINEERING DETECTION & PREVENTION PRINCIPLES
===============================================================================

ATTACK STATISTICS:
- 80%+ of cyber attacks exploit humans (not technology flaws)
- 70%+ of nation-state attacks use social engineering
- Identity theft is primary enabler of advanced attacks
- Trust is the primary weapon exploited

CORE TACTICS:
1. Identity Theft/Co-option: Pretending to be trusted entity
2. Urgency Creation: "Account suspended" or "immediate action required"
3. Authority Exploitation: Impersonating executives, government, banks
4. Fear/Greed Manipulation: Threats or promises of rewards
5. Information Gathering: Reconnaissance via public sources (OSINT)
6. Trust Building: Slow, patient relationship development

ATTACK VECTORS:
- Email: Phishing, spear phishing, BEC
- Phone: Vishing (voice phishing), tech support scams
- SMS: Smishing, fake verification codes
- Social Media: Fake profiles, friend requests, information gathering
- In-Person: Tailgating, shoulder surfing, dumpster diving
- Web: Fake websites, typosquatting, malicious ads
- Physical: USB drops, malicious documents

COMMON SCHEMES:
1. Phishing: Mass emails pretending to be banks, Netflix, Amazon, etc.
2. Spear Phishing: Targeted emails to specific individuals/organizations
3. Business Email Compromise (BEC): CEO fraud, wire transfer scams
4. Tech Support Scams: Fake Microsoft/Apple support calls
5. Affinity Fraud: Exploiting religious, ethnic, or military groups
6. Investment Scams: Binary options, microcap stocks, Ponzi schemes
7. Romance Scams: Building relationships to extract money
8. Job Scams: Fake employment offers requiring advance fees

RED FLAGS:
- Unsolicited contact requesting personal/financial information
- Urgent language: "Act now", "Account suspended", "Verify immediately"
- Generic greetings: "Dear customer" vs. your actual name
- Mismatched URLs: Display text != actual link destination
- Spelling/grammar errors (though sophisticated attacks may not have these)
- Requests to bypass normal procedures
- High-pressure tactics or threats
- Too-good-to-be-true offers
- Requests for gift cards, wire transfers, or cryptocurrency

PROTECTION STRATEGIES:
1. Verify identity through independent channels (don't use contact info in message)
2. Enable multi-factor authentication (MFA) everywhere possible
3. Hover over links before clicking (check actual URL)
4. Be skeptical of urgency and authority claims
5. Never provide credentials via email or phone
6. Use separate email addresses for different purposes
7. Monitor financial accounts regularly
8. Report suspicious activity to IT/security team
9. Maintain healthy suspicion of unsolicited contact
10. Educate continuously - attackers evolve constantly

ORGANIZATIONAL DEFENSES:
- Security awareness training (ongoing, not one-time)
- Phishing simulations to test and train employees
- Email filtering and authentication (SPF, DKIM, DMARC)
- Incident reporting procedures
- Verification protocols for financial transactions
- Culture of security (not culture of blame)
- Access control and least privilege
- Segregation of duties for critical functions
- Regular security audits and penetration testing
- Insider threat programs

===============================================================================
"""

def print_framework_info():
    """Display social engineering framework principles."""
    print(SOCIAL_ENGINEERING_PRINCIPLES)
