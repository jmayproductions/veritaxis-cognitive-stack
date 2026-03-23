"""
URL Frontier Manager
===================

Advanced URL queue management with:
- Priority-based URL scheduling
- Bloom filter deduplication (memory-efficient)
- Depth tracking for crawl control
- Domain-based politeness
- URL normalization and filtering

Based on: Python Web Scraping 2E, Chapters 1, 4
"""

import hashlib
from typing import Optional, List, Set, Dict, Any
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime, timedelta
from collections import defaultdict, deque
from urllib.parse import urlparse, urljoin, urlunparse, parse_qs, urlencode
import logging


logger = logging.getLogger(__name__)


class URLPriority(Enum):
    """URL priority levels"""
    CRITICAL = 100
    HIGH = 75
    MEDIUM = 50
    LOW = 25
    BACKGROUND = 10


class URLState(Enum):
    """URL processing state"""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
    SKIPPED = "skipped"


@dataclass
class URLItem:
    """URL item in the frontier"""
    
    url: str
    priority: URLPriority = URLPriority.MEDIUM
    depth: int = 0
    referer: Optional[str] = None
    
    # State tracking
    state: URLState = URLState.PENDING
    attempts: int = 0
    max_attempts: int = 3
    
    # Timestamps
    added_at: datetime = field(default_factory=datetime.now)
    scheduled_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    
    # Metadata
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def __lt__(self, other):
        """Compare by priority (for priority queue)"""
        # Higher priority first, then earlier added_at
        if self.priority.value != other.priority.value:
            return self.priority.value > other.priority.value
        return self.added_at < other.added_at
    
    def __hash__(self):
        """Hash based on normalized URL"""
        return hash(normalize_url(self.url))


class BloomFilter:
    """
    Space-efficient probabilistic data structure for URL deduplication.
    
    Uses multiple hash functions to reduce false positives.
    Memory usage: ~1.2MB per million URLs (0.1% false positive rate)
    """
    
    def __init__(
        self,
        expected_items: int = 1_000_000,
        false_positive_rate: float = 0.001
    ):
        """
        Initialize Bloom filter.
        
        Args:
            expected_items: Expected number of items
            false_positive_rate: Target false positive rate
        """
        # Calculate optimal bit array size and number of hash functions
        import math
        
        self.expected_items = expected_items
        self.false_positive_rate = false_positive_rate
        
        # m = -(n * ln(p)) / (ln(2)^2)
        self.bit_size = int(
            -(expected_items * math.log(false_positive_rate)) / (math.log(2) ** 2)
        )
        
        # k = (m/n) * ln(2)
        self.num_hashes = int((self.bit_size / expected_items) * math.log(2))
        
        # Bit array (using set for simplicity; production would use bitarray)
        self.bit_array = set()
        
        self.items_added = 0
        
        logger.info(
            f"BloomFilter initialized: {self.bit_size} bits, "
            f"{self.num_hashes} hashes, "
            f"capacity={expected_items}, "
            f"fp_rate={false_positive_rate}"
        )
    
    def _hash(self, item: str, seed: int) -> int:
        """Generate hash for item with seed"""
        hash_input = f"{item}{seed}".encode('utf-8')
        hash_value = int(hashlib.sha256(hash_input).hexdigest(), 16)
        return hash_value % self.bit_size
    
    def add(self, item: str):
        """Add item to Bloom filter"""
        for i in range(self.num_hashes):
            hash_val = self._hash(item, i)
            self.bit_array.add(hash_val)
        
        self.items_added += 1
    
    def contains(self, item: str) -> bool:
        """
        Check if item might be in the set.
        
        Returns:
            True if item might be present (or false positive)
            False if item is definitely not present
        """
        for i in range(self.num_hashes):
            hash_val = self._hash(item, i)
            if hash_val not in self.bit_array:
                return False
        return True
    
    def __contains__(self, item: str) -> bool:
        """Allow 'in' operator"""
        return self.contains(item)
    
    @property
    def estimated_fp_rate(self) -> float:
        """Estimate current false positive rate"""
        import math
        
        if self.items_added == 0:
            return 0.0
        
        # p ≈ (1 - e^(-kn/m))^k
        exponent = -(self.num_hashes * self.items_added) / self.bit_size
        return (1 - math.exp(exponent)) ** self.num_hashes
    
    def get_stats(self) -> Dict[str, Any]:
        """Get Bloom filter statistics"""
        return {
            'bit_size': self.bit_size,
            'num_hashes': self.num_hashes,
            'items_added': self.items_added,
            'capacity': self.expected_items,
            'utilization': self.items_added / self.expected_items,
            'target_fp_rate': self.false_positive_rate,
            'estimated_fp_rate': self.estimated_fp_rate,
            'memory_bits': len(self.bit_array)
        }


def normalize_url(url: str, sort_params: bool = True) -> str:
    """
    Normalize URL for consistent deduplication.
    
    - Lowercase scheme and domain
    - Remove default ports (80, 443)
    - Remove fragments (#)
    - Sort query parameters (optional)
    - Remove trailing slashes
    
    Args:
        url: URL to normalize
        sort_params: Sort query parameters alphabetically
    
    Returns:
        Normalized URL
    """
    parsed = urlparse(url)
    
    # Lowercase scheme and netloc
    scheme = parsed.scheme.lower()
    netloc = parsed.netloc.lower()
    
    # Remove default ports
    if ':80' in netloc and scheme == 'http':
        netloc = netloc.replace(':80', '')
    elif ':443' in netloc and scheme == 'https':
        netloc = netloc.replace(':443', '')
    
    # Normalize path
    path = parsed.path
    if not path:
        path = '/'
    
    # Remove trailing slash (except for root)
    if len(path) > 1 and path.endswith('/'):
        path = path[:-1]
    
    # Sort query parameters if requested
    query = parsed.query
    if sort_params and query:
        params = parse_qs(query, keep_blank_values=True)
        sorted_params = sorted(params.items())
        query = urlencode(sorted_params, doseq=True)
    
    # Reconstruct URL (without fragment)
    normalized = urlunparse((
        scheme,
        netloc,
        path,
        parsed.params,
        query,
        ''  # Remove fragment
    ))
    
    return normalized


class URLFrontier:
    """
    Advanced URL frontier with priority queues and Bloom filter deduplication.
    
    Features:
    - Priority-based URL scheduling
    - Memory-efficient deduplication (Bloom filter)
    - Depth-limited crawling
    - Domain-based politeness (per-domain delays)
    - URL filtering and normalization
    
    Example:
        frontier = URLFrontier(
            max_depth=3,
            use_bloom_filter=True
        )
        
        # Add seed URLs
        frontier.add_url("https://example.com", priority=URLPriority.HIGH)
        
        # Get next URL to crawl
        url_item = frontier.get_next_url()
        
        # After crawling, mark as completed and add discovered links
        frontier.mark_completed(url_item.url)
        frontier.add_urls(discovered_links, referer=url_item.url, depth=url_item.depth + 1)
    """
    
    def __init__(
        self,
        max_depth: int = 3,
        max_urls: int = 100_000,
        use_bloom_filter: bool = True,
        bloom_capacity: int = 1_000_000,
        domain_delay: float = 1.0,
        respect_robots_txt: bool = True,
        url_filters: Optional[List[str]] = None
    ):
        """
        Initialize URL frontier.
        
        Args:
            max_depth: Maximum crawl depth (0 = seed URLs only)
            max_urls: Maximum total URLs to process
            use_bloom_filter: Use Bloom filter for deduplication
            bloom_capacity: Bloom filter capacity
            domain_delay: Minimum delay between requests to same domain (seconds)
            respect_robots_txt: Check robots.txt (placeholder)
            url_filters: URL patterns to exclude (regex)
        """
        self.max_depth = max_depth
        self.max_urls = max_urls
        self.use_bloom_filter = use_bloom_filter
        self.domain_delay = domain_delay
        self.respect_robots_txt = respect_robots_txt
        
        # URL queues by priority
        self.queues: Dict[URLPriority, deque] = {
            priority: deque() for priority in URLPriority
        }
        
        # Deduplication
        if use_bloom_filter:
            self.bloom_filter = BloomFilter(expected_items=bloom_capacity)
            self.seen_urls: Set[str] = set()  # Exact tracking for small sets
        else:
            self.bloom_filter = None
            self.seen_urls: Set[str] = set()
        
        # URL state tracking
        self.url_states: Dict[str, URLState] = {}
        self.url_items: Dict[str, URLItem] = {}
        
        # Domain tracking (for politeness)
        self.domain_last_access: Dict[str, datetime] = {}
        
        # Statistics
        self.stats = {
            'urls_added': 0,
            'urls_completed': 0,
            'urls_failed': 0,
            'urls_skipped': 0,
            'urls_in_progress': 0,
            'urls_pending': 0
        }
        
        # URL filters (regex patterns to exclude)
        self.url_filters = url_filters or []
        
        logger.info(
            f"URLFrontier initialized: max_depth={max_depth}, "
            f"max_urls={max_urls}, bloom_filter={use_bloom_filter}"
        )
    
    def add_url(
        self,
        url: str,
        priority: URLPriority = URLPriority.MEDIUM,
        depth: int = 0,
        referer: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> bool:
        """
        Add URL to frontier.
        
        Args:
            url: URL to add
            priority: URL priority level
            depth: Crawl depth
            referer: Referring URL
            metadata: Additional metadata
        
        Returns:
            True if added, False if duplicate/filtered
        """
        # Normalize URL
        normalized_url = normalize_url(url)
        
        # Check if already seen
        if self._is_seen(normalized_url):
            logger.debug(f"URL already seen: {normalized_url}")
            return False
        
        # Check depth limit
        if depth > self.max_depth:
            logger.debug(f"URL exceeds max depth ({depth} > {self.max_depth}): {normalized_url}")
            self.stats['urls_skipped'] += 1
            return False
        
        # Check max URLs limit
        if self.stats['urls_added'] >= self.max_urls:
            logger.warning(f"Max URLs limit reached ({self.max_urls})")
            return False
        
        # Apply URL filters
        if self._is_filtered(normalized_url):
            logger.debug(f"URL filtered: {normalized_url}")
            self.stats['urls_skipped'] += 1
            return False
        
        # Create URL item
        url_item = URLItem(
            url=normalized_url,
            priority=priority,
            depth=depth,
            referer=referer,
            metadata=metadata or {}
        )
        
        # Add to queue
        self.queues[priority].append(url_item)
        
        # Mark as seen
        self._mark_seen(normalized_url)
        
        # Track state
        self.url_states[normalized_url] = URLState.PENDING
        self.url_items[normalized_url] = url_item
        
        # Update stats
        self.stats['urls_added'] += 1
        self.stats['urls_pending'] += 1
        
        logger.debug(f"Added URL: {normalized_url} (depth={depth}, priority={priority.name})")
        
        return True
    
    def add_urls(
        self,
        urls: List[str],
        priority: URLPriority = URLPriority.MEDIUM,
        depth: int = 0,
        referer: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> int:
        """
        Add multiple URLs to frontier.
        
        Returns:
            Number of URLs successfully added
        """
        added_count = 0
        
        for url in urls:
            if self.add_url(url, priority, depth, referer, metadata):
                added_count += 1
        
        logger.info(f"Added {added_count}/{len(urls)} URLs")
        
        return added_count
    
    def get_next_url(self, respect_domain_delay: bool = True) -> Optional[URLItem]:
        """
        Get next URL to crawl, respecting priorities and domain delays.
        
        Args:
            respect_domain_delay: Apply domain-based politeness delay
        
        Returns:
            URLItem or None if no URLs available
        """
        # Try each priority level from high to low
        for priority in sorted(URLPriority, key=lambda p: p.value, reverse=True):
            queue = self.queues[priority]
            
            # Try to find a URL that respects domain delay
            for _ in range(len(queue)):
                if not queue:
                    break
                
                url_item = queue.popleft()
                
                # Check domain delay
                if respect_domain_delay:
                    domain = urlparse(url_item.url).netloc
                    last_access = self.domain_last_access.get(domain)
                    
                    if last_access:
                        elapsed = (datetime.now() - last_access).total_seconds()
                        if elapsed < self.domain_delay:
                            # Put back at end of queue and try next URL
                            queue.append(url_item)
                            continue
                    
                    # Update last access time
                    self.domain_last_access[domain] = datetime.now()
                
                # Mark as in progress
                url_item.state = URLState.IN_PROGRESS
                url_item.scheduled_at = datetime.now()
                self.url_states[url_item.url] = URLState.IN_PROGRESS
                
                self.stats['urls_pending'] -= 1
                self.stats['urls_in_progress'] += 1
                
                logger.debug(f"Retrieved URL: {url_item.url} (priority={priority.name})")
                
                return url_item
        
        # No URLs available
        return None
    
    def mark_completed(self, url: str):
        """Mark URL as successfully completed"""
        normalized_url = normalize_url(url)
        
        if normalized_url in self.url_items:
            url_item = self.url_items[normalized_url]
            url_item.state = URLState.COMPLETED
            url_item.completed_at = datetime.now()
            self.url_states[normalized_url] = URLState.COMPLETED
            
            self.stats['urls_in_progress'] -= 1
            self.stats['urls_completed'] += 1
            
            logger.debug(f"Marked completed: {normalized_url}")
    
    def mark_failed(self, url: str, retry: bool = True):
        """
        Mark URL as failed.
        
        Args:
            url: Failed URL
            retry: Retry if attempts < max_attempts
        """
        normalized_url = normalize_url(url)
        
        if normalized_url in self.url_items:
            url_item = self.url_items[normalized_url]
            url_item.attempts += 1
            
            if retry and url_item.attempts < url_item.max_attempts:
                # Re-add to queue with lower priority
                url_item.state = URLState.PENDING
                url_item.priority = URLPriority.LOW
                self.queues[URLPriority.LOW].append(url_item)
                
                self.stats['urls_in_progress'] -= 1
                self.stats['urls_pending'] += 1
                
                logger.debug(
                    f"Re-queued failed URL (attempt {url_item.attempts}): {normalized_url}"
                )
            else:
                # Mark as permanently failed
                url_item.state = URLState.FAILED
                self.url_states[normalized_url] = URLState.FAILED
                
                self.stats['urls_in_progress'] -= 1
                self.stats['urls_failed'] += 1
                
                logger.warning(f"Marked failed (max retries): {normalized_url}")
    
    def _is_seen(self, url: str) -> bool:
        """Check if URL has been seen before"""
        if self.use_bloom_filter and self.bloom_filter:
            # Check Bloom filter first (fast, probabilistic)
            if url in self.bloom_filter:
                # Confirm with exact set (slower, but accurate)
                return url in self.seen_urls
            return False
        else:
            return url in self.seen_urls
    
    def _mark_seen(self, url: str):
        """Mark URL as seen"""
        if self.use_bloom_filter and self.bloom_filter:
            self.bloom_filter.add(url)
        self.seen_urls.add(url)
    
    def _is_filtered(self, url: str) -> bool:
        """Check if URL matches any filter patterns"""
        if not self.url_filters:
            return False
        
        import re
        for pattern in self.url_filters:
            if re.search(pattern, url):
                return True
        
        return False
    
    def has_pending_urls(self) -> bool:
        """Check if there are pending URLs"""
        return self.stats['urls_pending'] > 0
    
    def get_stats(self) -> Dict[str, Any]:
        """Get frontier statistics"""
        stats = dict(self.stats)
        stats['total_urls'] = len(self.seen_urls)
        stats['domains_tracked'] = len(self.domain_last_access)
        
        # Queue sizes by priority
        stats['queue_sizes'] = {
            priority.name: len(queue)
            for priority, queue in self.queues.items()
        }
        
        # Bloom filter stats
        if self.bloom_filter:
            stats['bloom_filter'] = self.bloom_filter.get_stats()
        
        return stats
    
    def get_urls_by_state(self, state: URLState) -> List[str]:
        """Get all URLs in a specific state"""
        return [
            url for url, url_state in self.url_states.items()
            if url_state == state
        ]
    
    def clear(self):
        """Clear all URLs and reset frontier"""
        for queue in self.queues.values():
            queue.clear()
        
        self.seen_urls.clear()
        self.url_states.clear()
        self.url_items.clear()
        self.domain_last_access.clear()
        
        if self.bloom_filter:
            self.bloom_filter = BloomFilter(expected_items=1_000_000)
        
        self.stats = {
            'urls_added': 0,
            'urls_completed': 0,
            'urls_failed': 0,
            'urls_skipped': 0,
            'urls_in_progress': 0,
            'urls_pending': 0
        }
        
        logger.info("URLFrontier cleared")


# Example usage
if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Create frontier
    frontier = URLFrontier(
        max_depth=2,
        max_urls=1000,
        use_bloom_filter=True,
        domain_delay=1.0
    )
    
    # Add seed URLs
    print("=== Adding Seed URLs ===")
    frontier.add_url(
        "https://example.com",
        priority=URLPriority.HIGH,
        depth=0
    )
    frontier.add_url(
        "https://example.org",
        priority=URLPriority.MEDIUM,
        depth=0
    )
    
    # Simulate crawling
    print("\n=== Simulating Crawl ===")
    for i in range(5):
        url_item = frontier.get_next_url()
        
        if url_item:
            print(f"\nCrawling: {url_item.url} (depth={url_item.depth})")
            
            # Simulate discovering links
            if url_item.depth < frontier.max_depth:
                discovered = [
                    f"{url_item.url}/page{j}"
                    for j in range(3)
                ]
                
                added = frontier.add_urls(
                    discovered,
                    depth=url_item.depth + 1,
                    referer=url_item.url,
                    priority=URLPriority.MEDIUM
                )
                print(f"  Discovered {len(discovered)} links, added {added}")
            
            # Mark as completed
            frontier.mark_completed(url_item.url)
        else:
            print("No more URLs")
            break
    
    # Print statistics
    print("\n=== Frontier Statistics ===")
    stats = frontier.get_stats()
    for key, value in stats.items():
        if key != 'bloom_filter':
            print(f"{key}: {value}")
    
    if 'bloom_filter' in stats:
        print("\nBloom Filter:")
        for key, value in stats['bloom_filter'].items():
            print(f"  {key}: {value}")
