extends Node
## Godot Quest System - Industry Grade
## Quest management, objectives, tracking, rewards, prerequisites, quest chains

class_name QuestSystem

#region Data Classes

class Quest:
    var quest_id: String = ""
    var quest_name: String = ""
    var description: String = ""
    var quest_type: String = "main"  # "main", "side", "daily", "repeatable"
    var objectives: Array[QuestObjective] = []
    var rewards: QuestRewards = QuestRewards.new()
    var prerequisites: Array[String] = []  # Required quest IDs
    var level_requirement: int = 1
    var state: String = "locked"  # "locked", "available", "active", "completed", "failed"
    var is_tracked: bool = false
    var time_limit: float = 0.0  # 0 = no limit (in seconds)
    var time_remaining: float = 0.0
    var metadata: Dictionary = {}
    
    func is_available() -> bool:
        return state == "available" or state == "active"
    
    func is_complete() -> bool:
        for objective in objectives:
            if not objective.is_complete():
                return false
        return true
    
    func get_completion_percentage() -> float:
        if objectives.is_empty():
            return 0.0
        var completed = 0
        for objective in objectives:
            if objective.is_complete():
                completed += 1
        return (completed / float(objectives.size())) * 100.0
    
    func get_active_objectives() -> Array[QuestObjective]:
        var active: Array[QuestObjective] = []
        for objective in objectives:
            if not objective.is_complete() and not objective.is_hidden:
                active.append(objective)
        return active

class QuestObjective:
    var objective_id: String = ""
    var description: String = ""
    var objective_type: String = "collect"  # "collect", "kill", "talk", "reach", "custom"
    var target: String = ""  # Item ID, NPC ID, location name, etc.
    var current_amount: int = 0
    var required_amount: int = 1
    var is_optional: bool = false
    var is_hidden: bool = false  # Hidden until previous objectives complete
    var is_completed: bool = false
    
    func is_complete() -> bool:
        return is_completed or (current_amount >= required_amount)
    
    func update_progress(amount: int) -> void:
        current_amount = min(current_amount + amount, required_amount)
        if is_complete():
            is_completed = true
    
    func get_progress_text() -> String:
        if objective_type == "custom":
            return description
        return description + " (%d/%d)" % [current_amount, required_amount]

class QuestRewards:
    var experience: int = 0
    var gold: int = 0
    var items: Dictionary = {}  # item_id -> quantity
    var reputation: Dictionary = {}  # faction_id -> amount
    var unlocks: Array[String] = []  # Unlock IDs (skills, areas, etc.)

#endregion

#region Signals

signal quest_unlocked(quest: Quest)
signal quest_started(quest: Quest)
signal quest_completed(quest: Quest)
signal quest_failed(quest: Quest)
signal quest_abandoned(quest: Quest)
signal objective_updated(quest: Quest, objective: QuestObjective)
signal objective_completed(quest: Quest, objective: QuestObjective)
signal quest_tracked(quest: Quest)
signal quest_untracked(quest: Quest)

#endregion

#region Properties

@export var max_active_quests: int = 10
@export var enable_quest_log: bool = true

var quests: Dictionary = {}  # quest_id -> Quest
var active_quests: Array[Quest] = []
var completed_quests: Array[Quest] = []
var failed_quests: Array[Quest] = []
var tracked_quest: Quest = null

#endregion

func _ready() -> void:
    print("Quest System initialized - Industry Grade")

func _process(delta: float) -> void:
    # Update timed quests
    for quest in active_quests:
        if quest.time_limit > 0:
            quest.time_remaining -= delta
            if quest.time_remaining <= 0:
                fail_quest(quest.quest_id)

#region Quest Management

## Register quest
func register_quest(quest: Quest) -> void:
    quests[quest.quest_id] = quest
    check_quest_prerequisites(quest)

## Check if quest can be unlocked
func check_quest_prerequisites(quest: Quest) -> void:
    if quest.state != "locked":
        return
    
    # Check level requirement
    # Override with actual player level check in game code
    
    # Check prerequisite quests
    for prereq_id in quest.prerequisites:
        if not is_quest_completed(prereq_id):
            return
    
    # All prerequisites met
    unlock_quest(quest.quest_id)

## Unlock quest
func unlock_quest(quest_id: String) -> bool:
    var quest = get_quest(quest_id)
    if quest == null or quest.state != "locked":
        return false
    
    quest.state = "available"
    quest_unlocked.emit(quest)
    return true

## Start quest
func start_quest(quest_id: String) -> bool:
    var quest = get_quest(quest_id)
    if quest == null or quest.state != "available":
        return false
    
    if active_quests.size() >= max_active_quests:
        push_warning("Maximum active quests reached")
        return false
    
    quest.state = "active"
    active_quests.append(quest)
    
    # Set up time limit
    if quest.time_limit > 0:
        quest.time_remaining = quest.time_limit
    
    quest_started.emit(quest)
    
    # Auto-track if no quest is tracked
    if tracked_quest == null:
        track_quest(quest_id)
    
    return true

## Complete quest
func complete_quest(quest_id: String) -> bool:
    var quest = get_quest(quest_id)
    if quest == null or quest.state != "active":
        return false
    
    if not quest.is_complete():
        push_warning("Quest objectives not complete")
        return false
    
    quest.state = "completed"
    active_quests.erase(quest)
    completed_quests.append(quest)
    
    if tracked_quest == quest:
        tracked_quest = null
    
    quest_completed.emit(quest)
    
    # Grant rewards (emit signal for game systems to handle)
    # Override in game code to actually grant rewards
    
    # Check if this unlocks other quests
    check_unlocked_quests()
    
    return true

## Fail quest
func fail_quest(quest_id: String) -> bool:
    var quest = get_quest(quest_id)
    if quest == null or quest.state != "active":
        return false
    
    quest.state = "failed"
    active_quests.erase(quest)
    failed_quests.append(quest)
    
    if tracked_quest == quest:
        tracked_quest = null
    
    quest_failed.emit(quest)
    return true

## Abandon quest
func abandon_quest(quest_id: String) -> bool:
    var quest = get_quest(quest_id)
    if quest == null or quest.state != "active":
        return false
    
    quest.state = "available"
    active_quests.erase(quest)
    
    if tracked_quest == quest:
        tracked_quest = null
    
    # Reset objectives
    for objective in quest.objectives:
        objective.current_amount = 0
        objective.is_completed = false
    
    quest_abandoned.emit(quest)
    return true

## Check for newly unlocked quests
func check_unlocked_quests() -> void:
    for quest_id in quests:
        check_quest_prerequisites(quests[quest_id])

#endregion

#region Objective Management

## Update objective progress
func update_objective(quest_id: String, objective_id: String, amount: int = 1) -> bool:
    var quest = get_quest(quest_id)
    if quest == null or quest.state != "active":
        return false
    
    var objective = get_objective(quest, objective_id)
    if objective == null or objective.is_complete():
        return false
    
    objective.update_progress(amount)
    objective_updated.emit(quest, objective)
    
    if objective.is_complete():
        objective_completed.emit(quest, objective)
        
        # Check if quest is complete
        if quest.is_complete():
            complete_quest(quest_id)
    
    return true

## Update objective by type and target
func update_objective_by_target(objective_type: String, target: String, amount: int = 1) -> void:
    for quest in active_quests:
        for objective in quest.objectives:
            if objective.objective_type == objective_type and objective.target == target:
                update_objective(quest.quest_id, objective.objective_id, amount)

## Get objective
func get_objective(quest: Quest, objective_id: String) -> QuestObjective:
    for objective in quest.objectives:
        if objective.objective_id == objective_id:
            return objective
    return null

#endregion

#region Tracking

## Track quest
func track_quest(quest_id: String) -> bool:
    var quest = get_quest(quest_id)
    if quest == null or quest.state != "active":
        return false
    
    if tracked_quest:
        tracked_quest.is_tracked = false
        quest_untracked.emit(tracked_quest)
    
    tracked_quest = quest
    quest.is_tracked = true
    quest_tracked.emit(quest)
    return true

## Untrack quest
func untrack_quest() -> void:
    if tracked_quest:
        tracked_quest.is_tracked = false
        quest_untracked.emit(tracked_quest)
        tracked_quest = null

## Get tracked quest
func get_tracked_quest() -> Quest:
    return tracked_quest

#endregion

#region Query

## Get quest
func get_quest(quest_id: String) -> Quest:
    return quests.get(quest_id, null)

## Is quest completed
func is_quest_completed(quest_id: String) -> bool:
    var quest = get_quest(quest_id)
    return quest != null and quest.state == "completed"

## Is quest active
func is_quest_active(quest_id: String) -> bool:
    var quest = get_quest(quest_id)
    return quest != null and quest.state == "active"

## Get active quests
func get_active_quests() -> Array[Quest]:
    return active_quests.duplicate()

## Get available quests
func get_available_quests() -> Array[Quest]:
    var available: Array[Quest] = []
    for quest_id in quests:
        var quest = quests[quest_id]
        if quest.state == "available":
            available.append(quest)
    return available

## Get completed quests
func get_completed_quests() -> Array[Quest]:
    return completed_quests.duplicate()

## Get quests by type
func get_quests_by_type(quest_type: String) -> Array[Quest]:
    var filtered: Array[Quest] = []
    for quest_id in quests:
        var quest = quests[quest_id]
        if quest.quest_type == quest_type:
            filtered.append(quest)
    return filtered

#endregion

#region Quest Builder Helpers

## Create simple quest
static func create_quest(quest_id: String, name: String, description: String) -> Quest:
    var quest = Quest.new()
    quest.quest_id = quest_id
    quest.quest_name = name
    quest.description = description
    quest.state = "locked"
    return quest

## Add objective to quest
static func add_objective(quest: Quest, obj_id: String, description: String, obj_type: String, target: String, required: int) -> QuestObjective:
    var objective = QuestObjective.new()
    objective.objective_id = obj_id
    objective.description = description
    objective.objective_type = obj_type
    objective.target = target
    objective.required_amount = required
    quest.objectives.append(objective)
    return objective

## Set quest rewards
static func set_rewards(quest: Quest, exp: int = 0, gold: int = 0, items: Dictionary = {}) -> void:
    quest.rewards.experience = exp
    quest.rewards.gold = gold
    quest.rewards.items = items

#endregion
