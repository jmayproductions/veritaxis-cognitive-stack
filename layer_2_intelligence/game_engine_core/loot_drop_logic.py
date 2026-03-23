import pygame
import random

class LootDrop:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.size = 20
        self.velocity = random.randint(2, 5)
        self.gravity = 0.5  # Simulates gravity pulling the loot down
        self.bounce_factor = 0.8  # How much it bounces after hitting the ground

    def update(self):
        self.velocity += self.gravity  # Apply gravity to velocity
        self.y += self.velocity  # Update vertical position

        # Simulate bounce
        if self.y >= 400:  # Assuming 400 is the ground level
            self.velocity = -self.velocity * self.bounce_factor
            self.y = 400  # Prevents going below the ground

    def draw(self, screen):
        pygame.draw.circle(screen, (255, 215, 0), (self.x, int(self.y)), self.size)

# Game Loop
def game_loop():
    screen = pygame.display.set_mode((800, 600))
    clock = pygame.time.Clock()

    loot = LootDrop(400, 100)  # Start at some position
    running = True
    while running:
        screen.fill((0, 0, 0))  # Clear screen

        loot.update()
        loot.draw(screen)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()

game_loop()
