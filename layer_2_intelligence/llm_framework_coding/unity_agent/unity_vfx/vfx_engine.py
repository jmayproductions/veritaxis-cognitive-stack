"""
Unity Particle & VFX Intelligence - Main Engine
Module #171

Central engine for generating all Unity VFX systems.
"""

from .generators.particle_systems import ParticleSystemGenerator
from .generators.vfx_trail_systems import VFXTrailSystemGenerator
from .generators.screen_effects import ScreenEffectsGenerator
from .generators.weather_environment import WeatherEnvironmentGenerator


class VFXEngine:
    """Main engine for Unity VFX code generation"""
    
    def __init__(self):
        self.particle_generator = ParticleSystemGenerator()
        self.vfx_trail_generator = VFXTrailSystemGenerator()
        self.screen_effects_generator = ScreenEffectsGenerator()
        self.weather_generator = WeatherEnvironmentGenerator()
    
    def generate_all_vfx_systems(self) -> dict:
        """
        Generate all VFX systems
        
        Returns:
            Dictionary of filename -> C# code for all 13 VFX systems
        """
        
        all_systems = {}
        
        # 1. Particle systems (2 systems)
        particle_systems = self.particle_generator.generate_all_particle_systems()
        all_systems.update(particle_systems)
        
        # 2. VFX and trail systems (4 systems)
        vfx_trail_systems = self.vfx_trail_generator.generate_all_vfx_trail_systems()
        all_systems.update(vfx_trail_systems)
        
        # 3. Screen effects (3 systems)
        screen_effects = self.screen_effects_generator.generate_all_screen_effects()
        all_systems.update(screen_effects)
        
        # 4. Weather and environment (4 systems)
        weather_systems = self.weather_generator.generate_all_weather_environment_systems()
        all_systems.update(weather_systems)
        
        return all_systems


if __name__ == "__main__":
    print("Unity Particle & VFX Intelligence - Module #171")
    print("=" * 70)
    print("\nInitializing VFX Engine...")
    
    engine = VFXEngine()
    
    print("\nGenerating all VFX systems...")
    systems = engine.generate_all_vfx_systems()
    
    print(f"\n✓ Generated {len(systems)} VFX systems:")
    print("\n[Particle Systems - 2 systems]")
    print("  1. ParticleEmitter.cs - Custom particle emitter with pooling")
    print("  2. ParticlePoolManager.cs - Unity ParticleSystem pooling")
    
    print("\n[VFX & Trail Systems - 4 systems]")
    print("  3. TrailController.cs - Advanced trail renderer control")
    print("  4. LineEffect.cs - Line renderer with animations")
    print("  5. BeamEffect.cs - Laser beam with impact detection")
    print("  6. RibbonEffect.cs - Procedural ribbon mesh trails")
    
    print("\n[Screen Effects - 3 systems]")
    print("  7. ScreenShake.cs - Camera shake with trauma system")
    print("  8. CameraEffects.cs - FOV, zoom, post-processing")
    print("  9. FullscreenEffects.cs - Flash, fade, color overlay")
    
    print("\n[Weather & Environment - 4 systems]")
    print(" 10. WeatherSystem.cs - Dynamic weather with transitions")
    print(" 11. FogController.cs - Advanced fog control and animation")
    print(" 12. LightningEffect.cs - Procedural lightning strikes")
    print(" 13. WindZoneController.cs - Dynamic wind patterns")
    
    print("\n" + "=" * 70)
    print("VFX Engine ready to generate Unity C# code!")
    print("=" * 70)
