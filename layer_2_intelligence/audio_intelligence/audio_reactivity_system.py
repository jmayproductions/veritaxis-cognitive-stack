import pygame

class ReactiveAudio:
    def __init__(self, music_file, sound_files):
        self.music_file = music_file
        self.sound_files = sound_files

    def play_music(self):
        pygame.mixer.music.load(self.music_file)
        pygame.mixer.music.play(-1, 0.0)  # Loop indefinitely

    def adjust_music_volume(self, volume):
        pygame.mixer.music.set_volume(volume)  # Volume range is from 0.0 to 1.0
        print(f"Music volume adjusted to: {volume}")

    def play_sound_effect(self, sound_name, volume=1.0):
        if sound_name in self.sound_files:
            sound = pygame.mixer.Sound(self.sound_files[sound_name])
            sound.set_volume(volume)
            sound.play()
            print(f"Playing sound: {sound_name} at volume {volume}")

# Example Game Loop
def game_loop():
    pygame.init()
    screen = pygame.display.set_mode((800, 600))

    audio = ReactiveAudio(
        "background_music.mp3",
        {
            "jump": "jump_sound.wav",
            "shoot": "shoot_sound.wav"
        }
    )

    audio.play_music()
    pygame.time.wait(3000)  # Wait for 3 seconds before adjusting music volume
    audio.adjust_music_volume(0.5)  # Reduce music volume to 50%
    pygame.time.wait(2000)  # Wait for 2 seconds
    audio.play_sound_effect("jump", 0.7)  # Play a jump sound at 70% volume

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

    pygame.quit()

game_loop()
