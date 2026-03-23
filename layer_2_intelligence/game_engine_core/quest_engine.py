
# Module: QuestEngine

class Objective:
    def __init__(self, description, required_amount=1):
        self.description = description
        self.required_amount = required_amount
        self.current_amount = 0
        self.completed = False

    def update(self, amount=1):
        if not self.completed:
            self.current_amount += amount
            if self.current_amount >= self.required_amount:
                self.completed = True

    def is_completed(self):
        return self.completed


class Quest:
    def __init__(self, quest_id, title, description):
        self.quest_id = quest_id
        self.title = title
        self.description = description
        self.objectives = []
        self.completed = False

    def add_objective(self, obj):
        self.objectives.append(obj)

    def update_objective(self, index, amount=1):
        if index < len(self.objectives):
            self.objectives[index].update(amount)
            self.check_completion()

    def check_completion(self):
        self.completed = all(obj.is_completed() for obj in self.objectives)

    def is_completed(self):
        return self.completed


class QuestManager:
    def __init__(self):
        self.quests = {}

    def add_quest(self, quest):
        self.quests[quest.quest_id] = quest

    def update_objective(self, quest_id, objective_index, amount=1):
        if quest_id in self.quests:
            self.quests[quest_id].update_objective(objective_index, amount)

    def get_quest(self, quest_id):
        return self.quests.get(quest_id)

    def get_active_quests(self):
        return [q for q in self.quests.values() if not q.is_completed()]

    def get_completed_quests(self):
        return [q for q in self.quests.values() if q.is_completed()]
