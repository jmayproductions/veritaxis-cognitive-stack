"""
Core Web Scraping Engine
=========================

Base scraper implementation with requests and BeautifulSoup.
Handles HTTP requests, response parsing, error handling, and retry logic.

Based on: Python Web Scraping 2E, Chapters 1-3
"""

import requests
from bs4 import BeautifulSoup
import lxml.html
from typing import Optional, Dict, List, Any, Union
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime, timedelta
import time
import random
import logging
from urllib.parse import urljoin, urlparse
import hashlib


logger = logging.getLogger(__name__)


class ResponseFormat(Enum):
    """Response parsing format"""
    HTML = "html"
    JSON = "json"
    XML = "xml"
    TEXT = "text"
    BINARY = "binary"


class HTTPMethod(Enum):
    """HTTP request methods"""
    GET = "GET"
    POST = "POST"
    PUT = "PUT"
    DELETE = "DELETE"
    HEAD = "HEAD"


@dataclass
class ScraperConfig:
    """Configuration for web scraper"""
    
    # Request settings
    timeout: int = 30  # seconds
    max_retries: int = 3
    retry_delay: float = 1.0  # seconds
    backoff_factor: float = 2.0  # exponential backoff
    
    # Parsing settings
    default_parser: str = "lxml"  # lxml, html.parser, html5lib
    encoding: Optional[str] = None  # Auto-detect if None
    
    # Behavior settings
    follow_redirects: bool = True
    verify_ssl: bool = True
    allow_cookies: bool = True
    
    # Rate limiting
    min_delay: float = 0.5  # seconds between requests
    max_delay: float = 2.0  # seconds
    random_delay: bool = True
    
    # User agent
    default_user_agent: str = (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/119.0.0.0 Safari/537.36"
    )
    
    # Anti-blocking
    use_anti_blocking: bool = True
    respect_robots_txt: bool = True


@dataclass
class ScrapingRequest:
    """Request to scrape a URL"""
    
    url: str
    method: HTTPMethod = HTTPMethod.GET
    headers: Dict[str, str] = field(default_factory=dict)
    params: Dict[str, Any] = field(default_factory=dict)
    data: Optional[Dict[str, Any]] = None
    json: Optional[Dict[str, Any]] = None
    cookies: Dict[str, str] = field(default_factory=dict)
    
    # Metadata
    priority: int = 0  # Higher = more priority
    depth: int = 0  # Crawl depth
    referer: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    # Response format
    expected_format: ResponseFormat = ResponseFormat.HTML
    
    def __hash__(self):
        """Hash based on URL for deduplication"""
        return hash(self.url)


@dataclass
class ScrapingResponse:
    """Response from web scraping"""
    
    # Request info
    url: str
    final_url: str  # After redirects
    
    # Response data
    status_code: int
    headers: Dict[str, str]
    content: bytes
    text: str
    encoding: str
    
    # Parsed content
    soup: Optional[BeautifulSoup] = None
    lxml_tree: Optional[lxml.html.HtmlElement] = None
    json_data: Optional[Dict] = None
    
    # Metadata
    response_time: float = 0.0  # seconds
    timestamp: datetime = field(default_factory=datetime.now)
    success: bool = True
    error: Optional[str] = None
    
    # Request metadata
    depth: int = 0
    referer: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def get_links(self, base_url: Optional[str] = None) -> List[str]:
        """Extract all links from HTML response"""
        if not self.soup:
            return []
        
        base = base_url or self.final_url
        links = []
        
        for tag in self.soup.find_all(['a', 'link']):
            href = tag.get('href')
            if href:
                absolute_url = urljoin(base, href)
                links.append(absolute_url)
        
        return list(set(links))  # Deduplicate
    
    def content_hash(self) -> str:
        """Generate hash of content for change detection"""
        return hashlib.sha256(self.content).hexdigest()


class WebScraper:
    """
    Core web scraping engine.
    
    Handles HTTP requests with retry logic, response parsing,
    error handling, and basic anti-blocking measures.
    
    Example:
        config = ScraperConfig(max_retries=3, timeout=30)
        scraper = WebScraper(config)
        
        request = ScrapingRequest(
            url="https://example.com",
            method=HTTPMethod.GET
        )
        
        response = scraper.scrape(request)
        if response.success:
            links = response.get_links()
            print(f"Found {len(links)} links")
    """
    
    def __init__(self, config: Optional[ScraperConfig] = None):
        """
        Initialize scraper.
        
        Args:
            config: Scraper configuration (uses defaults if None)
        """
        self.config = config or ScraperConfig()
        self.session = requests.Session()
        
        # Set default headers
        self.session.headers.update({
            'User-Agent': self.config.default_user_agent,
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1'
        })
        
        # Request tracking
        self.request_count = 0
        self.last_request_time: Optional[datetime] = None
        
        # Statistics
        self.stats = {
            'total_requests': 0,
            'successful_requests': 0,
            'failed_requests': 0,
            'total_bytes': 0,
            'total_response_time': 0.0
        }
        
        logger.info(f"WebScraper initialized with config: {self.config}")
    
    def scrape(
        self,
        request: ScrapingRequest,
        **kwargs
    ) -> ScrapingResponse:
        """
        Scrape a single URL.
        
        Args:
            request: Scraping request with URL and parameters
            **kwargs: Additional arguments passed to requests
        
        Returns:
            ScrapingResponse with parsed content
        """
        # Apply rate limiting
        self._apply_rate_limit()
        
        # Attempt request with retries
        for attempt in range(self.config.max_retries):
            try:
                response = self._make_request(request, **kwargs)
                
                if response.success:
                    self.stats['successful_requests'] += 1
                    return response
                
                # Retry on failure
                if attempt < self.config.max_retries - 1:
                    delay = self.config.retry_delay * (self.config.backoff_factor ** attempt)
                    logger.warning(
                        f"Request failed (attempt {attempt + 1}/{self.config.max_retries}), "
                        f"retrying in {delay:.1f}s: {request.url}"
                    )
                    time.sleep(delay)
            
            except Exception as e:
                logger.error(f"Request error on attempt {attempt + 1}: {e}")
                if attempt < self.config.max_retries - 1:
                    delay = self.config.retry_delay * (self.config.backoff_factor ** attempt)
                    time.sleep(delay)
                else:
                    # Final attempt failed
                    self.stats['failed_requests'] += 1
                    return ScrapingResponse(
                        url=request.url,
                        final_url=request.url,
                        status_code=0,
                        headers={},
                        content=b'',
                        text='',
                        encoding='utf-8',
                        success=False,
                        error=str(e),
                        depth=request.depth,
                        referer=request.referer,
                        metadata=request.metadata
                    )
        
        # All retries failed
        self.stats['failed_requests'] += 1
        return ScrapingResponse(
            url=request.url,
            final_url=request.url,
            status_code=0,
            headers={},
            content=b'',
            text='',
            encoding='utf-8',
            success=False,
            error="Max retries exceeded",
            depth=request.depth,
            referer=request.referer,
            metadata=request.metadata
        )
    
    def _make_request(
        self,
        request: ScrapingRequest,
        **kwargs
    ) -> ScrapingResponse:
        """Make HTTP request and parse response"""
        
        start_time = time.time()
        
        # Merge headers
        headers = dict(self.session.headers)
        headers.update(request.headers)
        
        if request.referer:
            headers['Referer'] = request.referer
        
        # Prepare request arguments
        request_args = {
            'timeout': kwargs.get('timeout', self.config.timeout),
            'allow_redirects': self.config.follow_redirects,
            'verify': self.config.verify_ssl,
            'headers': headers
        }
        
        if request.params:
            request_args['params'] = request.params
        
        if request.data:
            request_args['data'] = request.data
        
        if request.json:
            request_args['json'] = request.json
        
        if request.cookies:
            request_args['cookies'] = request.cookies
        
        # Make request
        http_response = self.session.request(
            method=request.method.value,
            url=request.url,
            **request_args
        )
        
        response_time = time.time() - start_time
        
        # Update stats
        self.stats['total_requests'] += 1
        self.stats['total_bytes'] += len(http_response.content)
        self.stats['total_response_time'] += response_time
        self.request_count += 1
        self.last_request_time = datetime.now()
        
        # Check status
        success = 200 <= http_response.status_code < 300
        error = None if success else f"HTTP {http_response.status_code}"
        
        if not success:
            logger.warning(f"Non-success status {http_response.status_code}: {request.url}")
        
        # Parse response
        response = ScrapingResponse(
            url=request.url,
            final_url=http_response.url,
            status_code=http_response.status_code,
            headers=dict(http_response.headers),
            content=http_response.content,
            text=http_response.text,
            encoding=http_response.encoding or 'utf-8',
            response_time=response_time,
            success=success,
            error=error,
            depth=request.depth,
            referer=request.referer,
            metadata=request.metadata
        )
        
        # Parse based on expected format
        if success:
            if request.expected_format == ResponseFormat.HTML:
                response.soup = BeautifulSoup(
                    http_response.content,
                    self.config.default_parser
                )
                response.lxml_tree = lxml.html.fromstring(http_response.content)
            
            elif request.expected_format == ResponseFormat.JSON:
                try:
                    response.json_data = http_response.json()
                except Exception as e:
                    logger.warning(f"Failed to parse JSON: {e}")
                    response.error = f"JSON parse error: {e}"
        
        logger.info(
            f"Scraped {request.url} -> {http_response.status_code} "
            f"({len(http_response.content)} bytes, {response_time:.2f}s)"
        )
        
        return response
    
    def _apply_rate_limit(self):
        """Apply rate limiting between requests"""
        if self.last_request_time is None:
            return
        
        # Calculate delay
        if self.config.random_delay:
            delay = random.uniform(self.config.min_delay, self.config.max_delay)
        else:
            delay = self.config.min_delay
        
        # Wait if needed
        elapsed = (datetime.now() - self.last_request_time).total_seconds()
        if elapsed < delay:
            sleep_time = delay - elapsed
            logger.debug(f"Rate limiting: sleeping {sleep_time:.2f}s")
            time.sleep(sleep_time)
    
    def scrape_multiple(
        self,
        requests: List[ScrapingRequest],
        stop_on_error: bool = False
    ) -> List[ScrapingResponse]:
        """
        Scrape multiple URLs sequentially.
        
        Args:
            requests: List of scraping requests
            stop_on_error: Stop scraping if a request fails
        
        Returns:
            List of scraping responses
        """
        responses = []
        
        for req in requests:
            response = self.scrape(req)
            responses.append(response)
            
            if stop_on_error and not response.success:
                logger.error(f"Stopping due to error: {response.error}")
                break
        
        return responses
    
    def get_stats(self) -> Dict[str, Any]:
        """Get scraping statistics"""
        stats = dict(self.stats)
        
        if stats['total_requests'] > 0:
            stats['success_rate'] = (
                stats['successful_requests'] / stats['total_requests']
            )
            stats['avg_response_time'] = (
                stats['total_response_time'] / stats['total_requests']
            )
            stats['avg_bytes_per_request'] = (
                stats['total_bytes'] / stats['total_requests']
            )
        else:
            stats['success_rate'] = 0.0
            stats['avg_response_time'] = 0.0
            stats['avg_bytes_per_request'] = 0.0
        
        return stats
    
    def reset_stats(self):
        """Reset statistics counters"""
        self.stats = {
            'total_requests': 0,
            'successful_requests': 0,
            'failed_requests': 0,
            'total_bytes': 0,
            'total_response_time': 0.0
        }
        self.request_count = 0
        logger.info("Statistics reset")
    
    def close(self):
        """Close session and cleanup resources"""
        self.session.close()
        logger.info("WebScraper session closed")


def create_request(
    url: str,
    method: str = "GET",
    **kwargs
) -> ScrapingRequest:
    """
    Convenience function to create a scraping request.
    
    Args:
        url: URL to scrape
        method: HTTP method (GET, POST, etc.)
        **kwargs: Additional ScrapingRequest parameters
    
    Returns:
        ScrapingRequest instance
    """
    return ScrapingRequest(
        url=url,
        method=HTTPMethod[method.upper()],
        **kwargs
    )


# Example usage
if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Example 1: Basic scraping
    config = ScraperConfig(
        max_retries=2,
        timeout=15,
        min_delay=1.0,
        max_delay=2.0
    )
    
    scraper = WebScraper(config)
    
    # Scrape a single page
    request = ScrapingRequest(
        url="https://example.com",
        method=HTTPMethod.GET
    )
    
    response = scraper.scrape(request)
    
    if response.success:
        print(f"✓ Scraped {response.final_url}")
        print(f"  Status: {response.status_code}")
        print(f"  Size: {len(response.content)} bytes")
        print(f"  Response time: {response.response_time:.2f}s")
        
        # Extract links
        links = response.get_links()
        print(f"  Found {len(links)} links")
        
        # Get page title
        if response.soup:
            title = response.soup.find('title')
            if title:
                print(f"  Title: {title.get_text()}")
    else:
        print(f"✗ Failed: {response.error}")
    
    # Print stats
    print("\nScraping Statistics:")
    stats = scraper.get_stats()
    for key, value in stats.items():
        print(f"  {key}: {value}")
    
    scraper.close()
