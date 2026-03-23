"""
Complete Web Scraping Integration Example
==========================================

Demonstrates how all components work together:
- URL frontier for queue management
- Anti-blocking for evasion
- Core scraper for HTTP requests
- Selector engine for data extraction
- Storage manager for persistence
- Monitor for health tracking

This example scrapes news articles with comprehensive monitoring.
"""

import time
import logging
from typing import List, Dict, Any

from web_scraping_core import WebScraper, ScraperConfig, ScrapingRequest
from anti_blocking_engine import AntiBlockingEngine
from url_frontier import URLFrontier, URLPriority
from storage_manager import StorageManager, ScrapedData
from selector_engine import (
    SelectorEngine, 
    ExtractionRule,
    ExtractionStrategy,
    DataType,
    create_title_rule,
    create_content_rule
)
from scraping_monitor import ScrapingMonitor


logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class IntegratedScraper:
    """
    Integrated web scraper combining all components.
    
    Features:
    - Queue management with priorities
    - Anti-blocking techniques
    - Data extraction with validation
    - Storage with deduplication
    - Real-time monitoring
    
    Example:
        scraper = IntegratedScraper()
        
        # Add URLs to scrape
        scraper.add_urls([
            'https://example.com/news',
            'https://example.com/article1'
        ])
        
        # Run scraper
        scraper.run(max_pages=10)
        
        # Get results
        stats = scraper.get_stats()
    """
    
    def __init__(
        self,
        storage_file: str = "scraped_data.json",
        max_depth: int = 2,
        domain_delay: float = 1.0
    ):
        """
        Initialize integrated scraper.
        
        Args:
            storage_file: Where to save scraped data
            max_depth: Maximum crawl depth
            domain_delay: Delay between requests to same domain
        """
        # Initialize components
        self.scraper = WebScraper(
            config=ScraperConfig(
                timeout=30.0,
                max_retries=3,
                retry_delay=1.0,
                parser='lxml'
            )
        )
        
        self.anti_blocking = AntiBlockingEngine(
            enable_user_agent_rotation=True,
            enable_rate_limiting=True,
            max_requests_per_second=2.0
        )
        
        self.url_frontier = URLFrontier(
            max_depth=max_depth,
            max_urls=10000,
            domain_delay=domain_delay
        )
        
        self.storage = StorageManager(
            backend_type='JSON_FILE',
            json_file_path=storage_file,
            validate=True,
            detect_duplicates=True,
            track_changes=True
        )
        
        self.selector = SelectorEngine(
            default_parser='lxml'
        )
        
        self.monitor = ScrapingMonitor(
            alert_thresholds={
                'error_rate': 0.20,
                'response_time': 5.0,
                'queue_size': 1000
            }
        )
        
        logger.info("IntegratedScraper initialized")
    
    def add_urls(
        self,
        urls: List[str],
        priority: URLPriority = URLPriority.MEDIUM
    ):
        """
        Add URLs to scraping queue.
        
        Args:
            urls: List of URLs to scrape
            priority: Priority level for URLs
        """
        added = self.url_frontier.add_urls(urls, priority=priority)
        logger.info(f"Added {added} URLs to queue")
        
        # Update monitor
        stats = self.url_frontier.get_stats()
        self.monitor.record_url_status(
            queued=stats['urls_pending']
        )
    
    def run(
        self,
        max_pages: int = 100,
        extract_links: bool = True,
        print_progress: bool = True
    ):
        """
        Run the scraper.
        
        Args:
            max_pages: Maximum number of pages to scrape
            extract_links: Whether to extract and follow links
            print_progress: Whether to print progress updates
        """
        logger.info(f"Starting scraper (max_pages={max_pages})")
        
        pages_scraped = 0
        
        while pages_scraped < max_pages and self.url_frontier.has_pending_urls():
            # Get next URL
            url_item = self.url_frontier.get_next_url()
            if not url_item:
                break
            
            # Update monitor
            stats = self.url_frontier.get_stats()
            self.monitor.record_url_status(
                queued=stats['urls_pending'],
                in_progress=stats['urls_in_progress'],
                completed=stats['urls_completed']
            )
            
            # Get anti-blocking headers and proxy
            headers = self.anti_blocking.get_request_headers()
            proxy = self.anti_blocking.get_proxy()
            
            # Create request
            request = ScrapingRequest(
                url=url_item.url,
                headers=headers,
                depth=url_item.depth
            )
            
            # Scrape page
            start_time = time.time()
            response = self.scraper.scrape(request)
            response_time = time.time() - start_time
            
            # Record request in monitor
            self.monitor.record_request(
                success=response.success,
                response_time=response_time,
                bytes_downloaded=len(response.content) if response.content else 0,
                error_type="HTTP_ERROR" if not response.success else None
            )
            
            # Report to anti-blocking engine
            if response.success:
                self.anti_blocking.report_success(proxy, response_time)
            else:
                self.anti_blocking.report_failure(proxy)
            
            # Handle response
            if response.success:
                # Extract data
                extracted = self._extract_data(response)
                
                # Save to storage
                if extracted:
                    saved = self._save_data(url_item.url, response, extracted)
                    
                    self.monitor.record_storage(
                        saved=saved,
                        duplicate=not saved
                    )
                
                # Extract and add links
                if extract_links and url_item.depth < self.url_frontier.max_depth:
                    links = response.get_links()
                    if links:
                        # Add links with lower priority
                        self.url_frontier.add_urls(
                            links,
                            priority=URLPriority.LOW,
                            depth=url_item.depth + 1,
                            referer=url_item.url
                        )
                
                # Mark completed
                self.url_frontier.mark_completed(url_item.url)
                pages_scraped += 1
                
            else:
                # Mark failed
                self.url_frontier.mark_failed(url_item.url)
            
            # Print progress
            if print_progress and pages_scraped % 10 == 0:
                self.monitor.print_summary()
        
        logger.info(f"Scraping complete: {pages_scraped} pages scraped")
        
        # Final summary
        if print_progress:
            print("\n" + "="*66)
            print("FINAL SUMMARY")
            print("="*66)
            self.monitor.print_summary()
    
    def _extract_data(self, response) -> Dict[str, Any]:
        """Extract data from response"""
        if not response.soup:
            return {}
        
        # Define extraction rules
        rules = [
            create_title_rule(),
            create_content_rule(),
            ExtractionRule(
                strategy=ExtractionStrategy.CSS,
                selector='meta[name="description"]',
                field_name='description',
                data_type=DataType.TEXT
            ),
            ExtractionRule(
                strategy=ExtractionStrategy.CSS,
                selector='time',
                field_name='published_date',
                data_type=DataType.TEXT
            ),
            ExtractionRule(
                strategy=ExtractionStrategy.CSS,
                selector='a.tag',
                field_name='tags',
                data_type=DataType.LIST,
                multiple=True
            )
        ]
        
        # Extract
        result = self.selector.extract(response.soup, rules)
        
        if result.success:
            return result.data
        else:
            logger.warning(f"Extraction errors: {result.errors}")
            return {}
    
    def _save_data(
        self,
        url: str,
        response,
        extracted_data: Dict[str, Any]
    ) -> bool:
        """Save scraped data"""
        # Create scraped data object
        data = ScrapedData(
            url=url,
            content_hash=response.content_hash(),
            title=extracted_data.get('title', ''),
            content=extracted_data.get('content', ''),
            html=response.text,
            extracted_data=extracted_data,
            status_code=response.status_code,
            content_type=response.headers.get('Content-Type', ''),
            encoding=response.encoding
        )
        
        # Save
        return self.storage.save(
            data,
            skip_if_exists=True,
            update_if_changed=True
        )
    
    def get_stats(self) -> Dict[str, Any]:
        """Get comprehensive statistics"""
        return {
            'scraper': self.scraper.get_stats(),
            'url_frontier': self.url_frontier.get_stats(),
            'storage': self.storage.get_stats(),
            'monitor': self.monitor.get_metrics().to_dict(),
            'health': self.monitor.get_health_status().value,
            'active_alerts': len(self.monitor.get_active_alerts())
        }
    
    def close(self):
        """Clean up resources"""
        self.scraper.close()
        logger.info("IntegratedScraper closed")


# Example usage
if __name__ == "__main__":
    print("="*66)
    print("INTEGRATED WEB SCRAPING EXAMPLE")
    print("="*66)
    print()
    
    # Create scraper
    scraper = IntegratedScraper(
        storage_file="example_scraped_data.json",
        max_depth=2,
        domain_delay=1.0
    )
    
    # Add seed URLs (using example.com for demonstration)
    seed_urls = [
        'https://example.com',
    ]
    
    scraper.add_urls(seed_urls, priority=URLPriority.HIGH)
    
    # Run scraper
    print("Starting scraping...")
    print()
    
    scraper.run(
        max_pages=5,
        extract_links=True,
        print_progress=True
    )
    
    # Get final stats
    print("\n" + "="*66)
    print("FINAL STATISTICS")
    print("="*66)
    
    import json
    stats = scraper.get_stats()
    print(json.dumps(stats, indent=2))
    
    # Check for alerts
    alerts = scraper.monitor.get_active_alerts()
    if alerts:
        print("\n" + "="*66)
        print("ACTIVE ALERTS")
        print("="*66)
        for alert in alerts:
            print(f"[{alert.level.value.upper()}] {alert.message}")
    
    # Clean up
    scraper.close()
    
    print("\n" + "="*66)
    print("EXAMPLE COMPLETE")
    print("="*66)
