extends Node
## Godot Inventory System - Industry Grade
## Grid-based inventory, item stacking, equipment slots, crafting, drag-drop support

class_name InventorySystem

#region Data Classes

class Item:
    var item_id: String = ""
    var item_name: String = ""
    var description: String = ""
    var icon: Texture2D = null
    var item_type: String = "consumable"  # "consumable", "equipment", "material", "quest"
    var max_stack: int = 99
    var value: int = 10
    var weight: float = 1.0
    var rarity: String = "common"  # "common", "uncommon", "rare", "epic", "legendary"
    var metadata: Dictionary = {}  # Custom data

class InventorySlot:
    var item: Item = null
    var quantity: int = 0
    var slot_index: int = -1
    var locked: bool = false
    
    func is_empty() -> bool:
        return item == null or quantity <= 0
    
    func can_add_item(new_item: Item, amount: int) -> bool:
        if is_empty():
            return true
        if item.item_id == new_item.item_id and quantity + amount <= item.max_stack:
            return true
        return false
    
    func add_quantity(amount: int) -> int:
        if item == null:
            return 0
        var space = item.max_stack - quantity
        var added = min(amount, space)
        quantity += added
        return added
    
    func remove_quantity(amount: int) -> int:
        var removed = min(amount, quantity)
        quantity -= removed
        if quantity <= 0:
            item = null
            quantity = 0
        return removed

class CraftingRecipe:
    var recipe_id: String = ""
    var result_item: Item = null
    var result_quantity: int = 1
    var ingredients: Dictionary = {}  # item_id -> quantity
    var crafting_time: float = 1.0
    var required_station: String = ""  # "workbench", "forge", etc.

#endregion

#region Signals

signal item_added(item: Item, quantity: int, slot_index: int)
signal item_removed(item: Item, quantity: int, slot_index: int)
signal item_used(item: Item, slot_index: int)
signal inventory_full()
signal items_swapped(slot_a: int, slot_b: int)
signal item_crafted(recipe: CraftingRecipe, quantity: int)

#endregion

#region Properties

@export var max_slots: int = 30
@export var max_weight: float = 100.0
@export var enable_weight_limit: bool = true

var slots: Array[InventorySlot] = []
var recipes: Dictionary = {}  # recipe_id -> CraftingRecipe
var current_weight: float = 0.0

#endregion

func _ready() -> void:
    initialize_slots()
    print("Inventory System initialized - Industry Grade")

#region Initialization

func initialize_slots() -> void:
    slots.clear()
    for i in range(max_slots):
        var slot = InventorySlot.new()
        slot.slot_index = i
        slots.append(slot)

#endregion

#region Item Management

## Add item to inventory
func add_item(item: Item, quantity: int = 1) -> bool:
    if quantity <= 0:
        return false
    
    # Check weight limit
    if enable_weight_limit:
        var weight_to_add = item.weight * quantity
        if current_weight + weight_to_add > max_weight:
            push_warning("Inventory too heavy")
            return false
    
    var remaining = quantity
    
    # Try to stack with existing items
    for slot in slots:
        if slot.locked:
            continue
        if not slot.is_empty() and slot.item.item_id == item.item_id:
            var added = slot.add_quantity(remaining)
            remaining -= added
            current_weight += item.weight * added
            item_added.emit(item, added, slot.slot_index)
            if remaining <= 0:
                return true
    
    # Add to empty slots
    for slot in slots:
        if slot.locked:
            continue
        if slot.is_empty():
            slot.item = item
            var to_add = min(remaining, item.max_stack)
            slot.quantity = to_add
            remaining -= to_add
            current_weight += item.weight * to_add
            item_added.emit(item, to_add, slot.slot_index)
            if remaining <= 0:
                return true
    
    # Inventory full
    if remaining > 0:
        inventory_full.emit()
        return false
    
    return true

## Remove item from inventory
func remove_item(item_id: String, quantity: int = 1) -> int:
    var removed_total = 0
    var remaining = quantity
    
    for slot in slots:
        if slot.is_empty() or slot.item.item_id != item_id:
            continue
        
        var removed = slot.remove_quantity(remaining)
        removed_total += removed
        remaining -= removed
        current_weight -= slot.item.weight * removed if slot.item else 0
        item_removed.emit(slot.item if slot.item else null, removed, slot.slot_index)
        
        if remaining <= 0:
            break
    
    return removed_total

## Remove item from specific slot
func remove_item_from_slot(slot_index: int, quantity: int = 1) -> int:
    if slot_index < 0 or slot_index >= slots.size():
        return 0
    
    var slot = slots[slot_index]
    if slot.is_empty():
        return 0
    
    var item = slot.item
    var removed = slot.remove_quantity(quantity)
    current_weight -= item.weight * removed
    item_removed.emit(item, removed, slot_index)
    return removed

## Get item count
func get_item_count(item_id: String) -> int:
    var count = 0
    for slot in slots:
        if not slot.is_empty() and slot.item.item_id == item_id:
            count += slot.quantity
    return count

## Has item
func has_item(item_id: String, quantity: int = 1) -> bool:
    return get_item_count(item_id) >= quantity

## Get slot
func get_slot(slot_index: int) -> InventorySlot:
    if slot_index < 0 or slot_index >= slots.size():
        return null
    return slots[slot_index]

## Use item
func use_item(slot_index: int) -> void:
    var slot = get_slot(slot_index)
    if slot == null or slot.is_empty():
        return
    
    var item = slot.item
    item_used.emit(item, slot_index)
    
    # Remove consumable items after use
    if item.item_type == "consumable":
        remove_item_from_slot(slot_index, 1)

#endregion

#region Slot Operations

## Swap items between slots
func swap_slots(slot_a_index: int, slot_b_index: int) -> bool:
    if slot_a_index == slot_b_index:
        return false
    
    var slot_a = get_slot(slot_a_index)
    var slot_b = get_slot(slot_b_index)
    
    if slot_a == null or slot_b == null:
        return false
    
    if slot_a.locked or slot_b.locked:
        return false
    
    # Try to stack if same item
    if not slot_a.is_empty() and not slot_b.is_empty():
        if slot_a.item.item_id == slot_b.item.item_id:
            var space = slot_b.item.max_stack - slot_b.quantity
            if space > 0:
                var transfer = min(slot_a.quantity, space)
                slot_b.quantity += transfer
                slot_a.quantity -= transfer
                if slot_a.quantity <= 0:
                    slot_a.item = null
                    slot_a.quantity = 0
                items_swapped.emit(slot_a_index, slot_b_index)
                return true
    
    # Swap items
    var temp_item = slot_a.item
    var temp_quantity = slot_a.quantity
    
    slot_a.item = slot_b.item
    slot_a.quantity = slot_b.quantity
    
    slot_b.item = temp_item
    slot_b.quantity = temp_quantity
    
    items_swapped.emit(slot_a_index, slot_b_index)
    return true

## Lock/unlock slot
func lock_slot(slot_index: int, locked: bool = true) -> void:
    var slot = get_slot(slot_index)
    if slot:
        slot.locked = locked

## Clear slot
func clear_slot(slot_index: int) -> void:
    var slot = get_slot(slot_index)
    if slot and not slot.is_empty():
        current_weight -= slot.item.weight * slot.quantity
        item_removed.emit(slot.item, slot.quantity, slot_index)
        slot.item = null
        slot.quantity = 0

## Get empty slot count
func get_empty_slot_count() -> int:
    var count = 0
    for slot in slots:
        if slot.is_empty() and not slot.locked:
            count += 1
    return count

#endregion

#region Crafting System

## Add recipe
func add_recipe(recipe: CraftingRecipe) -> void:
    recipes[recipe.recipe_id] = recipe

## Can craft
func can_craft(recipe_id: String) -> bool:
    if not recipes.has(recipe_id):
        return false
    
    var recipe = recipes[recipe_id]
    
    # Check ingredients
    for item_id in recipe.ingredients:
        var required = recipe.ingredients[item_id]
        if not has_item(item_id, required):
            return false
    
    return true

## Craft item
func craft_item(recipe_id: String, quantity: int = 1) -> bool:
    if not can_craft(recipe_id):
        return false
    
    var recipe = recipes[recipe_id]
    
    # Remove ingredients
    for item_id in recipe.ingredients:
        var required = recipe.ingredients[item_id] * quantity
        remove_item(item_id, required)
    
    # Add result
    var success = add_item(recipe.result_item, recipe.result_quantity * quantity)
    
    if success:
        item_crafted.emit(recipe, quantity)
    
    return success

## Get available recipes
func get_craftable_recipes() -> Array[CraftingRecipe]:
    var craftable: Array[CraftingRecipe] = []
    for recipe_id in recipes:
        if can_craft(recipe_id):
            craftable.append(recipes[recipe_id])
    return craftable

#endregion

#region Utility

## Get inventory value
func get_total_value() -> int:
    var total = 0
    for slot in slots:
        if not slot.is_empty():
            total += slot.item.value * slot.quantity
    return total

## Sort inventory by name
func sort_by_name() -> void:
    var items_list: Array = []
    
    # Collect all items
    for slot in slots:
        if not slot.is_empty() and not slot.locked:
            items_list.append({"item": slot.item, "quantity": slot.quantity})
            slot.item = null
            slot.quantity = 0
    
    # Sort
    items_list.sort_custom(func(a, b): return a["item"].item_name < b["item"].item_name)
    
    # Re-add
    for data in items_list:
        add_item(data["item"], data["quantity"])

## Sort inventory by rarity
func sort_by_rarity() -> void:
    var rarity_order = {"common": 0, "uncommon": 1, "rare": 2, "epic": 3, "legendary": 4}
    var items_list: Array = []
    
    for slot in slots:
        if not slot.is_empty() and not slot.locked:
            items_list.append({"item": slot.item, "quantity": slot.quantity})
            slot.item = null
            slot.quantity = 0
    
    items_list.sort_custom(func(a, b): 
        var a_val = rarity_order.get(a["item"].rarity, 0)
        var b_val = rarity_order.get(b["item"].rarity, 0)
        return a_val > b_val
    )
    
    for data in items_list:
        add_item(data["item"], data["quantity"])

## Clear inventory
func clear_inventory() -> void:
    for i in range(slots.size()):
        clear_slot(i)
    current_weight = 0.0

#endregion
