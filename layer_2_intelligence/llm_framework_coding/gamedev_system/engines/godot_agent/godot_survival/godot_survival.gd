extends Node
## Godot Survival System - Industry Grade
## Survival mechanics - hunger, thirst, temperature, crafting, building, resource gathering

class_name SurvivalSystem

#region Data Classes

class SurvivalStats:
    var max_health: float = 100.0
    var current_health: float = 100.0
    var max_hunger: float = 100.0
    var current_hunger: float = 100.0
    var max_thirst: float = 100.0
    var current_thirst: float = 100.0
    var max_stamina: float = 100.0
    var current_stamina: float = 100.0
    var body_temperature: float = 37.0  # Celsius
    
    # Decay rates (per second)
    var hunger_decay_rate: float = 0.5
    var thirst_decay_rate: float = 0.7
    var stamina_regen_rate: float = 5.0
    
    # Thresholds
    var hunger_damage_threshold: float = 20.0
    var thirst_damage_threshold: float = 15.0
    var cold_damage_threshold: float = 30.0
    var heat_damage_threshold: float = 42.0
    
    func is_starving() -> bool:
        return current_hunger < hunger_damage_threshold
    
    func is_dehydrated() -> bool:
        return current_thirst < thirst_damage_threshold
    
    func is_too_cold() -> bool:
        return body_temperature < cold_damage_threshold
    
    func is_too_hot() -> bool:
        return body_temperature > heat_damage_threshold

class CraftingRecipe:
    var recipe_id: String = ""
    var result_item: String = ""
    var result_quantity: int = 1
    var ingredients: Dictionary = {}  # item_id -> quantity
    var required_station: String = ""  # "", "workbench", "furnace", "anvil"
    var crafting_time: float = 2.0
    var skill_requirement: int = 0

class BuildingBlueprint:
    var blueprint_id: String = ""
    var building_name: String = ""
    var building_type: String = "structure"  # "structure", "crafting", "storage", "defense"
    var materials: Dictionary = {}  # item_id -> quantity
    var build_time: float = 5.0
    var health: float = 200.0
    var provides_shelter: bool = false
    var temperature_bonus: float = 0.0

class GatherableResource:
    var resource_id: String = ""
    var resource_name: String = ""
    var resource_type: String = "wood"  # "wood", "stone", "ore", "plant", "animal"
    var yield_items: Dictionary = {}  # item_id -> quantity
    var gather_time: float = 3.0
    var required_tool: String = ""  # "", "axe", "pickaxe", "knife"
    var respawn_time: float = 60.0
    var current_health: float = 100.0
    var max_health: float = 100.0
    
    func is_depleted() -> bool:
        return current_health <= 0

#endregion

#region Signals

signal health_changed(current: float, max: float)
signal hunger_changed(current: float, max: float)
signal thirst_changed(current: float, max: float)
signal stamina_changed(current: float, max: float)
signal temperature_changed(temperature: float)
signal player_died(cause: String)
signal item_crafted(recipe: CraftingRecipe)
signal building_placed(blueprint: BuildingBlueprint, position: Vector3)
signal resource_gathered(resource: GatherableResource, items: Dictionary)
signal status_effect_applied(effect_name: String)

#endregion

#region Properties

@export var enable_hunger: bool = true
@export var enable_thirst: bool = true
@export var enable_temperature: bool = true
@export var enable_stamina: bool = true
@export var survival_damage_per_second: float = 2.0
@export var temperature_change_rate: float = 1.0

var player_stats: SurvivalStats = SurvivalStats.new()
var crafting_recipes: Dictionary = {}  # recipe_id -> CraftingRecipe
var building_blueprints: Dictionary = {}  # blueprint_id -> BuildingBlueprint
var placed_buildings: Array[Dictionary] = []  # [{blueprint, position, health}]
var gatherable_resources: Array[GatherableResource] = []

var current_environment_temp: float = 20.0  # Ambient temperature
var is_sheltered: bool = false
var current_biome: String = "temperate"

#endregion

func _ready() -> void:
    initialize_recipes()
    initialize_blueprints()
    print("Survival System initialized - Industry Grade")

func _process(delta: float) -> void:
    update_survival_stats(delta)
    update_temperature(delta)
    check_survival_damage(delta)
    update_resources(delta)

#region Survival Stats

func update_survival_stats(delta: float) -> void:
    # Hunger decay
    if enable_hunger:
        player_stats.current_hunger = max(0, player_stats.current_hunger - player_stats.hunger_decay_rate * delta)
        hunger_changed.emit(player_stats.current_hunger, player_stats.max_hunger)
    
    # Thirst decay
    if enable_thirst:
        player_stats.current_thirst = max(0, player_stats.current_thirst - player_stats.thirst_decay_rate * delta)
        thirst_changed.emit(player_stats.current_thirst, player_stats.max_thirst)
    
    # Stamina regeneration
    if enable_stamina and player_stats.current_stamina < player_stats.max_stamina:
        player_stats.current_stamina = min(player_stats.max_stamina, 
            player_stats.current_stamina + player_stats.stamina_regen_rate * delta)
        stamina_changed.emit(player_stats.current_stamina, player_stats.max_stamina)

func update_temperature(delta: float) -> void:
    if not enable_temperature:
        return
    
    var target_temp = current_environment_temp
    
    # Shelter provides temperature protection
    if is_sheltered:
        target_temp = lerp(target_temp, 20.0, 0.5)  # Move towards comfortable temp
    
    # Gradually adjust body temperature
    var temp_diff = target_temp - player_stats.body_temperature
    player_stats.body_temperature += temp_diff * temperature_change_rate * delta
    
    temperature_changed.emit(player_stats.body_temperature)

func check_survival_damage(delta: float) -> void:
    var damage = 0.0
    var cause = ""
    
    # Starvation damage
    if enable_hunger and player_stats.is_starving():
        damage += survival_damage_per_second * delta
        cause = "starvation"
    
    # Dehydration damage
    if enable_thirst and player_stats.is_dehydrated():
        damage += survival_damage_per_second * delta
        cause = "dehydration"
    
    # Temperature damage
    if enable_temperature:
        if player_stats.is_too_cold():
            damage += survival_damage_per_second * delta
            cause = "hypothermia"
        elif player_stats.is_too_hot():
            damage += survival_damage_per_second * delta
            cause = "hyperthermia"
    
    if damage > 0:
        take_damage(damage, cause)

func take_damage(amount: float, cause: String = "") -> void:
    player_stats.current_health = max(0, player_stats.current_health - amount)
    health_changed.emit(player_stats.current_health, player_stats.max_health)
    
    if player_stats.current_health <= 0:
        player_died.emit(cause)

#endregion

#region Consumption

func eat_food(hunger_restore: float, health_restore: float = 0.0) -> void:
    player_stats.current_hunger = min(player_stats.max_hunger, 
        player_stats.current_hunger + hunger_restore)
    hunger_changed.emit(player_stats.current_hunger, player_stats.max_hunger)
    
    if health_restore > 0:
        heal(health_restore)

func drink_water(thirst_restore: float) -> void:
    player_stats.current_thirst = min(player_stats.max_thirst, 
        player_stats.current_thirst + thirst_restore)
    thirst_changed.emit(player_stats.current_thirst, player_stats.max_thirst)

func heal(amount: float) -> void:
    player_stats.current_health = min(player_stats.max_health, 
        player_stats.current_health + amount)
    health_changed.emit(player_stats.current_health, player_stats.max_health)

func use_stamina(amount: float) -> bool:
    if player_stats.current_stamina >= amount:
        player_stats.current_stamina -= amount
        stamina_changed.emit(player_stats.current_stamina, player_stats.max_stamina)
        return true
    return false

#endregion

#region Crafting System

func initialize_recipes() -> void:
    # Campfire
    var campfire = CraftingRecipe.new()
    campfire.recipe_id = "campfire"
    campfire.result_item = "campfire"
    campfire.ingredients = {"wood": 5, "stone": 3}
    campfire.crafting_time = 3.0
    crafting_recipes["campfire"] = campfire
    
    # Wooden Tools
    var axe = CraftingRecipe.new()
    axe.recipe_id = "wooden_axe"
    axe.result_item = "wooden_axe"
    axe.ingredients = {"wood": 3, "plant_fiber": 2}
    axe.crafting_time = 2.0
    crafting_recipes["wooden_axe"] = axe
    
    # Cooked Meat
    var meat = CraftingRecipe.new()
    meat.recipe_id = "cooked_meat"
    meat.result_item = "cooked_meat"
    meat.ingredients = {"raw_meat": 1}
    meat.required_station = "campfire"
    meat.crafting_time = 5.0
    crafting_recipes["cooked_meat"] = meat

func can_craft(recipe_id: String, inventory: Dictionary) -> bool:
    if not crafting_recipes.has(recipe_id):
        return false
    
    var recipe = crafting_recipes[recipe_id]
    
    # Check ingredients
    for ingredient in recipe.ingredients:
        var required = recipe.ingredients[ingredient]
        var available = inventory.get(ingredient, 0)
        if available < required:
            return false
    
    return true

func craft_item(recipe_id: String, inventory: Dictionary) -> bool:
    if not can_craft(recipe_id, inventory):
        return false
    
    var recipe = crafting_recipes[recipe_id]
    
    # Remove ingredients
    for ingredient in recipe.ingredients:
        inventory[ingredient] -= recipe.ingredients[ingredient]
    
    # Add result
    if not inventory.has(recipe.result_item):
        inventory[recipe.result_item] = 0
    inventory[recipe.result_item] += recipe.result_quantity
    
    item_crafted.emit(recipe)
    return true

#endregion

#region Building System

func initialize_blueprints() -> void:
    # Small Shelter
    var shelter = BuildingBlueprint.new()
    shelter.blueprint_id = "small_shelter"
    shelter.building_name = "Small Shelter"
    shelter.building_type = "structure"
    shelter.materials = {"wood": 20, "plant_fiber": 10}
    shelter.build_time = 10.0
    shelter.health = 200.0
    shelter.provides_shelter = true
    shelter.temperature_bonus = 5.0
    building_blueprints["small_shelter"] = shelter
    
    # Workbench
    var workbench = BuildingBlueprint.new()
    workbench.blueprint_id = "workbench"
    workbench.building_name = "Workbench"
    workbench.building_type = "crafting"
    workbench.materials = {"wood": 10, "stone": 5}
    workbench.build_time = 5.0
    workbench.health = 100.0
    building_blueprints["workbench"] = workbench
    
    # Storage Box
    var storage = BuildingBlueprint.new()
    storage.blueprint_id = "storage_box"
    storage.building_name = "Storage Box"
    storage.building_type = "storage"
    storage.materials = {"wood": 15}
    storage.build_time = 3.0
    storage.health = 150.0
    building_blueprints["storage_box"] = storage

func can_build(blueprint_id: String, inventory: Dictionary) -> bool:
    if not building_blueprints.has(blueprint_id):
        return false
    
    var blueprint = building_blueprints[blueprint_id]
    
    for material in blueprint.materials:
        var required = blueprint.materials[material]
        var available = inventory.get(material, 0)
        if available < required:
            return false
    
    return true

func place_building(blueprint_id: String, position: Vector3, inventory: Dictionary) -> bool:
    if not can_build(blueprint_id, inventory):
        return false
    
    var blueprint = building_blueprints[blueprint_id]
    
    # Remove materials
    for material in blueprint.materials:
        inventory[material] -= blueprint.materials[material]
    
    # Place building
    var building_data = {
        "blueprint": blueprint,
        "position": position,
        "current_health": blueprint.health,
        "max_health": blueprint.health
    }
    placed_buildings.append(building_data)
    
    building_placed.emit(blueprint, position)
    return true

func check_shelter_coverage(player_position: Vector3) -> void:
    var was_sheltered = is_sheltered
    is_sheltered = false
    
    for building_data in placed_buildings:
        var blueprint = building_data["blueprint"]
        if blueprint.provides_shelter:
            var building_pos = building_data["position"]
            var distance = player_position.distance_to(building_pos)
            if distance < 5.0:  # Shelter radius
                is_sheltered = true
                break
    
    if was_sheltered != is_sheltered and enable_temperature:
        status_effect_applied.emit("shelter" if is_sheltered else "exposed")

#endregion

#region Resource Gathering

func gather_resource(resource: GatherableResource, damage: float) -> Dictionary:
    resource.current_health -= damage
    
    if resource.is_depleted():
        var items = resource.yield_items.duplicate()
        gatherable_resources.erase(resource)
        resource_gathered.emit(resource, items)
        return items
    
    return {}

func update_resources(delta: float) -> void:
    # Respawn depleted resources
    for resource in gatherable_resources:
        if resource.is_depleted() and resource.respawn_time > 0:
            # Handle respawn logic here
            pass

func add_gatherable_resource(resource: GatherableResource) -> void:
    gatherable_resources.append(resource)

#endregion

#region Environment

func set_environment_temperature(temperature: float) -> void:
    current_environment_temp = temperature

func set_biome(biome: String) -> void:
    current_biome = biome
    
    # Adjust environment based on biome
    match biome:
        "arctic":
            current_environment_temp = -10.0
            player_stats.hunger_decay_rate = 0.7
        "desert":
            current_environment_temp = 40.0
            player_stats.thirst_decay_rate = 1.2
        "tropical":
            current_environment_temp = 30.0
            player_stats.thirst_decay_rate = 0.9
        "temperate":
            current_environment_temp = 20.0
            player_stats.hunger_decay_rate = 0.5
            player_stats.thirst_decay_rate = 0.7

#endregion

#region Query

func get_survival_percentage() -> float:
    var total = 0.0
    var count = 0
    
    if enable_hunger:
        total += (player_stats.current_hunger / player_stats.max_hunger) * 100.0
        count += 1
    
    if enable_thirst:
        total += (player_stats.current_thirst / player_stats.max_thirst) * 100.0
        count += 1
    
    if count > 0:
        return total / count
    
    return 100.0

func is_critical_condition() -> bool:
    return player_stats.is_starving() or player_stats.is_dehydrated() \
        or player_stats.is_too_cold() or player_stats.is_too_hot()

#endregion
