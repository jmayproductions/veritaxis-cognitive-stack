from dataclasses import dataclass
from typing import List, Literal, Optional, Callable

@dataclass
class AttackPose:
    name: str
    phase: Literal["idle", "windup", "strike", "recovery"]
    weapon: Literal["behind", "swinging", "impact", "returning"]
    body: Literal["tense", "lunge", "recoil", "neutral"]
    frame_duration: int

class AttackCycle:
    def __init__(self):
        self.frames = self._create_attack_sequence()
    def _create_attack_sequence(self) -> List[AttackPose]:
        return [
            AttackPose("Windup", "windup", "behind", "tense", 2),
            AttackPose("Strike", "strike", "swinging", "lunge", 1),
            AttackPose("Impact", "strike", "impact", "lunge", 1),
            AttackPose("Recovery", "recovery", "returning", "recoil", 2)
        ]
    def get_sequence(self) -> List[AttackPose]:
        return self.frames