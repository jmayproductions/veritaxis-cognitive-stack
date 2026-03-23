import random

class EnemyAI:
    def __init__(self, health, attack_range):
        self.health = health
        self.attack_range = attack_range
        self.is_attacking = False

    def update(self, player_position):
        distance_to_player = self.calculate_distance(player_position)

        if distance_to_player < self.attack_range:
            self.attack_player()
        elif distance_to_player < self.attack_range * 2:
            self.retreat_from_player()

    def calculate_distance(self, player_position):
        return abs(self.position[0] - player_position[0]) + abs(self.position[1] - player_position[1])

    def attack_player(self):
        self.is_attacking = True
        print("Enemy is attacking the player!")

    def retreat_from_player(self):
        print("Enemy is retreating!")

# Example Game Loop
def game_loop():
    enemy_ai = EnemyAI(100, 50)
    player_position = (100, 100)

    running = True
    while running:
        enemy_ai.update(player_position)

        # For the purpose of the example, simulate player movement
        player_position = (random.randint(50, 200), random.randint(50, 200))

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

    pygame.quit()

game_loop()
