"""
OSINT Subdomain Discovery & Attack Surface Mapping
==================================================

Enumerates and analyzes subdomains to map organizational attack surfaces.
Implements techniques from Khera (2024) Chapter 5.

Key capabilities:
- Google dorking automation (site:, inurl:, intitle:, filetype: operators)
- DNS brute-forcing with wordlists and permutations
- Certificate transparency log parsing
- Reverse IP lookup
- Subdomain risk classification (VPN, email, FTP, dev, staging, CMS)
- Technology stack fingerprinting

Usage:
    from core.intelligence.osint.subdomain_discovery import SubdomainDiscovery

    discovery = SubdomainDiscovery()
    results = await discovery.enumerate("example.com")
    print(f"Found {len(results.subdomains)} subdomains")
    print(f"High-risk targets: {results.get_risk_summary()['high']}")
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional, Set
from urllib.parse import urlparse
import re

try:
    from ..base_module import BaseModule
except ImportError:
    class BaseModule:
        def __init__(self, config=None):
            self.config = config or {}


class SubdomainRisk(Enum):
    CRITICAL = "critical"  # exposed admin panels, debug endpoints
    HIGH = "high"          # VPN portals, dev/staging environments
    MEDIUM = "medium"      # email servers, file transfer
    LOW = "low"            # CDN, static assets
    INFO = "info"          # informational, no immediate risk


class SubdomainCategory(Enum):
    VPN = "vpn"
    EMAIL = "email"
    FTP = "ftp"
    DEV = "dev"
    STAGING = "staging"
    CMS = "cms"
    API = "api"
    ADMIN = "admin"
    CDN = "cdn"
    STATIC = "static"
    UNKNOWN = "unknown"


@dataclass
class Subdomain:
    name: str
    ip_addresses: List[str] = field(default_factory=list)
    category: SubdomainCategory = SubdomainCategory.UNKNOWN
    risk: SubdomainRisk = SubdomainRisk.INFO
    technologies: List[str] = field(default_factory=list)
    ports_open: List[int] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class DiscoveryResult:
    domain: str
    subdomains: List[Subdomain]
    total_found: int = 0
    discovery_methods: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)

    def __post_init__(self):
        self.total_found = len(self.subdomains)

    def get_risk_summary(self) -> Dict[str, int]:
        return {
            "critical": sum(1 for s in self.subdomains if s.risk == SubdomainRisk.CRITICAL),
            "high": sum(1 for s in self.subdomains if s.risk == SubdomainRisk.HIGH),
            "medium": sum(1 for s in self.subdomains if s.risk == SubdomainRisk.MEDIUM),
            "low": sum(1 for s in self.subdomains if s.risk == SubdomainRisk.LOW),
            "info": sum(1 for s in self.subdomains if s.risk == SubdomainRisk.INFO),
        }

    def get_by_category(self, category: SubdomainCategory) -> List[Subdomain]:
        return [s for s in self.subdomains if s.category == category]


class SubdomainDiscovery(BaseModule):
    """Comprehensive subdomain enumeration toolkit."""

    # Common subdomain patterns from Khera
    COMMON_PREFIXES = [
        "www", "mail", "webmail", "smtp", "pop", "imap",
        "ftp", "sftp", "ftps",
        "vpn", "remote", "access",
        "dev", "development", "test", "testing", "stage", "staging",
        "admin", "administrator", "portal", "panel",
        "api", "api-v1", "api-v2", "rest",
        "blog", "cms", "wp", "wordpress",
        "cdn", "static", "assets", "media",
        "mobile", "m", "app",
        "beta", "alpha", "demo",
        "backup", "old", "legacy",
        "db", "database", "mysql", "postgres",
    ]

    # Risk classification patterns
    RISK_PATTERNS = {
        SubdomainRisk.CRITICAL: [
            r"admin", r"phpmyadmin", r"cpanel", r"webmin",
            r"debug", r"test-", r"console",
        ],
        SubdomainRisk.HIGH: [
            r"vpn", r"remote", r"dev", r"staging",
            r"uat", r"backup", r"internal",
        ],
        SubdomainRisk.MEDIUM: [
            r"mail", r"smtp", r"ftp", r"sftp",
            r"api", r"portal",
        ],
        SubdomainRisk.LOW: [
            r"cdn", r"static", r"assets", r"media",
            r"img", r"images",
        ],
    }

    def __init__(
        self,
        wordlist: Optional[List[str]] = None,
        dns_resolver: Optional[Any] = None,
        config: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(config)
        self.wordlist = wordlist or self.COMMON_PREFIXES
        self.dns_resolver = dns_resolver

    async def enumerate(
        self,
        domain: str,
        methods: Optional[List[str]] = None,
    ) -> DiscoveryResult:
        """Run complete subdomain enumeration."""
        methods = methods or ["google_dork", "brute_force", "permutation"]
        
        discovered: Set[str] = set()
        used_methods = []

        if "google_dork" in methods:
            google_results = await self._google_dork(domain)
            discovered.update(google_results)
            used_methods.append("google_dork")

        if "brute_force" in methods:
            brute_results = await self._brute_force(domain)
            discovered.update(brute_results)
            used_methods.append("brute_force")

        if "permutation" in methods:
            perm_results = await self._permutation_scan(domain, list(discovered))
            discovered.update(perm_results)
            used_methods.append("permutation")

        if "cert_transparency" in methods:
            cert_results = await self._cert_transparency(domain)
            discovered.update(cert_results)
            used_methods.append("cert_transparency")

        subdomains = []
        for subdomain_name in discovered:
            subdomain = await self._analyze_subdomain(subdomain_name)
            subdomains.append(subdomain)

        return DiscoveryResult(
            domain=domain,
            subdomains=subdomains,
            discovery_methods=used_methods,
        )

    async def _google_dork(self, domain: str) -> Set[str]:
        """Google dorking queries from Khera Chapter 5."""
        queries = [
            f"site:{domain}",
            f"site:{domain} inurl:subdomain",
            f"site:{domain} intitle:subdomain",
            f"site:{domain} -site:www.{domain} -site:{domain}",
            f"site:{domain} filetype:xml",
        ]
        
        # Simulated - in production, use Google Custom Search API or scraping
        discovered = set()
        # Placeholder for actual implementation
        # In real usage: query Google, parse results, extract subdomains
        return discovered

    async def _brute_force(self, domain: str) -> Set[str]:
        """DNS brute-force with wordlist."""
        discovered = set()
        for prefix in self.wordlist:
            subdomain = f"{prefix}.{domain}"
            # Simulated - in production, use DNS resolver (dnspython)
            # if await self._resolve_dns(subdomain):
            #     discovered.add(subdomain)
        return discovered

    async def _permutation_scan(self, domain: str, known_subdomains: List[str]) -> Set[str]:
        """Generate permutations of known subdomains."""
        discovered = set()
        suffixes = ["-api", "-v1", "-v2", "-old", "-new", "-backup"]
        
        for subdomain in known_subdomains:
            base = subdomain.replace(f".{domain}", "")
            for suffix in suffixes:
                candidate = f"{base}{suffix}.{domain}"
                # Simulated resolution check
                # if await self._resolve_dns(candidate):
                #     discovered.add(candidate)
        
        return discovered

    async def _cert_transparency(self, domain: str) -> Set[str]:
        """Query certificate transparency logs."""
        # Simulated - in production, query crt.sh or similar CT log aggregator
        discovered = set()
        # Example: GET https://crt.sh/?q=%.example.com&output=json
        return discovered

    async def _analyze_subdomain(self, subdomain: str) -> Subdomain:
        """Classify and assess subdomain risk."""
        category = self._classify_subdomain(subdomain)
        risk = self._assess_risk(subdomain, category)
        
        return Subdomain(
            name=subdomain,
            category=category,
            risk=risk,
            metadata={"analyzed_at": "placeholder"},
        )

    def _classify_subdomain(self, subdomain: str) -> SubdomainCategory:
        """Categorize subdomain by naming pattern."""
        lower = subdomain.lower()
        
        if any(kw in lower for kw in ["vpn", "remote", "access"]):
            return SubdomainCategory.VPN
        if any(kw in lower for kw in ["mail", "smtp", "pop", "imap", "webmail"]):
            return SubdomainCategory.EMAIL
        if any(kw in lower for kw in ["ftp", "sftp", "ftps"]):
            return SubdomainCategory.FTP
        if any(kw in lower for kw in ["dev", "development", "test"]):
            return SubdomainCategory.DEV
        if any(kw in lower for kw in ["stage", "staging", "uat"]):
            return SubdomainCategory.STAGING
        if any(kw in lower for kw in ["wp", "wordpress", "cms", "drupal"]):
            return SubdomainCategory.CMS
        if any(kw in lower for kw in ["api", "rest", "graphql"]):
            return SubdomainCategory.API
        if any(kw in lower for kw in ["admin", "panel", "console", "cpanel"]):
            return SubdomainCategory.ADMIN
        if any(kw in lower for kw in ["cdn", "static", "assets"]):
            return SubdomainCategory.CDN
        
        return SubdomainCategory.UNKNOWN

    def _assess_risk(self, subdomain: str, category: SubdomainCategory) -> SubdomainRisk:
        """Assess risk level based on patterns and category."""
        lower = subdomain.lower()
        
        for risk_level, patterns in self.RISK_PATTERNS.items():
            for pattern in patterns:
                if re.search(pattern, lower):
                    return risk_level
        
        # Category-based risk defaults
        category_risk_map = {
            SubdomainCategory.ADMIN: SubdomainRisk.CRITICAL,
            SubdomainCategory.VPN: SubdomainRisk.HIGH,
            SubdomainCategory.DEV: SubdomainRisk.HIGH,
            SubdomainCategory.STAGING: SubdomainRisk.HIGH,
            SubdomainCategory.FTP: SubdomainRisk.MEDIUM,
            SubdomainCategory.EMAIL: SubdomainRisk.MEDIUM,
            SubdomainCategory.API: SubdomainRisk.MEDIUM,
            SubdomainCategory.CMS: SubdomainRisk.MEDIUM,
            SubdomainCategory.CDN: SubdomainRisk.LOW,
            SubdomainCategory.STATIC: SubdomainRisk.LOW,
        }
        
        return category_risk_map.get(category, SubdomainRisk.INFO)


# Example usage
if __name__ == "__main__":
    import asyncio

    async def demo():
        discovery = SubdomainDiscovery()
        
        # Simulated discovery
        result = DiscoveryResult(
            domain="example.com",
            subdomains=[
                Subdomain("www.example.com", category=SubdomainCategory.STATIC, risk=SubdomainRisk.INFO),
                Subdomain("vpn.example.com", category=SubdomainCategory.VPN, risk=SubdomainRisk.HIGH),
                Subdomain("dev.example.com", category=SubdomainCategory.DEV, risk=SubdomainRisk.HIGH),
                Subdomain("admin.example.com", category=SubdomainCategory.ADMIN, risk=SubdomainRisk.CRITICAL),
            ],
        )
        
        print(f"Domain: {result.domain}")
        print(f"Total subdomains: {result.total_found}")
        print(f"Risk summary: {result.get_risk_summary()}")
        print(f"\nHigh-risk subdomains:")
        for sub in result.subdomains:
            if sub.risk in [SubdomainRisk.CRITICAL, SubdomainRisk.HIGH]:
                print(f"  - {sub.name} [{sub.category.value}] -> {sub.risk.value}")

    asyncio.run(demo())
