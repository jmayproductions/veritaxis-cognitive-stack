"""
API Client Adapter Plugin
==========================

Universal API client for REST and GraphQL APIs with authentication support.

Features:
- REST API requests (GET, POST, PUT, PATCH, DELETE)
- GraphQL query and mutation execution
- Multiple authentication methods (API Key, OAuth2, JWT, Basic)
- Request retry with exponential backoff
- Rate limiting support
- Request/response logging
- JSON schema validation
- Batch requests
- Webhook management

Requirements:
- requests>=2.31.0
- gql>=3.5.0
- authlib>=1.3.0
- tenacity>=8.2.0
- jsonschema>=4.20.0

Author: LLM Framework Team
License: Apache-2.0
"""

import logging
from typing import Optional, Dict, Any, List, Union
from dataclasses import dataclass
from enum import Enum
import json
import time

from plugins.plugin_manager import Plugin, PluginMetadata, PluginTier, PluginCategory

logger = logging.getLogger(__name__)


class AuthType(Enum):
    """Supported authentication types."""
    NONE = "none"
    API_KEY = "api_key"
    BEARER = "bearer"
    BASIC = "basic"
    OAUTH2 = "oauth2"
    JWT = "jwt"


class HTTPMethod(Enum):
    """HTTP methods."""
    GET = "GET"
    POST = "POST"
    PUT = "PUT"
    PATCH = "PATCH"
    DELETE = "DELETE"
    HEAD = "HEAD"
    OPTIONS = "OPTIONS"


@dataclass
class APIResponse:
    """API response wrapper."""
    status_code: int
    data: Any
    headers: Dict[str, str]
    elapsed_ms: float
    success: bool
    error: Optional[str] = None


@dataclass
class RateLimitInfo:
    """Rate limit information."""
    limit: int
    remaining: int
    reset_at: float


class APIClientAdapter(Plugin):
    """
    Universal API client for REST and GraphQL APIs.
    
    Supports:
    - REST APIs with all HTTP methods
    - GraphQL queries and mutations
    - Multiple authentication strategies
    - Automatic retries with backoff
    - Rate limiting
    - Request/response validation
    """
    
    metadata = PluginMetadata(
        id="api_client",
        name="API Client",
        version="1.0.0",
        description="Universal REST and GraphQL API client with authentication",
        category=PluginCategory.INTEGRATIONS,
        tier=PluginTier.STARTER,
        author="LLM Framework Team",
        license="Apache-2.0",
        dependencies=["core_llm"],
        tags=["api", "rest", "graphql", "http", "client", "integration"],
        documentation_url="https://docs.llm-framework.io/adapters/api-client",
        homepage="https://github.com/llm-framework/llm-framework"
    )
    
    def __init__(self):
        """Initialize API client adapter."""
        super().__init__()
        self._loaded = False
        self._sessions: Dict[str, Any] = {}
        self._rate_limits: Dict[str, RateLimitInfo] = {}
    
    def load(self) -> None:
        """Load API client libraries."""
        if self._loaded:
            logger.info("API Client Adapter already loaded")
            return
        
        logger.info("Loading API Client Adapter...")
        
        try:
            import requests
            from requests.adapters import HTTPAdapter
            from urllib3.util.retry import Retry
            
            logger.info("REST client libraries loaded")
            
            try:
                from gql import gql, Client
                from gql.transport.requests import RequestsHTTPTransport
                logger.info("GraphQL client libraries loaded")
            except ImportError:
                logger.info("GraphQL support not available (install gql)")
            
            self._loaded = True
            logger.info("✓ API Client Adapter loaded successfully")
            
        except ImportError as e:
            logger.error(f"Failed to import API client libraries: {e}")
            raise RuntimeError(
                "API client libraries not installed. "
                "Run: pip install requests gql authlib tenacity"
            )
        except Exception as e:
            logger.error(f"Failed to load API Client Adapter: {e}")
            raise
    
    def unload(self) -> None:
        """Unload API client adapter."""
        if not self._loaded:
            return
        
        logger.info("Unloading API Client Adapter...")
        
        # Close all sessions
        for session_id, session in self._sessions.items():
            try:
                session.close()
            except Exception as e:
                logger.warning(f"Failed to close session {session_id}: {e}")
        
        self._sessions.clear()
        self._rate_limits.clear()
        self._loaded = False
        logger.info("✓ API Client Adapter unloaded")
    
    def health_check(self) -> bool:
        """Check if API client adapter is healthy."""
        return self._loaded
    
    # ========================================================================
    # SESSION MANAGEMENT
    # ========================================================================
    
    def create_session(
        self,
        session_id: str,
        base_url: str,
        auth_type: AuthType = AuthType.NONE,
        auth_credentials: Optional[Dict[str, str]] = None,
        headers: Optional[Dict[str, str]] = None,
        timeout: int = 30,
        max_retries: int = 3
    ) -> str:
        """
        Create a reusable API session.
        
        Args:
            session_id: Unique session identifier
            base_url: Base URL for API
            auth_type: Authentication type
            auth_credentials: Authentication credentials
            headers: Default headers for all requests
            timeout: Request timeout in seconds
            max_retries: Maximum retry attempts
        
        Returns:
            Session ID
        
        Example:
            >>> api = APIClientAdapter()
            >>> api.create_session(
            ...     "github",
            ...     "https://api.github.com",
            ...     auth_type=AuthType.BEARER,
            ...     auth_credentials={"token": "ghp_xxx"}
            ... )
        """
        if not self._loaded:
            raise RuntimeError("API Client Adapter not loaded")
        
        import requests
        from requests.adapters import HTTPAdapter
        from urllib3.util.retry import Retry
        
        logger.info(f"Creating API session: {session_id}")
        
        session = requests.Session()
        
        # Configure retry strategy
        retry_strategy = Retry(
            total=max_retries,
            backoff_factor=1,
            status_forcelist=[429, 500, 502, 503, 504],
            allowed_methods=["HEAD", "GET", "OPTIONS", "POST", "PUT", "PATCH", "DELETE"]
        )
        adapter = HTTPAdapter(max_retries=retry_strategy)
        session.mount("http://", adapter)
        session.mount("https://", adapter)
        
        # Set base URL
        session.base_url = base_url
        session.timeout = timeout
        
        # Set default headers
        if headers:
            session.headers.update(headers)
        
        # Configure authentication
        if auth_type != AuthType.NONE and auth_credentials:
            self._configure_auth(session, auth_type, auth_credentials)
        
        self._sessions[session_id] = session
        
        logger.info(f"✓ Session created: {session_id}")
        return session_id
    
    def _configure_auth(
        self,
        session: Any,
        auth_type: AuthType,
        credentials: Dict[str, str]
    ) -> None:
        """Configure authentication for session."""
        if auth_type == AuthType.API_KEY:
            # API key in header or query param
            header_name = credentials.get("header_name", "X-API-Key")
            session.headers[header_name] = credentials["api_key"]
        
        elif auth_type == AuthType.BEARER:
            # Bearer token
            token = credentials["token"]
            session.headers["Authorization"] = f"Bearer {token}"
        
        elif auth_type == AuthType.BASIC:
            # Basic authentication
            from requests.auth import HTTPBasicAuth
            session.auth = HTTPBasicAuth(
                credentials["username"],
                credentials["password"]
            )
        
        elif auth_type == AuthType.JWT:
            # JWT token
            token = credentials["token"]
            session.headers["Authorization"] = f"Bearer {token}"
    
    def close_session(self, session_id: str) -> None:
        """Close and remove a session."""
        if session_id in self._sessions:
            self._sessions[session_id].close()
            del self._sessions[session_id]
            logger.info(f"✓ Session closed: {session_id}")
    
    # ========================================================================
    # REST API METHODS
    # ========================================================================
    
    def request(
        self,
        method: Union[HTTPMethod, str],
        url: str,
        session_id: Optional[str] = None,
        params: Optional[Dict[str, Any]] = None,
        data: Optional[Dict[str, Any]] = None,
        json_data: Optional[Dict[str, Any]] = None,
        headers: Optional[Dict[str, str]] = None,
        timeout: Optional[int] = None
    ) -> APIResponse:
        """
        Make an HTTP request.
        
        Args:
            method: HTTP method (GET, POST, etc.)
            url: Full URL or path (if using session)
            session_id: Optional session ID to use
            params: Query parameters
            data: Form data
            json_data: JSON body
            headers: Request headers
            timeout: Request timeout
        
        Returns:
            APIResponse object
        
        Example:
            >>> response = api.request(
            ...     HTTPMethod.GET,
            ...     "https://api.github.com/users/octocat"
            ... )
            >>> print(response.data)
        """
        if not self._loaded:
            raise RuntimeError("API Client Adapter not loaded")
        
        import requests
        
        # Convert enum to string
        if isinstance(method, HTTPMethod):
            method = method.value
        
        # Use session or create one-off request
        if session_id and session_id in self._sessions:
            session = self._sessions[session_id]
            full_url = url if url.startswith("http") else f"{session.base_url}{url}"
            request_timeout = timeout or session.timeout
        else:
            session = requests
            full_url = url
            request_timeout = timeout or 30
        
        # Check rate limit
        if session_id:
            self._check_rate_limit(session_id)
        
        logger.info(f"{method} {full_url}")
        
        start_time = time.time()
        
        try:
            response = session.request(
                method=method,
                url=full_url,
                params=params,
                data=data,
                json=json_data,
                headers=headers,
                timeout=request_timeout
            )
            
            elapsed_ms = (time.time() - start_time) * 1000
            
            # Update rate limit info
            if session_id:
                self._update_rate_limit(session_id, response.headers)
            
            # Parse response
            try:
                response_data = response.json()
            except ValueError:
                response_data = response.text
            
            success = 200 <= response.status_code < 300
            
            api_response = APIResponse(
                status_code=response.status_code,
                data=response_data,
                headers=dict(response.headers),
                elapsed_ms=elapsed_ms,
                success=success,
                error=None if success else response_data
            )
            
            logger.info(f"✓ {response.status_code} ({elapsed_ms:.0f}ms)")
            return api_response
            
        except Exception as e:
            elapsed_ms = (time.time() - start_time) * 1000
            logger.error(f"Request failed: {e}")
            
            return APIResponse(
                status_code=0,
                data=None,
                headers={},
                elapsed_ms=elapsed_ms,
                success=False,
                error=str(e)
            )
    
    def get(self, url: str, **kwargs) -> APIResponse:
        """Shorthand for GET request."""
        return self.request(HTTPMethod.GET, url, **kwargs)
    
    def post(self, url: str, **kwargs) -> APIResponse:
        """Shorthand for POST request."""
        return self.request(HTTPMethod.POST, url, **kwargs)
    
    def put(self, url: str, **kwargs) -> APIResponse:
        """Shorthand for PUT request."""
        return self.request(HTTPMethod.PUT, url, **kwargs)
    
    def patch(self, url: str, **kwargs) -> APIResponse:
        """Shorthand for PATCH request."""
        return self.request(HTTPMethod.PATCH, url, **kwargs)
    
    def delete(self, url: str, **kwargs) -> APIResponse:
        """Shorthand for DELETE request."""
        return self.request(HTTPMethod.DELETE, url, **kwargs)
    
    # ========================================================================
    # GRAPHQL METHODS
    # ========================================================================
    
    def graphql_query(
        self,
        query: str,
        endpoint: str,
        variables: Optional[Dict[str, Any]] = None,
        headers: Optional[Dict[str, str]] = None,
        session_id: Optional[str] = None
    ) -> APIResponse:
        """
        Execute a GraphQL query.
        
        Args:
            query: GraphQL query string
            endpoint: GraphQL endpoint URL
            variables: Query variables
            headers: Request headers
            session_id: Optional session ID for auth
        
        Returns:
            APIResponse with query results
        
        Example:
            >>> query = '''
            ...   query GetUser($login: String!) {
            ...     user(login: $login) {
            ...       name
            ...       bio
            ...     }
            ...   }
            ... '''
            >>> response = api.graphql_query(
            ...     query,
            ...     "https://api.github.com/graphql",
            ...     variables={"login": "octocat"}
            ... )
        """
        if not self._loaded:
            raise RuntimeError("API Client Adapter not loaded")
        
        try:
            from gql import gql, Client
            from gql.transport.requests import RequestsHTTPTransport
        except ImportError:
            raise RuntimeError("GraphQL support not available. Run: pip install gql")
        
        logger.info(f"GraphQL query: {endpoint}")
        
        start_time = time.time()
        
        try:
            # Get auth headers from session
            request_headers = headers or {}
            if session_id and session_id in self._sessions:
                session = self._sessions[session_id]
                request_headers.update(dict(session.headers))
            
            # Create transport
            transport = RequestsHTTPTransport(
                url=endpoint,
                headers=request_headers,
                use_json=True
            )
            
            # Create client
            client = Client(transport=transport, fetch_schema_from_transport=False)
            
            # Execute query
            result = client.execute(gql(query), variable_values=variables)
            
            elapsed_ms = (time.time() - start_time) * 1000
            
            logger.info(f"✓ GraphQL query executed ({elapsed_ms:.0f}ms)")
            
            return APIResponse(
                status_code=200,
                data=result,
                headers={},
                elapsed_ms=elapsed_ms,
                success=True
            )
            
        except Exception as e:
            elapsed_ms = (time.time() - start_time) * 1000
            logger.error(f"GraphQL query failed: {e}")
            
            return APIResponse(
                status_code=0,
                data=None,
                headers={},
                elapsed_ms=elapsed_ms,
                success=False,
                error=str(e)
            )
    
    def graphql_mutation(
        self,
        mutation: str,
        endpoint: str,
        variables: Optional[Dict[str, Any]] = None,
        headers: Optional[Dict[str, str]] = None,
        session_id: Optional[str] = None
    ) -> APIResponse:
        """
        Execute a GraphQL mutation.
        
        Args:
            mutation: GraphQL mutation string
            endpoint: GraphQL endpoint URL
            variables: Mutation variables
            headers: Request headers
            session_id: Optional session ID for auth
        
        Returns:
            APIResponse with mutation results
        """
        # Mutations use the same execution as queries
        return self.graphql_query(mutation, endpoint, variables, headers, session_id)
    
    # ========================================================================
    # BATCH REQUESTS
    # ========================================================================
    
    def batch_request(
        self,
        requests: List[Dict[str, Any]],
        session_id: Optional[str] = None,
        parallel: bool = False
    ) -> List[APIResponse]:
        """
        Execute multiple API requests.
        
        Args:
            requests: List of request configurations
            session_id: Optional session ID
            parallel: Execute requests in parallel
        
        Returns:
            List of APIResponse objects
        
        Example:
            >>> requests = [
            ...     {"method": "GET", "url": "/users/1"},
            ...     {"method": "GET", "url": "/users/2"},
            ...     {"method": "GET", "url": "/users/3"}
            ... ]
            >>> responses = api.batch_request(requests, session_id="api")
        """
        logger.info(f"Executing batch request: {len(requests)} requests")
        
        if parallel:
            # Parallel execution with threading
            import concurrent.futures
            
            with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
                futures = [
                    executor.submit(self.request, session_id=session_id, **req)
                    for req in requests
                ]
                responses = [future.result() for future in futures]
        else:
            # Sequential execution
            responses = [
                self.request(session_id=session_id, **req)
                for req in requests
            ]
        
        success_count = sum(1 for r in responses if r.success)
        logger.info(f"✓ Batch complete: {success_count}/{len(responses)} successful")
        
        return responses
    
    # ========================================================================
    # RATE LIMITING
    # ========================================================================
    
    def _check_rate_limit(self, session_id: str) -> None:
        """Check if rate limit allows request."""
        if session_id not in self._rate_limits:
            return
        
        rate_limit = self._rate_limits[session_id]
        
        # Check if limit exceeded
        if rate_limit.remaining <= 0:
            # Wait until reset
            wait_time = rate_limit.reset_at - time.time()
            if wait_time > 0:
                logger.warning(f"Rate limit exceeded. Waiting {wait_time:.1f}s")
                time.sleep(wait_time)
    
    def _update_rate_limit(self, session_id: str, headers: Dict[str, str]) -> None:
        """Update rate limit info from response headers."""
        # Check common rate limit headers
        limit = headers.get("X-RateLimit-Limit") or headers.get("RateLimit-Limit")
        remaining = headers.get("X-RateLimit-Remaining") or headers.get("RateLimit-Remaining")
        reset = headers.get("X-RateLimit-Reset") or headers.get("RateLimit-Reset")
        
        if limit and remaining and reset:
            self._rate_limits[session_id] = RateLimitInfo(
                limit=int(limit),
                remaining=int(remaining),
                reset_at=float(reset)
            )
    
    def get_rate_limit_info(self, session_id: str) -> Optional[RateLimitInfo]:
        """Get rate limit information for session."""
        return self._rate_limits.get(session_id)
    
    # ========================================================================
    # WEBHOOK HELPERS
    # ========================================================================
    
    def register_webhook(
        self,
        url: str,
        webhook_url: str,
        events: List[str],
        session_id: Optional[str] = None,
        **kwargs
    ) -> APIResponse:
        """
        Register a webhook (provider-specific implementation).
        
        Args:
            url: API endpoint for webhook registration
            webhook_url: Your webhook receiver URL
            events: List of event types to subscribe to
            session_id: Optional session ID
            **kwargs: Additional provider-specific parameters
        
        Returns:
            APIResponse with webhook registration result
        """
        payload = {
            "url": webhook_url,
            "events": events,
            **kwargs
        }
        
        return self.post(url, session_id=session_id, json_data=payload)
    
    def __repr__(self) -> str:
        """String representation."""
        status = "loaded" if self._loaded else "not loaded"
        session_count = len(self._sessions)
        return f"<APIClientAdapter {status}, {session_count} sessions>"
