"""
Unity UI Intelligence - Main Engine
Module #170

Orchestrates all UI systems and provides unified API
"""

import sys
import os

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from generators.ui_management import UIManagementGenerator
from generators.hud_systems import HUDSystemsGenerator
from generators.dialogue_systems import DialogueSystemsGenerator
from generators.inventory_systems import InventorySystemsGenerator


class UnityUIEngine:
    """Main engine for Unity UI Intelligence"""
    
    def __init__(self):
        self.ui_management_gen = UIManagementGenerator()
        self.hud_gen = HUDSystemsGenerator()
        self.dialogue_gen = DialogueSystemsGenerator()
        self.inventory_gen = InventorySystemsGenerator()
    
    def generate_all_systems(self) -> dict:
        """Generate all Unity UI systems"""
        
        systems = {}
        
        print("Generating Unity UI Systems...")
        print("=" * 60)
        
        # UI Management
        print("\n[1/4] UI Management & Menu Systems...")
        ui_mgmt = self.ui_management_gen.generate_all_ui_management_systems()
        systems.update(ui_mgmt)
        print(f"  ✓ Generated {len(ui_mgmt)} UI management systems")
        
        # HUD Systems
        print("\n[2/4] HUD & Health Bar Systems...")
        hud = self.hud_gen.generate_all_hud_systems()
        systems.update(hud)
        print(f"  ✓ Generated {len(hud)} HUD systems")
        
        # Dialogue Systems
        print("\n[3/4] Dialogue & Notification Systems...")
        dialogue = self.dialogue_gen.generate_all_dialogue_systems()
        systems.update(dialogue)
        print(f"  ✓ Generated {len(dialogue)} dialogue systems")
        
        # Inventory Systems
        print("\n[4/4] Inventory & Tooltip Systems...")
        inventory = self.inventory_gen.generate_all_inventory_systems()
        systems.update(inventory)
        print(f"  ✓ Generated {len(inventory)} inventory systems")
        
        print("\n" + "=" * 60)
        print(f"Total Systems Generated: {len(systems)}")
        print("=" * 60)
        
        return systems
    
    def get_system_summary(self) -> dict:
        """Get summary of all systems"""
        
        return {
            "module": "unity_ui",
            "version": "1.0.0",
            "total_systems": 13,
            "categories": {
                "UI Management": {
                    "count": 3,
                    "systems": [
                        "UIManager - Screen stack management",
                        "UIScreen - Base screen with transitions",
                        "MenuSystem - Menu navigation"
                    ]
                },
                "HUD Systems": {
                    "count": 4,
                    "systems": [
                        "HealthBar - Health bar with animations",
                        "ProgressBar - Generic progress bar",
                        "DamageNumbers - Floating damage numbers",
                        "Minimap - Minimap system"
                    ]
                },
                "Dialogue Systems": {
                    "count": 3,
                    "systems": [
                        "DialogueSystem - Dialogue with typewriter",
                        "NotificationManager - Toast notifications",
                        "TutorialPopup - Tutorial popup system"
                    ]
                },
                "Inventory Systems": {
                    "count": 3,
                    "systems": [
                        "InventoryUI - Inventory grid system",
                        "ItemSlot - Drag & drop item slots",
                        "TooltipManager - Mouse-following tooltips"
                    ]
                }
            }
        }


def main():
    """Generate all Unity UI systems"""
    
    engine = UnityUIEngine()
    
    # Generate all systems
    systems = engine.generate_all_systems()
    
    # Print summary
    summary = engine.get_system_summary()
    print(f"\n\nModule: {summary['module']}")
    print(f"Version: {summary['version']}")
    print(f"Total Systems: {summary['total_systems']}")
    print("\nCategories:")
    for category, info in summary['categories'].items():
        print(f"\n  {category} ({info['count']} systems):")
        for system in info['systems']:
            print(f"    • {system}")
    
    return systems


if __name__ == "__main__":
    main()
