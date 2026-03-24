"""
Unity Cloud Services Module
Module #197 - Comprehensive Cloud & Backend Infrastructure
Version: 1.0.0

This module provides complete cloud services framework for Unity projects:
- Authentication (AuthManager, OAuth2Login, CloudSaveSync)
- Cloud Data (PlayerDataManager, MatchmakingService, LobbySystem)
- Backend (BackendConnector, RESTClient, WebSocketClient)
- Services (CloudConfig, ServerBrowser, PlayerStats)

Features:
- OAuth2 authentication
- Cloud save synchronization
- Matchmaking and lobbies
- REST and WebSocket APIs
- Server browser
- Player statistics
- Editor-only guards
- Production-ready cloud infrastructure

Author: AI Assistant
Date: January 3, 2026
"""

from unity_cloud_services.engine import CloudServicesEngine
from unity_cloud_services.generators.authentication import AuthenticationGenerator
from unity_cloud_services.generators.cloud_save import CloudSaveGenerator
from unity_cloud_services.generators.matchmaking import MatchmakingGenerator
from unity_cloud_services.generators.backend import BackendGenerator

__version__ = "1.0.0"
__module_number__ = 197

__all__ = [
    'CloudServicesEngine',
    'AuthenticationGenerator',
    'CloudSaveGenerator',
    'MatchmakingGenerator',
    'BackendGenerator'
]
