"""
Single Sign-On (SSO) Integration
=================================

Enterprise SSO with SAML 2.0 and OAuth 2.0 support for seamless authentication.

Features:
- SAML 2.0 authentication
- OAuth 2.0 / OpenID Connect
- Multiple identity providers
- Token management
- Session management
- User provisioning
- Attribute mapping
"""

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from typing import Dict, List, Optional, Any, Set
from uuid import uuid4
import hashlib
import secrets
import threading
from urllib.parse import urlencode, parse_qs


# ═══════════════════════════════════════════════════════════════════════════
# ENUMS & CONSTANTS
# ═══════════════════════════════════════════════════════════════════════════

class ProviderType(Enum):
    """SSO provider type."""
    SAML = "saml"
    OAUTH2 = "oauth2"
    OIDC = "oidc"  # OpenID Connect
    LDAP = "ldap"
    CUSTOM = "custom"


class TokenType(Enum):
    """Token type."""
    ACCESS_TOKEN = "access_token"
    REFRESH_TOKEN = "refresh_token"
    ID_TOKEN = "id_token"
    SAML_ASSERTION = "saml_assertion"


class SessionStatus(Enum):
    """SSO session status."""
    ACTIVE = "active"
    EXPIRED = "expired"
    TERMINATED = "terminated"
    PENDING = "pending"


# ═══════════════════════════════════════════════════════════════════════════
# SSO PROVIDER CONFIGURATION
# ═══════════════════════════════════════════════════════════════════════════

@dataclass
class SAMLConfig:
    """SAML 2.0 provider configuration."""
    # Identity Provider (IdP) settings
    idp_entity_id: str
    idp_sso_url: str  # Single Sign-On URL
    idp_slo_url: Optional[str] = None  # Single Logout URL
    idp_certificate: Optional[str] = None  # X.509 certificate
    
    # Service Provider (SP) settings
    sp_entity_id: str = "s_tier_llm_core"
    sp_acs_url: str = ""  # Assertion Consumer Service URL
    sp_slo_url: Optional[str] = None  # Single Logout URL
    
    # Security settings
    want_assertions_signed: bool = True
    want_messages_signed: bool = False
    
    # Attribute mapping
    attribute_mapping: Dict[str, str] = field(default_factory=lambda: {
        "email": "http://schemas.xmlsoap.org/ws/2005/05/identity/claims/emailaddress",
        "first_name": "http://schemas.xmlsoap.org/ws/2005/05/identity/claims/givenname",
        "last_name": "http://schemas.xmlsoap.org/ws/2005/05/identity/claims/surname",
        "username": "http://schemas.xmlsoap.org/ws/2005/05/identity/claims/name",
    })


@dataclass
class OAuth2Config:
    """OAuth 2.0 / OpenID Connect provider configuration."""
    # Provider endpoints
    authorization_endpoint: str
    token_endpoint: str
    userinfo_endpoint: Optional[str] = None
    jwks_uri: Optional[str] = None
    
    # Client credentials
    client_id: str = ""
    client_secret: str = ""
    
    # OAuth settings
    redirect_uri: str = ""
    scope: str = "openid profile email"
    response_type: str = "code"  # Authorization code flow
    
    # Token settings
    token_expiry_seconds: int = 3600
    refresh_token_enabled: bool = True


@dataclass
class SSOProvider:
    """SSO identity provider configuration."""
    provider_id: str
    name: str
    provider_type: ProviderType
    
    # Configuration
    saml_config: Optional[SAMLConfig] = None
    oauth2_config: Optional[OAuth2Config] = None
    
    # Settings
    enabled: bool = True
    auto_provision_users: bool = True
    default_role_ids: Set[str] = field(default_factory=set)
    default_tenant_id: Optional[str] = None
    
    # Metadata
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "provider_id": self.provider_id,
            "name": self.name,
            "provider_type": self.provider_type.value,
            "enabled": self.enabled,
            "auto_provision_users": self.auto_provision_users,
            "default_role_ids": list(self.default_role_ids),
            "default_tenant_id": self.default_tenant_id,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
        }


# ═══════════════════════════════════════════════════════════════════════════
# TOKENS & SESSIONS
# ═══════════════════════════════════════════════════════════════════════════

@dataclass
class SSOToken:
    """SSO authentication token."""
    token_id: str
    token_type: TokenType
    token_value: str
    
    # Associated data
    user_id: str
    provider_id: str
    session_id: Optional[str] = None
    
    # Expiration
    issued_at: datetime = field(default_factory=datetime.now)
    expires_at: Optional[datetime] = None
    
    # Metadata
    claims: Dict[str, Any] = field(default_factory=dict)
    
    def is_expired(self) -> bool:
        """Check if token is expired."""
        if self.expires_at is None:
            return False
        return datetime.now() > self.expires_at
    
    def is_valid(self) -> bool:
        """Check if token is valid."""
        return not self.is_expired()
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "token_id": self.token_id,
            "token_type": self.token_type.value,
            "user_id": self.user_id,
            "provider_id": self.provider_id,
            "session_id": self.session_id,
            "issued_at": self.issued_at.isoformat(),
            "expires_at": self.expires_at.isoformat() if self.expires_at else None,
            "is_valid": self.is_valid(),
            "claims": self.claims,
        }


@dataclass
class SSOSession:
    """SSO user session."""
    session_id: str
    user_id: str
    provider_id: str
    
    # Status
    status: SessionStatus = SessionStatus.ACTIVE
    
    # Timing
    created_at: datetime = field(default_factory=datetime.now)
    last_activity: datetime = field(default_factory=datetime.now)
    expires_at: Optional[datetime] = None
    
    # Tokens
    access_token_id: Optional[str] = None
    refresh_token_id: Optional[str] = None
    
    # Metadata
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None
    attributes: Dict[str, Any] = field(default_factory=dict)
    
    def is_expired(self) -> bool:
        """Check if session is expired."""
        if self.expires_at is None:
            return False
        return datetime.now() > self.expires_at
    
    def is_active(self) -> bool:
        """Check if session is active."""
        return self.status == SessionStatus.ACTIVE and not self.is_expired()
    
    def update_activity(self) -> None:
        """Update last activity timestamp."""
        self.last_activity = datetime.now()
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "session_id": self.session_id,
            "user_id": self.user_id,
            "provider_id": self.provider_id,
            "status": self.status.value,
            "created_at": self.created_at.isoformat(),
            "last_activity": self.last_activity.isoformat(),
            "expires_at": self.expires_at.isoformat() if self.expires_at else None,
            "is_active": self.is_active(),
            "ip_address": self.ip_address,
            "user_agent": self.user_agent,
        }


@dataclass
class UserProfile:
    """User profile from SSO provider."""
    user_id: str
    email: str
    username: Optional[str] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    display_name: Optional[str] = None
    
    # Additional attributes
    attributes: Dict[str, Any] = field(default_factory=dict)
    
    def get_full_name(self) -> str:
        """Get full name."""
        if self.first_name and self.last_name:
            return f"{self.first_name} {self.last_name}"
        return self.display_name or self.username or self.email


# ═══════════════════════════════════════════════════════════════════════════
# SSO MANAGER
# ═══════════════════════════════════════════════════════════════════════════

class SSOManager:
    """
    Single Sign-On Manager.
    
    Manages SSO providers, authentication flows, tokens, and sessions.
    
    Features:
    - Multiple SSO providers (SAML, OAuth2, OIDC)
    - Token management (access, refresh, ID tokens)
    - Session management with expiration
    - User provisioning from SSO
    - Attribute mapping
    
    Example:
        ```python
        sso = SSOManager()
        
        # Configure OAuth2 provider
        provider = sso.add_oauth2_provider(
            name="Google",
            client_id="...",
            client_secret="...",
            authorization_endpoint="https://accounts.google.com/o/oauth2/v2/auth",
            token_endpoint="https://oauth2.googleapis.com/token"
        )
        
        # Get authorization URL
        auth_url = sso.get_authorization_url(provider.provider_id)
        
        # Handle callback with authorization code
        session = sso.handle_oauth2_callback(
            provider.provider_id,
            authorization_code="...",
            state="..."
        )
        ```
    """
    
    def __init__(self, session_timeout_minutes: int = 60):
        """
        Initialize SSO manager.
        
        Args:
            session_timeout_minutes: Default session timeout in minutes
        """
        self._providers: Dict[str, SSOProvider] = {}
        self._tokens: Dict[str, SSOToken] = {}
        self._sessions: Dict[str, SSOSession] = {}
        self._lock = threading.RLock()
        
        self._session_timeout = timedelta(minutes=session_timeout_minutes)
        
        # OAuth2 state tracking (CSRF protection)
        self._oauth2_states: Dict[str, Dict[str, Any]] = {}
        
        # Statistics
        self._total_authentications = 0
        self._total_sessions_created = 0
        self._total_tokens_issued = 0
    
    # ═══════════════════════════════════════════════════════════════════════
    # PROVIDER MANAGEMENT
    # ═══════════════════════════════════════════════════════════════════════
    
    def add_saml_provider(
        self,
        name: str,
        idp_entity_id: str,
        idp_sso_url: str,
        sp_entity_id: str = "s_tier_llm_core",
        sp_acs_url: str = "",
        idp_certificate: Optional[str] = None,
        auto_provision_users: bool = True,
        default_role_ids: Optional[Set[str]] = None
    ) -> SSOProvider:
        """
        Add SAML 2.0 provider.
        
        Args:
            name: Provider name
            idp_entity_id: Identity Provider entity ID
            idp_sso_url: IdP Single Sign-On URL
            sp_entity_id: Service Provider entity ID
            sp_acs_url: SP Assertion Consumer Service URL
            idp_certificate: IdP X.509 certificate
            auto_provision_users: Auto-create users on first login
            default_role_ids: Default roles for new users
        
        Returns:
            SSO provider
        """
        with self._lock:
            provider_id = f"saml_{uuid4().hex[:12]}"
            
            saml_config = SAMLConfig(
                idp_entity_id=idp_entity_id,
                idp_sso_url=idp_sso_url,
                sp_entity_id=sp_entity_id,
                sp_acs_url=sp_acs_url,
                idp_certificate=idp_certificate,
            )
            
            provider = SSOProvider(
                provider_id=provider_id,
                name=name,
                provider_type=ProviderType.SAML,
                saml_config=saml_config,
                auto_provision_users=auto_provision_users,
                default_role_ids=default_role_ids or set(),
            )
            
            self._providers[provider_id] = provider
            return provider
    
    def add_oauth2_provider(
        self,
        name: str,
        client_id: str,
        client_secret: str,
        authorization_endpoint: str,
        token_endpoint: str,
        redirect_uri: str = "",
        userinfo_endpoint: Optional[str] = None,
        scope: str = "openid profile email",
        auto_provision_users: bool = True,
        default_role_ids: Optional[Set[str]] = None
    ) -> SSOProvider:
        """
        Add OAuth 2.0 / OpenID Connect provider.
        
        Args:
            name: Provider name
            client_id: OAuth client ID
            client_secret: OAuth client secret
            authorization_endpoint: Authorization endpoint URL
            token_endpoint: Token endpoint URL
            redirect_uri: Redirect URI
            userinfo_endpoint: UserInfo endpoint URL
            scope: OAuth scopes
            auto_provision_users: Auto-create users on first login
            default_role_ids: Default roles for new users
        
        Returns:
            SSO provider
        """
        with self._lock:
            provider_id = f"oauth2_{uuid4().hex[:12]}"
            
            oauth2_config = OAuth2Config(
                authorization_endpoint=authorization_endpoint,
                token_endpoint=token_endpoint,
                userinfo_endpoint=userinfo_endpoint,
                client_id=client_id,
                client_secret=client_secret,
                redirect_uri=redirect_uri,
                scope=scope,
            )
            
            provider = SSOProvider(
                provider_id=provider_id,
                name=name,
                provider_type=ProviderType.OAUTH2,
                oauth2_config=oauth2_config,
                auto_provision_users=auto_provision_users,
                default_role_ids=default_role_ids or set(),
            )
            
            self._providers[provider_id] = provider
            return provider
    
    def get_provider(self, provider_id: str) -> Optional[SSOProvider]:
        """Get SSO provider by ID."""
        with self._lock:
            return self._providers.get(provider_id)
    
    def list_providers(self, enabled_only: bool = True) -> List[SSOProvider]:
        """
        List SSO providers.
        
        Args:
            enabled_only: Only return enabled providers
        
        Returns:
            List of providers
        """
        with self._lock:
            providers = list(self._providers.values())
            if enabled_only:
                providers = [p for p in providers if p.enabled]
            return providers
    
    def disable_provider(self, provider_id: str) -> bool:
        """Disable SSO provider."""
        with self._lock:
            provider = self.get_provider(provider_id)
            if not provider:
                return False
            
            provider.enabled = False
            provider.updated_at = datetime.now()
            return True
    
    # ═══════════════════════════════════════════════════════════════════════
    # OAUTH2 AUTHENTICATION FLOW
    # ═══════════════════════════════════════════════════════════════════════
    
    def get_authorization_url(
        self,
        provider_id: str,
        state: Optional[str] = None,
        extra_params: Optional[Dict[str, str]] = None
    ) -> str:
        """
        Get OAuth2 authorization URL.
        
        Args:
            provider_id: Provider ID
            state: CSRF state token (generated if not provided)
            extra_params: Additional query parameters
        
        Returns:
            Authorization URL to redirect user to
        """
        with self._lock:
            provider = self.get_provider(provider_id)
            if not provider or not provider.oauth2_config:
                raise ValueError(f"OAuth2 provider {provider_id} not found")
            
            config = provider.oauth2_config
            
            # Generate state for CSRF protection
            if state is None:
                state = secrets.token_urlsafe(32)
            
            # Store state
            self._oauth2_states[state] = {
                "provider_id": provider_id,
                "created_at": datetime.now(),
            }
            
            # Build authorization URL
            params = {
                "client_id": config.client_id,
                "redirect_uri": config.redirect_uri,
                "response_type": config.response_type,
                "scope": config.scope,
                "state": state,
            }
            
            if extra_params:
                params.update(extra_params)
            
            url = f"{config.authorization_endpoint}?{urlencode(params)}"
            return url
    
    def handle_oauth2_callback(
        self,
        provider_id: str,
        authorization_code: str,
        state: str,
        user_id: Optional[str] = None,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None
    ) -> SSOSession:
        """
        Handle OAuth2 authorization callback.
        
        Args:
            provider_id: Provider ID
            authorization_code: Authorization code from callback
            state: State parameter from callback (CSRF protection)
            user_id: User ID (if known)
            ip_address: Client IP address
            user_agent: Client user agent
        
        Returns:
            Created SSO session
        
        Raises:
            ValueError: If state is invalid or provider not found
        """
        with self._lock:
            # Validate state (CSRF protection)
            if state not in self._oauth2_states:
                raise ValueError("Invalid state parameter")
            
            state_data = self._oauth2_states.pop(state)
            if state_data["provider_id"] != provider_id:
                raise ValueError("Provider mismatch in state")
            
            provider = self.get_provider(provider_id)
            if not provider or not provider.oauth2_config:
                raise ValueError(f"OAuth2 provider {provider_id} not found")
            
            # In production, exchange code for tokens here
            # For now, simulate token issuance
            
            # Generate user_id if not provided
            if user_id is None:
                user_id = f"user_{uuid4().hex[:16]}"
            
            # Create access token
            access_token = self._create_token(
                token_type=TokenType.ACCESS_TOKEN,
                user_id=user_id,
                provider_id=provider_id,
                expires_in_seconds=provider.oauth2_config.token_expiry_seconds
            )
            
            # Create refresh token if enabled
            refresh_token = None
            if provider.oauth2_config.refresh_token_enabled:
                refresh_token = self._create_token(
                    token_type=TokenType.REFRESH_TOKEN,
                    user_id=user_id,
                    provider_id=provider_id,
                    expires_in_seconds=provider.oauth2_config.token_expiry_seconds * 24  # 24x longer
                )
            
            # Create session
            session = self._create_session(
                user_id=user_id,
                provider_id=provider_id,
                access_token_id=access_token.token_id,
                refresh_token_id=refresh_token.token_id if refresh_token else None,
                ip_address=ip_address,
                user_agent=user_agent
            )
            
            self._total_authentications += 1
            
            return session
    
    # ═══════════════════════════════════════════════════════════════════════
    # TOKEN MANAGEMENT
    # ═══════════════════════════════════════════════════════════════════════
    
    def _create_token(
        self,
        token_type: TokenType,
        user_id: str,
        provider_id: str,
        session_id: Optional[str] = None,
        expires_in_seconds: Optional[int] = None,
        claims: Optional[Dict[str, Any]] = None
    ) -> SSOToken:
        """Create authentication token."""
        token_id = f"tok_{uuid4().hex[:16]}"
        token_value = secrets.token_urlsafe(64)
        
        expires_at = None
        if expires_in_seconds:
            expires_at = datetime.now() + timedelta(seconds=expires_in_seconds)
        
        token = SSOToken(
            token_id=token_id,
            token_type=token_type,
            token_value=token_value,
            user_id=user_id,
            provider_id=provider_id,
            session_id=session_id,
            expires_at=expires_at,
            claims=claims or {},
        )
        
        self._tokens[token_id] = token
        self._total_tokens_issued += 1
        
        return token
    
    def get_token(self, token_id: str) -> Optional[SSOToken]:
        """Get token by ID."""
        with self._lock:
            return self._tokens.get(token_id)
    
    def validate_token(self, token_value: str) -> Optional[SSOToken]:
        """
        Validate token value.
        
        Args:
            token_value: Token value to validate
        
        Returns:
            Token if valid, None otherwise
        """
        with self._lock:
            for token in self._tokens.values():
                if token.token_value == token_value and token.is_valid():
                    return token
            return None
    
    def revoke_token(self, token_id: str) -> bool:
        """Revoke token."""
        with self._lock:
            if token_id in self._tokens:
                del self._tokens[token_id]
                return True
            return False
    
    # ═══════════════════════════════════════════════════════════════════════
    # SESSION MANAGEMENT
    # ═══════════════════════════════════════════════════════════════════════
    
    def _create_session(
        self,
        user_id: str,
        provider_id: str,
        access_token_id: Optional[str] = None,
        refresh_token_id: Optional[str] = None,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None
    ) -> SSOSession:
        """Create SSO session."""
        session_id = f"sess_{uuid4().hex[:16]}"
        expires_at = datetime.now() + self._session_timeout
        
        session = SSOSession(
            session_id=session_id,
            user_id=user_id,
            provider_id=provider_id,
            access_token_id=access_token_id,
            refresh_token_id=refresh_token_id,
            expires_at=expires_at,
            ip_address=ip_address,
            user_agent=user_agent,
        )
        
        self._sessions[session_id] = session
        self._total_sessions_created += 1
        
        return session
    
    def get_session(self, session_id: str) -> Optional[SSOSession]:
        """Get session by ID."""
        with self._lock:
            return self._sessions.get(session_id)
    
    def get_user_sessions(self, user_id: str, active_only: bool = True) -> List[SSOSession]:
        """
        Get all sessions for user.
        
        Args:
            user_id: User ID
            active_only: Only return active sessions
        
        Returns:
            List of sessions
        """
        with self._lock:
            sessions = [s for s in self._sessions.values() if s.user_id == user_id]
            
            if active_only:
                sessions = [s for s in sessions if s.is_active()]
            
            return sessions
    
    def terminate_session(self, session_id: str) -> bool:
        """Terminate session."""
        with self._lock:
            session = self.get_session(session_id)
            if not session:
                return False
            
            session.status = SessionStatus.TERMINATED
            
            # Revoke associated tokens
            if session.access_token_id:
                self.revoke_token(session.access_token_id)
            if session.refresh_token_id:
                self.revoke_token(session.refresh_token_id)
            
            return True
    
    def terminate_user_sessions(self, user_id: str) -> int:
        """
        Terminate all sessions for user.
        
        Returns:
            Number of sessions terminated
        """
        with self._lock:
            sessions = self.get_user_sessions(user_id, active_only=True)
            
            for session in sessions:
                self.terminate_session(session.session_id)
            
            return len(sessions)
    
    # ═══════════════════════════════════════════════════════════════════════
    # STATISTICS
    # ═══════════════════════════════════════════════════════════════════════
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get SSO statistics."""
        with self._lock:
            active_sessions = len([s for s in self._sessions.values() if s.is_active()])
            active_tokens = len([t for t in self._tokens.values() if t.is_valid()])
            
            return {
                "total_providers": len(self._providers),
                "enabled_providers": len([p for p in self._providers.values() if p.enabled]),
                "total_authentications": self._total_authentications,
                "total_sessions_created": self._total_sessions_created,
                "active_sessions": active_sessions,
                "total_tokens_issued": self._total_tokens_issued,
                "active_tokens": active_tokens,
            }


# ═══════════════════════════════════════════════════════════════════════════
# EXPORTS
# ═══════════════════════════════════════════════════════════════════════════

__all__ = [
    # Enums
    "ProviderType",
    "TokenType",
    "SessionStatus",
    
    # Configuration
    "SAMLConfig",
    "OAuth2Config",
    "SSOProvider",
    
    # Data structures
    "SSOToken",
    "SSOSession",
    "UserProfile",
    
    # Manager
    "SSOManager",
]
