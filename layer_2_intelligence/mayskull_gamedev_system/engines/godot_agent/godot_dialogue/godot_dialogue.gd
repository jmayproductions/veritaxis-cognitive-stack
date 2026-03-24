extends Node
## Godot Dialogue System - Industry Grade
## Branching conversations, choice system, character portraits, typing effects, conditions

class_name DialogueSystem

#region Data Classes

class DialogueNode:
    var node_id: String = ""
    var speaker: String = ""
    var text: String = ""
    var portrait: Texture2D = null
    var emotion: String = "neutral"  # "neutral", "happy", "sad", "angry", "surprised"
    var choices: Array[DialogueChoice] = []
    var next_node_id: String = ""  # Auto-advance if no choices
    var conditions: Array[DialogueCondition] = []
    var events: Array[String] = []  # Events to trigger: ["give_item:sword", "set_flag:quest_complete"]
    var typing_speed: float = 0.05  # Seconds per character
    
    func has_choices() -> bool:
        return choices.size() > 0
    
    func get_available_choices() -> Array[DialogueChoice]:
        var available: Array[DialogueChoice] = []
        for choice in choices:
            if choice.is_available():
                available.append(choice)
        return available

class DialogueChoice:
    var choice_text: String = ""
    var next_node_id: String = ""
    var conditions: Array[DialogueCondition] = []
    
    func is_available() -> bool:
        for condition in conditions:
            if not condition.evaluate():
                return false
        return true

class DialogueCondition:
    var condition_type: String = "flag"  # "flag", "item", "stat", "custom"
    var key: String = ""
    var operator: String = "=="  # "==", "!=", ">", "<", ">=", "<="
    var value: Variant = null
    var custom_check: Callable = func(): return true
    
    func evaluate() -> bool:
        if condition_type == "custom":
            return custom_check.call()
        
        # Override in game code to check actual game state
        return true

class Conversation:
    var conversation_id: String = ""
    var title: String = ""
    var nodes: Dictionary = {}  # node_id -> DialogueNode
    var starting_node_id: String = ""
    var current_node_id: String = ""
    
    func get_current_node() -> DialogueNode:
        if nodes.has(current_node_id):
            return nodes[current_node_id]
        return null
    
    func start() -> DialogueNode:
        current_node_id = starting_node_id
        return get_current_node()
    
    func advance_to(node_id: String) -> DialogueNode:
        current_node_id = node_id
        return get_current_node()
    
    func is_complete() -> bool:
        var node = get_current_node()
        return node == null or (node.next_node_id == "" and not node.has_choices())

#endregion

#region Signals

signal conversation_started(conversation: Conversation)
signal conversation_ended(conversation: Conversation)
signal dialogue_line_started(node: DialogueNode)
signal dialogue_line_completed(node: DialogueNode)
signal dialogue_choices_presented(choices: Array)
signal dialogue_choice_selected(choice: DialogueChoice)
signal dialogue_event_triggered(event_name: String, event_data: String)
signal character_changed(speaker: String, portrait: Texture2D, emotion: String)

#endregion

#region Properties

@export var auto_advance_delay: float = 0.5  # Delay before auto-advancing
@export var enable_typing_effect: bool = true
@export var default_typing_speed: float = 0.05

var conversations: Dictionary = {}  # conversation_id -> Conversation
var current_conversation: Conversation = null
var is_active: bool = false
var is_typing: bool = false

# Game state (override these with actual game systems)
var dialogue_flags: Dictionary = {}
var dialogue_variables: Dictionary = {}

#endregion

func _ready() -> void:
    print("Dialogue System initialized - Industry Grade")

#region Conversation Management

## Load conversation
func load_conversation(conversation: Conversation) -> void:
    conversations[conversation.conversation_id] = conversation

## Start conversation
func start_conversation(conversation_id: String) -> bool:
    if not conversations.has(conversation_id):
        push_warning("Conversation not found: " + conversation_id)
        return false
    
    current_conversation = conversations[conversation_id]
    is_active = true
    
    var starting_node = current_conversation.start()
    if starting_node:
        conversation_started.emit(current_conversation)
        present_dialogue_node(starting_node)
        return true
    
    return false

## End conversation
func end_conversation() -> void:
    if current_conversation:
        conversation_ended.emit(current_conversation)
    
    current_conversation = null
    is_active = false
    is_typing = false

## Present dialogue node
func present_dialogue_node(node: DialogueNode) -> void:
    if node == null:
        end_conversation()
        return
    
    # Check conditions
    for condition in node.conditions:
        if not condition.evaluate():
            # Skip to next node
            if node.next_node_id != "":
                advance_to_node(node.next_node_id)
            else:
                end_conversation()
            return
    
    # Emit signals
    character_changed.emit(node.speaker, node.portrait, node.emotion)
    dialogue_line_started.emit(node)
    
    # Trigger events
    for event in node.events:
        trigger_dialogue_event(event)
    
    # Show text with typing effect
    if enable_typing_effect:
        is_typing = true
        await type_text(node.text, node.typing_speed if node.typing_speed > 0 else default_typing_speed)
        is_typing = false
    
    dialogue_line_completed.emit(node)
    
    # Present choices or auto-advance
    if node.has_choices():
        var available_choices = node.get_available_choices()
        dialogue_choices_presented.emit(available_choices)
    elif node.next_node_id != "":
        await get_tree().create_timer(auto_advance_delay).timeout
        advance_to_node(node.next_node_id)
    else:
        # End of conversation
        await get_tree().create_timer(auto_advance_delay).timeout
        end_conversation()

## Advance to next node
func advance_to_node(node_id: String) -> void:
    if current_conversation == null:
        return
    
    var node = current_conversation.advance_to(node_id)
    present_dialogue_node(node)

## Select choice
func select_choice(choice_index: int) -> void:
    if current_conversation == null:
        return
    
    var current_node = current_conversation.get_current_node()
    if current_node == null:
        return
    
    var available_choices = current_node.get_available_choices()
    if choice_index < 0 or choice_index >= available_choices.size():
        return
    
    var choice = available_choices[choice_index]
    dialogue_choice_selected.emit(choice)
    
    if choice.next_node_id != "":
        advance_to_node(choice.next_node_id)
    else:
        end_conversation()

#endregion

#region Text Effects

## Type text with effect
func type_text(text: String, speed: float) -> void:
    var char_count = text.length()
    for i in range(char_count + 1):
        if not is_typing:
            break
        await get_tree().create_timer(speed).timeout

## Skip typing effect
func skip_typing() -> void:
    is_typing = false

#endregion

#region Event System

## Trigger dialogue event
func trigger_dialogue_event(event_string: String) -> void:
    var parts = event_string.split(":", false, 1)
    if parts.size() < 1:
        return
    
    var event_name = parts[0]
    var event_data = parts[1] if parts.size() > 1 else ""
    
    dialogue_event_triggered.emit(event_name, event_data)
    
    # Handle built-in events
    match event_name:
        "set_flag":
            set_dialogue_flag(event_data, true)
        "unset_flag":
            set_dialogue_flag(event_data, false)
        "set_variable":
            var var_parts = event_data.split("=")
            if var_parts.size() == 2:
                set_dialogue_variable(var_parts[0], var_parts[1])

#endregion

#region State Management

## Set dialogue flag
func set_dialogue_flag(flag_name: String, value: bool) -> void:
    dialogue_flags[flag_name] = value

## Get dialogue flag
func get_dialogue_flag(flag_name: String) -> bool:
    return dialogue_flags.get(flag_name, false)

## Set dialogue variable
func set_dialogue_variable(var_name: String, value: Variant) -> void:
    dialogue_variables[var_name] = value

## Get dialogue variable
func get_dialogue_variable(var_name: String, default_value: Variant = null) -> Variant:
    return dialogue_variables.get(var_name, default_value)

## Clear dialogue state
func clear_dialogue_state() -> void:
    dialogue_flags.clear()
    dialogue_variables.clear()

#endregion

#region Conversation Builder Helpers

## Create simple conversation
static func create_simple_conversation(conv_id: String, lines: Array[Dictionary]) -> Conversation:
    var conversation = Conversation.new()
    conversation.conversation_id = conv_id
    conversation.title = conv_id
    
    var prev_node_id = ""
    
    for i in range(lines.size()):
        var line_data = lines[i]
        var node = DialogueNode.new()
        node.node_id = "node_" + str(i)
        node.speaker = line_data.get("speaker", "")
        node.text = line_data.get("text", "")
        node.emotion = line_data.get("emotion", "neutral")
        
        # Set up auto-advance
        if i < lines.size() - 1:
            node.next_node_id = "node_" + str(i + 1)
        
        conversation.nodes[node.node_id] = node
        
        if i == 0:
            conversation.starting_node_id = node.node_id
    
    return conversation

## Create branching conversation
static func create_branching_conversation(conv_id: String) -> Conversation:
    var conversation = Conversation.new()
    conversation.conversation_id = conv_id
    conversation.title = conv_id
    return conversation

## Add node to conversation
static func add_node(conversation: Conversation, node_id: String, speaker: String, text: String, next_id: String = "") -> DialogueNode:
    var node = DialogueNode.new()
    node.node_id = node_id
    node.speaker = speaker
    node.text = text
    node.next_node_id = next_id
    conversation.nodes[node_id] = node
    return node

## Add choice to node
static func add_choice(node: DialogueNode, choice_text: String, next_node_id: String) -> DialogueChoice:
    var choice = DialogueChoice.new()
    choice.choice_text = choice_text
    choice.next_node_id = next_node_id
    node.choices.append(choice)
    return choice

#endregion

#region Query

## Is conversation active
func is_conversation_active() -> bool:
    return is_active

## Get current speaker
func get_current_speaker() -> String:
    if current_conversation:
        var node = current_conversation.get_current_node()
        if node:
            return node.speaker
    return ""

## Get current text
func get_current_text() -> String:
    if current_conversation:
        var node = current_conversation.get_current_node()
        if node:
            return node.text
    return ""

#endregion
