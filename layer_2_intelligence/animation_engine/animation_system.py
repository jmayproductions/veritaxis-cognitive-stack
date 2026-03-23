import pygame

class Animator:
    def __init__(self, images, frame_rate):
        self.images = images  # List of images for animation frames
        self.frame_rate = frame_rate
        self.current_frame = 0
        self.frame_time = 0

    def update(self, dt):
        self.frame_time += dt
        if self.frame_time >= self.frame_rate:
            self.current_frame = (self.current_frame + 1) % len(self.images)
            self.frame_time = 0  # Reset frame time

    def draw(self, screen, x, y):
        screen.blit(self.images[self.current_frame], (x, y))

# Game Loop
def game_loop():
    pygame.init()
    screen = pygame.display.set_mode((800, 600))
    clock = pygame.time.Clock()

    images = [pygame.Surface((50, 50)), pygame.Surface((50, 50))]  # Placeholder frames
    images[0].fill((255, 0, 0))  # Red
    images[1].fill((0, 255, 0))  # Green
    animator = Animator(images, 200)  # 200ms per frame

    running = True
    while running:
        dt = clock.tick(60)  # Delta time in milliseconds

        screen.fill((0, 0, 0))  # Clear screen

        animator.update(dt)  # Update animation
        animator.draw(screen, 375, 275)  # Draw at screen center

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        pygame.display.flip()

    pygame.quit()

game_loop()
