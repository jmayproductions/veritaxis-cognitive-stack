"""
Unity Inventory System Intelligence - Main Engine
Module #176

Central engine for generating all Unity inventory system code.
"""

from .generators.inventory_core import InventoryCoreGenerator
from .generators.inventory_ui_equipment import InventoryUIEquipmentGenerator
from .generators.crafting_trading import CraftingTradingGenerator
from .generators.loot_container import LootContainerGenerator


class InventoryEngine:
    """Main engine for Unity Inventory System Intelligence"""
    
    def __init__(self):
        """Initialize all generators"""
        self.inventory_core_generator = InventoryCoreGenerator()
        self.inventory_ui_equipment_generator = InventoryUIEquipmentGenerator()
        self.crafting_trading_generator = CraftingTradingGenerator()
        self.loot_container_generator = LootContainerGenerator()
    
    def generate_all_inventory_systems(self) -> dict:
        """
        Generate all inventory system code
        
        Returns:
            Dictionary mapping filenames to C# code
        """
        all_systems = {}
        
        # Generate inventory core systems (2 systems)
        core_systems = self.inventory_core_generator.generate_all_inventory_core_systems()
        all_systems.update(core_systems)
        
        # Generate UI & equipment systems (3 systems)
        ui_equipment_systems = self.inventory_ui_equipment_generator.generate_all_inventory_ui_equipment_systems()
        all_systems.update(ui_equipment_systems)
        
        # Generate crafting & trading systems (2 systems)
        crafting_trading_systems = self.crafting_trading_generator.generate_all_crafting_trading_systems()
        all_systems.update(crafting_trading_systems)
        
        # Generate loot & container systems (3 systems)
        loot_container_systems = self.loot_container_generator.generate_all_loot_container_systems()
        all_systems.update(loot_container_systems)
        
        return all_systems


if __name__ == "__main__":
    print("=" * 70)
    print("Unity Inventory System Intelligence - Module #176")
    print("=" * 70)
    print()
    print("Generating inventory systems...")
    print()
    
    engine = InventoryEngine()
    systems = engine.generate_all_inventory_systems()
    
    print(f"Generated {len(systems)} inventory systems:")
    print()
    
    print("[Inventory Core - 2 systems]")
    print("  1. ItemData (ScriptableObject)")
    print("  2. InventoryManager")
    print()
    
    print("[UI & Equipment - 3 systems]")
    print("  3. InventoryUI")
    print("  4. EquipmentManager")
    print("  5. ItemPickup")
    print()
    
    print("[Crafting & Trading - 2 systems]")
    print("  6. CraftingSystem")
    print("  7. TradingSystem")
    print()
    
    print("[Loot & Container - 3 systems]")
    print("  8. LootTable")
    print("  9. LootDropper")
    print("  10. ItemContainer")
    print()
    
    print("=" * 70)
    print("Build complete!")
    print("=" * 70)
