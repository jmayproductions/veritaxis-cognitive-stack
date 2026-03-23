"""
Anti-Blocking Engine
====================

Evasion techniques to avoid detection and blocking:
- User agent rotation
- Proxy management
- Rate limiting
- Request header randomization
- Behavior mimicking

Based on: Python Web Scraping 2E, Chapter 3
"""

import random
import time
from typing import List, Optional, Dict, Any
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime, timedelta
import logging
from collections import deque


logger = logging.getLogger(__name__)


class ProxyProtocol(Enum):
    """Proxy protocol types"""
    HTTP = "http"
    HTTPS = "https"
    SOCKS4 = "socks4"
    SOCKS5 = "socks5"


@dataclass
class Proxy:
    """Proxy server configuration"""
    host: str
    port: int
    protocol: ProxyProtocol = ProxyProtocol.HTTP
    username: Optional[str] = None
    password: Optional[str] = None
    
    # Proxy health
    success_count: int = 0
    failure_count: int = 0
    last_used: Optional[datetime] = None
    response_times: List[float] = field(default_factory=list)
    is_active: bool = True
    
    def get_url(self) -> str:
        """Get proxy URL for requests"""
        if self.username and self.password:
            return f"{self.protocol.value}://{self.username}:{self.password}@{self.host}:{self.port}"
        return f"{self.protocol.value}://{self.host}:{self.port}"
    
    def get_dict(self) -> Dict[str, str]:
        """Get proxy dict for requests library"""
        proxy_url = self.get_url()
        return {
            'http': proxy_url,
            'https': proxy_url
        }
    
    @property
    def success_rate(self) -> float:
        """Calculate success rate"""
        total = self.success_count + self.failure_count
        if total == 0:
            return 1.0
        return self.success_count / total
    
    @property
    def avg_response_time(self) -> float:
        """Calculate average response time"""
        if not self.response_times:
            return 0.0
        return sum(self.response_times) / len(self.response_times)


class UserAgentRotator:
    """
    Rotates user agents to avoid detection.
    
    Includes common browsers across different platforms.
    """
    
    # Real-world user agents (Nov 2025)
    USER_AGENTS = [
        # Chrome on Windows
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/118.0.0.0 Safari/537.36",
        
        # Chrome on Mac
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/118.0.0.0 Safari/537.36",
        
        # Firefox on Windows
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:109.0) Gecko/20100101 Firefox/119.0",
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:109.0) Gecko/20100101 Firefox/118.0",
        
        # Firefox on Mac
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10.15; rv:109.0) Gecko/20100101 Firefox/119.0",
        
        # Safari on Mac
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Safari/605.1.15",
        
        # Edge on Windows
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36 Edg/119.0.0.0",
        
        # Chrome on Linux
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36",
        
        # Mobile Chrome (Android)
        "Mozilla/5.0 (Linux; Android 10; SM-G973F) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Mobile Safari/537.36",
        
        # Mobile Safari (iPhone)
        "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1",
    ]
    
    def __init__(self, custom_agents: Optional[List[str]] = None):
        """
        Initialize user agent rotator.
        
        Args:
            custom_agents: Additional custom user agents
        """
        self.user_agents = list(self.USER_AGENTS)
        
        if custom_agents:
            self.user_agents.extend(custom_agents)
        
        self.usage_count = {ua: 0 for ua in self.user_agents}
        
        logger.info(f"UserAgentRotator initialized with {len(self.user_agents)} agents")
    
    def get_random(self) -> str:
        """Get random user agent"""
        agent = random.choice(self.user_agents)
        self.usage_count[agent] += 1
        return agent
    
    def get_least_used(self) -> str:
        """Get least used user agent"""
        agent = min(self.user_agents, key=lambda ua: self.usage_count[ua])
        self.usage_count[agent] += 1
        return agent
    
    def get_by_browser(self, browser: str) -> str:
        """
        Get user agent for specific browser.
        
        Args:
            browser: Browser name (chrome, firefox, safari, edge)
        
        Returns:
            User agent string
        """
        browser = browser.lower()
        matching = [ua for ua in self.user_agents if browser in ua.lower()]
        
        if not matching:
            logger.warning(f"No user agent found for browser: {browser}, using random")
            return self.get_random()
        
        return random.choice(matching)


class RateLimiter:
    """
    Implements rate limiting with token bucket algorithm.
    
    Prevents overwhelming target servers and reduces detection risk.
    """
    
    def __init__(
        self,
        max_requests_per_second: float = 1.0,
        max_requests_per_minute: int = 30,
        burst_size: int = 5
    ):
        """
        Initialize rate limiter.
        
        Args:
            max_requests_per_second: Maximum requests per second
            max_requests_per_minute: Maximum requests per minute
            burst_size: Maximum burst requests allowed
        """
        self.max_rps = max_requests_per_second
        self.max_rpm = max_requests_per_minute
        self.burst_size = burst_size
        
        # Token bucket
        self.tokens = burst_size
        self.last_update = datetime.now()
        
        # Request history (for per-minute limit)
        self.request_history: deque = deque()
        
        logger.info(
            f"RateLimiter initialized: {max_rps} req/s, "
            f"{max_requests_per_minute} req/min, burst={burst_size}"
        )
    
    def wait_if_needed(self) -> float:
        """
        Wait if rate limit would be exceeded.
        
        Returns:
            Time waited in seconds
        """
        # Check per-minute limit
        now = datetime.now()
        cutoff = now - timedelta(minutes=1)
        
        # Remove old requests
        while self.request_history and self.request_history[0] < cutoff:
            self.request_history.popleft()
        
        # Check if we'd exceed per-minute limit
        if len(self.request_history) >= self.max_rpm:
            # Wait until oldest request expires
            sleep_until = self.request_history[0] + timedelta(minutes=1)
            sleep_time = (sleep_until - now).total_seconds()
            
            if sleep_time > 0:
                logger.debug(f"Rate limit (per-minute): waiting {sleep_time:.2f}s")
                time.sleep(sleep_time)
                now = datetime.now()
        
        # Refill tokens based on time elapsed
        elapsed = (now - self.last_update).total_seconds()
        self.tokens = min(
            self.burst_size,
            self.tokens + elapsed * self.max_rps
        )
        self.last_update = now
        
        # Check if we have tokens
        if self.tokens < 1.0:
            # Wait until we have a token
            sleep_time = (1.0 - self.tokens) / self.max_rps
            logger.debug(f"Rate limit (per-second): waiting {sleep_time:.2f}s")
            time.sleep(sleep_time)
            
            now = datetime.now()
            elapsed = (now - self.last_update).total_seconds()
            self.tokens = min(
                self.burst_size,
                self.tokens + elapsed * self.max_rps
            )
            self.last_update = now
            
            total_wait = sleep_time
        else:
            total_wait = 0.0
        
        # Consume token
        self.tokens -= 1.0
        self.request_history.append(now)
        
        return total_wait


class ProxyManager:
    """
    Manages proxy rotation and health tracking.
    
    Automatically selects healthy proxies and retires failing ones.
    """
    
    def __init__(
        self,
        proxies: Optional[List[Proxy]] = None,
        max_failures: int = 5,
        rotation_strategy: str = "round_robin"  # round_robin, random, least_used
    ):
        """
        Initialize proxy manager.
        
        Args:
            proxies: List of proxy configurations
            max_failures: Max failures before marking proxy inactive
            rotation_strategy: How to select next proxy
        """
        self.proxies = proxies or []
        self.max_failures = max_failures
        self.rotation_strategy = rotation_strategy
        self.current_index = 0
        
        logger.info(
            f"ProxyManager initialized with {len(self.proxies)} proxies, "
            f"strategy={rotation_strategy}"
        )
    
    def add_proxy(
        self,
        host: str,
        port: int,
        protocol: str = "http",
        username: Optional[str] = None,
        password: Optional[str] = None
    ):
        """Add a proxy to the pool"""
        proxy = Proxy(
            host=host,
            port=port,
            protocol=ProxyProtocol(protocol.lower()),
            username=username,
            password=password
        )
        self.proxies.append(proxy)
        logger.info(f"Added proxy: {host}:{port}")
    
    def get_next_proxy(self) -> Optional[Proxy]:
        """
        Get next proxy based on rotation strategy.
        
        Returns:
            Proxy instance or None if no active proxies
        """
        if not self.proxies:
            return None
        
        active_proxies = [p for p in self.proxies if p.is_active]
        
        if not active_proxies:
            logger.warning("No active proxies available")
            return None
        
        if self.rotation_strategy == "round_robin":
            proxy = active_proxies[self.current_index % len(active_proxies)]
            self.current_index += 1
        
        elif self.rotation_strategy == "random":
            proxy = random.choice(active_proxies)
        
        elif self.rotation_strategy == "least_used":
            proxy = min(active_proxies, key=lambda p: p.success_count + p.failure_count)
        
        elif self.rotation_strategy == "best_performance":
            # Choose proxy with best success rate and response time
            proxy = max(
                active_proxies,
                key=lambda p: p.success_rate / (1.0 + p.avg_response_time)
            )
        
        else:
            logger.warning(f"Unknown strategy {self.rotation_strategy}, using random")
            proxy = random.choice(active_proxies)
        
        proxy.last_used = datetime.now()
        return proxy
    
    def report_success(self, proxy: Proxy, response_time: float):
        """Report successful proxy use"""
        proxy.success_count += 1
        proxy.response_times.append(response_time)
        
        # Keep only recent response times
        if len(proxy.response_times) > 100:
            proxy.response_times = proxy.response_times[-100:]
        
        logger.debug(
            f"Proxy success: {proxy.host}:{proxy.port} "
            f"(rate={proxy.success_rate:.2f}, time={response_time:.2f}s)"
        )
    
    def report_failure(self, proxy: Proxy):
        """Report failed proxy use"""
        proxy.failure_count += 1
        
        # Deactivate if too many failures
        if proxy.failure_count >= self.max_failures:
            proxy.is_active = False
            logger.warning(
                f"Proxy deactivated due to failures: {proxy.host}:{proxy.port} "
                f"(failures={proxy.failure_count})"
            )
        else:
            logger.debug(
                f"Proxy failure: {proxy.host}:{proxy.port} "
                f"({proxy.failure_count}/{self.max_failures})"
            )
    
    def get_proxy_stats(self) -> Dict[str, Any]:
        """Get proxy pool statistics"""
        active_count = sum(1 for p in self.proxies if p.is_active)
        
        return {
            'total_proxies': len(self.proxies),
            'active_proxies': active_count,
            'inactive_proxies': len(self.proxies) - active_count,
            'proxies': [
                {
                    'host': p.host,
                    'port': p.port,
                    'protocol': p.protocol.value,
                    'active': p.is_active,
                    'success_rate': p.success_rate,
                    'avg_response_time': p.avg_response_time,
                    'total_requests': p.success_count + p.failure_count
                }
                for p in self.proxies
            ]
        }


class AntiBlockingEngine:
    """
    Comprehensive anti-blocking engine.
    
    Combines user agent rotation, proxy management, rate limiting,
    and request header randomization to avoid detection.
    
    Example:
        engine = AntiBlockingEngine(
            use_proxies=True,
            use_user_agent_rotation=True,
            max_requests_per_second=2.0
        )
        
        # Add proxies
        engine.proxy_manager.add_proxy("proxy1.com", 8080)
        engine.proxy_manager.add_proxy("proxy2.com", 8080)
        
        # Get headers and proxy for request
        headers = engine.get_request_headers()
        proxy = engine.get_proxy()
        
        # After request, report result
        if success:
            engine.report_success(proxy, response_time)
        else:
            engine.report_failure(proxy)
    """
    
    def __init__(
        self,
        use_user_agent_rotation: bool = True,
        use_proxies: bool = False,
        use_rate_limiting: bool = True,
        max_requests_per_second: float = 2.0,
        max_requests_per_minute: int = 60,
        proxy_rotation_strategy: str = "round_robin"
    ):
        """
        Initialize anti-blocking engine.
        
        Args:
            use_user_agent_rotation: Enable user agent rotation
            use_proxies: Enable proxy rotation
            use_rate_limiting: Enable rate limiting
            max_requests_per_second: Max requests per second
            max_requests_per_minute: Max requests per minute
            proxy_rotation_strategy: Proxy selection strategy
        """
        self.use_user_agent_rotation = use_user_agent_rotation
        self.use_proxies = use_proxies
        self.use_rate_limiting = use_rate_limiting
        
        # Initialize components
        self.user_agent_rotator = UserAgentRotator() if use_user_agent_rotation else None
        self.rate_limiter = RateLimiter(
            max_requests_per_second=max_requests_per_second,
            max_requests_per_minute=max_requests_per_minute
        ) if use_rate_limiting else None
        self.proxy_manager = ProxyManager(
            rotation_strategy=proxy_rotation_strategy
        ) if use_proxies else None
        
        logger.info(
            f"AntiBlockingEngine initialized: "
            f"ua_rotation={use_user_agent_rotation}, "
            f"proxies={use_proxies}, "
            f"rate_limiting={use_rate_limiting}"
        )
    
    def get_request_headers(self, base_headers: Optional[Dict[str, str]] = None) -> Dict[str, str]:
        """
        Get request headers with anti-blocking measures.
        
        Args:
            base_headers: Base headers to extend
        
        Returns:
            Headers dict with user agent and other randomized headers
        """
        headers = base_headers.copy() if base_headers else {}
        
        # Add user agent
        if self.use_user_agent_rotation and self.user_agent_rotator:
            headers['User-Agent'] = self.user_agent_rotator.get_random()
        
        # Randomize accept-language
        languages = [
            'en-US,en;q=0.9',
            'en-GB,en;q=0.9',
            'en-US,en;q=0.9,es;q=0.8',
            'en-US,en;q=0.9,fr;q=0.8'
        ]
        headers['Accept-Language'] = random.choice(languages)
        
        # Add realistic headers
        if 'Accept' not in headers:
            headers['Accept'] = 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8'
        
        if 'Accept-Encoding' not in headers:
            headers['Accept-Encoding'] = 'gzip, deflate, br'
        
        # DNT (Do Not Track) - randomize
        if random.random() > 0.5:
            headers['DNT'] = '1'
        
        return headers
    
    def get_proxy(self) -> Optional[Dict[str, str]]:
        """
        Get proxy configuration for request.
        
        Returns:
            Proxy dict for requests library, or None
        """
        if not self.use_proxies or not self.proxy_manager:
            return None
        
        proxy = self.proxy_manager.get_next_proxy()
        if proxy:
            return proxy.get_dict()
        
        return None
    
    def wait_if_needed(self) -> float:
        """
        Apply rate limiting if enabled.
        
        Returns:
            Time waited in seconds
        """
        if self.use_rate_limiting and self.rate_limiter:
            return self.rate_limiter.wait_if_needed()
        return 0.0
    
    def report_success(self, proxy: Optional[Proxy], response_time: float):
        """Report successful request"""
        if proxy and self.proxy_manager:
            self.proxy_manager.report_success(proxy, response_time)
    
    def report_failure(self, proxy: Optional[Proxy]):
        """Report failed request"""
        if proxy and self.proxy_manager:
            self.proxy_manager.report_failure(proxy)
    
    def get_stats(self) -> Dict[str, Any]:
        """Get anti-blocking statistics"""
        stats = {
            'user_agent_rotation': self.use_user_agent_rotation,
            'proxy_rotation': self.use_proxies,
            'rate_limiting': self.use_rate_limiting
        }
        
        if self.proxy_manager:
            stats['proxy_stats'] = self.proxy_manager.get_proxy_stats()
        
        if self.user_agent_rotator:
            stats['user_agents_count'] = len(self.user_agent_rotator.user_agents)
        
        return stats


# Example usage
if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Example: Anti-blocking with proxies
    engine = AntiBlockingEngine(
        use_user_agent_rotation=True,
        use_proxies=True,
        use_rate_limiting=True,
        max_requests_per_second=2.0
    )
    
    # Add some example proxies
    engine.proxy_manager.add_proxy("proxy1.example.com", 8080)
    engine.proxy_manager.add_proxy("proxy2.example.com", 8080)
    engine.proxy_manager.add_proxy("proxy3.example.com", 8080)
    
    # Simulate requests
    for i in range(5):
        print(f"\n=== Request {i + 1} ===")
        
        # Wait for rate limiting
        wait_time = engine.wait_if_needed()
        if wait_time > 0:
            print(f"Waited {wait_time:.2f}s for rate limit")
        
        # Get headers and proxy
        headers = engine.get_request_headers()
        proxy = engine.get_proxy()
        
        print(f"User-Agent: {headers.get('User-Agent')}")
        print(f"Proxy: {proxy}")
        
        # Simulate request success/failure
        success = random.random() > 0.2  # 80% success rate
        response_time = random.uniform(0.5, 2.0)
        
        if success:
            print(f"✓ Success ({response_time:.2f}s)")
            # Note: Would need to track proxy object to report properly
        else:
            print("✗ Failed")
    
    # Print stats
    print("\n=== Anti-Blocking Stats ===")
    stats = engine.get_stats()
    import json
    print(json.dumps(stats, indent=2, default=str))
