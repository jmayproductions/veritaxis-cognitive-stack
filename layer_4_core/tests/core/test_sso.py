"""
Tests for Single Sign-On (SSO) Integration
==========================================
"""

import pytest
from datetime import datetime, timedelta
from mayskull.core.enterprise.sso import (
    SSOManager,
    ProviderType,
    TokenType,
    SessionStatus,
    SAMLConfig,
    OAuth2Config,
    SSOProvider,
    SSOToken,
    SSOSession,
    UserProfile,
)


# ═══════════════════════════════════════════════════════════════════════════
# PROVIDER MANAGEMENT TESTS
# ═══════════════════════════════════════════════════════════════════════════

class TestProviderManagement:
    """Test SSO provider management."""
    
    def test_add_saml_provider(self):
        """Test adding SAML provider."""
        sso = SSOManager()
        
        provider = sso.add_saml_provider(
            name="Okta SAML",
            idp_entity_id="https://okta.example.com",
            idp_sso_url="https://okta.example.com/sso/saml",
            sp_acs_url="https://app.example.com/saml/acs"
        )
        
        assert provider.name == "Okta SAML"
        assert provider.provider_type == ProviderType.SAML
        assert provider.enabled is True
        assert provider.saml_config is not None
        assert provider.saml_config.idp_entity_id == "https://okta.example.com"
    
    def test_add_oauth2_provider(self):
        """Test adding OAuth2 provider."""
        sso = SSOManager()
        
        provider = sso.add_oauth2_provider(
            name="Google OAuth",
            client_id="google_client_123",
            client_secret="secret_456",
            authorization_endpoint="https://accounts.google.com/o/oauth2/v2/auth",
            token_endpoint="https://oauth2.googleapis.com/token"
        )
        
        assert provider.name == "Google OAuth"
        assert provider.provider_type == ProviderType.OAUTH2
        assert provider.enabled is True
        assert provider.oauth2_config is not None
        assert provider.oauth2_config.client_id == "google_client_123"
    
    def test_get_provider(self):
        """Test getting provider by ID."""
        sso = SSOManager()
        
        provider = sso.add_oauth2_provider(
            name="GitHub",
            client_id="github_client",
            client_secret="github_secret",
            authorization_endpoint="https://github.com/login/oauth/authorize",
            token_endpoint="https://github.com/login/oauth/access_token"
        )
        
        retrieved = sso.get_provider(provider.provider_id)
        assert retrieved is not None
        assert retrieved.provider_id == provider.provider_id
        assert retrieved.name == "GitHub"
    
    def test_list_providers(self):
        """Test listing providers."""
        sso = SSOManager()
        
        sso.add_oauth2_provider(
            name="Google",
            client_id="google_client",
            client_secret="google_secret",
            authorization_endpoint="https://accounts.google.com/o/oauth2/v2/auth",
            token_endpoint="https://oauth2.googleapis.com/token"
        )
        
        sso.add_saml_provider(
            name="Okta",
            idp_entity_id="https://okta.example.com",
            idp_sso_url="https://okta.example.com/sso/saml",
            sp_acs_url="https://app.example.com/saml/acs"
        )
        
        providers = sso.list_providers()
        assert len(providers) == 2
        assert all(p.enabled for p in providers)
    
    def test_disable_provider(self):
        """Test disabling provider."""
        sso = SSOManager()
        
        provider = sso.add_oauth2_provider(
            name="Google",
            client_id="google_client",
            client_secret="google_secret",
            authorization_endpoint="https://accounts.google.com/o/oauth2/v2/auth",
            token_endpoint="https://oauth2.googleapis.com/token"
        )
        
        success = sso.disable_provider(provider.provider_id)
        assert success is True
        
        retrieved = sso.get_provider(provider.provider_id)
        assert retrieved.enabled is False
        
        # List should not include disabled provider
        providers = sso.list_providers(enabled_only=True)
        assert len(providers) == 0
    
    def test_list_providers_include_disabled(self):
        """Test listing all providers including disabled."""
        sso = SSOManager()
        
        provider = sso.add_oauth2_provider(
            name="Google",
            client_id="google_client",
            client_secret="google_secret",
            authorization_endpoint="https://accounts.google.com/o/oauth2/v2/auth",
            token_endpoint="https://oauth2.googleapis.com/token"
        )
        
        sso.disable_provider(provider.provider_id)
        
        # With enabled_only=False, should include disabled
        providers = sso.list_providers(enabled_only=False)
        assert len(providers) == 1
        assert providers[0].enabled is False


# ═══════════════════════════════════════════════════════════════════════════
# OAUTH2 FLOW TESTS
# ═══════════════════════════════════════════════════════════════════════════

class TestOAuth2Flow:
    """Test OAuth2 authentication flow."""
    
    def test_get_authorization_url(self):
        """Test getting authorization URL."""
        sso = SSOManager()
        
        provider = sso.add_oauth2_provider(
            name="Google",
            client_id="google_client_123",
            client_secret="google_secret",
            authorization_endpoint="https://accounts.google.com/o/oauth2/v2/auth",
            token_endpoint="https://oauth2.googleapis.com/token",
            redirect_uri="https://app.example.com/callback"
        )
        
        url = sso.get_authorization_url(provider.provider_id)
        
        assert "https://accounts.google.com/o/oauth2/v2/auth?" in url
        assert "client_id=google_client_123" in url
        assert "redirect_uri=https%3A%2F%2Fapp.example.com%2Fcallback" in url
        assert "response_type=code" in url
        assert "state=" in url
    
    def test_get_authorization_url_with_state(self):
        """Test authorization URL with custom state."""
        sso = SSOManager()
        
        provider = sso.add_oauth2_provider(
            name="Google",
            client_id="google_client",
            client_secret="google_secret",
            authorization_endpoint="https://accounts.google.com/o/oauth2/v2/auth",
            token_endpoint="https://oauth2.googleapis.com/token"
        )
        
        custom_state = "my_custom_state_123"
        url = sso.get_authorization_url(provider.provider_id, state=custom_state)
        
        assert f"state={custom_state}" in url
    
    def test_get_authorization_url_with_extra_params(self):
        """Test authorization URL with extra parameters."""
        sso = SSOManager()
        
        provider = sso.add_oauth2_provider(
            name="Google",
            client_id="google_client",
            client_secret="google_secret",
            authorization_endpoint="https://accounts.google.com/o/oauth2/v2/auth",
            token_endpoint="https://oauth2.googleapis.com/token"
        )
        
        url = sso.get_authorization_url(
            provider.provider_id,
            extra_params={"prompt": "consent", "access_type": "offline"}
        )
        
        assert "prompt=consent" in url
        assert "access_type=offline" in url
    
    def test_handle_oauth2_callback(self):
        """Test handling OAuth2 callback."""
        sso = SSOManager()
        
        provider = sso.add_oauth2_provider(
            name="Google",
            client_id="google_client",
            client_secret="google_secret",
            authorization_endpoint="https://accounts.google.com/o/oauth2/v2/auth",
            token_endpoint="https://oauth2.googleapis.com/token"
        )
        
        # Get authorization URL to generate state
        url = sso.get_authorization_url(provider.provider_id)
        state = url.split("state=")[1].split("&")[0] if "state=" in url else url.split("state=")[1]
        
        # Simulate callback
        session = sso.handle_oauth2_callback(
            provider_id=provider.provider_id,
            authorization_code="auth_code_123",
            state=state,
            user_id="test_user_123"
        )
        
        assert session is not None
        assert session.user_id == "test_user_123"
        assert session.provider_id == provider.provider_id
        assert session.status == SessionStatus.ACTIVE
        assert session.access_token_id is not None
    
    def test_handle_oauth2_callback_invalid_state(self):
        """Test OAuth2 callback with invalid state."""
        sso = SSOManager()
        
        provider = sso.add_oauth2_provider(
            name="Google",
            client_id="google_client",
            client_secret="google_secret",
            authorization_endpoint="https://accounts.google.com/o/oauth2/v2/auth",
            token_endpoint="https://oauth2.googleapis.com/token"
        )
        
        # Try callback with invalid state
        with pytest.raises(ValueError, match="Invalid state parameter"):
            sso.handle_oauth2_callback(
                provider_id=provider.provider_id,
                authorization_code="auth_code_123",
                state="invalid_state_xyz"
            )
    
    def test_handle_oauth2_callback_with_refresh_token(self):
        """Test OAuth2 callback creates refresh token."""
        sso = SSOManager()
        
        provider = sso.add_oauth2_provider(
            name="Google",
            client_id="google_client",
            client_secret="google_secret",
            authorization_endpoint="https://accounts.google.com/o/oauth2/v2/auth",
            token_endpoint="https://oauth2.googleapis.com/token"
        )
        
        # Ensure refresh tokens are enabled (default)
        assert provider.oauth2_config.refresh_token_enabled is True
        
        url = sso.get_authorization_url(provider.provider_id)
        state = url.split("state=")[1].split("&")[0] if "state=" in url else url.split("state=")[1]
        
        session = sso.handle_oauth2_callback(
            provider_id=provider.provider_id,
            authorization_code="auth_code_123",
            state=state
        )
        
        assert session.refresh_token_id is not None


# ═══════════════════════════════════════════════════════════════════════════
# TOKEN MANAGEMENT TESTS
# ═══════════════════════════════════════════════════════════════════════════

class TestTokenManagement:
    """Test token management."""
    
    def test_token_creation_and_retrieval(self):
        """Test token is created and can be retrieved."""
        sso = SSOManager()
        
        provider = sso.add_oauth2_provider(
            name="Google",
            client_id="google_client",
            client_secret="google_secret",
            authorization_endpoint="https://accounts.google.com/o/oauth2/v2/auth",
            token_endpoint="https://oauth2.googleapis.com/token"
        )
        
        url = sso.get_authorization_url(provider.provider_id)
        state = url.split("state=")[1].split("&")[0] if "state=" in url else url.split("state=")[1]
        
        session = sso.handle_oauth2_callback(
            provider_id=provider.provider_id,
            authorization_code="auth_code_123",
            state=state
        )
        
        # Get access token
        token = sso.get_token(session.access_token_id)
        assert token is not None
        assert token.token_type == TokenType.ACCESS_TOKEN
        assert token.is_valid() is True
    
    def test_validate_token(self):
        """Test token validation by value."""
        sso = SSOManager()
        
        provider = sso.add_oauth2_provider(
            name="Google",
            client_id="google_client",
            client_secret="google_secret",
            authorization_endpoint="https://accounts.google.com/o/oauth2/v2/auth",
            token_endpoint="https://oauth2.googleapis.com/token"
        )
        
        url = sso.get_authorization_url(provider.provider_id)
        state = url.split("state=")[1].split("&")[0] if "state=" in url else url.split("state=")[1]
        
        session = sso.handle_oauth2_callback(
            provider_id=provider.provider_id,
            authorization_code="auth_code_123",
            state=state
        )
        
        token = sso.get_token(session.access_token_id)
        
        # Validate by token value
        validated = sso.validate_token(token.token_value)
        assert validated is not None
        assert validated.token_id == token.token_id
    
    def test_validate_token_invalid(self):
        """Test validating invalid token."""
        sso = SSOManager()
        
        validated = sso.validate_token("invalid_token_value")
        assert validated is None
    
    def test_revoke_token(self):
        """Test token revocation."""
        sso = SSOManager()
        
        provider = sso.add_oauth2_provider(
            name="Google",
            client_id="google_client",
            client_secret="google_secret",
            authorization_endpoint="https://accounts.google.com/o/oauth2/v2/auth",
            token_endpoint="https://oauth2.googleapis.com/token"
        )
        
        url = sso.get_authorization_url(provider.provider_id)
        state = url.split("state=")[1].split("&")[0] if "state=" in url else url.split("state=")[1]
        
        session = sso.handle_oauth2_callback(
            provider_id=provider.provider_id,
            authorization_code="auth_code_123",
            state=state
        )
        
        token_id = session.access_token_id
        
        # Revoke token
        success = sso.revoke_token(token_id)
        assert success is True
        
        # Token should no longer exist
        token = sso.get_token(token_id)
        assert token is None
    
    def test_token_expiration(self):
        """Test token expiration."""
        sso = SSOManager()
        
        provider = sso.add_oauth2_provider(
            name="Google",
            client_id="google_client",
            client_secret="google_secret",
            authorization_endpoint="https://accounts.google.com/o/oauth2/v2/auth",
            token_endpoint="https://oauth2.googleapis.com/token"
        )
        
        # Set short token expiry
        provider.oauth2_config.token_expiry_seconds = 1
        
        url = sso.get_authorization_url(provider.provider_id)
        state = url.split("state=")[1].split("&")[0] if "state=" in url else url.split("state=")[1]
        
        session = sso.handle_oauth2_callback(
            provider_id=provider.provider_id,
            authorization_code="auth_code_123",
            state=state
        )
        
        token = sso.get_token(session.access_token_id)
        
        # Token should be valid initially
        assert token.is_valid() is True
        
        # Manually set expiration to past
        token.expires_at = datetime.now() - timedelta(seconds=1)
        
        # Token should now be expired
        assert token.is_expired() is True
        assert token.is_valid() is False


# ═══════════════════════════════════════════════════════════════════════════
# SESSION MANAGEMENT TESTS
# ═══════════════════════════════════════════════════════════════════════════

class TestSessionManagement:
    """Test session management."""
    
    def test_session_creation(self):
        """Test session is created."""
        sso = SSOManager()
        
        provider = sso.add_oauth2_provider(
            name="Google",
            client_id="google_client",
            client_secret="google_secret",
            authorization_endpoint="https://accounts.google.com/o/oauth2/v2/auth",
            token_endpoint="https://oauth2.googleapis.com/token"
        )
        
        url = sso.get_authorization_url(provider.provider_id)
        state = url.split("state=")[1].split("&")[0] if "state=" in url else url.split("state=")[1]
        
        session = sso.handle_oauth2_callback(
            provider_id=provider.provider_id,
            authorization_code="auth_code_123",
            state=state,
            user_id="test_user"
        )
        
        assert session is not None
        assert session.user_id == "test_user"
        assert session.is_active() is True
    
    def test_get_session(self):
        """Test getting session by ID."""
        sso = SSOManager()
        
        provider = sso.add_oauth2_provider(
            name="Google",
            client_id="google_client",
            client_secret="google_secret",
            authorization_endpoint="https://accounts.google.com/o/oauth2/v2/auth",
            token_endpoint="https://oauth2.googleapis.com/token"
        )
        
        url = sso.get_authorization_url(provider.provider_id)
        state = url.split("state=")[1].split("&")[0] if "state=" in url else url.split("state=")[1]
        
        session = sso.handle_oauth2_callback(
            provider_id=provider.provider_id,
            authorization_code="auth_code_123",
            state=state
        )
        
        retrieved = sso.get_session(session.session_id)
        assert retrieved is not None
        assert retrieved.session_id == session.session_id
    
    def test_get_user_sessions(self):
        """Test getting all sessions for user."""
        sso = SSOManager()
        
        provider = sso.add_oauth2_provider(
            name="Google",
            client_id="google_client",
            client_secret="google_secret",
            authorization_endpoint="https://accounts.google.com/o/oauth2/v2/auth",
            token_endpoint="https://oauth2.googleapis.com/token"
        )
        
        user_id = "test_user_123"
        
        # Create multiple sessions for same user
        for i in range(3):
            url = sso.get_authorization_url(provider.provider_id)
            state = url.split("state=")[1].split("&")[0] if "state=" in url else url.split("state=")[1]
            
            sso.handle_oauth2_callback(
                provider_id=provider.provider_id,
                authorization_code=f"auth_code_{i}",
                state=state,
                user_id=user_id
            )
        
        sessions = sso.get_user_sessions(user_id)
        assert len(sessions) == 3
        assert all(s.user_id == user_id for s in sessions)
    
    def test_terminate_session(self):
        """Test terminating session."""
        sso = SSOManager()
        
        provider = sso.add_oauth2_provider(
            name="Google",
            client_id="google_client",
            client_secret="google_secret",
            authorization_endpoint="https://accounts.google.com/o/oauth2/v2/auth",
            token_endpoint="https://oauth2.googleapis.com/token"
        )
        
        url = sso.get_authorization_url(provider.provider_id)
        state = url.split("state=")[1].split("&")[0] if "state=" in url else url.split("state=")[1]
        
        session = sso.handle_oauth2_callback(
            provider_id=provider.provider_id,
            authorization_code="auth_code_123",
            state=state
        )
        
        # Terminate session
        success = sso.terminate_session(session.session_id)
        assert success is True
        
        # Session should be terminated
        retrieved = sso.get_session(session.session_id)
        assert retrieved.status == SessionStatus.TERMINATED
        assert retrieved.is_active() is False
    
    def test_terminate_session_revokes_tokens(self):
        """Test terminating session revokes associated tokens."""
        sso = SSOManager()
        
        provider = sso.add_oauth2_provider(
            name="Google",
            client_id="google_client",
            client_secret="google_secret",
            authorization_endpoint="https://accounts.google.com/o/oauth2/v2/auth",
            token_endpoint="https://oauth2.googleapis.com/token"
        )
        
        url = sso.get_authorization_url(provider.provider_id)
        state = url.split("state=")[1].split("&")[0] if "state=" in url else url.split("state=")[1]
        
        session = sso.handle_oauth2_callback(
            provider_id=provider.provider_id,
            authorization_code="auth_code_123",
            state=state
        )
        
        token_id = session.access_token_id
        
        # Terminate session
        sso.terminate_session(session.session_id)
        
        # Token should be revoked
        token = sso.get_token(token_id)
        assert token is None
    
    def test_terminate_user_sessions(self):
        """Test terminating all sessions for user."""
        sso = SSOManager()
        
        provider = sso.add_oauth2_provider(
            name="Google",
            client_id="google_client",
            client_secret="google_secret",
            authorization_endpoint="https://accounts.google.com/o/oauth2/v2/auth",
            token_endpoint="https://oauth2.googleapis.com/token"
        )
        
        user_id = "test_user_123"
        
        # Create multiple sessions
        for i in range(3):
            url = sso.get_authorization_url(provider.provider_id)
            state = url.split("state=")[1].split("&")[0] if "state=" in url else url.split("state=")[1]
            
            sso.handle_oauth2_callback(
                provider_id=provider.provider_id,
                authorization_code=f"auth_code_{i}",
                state=state,
                user_id=user_id
            )
        
        # Terminate all user sessions
        count = sso.terminate_user_sessions(user_id)
        assert count == 3
        
        # No active sessions should remain
        active_sessions = sso.get_user_sessions(user_id, active_only=True)
        assert len(active_sessions) == 0
    
    def test_session_expiration(self):
        """Test session expiration."""
        sso = SSOManager(session_timeout_minutes=1)
        
        provider = sso.add_oauth2_provider(
            name="Google",
            client_id="google_client",
            client_secret="google_secret",
            authorization_endpoint="https://accounts.google.com/o/oauth2/v2/auth",
            token_endpoint="https://oauth2.googleapis.com/token"
        )
        
        url = sso.get_authorization_url(provider.provider_id)
        state = url.split("state=")[1].split("&")[0] if "state=" in url else url.split("state=")[1]
        
        session = sso.handle_oauth2_callback(
            provider_id=provider.provider_id,
            authorization_code="auth_code_123",
            state=state
        )
        
        # Session should be active initially
        assert session.is_active() is True
        
        # Manually expire session
        session.expires_at = datetime.now() - timedelta(seconds=1)
        
        # Session should now be expired
        assert session.is_expired() is True
        assert session.is_active() is False


# ═══════════════════════════════════════════════════════════════════════════
# USER PROFILE TESTS
# ═══════════════════════════════════════════════════════════════════════════

class TestUserProfile:
    """Test user profile functionality."""
    
    def test_user_profile_creation(self):
        """Test creating user profile."""
        profile = UserProfile(
            user_id="user_123",
            email="user@example.com",
            username="testuser",
            first_name="Test",
            last_name="User"
        )
        
        assert profile.user_id == "user_123"
        assert profile.email == "user@example.com"
        assert profile.get_full_name() == "Test User"
    
    def test_user_profile_full_name_without_names(self):
        """Test full name fallback."""
        profile = UserProfile(
            user_id="user_123",
            email="user@example.com",
            display_name="Test User"
        )
        
        assert profile.get_full_name() == "Test User"
    
    def test_user_profile_full_name_with_username(self):
        """Test full name falls back to username."""
        profile = UserProfile(
            user_id="user_123",
            email="user@example.com",
            username="testuser"
        )
        
        assert profile.get_full_name() == "testuser"
    
    def test_user_profile_full_name_email_only(self):
        """Test full name falls back to email."""
        profile = UserProfile(
            user_id="user_123",
            email="user@example.com"
        )
        
        assert profile.get_full_name() == "user@example.com"


# ═══════════════════════════════════════════════════════════════════════════
# STATISTICS TESTS
# ═══════════════════════════════════════════════════════════════════════════

class TestStatistics:
    """Test SSO statistics."""
    
    def test_statistics(self):
        """Test SSO statistics tracking."""
        sso = SSOManager()
        
        # Add providers
        provider1 = sso.add_oauth2_provider(
            name="Google",
            client_id="google_client",
            client_secret="google_secret",
            authorization_endpoint="https://accounts.google.com/o/oauth2/v2/auth",
            token_endpoint="https://oauth2.googleapis.com/token"
        )
        
        provider2 = sso.add_saml_provider(
            name="Okta",
            idp_entity_id="https://okta.example.com",
            idp_sso_url="https://okta.example.com/sso/saml",
            sp_acs_url="https://app.example.com/saml/acs"
        )
        
        # Create sessions
        url = sso.get_authorization_url(provider1.provider_id)
        state = url.split("state=")[1].split("&")[0] if "state=" in url else url.split("state=")[1]
        
        sso.handle_oauth2_callback(
            provider_id=provider1.provider_id,
            authorization_code="auth_code_123",
            state=state
        )
        
        stats = sso.get_statistics()
        
        assert stats["total_providers"] == 2
        assert stats["enabled_providers"] == 2
        assert stats["total_authentications"] == 1
        assert stats["total_sessions_created"] == 1
        assert stats["active_sessions"] == 1
        assert stats["total_tokens_issued"] >= 2  # At least access + refresh


# ═══════════════════════════════════════════════════════════════════════════
# INTEGRATION TESTS
# ═══════════════════════════════════════════════════════════════════════════

class TestIntegrationScenarios:
    """Test complete SSO integration scenarios."""
    
    def test_complete_oauth2_flow(self):
        """Test complete OAuth2 authentication flow."""
        sso = SSOManager()
        
        # 1. Configure provider
        provider = sso.add_oauth2_provider(
            name="Google",
            client_id="google_client_123",
            client_secret="google_secret_456",
            authorization_endpoint="https://accounts.google.com/o/oauth2/v2/auth",
            token_endpoint="https://oauth2.googleapis.com/token",
            redirect_uri="https://app.example.com/callback",
            auto_provision_users=True
        )
        
        # 2. Get authorization URL
        auth_url = sso.get_authorization_url(provider.provider_id)
        assert "https://accounts.google.com" in auth_url
        
        # 3. Extract state from URL
        state = auth_url.split("state=")[1].split("&")[0] if "state=" in auth_url else auth_url.split("state=")[1]
        
        # 4. Handle callback with authorization code
        session = sso.handle_oauth2_callback(
            provider_id=provider.provider_id,
            authorization_code="auth_code_from_google",
            state=state,
            user_id="google_user_123",
            ip_address="192.168.1.1",
            user_agent="Mozilla/5.0"
        )
        
        # 5. Verify session
        assert session.is_active() is True
        assert session.user_id == "google_user_123"
        assert session.ip_address == "192.168.1.1"
        
        # 6. Verify tokens
        access_token = sso.get_token(session.access_token_id)
        assert access_token is not None
        assert access_token.is_valid() is True
        
        # 7. Validate token by value
        validated = sso.validate_token(access_token.token_value)
        assert validated is not None
        
        # 8. Get user sessions
        sessions = sso.get_user_sessions("google_user_123")
        assert len(sessions) == 1
    
    def test_multi_provider_authentication(self):
        """Test authentication with multiple providers."""
        sso = SSOManager()
        
        # Add multiple providers
        google = sso.add_oauth2_provider(
            name="Google",
            client_id="google_client",
            client_secret="google_secret",
            authorization_endpoint="https://accounts.google.com/o/oauth2/v2/auth",
            token_endpoint="https://oauth2.googleapis.com/token"
        )
        
        github = sso.add_oauth2_provider(
            name="GitHub",
            client_id="github_client",
            client_secret="github_secret",
            authorization_endpoint="https://github.com/login/oauth/authorize",
            token_endpoint="https://github.com/login/oauth/access_token"
        )
        
        # Authenticate with both providers for same user
        user_id = "multi_provider_user"
        
        # Google auth
        url1 = sso.get_authorization_url(google.provider_id)
        state1 = url1.split("state=")[1].split("&")[0] if "state=" in url1 else url1.split("state=")[1]
        session1 = sso.handle_oauth2_callback(
            provider_id=google.provider_id,
            authorization_code="google_code",
            state=state1,
            user_id=user_id
        )
        
        # GitHub auth
        url2 = sso.get_authorization_url(github.provider_id)
        state2 = url2.split("state=")[1].split("&")[0] if "state=" in url2 else url2.split("state=")[1]
        session2 = sso.handle_oauth2_callback(
            provider_id=github.provider_id,
            authorization_code="github_code",
            state=state2,
            user_id=user_id
        )
        
        # User should have 2 active sessions
        sessions = sso.get_user_sessions(user_id)
        assert len(sessions) == 2
        
        # Different providers
        providers = {s.provider_id for s in sessions}
        assert len(providers) == 2
    
    def test_session_logout_workflow(self):
        """Test complete logout workflow."""
        sso = SSOManager()
        
        provider = sso.add_oauth2_provider(
            name="Google",
            client_id="google_client",
            client_secret="google_secret",
            authorization_endpoint="https://accounts.google.com/o/oauth2/v2/auth",
            token_endpoint="https://oauth2.googleapis.com/token"
        )
        
        user_id = "logout_user"
        
        # Create multiple sessions
        session_ids = []
        for i in range(3):
            url = sso.get_authorization_url(provider.provider_id)
            state = url.split("state=")[1].split("&")[0] if "state=" in url else url.split("state=")[1]
            
            session = sso.handle_oauth2_callback(
                provider_id=provider.provider_id,
                authorization_code=f"code_{i}",
                state=state,
                user_id=user_id
            )
            session_ids.append(session.session_id)
        
        # Verify all sessions active
        active = sso.get_user_sessions(user_id, active_only=True)
        assert len(active) == 3
        
        # Logout from all sessions
        terminated = sso.terminate_user_sessions(user_id)
        assert terminated == 3
        
        # No active sessions should remain
        active = sso.get_user_sessions(user_id, active_only=True)
        assert len(active) == 0
        
        # All sessions should be terminated
        for session_id in session_ids:
            session = sso.get_session(session_id)
            assert session.status == SessionStatus.TERMINATED
