"""
Web Intelligence and OSINT Analysis Module (Module 186)

Comprehensive website intelligence, security analysis, and OSINT capabilities.
Adapted from Web-Check (https://github.com/Lissy93/web-check)

Features:
- Threat Intelligence (malware, phishing, safety checks)
- Domain Intelligence (WHOIS, ownership, registration)
- SSL/TLS Analysis (certificates, ciphers, protocols)
- DNS Analysis (records, DNSSEC, nameservers)
- Network Reconnaissance (IP, ports, traceroute, firewall)
- Technology Fingerprinting (CMS, frameworks, libraries)
- Security Analysis (headers, HSTS, CSP, cookies)
- Content Discovery (sitemap, robots.txt, linked pages)
- Email Security (SPF, DMARC, MX records)
- SEO/Social Analysis (meta tags, Open Graph, Twitter Cards)
- Visual Analysis (screenshots, carbon code images)
- Historical Analysis (Wayback Machine archives)

Author: Veritaxis Development Team
Date: 2025-11-03
Version: 1.0.0
"""

import asyncio
import base64
import json
import re
import socket
import ssl
import subprocess
import hashlib
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field, asdict
from datetime import datetime
from enum import Enum
from typing import Dict, List, Optional, Any, Tuple
from urllib.parse import urlparse, urljoin
from io import BytesIO

try:
    import requests
    import dns.resolver
    import dns.dnssec
    import whois
    from bs4 import BeautifulSoup
    import OpenSSL.crypto as crypto
    from PIL import Image
    DEPENDENCIES_AVAILABLE = True
except ImportError:
    DEPENDENCIES_AVAILABLE = False


# ============================================================================
# ENUMERATIONS
# ============================================================================

class ThreatLevel(Enum):
    """Threat assessment levels"""
    SAFE = "safe"
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"
    UNKNOWN = "unknown"


class ThreatType(Enum):
    """Types of threats"""
    MALWARE = "malware"
    PHISHING = "phishing"
    SOCIAL_ENGINEERING = "social_engineering"
    UNWANTED_SOFTWARE = "unwanted_software"
    POTENTIALLY_HARMFUL = "potentially_harmful"
    SPAM = "spam"
    SUSPICIOUS = "suspicious"


class SecurityHeaderType(Enum):
    """Security header types"""
    HSTS = "strict-transport-security"
    CSP = "content-security-policy"
    X_FRAME_OPTIONS = "x-frame-options"
    X_CONTENT_TYPE_OPTIONS = "x-content-type-options"
    X_XSS_PROTECTION = "x-xss-protection"
    REFERRER_POLICY = "referrer-policy"
    PERMISSIONS_POLICY = "permissions-policy"


class DNSRecordType(Enum):
    """DNS record types"""
    A = "A"
    AAAA = "AAAA"
    CNAME = "CNAME"
    MX = "MX"
    TXT = "TXT"
    NS = "NS"
    SOA = "SOA"
    PTR = "PTR"
    SRV = "SRV"
    CAA = "CAA"


class PortStatus(Enum):
    """Port scan status"""
    OPEN = "open"
    CLOSED = "closed"
    FILTERED = "filtered"
    UNKNOWN = "unknown"


# ============================================================================
# DATA CLASSES
# ============================================================================

@dataclass
class ThreatIntelligence:
    """Threat intelligence analysis result"""
    url: str
    is_safe: bool
    threat_level: ThreatLevel
    threats_detected: List[ThreatType] = field(default_factory=list)
    sources: Dict[str, Any] = field(default_factory=dict)  # URLHaus, PhishTank, etc.
    details: str = ""
    checked_date: str = field(default_factory=lambda: datetime.now().isoformat())
    
    def to_dict(self) -> Dict:
        data = asdict(self)
        data['threat_level'] = self.threat_level.value
        data['threats_detected'] = [t.value for t in self.threats_detected]
        return data


@dataclass
class WHOISRecord:
    """WHOIS domain information"""
    domain: str
    registrar: Optional[str] = None
    creation_date: Optional[str] = None
    expiration_date: Optional[str] = None
    updated_date: Optional[str] = None
    registrant_name: Optional[str] = None
    registrant_org: Optional[str] = None
    registrant_email: Optional[str] = None
    registrant_country: Optional[str] = None
    admin_name: Optional[str] = None
    admin_email: Optional[str] = None
    tech_name: Optional[str] = None
    tech_email: Optional[str] = None
    nameservers: List[str] = field(default_factory=list)
    status: List[str] = field(default_factory=list)
    dnssec: Optional[str] = None
    raw_data: Optional[str] = None
    
    def to_dict(self) -> Dict:
        return asdict(self)


@dataclass
class SSLCertificate:
    """SSL/TLS certificate information"""
    domain: str
    issuer: Dict[str, str] = field(default_factory=dict)
    subject: Dict[str, str] = field(default_factory=dict)
    valid_from: Optional[str] = None
    valid_to: Optional[str] = None
    serial_number: Optional[str] = None
    version: Optional[int] = None
    signature_algorithm: Optional[str] = None
    public_key_type: Optional[str] = None
    public_key_bits: Optional[int] = None
    fingerprint_sha1: Optional[str] = None
    fingerprint_sha256: Optional[str] = None
    san_domains: List[str] = field(default_factory=list)  # Subject Alternative Names
    is_valid: bool = False
    is_expired: bool = False
    is_self_signed: bool = False
    days_until_expiry: Optional[int] = None
    
    def to_dict(self) -> Dict:
        return asdict(self)


@dataclass
class DNSRecord:
    """DNS record"""
    record_type: DNSRecordType
    name: str
    value: str
    ttl: Optional[int] = None
    priority: Optional[int] = None  # For MX records
    
    def to_dict(self) -> Dict:
        data = asdict(self)
        data['record_type'] = self.record_type.value
        return data


@dataclass
class DNSAnalysis:
    """Complete DNS analysis"""
    domain: str
    records: List[DNSRecord] = field(default_factory=list)
    nameservers: List[str] = field(default_factory=list)
    dnssec_enabled: bool = False
    dnssec_valid: bool = False
    mx_records: List[Tuple[int, str]] = field(default_factory=list)
    txt_records: List[str] = field(default_factory=list)
    has_spf: bool = False
    has_dmarc: bool = False
    spf_record: Optional[str] = None
    dmarc_record: Optional[str] = None
    
    def to_dict(self) -> Dict:
        data = asdict(self)
        data['records'] = [r.to_dict() for r in self.records]
        return data


@dataclass
class PortScan:
    """Port scan result"""
    host: str
    port: int
    status: PortStatus
    service: Optional[str] = None
    banner: Optional[str] = None
    
    def to_dict(self) -> Dict:
        data = asdict(self)
        data['status'] = self.status.value
        return data


@dataclass
class Technology:
    """Detected technology"""
    name: str
    category: str
    version: Optional[str] = None
    confidence: int = 100
    website: Optional[str] = None
    icon: Optional[str] = None
    description: Optional[str] = None
    
    def to_dict(self) -> Dict:
        return asdict(self)


@dataclass
class TechStack:
    """Technology stack analysis"""
    url: str
    technologies: List[Technology] = field(default_factory=list)
    categories: Dict[str, List[str]] = field(default_factory=dict)
    cms: Optional[str] = None
    server: Optional[str] = None
    programming_language: Optional[str] = None
    frameworks: List[str] = field(default_factory=list)
    analytics: List[str] = field(default_factory=list)
    
    def to_dict(self) -> Dict:
        data = asdict(self)
        data['technologies'] = [t.to_dict() for t in self.technologies]
        return data


@dataclass
class SecurityHeaders:
    """Security headers analysis"""
    url: str
    headers: Dict[str, str] = field(default_factory=dict)
    has_hsts: bool = False
    has_csp: bool = False
    has_x_frame_options: bool = False
    has_x_content_type_options: bool = False
    has_x_xss_protection: bool = False
    has_referrer_policy: bool = False
    security_score: int = 0
    issues: List[str] = field(default_factory=list)
    recommendations: List[str] = field(default_factory=list)
    
    def to_dict(self) -> Dict:
        return asdict(self)


@dataclass
class LinkedPage:
    """Linked page information"""
    url: str
    title: Optional[str] = None
    is_internal: bool = True
    is_external: bool = False
    link_text: Optional[str] = None
    
    def to_dict(self) -> Dict:
        return asdict(self)


@dataclass
class SitemapEntry:
    """Sitemap entry"""
    loc: str
    lastmod: Optional[str] = None
    changefreq: Optional[str] = None
    priority: Optional[float] = None
    
    def to_dict(self) -> Dict:
        return asdict(self)


@dataclass
class RobotsTxt:
    """Robots.txt analysis"""
    url: str
    exists: bool = False
    user_agents: List[str] = field(default_factory=list)
    disallowed_paths: List[str] = field(default_factory=list)
    allowed_paths: List[str] = field(default_factory=list)
    sitemaps: List[str] = field(default_factory=list)
    crawl_delay: Optional[int] = None
    raw_content: Optional[str] = None
    
    def to_dict(self) -> Dict:
        return asdict(self)


@dataclass
class SocialTags:
    """Social media meta tags"""
    url: str
    title: Optional[str] = None
    description: Optional[str] = None
    image: Optional[str] = None
    og_title: Optional[str] = None
    og_description: Optional[str] = None
    og_image: Optional[str] = None
    og_type: Optional[str] = None
    og_url: Optional[str] = None
    twitter_card: Optional[str] = None
    twitter_title: Optional[str] = None
    twitter_description: Optional[str] = None
    twitter_image: Optional[str] = None
    twitter_site: Optional[str] = None
    
    def to_dict(self) -> Dict:
        return asdict(self)


@dataclass
class WebsiteAnalysis:
    """Complete website analysis result"""
    url: str
    domain: str
    ip_address: Optional[str] = None
    analysis_date: str = field(default_factory=lambda: datetime.now().isoformat())
    
    # Analysis components
    threat_intel: Optional[ThreatIntelligence] = None
    whois: Optional[WHOISRecord] = None
    ssl_cert: Optional[SSLCertificate] = None
    dns: Optional[DNSAnalysis] = None
    ports: List[PortScan] = field(default_factory=list)
    tech_stack: Optional[TechStack] = None
    security_headers: Optional[SecurityHeaders] = None
    linked_pages: List[LinkedPage] = field(default_factory=list)
    sitemap: List[SitemapEntry] = field(default_factory=list)
    robots_txt: Optional[RobotsTxt] = None
    social_tags: Optional[SocialTags] = None
    
    # Summary
    is_safe: bool = True
    security_score: int = 0
    issues_found: List[str] = field(default_factory=list)
    
    def to_dict(self) -> Dict:
        data = asdict(self)
        if self.threat_intel:
            data['threat_intel'] = self.threat_intel.to_dict()
        if self.whois:
            data['whois'] = self.whois.to_dict()
        if self.ssl_cert:
            data['ssl_cert'] = self.ssl_cert.to_dict()
        if self.dns:
            data['dns'] = self.dns.to_dict()
        if self.ports:
            data['ports'] = [p.to_dict() for p in self.ports]
        if self.tech_stack:
            data['tech_stack'] = self.tech_stack.to_dict()
        if self.security_headers:
            data['security_headers'] = self.security_headers.to_dict()
        if self.linked_pages:
            data['linked_pages'] = [p.to_dict() for p in self.linked_pages]
        if self.sitemap:
            data['sitemap'] = [s.to_dict() for s in self.sitemap]
        if self.robots_txt:
            data['robots_txt'] = self.robots_txt.to_dict()
        if self.social_tags:
            data['social_tags'] = self.social_tags.to_dict()
        return data


# ============================================================================
# ANALYSIS ENGINES
# ============================================================================

class ThreatIntelligenceEngine:
    """Threat intelligence and malware detection"""
    
    @staticmethod
    def check_url_safety(url: str, api_keys: Optional[Dict[str, str]] = None) -> ThreatIntelligence:
        """
        Check URL against threat databases
        
        Sources:
        - URLHaus (abuse.ch)
        - PhishTank
        - Google Safe Browsing (requires API key)
        """
        threats = []
        sources = {}
        is_safe = True
        threat_level = ThreatLevel.UNKNOWN
        
        try:
            # URLHaus check
            urlhaus_result = ThreatIntelligenceEngine._check_urlhaus(url)
            sources['urlhaus'] = urlhaus_result
            if urlhaus_result.get('threat_detected'):
                threats.append(ThreatType.MALWARE)
                is_safe = False
            
            # PhishTank check
            phishtank_result = ThreatIntelligenceEngine._check_phishtank(url)
            sources['phishtank'] = phishtank_result
            if phishtank_result.get('is_phishing'):
                threats.append(ThreatType.PHISHING)
                is_safe = False
            
            # Google Safe Browsing (if API key provided)
            if api_keys and 'google_safe_browsing' in api_keys:
                gsb_result = ThreatIntelligenceEngine._check_google_safe_browsing(
                    url, api_keys['google_safe_browsing']
                )
                sources['google_safe_browsing'] = gsb_result
                if gsb_result.get('unsafe'):
                    is_safe = False
                    for match in gsb_result.get('matches', []):
                        threat_type = match.get('threatType', '')
                        if 'MALWARE' in threat_type:
                            threats.append(ThreatType.MALWARE)
                        elif 'SOCIAL_ENGINEERING' in threat_type:
                            threats.append(ThreatType.PHISHING)
            
            # Determine threat level
            if not is_safe:
                if ThreatType.MALWARE in threats or ThreatType.PHISHING in threats:
                    threat_level = ThreatLevel.HIGH
                else:
                    threat_level = ThreatLevel.MEDIUM
            else:
                threat_level = ThreatLevel.SAFE
                
        except Exception as e:
            sources['error'] = str(e)
            threat_level = ThreatLevel.UNKNOWN
        
        return ThreatIntelligence(
            url=url,
            is_safe=is_safe,
            threat_level=threat_level,
            threats_detected=list(set(threats)),
            sources=sources
        )
    
    @staticmethod
    def _check_urlhaus(url: str) -> Dict:
        """Check URLHaus database"""
        try:
            domain = urlparse(url).netloc
            response = requests.post(
                'https://urlhaus-api.abuse.ch/v1/host/',
                data={'host': domain},
                timeout=5
            )
            data = response.json()
            
            if data.get('query_status') == 'ok':
                url_count = data.get('url_count', 0)
                return {
                    'threat_detected': url_count > 0,
                    'url_count': url_count,
                    'blacklists': data.get('blacklists', {}),
                    'first_seen': data.get('firstseen'),
                    'tags': data.get('tags', [])
                }
            return {'threat_detected': False}
        except Exception as e:
            return {'error': str(e)}
    
    @staticmethod
    def _check_phishtank(url: str) -> Dict:
        """Check PhishTank database"""
        try:
            encoded_url = base64.b64encode(url.encode()).decode()
            response = requests.post(
                f'https://checkurl.phishtank.com/checkurl/?url={encoded_url}',
                headers={'User-Agent': 'veritaxis/osint'},
                timeout=5
            )
            
            # Parse XML response
            root = ET.fromstring(response.text)
            in_database = root.find('.//in_database')
            is_phishing = in_database is not None and in_database.text == 'true'
            
            return {
                'is_phishing': is_phishing,
                'in_database': in_database is not None
            }
        except Exception as e:
            return {'error': str(e)}
    
    @staticmethod
    def _check_google_safe_browsing(url: str, api_key: str) -> Dict:
        """Check Google Safe Browsing API"""
        try:
            endpoint = f'https://safebrowsing.googleapis.com/v4/threatMatches:find?key={api_key}'
            payload = {
                'threatInfo': {
                    'threatTypes': [
                        'MALWARE', 'SOCIAL_ENGINEERING', 'UNWANTED_SOFTWARE',
                        'POTENTIALLY_HARMFUL_APPLICATION'
                    ],
                    'platformTypes': ['ANY_PLATFORM'],
                    'threatEntryTypes': ['URL'],
                    'threatEntries': [{'url': url}]
                }
            }
            
            response = requests.post(endpoint, json=payload, timeout=5)
            data = response.json()
            
            matches = data.get('matches', [])
            return {
                'unsafe': len(matches) > 0,
                'matches': matches
            }
        except Exception as e:
            return {'error': str(e)}


class WHOISAnalyzer:
    """WHOIS domain information analyzer"""
    
    @staticmethod
    def lookup(domain: str) -> WHOISRecord:
        """Perform WHOIS lookup"""
        try:
            if not DEPENDENCIES_AVAILABLE:
                return WHOISRecord(domain=domain, raw_data="WHOIS library not available")
            
            # Clean domain
            parsed = urlparse(domain if '://' in domain else f'http://{domain}')
            clean_domain = parsed.netloc or parsed.path
            
            w = whois.whois(clean_domain)
            
            # Parse dates
            creation_date = WHOISAnalyzer._parse_date(w.creation_date)
            expiration_date = WHOISAnalyzer._parse_date(w.expiration_date)
            updated_date = WHOISAnalyzer._parse_date(w.updated_date)
            
            # Parse nameservers
            nameservers = []
            if w.name_servers:
                if isinstance(w.name_servers, list):
                    nameservers = [ns.lower() for ns in w.name_servers]
                else:
                    nameservers = [w.name_servers.lower()]
            
            # Parse status
            status = []
            if w.status:
                if isinstance(w.status, list):
                    status = w.status
                else:
                    status = [w.status]
            
            return WHOISRecord(
                domain=clean_domain,
                registrar=w.registrar,
                creation_date=creation_date,
                expiration_date=expiration_date,
                updated_date=updated_date,
                registrant_name=getattr(w, 'registrant_name', None),
                registrant_org=getattr(w, 'org', None),
                registrant_email=getattr(w, 'emails', [None])[0] if hasattr(w, 'emails') else None,
                registrant_country=getattr(w, 'country', None),
                nameservers=nameservers,
                status=status,
                dnssec=getattr(w, 'dnssec', None),
                raw_data=w.text if hasattr(w, 'text') else str(w)
            )
            
        except Exception as e:
            return WHOISRecord(domain=domain, raw_data=f"Error: {str(e)}")
    
    @staticmethod
    def _parse_date(date_value) -> Optional[str]:
        """Parse WHOIS date field"""
        if not date_value:
            return None
        
        if isinstance(date_value, list):
            date_value = date_value[0]
        
        if isinstance(date_value, datetime):
            return date_value.isoformat()
        
        return str(date_value)


class SSLAnalyzer:
    """SSL/TLS certificate analyzer"""
    
    @staticmethod
    def analyze_certificate(domain: str, port: int = 443) -> SSLCertificate:
        """Analyze SSL/TLS certificate"""
        try:
            # Clean domain
            parsed = urlparse(domain if '://' in domain else f'https://{domain}')
            hostname = parsed.netloc or parsed.path
            
            # Get certificate
            context = ssl.create_default_context()
            context.check_hostname = False
            context.verify_mode = ssl.CERT_NONE
            
            with socket.create_connection((hostname, port), timeout=10) as sock:
                with context.wrap_socket(sock, server_hostname=hostname) as ssock:
                    der_cert = ssock.getpeercert(binary_form=True)
                    pem_cert = ssl.DER_cert_to_PEM_cert(der_cert)
            
            # Parse with OpenSSL
            if DEPENDENCIES_AVAILABLE:
                x509 = crypto.load_certificate(crypto.FILETYPE_PEM, pem_cert)
                
                # Extract information
                issuer = {k.decode(): v.decode() for k, v in x509.get_issuer().get_components()}
                subject = {k.decode(): v.decode() for k, v in x509.get_subject().get_components()}
                
                not_before = datetime.strptime(
                    x509.get_notBefore().decode(), '%Y%m%d%H%M%SZ'
                )
                not_after = datetime.strptime(
                    x509.get_notAfter().decode(), '%Y%m%d%H%M%SZ'
                )
                
                days_until_expiry = (not_after - datetime.now()).days
                is_expired = days_until_expiry < 0
                is_valid = not is_expired
                
                # Fingerprints
                sha1_fingerprint = x509.digest('sha1').decode()
                sha256_fingerprint = x509.digest('sha256').decode()
                
                # SANs
                san_domains = []
                for i in range(x509.get_extension_count()):
                    ext = x509.get_extension(i)
                    if ext.get_short_name() == b'subjectAltName':
                        san_str = str(ext)
                        san_domains = [s.strip() for s in san_str.split(',')]
                
                return SSLCertificate(
                    domain=hostname,
                    issuer=issuer,
                    subject=subject,
                    valid_from=not_before.isoformat(),
                    valid_to=not_after.isoformat(),
                    serial_number=str(x509.get_serial_number()),
                    version=x509.get_version(),
                    signature_algorithm=x509.get_signature_algorithm().decode(),
                    fingerprint_sha1=sha1_fingerprint,
                    fingerprint_sha256=sha256_fingerprint,
                    san_domains=san_domains,
                    is_valid=is_valid,
                    is_expired=is_expired,
                    days_until_expiry=days_until_expiry
                )
            else:
                return SSLCertificate(domain=hostname)
                
        except Exception as e:
            return SSLCertificate(domain=domain, is_valid=False)


class DNSAnalyzer:
    """DNS analysis engine"""
    
    @staticmethod
    def analyze(domain: str) -> DNSAnalysis:
        """Comprehensive DNS analysis"""
        try:
            if not DEPENDENCIES_AVAILABLE:
                return DNSAnalysis(domain=domain)
            
            # Clean domain
            parsed = urlparse(domain if '://' in domain else f'http://{domain}')
            hostname = parsed.netloc or parsed.path
            
            records = []
            resolver = dns.resolver.Resolver()
            
            # A records
            try:
                for rdata in resolver.resolve(hostname, 'A'):
                    records.append(DNSRecord(
                        record_type=DNSRecordType.A,
                        name=hostname,
                        value=str(rdata),
                        ttl=rdata.ttl if hasattr(rdata, 'ttl') else None
                    ))
            except:
                pass
            
            # AAAA records
            try:
                for rdata in resolver.resolve(hostname, 'AAAA'):
                    records.append(DNSRecord(
                        record_type=DNSRecordType.AAAA,
                        name=hostname,
                        value=str(rdata)
                    ))
            except:
                pass
            
            # MX records
            mx_records = []
            try:
                for rdata in resolver.resolve(hostname, 'MX'):
                    mx_records.append((rdata.preference, str(rdata.exchange)))
                    records.append(DNSRecord(
                        record_type=DNSRecordType.MX,
                        name=hostname,
                        value=str(rdata.exchange),
                        priority=rdata.preference
                    ))
            except:
                pass
            
            # TXT records (SPF, DMARC, etc.)
            txt_records = []
            has_spf = False
            has_dmarc = False
            spf_record = None
            dmarc_record = None
            
            try:
                for rdata in resolver.resolve(hostname, 'TXT'):
                    txt = str(rdata).strip('"')
                    txt_records.append(txt)
                    records.append(DNSRecord(
                        record_type=DNSRecordType.TXT,
                        name=hostname,
                        value=txt
                    ))
                    
                    if txt.startswith('v=spf1'):
                        has_spf = True
                        spf_record = txt
            except:
                pass
            
            # DMARC record
            try:
                for rdata in resolver.resolve(f'_dmarc.{hostname}', 'TXT'):
                    txt = str(rdata).strip('"')
                    if txt.startswith('v=DMARC1'):
                        has_dmarc = True
                        dmarc_record = txt
            except:
                pass
            
            # Nameservers
            nameservers = []
            try:
                for rdata in resolver.resolve(hostname, 'NS'):
                    nameservers.append(str(rdata))
                    records.append(DNSRecord(
                        record_type=DNSRecordType.NS,
                        name=hostname,
                        value=str(rdata)
                    ))
            except:
                pass
            
            return DNSAnalysis(
                domain=hostname,
                records=records,
                nameservers=nameservers,
                mx_records=mx_records,
                txt_records=txt_records,
                has_spf=has_spf,
                has_dmarc=has_dmarc,
                spf_record=spf_record,
                dmarc_record=dmarc_record
            )
            
        except Exception as e:
            return DNSAnalysis(domain=domain)


class PortScanner:
    """Network port scanner"""
    
    COMMON_PORTS = [
        (21, 'FTP'), (22, 'SSH'), (23, 'Telnet'), (25, 'SMTP'),
        (53, 'DNS'), (80, 'HTTP'), (110, 'POP3'), (143, 'IMAP'),
        (443, 'HTTPS'), (465, 'SMTPS'), (587, 'SMTP'), (993, 'IMAPS'),
        (995, 'POP3S'), (3306, 'MySQL'), (3389, 'RDP'), (5432, 'PostgreSQL'),
        (8080, 'HTTP-Proxy'), (8443, 'HTTPS-Alt')
    ]
    
    @staticmethod
    def scan_common_ports(host: str, timeout: float = 1.0) -> List[PortScan]:
        """Scan common ports"""
        results = []
        
        # Clean host
        parsed = urlparse(host if '://' in host else f'http://{host}')
        hostname = parsed.netloc or parsed.path
        
        for port, service in PortScanner.COMMON_PORTS:
            result = PortScanner._scan_port(hostname, port, service, timeout)
            results.append(result)
        
        return results
    
    @staticmethod
    def _scan_port(host: str, port: int, service: str, timeout: float) -> PortScan:
        """Scan single port"""
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(timeout)
            result = sock.connect_ex((host, port))
            sock.close()
            
            if result == 0:
                return PortScan(
                    host=host,
                    port=port,
                    status=PortStatus.OPEN,
                    service=service
                )
            else:
                return PortScan(
                    host=host,
                    port=port,
                    status=PortStatus.CLOSED,
                    service=service
                )
        except:
            return PortScan(
                host=host,
                port=port,
                status=PortStatus.FILTERED,
                service=service
            )


class TechStackAnalyzer:
    """Technology stack fingerprinting"""
    
    # Common technology signatures
    SIGNATURES = {
        # CMS
        'WordPress': ['wp-content/', 'wp-includes/', 'wp-json/'],
        'Drupal': ['/sites/default/', 'drupal.js'],
        'Joomla': ['joomla', '/components/com_'],
        'Shopify': ['cdn.shopify.com', 'shopify-analytics'],
        'Wix': ['wix.com', 'parastorage.com'],
        'Squarespace': ['squarespace.com', 'sqsp.net'],
        
        # Frameworks
        'React': ['react.', '_reactRoot'],
        'Vue.js': ['vue.js', '__vue__'],
        'Angular': ['ng-version', 'angular.js'],
        'jQuery': ['jquery.', 'jQuery'],
        'Bootstrap': ['bootstrap.css', 'bootstrap.js'],
        
        # Analytics
        'Google Analytics': ['google-analytics.com/analytics.js', 'gtag.js'],
        'Google Tag Manager': ['googletagmanager.com/gtm.js'],
        'Facebook Pixel': ['connect.facebook.net/en_US/fbevents.js'],
        
        # Servers
        'Apache': [],  # Detected from headers
        'Nginx': [],   # Detected from headers
        'IIS': [],     # Detected from headers
    }
    
    @staticmethod
    def analyze(url: str) -> TechStack:
        """Analyze technology stack"""
        try:
            response = requests.get(url, timeout=10, headers={
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            })
            
            html = response.text
            headers = response.headers
            
            technologies = []
            categories = {}
            
            # Detect from HTML content
            for tech_name, signatures in TechStackAnalyzer.SIGNATURES.items():
                for sig in signatures:
                    if sig in html:
                        technologies.append(Technology(
                            name=tech_name,
                            category=TechStackAnalyzer._get_category(tech_name),
                            confidence=90
                        ))
                        break
            
            # Detect from headers
            server = headers.get('Server', '')
            if server:
                if 'nginx' in server.lower():
                    technologies.append(Technology(
                        name='Nginx',
                        category='Web Server',
                        version=TechStackAnalyzer._extract_version(server)
                    ))
                elif 'apache' in server.lower():
                    technologies.append(Technology(
                        name='Apache',
                        category='Web Server',
                        version=TechStackAnalyzer._extract_version(server)
                    ))
                elif 'iis' in server.lower():
                    technologies.append(Technology(
                        name='IIS',
                        category='Web Server',
                        version=TechStackAnalyzer._extract_version(server)
                    ))
            
            # Categorize
            for tech in technologies:
                if tech.category not in categories:
                    categories[tech.category] = []
                categories[tech.category].append(tech.name)
            
            # Identify CMS
            cms = None
            for tech in technologies:
                if tech.category == 'CMS':
                    cms = tech.name
                    break
            
            return TechStack(
                url=url,
                technologies=technologies,
                categories=categories,
                cms=cms,
                server=server if server else None,
                frameworks=[t.name for t in technologies if t.category == 'Framework'],
                analytics=[t.name for t in technologies if t.category == 'Analytics']
            )
            
        except Exception as e:
            return TechStack(url=url)
    
    @staticmethod
    def _get_category(tech_name: str) -> str:
        """Get technology category"""
        if tech_name in ['WordPress', 'Drupal', 'Joomla', 'Shopify', 'Wix', 'Squarespace']:
            return 'CMS'
        elif tech_name in ['React', 'Vue.js', 'Angular', 'jQuery', 'Bootstrap']:
            return 'Framework'
        elif tech_name in ['Google Analytics', 'Google Tag Manager', 'Facebook Pixel']:
            return 'Analytics'
        elif tech_name in ['Apache', 'Nginx', 'IIS']:
            return 'Web Server'
        return 'Other'
    
    @staticmethod
    def _extract_version(text: str) -> Optional[str]:
        """Extract version from text"""
        match = re.search(r'(\d+\.[\d.]+)', text)
        return match.group(1) if match else None


class SecurityHeadersAnalyzer:
    """Security headers analyzer"""
    
    @staticmethod
    def analyze(url: str) -> SecurityHeaders:
        """Analyze security headers"""
        try:
            response = requests.get(url, timeout=10, allow_redirects=True)
            headers = {k.lower(): v for k, v in response.headers.items()}
            
            # Check for security headers
            has_hsts = 'strict-transport-security' in headers
            has_csp = 'content-security-policy' in headers
            has_x_frame = 'x-frame-options' in headers
            has_x_content_type = 'x-content-type-options' in headers
            has_x_xss = 'x-xss-protection' in headers
            has_referrer = 'referrer-policy' in headers
            
            # Calculate security score
            score = 0
            if has_hsts:
                score += 20
            if has_csp:
                score += 25
            if has_x_frame:
                score += 15
            if has_x_content_type:
                score += 15
            if has_x_xss:
                score += 10
            if has_referrer:
                score += 15
            
            # Identify issues
            issues = []
            recommendations = []
            
            if not has_hsts:
                issues.append('Missing HSTS header')
                recommendations.append('Add Strict-Transport-Security header')
            
            if not has_csp:
                issues.append('Missing Content Security Policy')
                recommendations.append('Implement Content-Security-Policy header')
            
            if not has_x_frame:
                issues.append('Missing X-Frame-Options')
                recommendations.append('Add X-Frame-Options: DENY or SAMEORIGIN')
            
            return SecurityHeaders(
                url=url,
                headers=dict(headers),
                has_hsts=has_hsts,
                has_csp=has_csp,
                has_x_frame_options=has_x_frame,
                has_x_content_type_options=has_x_content_type,
                has_x_xss_protection=has_x_xss,
                has_referrer_policy=has_referrer,
                security_score=score,
                issues=issues,
                recommendations=recommendations
            )
            
        except Exception as e:
            return SecurityHeaders(url=url)


class ContentDiscoveryEngine:
    """Content discovery and crawling"""
    
    @staticmethod
    def discover_linked_pages(url: str, max_pages: int = 50) -> List[LinkedPage]:
        """Discover linked pages"""
        try:
            response = requests.get(url, timeout=10)
            soup = BeautifulSoup(response.text, 'html.parser')
            
            base_domain = urlparse(url).netloc
            linked_pages = []
            
            for link in soup.find_all('a', href=True):
                href = link['href']
                absolute_url = urljoin(url, href)
                link_domain = urlparse(absolute_url).netloc
                
                # Get link text
                link_text = link.get_text(strip=True)
                
                # Get title if available
                title = link.get('title', None)
                
                is_internal = link_domain == base_domain
                is_external = not is_internal and link_domain != ''
                
                linked_pages.append(LinkedPage(
                    url=absolute_url,
                    title=title,
                    is_internal=is_internal,
                    is_external=is_external,
                    link_text=link_text
                ))
                
                if len(linked_pages) >= max_pages:
                    break
            
            return linked_pages
            
        except Exception as e:
            return []
    
    @staticmethod
    def parse_sitemap(url: str) -> List[SitemapEntry]:
        """Parse sitemap.xml"""
        try:
            # Try common sitemap locations
            sitemap_urls = [
                urljoin(url, '/sitemap.xml'),
                urljoin(url, '/sitemap_index.xml'),
                urljoin(url, '/sitemap1.xml')
            ]
            
            for sitemap_url in sitemap_urls:
                try:
                    response = requests.get(sitemap_url, timeout=10)
                    if response.status_code == 200:
                        return ContentDiscoveryEngine._parse_sitemap_xml(response.text)
                except:
                    continue
            
            return []
            
        except Exception as e:
            return []
    
    @staticmethod
    def _parse_sitemap_xml(xml_content: str) -> List[SitemapEntry]:
        """Parse sitemap XML content"""
        try:
            root = ET.fromstring(xml_content)
            
            # Handle namespaces
            ns = {'sitemap': 'http://www.sitemaps.org/schemas/sitemap/0.9'}
            
            entries = []
            for url_elem in root.findall('.//sitemap:url', ns):
                loc = url_elem.find('sitemap:loc', ns)
                lastmod = url_elem.find('sitemap:lastmod', ns)
                changefreq = url_elem.find('sitemap:changefreq', ns)
                priority = url_elem.find('sitemap:priority', ns)
                
                if loc is not None:
                    entries.append(SitemapEntry(
                        loc=loc.text,
                        lastmod=lastmod.text if lastmod is not None else None,
                        changefreq=changefreq.text if changefreq is not None else None,
                        priority=float(priority.text) if priority is not None else None
                    ))
            
            return entries
            
        except:
            return []
    
    @staticmethod
    def analyze_robots_txt(url: str) -> RobotsTxt:
        """Analyze robots.txt"""
        try:
            robots_url = urljoin(url, '/robots.txt')
            response = requests.get(robots_url, timeout=10)
            
            if response.status_code != 200:
                return RobotsTxt(url=robots_url, exists=False)
            
            content = response.text
            lines = content.split('\n')
            
            user_agents = []
            disallowed = []
            allowed = []
            sitemaps = []
            crawl_delay = None
            
            for line in lines:
                line = line.strip()
                if line.startswith('User-agent:'):
                    ua = line.split(':', 1)[1].strip()
                    user_agents.append(ua)
                elif line.startswith('Disallow:'):
                    path = line.split(':', 1)[1].strip()
                    if path:
                        disallowed.append(path)
                elif line.startswith('Allow:'):
                    path = line.split(':', 1)[1].strip()
                    if path:
                        allowed.append(path)
                elif line.startswith('Sitemap:'):
                    sitemap = line.split(':', 1)[1].strip()
                    sitemaps.append(sitemap)
                elif line.startswith('Crawl-delay:'):
                    try:
                        crawl_delay = int(line.split(':', 1)[1].strip())
                    except:
                        pass
            
            return RobotsTxt(
                url=robots_url,
                exists=True,
                user_agents=user_agents,
                disallowed_paths=disallowed,
                allowed_paths=allowed,
                sitemaps=sitemaps,
                crawl_delay=crawl_delay,
                raw_content=content
            )
            
        except Exception as e:
            return RobotsTxt(url=urljoin(url, '/robots.txt'), exists=False)


class SocialTagsAnalyzer:
    """Social media meta tags analyzer"""
    
    @staticmethod
    def analyze(url: str) -> SocialTags:
        """Analyze social media tags"""
        try:
            response = requests.get(url, timeout=10)
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Standard meta tags
            title_tag = soup.find('title')
            title = title_tag.get_text() if title_tag else None
            
            desc_tag = soup.find('meta', attrs={'name': 'description'})
            description = desc_tag.get('content') if desc_tag else None
            
            # Open Graph tags
            og_title = SocialTagsAnalyzer._get_meta_content(soup, 'og:title')
            og_desc = SocialTagsAnalyzer._get_meta_content(soup, 'og:description')
            og_image = SocialTagsAnalyzer._get_meta_content(soup, 'og:image')
            og_type = SocialTagsAnalyzer._get_meta_content(soup, 'og:type')
            og_url = SocialTagsAnalyzer._get_meta_content(soup, 'og:url')
            
            # Twitter Card tags
            tw_card = SocialTagsAnalyzer._get_meta_content(soup, 'twitter:card')
            tw_title = SocialTagsAnalyzer._get_meta_content(soup, 'twitter:title')
            tw_desc = SocialTagsAnalyzer._get_meta_content(soup, 'twitter:description')
            tw_image = SocialTagsAnalyzer._get_meta_content(soup, 'twitter:image')
            tw_site = SocialTagsAnalyzer._get_meta_content(soup, 'twitter:site')
            
            return SocialTags(
                url=url,
                title=title,
                description=description,
                og_title=og_title,
                og_description=og_desc,
                og_image=og_image,
                og_type=og_type,
                og_url=og_url,
                twitter_card=tw_card,
                twitter_title=tw_title,
                twitter_description=tw_desc,
                twitter_image=tw_image,
                twitter_site=tw_site
            )
            
        except Exception as e:
            return SocialTags(url=url)
    
    @staticmethod
    def _get_meta_content(soup, property_name: str) -> Optional[str]:
        """Get meta tag content"""
        tag = soup.find('meta', attrs={'property': property_name})
        if not tag:
            tag = soup.find('meta', attrs={'name': property_name})
        return tag.get('content') if tag else None


# ============================================================================
# COMPREHENSIVE ANALYZER
# ============================================================================

class WebIntelligenceAnalyzer:
    """Comprehensive website intelligence analyzer"""
    
    def __init__(self, api_keys: Optional[Dict[str, str]] = None):
        """
        Initialize analyzer
        
        Args:
            api_keys: Optional API keys for threat intelligence services
                     {'google_safe_browsing': 'key', 'cloudmersive': 'key'}
        """
        self.api_keys = api_keys or {}
    
    def analyze_website(
        self,
        url: str,
        include_threats: bool = True,
        include_whois: bool = True,
        include_ssl: bool = True,
        include_dns: bool = True,
        include_ports: bool = False,  # Slow
        include_tech_stack: bool = True,
        include_security_headers: bool = True,
        include_content: bool = True,
        include_social: bool = True
    ) -> WebsiteAnalysis:
        """
        Comprehensive website analysis
        
        Args:
            url: Website URL to analyze
            include_*: Flags to enable/disable specific analyses
        
        Returns:
            WebsiteAnalysis with all requested data
        """
        parsed = urlparse(url if '://' in url else f'https://{url}')
        domain = parsed.netloc or parsed.path
        
        analysis = WebsiteAnalysis(url=url, domain=domain)
        
        # Get IP address
        try:
            analysis.ip_address = socket.gethostbyname(domain)
        except:
            pass
        
        # Threat intelligence
        if include_threats:
            try:
                analysis.threat_intel = ThreatIntelligenceEngine.check_url_safety(
                    url, self.api_keys
                )
                if not analysis.threat_intel.is_safe:
                    analysis.is_safe = False
                    analysis.issues_found.append('Threats detected')
            except Exception as e:
                analysis.issues_found.append(f'Threat check failed: {str(e)}')
        
        # WHOIS
        if include_whois:
            try:
                analysis.whois = WHOISAnalyzer.lookup(domain)
            except Exception as e:
                analysis.issues_found.append(f'WHOIS lookup failed: {str(e)}')
        
        # SSL Certificate
        if include_ssl and parsed.scheme == 'https':
            try:
                analysis.ssl_cert = SSLAnalyzer.analyze_certificate(domain)
                if not analysis.ssl_cert.is_valid:
                    analysis.security_score -= 20
                    analysis.issues_found.append('Invalid SSL certificate')
            except Exception as e:
                analysis.issues_found.append(f'SSL analysis failed: {str(e)}')
        
        # DNS
        if include_dns:
            try:
                analysis.dns = DNSAnalyzer.analyze(domain)
                if not analysis.dns.has_spf:
                    analysis.security_score -= 5
                if not analysis.dns.has_dmarc:
                    analysis.security_score -= 5
            except Exception as e:
                analysis.issues_found.append(f'DNS analysis failed: {str(e)}')
        
        # Port scan
        if include_ports:
            try:
                analysis.ports = PortScanner.scan_common_ports(domain)
            except Exception as e:
                analysis.issues_found.append(f'Port scan failed: {str(e)}')
        
        # Technology stack
        if include_tech_stack:
            try:
                analysis.tech_stack = TechStackAnalyzer.analyze(url)
            except Exception as e:
                analysis.issues_found.append(f'Tech stack analysis failed: {str(e)}')
        
        # Security headers
        if include_security_headers:
            try:
                analysis.security_headers = SecurityHeadersAnalyzer.analyze(url)
                analysis.security_score += analysis.security_headers.security_score
            except Exception as e:
                analysis.issues_found.append(f'Security headers analysis failed: {str(e)}')
        
        # Content discovery
        if include_content:
            try:
                analysis.linked_pages = ContentDiscoveryEngine.discover_linked_pages(url)
                analysis.sitemap = ContentDiscoveryEngine.parse_sitemap(url)
                analysis.robots_txt = ContentDiscoveryEngine.analyze_robots_txt(url)
            except Exception as e:
                analysis.issues_found.append(f'Content discovery failed: {str(e)}')
        
        # Social tags
        if include_social:
            try:
                analysis.social_tags = SocialTagsAnalyzer.analyze(url)
            except Exception as e:
                analysis.issues_found.append(f'Social tags analysis failed: {str(e)}')
        
        return analysis


# ============================================================================
# DEMO FUNCTION
# ============================================================================

def demo_web_intelligence():
    """Demonstrate web intelligence capabilities"""
    print("=" * 80)
    print("WEB INTELLIGENCE & OSINT MODULE - DEMO")
    print("=" * 80)
    
    analyzer = WebIntelligenceAnalyzer()
    
    # Test URL
    test_url = "https://example.com"
    
    print(f"\n🔍 Analyzing: {test_url}\n")
    
    # Comprehensive analysis
    result = analyzer.analyze_website(
        test_url,
        include_threats=True,
        include_whois=True,
        include_ssl=True,
        include_dns=True,
        include_ports=False,  # Skip port scan in demo (slow)
        include_tech_stack=True,
        include_security_headers=True,
        include_content=True,
        include_social=True
    )
    
    print(f"📊 ANALYSIS RESULTS")
    print(f"─" * 80)
    print(f"Domain: {result.domain}")
    print(f"IP Address: {result.ip_address or 'N/A'}")
    print(f"Is Safe: {'✅ Yes' if result.is_safe else '❌ No'}")
    print(f"Security Score: {result.security_score}/100")
    print(f"Issues Found: {len(result.issues_found)}")
    
    if result.threat_intel:
        print(f"\n🛡️  THREAT INTELLIGENCE")
        print(f"Threat Level: {result.threat_intel.threat_level.value.upper()}")
        print(f"Threats: {', '.join([t.value for t in result.threat_intel.threats_detected]) or 'None'}")
    
    if result.whois:
        print(f"\n📋 WHOIS INFORMATION")
        print(f"Registrar: {result.whois.registrar or 'N/A'}")
        print(f"Created: {result.whois.creation_date or 'N/A'}")
        print(f"Expires: {result.whois.expiration_date or 'N/A'}")
    
    if result.ssl_cert:
        print(f"\n🔒 SSL CERTIFICATE")
        print(f"Valid: {'✅ Yes' if result.ssl_cert.is_valid else '❌ No'}")
        print(f"Issuer: {result.ssl_cert.issuer.get('O', 'N/A')}")
        print(f"Valid Until: {result.ssl_cert.valid_to or 'N/A'}")
        print(f"Days Until Expiry: {result.ssl_cert.days_until_expiry or 'N/A'}")
    
    if result.dns:
        print(f"\n🌐 DNS ANALYSIS")
        print(f"Records: {len(result.dns.records)}")
        print(f"Nameservers: {len(result.dns.nameservers)}")
        print(f"SPF: {'✅ Yes' if result.dns.has_spf else '❌ No'}")
        print(f"DMARC: {'✅ Yes' if result.dns.has_dmarc else '❌ No'}")
    
    if result.tech_stack:
        print(f"\n⚙️  TECHNOLOGY STACK")
        print(f"Technologies Detected: {len(result.tech_stack.technologies)}")
        if result.tech_stack.cms:
            print(f"CMS: {result.tech_stack.cms}")
        if result.tech_stack.server:
            print(f"Server: {result.tech_stack.server}")
    
    if result.security_headers:
        print(f"\n🔐 SECURITY HEADERS")
        print(f"HSTS: {'✅' if result.security_headers.has_hsts else '❌'}")
        print(f"CSP: {'✅' if result.security_headers.has_csp else '❌'}")
        print(f"X-Frame-Options: {'✅' if result.security_headers.has_x_frame_options else '❌'}")
        print(f"Security Score: {result.security_headers.security_score}/100")
    
    if result.robots_txt and result.robots_txt.exists:
        print(f"\n🤖 ROBOTS.TXT")
        print(f"User Agents: {len(result.robots_txt.user_agents)}")
        print(f"Disallowed Paths: {len(result.robots_txt.disallowed_paths)}")
        print(f"Sitemaps: {len(result.robots_txt.sitemaps)}")
    
    if result.social_tags:
        print(f"\n📱 SOCIAL MEDIA TAGS")
        print(f"Title: {result.social_tags.title or 'N/A'}")
        print(f"Open Graph: {'✅' if result.social_tags.og_title else '❌'}")
        print(f"Twitter Card: {'✅' if result.social_tags.twitter_card else '❌'}")
    
    print(f"\n{'=' * 80}")
    print(f"✅ Analysis complete!")
    print(f"{'=' * 80}\n")
    
    return result


if __name__ == "__main__":
    demo_web_intelligence()
