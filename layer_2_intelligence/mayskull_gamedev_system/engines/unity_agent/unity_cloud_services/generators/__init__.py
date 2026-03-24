"""
Unity Cloud Services Generators Package

Provides generators for comprehensive Unity cloud services systems:
- AuthenticationGenerator: Auth manager, OAuth2 login, and cloud save sync
- CloudSaveGenerator: Player data manager, matchmaking service, and lobby system
- MatchmakingGenerator: Backend connector, REST client, and WebSocket client
- BackendGenerator: Cloud config, server browser, and player stats
"""

from unity_cloud_services.generators.authentication import AuthenticationGenerator
from unity_cloud_services.generators.cloud_save import CloudSaveGenerator
from unity_cloud_services.generators.matchmaking import MatchmakingGenerator
from unity_cloud_services.generators.backend import BackendGenerator

__all__ = [
    'AuthenticationGenerator',
    'CloudSaveGenerator',
    'MatchmakingGenerator',
    'BackendGenerator'
]
