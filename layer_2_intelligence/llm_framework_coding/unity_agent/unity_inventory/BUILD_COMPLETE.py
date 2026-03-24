"""
Unity Inventory System Intelligence - Build Verification
Module #176

Verifies all inventory systems generate correctly.
"""

from inventory_engine import InventoryEngine


def verify_build():
    """Verify all inventory systems build successfully"""
    
    print("=" * 70)
    print("Unity Inventory System Intelligence - Build Verification")
    print("Module #176")
    print("=" * 70)
    print()
    
    # Initialize engine
    print("Initializing Inventory Engine...")
    engine = InventoryEngine()
    print("✓ Engine initialized")
    print()
    
    # Generate all systems
    print("Generating all inventory systems...")
    systems = engine.generate_all_inventory_systems()
    print(f"✓ Generated {len(systems)} systems")
    print()
    
    # Expected systems
    expected_systems = {
        "ItemData.cs": "ScriptableObject for item definitions",
        "InventoryManager.cs": "Singleton managing player inventory",
        "InventoryUI.cs": "Complete inventory interface",
        "EquipmentManager.cs": "Equipment system with visuals",
        "ItemPickup.cs": "World item pickups",
        "CraftingSystem.cs": "Recipe-based crafting with stations",
        "TradingSystem.cs": "Merchant trading with dynamic pricing",
        "LootTable.cs": "Weighted random loot generation",
        "LootDropper.cs": "Component for dropping loot",
        "ItemContainer.cs": "Interactive containers with locks",
    }
    
    # Verify all expected systems exist
    print("Verifying systems...")
    missing = []
    for filename, description in expected_systems.items():
        if filename in systems:
            print(f"  ✓ {filename:<30} {description}")
        else:
            print(f"  ✗ {filename:<30} MISSING")
            missing.append(filename)
    print()
    
    # Verify code content
    print("Verifying code content...")
    checks = [
        ("ItemData.cs", "public class ItemData : ScriptableObject", "ItemData class"),
        ("ItemData.cs", "public enum ItemCategory", "ItemCategory enum"),
        ("ItemData.cs", "public enum ItemRarity", "ItemRarity enum"),
        ("InventoryManager.cs", "public static InventoryManager Instance", "Singleton pattern"),
        ("InventoryManager.cs", "public class InventoryItem", "InventoryItem class"),
        ("InventoryUI.cs", "using TMPro;", "TextMeshPro import"),
        ("EquipmentManager.cs", "public enum EquipmentSlot", "EquipmentSlot enum"),
        ("EquipmentManager.cs", "public class EquipmentData : ItemData", "EquipmentData inheritance"),
        ("ItemPickup.cs", "void Pickup()", "Pickup method"),
        ("CraftingSystem.cs", "public class CraftingRecipe : ScriptableObject", "CraftingRecipe class"),
        ("CraftingSystem.cs", "void StartCrafting", "StartCrafting method"),
        ("TradingSystem.cs", "public class MerchantItem", "MerchantItem class"),
        ("TradingSystem.cs", "public bool BuyItem", "BuyItem method"),
        ("LootTable.cs", "public class LootDrop", "LootDrop class"),
        ("LootTable.cs", "public List<InventoryItem> GenerateLoot()", "GenerateLoot method"),
        ("LootDropper.cs", "void DropLoot()", "DropLoot method"),
        ("ItemContainer.cs", "public void Open()", "Open method"),
        ("ItemContainer.cs", "public void TransferToPlayer", "TransferToPlayer method"),
    ]
    
    failed_checks = []
    for filename, search_string, description in checks:
        if filename in systems and search_string in systems[filename]:
            print(f"  ✓ {description}")
        else:
            print(f"  ✗ {description} - NOT FOUND")
            failed_checks.append(description)
    print()
    
    # Category breakdown
    print("System Categories:")
    print("  [Inventory Core] - 2 systems")
    print("    • ItemData (ScriptableObject)")
    print("    • InventoryManager")
    print()
    print("  [UI & Equipment] - 3 systems")
    print("    • InventoryUI")
    print("    • EquipmentManager")
    print("    • ItemPickup")
    print()
    print("  [Crafting & Trading] - 2 systems")
    print("    • CraftingSystem")
    print("    • TradingSystem")
    print()
    print("  [Loot & Container] - 3 systems")
    print("    • LootTable")
    print("    • LootDropper")
    print("    • ItemContainer")
    print()
    
    # Calculate statistics
    total_lines = sum(len(code.splitlines()) for code in systems.values())
    avg_lines = total_lines // len(systems) if systems else 0
    
    print("Statistics:")
    print(f"  Total systems: {len(systems)}")
    print(f"  Total lines of code: {total_lines:,}")
    print(f"  Average lines per system: {avg_lines}")
    print()
    
    # Final verdict
    print("=" * 70)
    if not missing and not failed_checks:
        print("BUILD SUCCESSFUL ✓")
        print("All inventory systems generated and verified!")
        print()
        print("Module #176: Unity Inventory System Intelligence")
        print("Status: COMPLETE")
        return True
    else:
        print("BUILD FAILED ✗")
        if missing:
            print(f"Missing systems: {len(missing)}")
            for sys in missing:
                print(f"  - {sys}")
        if failed_checks:
            print(f"Failed checks: {len(failed_checks)}")
            for check in failed_checks:
                print(f"  - {check}")
        return False
    print("=" * 70)


if __name__ == "__main__":
    success = verify_build()
    exit(0 if success else 1)
