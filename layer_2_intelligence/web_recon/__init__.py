"""Web Infrastructure Recon (WIR) v1.0 — Layer 2, M-193. Passive OSINT infrastructure recon."""
__version__ = "1.0.0"; __module__ = "web_recon"; __layer__ = 2

from .web_recon_engine import (
    # Orchestrator
    WebReconEngine, create_web_recon_engine,
    # Analyzers
    DNSEnumerator, SSLAnalyzer, WHOISProfiler, TechStackDetector,
    # Data types
    DNSRecord, SSLCertInfo, WHOISRecord, TechStackProfile, InfrastructureMap,
    # Enums
    SSLRiskLevel, WHOISPrivacy, InfraRiskLevel,
)

__all__ = [
    "WebReconEngine", "create_web_recon_engine",
    "DNSEnumerator", "SSLAnalyzer", "WHOISProfiler", "TechStackDetector",
    "DNSRecord", "SSLCertInfo", "WHOISRecord", "TechStackProfile", "InfrastructureMap",
    "SSLRiskLevel", "WHOISPrivacy", "InfraRiskLevel",
]
