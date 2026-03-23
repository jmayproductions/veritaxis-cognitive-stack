"""
Unity Quest System Intelligence - Main Engine
Module #174

Central engine for generating all Unity quest system code.
"""

from .generators.quest_core import QuestCoreGenerator
from .generators.quest_tracker import QuestTrackerGenerator
from .generators.reward_completion import RewardCompletionGenerator
from .generators.quest_chain_journal import QuestChainJournalGenerator


class QuestEngine:
    """Main engine for Unity Quest System Intelligence"""
    
    def __init__(self):
        """Initialize all generators"""
        self.quest_core_generator = QuestCoreGenerator()
        self.quest_tracker_generator = QuestTrackerGenerator()
        self.reward_completion_generator = RewardCompletionGenerator()
        self.quest_chain_journal_generator = QuestChainJournalGenerator()
    
    def generate_all_quest_systems(self) -> dict:
        """
        Generate all quest system code
        
        Returns:
            Dictionary mapping filenames to C# code
        """
        all_systems = {}
        
        # Quest Core Systems (2 systems)
        quest_core_systems = self.quest_core_generator.generate_all_quest_core_systems()
        all_systems.update(quest_core_systems)
        
        # Quest Tracker Systems (3 systems)
        quest_tracker_systems = self.quest_tracker_generator.generate_all_quest_tracker_systems()
        all_systems.update(quest_tracker_systems)
        
        # Reward & Completion Systems (3 systems)
        reward_completion_systems = self.reward_completion_generator.generate_all_reward_completion_systems()
        all_systems.update(reward_completion_systems)
        
        # Quest Chain & Journal Systems (2 systems)
        quest_chain_journal_systems = self.quest_chain_journal_generator.generate_all_quest_chain_journal_systems()
        all_systems.update(quest_chain_journal_systems)
        
        return all_systems


if __name__ == "__main__":
    print("=" * 80)
    print("Unity Quest System Intelligence - Module #174")
    print("=" * 80)
    print("\nGenerating 10 comprehensive quest systems...\n")
    
    engine = QuestEngine()
    systems = engine.generate_all_quest_systems()
    
    print(f"✓ Generated {len(systems)} quest systems:\n")
    
    print("  [Quest Core - 2 systems]")
    print("    1. QuestData - Quest definitions & objectives (ScriptableObject)")
    print("    2. QuestManager - Quest tracking & state management\n")
    
    print("  [Quest Tracker - 3 systems]")
    print("    3. QuestTracker - Track quests & waypoint markers")
    print("    4. ProgressTracker - Statistics & milestone tracking")
    print("    5. QuestUIController - UI display & notifications\n")
    
    print("  [Reward & Completion - 3 systems]")
    print("    6. RewardManager - Reward distribution & scaling")
    print("    7. QuestEvaluator - Objective evaluation & auto-tracking")
    print("    8. CompletionHandler - Quest turn-in & completion effects\n")
    
    print("  [Quest Chain & Journal - 2 systems]")
    print("    9. QuestChainManager - Quest chains & storyline progression")
    print("    10. QuestJournal - Quest log & history tracking\n")
    
    print("=" * 80)
    print("Module #174 - Unity Quest System Intelligence Complete!")
    print("=" * 80)
