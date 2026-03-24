"""
Unity Dialogue System Intelligence - Main Engine
Module #175

Central engine for generating all Unity dialogue system code.
"""

from .generators.dialogue_core import DialogueCoreGenerator
from .generators.dialogue_ui import DialogueUIGenerator
from .generators.dialogue_branching import DialogueBranchingGenerator
from .generators.dialogue_audio_localization import DialogueAudioLocalizationGenerator


class DialogueEngine:
    """Main engine for Unity Dialogue System Intelligence"""
    
    def __init__(self):
        """Initialize all generators"""
        self.dialogue_core_generator = DialogueCoreGenerator()
        self.dialogue_ui_generator = DialogueUIGenerator()
        self.dialogue_branching_generator = DialogueBranchingGenerator()
        self.dialogue_audio_localization_generator = DialogueAudioLocalizationGenerator()
    
    def generate_all_dialogue_systems(self) -> dict:
        """
        Generate all dialogue system code
        
        Returns:
            Dictionary mapping filenames to C# code
        """
        all_systems = {}
        
        # Generate dialogue core systems (2 systems)
        core_systems = self.dialogue_core_generator.generate_all_dialogue_core_systems()
        all_systems.update(core_systems)
        
        # Generate dialogue UI systems (3 systems)
        ui_systems = self.dialogue_ui_generator.generate_all_dialogue_ui_systems()
        all_systems.update(ui_systems)
        
        # Generate dialogue branching systems (3 systems)
        branching_systems = self.dialogue_branching_generator.generate_all_dialogue_branching_systems()
        all_systems.update(branching_systems)
        
        # Generate audio & localization systems (2 systems)
        audio_localization_systems = self.dialogue_audio_localization_generator.generate_all_audio_localization_systems()
        all_systems.update(audio_localization_systems)
        
        return all_systems


if __name__ == "__main__":
    print("=" * 70)
    print("Unity Dialogue System Intelligence - Module #175")
    print("=" * 70)
    print()
    print("Generating dialogue systems...")
    print()
    
    engine = DialogueEngine()
    systems = engine.generate_all_dialogue_systems()
    
    print(f"Generated {len(systems)} dialogue systems:")
    print()
    
    print("[Dialogue Core - 2 systems]")
    print("  1. DialogueData (ScriptableObject)")
    print("  2. ConversationManager")
    print()
    
    print("[Dialogue UI - 3 systems]")
    print("  3. DialogueDisplay")
    print("  4. DialogueNPC")
    print("  5. SubtitleController")
    print()
    
    print("[Dialogue Branching - 3 systems]")
    print("  6. ConditionEvaluator")
    print("  7. DialogueVariableManager")
    print("  8. ActionExecutor")
    print()
    
    print("[Audio & Localization - 2 systems]")
    print("  9. DialogueAudioManager")
    print("  10. LocalizationManager")
    print()
    
    print("=" * 70)
    print("Build complete!")
    print("=" * 70)
