
# Module: UtilityDebugTools

import time
import math

class Timer:
    def __init__(self):
        self.start_time = time.time()

    def reset(self):
        self.start_time = time.time()

    def elapsed(self):
        return time.time() - self.start_time


class FPSCounter:
    def __init__(self):
        self.frames = 0
        self.total_time = 0.0
        self.fps = 0

    def update(self, delta_time):
        self.frames += 1
        self.total_time += delta_time
        if self.total_time >= 1.0:
            self.fps = self.frames
            self.frames = 0
            self.total_time -= 1.0

    def get_fps(self):
        return self.fps


class Logger:
    @staticmethod
    def info(msg):
        print(f"[INFO] {msg}")

    @staticmethod
    def warn(msg):
        print(f"[WARN] {msg}")

    @staticmethod
    def error(msg):
        print(f"[ERROR] {msg}")


class Color:
    @staticmethod
    def lerp(color1, color2, t):
        return tuple(
            int(c1 + (c2 - c1) * t) for c1, c2 in zip(color1, color2)
        )


class MathUtil:
    @staticmethod
    def clamp(value, min_val, max_val):
        return max(min_val, min(value, max_val))

    @staticmethod
    def lerp(a, b, t):
        return a + (b - a) * t

    @staticmethod
    def distance_squared(p1, p2):
        dx = p1.x - p2.x
        dy = p1.y - p2.y
        return dx * dx + dy * dy
