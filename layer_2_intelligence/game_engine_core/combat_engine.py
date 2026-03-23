
# Module: CombatEngine

class Stats:
    def __init__(self, hp, attack, defense):
        self.hp = hp
        self.max_hp = hp
        self.attack = attack
        self.defense = defense

    def is_alive(self):
        return self.hp > 0

    def take_damage(self, amount):
        self.hp = max(0, self.hp - amount)


class CombatEntity:
    def __init__(self, name, stats):
        self.name = name
        self.stats = stats

    def deal_damage(self, target):
        raw = self.stats.attack
        reduced = max(0, raw - target.stats.defense)
        target.stats.take_damage(reduced)
        print(f"{self.name} hits {target.name} for {reduced} damage!")


class CombatManager:
    def __init__(self, entities):
        self.entities = entities
        self.turn_index = 0

    def next_turn(self):
        self.turn_index = (self.turn_index + 1) % len(self.entities)

    def get_current_entity(self):
        return self.entities[self.turn_index]

    def is_battle_over(self):
        alive = [e for e in self.entities if e.stats.is_alive()]
        return len(alive) <= 1
