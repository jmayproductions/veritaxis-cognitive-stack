
# Module: AudioPlaybackEngine

class AudioClip:
    """
    Represents a sound or music track.
    """
    def __init__(self, file_path, loop=False):
        self.file_path = file_path
        self.loop = loop
        self.volume = 1.0
        self.channel = None

    def play(self):
        print(f"Playing {self.file_path}, loop={self.loop}, volume={self.volume}")

    def stop(self):
        print(f"Stopping {self.file_path}")

    def set_volume(self, volume):
        self.volume = volume
        print(f"Volume for {self.file_path}: {volume}")


class AudioManager:
    def __init__(self):
        self.sounds = {}
        self.music = None
        self.muted = False

    def load_sound(self, name, path):
        self.sounds[name] = AudioClip(path, loop=False)

    def load_music(self, path):
        self.music = AudioClip(path, loop=True)

    def play_sound(self, name):
        if self.muted:
            return
        sound = self.sounds.get(name)
        if sound:
            sound.play()

    def play_music(self):
        if self.muted or not self.music:
            return
        self.music.play()

    def stop_music(self):
        if self.music:
            self.music.stop()

    def set_music_volume(self, volume):
        if self.music:
            self.music.set_volume(volume)

    def mute(self):
        self.muted = True
        self.stop_music()

    def unmute(self):
        self.muted = False
        self.play_music()


# === Dialogue Sequencer ===

class DialogueLine:
    def __init__(self, speaker, text, duration=2.0):
        self.speaker = speaker
        self.text = text
        self.duration = duration


class DialogueBox:
    def __init__(self, font):
        self.queue = []
        self.current = None
        self.timer = 0.0
        self.font = font

    def add_line(self, line):
        self.queue.append(line)

    def update(self, delta_time):
        if not self.current and self.queue:
            self.current = self.queue.pop(0)
            self.timer = self.current.duration
        elif self.current:
            self.timer -= delta_time
            if self.timer <= 0:
                self.current = None

    def draw(self, screen, position):
        if self.current:
            text = f"{self.current.speaker}: {self.current.text}"
            rendered = self.font.render(text, True, (255, 255, 255))
            screen.blit(rendered, position)
