"""
Unity Multiplayer Intelligence Engine

Extends Unity projects with multiplayer/networking capabilities.
Supports Unity Netcode for GameObjects, Photon PUN2, and Mirror Networking.
"""

import os
from dataclasses import dataclass
from typing import List, Dict, Optional
from pathlib import Path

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


@dataclass
class MultiplayerConfig:
    """Configuration for multiplayer project generation"""
    framework: NetworkFramework = NetworkFramework.NETCODE
    max_players: int = 4
    min_players: int = 2
    enable_lobby: bool = True
    enable_matchmaking: bool = False
    sync_rate: float = 0.1
    enable_lag_compensation: bool = True
    enable_client_prediction: bool = True


class UnityMultiplayerEngine:
    """
    Main engine for generating Unity multiplayer projects
    
    Can either:
    1. Extend existing Unity projects with multiplayer
    2. Generate new multiplayer projects from scratch
    """
    
    def __init__(self):
        self.network_gen = None
        self.lobby_system = None
        self.sync_system = None
    
    def add_multiplayer_to_project(
        self,
        base_project_path: str,
        project_name: str,
        config: MultiplayerConfig,
        mechanics: List[str],
        has_combat: bool = False
    ) -> Dict[str, any]:
        """
        Add multiplayer networking to existing Unity project
        
        Args:
            base_project_path: Path to existing Unity project (from Module #158)
            project_name: Name of the project
            config: Multiplayer configuration
            mechanics: List of game mechanics to network
            has_combat: Whether game has combat
            
        Returns:
            Dictionary with generation results
        """
        
        print(f"Adding multiplayer to project: {project_name}")
        print(f"Framework: {config.framework.value}")
        print(f"Max players: {config.max_players}")
        
        # Initialize generators with selected framework
        self.network_gen = NetworkGenerator(config.framework)
        self.lobby_system = LobbySystem(config.framework)
        self.sync_system = SyncSystem(config.framework)
        
        # Validate base project exists
        base_path = Path(base_project_path)
        if not base_path.exists():
            raise ValueError(f"Base project not found: {base_project_path}")
        
        # Create multiplayer directory structure
        mp_root = base_path / "Assets" / "Scripts" / "Multiplayer"
        mp_root.mkdir(parents=True, exist_ok=True)
        
        (mp_root / "Network").mkdir(exist_ok=True)
        (mp_root / "Lobby").mkdir(exist_ok=True)
        (mp_root / "Sync").mkdir(exist_ok=True)
        
        generated_scripts = []
        
        # 1. Generate networked player controller
        print("\n[1/6] Generating networked player...")
        player_script = self.network_gen.generate_network_player(
            project_name=project_name,
            mechanics=mechanics,
            has_combat=has_combat
        )
        self._write_script(player_script, mp_root / "Network")
        generated_scripts.append(player_script.filename)
        
        # 2. Generate network manager
        print("[2/6] Generating network manager...")
        manager_script = self.network_gen.generate_network_manager(
            project_name=project_name,
            max_players=config.max_players
        )
        self._write_script(manager_script, mp_root / "Network")
        generated_scripts.append(manager_script.filename)
        
        # 3. Generate lobby system (if enabled)
        if config.enable_lobby:
            print("[3/6] Generating lobby system...")
            lobby_config = LobbyConfig(
                max_players=config.max_players,
                min_players=config.min_players,
                auto_start_when_full=False
            )
            lobby_script = self.lobby_system.generate_lobby_manager(
                project_name=project_name,
                config=lobby_config
            )
            self._write_script(lobby_script, mp_root / "Lobby")
            generated_scripts.append(lobby_script.filename)
            
            # Generate matchmaking if enabled
            if config.enable_matchmaking:
                print("   └─ Generating matchmaking...")
                matchmaking_script = self.lobby_system.generate_matchmaking_system(
                    project_name=project_name
                )
                self._write_script(matchmaking_script, mp_root / "Lobby")
                generated_scripts.append(matchmaking_script.filename)
        else:
            print("[3/6] Skipping lobby (disabled)")
        
        # 4. Generate transform synchronization
        print("[4/6] Generating transform sync...")
        sync_config = SyncConfig(
            sync_rate=config.sync_rate,
            client_prediction=config.enable_client_prediction,
            lag_compensation=config.enable_lag_compensation
        )
        transform_sync = self.sync_system.generate_transform_sync(
            project_name=project_name,
            config=sync_config
        )
        self._write_script(transform_sync, mp_root / "Sync")
        generated_scripts.append(transform_sync.filename)
        
        # 5. Generate animation synchronization
        print("[5/6] Generating animation sync...")
        anim_sync = self.sync_system.generate_animation_sync(project_name)
        self._write_script(anim_sync, mp_root / "Sync")
        generated_scripts.append(anim_sync.filename)
        
        # 6. Create package manifest additions
        print("[6/6] Adding package dependencies...")
        self._add_package_dependencies(base_path, config.framework)
        
        # Generate README for multiplayer setup
        self._generate_multiplayer_readme(mp_root, config, project_name)
        
        print(f"\n✅ Successfully added multiplayer to {project_name}!")
        print(f"   Generated {len(generated_scripts)} networking scripts")
        print(f"   Location: {mp_root}")
        
        return {
            "project_path": str(base_path),
            "multiplayer_path": str(mp_root),
            "framework": config.framework.value,
            "scripts_generated": len(generated_scripts),
            "script_files": generated_scripts,
            "max_players": config.max_players,
            "has_lobby": config.enable_lobby,
            "has_matchmaking": config.enable_matchmaking
        }
    
    def generate_multiplayer_project(
        self,
        output_path: str,
        project_name: str,
        config: MultiplayerConfig,
        game_concept: str,
        mechanics: List[str]
    ) -> Dict[str, any]:
        """
        Generate complete multiplayer Unity project from scratch
        
        Args:
            output_path: Where to create the project
            project_name: Name of the project
            config: Multiplayer configuration
            game_concept: Brief game description
            mechanics: List of game mechanics
            
        Returns:
            Dictionary with generation results
        """
        
        print(f"Generating multiplayer project: {project_name}")
        print(f"Concept: {game_concept}")
        print(f"Framework: {config.framework.value}")
        
        # First generate base Unity project (would use Module #158)
        # For now, create basic structure
        project_path = Path(output_path) / project_name
        project_path.mkdir(parents=True, exist_ok=True)
        
        # Create Unity project structure
        assets_path = project_path / "Assets"
        assets_path.mkdir(exist_ok=True)
        
        (assets_path / "Scenes").mkdir(exist_ok=True)
        (assets_path / "Prefabs").mkdir(exist_ok=True)
        (assets_path / "Scripts").mkdir(exist_ok=True)
        
        # Add multiplayer to the base project
        has_combat = "combat" in mechanics or "fight" in mechanics
        
        result = self.add_multiplayer_to_project(
            base_project_path=str(project_path),
            project_name=project_name,
            config=config,
            mechanics=mechanics,
            has_combat=has_combat
        )
        
        result["game_concept"] = game_concept
        return result
    
    def _write_script(self, script: NetworkScript, output_dir: Path):
        """Write generated script to file"""
        output_dir.mkdir(parents=True, exist_ok=True)
        
        file_path = output_dir / script.filename
        
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(script.get_full_code())
        
        print(f"   ✓ Created: {script.filename}")
    
    def _add_package_dependencies(self, project_path: Path, framework: NetworkFramework):
        """Add required package dependencies to manifest.json"""
        
        manifest_path = project_path / "Packages" / "manifest.json"
        manifest_path.parent.mkdir(parents=True, exist_ok=True)
        
        if framework == NetworkFramework.NETCODE:
            dependencies = {
                "com.unity.netcode.gameobjects": "1.7.1",
                "com.unity.transport": "2.0.2",
                "com.unity.collections": "2.2.1"
            }
        elif framework == NetworkFramework.PHOTON:
            # Photon is imported via Asset Store
            print("   ℹ️  Photon PUN2 must be imported from Unity Asset Store")
            dependencies = {}
        else:  # MIRROR
            # Mirror is imported via Package Manager (Git URL)
            dependencies = {
                "com.mirror-networking.mirror": "https://github.com/MirrorNetworking/Mirror.git"
            }
        
        if manifest_path.exists():
            # Update existing manifest
            import json
            with open(manifest_path, 'r') as f:
                manifest = json.load(f)
            
            if "dependencies" not in manifest:
                manifest["dependencies"] = {}
            
            manifest["dependencies"].update(dependencies)
            
            with open(manifest_path, 'w') as f:
                json.dump(manifest, f, indent=2)
        else:
            # Create new manifest
            import json
            manifest = {
                "dependencies": dependencies
            }
            
            with open(manifest_path, 'w') as f:
                json.dump(manifest, f, indent=2)
        
        print(f"   ✓ Added {len(dependencies)} package dependencies")
    
    def _generate_multiplayer_readme(self, mp_root: Path, config: MultiplayerConfig, project_name: str):
        """Generate README with multiplayer setup instructions"""
        
        readme_content = f"""# {project_name} - Multiplayer Setup

## Framework
**{config.framework.value.upper()}** - {self._get_framework_description(config.framework)}

## Configuration
- Max Players: {config.max_players}
- Min Players: {config.min_players}
- Lobby System: {"✅ Enabled" if config.enable_lobby else "❌ Disabled"}
- Matchmaking: {"✅ Enabled" if config.enable_matchmaking else "❌ Disabled"}
- Sync Rate: {config.sync_rate}s ({1.0/config.sync_rate:.0f} updates/sec)
- Lag Compensation: {"✅ Enabled" if config.enable_lag_compensation else "❌ Disabled"}
- Client Prediction: {"✅ Enabled" if config.enable_client_prediction else "❌ Disabled"}

## Setup Instructions

### 1. Package Installation
{self._get_package_instructions(config.framework)}

### 2. Scene Setup
1. Create a new scene (Lobby scene)
2. Add NetworkManager object to scene
3. Attach `{self._get_manager_name(config.framework)}` script
4. Assign Player Prefab in inspector

### 3. Player Setup
1. Create Player prefab
2. Add `{self._get_player_name(config.framework)}` component
3. Add Rigidbody2D component
4. Add SpriteRenderer component
5. Add `NetworkTransformSync` component
6. Add `{self._get_animator_name(config.framework)}` if using animations

### 4. Lobby Setup (if enabled)
{self._get_lobby_instructions(config)}

### 5. Testing
{self._get_testing_instructions(config.framework)}

## Generated Scripts

### Network Scripts
- `{self._get_player_name(config.framework)}` - Networked player controller with input handling
- `{self._get_manager_name(config.framework)}` - Network connection manager

### Lobby Scripts
{self._get_lobby_scripts(config)}

### Sync Scripts
- `NetworkTransformSync.cs` - Position/rotation synchronization with interpolation
- `{self._get_animator_name(config.framework)}` - Animation parameter synchronization

## Usage Examples

### Starting as Host
```csharp
{self._get_host_example(config.framework)}
```

### Starting as Client
```csharp
{self._get_client_example(config.framework)}
```

### Triggering Networked Event
```csharp
{self._get_event_example(config.framework)}
```

## Network Architecture

### Authority
- **Server**: Game state authority, validates actions
- **Clients**: Send input, receive state updates

### Synchronization
- Transform sync: {config.sync_rate}s interval
- Animation sync: Automatic via NetworkAnimator
- Custom variables: Use NetworkVariable/SyncVar

### Optimization
- **Client Prediction**: Reduces perceived lag
- **Lag Compensation**: Server-side hit detection
- **Interpolation**: Smooth remote player movement

## Troubleshooting

### Connection Issues
- Check firewall settings
- Verify port forwarding (if hosting)
- Ensure NetworkManager is in scene

### Sync Issues
- Verify NetworkObject/NetworkIdentity on prefabs
- Check sync rate (lower = less bandwidth)
- Enable interpolation for smoother movement

### Performance Issues
- Reduce sync rate
- Limit number of networked objects
- Use object pooling for spawned objects

## Resources
{self._get_framework_resources(config.framework)}

---
Generated by Unity Multiplayer Intelligence (Module #160)
"""
        
        readme_path = mp_root / "README.md"
        with open(readme_path, 'w', encoding='utf-8') as f:
            f.write(readme_content)
        
        print(f"   ✓ Created: README.md")
    
    def _get_framework_description(self, framework: NetworkFramework) -> str:
        descriptions = {
            NetworkFramework.NETCODE: "Unity's official networking solution",
            NetworkFramework.PHOTON: "Popular cloud-based networking (Photon PUN2)",
            NetworkFramework.MIRROR: "High-performance open-source networking"
        }
        return descriptions.get(framework, "Unknown framework")
    
    def _get_manager_name(self, framework: NetworkFramework) -> str:
        names = {
            NetworkFramework.NETCODE: "GameNetworkManager",
            NetworkFramework.PHOTON: "PhotonGameManager",
            NetworkFramework.MIRROR: "MirrorGameManager"
        }
        return names.get(framework, "NetworkManager")
    
    def _get_player_name(self, framework: NetworkFramework) -> str:
        names = {
            NetworkFramework.NETCODE: "NetworkPlayer",
            NetworkFramework.PHOTON: "PhotonPlayer",
            NetworkFramework.MIRROR: "MirrorPlayer"
        }
        return names.get(framework, "NetworkPlayer")
    
    def _get_animator_name(self, framework: NetworkFramework) -> str:
        names = {
            NetworkFramework.NETCODE: "NetworkAnimatorSync",
            NetworkFramework.PHOTON: "PhotonAnimatorSync",
            NetworkFramework.MIRROR: "MirrorAnimatorSync"
        }
        return names.get(framework, "NetworkAnimatorSync")
    
    def _get_package_instructions(self, framework: NetworkFramework) -> str:
        if framework == NetworkFramework.NETCODE:
            return """- Open Package Manager (Window > Package Manager)
- Search for "Netcode for GameObjects"
- Click Install
- Also install "Unity Transport" package"""
        elif framework == NetworkFramework.PHOTON:
            return """- Import Photon PUN2 from Unity Asset Store
- Follow Photon setup wizard
- Enter your Photon App ID"""
        else:
            return """- Open Package Manager (Window > Package Manager)
- Click "+" > Add package from git URL
- Enter: https://github.com/MirrorNetworking/Mirror.git"""
    
    def _get_lobby_instructions(self, config: MultiplayerConfig) -> str:
        if not config.enable_lobby:
            return "❌ Lobby system disabled"
        
        return """1. Create Lobby UI Canvas
2. Add LobbyManager component to scene
3. Assign UI references in inspector
4. Create Room List Item prefab
5. Create Player List Item prefab"""
    
    def _get_lobby_scripts(self, config: MultiplayerConfig) -> str:
        if not config.enable_lobby:
            return "❌ Not generated (lobby disabled)"
        
        scripts = "- `LobbyManager.cs` - Lobby and room management\n"
        if config.enable_matchmaking:
            scripts += "- `MatchmakingSystem.cs` - Skill-based matchmaking"
        return scripts
    
    def _get_testing_instructions(self, framework: NetworkFramework) -> str:
        if framework == NetworkFramework.NETCODE:
            return """1. Build the game
2. Run the build (will be host)
3. Run Unity editor (will be client)
4. Or use ParrelSync for multi-editor testing"""
        elif framework == NetworkFramework.PHOTON:
            return """1. Multiple Unity editor instances work (no build needed)
2. Or build and run alongside editor
3. Photon handles cloud hosting automatically"""
        else:
            return """1. Build the game
2. Run build as host
3. Run Unity editor as client
4. Or use multiple builds"""
    
    def _get_host_example(self, framework: NetworkFramework) -> str:
        examples = {
            NetworkFramework.NETCODE: """var manager = FindObjectOfType<GameNetworkManager>();
manager.StartHost();""",
            NetworkFramework.PHOTON: """var manager = FindObjectOfType<PhotonGameManager>();
manager.CreateRoom("MyRoom");""",
            NetworkFramework.MIRROR: """NetworkManager.singleton.StartHost();"""
        }
        return examples.get(framework, "")
    
    def _get_client_example(self, framework: NetworkFramework) -> str:
        examples = {
            NetworkFramework.NETCODE: """var manager = FindObjectOfType<GameNetworkManager>();
manager.StartClient();""",
            NetworkFramework.PHOTON: """var manager = FindObjectOfType<PhotonGameManager>();
manager.JoinRoom("MyRoom");""",
            NetworkFramework.MIRROR: """NetworkManager.singleton.StartClient();"""
        }
        return examples.get(framework, "")
    
    def _get_event_example(self, framework: NetworkFramework) -> str:
        examples = {
            NetworkFramework.NETCODE: """// In NetworkBehaviour
[ServerRpc]
void MyEventServerRpc() {
    // Server-side logic
    MyEventClientRpc();
}

[ClientRpc]
void MyEventClientRpc() {
    // All clients receive this
}""",
            NetworkFramework.PHOTON: """// In MonoBehaviourPunCallbacks
photonView.RPC("MyEvent", RpcTarget.All);

[PunRPC]
void MyEvent() {
    // All clients receive this
}""",
            NetworkFramework.MIRROR: """// In NetworkBehaviour
[Command]
void CmdMyEvent() {
    // Server-side logic
    RpcMyEvent();
}

[ClientRpc]
void RpcMyEvent() {
    // All clients receive this
}"""
        }
        return examples.get(framework, "")
    
    def _get_framework_resources(self, framework: NetworkFramework) -> str:
        resources = {
            NetworkFramework.NETCODE: """- [Official Docs](https://docs-multiplayer.unity3d.com/)
- [GitHub](https://github.com/Unity-Technologies/com.unity.netcode.gameobjects)
- [Community Discord](https://discord.gg/unity)""",
            NetworkFramework.PHOTON: """- [Official Docs](https://doc.photonengine.com/pun/current/getting-started/pun-intro)
- [Dashboard](https://dashboard.photonengine.com/)
- [Community Forum](https://forum.photonengine.com/)""",
            NetworkFramework.MIRROR: """- [Official Docs](https://mirror-networking.gitbook.io/docs/)
- [GitHub](https://github.com/MirrorNetworking/Mirror)
- [Community Discord](https://discord.gg/N9QVxbM)"""
        }
        return resources.get(framework, "")


# Quick generation functions
def quick_add_netcode(base_project_path: str, project_name: str, max_players: int = 4):
    """Quick helper to add Unity Netcode to existing project"""
    engine = UnityMultiplayerEngine()
    config = MultiplayerConfig(
        framework=NetworkFramework.NETCODE,
        max_players=max_players
    )
    return engine.add_multiplayer_to_project(
        base_project_path=base_project_path,
        project_name=project_name,
        config=config,
        mechanics=["movement", "jump"],
        has_combat=False
    )


def quick_add_photon(base_project_path: str, project_name: str, max_players: int = 4):
    """Quick helper to add Photon PUN2 to existing project"""
    engine = UnityMultiplayerEngine()
    config = MultiplayerConfig(
        framework=NetworkFramework.PHOTON,
        max_players=max_players
    )
    return engine.add_multiplayer_to_project(
        base_project_path=base_project_path,
        project_name=project_name,
        config=config,
        mechanics=["movement", "jump"],
        has_combat=False
    )


def quick_add_mirror(base_project_path: str, project_name: str, max_players: int = 4):
    """Quick helper to add Mirror to existing project"""
    engine = UnityMultiplayerEngine()
    config = MultiplayerConfig(
        framework=NetworkFramework.MIRROR,
        max_players=max_players
    )
    return engine.add_multiplayer_to_project(
        base_project_path=base_project_path,
        project_name=project_name,
        config=config,
        mechanics=["movement", "jump"],
        has_combat=False
    )
