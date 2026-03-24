"""
Verification Script for Module #160: Unity Multiplayer Intelligence

Validates all generated code and runs quick tests.
"""

import os
import sys
from pathlib import Path

# Color codes for terminal
GREEN = "\033[92m"
RED = "\033[91m"
YELLOW = "\033[93m"
BLUE = "\033[94m"
RESET = "\033[0m"

def check_file_exists(filepath, description):
    """Check if a file exists"""
    if Path(filepath).exists():
        print(f"  {GREEN}✓{RESET} {description}")
        return True
    else:
        print(f"  {RED}✗{RESET} {description} - NOT FOUND")
        return False

def check_module_imports():
    """Test if module can be imported"""
    print(f"\n{BLUE}[1/5] Testing Module Imports{RESET}")
    
    try:
        from unity_multiplayer_intelligence import (
            UnityMultiplayerEngine,
            MultiplayerConfig,
            NetworkFramework
        )
        print(f"  {GREEN}✓{RESET} Main engine imports successfully")
        
        from unity_multiplayer_intelligence.generators import NetworkGenerator
        print(f"  {GREEN}✓{RESET} Network generators import successfully")
        
        from unity_multiplayer_intelligence.systems import LobbySystem, SyncSystem
        print(f"  {GREEN}✓{RESET} Systems import successfully")
        
        return True
    except ImportError as e:
        print(f"  {RED}✗{RESET} Import failed: {e}")
        return False

def check_file_structure():
    """Verify all files exist"""
    print(f"\n{BLUE}[2/5] Checking File Structure{RESET}")
    
    base_path = Path(__file__).parent
    
    files = [
        ("__init__.py", "Package initializer"),
        ("engine.py", "Main engine"),
        ("QUICKSTART.py", "Quick start examples"),
        ("README.md", "Documentation"),
        ("BUILD_COMPLETE.md", "Build verification"),
        ("generators/__init__.py", "Generators package"),
        ("generators/network_generator.py", "Network code generator"),
        ("systems/__init__.py", "Systems package"),
        ("systems/lobby_system.py", "Lobby system"),
        ("systems/sync_system.py", "Sync system"),
    ]
    
    all_exist = True
    for filename, description in files:
        filepath = base_path / filename
        if not check_file_exists(filepath, description):
            all_exist = False
    
    return all_exist

def check_code_generation():
    """Test code generation"""
    print(f"\n{BLUE}[3/5] Testing Code Generation{RESET}")
    
    try:
        from unity_multiplayer_intelligence import (
            UnityMultiplayerEngine,
            MultiplayerConfig,
            NetworkFramework
        )
        
        engine = UnityMultiplayerEngine()
        
        # Test network generator initialization
        from unity_multiplayer_intelligence.generators import NetworkGenerator
        
        for framework in [NetworkFramework.NETCODE, NetworkFramework.PHOTON, NetworkFramework.MIRROR]:
            gen = NetworkGenerator(framework)
            print(f"  {GREEN}✓{RESET} {framework.value.upper()} generator initialized")
        
        # Test lobby system initialization
        from unity_multiplayer_intelligence.systems import LobbySystem, LobbyConfig
        
        lobby = LobbySystem(NetworkFramework.NETCODE)
        print(f"  {GREEN}✓{RESET} Lobby system initialized")
        
        # Test sync system initialization
        from unity_multiplayer_intelligence.systems import SyncSystem, SyncConfig
        
        sync = SyncSystem(NetworkFramework.NETCODE)
        print(f"  {GREEN}✓{RESET} Sync system initialized")
        
        return True
    except Exception as e:
        print(f"  {RED}✗{RESET} Code generation test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def check_configuration():
    """Test configuration system"""
    print(f"\n{BLUE}[4/5] Testing Configuration{RESET}")
    
    try:
        from unity_multiplayer_intelligence import MultiplayerConfig, NetworkFramework
        
        # Test default config
        config1 = MultiplayerConfig()
        print(f"  {GREEN}✓{RESET} Default configuration created")
        
        # Test custom config
        config2 = MultiplayerConfig(
            framework=NetworkFramework.PHOTON,
            max_players=8,
            enable_lobby=True,
            enable_matchmaking=True,
            sync_rate=0.05
        )
        print(f"  {GREEN}✓{RESET} Custom configuration created")
        
        # Validate values
        assert config2.framework == NetworkFramework.PHOTON
        assert config2.max_players == 8
        assert config2.enable_lobby == True
        assert config2.enable_matchmaking == True
        assert config2.sync_rate == 0.05
        print(f"  {GREEN}✓{RESET} Configuration values validated")
        
        return True
    except Exception as e:
        print(f"  {RED}✗{RESET} Configuration test failed: {e}")
        return False

def check_documentation():
    """Verify documentation exists and is complete"""
    print(f"\n{BLUE}[5/5] Checking Documentation{RESET}")
    
    base_path = Path(__file__).parent
    
    readme_path = base_path / "README.md"
    if readme_path.exists():
        with open(readme_path, 'r', encoding='utf-8') as f:
            content = f.read()
            
        required_sections = [
            "Quick Start",
            "What Gets Generated",
            "Networking Frameworks",
            "Configuration Options",
            "Integration with Module #158",
            "Testing",
            "Architecture"
        ]
        
        all_found = True
        for section in required_sections:
            if section.lower() in content.lower():
                print(f"  {GREEN}✓{RESET} README contains '{section}' section")
            else:
                print(f"  {YELLOW}⚠{RESET} README missing '{section}' section")
                all_found = False
        
        return all_found
    else:
        print(f"  {RED}✗{RESET} README.md not found")
        return False

def run_quick_test():
    """Run a quick generation test"""
    print(f"\n{BLUE}[BONUS] Quick Generation Test{RESET}")
    
    try:
        from unity_multiplayer_intelligence.generators import NetworkGenerator, NetworkFramework
        
        gen = NetworkGenerator(NetworkFramework.NETCODE)
        
        # Generate a test player script
        player_script = gen.generate_network_player(
            project_name="TestGame",
            mechanics=["movement", "jump"],
            has_combat=False
        )
        
        print(f"  {GREEN}✓{RESET} Generated player script: {player_script.filename}")
        print(f"  {GREEN}✓{RESET} Script has {len(player_script.code.split(chr(10)))} lines")
        print(f"  {GREEN}✓{RESET} Framework: {player_script.framework.value}")
        
        # Verify code structure
        code = player_script.get_full_code()
        assert "using UnityEngine" in code
        assert "using Unity.Netcode" in code
        assert "class NetworkPlayer" in code
        assert "NetworkBehaviour" in code
        assert "[ServerRpc]" in code
        assert "[ClientRpc]" in code
        
        print(f"  {GREEN}✓{RESET} Script structure validated")
        
        return True
    except Exception as e:
        print(f"  {RED}✗{RESET} Quick test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def print_summary(results):
    """Print test summary"""
    print(f"\n{'='*60}")
    print(f"{BLUE}VERIFICATION SUMMARY{RESET}")
    print(f"{'='*60}")
    
    total = len(results)
    passed = sum(results.values())
    
    for test_name, result in results.items():
        status = f"{GREEN}✓ PASS{RESET}" if result else f"{RED}✗ FAIL{RESET}"
        print(f"{status} - {test_name}")
    
    print(f"\n{BLUE}Results: {passed}/{total} tests passed{RESET}")
    
    if passed == total:
        print(f"\n{GREEN}{'='*60}{RESET}")
        print(f"{GREEN}✅ MODULE #160 VERIFICATION: ALL TESTS PASSED!{RESET}")
        print(f"{GREEN}{'='*60}{RESET}")
        print(f"\n{GREEN}Module is ready for production use.{RESET}")
        print(f"\nNext steps:")
        print(f"  1. Run QUICKSTART.py examples")
        print(f"  2. Integrate with Module #158")
        print(f"  3. Generate your first multiplayer game!")
        return True
    else:
        print(f"\n{RED}{'='*60}{RESET}")
        print(f"{RED}❌ MODULE #160 VERIFICATION: SOME TESTS FAILED{RESET}")
        print(f"{RED}{'='*60}{RESET}")
        print(f"\nPlease fix the issues above before using the module.")
        return False

def main():
    """Run all verification tests"""
    print(f"\n{'='*60}")
    print(f"{BLUE}MODULE #160: UNITY MULTIPLAYER INTELLIGENCE{RESET}")
    print(f"{BLUE}VERIFICATION SCRIPT{RESET}")
    print(f"{'='*60}")
    
    results = {
        "Module Imports": check_module_imports(),
        "File Structure": check_file_structure(),
        "Code Generation": check_code_generation(),
        "Configuration System": check_configuration(),
        "Documentation": check_documentation(),
        "Quick Generation Test": run_quick_test()
    }
    
    success = print_summary(results)
    
    return 0 if success else 1

if __name__ == "__main__":
    sys.exit(main())
