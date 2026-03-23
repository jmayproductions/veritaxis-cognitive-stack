class Quest:
    def __init__(self, quest_name, description, is_completed=False):
        self.quest_name = quest_name
        self.description = description
        self.is_completed = is_completed

    def complete_quest(self):
        self.is_completed = True
        print(f"Quest '{self.quest_name}' completed!")

class QuestGiver:
    def __init__(self, character_name, quest):
        self.character_name = character_name
        self.quest = quest

    def give_quest(self):
        print(f"{self.character_name} gives you the quest: {self.quest.description}")
        return self.quest

# Example of starting and completing a quest
def game_loop():
    pygame.init()
    screen = pygame.display.set_mode((800, 600))

    quest = Quest("Find the Lost Sword", "Retrieve the sword from the ancient cave.")
    quest_giver = QuestGiver("Old Man", quest)
    quest_giver.give_quest()

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

    pygame.quit()

game_loop()
