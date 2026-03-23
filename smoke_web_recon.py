"""
Smoke tests for web_recon module (layer_2_intelligence).
Tests WebReconEngine and infrastructure mapping components.
"""
import pytest
from typing import Dict, List, Optional, Any

from layer_2_intelligence.web_recon import (
    WebReconEngine,
    InfrastructureMap,
    DNSRecord,
)


class TestWebReconEngine:
    """Test WebReconEngine core functionality."""
    
    def test_engine_init(self):
        """Test engine initialization."""
        engine = WebReconEngine()
        assert engine is not None
    
    def test_recon_minimal(self):
        """Test minimal recon with just domain."""
        engine = WebReconEngine()
        
        result = engine.recon(root_domain="example.com")
        assert result is not None
        assert isinstance(result, InfrastructureMap)
    
    def test_recon_with_dns(self):
        """Test recon with DNS data."""
        engine = WebReconEngine()
        
        observed_dns = [
            {"type": "A", "value": "192.0.2.1"},
            {"type": "MX", "value": "mail.example.com"},
        ]
        
        result = engine.recon(
            root_domain="example.com",
            observed_dns=observed_dns
        )
        assert result is not None
    
    def test_recon_with_ssl(self):
        """Test recon with SSL records."""
        engine = WebReconEngine()
        
        ssl_records = [
            {"subject": "example.com", "issuer": "Let's Encrypt"},
        ]
        
        result = engine.recon(
            root_domain="example.com",
            ssl_records=ssl_records
        )
        assert result is not None
    
    def test_recon_with_whois(self):
        """Test recon with WHOIS data."""
        engine = WebReconEngine()
        
        whois_data = {
            "registrar": "Example Registrar",
            "creation_date": "2020-01-01"
        }
        
        result = engine.recon(
            root_domain="example.com",
            whois_data=whois_data
        )
        assert result is not None
    
    def test_recon_with_http_headers(self):
        """Test recon with HTTP headers."""
        engine = WebReconEngine()
        
        http_headers = {
            "Server": "nginx/1.18.0",
            "X-Powered-By": "PHP/7.4"
        }
        
        result = engine.recon(
            root_domain="example.com",
            http_headers=http_headers
        )
        assert result is not None
    
    def test_recon_with_page_content(self):
        """Test recon with page content sample."""
        engine = WebReconEngine()
        
        page_content = "<html><head><title>Example</title></head></html>"
        
        result = engine.recon(
            root_domain="example.com",
            page_content_sample=page_content
        )
        assert result is not None
    
    def test_recon_full_data(self):
        """Test recon with all data types."""
        engine = WebReconEngine()
        
        result = engine.recon(
            root_domain="example.com",
            observed_dns=[{"type": "A", "value": "192.0.2.1"}],
            ssl_records=[{"subject": "example.com"}],
            whois_data={"registrar": "Test Registrar"},
            http_headers={"Server": "Apache"},
            page_content_sample="<html></html>"
        )
        assert result is not None


class TestInfrastructureMap:
    """Test InfrastructureMap data structure."""
    
    def test_infrastructure_map_exists(self):
        """Test InfrastructureMap type exists."""
        assert InfrastructureMap is not None


class TestDNSRecord:
    """Test DNSRecord data structure."""
    
    def test_dns_record_exists(self):
        """Test DNSRecord type exists."""
        assert DNSRecord is not None


class TestIntegration:
    """Integration tests for web_recon module."""
    
    def test_multiple_domain_recon(self):
        """Test reconnaissance for multiple domains."""
        engine = WebReconEngine()
        
        domains = ["example.com", "test.com", "sample.org"]
        results = []
        
        for domain in domains:
            result = engine.recon(root_domain=domain)
            results.append(result)
        
        assert len(results) == 3
        assert all(isinstance(r, InfrastructureMap) for r in results)
    
    def test_complex_infrastructure(self):
        """Test recon for complex infrastructure."""
        engine = WebReconEngine()
        
        # Simulate comprehensive reconnaissance data
        result = engine.recon(
            root_domain="complex-example.com",
            observed_dns=[
                {"type": "A", "value": "192.0.2.1"},
                {"type": "A", "value": "192.0.2.2"},
                {"type": "AAAA", "value": "2001:db8::1"},
                {"type": "MX", "value": "mail.complex-example.com"},
                {"type": "NS", "value": "ns1.complex-example.com"},
            ],
            ssl_records=[
                {"subject": "complex-example.com", "issuer": "DigiCert"},
                {"subject": "*.complex-example.com", "issuer": "DigiCert"},
            ],
            whois_data={
                "registrar": "Example Registrar Inc.",
                "creation_date": "2015-06-15",
                "expiration_date": "2025-06-15",
                "name_servers": ["ns1.complex-example.com", "ns2.complex-example.com"]
            },
            http_headers={
                "Server": "nginx/1.20.1",
                "X-Powered-By": "Express",
                "Strict-Transport-Security": "max-age=31536000",
                "X-Frame-Options": "SAMEORIGIN"
            },
            page_content_sample="<html><head><meta name='generator' content='WordPress 5.8'></head></html>"
        )
        
        assert result is not None
        assert isinstance(result, InfrastructureMap)


if __name__ == "__main__":
    import sys
    sys.exit(pytest.main([__file__, "-v"]))
