"""
Web Scraping Module for Veritaxis OSINT
========================================

Based on: "Python Web Scraping - Second Edition" by Jarmul & Lawson (2017)

Provides automated web data collection infrastructure for intelligence gathering:
- Core scraping engine with anti-blocking
- URL management and deduplication
- Data storage and validation
- Monitoring and error handling
- Integration with existing Veritaxis OSINT modules

Components:
- web_scraping_core: Base scraper with requests/BeautifulSoup
- anti_blocking_engine: Evasion techniques (proxies, user agents, delays)
- url_frontier: Queue management with Bloom filter deduplication
- storage_manager: MongoDB integration with validation
- selector_engine: CSS/XPath extraction with fallback strategies
- scraping_monitor: Metrics, logging, health checks
"""

from .web_scraping_core import (
    WebScraper,
    ScrapingRequest,
    ScrapingResponse,
    ScraperConfig
)

from .anti_blocking_engine import (
    AntiBlockingEngine,
    UserAgentRotator,
    ProxyManager,
    RateLimiter
)

from .url_frontier import (
    URLFrontier,
    URLPriority,
    URLState
)

from .storage_manager import (
    StorageManager,
    ScrapedData,
    DataValidator
)

from .selector_engine import (
    SelectorEngine,
    ExtractionStrategy,
    ExtractedData
)

from .scraping_monitor import (
    ScrapingMonitor,
    ScrapingMetrics,
    HealthStatus
)

__all__ = [
    # Core scraping
    'WebScraper',
    'ScrapingRequest',
    'ScrapingResponse',
    'ScraperConfig',
    
    # Anti-blocking
    'AntiBlockingEngine',
    'UserAgentRotator',
    'ProxyManager',
    'RateLimiter',
    
    # URL management
    'URLFrontier',
    'URLPriority',
    'URLState',
    
    # Storage
    'StorageManager',
    'ScrapedData',
    'DataValidator',
    
    # Selection
    'SelectorEngine',
    'ExtractionStrategy',
    'ExtractedData',
    
    # Monitoring
    'ScrapingMonitor',
    'ScrapingMetrics',
    'HealthStatus'
]

__version__ = '1.0.0'
__author__ = 'Veritaxis OSINT Team'
__description__ = 'Web scraping infrastructure for automated intelligence collection'
