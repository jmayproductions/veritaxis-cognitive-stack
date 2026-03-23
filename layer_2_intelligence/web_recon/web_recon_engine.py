"""
Web Infrastructure Recon (WIR) v1.0
Layer 2 Intelligence — M-193 / Stack AC

Passive OSINT infrastructure reconnaissance from publicly available data.
No active probing — all analysis uses open-source certificate transparency
logs, WHOIS records, and observable HTTP metadata.

Components:
  DNSEnumerator        — subdomain enumeration from wordlist + patterns
  SSLAnalyzer          — certificate info parsing and risk assessment
  WHOISProfiler        — WHOIS data parsing and historical analysis
  TechStackDetector    — technology fingerprinting from HTTP headers
  WebReconEngine       — full passive recon orchestrator

Cross-hooks: M-166 CPWI, M-109 mindforge_osint, M-047 evidence_fabric
"""

from __future__ import annotations

import hashlib
import re
import statistics
from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, List, Optional, Set, Tuple


# ---------------------------------------------------------------------------
# Enumerations
# ---------------------------------------------------------------------------

class SSLRiskLevel(str, Enum):
    VALID        = "Valid"
    EXPIRING_SOON = "Expiring Soon"  # < 30 days
    EXPIRED      = "Expired"
    SELF_SIGNED  = "Self-Signed"
    WILDCARD     = "Wildcard"
    MISCONFIGURED = "Misconfigured"


class WHOISPrivacy(str, Enum):
    PUBLIC        = "Public"
    PRIVACY_GUARD = "Privacy Guard"
    REDACTED      = "GDPR Redacted"
    UNKNOWN       = "Unknown"


class InfraRiskLevel(str, Enum):
    LOW      = "Low"
    MODERATE = "Moderate"
    HIGH     = "High"
    CRITICAL = "Critical"


# ---------------------------------------------------------------------------
# Data types
# ---------------------------------------------------------------------------

@dataclass
class DNSRecord:
    subdomain: str
    record_type: str      # A, AAAA, CNAME, MX, TXT, NS
    value: str
    ttl: int = 300
    confidence: float = 0.5   # 0-1 (how likely this is a real record)


@dataclass
class SSLCertInfo:
    domain: str
    issuer: str
    subject_alt_names: List[str]
    valid_from: str           # ISO date string
    valid_to: str
    days_remaining: int
    risk_level: SSLRiskLevel
    fingerprint_sha256: str
    is_ev: bool = False       # Extended Validation
    is_wildcard: bool = False


@dataclass
class WHOISRecord:
    domain: str
    registrar: str
    registration_date: str    # ISO date string
    expiry_date: str
    privacy_type: WHOISPrivacy
    nameservers: List[str]
    registrant_country: str
    domain_age_days: int
    days_until_expiry: int


@dataclass
class TechStackProfile:
    domain: str
    detected_technologies: Dict[str, str]   # tech_name → version/signal
    server_header: Optional[str]
    framework_signals: List[str]
    cdn_provider: Optional[str]
    waf_detected: bool
    cms_detected: Optional[str]
    confidence: float


@dataclass
class InfrastructureMap:
    """Aggregated infrastructure footprint of a domain."""
    root_domain: str
    subdomains: List[DNSRecord]
    ssl_certificates: List[SSLCertInfo]
    whois_profile: Optional[WHOISRecord]
    tech_stack: Optional[TechStackProfile]
    ip_ranges: List[str]
    risk_level: InfraRiskLevel
    risk_factors: List[str]
    exposure_score: float    # 0-10
    znie_entropy_boost: float = 0.0
    esa_confidence_modifier: float = 1.0


# ---------------------------------------------------------------------------
# 1. DNS Enumerator (passive — wordlist + pattern generation only)
# ---------------------------------------------------------------------------

class DNSEnumerator:
    """
    Passive DNS enumeration using common subdomain wordlist patterns.
    Does NOT perform live DNS queries — generates candidate enumeration
    lists and analyses observed/reported DNS data.
    """

    # Common subdomain patterns (for enumeration hypothesis generation)
    COMMON_SUBDOMAINS = [
        "www", "mail", "smtp", "pop", "imap", "ftp", "api",
        "dev", "staging", "test", "beta", "admin", "portal",
        "vpn", "remote", "secure", "login", "auth", "sso",
        "cdn", "static", "assets", "media", "img", "files",
        "git", "gitlab", "github", "ci", "jenkins", "jira",
        "confluence", "wiki", "docs", "support", "help",
        "blog", "shop", "store", "pay", "billing",
        "m", "mobile", "app", "ws", "wss", "socket",
        "ns1", "ns2", "mx", "mx1", "mx2",
    ]

    _RECORD_TYPES = ["A", "AAAA", "CNAME", "MX", "TXT", "NS"]

    def enumerate_hypotheses(self, root_domain: str) -> List[DNSRecord]:
        """
        Generate a prioritized list of candidate DNS records for investigation.
        Returns synthetic DNSRecord objects with confidence scores.
        """
        candidates: List[DNSRecord] = []

        # High-confidence common subdomains
        high_confidence = ["www", "mail", "api", "dev", "admin", "staging"]
        for sub in self.COMMON_SUBDOMAINS:
            conf = 0.8 if sub in high_confidence else 0.4
            candidates.append(DNSRecord(
                subdomain=f"{sub}.{root_domain}",
                record_type="A",
                value="<unresolved>",
                confidence=conf,
            ))

        # Pattern variations
        tld = root_domain.split(".")[-1]
        base = root_domain.replace(f".{tld}", "")
        for suffix in ["-api", "-dev", "-prod", "-internal"]:
            candidates.append(DNSRecord(
                subdomain=f"{base}{suffix}.{tld}",
                record_type="A",
                value="<unresolved>",
                confidence=0.3,
            ))

        # Sort by confidence
        candidates.sort(key=lambda r: r.confidence, reverse=True)
        return candidates

    def analyze_observed(self, records: List[Dict[str, Any]]) -> List[DNSRecord]:
        """
        Parse and analyze already-observed DNS data (e.g., from CT logs).
        Input: list of {subdomain, type, value, ttl} dicts.
        """
        parsed: List[DNSRecord] = []
        for r in records:
            parsed.append(DNSRecord(
                subdomain=r.get("subdomain", ""),
                record_type=r.get("type", "A"),
                value=r.get("value", ""),
                ttl=r.get("ttl", 300),
                confidence=0.9,  # observed data = high confidence
            ))
        return parsed

    def categorize(self, records: List[DNSRecord]) -> Dict[str, List[DNSRecord]]:
        """Group records by type."""
        by_type: Dict[str, List[DNSRecord]] = {}
        for r in records:
            by_type.setdefault(r.record_type, []).append(r)
        return by_type


# ---------------------------------------------------------------------------
# 2. SSL Analyzer
# ---------------------------------------------------------------------------

class SSLAnalyzer:
    """
    Certificate transparency and SSL configuration analysis.
    Parses certificate metadata and assesses configuration risk.
    """

    def analyze(
        self,
        domain: str,
        issuer: str = "Let's Encrypt",
        subject_alt_names: Optional[List[str]] = None,
        valid_from: str = "2024-01-01",
        valid_to: str = "2025-01-01",
        is_ev: bool = False,
    ) -> SSLCertInfo:
        """Parse and assess a certificate record."""
        # Days remaining calculation
        try:
            expiry = datetime.fromisoformat(valid_to)
            now = datetime.now(timezone.utc)
            if expiry.tzinfo is None:
                expiry = expiry.replace(tzinfo=timezone.utc)
            days_remaining = (expiry - now).days
        except ValueError:
            days_remaining = -1

        # Risk assessment
        if days_remaining < 0:
            risk = SSLRiskLevel.EXPIRED
        elif days_remaining < 30:
            risk = SSLRiskLevel.EXPIRING_SOON
        elif issuer.lower() in ("self-signed", "unknown", ""):
            risk = SSLRiskLevel.SELF_SIGNED
        elif domain.startswith("*."):
            risk = SSLRiskLevel.WILDCARD
        else:
            risk = SSLRiskLevel.VALID

        sans = subject_alt_names or [domain]
        is_wildcard = any(s.startswith("*.") for s in sans)

        # Fingerprint (deterministic from domain + issuer for passive analysis)
        fp_input = f"{domain}:{issuer}:{valid_from}:{valid_to}"
        fingerprint = hashlib.sha256(fp_input.encode()).hexdigest()

        return SSLCertInfo(
            domain=domain,
            issuer=issuer,
            subject_alt_names=sans,
            valid_from=valid_from,
            valid_to=valid_to,
            days_remaining=days_remaining,
            risk_level=risk,
            fingerprint_sha256=fingerprint,
            is_ev=is_ev,
            is_wildcard=is_wildcard,
        )

    def risk_score(self, cert: SSLCertInfo) -> float:
        """Return 0-1 risk score for a certificate."""
        if cert.risk_level == SSLRiskLevel.EXPIRED:
            return 0.9
        if cert.risk_level == SSLRiskLevel.SELF_SIGNED:
            return 0.8
        if cert.risk_level == SSLRiskLevel.EXPIRING_SOON:
            return 0.6
        if cert.risk_level == SSLRiskLevel.WILDCARD:
            return 0.4
        if cert.risk_level == SSLRiskLevel.MISCONFIGURED:
            return 0.7
        return 0.1  # VALID


# ---------------------------------------------------------------------------
# 3. WHOIS Profiler
# ---------------------------------------------------------------------------

class WHOISProfiler:
    """
    WHOIS data analysis and historical profiling.
    Flags newly registered domains, proxy registrations, and expiry risk.
    """

    # Known privacy guard services
    _PRIVACY_REGISTRARS = {
        "domains by proxy", "whoisguard", "privacyguardian",
        "contactprivacy", "withheld for privacy", "privacy protect",
        "perfect privacy", "registrar abuse contact",
    }

    def profile(
        self,
        domain: str,
        registrar: str = "Unknown",
        registration_date: str = "2020-01-01",
        expiry_date: str = "2025-01-01",
        nameservers: Optional[List[str]] = None,
        registrant_country: str = "Unknown",
        registrant_email: str = "",
    ) -> WHOISRecord:
        """Parse and enrich a WHOIS record."""
        # Domain age
        try:
            reg = datetime.fromisoformat(registration_date)
            now = datetime.now(timezone.utc)
            if reg.tzinfo is None:
                reg = reg.replace(tzinfo=timezone.utc)
            age_days = max(0, (now - reg).days)
        except ValueError:
            age_days = 0

        # Days until expiry
        try:
            exp = datetime.fromisoformat(expiry_date)
            if exp.tzinfo is None:
                exp = exp.replace(tzinfo=timezone.utc)
            days_until = max(0, (exp - datetime.now(timezone.utc)).days)
        except ValueError:
            days_until = 0

        # Privacy type
        registrar_l = registrar.lower()
        email_l = registrant_email.lower()
        if any(p in registrar_l or p in email_l for p in self._PRIVACY_REGISTRARS):
            privacy = WHOISPrivacy.PRIVACY_GUARD
        elif "redacted" in email_l or "gdpr" in email_l or not registrant_email:
            privacy = WHOISPrivacy.REDACTED
        elif registrant_email and "@" in registrant_email:
            privacy = WHOISPrivacy.PUBLIC
        else:
            privacy = WHOISPrivacy.UNKNOWN

        return WHOISRecord(
            domain=domain,
            registrar=registrar,
            registration_date=registration_date,
            expiry_date=expiry_date,
            privacy_type=privacy,
            nameservers=nameservers or [],
            registrant_country=registrant_country,
            domain_age_days=age_days,
            days_until_expiry=days_until,
        )

    def risk_flags(self, record: WHOISRecord) -> List[str]:
        """Return list of risk flags for a WHOIS profile."""
        flags: List[str] = []
        if record.domain_age_days < 30:
            flags.append("Newly registered domain (<30 days)")
        if record.domain_age_days < 180:
            flags.append("Young domain (<6 months)")
        if record.privacy_type in (WHOISPrivacy.PRIVACY_GUARD, WHOISPrivacy.REDACTED):
            flags.append(f"Registrant hidden: {record.privacy_type.value}")
        if record.days_until_expiry < 30:
            flags.append(f"Domain expiring in {record.days_until_expiry} days")
        if not record.nameservers:
            flags.append("No nameservers recorded")
        return flags


# ---------------------------------------------------------------------------
# 4. Tech Stack Detector
# ---------------------------------------------------------------------------

class TechStackDetector:
    """
    Technology fingerprinting from HTTP response headers and observable signals.
    Passive only — analyzes headers provided in input, does not probe live hosts.
    """

    # Header → (tech_name, version_pattern)
    _HEADER_SIGNATURES: Dict[str, Tuple[str, str]] = {
        "X-Powered-By":      ("Framework", r"(.+)"),
        "Server":            ("Server", r"(.+)"),
        "X-Generator":       ("CMS", r"(.+)"),
        "X-Drupal-Cache":    ("Drupal", ""),
        "X-WordPress":       ("WordPress", ""),
        "X-Joomla":          ("Joomla", ""),
        "X-Shopify-Stage":   ("Shopify", ""),
        "CF-Ray":            ("Cloudflare", ""),
        "X-Cache":           ("CDN/Cache", r"(.+)"),
        "X-Amz-Cf-Id":       ("AWS CloudFront", ""),
        "X-Azure-Ref":       ("Azure CDN", ""),
        "X-Fastly-Request-ID": ("Fastly CDN", ""),
        "Via":               ("Proxy/CDN", r"(.+)"),
    }

    _WAF_SIGNALS = [
        "cloudflare", "incapsula", "akamai", "sucuri",
        "barracuda", "imperva", "f5 big-ip",
    ]

    _CMS_SIGNALS: Dict[str, str] = {
        "wordpress": "WordPress",
        "drupal": "Drupal",
        "joomla": "Joomla",
        "shopify": "Shopify",
        "squarespace": "Squarespace",
        "wix": "Wix",
        "ghost": "Ghost",
    }

    def detect(
        self,
        domain: str,
        headers: Optional[Dict[str, str]] = None,
        page_content_sample: str = "",
    ) -> TechStackProfile:
        """Detect tech stack from HTTP headers and optional content sample."""
        headers = headers or {}
        detected: Dict[str, str] = {}
        framework_signals: List[str] = []
        cdn: Optional[str] = None
        cms: Optional[str] = None
        server_header = headers.get("Server") or headers.get("server")
        waf_detected = False

        for header, (tech_name, pattern) in self._HEADER_SIGNATURES.items():
            value = headers.get(header) or headers.get(header.lower())
            if value:
                version = value if not pattern else re.sub(r"[^\w\s./\-_]", "", value)[:50]
                detected[tech_name] = version

                if tech_name in ("Cloudflare", "AWS CloudFront", "Azure CDN", "Fastly CDN", "CDN/Cache"):
                    cdn = tech_name
                if "CMS" in tech_name or tech_name in ("WordPress", "Drupal", "Joomla", "Shopify"):
                    cms = value[:30]

                framework_signals.append(f"{header}: {version}")

        # CMS from content sample
        content_l = page_content_sample.lower()
        for signal, cms_name in self._CMS_SIGNALS.items():
            if signal in content_l:
                cms = cms_name
                detected["CMS"] = cms_name

        # WAF detection from server or headers
        all_header_vals = " ".join(str(v) for v in headers.values()).lower()
        for waf_sig in self._WAF_SIGNALS:
            if waf_sig in all_header_vals or waf_sig in content_l:
                waf_detected = True
                detected["WAF"] = waf_sig.title()
                break

        confidence = min(0.9, 0.3 + len(detected) * 0.1)

        return TechStackProfile(
            domain=domain,
            detected_technologies=detected,
            server_header=server_header,
            framework_signals=framework_signals,
            cdn_provider=cdn,
            waf_detected=waf_detected,
            cms_detected=cms,
            confidence=round(confidence, 3),
        )


# ---------------------------------------------------------------------------
# 5. Web Recon Engine (Orchestrator)
# ---------------------------------------------------------------------------

class WebReconEngine:
    """
    Full passive OSINT infrastructure reconnaissance orchestrator.
    Aggregates DNS, SSL, WHOIS, and tech-stack into an InfrastructureMap.

    All analysis is passive — no live probing, only observed/reported data.
    Compliant with responsible disclosure frameworks.
    """

    def __init__(self) -> None:
        self.dns_enumerator  = DNSEnumerator()
        self.ssl_analyzer    = SSLAnalyzer()
        self.whois_profiler  = WHOISProfiler()
        self.tech_detector   = TechStackDetector()

    def recon(
        self,
        root_domain: str,
        observed_dns: Optional[List[Dict[str, Any]]] = None,
        ssl_records: Optional[List[Dict[str, Any]]] = None,
        whois_data: Optional[Dict[str, Any]] = None,
        http_headers: Optional[Dict[str, str]] = None,
        page_content_sample: str = "",
    ) -> InfrastructureMap:
        """
        Run full passive recon pipeline.

        Args:
            root_domain: Target domain (e.g., "example.com")
            observed_dns: List of observed DNS records [{subdomain, type, value, ttl}]
            ssl_records: List of cert data [{domain, issuer, valid_from, valid_to, ...}]
            whois_data: Dict with registrar, registration_date, etc.
            http_headers: HTTP response headers dict
            page_content_sample: Optional content snippet for CMS detection
        """
        # DNS
        if observed_dns:
            dns_records = self.dns_enumerator.analyze_observed(observed_dns)
        else:
            dns_records = self.dns_enumerator.enumerate_hypotheses(root_domain)[:10]

        # SSL
        certs: List[SSLCertInfo] = []
        if ssl_records:
            for rec in ssl_records:
                certs.append(self.ssl_analyzer.analyze(
                    domain=rec.get("domain", root_domain),
                    issuer=rec.get("issuer", "Unknown"),
                    subject_alt_names=rec.get("sans", []),
                    valid_from=rec.get("valid_from", "2024-01-01"),
                    valid_to=rec.get("valid_to", "2025-01-01"),
                    is_ev=rec.get("is_ev", False),
                ))
        else:
            certs.append(self.ssl_analyzer.analyze(domain=root_domain))

        # WHOIS
        whois: Optional[WHOISRecord] = None
        if whois_data:
            whois = self.whois_profiler.profile(
                domain=root_domain,
                registrar=whois_data.get("registrar", "Unknown"),
                registration_date=whois_data.get("registration_date", "2020-01-01"),
                expiry_date=whois_data.get("expiry_date", "2025-01-01"),
                nameservers=whois_data.get("nameservers", []),
                registrant_country=whois_data.get("registrant_country", "Unknown"),
                registrant_email=whois_data.get("registrant_email", ""),
            )

        # Tech stack
        tech = self.tech_detector.detect(
            domain=root_domain,
            headers=http_headers,
            page_content_sample=page_content_sample,
        )

        # Risk assessment
        risk_factors: List[str] = []

        ssl_risk_max = max((self.ssl_analyzer.risk_score(c) for c in certs), default=0.0)
        if ssl_risk_max > 0.5:
            risk_factors.append(f"SSL risk: {max(certs, key=lambda c: self.ssl_analyzer.risk_score(c)).risk_level.value}")

        if whois:
            whois_flags = self.whois_profiler.risk_flags(whois)
            risk_factors.extend(whois_flags)

        if not tech.waf_detected:
            risk_factors.append("No WAF detected")

        # Extract IP ranges from DNS A records
        ip_ranges = list({r.value for r in dns_records if r.record_type == "A" and r.value != "<unresolved>"})

        # Exposure score: 0-10
        exposure = min(10.0, (
            ssl_risk_max * 3.0 +
            len(risk_factors) * 0.8 +
            (2.0 if whois and whois.domain_age_days < 180 else 0.0) +
            (1.5 if not tech.waf_detected else 0.0) +
            (len(dns_records) / 20.0) * 1.5
        ))

        if exposure > 7.0:
            risk_level = InfraRiskLevel.CRITICAL
        elif exposure > 5.0:
            risk_level = InfraRiskLevel.HIGH
        elif exposure > 3.0:
            risk_level = InfraRiskLevel.MODERATE
        else:
            risk_level = InfraRiskLevel.LOW

        znie_boost = min(0.3, exposure / 10.0 * 0.3)
        esa_mod = 0.90 if exposure > 7.0 else 1.0

        return InfrastructureMap(
            root_domain=root_domain,
            subdomains=dns_records,
            ssl_certificates=certs,
            whois_profile=whois,
            tech_stack=tech,
            ip_ranges=ip_ranges,
            risk_level=risk_level,
            risk_factors=risk_factors,
            exposure_score=round(exposure, 2),
            znie_entropy_boost=round(znie_boost, 3),
            esa_confidence_modifier=esa_mod,
        )


def create_web_recon_engine() -> WebReconEngine:
    return WebReconEngine()
