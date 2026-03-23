"""
Unity Core Infrastructure Engine
Generates foundational systems for all Unity modules
Module #193
"""

import os
from datetime import datetime
from unity_core_infrastructure.generators.event_system import EventSystemGenerator
from unity_core_infrastructure.generators.service_container import ServiceContainerGenerator
from unity_core_infrastructure.generators.shared_interfaces import SharedInterfacesGenerator
from unity_core_infrastructure.generators.configuration import ConfigurationGenerator


class InfrastructureEngine:
    """Main engine for generating Unity core infrastructure systems"""
    
    def __init__(self, output_dir: str = "Generated_Infrastructure_Systems"):
        self.output_dir = output_dir
        self.generators = {
            'EventSystem': EventSystemGenerator(),
            'ServiceContainer': ServiceContainerGenerator(),
            'SharedInterfaces': SharedInterfacesGenerator(),
            'Configuration': ConfigurationGenerator()
        }
        self.generated_files = {}
        
    def generate_all(self) -> dict:
        """Generate all infrastructure systems"""
        print("=" * 80)
        print("Unity Core Infrastructure Generator")
        print("Module #193 - Foundation for all Unity modules")
        print("=" * 80)
        print()
        
        # Create output directory
        os.makedirs(self.output_dir, exist_ok=True)
        
        # Generate Event System
        print("Generating Event System...")
        event_dir = os.path.join(self.output_dir, "Events")
        self.generated_files['EventSystem'] = self.generators['EventSystem'].generate(event_dir)
        print(f"  ✓ EventBus.cs")
        print(f"  ✓ EventQueue.cs")
        print(f"  ✓ EventLogger.cs")
        print()
        
        # Generate Service Container
        print("Generating Service Container...")
        service_dir = os.path.join(self.output_dir, "Services")
        self.generated_files['ServiceContainer'] = self.generators['ServiceContainer'].generate(service_dir)
        print(f"  ✓ ServiceLocator.cs")
        print(f"  ✓ DependencyInjector.cs")
        print(f"  ✓ ServiceLifecycle.cs")
        print()
        
        # Generate Shared Interfaces
        print("Generating Shared Interfaces...")
        interface_dir = os.path.join(self.output_dir, "Interfaces")
        self.generated_files['SharedInterfaces'] = self.generators['SharedInterfaces'].generate(interface_dir)
        print(f"  ✓ CoreInterfaces.cs")
        print(f"  ✓ SaveInterfaces.cs")
        print(f"  ✓ NetworkInterfaces.cs")
        print()
        
        # Generate Configuration
        print("Generating Configuration System...")
        config_dir = os.path.join(self.output_dir, "Configuration")
        self.generated_files['Configuration'] = self.generators['Configuration'].generate(config_dir)
        print(f"  ✓ ConfigManager.cs")
        print(f"  ✓ FeatureFlags.cs")
        print(f"  ✓ ModuleRegistry.cs")
        print()
        
        # Generate summary
        self._generate_summary()
        
        print("=" * 80)
        print("Infrastructure Generation Complete!")
        print(f"Output Directory: {os.path.abspath(self.output_dir)}")
        print("=" * 80)
        
        return self.generated_files
    
    def _generate_summary(self):
        """Generate a markdown summary of all generated files"""
        summary_path = os.path.join(self.output_dir, "GENERATION_SUMMARY.md")
        
        with open(summary_path, 'w', encoding='utf-8') as f:
            f.write("# Unity Core Infrastructure - Generation Summary\n\n")
            f.write(f"**Module #193**  \n")
            f.write(f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}  \n")
            f.write(f"**Version:** 1.0.0\n\n")
            
            f.write("## Overview\n\n")
            f.write("This module provides foundational infrastructure that all other Unity modules depend on:\n\n")
            f.write("- **Event System**: Type-safe event bus, queuing, and logging\n")
            f.write("- **Service Container**: Dependency injection and service lifecycle management\n")
            f.write("- **Shared Interfaces**: Common contracts used across all modules\n")
            f.write("- **Configuration**: Centralized config, feature flags, and module registry\n\n")
            
            f.write("## Generated Files\n\n")
            
            # Event System
            f.write("### Event System\n\n")
            f.write("**Location:** `Events/`\n\n")
            f.write("| File | Description |\n")
            f.write("|------|-------------|\n")
            f.write("| EventBus.cs | Type-safe global event bus with publish/subscribe |\n")
            f.write("| EventQueue.cs | Queued event processing with priority and batching |\n")
            f.write("| EventLogger.cs | Event debugging and replay system |\n\n")
            
            # Service Container
            f.write("### Service Container\n\n")
            f.write("**Location:** `Services/`\n\n")
            f.write("| File | Description |\n")
            f.write("|------|-------------|\n")
            f.write("| ServiceLocator.cs | Service registry with singleton/transient support |\n")
            f.write("| DependencyInjector.cs | Constructor and property injection with auto-resolution |\n")
            f.write("| ServiceLifecycle.cs | Service lifecycle management (Initialize/Update/Shutdown) |\n\n")
            
            # Shared Interfaces
            f.write("### Shared Interfaces\n\n")
            f.write("**Location:** `Interfaces/`\n\n")
            f.write("| File | Description |\n")
            f.write("|------|-------------|\n")
            f.write("| CoreInterfaces.cs | IDamageable, IInteractable, IPoolable, IUpdatable |\n")
            f.write("| SaveInterfaces.cs | ISaveable, ISerializable, IPersistent |\n")
            f.write("| NetworkInterfaces.cs | INetworkSyncable, INetworkEntity, INetworkOwnable |\n\n")
            
            # Configuration
            f.write("### Configuration System\n\n")
            f.write("**Location:** `Configuration/`\n\n")
            f.write("| File | Description |\n")
            f.write("|------|-------------|\n")
            f.write("| ConfigManager.cs | Centralized configuration with hot reload |\n")
            f.write("| FeatureFlags.cs | Feature toggle system with A/B testing |\n")
            f.write("| ModuleRegistry.cs | Module discovery and dependency resolution |\n\n")
            
            f.write("## Usage Examples\n\n")
            
            f.write("### Event System\n\n")
            f.write("```csharp\n")
            f.write("// Define an event\n")
            f.write("public class PlayerDiedEvent : BaseEvent\n")
            f.write("{\n")
            f.write("    public GameObject Player { get; }\n")
            f.write("    public PlayerDiedEvent(GameObject player) { Player = player; }\n")
            f.write("}\n\n")
            f.write("// Subscribe to events\n")
            f.write("EventBus<PlayerDiedEvent>.Subscribe(OnPlayerDied);\n\n")
            f.write("// Publish events\n")
            f.write("EventBus<PlayerDiedEvent>.Publish(new PlayerDiedEvent(playerObject));\n\n")
            f.write("// Unsubscribe\n")
            f.write("EventBus<PlayerDiedEvent>.Unsubscribe(OnPlayerDied);\n")
            f.write("```\n\n")
            
            f.write("### Service Container\n\n")
            f.write("```csharp\n")
            f.write("// Register services\n")
            f.write("ServiceLocator.Register<IAudioService>(new AudioService());\n")
            f.write("ServiceLocator.RegisterFactory<IGameManager>(() => new GameManager(), singleton: true);\n\n")
            f.write("// Resolve services\n")
            f.write("var audioService = ServiceLocator.Resolve<IAudioService>();\n\n")
            f.write("// Dependency injection\n")
            f.write("public class Player : InjectedMonoBehaviour\n")
            f.write("{\n")
            f.write("    [Inject] public IAudioService AudioService { get; set; }\n")
            f.write("    // Automatically injected on Awake\n")
            f.write("}\n")
            f.write("```\n\n")
            
            f.write("### Shared Interfaces\n\n")
            f.write("```csharp\n")
            f.write("// Implement interfaces\n")
            f.write("public class Enemy : MonoBehaviour, IDamageable\n")
            f.write("{\n")
            f.write("    public float Health { get; private set; } = 100f;\n")
            f.write("    public float MaxHealth => 100f;\n")
            f.write("    public bool IsAlive => Health > 0f;\n")
            f.write("    \n")
            f.write("    public void TakeDamage(float damage, GameObject source = null, string damageType = \"Physical\")\n")
            f.write("    {\n")
            f.write("        Health -= damage;\n")
            f.write("        if (Health <= 0f) Kill();\n")
            f.write("    }\n")
            f.write("    \n")
            f.write("    public void Heal(float amount) { Health = Mathf.Min(Health + amount, MaxHealth); }\n")
            f.write("    public void Kill() { Destroy(gameObject); }\n")
            f.write("}\n")
            f.write("```\n\n")
            
            f.write("### Configuration\n\n")
            f.write("```csharp\n")
            f.write("// Load configuration\n")
            f.write("var gameConfig = ConfigManager.Instance.Load<GameConfig>(\"game_config\");\n\n")
            f.write("// Use feature flags\n")
            f.write("FeatureFlags.Register(\"new_ui\", false);\n")
            f.write("if (FeatureFlags.IsEnabled(\"new_ui\"))\n")
            f.write("{\n")
            f.write("    // Show new UI\n")
            f.write("}\n\n")
            f.write("// Register modules\n")
            f.write("ModuleRegistry.Register(new CombatModule());\n")
            f.write("ModuleRegistry.InitializeAll();\n")
            f.write("```\n\n")
            
            f.write("## Integration Guidelines\n\n")
            f.write("1. **Event System**: Use EventBus for all cross-system communication\n")
            f.write("2. **Service Container**: Register all services at application startup\n")
            f.write("3. **Interfaces**: Implement relevant interfaces for system interoperability\n")
            f.write("4. **Configuration**: Store all settings in ConfigManager for hot reload support\n")
            f.write("5. **Module Registry**: Register all modules to ensure proper initialization order\n\n")
            
            f.write("## Performance Considerations\n\n")
            f.write("- EventBus is thread-safe but avoid excessive subscriptions\n")
            f.write("- Use EventQueue for batch processing in performance-critical scenarios\n")
            f.write("- ServiceLocator caches singletons for fast resolution\n")
            f.write("- DependencyInjector uses reflection - inject once, not per-frame\n")
            f.write("- ConfigManager hot reload only active in editor\n\n")
            
            f.write("## Thread Safety\n\n")
            f.write("- **EventBus**: Thread-safe (uses locks)\n")
            f.write("- **ServiceLocator**: Thread-safe (uses locks)\n")
            f.write("- **ConfigManager**: Thread-safe (uses locks)\n")
            f.write("- **EventQueue**: Not thread-safe (Unity main thread only)\n\n")
            
            f.write("## Best Practices\n\n")
            f.write("1. Always unsubscribe from events in OnDestroy\n")
            f.write("2. Use interfaces for service contracts\n")
            f.write("3. Keep event payloads lightweight\n")
            f.write("4. Initialize services before first scene load\n")
            f.write("5. Use feature flags for gradual rollouts\n")
            f.write("6. Version all configurations and modules\n\n")
            
            f.write("## Dependencies\n\n")
            f.write("- Unity 2020.3 or later\n")
            f.write("- No external packages required\n\n")
            
            f.write("## Next Steps\n\n")
            f.write("1. Copy generated files to your Unity project\n")
            f.write("2. Create namespace folders: `Assets/Scripts/CoreInfrastructure/`\n")
            f.write("3. Initialize core systems in a bootstrap scene\n")
            f.write("4. Implement interfaces in your game systems\n")
            f.write("5. Register services and modules at startup\n\n")
            
            f.write("---\n\n")
            f.write("*Generated by Unity Core Infrastructure Module #193*\n")
        
        print(f"✓ Generated: GENERATION_SUMMARY.md")


def main():
    """Main entry point"""
    import sys
    
    # Get output directory from command line or use default
    output_dir = sys.argv[1] if len(sys.argv) > 1 else "Generated_Infrastructure_Systems"
    
    # Create engine and generate
    engine = InfrastructureEngine(output_dir)
    engine.generate_all()


if __name__ == "__main__":
    main()
