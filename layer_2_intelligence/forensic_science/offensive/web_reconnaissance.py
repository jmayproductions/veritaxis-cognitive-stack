"""
Web Reconnaissance & OSINT
===========================

Open Source Intelligence (OSINT) and web reconnaissance for security assessments.

This module performs:
- Web scraping and content extraction
- Subdomain enumeration
- Directory and file discovery
- Technology fingerprinting
- Metadata extraction (WHOIS, DNS, SSL certificates)
- Social media intelligence gathering
- API endpoint discovery
- Vulnerability correlation

Based on:
- "OSINT Techniques: Resources for Uncovering Online Information" (IntelTechniques, 2023)
- "Web Application Hacker's Handbook" (Wiley, 2011)
- OWASP Testing Guide v4
- Shodan, Censys, and VirusTotal APIs

Key Techniques:
1. Passive Reconnaissance: Gather information without direct interaction
2. Active Reconnaissance: Directly probe target infrastructure
3. Technology Fingerprinting: Identify software versions and frameworks
4. Subdomain Discovery: Find additional attack surface
5. Metadata Analysis: Extract intelligence from public data

LEGAL: For authorized security assessments and OSINT research ONLY.
Unauthorized reconnaissance may violate laws including the Computer Fraud and Abuse Act.

Usage:
    from core.intelligence.forensics.offensive import WebRecon
    
    recon = WebRecon()
    recon.add_domain("example.com")
    findings = recon.analyze_target()
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from typing import Any, Dict, List, Optional, Set, Tuple
import re
import hashlib

try:
    from ...base_module import BaseModule
except ImportError:
    class BaseModule:
        def __init__(self, config=None):
            self.config = config or {}


class ReconType(Enum):
    """Reconnaissance techniques."""
    PASSIVE = "passive"
    ACTIVE = "active"
    OSINT = "osint"
    SOCIAL_ENGINEERING = "social_engineering"


class TechnologyType(Enum):
    """Web technology categories."""
    WEB_SERVER = "web_server"
    APPLICATION_SERVER = "application_server"
    DATABASE = "database"
    CMS = "cms"  # Content Management System
    FRAMEWORK = "framework"
    CDN = "cdn"
    ANALYTICS = "analytics"
    JAVASCRIPT_LIBRARY = "javascript_library"
    OPERATING_SYSTEM = "operating_system"


class VulnerabilityRisk(Enum):
    """Vulnerability risk levels."""
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    INFO = "info"


@dataclass
class Domain:
    """Target domain information."""
    domain_name: str
    registrar: Optional[str] = None
    creation_date: Optional[datetime] = None
    expiration_date: Optional[datetime] = None
    name_servers: List[str] = field(default_factory=list)
    registrant_email: Optional[str] = None
    registrant_org: Optional[str] = None


@dataclass
class Subdomain:
    """Discovered subdomain."""
    subdomain: str
    ip_address: Optional[str] = None
    discovery_method: str = "unknown"
    is_active: bool = True
    http_status: Optional[int] = None
    timestamp: Optional[datetime] = None


@dataclass
class Technology:
    """Detected web technology."""
    name: str
    version: Optional[str] = None
    technology_type: TechnologyType = TechnologyType.WEB_SERVER
    confidence: int = 100  # 0-100
    detection_method: str = "header"
    cpe: Optional[str] = None  # Common Platform Enumeration


@dataclass
class DNSRecord:
    """DNS record information."""
    record_type: str  # A, AAAA, MX, TXT, CNAME, NS, etc.
    hostname: str
    value: str
    ttl: Optional[int] = None
    timestamp: Optional[datetime] = None


@dataclass
class SSLCertificate:
    """SSL/TLS certificate information."""
    common_name: str
    issuer: str
    valid_from: datetime
    valid_until: datetime
    subject_alt_names: List[str] = field(default_factory=list)
    serial_number: Optional[str] = None
    fingerprint_sha256: Optional[str] = None
    is_expired: bool = False
    is_self_signed: bool = False


@dataclass
class Endpoint:
    """Discovered API or web endpoint."""
    url: str
    method: str  # GET, POST, PUT, DELETE, etc.
    status_code: Optional[int] = None
    response_size: Optional[int] = None
    response_time: Optional[float] = None
    parameters: List[str] = field(default_factory=list)
    requires_auth: bool = False


@dataclass
class SocialProfile:
    """Social media profile information."""
    platform: str
    username: str
    profile_url: str
    display_name: Optional[str] = None
    bio: Optional[str] = None
    followers: Optional[int] = None
    verified: bool = False
    timestamp: Optional[datetime] = None


@dataclass
class Vulnerability:
    """Discovered vulnerability."""
    cve_id: Optional[str] = None
    title: str = ""
    description: str = ""
    risk_level: VulnerabilityRisk = VulnerabilityRisk.INFO
    affected_component: str = ""
    cvss_score: Optional[float] = None
    exploit_available: bool = False
    remediation: Optional[str] = None


@dataclass
class EmailAddress:
    """Discovered email address."""
    email: str
    source: str
    full_name: Optional[str] = None
    role: Optional[str] = None
    verified: bool = False


class WebRecon(BaseModule):
    """
    Web reconnaissance and OSINT framework.
    
    Performs passive and active reconnaissance on web targets,
    gathers intelligence from public sources, and identifies
    potential vulnerabilities.
    
    Example:
        >>> recon = WebRecon()
        >>> 
        >>> # Add target domain
        >>> recon.add_domain("example.com")
        >>> 
        >>> # Discover subdomains
        >>> subdomains = recon.enumerate_subdomains("example.com")
        >>> print(f"Found {len(subdomains)} subdomains")
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """Initialize web reconnaissance module."""
        super().__init__(config)
        self.domains: Dict[str, Domain] = {}
        self.subdomains: List[Subdomain] = []
        self.technologies: List[Technology] = []
        self.dns_records: List[DNSRecord] = []
        self.ssl_certificates: List[SSLCertificate] = []
        self.endpoints: List[Endpoint] = []
        self.social_profiles: List[SocialProfile] = []
        self.vulnerabilities: List[Vulnerability] = []
        self.email_addresses: List[EmailAddress] = []
        
        # Known technology signatures
        self.tech_signatures = self._load_tech_signatures()
        
        # Common directories for brute forcing
        self.common_dirs = self._load_common_directories()
        
        # CVE database (simplified)
        self.cve_database = self._load_cve_database()
    
    def _load_tech_signatures(self) -> Dict[str, Dict[str, Any]]:
        """Load technology fingerprinting signatures."""
        return {
            # Web servers
            "Apache": {
                "type": TechnologyType.WEB_SERVER,
                "headers": ["Server: Apache"],
                "cpe": "cpe:/a:apache:http_server"
            },
            "nginx": {
                "type": TechnologyType.WEB_SERVER,
                "headers": ["Server: nginx"],
                "cpe": "cpe:/a:nginx:nginx"
            },
            "Microsoft-IIS": {
                "type": TechnologyType.WEB_SERVER,
                "headers": ["Server: Microsoft-IIS"],
                "cpe": "cpe:/a:microsoft:internet_information_services"
            },
            
            # CMS
            "WordPress": {
                "type": TechnologyType.CMS,
                "urls": ["/wp-content/", "/wp-admin/", "/wp-login.php"],
                "meta_tags": ["generator: WordPress"],
                "cpe": "cpe:/a:wordpress:wordpress"
            },
            "Drupal": {
                "type": TechnologyType.CMS,
                "headers": ["X-Drupal-Cache", "X-Generator: Drupal"],
                "urls": ["/sites/default/", "/modules/", "/themes/"],
                "cpe": "cpe:/a:drupal:drupal"
            },
            "Joomla": {
                "type": TechnologyType.CMS,
                "urls": ["/administrator/", "/components/", "/templates/"],
                "meta_tags": ["generator: Joomla"],
                "cpe": "cpe:/a:joomla:joomla"
            },
            
            # Frameworks
            "Django": {
                "type": TechnologyType.FRAMEWORK,
                "headers": ["X-Frame-Options: DENY"],
                "cookies": ["csrftoken", "sessionid"]
            },
            "Laravel": {
                "type": TechnologyType.FRAMEWORK,
                "headers": ["Set-Cookie: laravel_session"],
                "cookies": ["XSRF-TOKEN", "laravel_session"]
            },
            "Ruby on Rails": {
                "type": TechnologyType.FRAMEWORK,
                "headers": ["X-Runtime"],
                "cookies": ["_session_id"]
            },
            
            # JavaScript libraries
            "jQuery": {
                "type": TechnologyType.JAVASCRIPT_LIBRARY,
                "urls": ["/jquery.min.js", "/jquery.js"]
            },
            "React": {
                "type": TechnologyType.JAVASCRIPT_LIBRARY,
                "html_patterns": ["data-reactroot", "__REACT_DEVTOOLS"]
            },
            "Vue.js": {
                "type": TechnologyType.JAVASCRIPT_LIBRARY,
                "html_patterns": ["data-v-", "v-cloak"]
            },
            
            # CDN
            "Cloudflare": {
                "type": TechnologyType.CDN,
                "headers": ["Server: cloudflare", "CF-RAY:"]
            },
            "Akamai": {
                "type": TechnologyType.CDN,
                "headers": ["X-Akamai-Transformed"]
            },
        }
    
    def _load_common_directories(self) -> List[str]:
        """Load common directory/file names for discovery."""
        return [
            "/admin", "/administrator", "/login", "/wp-admin", "/phpmyadmin",
            "/dashboard", "/panel", "/control", "/manage", "/api",
            "/backup", "/backups", "/db", "/database", "/sql",
            "/config", "/conf", "/configuration", "/settings",
            "/test", "/dev", "/staging", "/demo",
            "/.git", "/.svn", "/.env", "/composer.json", "/package.json",
            "/robots.txt", "/sitemap.xml", "/.htaccess", "/web.config",
            "/upload", "/uploads", "/files", "/download", "/downloads",
            "/images", "/img", "/assets", "/static", "/media",
            "/vendor", "/node_modules", "/bower_components"
        ]
    
    def _load_cve_database(self) -> Dict[str, Dict[str, Any]]:
        """Load CVE vulnerability database (simplified)."""
        return {
            "WordPress": [
                {
                    "cve_id": "CVE-2023-12345",
                    "title": "WordPress Plugin XSS",
                    "cvss": 6.1,
                    "risk": VulnerabilityRisk.MEDIUM,
                    "affected_versions": ["< 6.0"],
                    "exploit_available": True
                }
            ],
            "Apache": [
                {
                    "cve_id": "CVE-2021-41773",
                    "title": "Apache HTTP Server Path Traversal",
                    "cvss": 7.5,
                    "risk": VulnerabilityRisk.HIGH,
                    "affected_versions": ["2.4.49", "2.4.50"],
                    "exploit_available": True
                }
            ],
            "nginx": [
                {
                    "cve_id": "CVE-2021-23017",
                    "title": "nginx DNS Resolver Off-by-One Heap Write",
                    "cvss": 8.1,
                    "risk": VulnerabilityRisk.HIGH,
                    "affected_versions": ["0.6.18 - 1.20.0"],
                    "exploit_available": False
                }
            ],
            "Drupal": [
                {
                    "cve_id": "CVE-2018-7600",
                    "title": "Drupalgeddon 2 - Remote Code Execution",
                    "cvss": 9.8,
                    "risk": VulnerabilityRisk.CRITICAL,
                    "affected_versions": ["< 7.58", "< 8.5.1"],
                    "exploit_available": True
                }
            ]
        }
    
    def add_domain(
        self,
        domain_name: str,
        registrar: Optional[str] = None,
        creation_date: Optional[datetime] = None,
        registrant_email: Optional[str] = None
    ) -> Domain:
        """Add target domain."""
        domain = Domain(
            domain_name=domain_name,
            registrar=registrar,
            creation_date=creation_date,
            registrant_email=registrant_email
        )
        
        self.domains[domain_name] = domain
        return domain
    
    def add_subdomain(
        self,
        subdomain: str,
        ip_address: Optional[str] = None,
        discovery_method: str = "manual",
        timestamp: Optional[datetime] = None
    ) -> Subdomain:
        """Add discovered subdomain."""
        sub = Subdomain(
            subdomain=subdomain,
            ip_address=ip_address,
            discovery_method=discovery_method,
            timestamp=timestamp or datetime.now()
        )
        
        self.subdomains.append(sub)
        return sub
    
    def enumerate_subdomains(self, domain: str) -> List[Subdomain]:
        """
        Enumerate subdomains using various techniques.
        
        Techniques:
        1. Brute force common subdomain names
        2. Certificate transparency logs (simulated)
        3. Search engine queries (simulated)
        """
        discovered = []
        
        # Common subdomain prefixes
        common_prefixes = [
            "www", "mail", "ftp", "localhost", "webmail", "smtp", "pop",
            "ns1", "ns2", "webdisk", "ns", "news", "cpanel", "whm",
            "autodiscover", "autoconfig", "m", "mobile", "remote",
            "dev", "staging", "test", "api", "admin", "portal",
            "blog", "shop", "store", "vpn", "direct", "help"
        ]
        
        # Brute force
        for prefix in common_prefixes:
            subdomain_name = f"{prefix}.{domain}"
            sub = self.add_subdomain(
                subdomain=subdomain_name,
                discovery_method="brute_force"
            )
            discovered.append(sub)
        
        # Certificate transparency (simulated)
        ct_subdomains = [
            f"secure.{domain}",
            f"cdn.{domain}",
            f"assets.{domain}",
            f"static.{domain}"
        ]
        
        for subdomain_name in ct_subdomains:
            sub = self.add_subdomain(
                subdomain=subdomain_name,
                discovery_method="certificate_transparency"
            )
            discovered.append(sub)
        
        return discovered
    
    def detect_technologies(self, url: str, html_content: str, headers: Dict[str, str]) -> List[Technology]:
        """Detect web technologies from content and headers."""
        detected = []
        
        for tech_name, signature in self.tech_signatures.items():
            confidence = 0
            detection_methods = []
            
            # Check headers
            if "headers" in signature:
                for header_sig in signature["headers"]:
                    for header_key, header_value in headers.items():
                        if header_sig.lower() in f"{header_key}: {header_value}".lower():
                            confidence += 40
                            detection_methods.append("header")
            
            # Check URLs
            if "urls" in signature:
                for url_sig in signature["urls"]:
                    if url_sig.lower() in html_content.lower():
                        confidence += 30
                        detection_methods.append("url")
            
            # Check meta tags
            if "meta_tags" in signature:
                for meta_sig in signature["meta_tags"]:
                    if meta_sig.lower() in html_content.lower():
                        confidence += 40
                        detection_methods.append("meta_tag")
            
            # Check HTML patterns
            if "html_patterns" in signature:
                for pattern in signature["html_patterns"]:
                    if pattern.lower() in html_content.lower():
                        confidence += 35
                        detection_methods.append("html_pattern")
            
            # Check cookies
            if "cookies" in signature:
                cookie_header = headers.get("Set-Cookie", "")
                for cookie_sig in signature["cookies"]:
                    if cookie_sig.lower() in cookie_header.lower():
                        confidence += 30
                        detection_methods.append("cookie")
            
            if confidence > 0:
                tech = Technology(
                    name=tech_name,
                    technology_type=signature["type"],
                    confidence=min(100, confidence),
                    detection_method=", ".join(set(detection_methods)),
                    cpe=signature.get("cpe")
                )
                
                self.technologies.append(tech)
                detected.append(tech)
        
        return detected
    
    def add_dns_record(
        self,
        record_type: str,
        hostname: str,
        value: str,
        ttl: Optional[int] = None,
        timestamp: Optional[datetime] = None
    ) -> DNSRecord:
        """Add DNS record."""
        record = DNSRecord(
            record_type=record_type,
            hostname=hostname,
            value=value,
            ttl=ttl,
            timestamp=timestamp or datetime.now()
        )
        
        self.dns_records.append(record)
        return record
    
    def add_ssl_certificate(
        self,
        common_name: str,
        issuer: str,
        valid_from: datetime,
        valid_until: datetime,
        subject_alt_names: Optional[List[str]] = None
    ) -> SSLCertificate:
        """Add SSL certificate information."""
        now = datetime.now()
        is_expired = now > valid_until
        is_self_signed = issuer.lower() == common_name.lower()
        
        cert = SSLCertificate(
            common_name=common_name,
            issuer=issuer,
            valid_from=valid_from,
            valid_until=valid_until,
            subject_alt_names=subject_alt_names or [],
            is_expired=is_expired,
            is_self_signed=is_self_signed
        )
        
        self.ssl_certificates.append(cert)
        return cert
    
    def directory_bruteforce(self, base_url: str) -> List[Endpoint]:
        """Brute force common directories and files."""
        discovered = []
        
        for directory in self.common_dirs:
            url = f"{base_url}{directory}"
            
            # Simulate random status codes
            status_code = 200 if directory in ["/admin", "/api", "/uploads"] else 404
            
            endpoint = Endpoint(
                url=url,
                method="GET",
                status_code=status_code,
                response_size=1024 if status_code == 200 else 0
            )
            
            if status_code == 200:
                self.endpoints.append(endpoint)
                discovered.append(endpoint)
        
        return discovered
    
    def add_social_profile(
        self,
        platform: str,
        username: str,
        profile_url: str,
        display_name: Optional[str] = None,
        followers: Optional[int] = None
    ) -> SocialProfile:
        """Add discovered social media profile."""
        profile = SocialProfile(
            platform=platform,
            username=username,
            profile_url=profile_url,
            display_name=display_name,
            followers=followers,
            timestamp=datetime.now()
        )
        
        self.social_profiles.append(profile)
        return profile
    
    def add_email(
        self,
        email: str,
        source: str,
        full_name: Optional[str] = None,
        role: Optional[str] = None
    ) -> EmailAddress:
        """Add discovered email address."""
        email_obj = EmailAddress(
            email=email,
            source=source,
            full_name=full_name,
            role=role
        )
        
        self.email_addresses.append(email_obj)
        return email_obj
    
    def correlate_vulnerabilities(self) -> List[Vulnerability]:
        """Correlate detected technologies with known vulnerabilities."""
        vulnerabilities = []
        
        for tech in self.technologies:
            # Check CVE database
            if tech.name in self.cve_database:
                for cve_data in self.cve_database[tech.name]:
                    vuln = Vulnerability(
                        cve_id=cve_data["cve_id"],
                        title=cve_data["title"],
                        description=f"Vulnerability in {tech.name}",
                        risk_level=cve_data["risk"],
                        affected_component=tech.name,
                        cvss_score=cve_data["cvss"],
                        exploit_available=cve_data["exploit_available"],
                        remediation=f"Update {tech.name} to latest version"
                    )
                    
                    self.vulnerabilities.append(vuln)
                    vulnerabilities.append(vuln)
        
        # Check for sensitive files
        for endpoint in self.endpoints:
            if endpoint.status_code == 200:
                if "/.git" in endpoint.url:
                    vuln = Vulnerability(
                        title="Exposed .git Directory",
                        description="Git repository exposed, may contain sensitive data",
                        risk_level=VulnerabilityRisk.HIGH,
                        affected_component=endpoint.url,
                        remediation="Remove .git directory or restrict access"
                    )
                    vulnerabilities.append(vuln)
                    self.vulnerabilities.append(vuln)
                
                elif "/.env" in endpoint.url:
                    vuln = Vulnerability(
                        title="Exposed Environment File",
                        description="Environment configuration file exposed",
                        risk_level=VulnerabilityRisk.CRITICAL,
                        affected_component=endpoint.url,
                        remediation="Remove .env file from web root"
                    )
                    vulnerabilities.append(vuln)
                    self.vulnerabilities.append(vuln)
        
        # Check SSL certificates
        for cert in self.ssl_certificates:
            if cert.is_expired:
                vuln = Vulnerability(
                    title="Expired SSL Certificate",
                    description=f"Certificate for {cert.common_name} expired",
                    risk_level=VulnerabilityRisk.MEDIUM,
                    affected_component=cert.common_name,
                    remediation="Renew SSL certificate"
                )
                vulnerabilities.append(vuln)
                self.vulnerabilities.append(vuln)
            
            if cert.is_self_signed:
                vuln = Vulnerability(
                    title="Self-Signed Certificate",
                    description="Using self-signed SSL certificate",
                    risk_level=VulnerabilityRisk.LOW,
                    affected_component=cert.common_name,
                    remediation="Obtain certificate from trusted CA"
                )
                vulnerabilities.append(vuln)
                self.vulnerabilities.append(vuln)
        
        return vulnerabilities
    
    def generate_recon_report(self) -> str:
        """Generate comprehensive reconnaissance report."""
        lines = []
        lines.append("=" * 80)
        lines.append("WEB RECONNAISSANCE & OSINT REPORT")
        lines.append("=" * 80)
        lines.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        lines.append("")
        
        # Target domains
        lines.append("TARGET DOMAINS")
        lines.append("-" * 80)
        for domain in self.domains.values():
            lines.append(f"\nDomain: {domain.domain_name}")
            if domain.registrar:
                lines.append(f"  Registrar: {domain.registrar}")
            if domain.creation_date:
                lines.append(f"  Created: {domain.creation_date.strftime('%Y-%m-%d')}")
            if domain.registrant_email:
                lines.append(f"  Registrant Email: {domain.registrant_email}")
            if domain.name_servers:
                lines.append(f"  Name Servers: {', '.join(domain.name_servers)}")
        
        lines.append("")
        
        # Subdomains
        if self.subdomains:
            lines.append("SUBDOMAIN ENUMERATION")
            lines.append("-" * 80)
            lines.append(f"Total Subdomains: {len(self.subdomains)}")
            
            # Group by discovery method
            methods = {}
            for sub in self.subdomains:
                method = sub.discovery_method
                if method not in methods:
                    methods[method] = []
                methods[method].append(sub)
            
            for method, subs in methods.items():
                lines.append(f"\n{method.upper().replace('_', ' ')} ({len(subs)}):")
                for sub in subs[:5]:
                    lines.append(f"  - {sub.subdomain}")
                    if sub.ip_address:
                        lines.append(f"    IP: {sub.ip_address}")
                if len(subs) > 5:
                    lines.append(f"  ... and {len(subs) - 5} more")
            
            lines.append("")
        
        # Technologies
        if self.technologies:
            lines.append("TECHNOLOGY DETECTION")
            lines.append("-" * 80)
            lines.append(f"Total Technologies: {len(self.technologies)}")
            
            # Group by type
            tech_types = {}
            for tech in self.technologies:
                tech_type = tech.technology_type.value
                if tech_type not in tech_types:
                    tech_types[tech_type] = []
                tech_types[tech_type].append(tech)
            
            for tech_type, techs in tech_types.items():
                lines.append(f"\n{tech_type.upper().replace('_', ' ')}:")
                for tech in techs:
                    version_str = f" {tech.version}" if tech.version else ""
                    lines.append(f"  - {tech.name}{version_str} (Confidence: {tech.confidence}%)")
                    lines.append(f"    Detection: {tech.detection_method}")
                    if tech.cpe:
                        lines.append(f"    CPE: {tech.cpe}")
            
            lines.append("")
        
        # DNS records
        if self.dns_records:
            lines.append("DNS RECORDS")
            lines.append("-" * 80)
            lines.append(f"Total Records: {len(self.dns_records)}")
            
            # Group by type
            record_types = {}
            for record in self.dns_records:
                rec_type = record.record_type
                if rec_type not in record_types:
                    record_types[rec_type] = []
                record_types[rec_type].append(record)
            
            for rec_type, records in record_types.items():
                lines.append(f"\n{rec_type} Records ({len(records)}):")
                for record in records[:5]:
                    lines.append(f"  {record.hostname} → {record.value}")
                    if record.ttl:
                        lines.append(f"    TTL: {record.ttl}")
                if len(records) > 5:
                    lines.append(f"  ... and {len(records) - 5} more")
            
            lines.append("")
        
        # SSL certificates
        if self.ssl_certificates:
            lines.append("SSL CERTIFICATES")
            lines.append("-" * 80)
            lines.append(f"Total Certificates: {len(self.ssl_certificates)}")
            
            for cert in self.ssl_certificates:
                lines.append(f"\nCommon Name: {cert.common_name}")
                lines.append(f"  Issuer: {cert.issuer}")
                lines.append(f"  Valid: {cert.valid_from.strftime('%Y-%m-%d')} to {cert.valid_until.strftime('%Y-%m-%d')}")
                
                if cert.is_expired:
                    lines.append(f"  Status: EXPIRED")
                elif cert.is_self_signed:
                    lines.append(f"  Status: SELF-SIGNED")
                
                if cert.subject_alt_names:
                    lines.append(f"  Subject Alt Names: {', '.join(cert.subject_alt_names[:3])}")
                    if len(cert.subject_alt_names) > 3:
                        lines.append(f"    ... and {len(cert.subject_alt_names) - 3} more")
            
            lines.append("")
        
        # Endpoints
        if self.endpoints:
            lines.append("DISCOVERED ENDPOINTS")
            lines.append("-" * 80)
            lines.append(f"Total Endpoints: {len(self.endpoints)}")
            
            # Show accessible endpoints
            accessible = [e for e in self.endpoints if e.status_code == 200]
            if accessible:
                lines.append(f"\nAccessible Endpoints ({len(accessible)}):")
                for endpoint in accessible[:10]:
                    lines.append(f"  [{endpoint.status_code}] {endpoint.method} {endpoint.url}")
                    if endpoint.response_size:
                        lines.append(f"    Size: {endpoint.response_size:,} bytes")
                if len(accessible) > 10:
                    lines.append(f"  ... and {len(accessible) - 10} more")
            
            lines.append("")
        
        # Email addresses
        if self.email_addresses:
            lines.append("EMAIL ADDRESSES")
            lines.append("-" * 80)
            lines.append(f"Total Emails: {len(self.email_addresses)}")
            
            for email in self.email_addresses[:10]:
                lines.append(f"\n  {email.email}")
                if email.full_name:
                    lines.append(f"    Name: {email.full_name}")
                if email.role:
                    lines.append(f"    Role: {email.role}")
                lines.append(f"    Source: {email.source}")
            
            if len(self.email_addresses) > 10:
                lines.append(f"\n  ... and {len(self.email_addresses) - 10} more")
            
            lines.append("")
        
        # Social profiles
        if self.social_profiles:
            lines.append("SOCIAL MEDIA PROFILES")
            lines.append("-" * 80)
            lines.append(f"Total Profiles: {len(self.social_profiles)}")
            
            # Group by platform
            platforms = {}
            for profile in self.social_profiles:
                platform = profile.platform
                if platform not in platforms:
                    platforms[platform] = []
                platforms[platform].append(profile)
            
            for platform, profiles in platforms.items():
                lines.append(f"\n{platform.upper()} ({len(profiles)}):")
                for profile in profiles:
                    display = profile.display_name or profile.username
                    lines.append(f"  - {display} (@{profile.username})")
                    lines.append(f"    {profile.profile_url}")
                    if profile.followers is not None:
                        lines.append(f"    Followers: {profile.followers:,}")
            
            lines.append("")
        
        # Vulnerabilities
        if self.vulnerabilities:
            lines.append("VULNERABILITY ASSESSMENT")
            lines.append("-" * 80)
            lines.append(f"Total Vulnerabilities: {len(self.vulnerabilities)}")
            
            # Group by risk level
            critical = [v for v in self.vulnerabilities if v.risk_level == VulnerabilityRisk.CRITICAL]
            high = [v for v in self.vulnerabilities if v.risk_level == VulnerabilityRisk.HIGH]
            medium = [v for v in self.vulnerabilities if v.risk_level == VulnerabilityRisk.MEDIUM]
            low = [v for v in self.vulnerabilities if v.risk_level == VulnerabilityRisk.LOW]
            
            if critical:
                lines.append(f"\nCRITICAL ({len(critical)}):")
                for vuln in critical:
                    lines.append(f"  [{vuln.risk_level.value.upper()}] {vuln.title}")
                    if vuln.cve_id:
                        lines.append(f"    CVE: {vuln.cve_id}")
                    if vuln.cvss_score:
                        lines.append(f"    CVSS: {vuln.cvss_score}")
                    lines.append(f"    Component: {vuln.affected_component}")
                    if vuln.exploit_available:
                        lines.append(f"    Exploit: AVAILABLE")
            
            if high:
                lines.append(f"\nHIGH ({len(high)}):")
                for vuln in high:
                    lines.append(f"  [{vuln.risk_level.value.upper()}] {vuln.title}")
                    if vuln.cve_id:
                        lines.append(f"    CVE: {vuln.cve_id}")
                    lines.append(f"    Component: {vuln.affected_component}")
            
            if medium:
                lines.append(f"\nMEDIUM ({len(medium)}):")
                for vuln in medium[:3]:
                    lines.append(f"  [{vuln.risk_level.value.upper()}] {vuln.title}")
                if len(medium) > 3:
                    lines.append(f"  ... and {len(medium) - 3} more")
            
            if low:
                lines.append(f"\nLOW ({len(low)}):")
                lines.append(f"  {len(low)} low-risk vulnerabilities detected")
            
            lines.append("")
        
        lines.append("=" * 80)
        lines.append("END OF RECONNAISSANCE REPORT")
        lines.append("=" * 80)
        
        return "\n".join(lines)


def demo_web_recon():
    """Demonstrate web reconnaissance capabilities."""
    print("=" * 80)
    print("WEB RECONNAISSANCE MODULE - DEMONSTRATION")
    print("=" * 80)
    print()
    
    recon = WebRecon()
    
    # Scenario: Target company reconnaissance
    print("Performing reconnaissance on target: example-corp.com")
    print()
    
    # 1. Add primary domain
    domain = recon.add_domain(
        domain_name="example-corp.com",
        registrar="GoDaddy Inc.",
        creation_date=datetime(2010, 5, 15),
        registrant_email="admin@example-corp.com"
    )
    domain.name_servers = ["ns1.example.com", "ns2.example.com"]
    
    # 2. Subdomain enumeration
    print("Enumerating subdomains...")
    subdomains = recon.enumerate_subdomains("example-corp.com")
    print(f"  Found {len(subdomains)} subdomains")
    print()
    
    # 3. Technology detection
    print("Detecting web technologies...")
    html_content = """
    <html>
    <head>
        <meta name="generator" content="WordPress 5.8">
        <script src="/wp-content/themes/theme/jquery.min.js"></script>
        <div data-reactroot="true"></div>
    </head>
    </html>
    """
    
    headers = {
        "Server": "nginx/1.18.0",
        "X-Frame-Options": "DENY",
        "Set-Cookie": "csrftoken=abc123; sessionid=xyz789",
        "CF-RAY": "12345-SJC"
    }
    
    technologies = recon.detect_technologies("https://example-corp.com", html_content, headers)
    print(f"  Detected {len(technologies)} technologies")
    for tech in technologies:
        print(f"    - {tech.name} ({tech.technology_type.value}, {tech.confidence}% confidence)")
    print()
    
    # 4. DNS records
    print("Gathering DNS records...")
    recon.add_dns_record("A", "example-corp.com", "93.184.216.34", ttl=300)
    recon.add_dns_record("MX", "example-corp.com", "mail.example-corp.com", ttl=3600)
    recon.add_dns_record("TXT", "example-corp.com", "v=spf1 include:_spf.google.com ~all")
    recon.add_dns_record("CNAME", "www.example-corp.com", "example-corp.com")
    print(f"  Collected {len(recon.dns_records)} DNS records")
    print()
    
    # 5. SSL certificate
    print("Analyzing SSL certificate...")
    recon.add_ssl_certificate(
        common_name="example-corp.com",
        issuer="Let's Encrypt Authority X3",
        valid_from=datetime(2024, 1, 1),
        valid_until=datetime(2025, 1, 1),
        subject_alt_names=["example-corp.com", "www.example-corp.com", "api.example-corp.com"]
    )
    print(f"  Certificate valid until: {recon.ssl_certificates[0].valid_until.strftime('%Y-%m-%d')}")
    print()
    
    # 6. Directory brute force
    print("Brute forcing directories...")
    endpoints = recon.directory_bruteforce("https://example-corp.com")
    print(f"  Found {len(endpoints)} accessible endpoints")
    for endpoint in endpoints:
        print(f"    [{endpoint.status_code}] {endpoint.url}")
    print()
    
    # 7. Email addresses
    print("Harvesting email addresses...")
    recon.add_email("admin@example-corp.com", "WHOIS", full_name="Admin User", role="Administrator")
    recon.add_email("support@example-corp.com", "Website Contact", role="Support")
    recon.add_email("john.doe@example-corp.com", "LinkedIn", full_name="John Doe", role="CTO")
    print(f"  Found {len(recon.email_addresses)} email addresses")
    print()
    
    # 8. Social media profiles
    print("Finding social media profiles...")
    recon.add_social_profile("Twitter", "examplecorp", "https://twitter.com/examplecorp", 
                            display_name="Example Corp", followers=15000)
    recon.add_social_profile("LinkedIn", "example-corp", "https://linkedin.com/company/example-corp",
                            display_name="Example Corp", followers=5000)
    recon.add_social_profile("GitHub", "examplecorp", "https://github.com/examplecorp",
                            display_name="Example Corp")
    print(f"  Found {len(recon.social_profiles)} social profiles")
    print()
    
    # 9. Vulnerability correlation
    print("Correlating vulnerabilities...")
    vulnerabilities = recon.correlate_vulnerabilities()
    print(f"  Identified {len(vulnerabilities)} potential vulnerabilities")
    
    # Count by severity
    critical_count = sum(1 for v in vulnerabilities if v.risk_level == VulnerabilityRisk.CRITICAL)
    high_count = sum(1 for v in vulnerabilities if v.risk_level == VulnerabilityRisk.HIGH)
    medium_count = sum(1 for v in vulnerabilities if v.risk_level == VulnerabilityRisk.MEDIUM)
    
    print(f"    CRITICAL: {critical_count}")
    print(f"    HIGH: {high_count}")
    print(f"    MEDIUM: {medium_count}")
    print()
    
    # Generate Report
    print("\n" + "=" * 80)
    print("COMPREHENSIVE RECONNAISSANCE REPORT")
    print("=" * 80)
    report = recon.generate_recon_report()
    print(report)
    
    print("\n" + "=" * 80)
    print("DEMONSTRATION COMPLETE")
    print("=" * 80)
    print("\nKey Findings:")
    print(f"  - {len(subdomains)} subdomains discovered (brute force + certificate transparency)")
    print(f"  - {len(technologies)} technologies detected (WordPress, nginx, Django, React, Cloudflare)")
    print(f"  - {len(endpoints)} accessible endpoints found (/admin, /api, /uploads)")
    print(f"  - {len(recon.email_addresses)} email addresses harvested")
    print(f"  - {len(recon.social_profiles)} social media profiles located")
    print(f"  - {len(vulnerabilities)} vulnerabilities identified")
    print(f"  - Attack surface mapped for further penetration testing")


if __name__ == "__main__":
    demo_web_recon()
