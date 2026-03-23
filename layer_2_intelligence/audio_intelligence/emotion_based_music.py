import pygame

# Initialize Pygame
pygame.init()

# Set up display
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
clock = pygame.time.Clock()

# Define colors
WHITE = (255, 255, 255)

# Define the character class
class Character:
    def __init__(self, x, y, name):
        self.x = x
        self.y = y
        self.name = name
        self.emotion = "neutral"

    def set_emotion(self, emotion):
        # Change the character's emotion
        self.emotion = emotion
        if self.emotion == "happy":
            pygame.mixer.music.load("happy_sound.mp3")
        elif self.emotion == "sad":
            pygame.mixer.music.load("sad_sound.mp3")
        pygame.mixer.music.play()

    def draw(self, screen):
        pygame.draw.rect(screen, (0, 0, 0), (self.x, self.y, 50, 100))

# Main loop
def game_loop():
    running = True
    char = Character(100, 400, "Character 1")
    pygame.mixer.init()  # Initialize pygame's music module

    while running:
        screen.fill(WHITE)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        keys = pygame.key.get_pressed()
        if keys[pygame.K_h]:  # Happy emotion
            char.set_emotion("happy")
        elif keys[pygame.K_s]:  # Sad emotion
            char.set_emotion("sad")

        # Move the character
        char.move(2, 0)

        # Draw the character
        char.draw(screen)

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()

# Run the game loop
game_loop()
