"""
Unity Combat System Intelligence - Main Engine
Module #177

Central engine for generating all Unity combat system code.
"""

from .generators.health_damage_core import HealthDamageCoreGenerator
from .generators.ability_status_effect import AbilityStatusEffectGenerator
from .generators.weapon_projectile import WeaponProjectileGenerator
from .generators.combat_ui_events import CombatUIEventsGenerator


class CombatEngine:
    """Main engine for Unity Combat System Intelligence"""
    
    def __init__(self):
        """Initialize all generators"""
        self.health_damage_core_generator = HealthDamageCoreGenerator()
        self.ability_status_effect_generator = AbilityStatusEffectGenerator()
        self.weapon_projectile_generator = WeaponProjectileGenerator()
        self.combat_ui_events_generator = CombatUIEventsGenerator()
    
    def generate_all_combat_systems(self) -> dict:
        """
        Generate all combat system code
        
        Returns:
            Dictionary mapping filenames to C# code
        """
        all_systems = {}
        
        # Generate health & damage core systems (3 systems)
        core_systems = self.health_damage_core_generator.generate_all_health_damage_core_systems()
        all_systems.update(core_systems)
        
        # Generate ability & status effect systems (2 systems)
        ability_systems = self.ability_status_effect_generator.generate_all_ability_status_effect_systems()
        all_systems.update(ability_systems)
        
        # Generate weapon & projectile systems (2 systems)
        weapon_systems = self.weapon_projectile_generator.generate_all_weapon_projectile_systems()
        all_systems.update(weapon_systems)
        
        # Generate combat UI & events systems (2 systems)
        ui_events_systems = self.combat_ui_events_generator.generate_all_combat_ui_events_systems()
        all_systems.update(ui_events_systems)
        
        return all_systems


if __name__ == "__main__":
    print("=" * 70)
    print("Unity Combat System Intelligence - Module #177")
    print("=" * 70)
    print()
    print("Generating combat systems...")
    print()
    
    engine = CombatEngine()
    systems = engine.generate_all_combat_systems()
    
    print(f"Generated {len(systems)} combat systems:")
    print()
    
    print("[Health & Damage Core - 3 systems]")
    print("  1. HealthSystem")
    print("  2. DamageSystem")
    print("  3. CombatManager")
    print()
    
    print("[Ability & Status Effects - 2 systems]")
    print("  4. AbilitySystem (+ AbilityData)")
    print("  5. StatusEffectSystem (+ StatusEffectData)")
    print()
    
    print("[Weapons & Projectiles - 2 systems]")
    print("  6. WeaponSystem (+ WeaponData)")
    print("  7. Projectile")
    print()
    
    print("[Combat UI & Events - 2 systems]")
    print("  8. CombatUI (+ DamageNumber)")
    print("  9. CombatEvents")
    print()
    
    print("=" * 70)
    print("Build complete!")
    print("=" * 70)
