"""
Identity Binding System

User identity binding, agent identity, session tracking, and principal management
for secure AI operations with complete identity provenance.
"""

import hashlib
import secrets
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Set
from enum import Enum
from dataclasses import dataclass, field
import logging


class IdentityType(str, Enum):
    """Types of identities."""
    USER = "user"  # Human user
    AGENT = "agent"  # AI agent
    SYSTEM = "system"  # System/service
    API = "api"  # API client
    ANONYMOUS = "anonymous"  # Anonymous identity


class AuthenticationMethod(str, Enum):
    """Authentication methods."""
    PASSWORD = "password"  # Password authentication
    TOKEN = "token"  # API token
    OAUTH = "oauth"  # OAuth/OIDC
    CERTIFICATE = "certificate"  # Certificate-based
    BIOMETRIC = "biometric"  # Biometric
    MFA = "mfa"  # Multi-factor
    ANONYMOUS = "anonymous"  # No authentication


class SessionState(str, Enum):
    """Session states."""
    ACTIVE = "active"  # Currently active
    IDLE = "idle"  # Idle but valid
    EXPIRED = "expired"  # Expired
    TERMINATED = "terminated"  # Explicitly terminated
    REVOKED = "revoked"  # Revoked/invalidated


@dataclass
class Identity:
    """Complete identity information."""
    identity_id: str
    identity_type: IdentityType
    principal: str  # email, username, agent_name, etc.
    display_name: str
    authentication_method: AuthenticationMethod
    created_at: datetime
    verified: bool = False
    attributes: Dict[str, Any] = field(default_factory=dict)
    roles: Set[str] = field(default_factory=set)
    permissions: Set[str] = field(default_factory=set)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class Session:
    """Session information."""
    session_id: str
    identity_id: str
    created_at: datetime
    last_activity: datetime
    expires_at: datetime
    state: SessionState
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None
    context: Dict[str, Any] = field(default_factory=dict)
    activity_log: List[Dict[str, Any]] = field(default_factory=list)


@dataclass
class RequestContext:
    """Request identity context."""
    request_id: str
    session_id: str
    identity_id: str
    timestamp: datetime
    operation: str
    granted_permissions: Set[str] = field(default_factory=set)
    context: Dict[str, Any] = field(default_factory=dict)


class IdentityBinding:
    """
    Identity binding and principal management system.
    
    Features:
    - User identity binding
    - Agent identity management
    - Session tracking and lifecycle
    - Request context binding
    - Multi-factor authentication support
    - Role-based identity
    - Identity verification
    - Session security (timeout, revocation)
    - Activity tracking
    - Anonymous session support
    
    Identity Types:
    - USER: Human users (email, username)
    - AGENT: AI agents (agent_name)
    - SYSTEM: System services
    - API: API clients
    - ANONYMOUS: Anonymous sessions
    
    Integration:
    - AccessControl: RBAC permissions
    - AuditTrail: Identity logging
    - GovernanceRouter: Identity context
    - PolicyEngine: Identity-based policies
    
    Usage:
        binding = IdentityBinding()
        
        # Register user
        identity = await binding.register_identity(
            identity_type=IdentityType.USER,
            principal="john@example.com",
            display_name="John Doe",
            authentication_method=AuthenticationMethod.PASSWORD,
            roles={"user", "developer"},
        )
        
        # Create session
        session = await binding.create_session(
            identity_id=identity.identity_id,
            context={"ip_address": "192.168.1.1"},
        )
        
        # Bind request
        request_ctx = await binding.bind_request(
            session_id=session.session_id,
            operation="generate_response",
        )
    """
    
    def __init__(
        self,
        session_timeout_minutes: int = 60,
        enable_anonymous: bool = True,
        require_verification: bool = False,
    ):
        """
        Initialize identity binding system.
        
        Args:
            session_timeout_minutes: Session timeout in minutes
            enable_anonymous: Allow anonymous sessions
            require_verification: Require identity verification
        """
        self._session_timeout = timedelta(minutes=session_timeout_minutes)
        self._enable_anonymous = enable_anonymous
        self._require_verification = require_verification
        
        # Storage
        self._identities: Dict[str, Identity] = {}
        self._sessions: Dict[str, Session] = {}
        self._active_requests: Dict[str, RequestContext] = {}
        
        # Indexing
        self._by_principal: Dict[str, str] = {}  # principal -> identity_id
        self._by_session: Dict[str, str] = {}  # session_id -> identity_id
        self._by_identity: Dict[str, List[str]] = {}  # identity_id -> [session_ids]
        
        # Statistics
        self._stats = {
            "total_identities": 0,
            "total_sessions": 0,
            "active_sessions": 0,
            "total_requests": 0,
            "by_identity_type": {},
            "by_auth_method": {},
        }
        
        self._logger = logging.getLogger(__name__)
    
    async def register_identity(
        self,
        identity_type: IdentityType,
        principal: str,
        display_name: str,
        authentication_method: AuthenticationMethod,
        roles: Optional[Set[str]] = None,
        permissions: Optional[Set[str]] = None,
        attributes: Optional[Dict[str, Any]] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> Identity:
        """
        Register a new identity.
        
        Args:
            identity_type: Type of identity
            principal: Principal identifier (email, username, etc.)
            display_name: Display name
            authentication_method: Authentication method
            roles: Identity roles
            permissions: Identity permissions
            attributes: Additional attributes
            metadata: Metadata
            
        Returns:
            Identity object
        """
        # Check if principal already exists
        if principal in self._by_principal:
            existing_id = self._by_principal[principal]
            raise ValueError(f"Identity already exists: {principal} ({existing_id})")
        
        identity_id = self._generate_identity_id(principal, identity_type)
        
        identity = Identity(
            identity_id=identity_id,
            identity_type=identity_type,
            principal=principal,
            display_name=display_name,
            authentication_method=authentication_method,
            created_at=datetime.utcnow(),
            verified=not self._require_verification,
            attributes=attributes or {},
            roles=roles or set(),
            permissions=permissions or set(),
            metadata=metadata or {},
        )
        
        self._identities[identity_id] = identity
        self._by_principal[principal] = identity_id
        self._by_identity[identity_id] = []
        
        self._stats["total_identities"] += 1
        self._stats["by_identity_type"][identity_type.value] = \
            self._stats["by_identity_type"].get(identity_type.value, 0) + 1
        self._stats["by_auth_method"][authentication_method.value] = \
            self._stats["by_auth_method"].get(authentication_method.value, 0) + 1
        
        self._logger.info(
            f"Registered identity: {identity_id} ({identity_type.value}) - {principal}"
        )
        
        return identity
    
    async def create_session(
        self,
        identity_id: str,
        context: Optional[Dict[str, Any]] = None,
        custom_timeout: Optional[timedelta] = None,
    ) -> Session:
        """
        Create a new session.
        
        Args:
            identity_id: Identity ID
            context: Session context (ip_address, user_agent, etc.)
            custom_timeout: Custom timeout duration
            
        Returns:
            Session object
        """
        if identity_id not in self._identities:
            raise ValueError(f"Identity not found: {identity_id}")
        
        identity = self._identities[identity_id]
        
        # Require verification
        if self._require_verification and not identity.verified:
            raise ValueError(f"Identity not verified: {identity_id}")
        
        session_id = self._generate_session_id()
        now = datetime.utcnow()
        timeout = custom_timeout or self._session_timeout
        
        context = context or {}
        
        session = Session(
            session_id=session_id,
            identity_id=identity_id,
            created_at=now,
            last_activity=now,
            expires_at=now + timeout,
            state=SessionState.ACTIVE,
            ip_address=context.get("ip_address"),
            user_agent=context.get("user_agent"),
            context=context,
        )
        
        self._sessions[session_id] = session
        self._by_session[session_id] = identity_id
        self._by_identity[identity_id].append(session_id)
        
        self._stats["total_sessions"] += 1
        self._stats["active_sessions"] += 1
        
        self._logger.info(
            f"Created session: {session_id} for identity {identity_id} "
            f"(expires: {session.expires_at.isoformat()})"
        )
        
        return session
    
    async def create_anonymous_session(
        self,
        context: Optional[Dict[str, Any]] = None,
    ) -> Session:
        """
        Create anonymous session.
        
        Args:
            context: Session context
            
        Returns:
            Anonymous session
        """
        if not self._enable_anonymous:
            raise ValueError("Anonymous sessions not enabled")
        
        # Create or get anonymous identity
        anonymous_principal = "anonymous"
        
        if anonymous_principal not in self._by_principal:
            await self.register_identity(
                identity_type=IdentityType.ANONYMOUS,
                principal=anonymous_principal,
                display_name="Anonymous",
                authentication_method=AuthenticationMethod.ANONYMOUS,
            )
        
        identity_id = self._by_principal[anonymous_principal]
        
        return await self.create_session(identity_id, context)
    
    async def bind_request(
        self,
        session_id: str,
        operation: str,
        context: Optional[Dict[str, Any]] = None,
    ) -> RequestContext:
        """
        Bind identity to a request.
        
        Args:
            session_id: Session ID
            operation: Operation being performed
            context: Request context
            
        Returns:
            Request context with identity binding
        """
        # Validate session
        session = await self._validate_session(session_id)
        
        identity = self._identities[session.identity_id]
        
        request_id = self._generate_request_id()
        
        request_ctx = RequestContext(
            request_id=request_id,
            session_id=session_id,
            identity_id=session.identity_id,
            timestamp=datetime.utcnow(),
            operation=operation,
            granted_permissions=identity.permissions.copy(),
            context=context or {},
        )
        
        self._active_requests[request_id] = request_ctx
        
        # Keep last 10000 requests
        if len(self._active_requests) > 10000:
            oldest_keys = list(self._active_requests.keys())[:1000]
            for key in oldest_keys:
                del self._active_requests[key]
        
        # Log activity
        session.activity_log.append({
            "timestamp": request_ctx.timestamp.isoformat(),
            "request_id": request_id,
            "operation": operation,
        })
        
        # Update last activity
        session.last_activity = request_ctx.timestamp
        
        self._stats["total_requests"] += 1
        
        return request_ctx
    
    async def _validate_session(
        self,
        session_id: str,
    ) -> Session:
        """
        Validate and update session state.
        
        Args:
            session_id: Session ID
            
        Returns:
            Valid session
            
        Raises:
            ValueError: If session invalid
        """
        if session_id not in self._sessions:
            raise ValueError(f"Session not found: {session_id}")
        
        session = self._sessions[session_id]
        
        # Check state
        if session.state in [SessionState.EXPIRED, SessionState.TERMINATED, SessionState.REVOKED]:
            raise ValueError(f"Session {session.state.value}: {session_id}")
        
        # Check expiration
        now = datetime.utcnow()
        if now > session.expires_at:
            session.state = SessionState.EXPIRED
            self._stats["active_sessions"] -= 1
            raise ValueError(f"Session expired: {session_id}")
        
        # Update state
        idle_threshold = timedelta(minutes=5)
        if now - session.last_activity > idle_threshold:
            session.state = SessionState.IDLE
        else:
            session.state = SessionState.ACTIVE
        
        return session
    
    async def terminate_session(
        self,
        session_id: str,
        reason: Optional[str] = None,
    ) -> bool:
        """
        Terminate a session.
        
        Args:
            session_id: Session ID
            reason: Termination reason
            
        Returns:
            True if terminated
        """
        if session_id not in self._sessions:
            return False
        
        session = self._sessions[session_id]
        
        if session.state != SessionState.TERMINATED:
            session.state = SessionState.TERMINATED
            self._stats["active_sessions"] -= 1
        
        self._logger.info(
            f"Session terminated: {session_id} "
            f"(reason: {reason or 'user action'})"
        )
        
        return True
    
    async def revoke_identity(
        self,
        identity_id: str,
        reason: str,
    ) -> bool:
        """
        Revoke an identity and all sessions.
        
        Args:
            identity_id: Identity ID
            reason: Revocation reason
            
        Returns:
            True if revoked
        """
        if identity_id not in self._identities:
            return False
        
        # Revoke all sessions
        session_ids = self._by_identity.get(identity_id, [])
        
        for session_id in session_ids:
            if session_id in self._sessions:
                session = self._sessions[session_id]
                if session.state != SessionState.REVOKED:
                    session.state = SessionState.REVOKED
                    self._stats["active_sessions"] -= 1
        
        self._logger.warning(
            f"Identity revoked: {identity_id} ({len(session_ids)} sessions) - {reason}"
        )
        
        return True
    
    async def verify_identity(
        self,
        identity_id: str,
        verification_token: str,
    ) -> bool:
        """
        Verify an identity.
        
        Args:
            identity_id: Identity ID
            verification_token: Verification token
            
        Returns:
            True if verified
        """
        if identity_id not in self._identities:
            return False
        
        identity = self._identities[identity_id]
        
        # In production, validate verification_token
        
        identity.verified = True
        
        self._logger.info(f"Identity verified: {identity_id}")
        
        return True
    
    async def get_identity(
        self,
        identity_id: Optional[str] = None,
        principal: Optional[str] = None,
    ) -> Optional[Identity]:
        """
        Get identity by ID or principal.
        
        Args:
            identity_id: Identity ID
            principal: Principal identifier
            
        Returns:
            Identity or None
        """
        if identity_id:
            return self._identities.get(identity_id)
        
        if principal:
            identity_id = self._by_principal.get(principal)
            if identity_id:
                return self._identities[identity_id]
        
        return None
    
    async def get_session(
        self,
        session_id: str,
    ) -> Optional[Session]:
        """Get session by ID."""
        return self._sessions.get(session_id)
    
    async def get_active_sessions(
        self,
        identity_id: Optional[str] = None,
    ) -> List[Session]:
        """
        Get active sessions.
        
        Args:
            identity_id: Filter by identity
            
        Returns:
            List of active sessions
        """
        sessions = list(self._sessions.values())
        
        if identity_id:
            sessions = [s for s in sessions if s.identity_id == identity_id]
        
        # Filter active
        sessions = [s for s in sessions if s.state == SessionState.ACTIVE]
        
        return sessions
    
    async def cleanup_expired(self) -> int:
        """
        Clean up expired sessions.
        
        Returns:
            Number of sessions cleaned
        """
        now = datetime.utcnow()
        expired_count = 0
        
        for session_id, session in list(self._sessions.items()):
            if session.state == SessionState.ACTIVE and now > session.expires_at:
                session.state = SessionState.EXPIRED
                self._stats["active_sessions"] -= 1
                expired_count += 1
        
        if expired_count > 0:
            self._logger.info(f"Cleaned up {expired_count} expired sessions")
        
        return expired_count
    
    def _generate_identity_id(self, principal: str, identity_type: IdentityType) -> str:
        """Generate unique identity ID."""
        data = f"{principal}:{identity_type.value}:{datetime.utcnow().timestamp()}"
        hash_val = hashlib.sha256(data.encode()).hexdigest()[:16]
        return f"{identity_type.value}_{hash_val}"
    
    def _generate_session_id(self) -> str:
        """Generate secure session ID."""
        return f"sess_{secrets.token_urlsafe(32)}"
    
    def _generate_request_id(self) -> str:
        """Generate unique request ID."""
        return f"req_{secrets.token_urlsafe(16)}"
    
    async def get_stats(self) -> Dict[str, Any]:
        """Get identity binding statistics."""
        return {
            **self._stats,
            "identities_count": len(self._identities),
            "sessions_count": len(self._sessions),
            "requests_count": len(self._active_requests),
        }
