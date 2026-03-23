"""
Unity Multiplayer Intelligence (Module #160)

Transform single-player Unity games into multiplayer experiences.

Supports:
- Unity Netcode for GameObjects
- Photon PUN2
- Mirror Networking

Usage:
    from unity_multiplayer_intelligence import (
        UnityMultiplayerEngine,
        MultiplayerConfig,
        NetworkFramework
    )
    
    engine = UnityMultiplayerEngine()
    
    config = MultiplayerConfig(
        framework=NetworkFramework.NETCODE,
        max_players=4,
        enable_lobby=True
    )
    
    result = engine.add_multiplayer_to_project(
        base_project_path="path/to/unity/project",
        project_name="MyGame",
        config=config,
        mechanics=["movement", "jump", "combat"],
        has_combat=True
    )
"""

from .engine import (
    UnityMultiplayerEngine,
    MultiplayerConfig,
    quick_add_netcode,
    quick_add_photon,
    quick_add_mirror
)

from .generators.network_generator import (
    NetworkGenerator,
    NetworkFramework,
    NetworkScript
)

from .systems.lobby_system import (
    LobbySystem,
    LobbyConfig
)

from .systems.sync_system import (
    SyncSystem,
    SyncConfig
)

__version__ = "1.0.0"
__author__ = "Game Development Agent System"
__module__ = "Module #160: Unity Multiplayer Intelligence"

__all__ = [
    # Main engine
    "UnityMultiplayerEngine",
    "MultiplayerConfig",
    
    # Quick helpers
    "quick_add_netcode",
    "quick_add_photon",
    "quick_add_mirror",
    
    # Generators
    "NetworkGenerator",
    "NetworkFramework",
    "NetworkScript",
    
    # Systems
    "LobbySystem",
    "LobbyConfig",
    "SyncSystem",
    "SyncConfig",
]
