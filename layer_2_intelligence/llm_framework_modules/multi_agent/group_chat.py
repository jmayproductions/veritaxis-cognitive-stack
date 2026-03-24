"""
🗣️ Multi-Agent Group Chat Orchestration

Taulli (2025) highlights group chat patterns where several agents collaborate in a shared
conversation. This module provides reusable orchestration utilities that complement
AutoGen-style group chats and CrewAI crews.

Key capabilities:
- Speaker coordination with multiple policies (round-robin, scoring, manual override)
- Conversation state management with transcript, per-agent stats, and summaries
- Context window trimming and snapshot export
- Participation rules (max turns, cooldowns, mandatory speakers)
- Optional human facilitator injection and moderation hooks

Integration points:
- autogen_patterns.GroupChatManager (can be swapped for this richer version)
- multi_agent.agent_collaboration (scheduling and orchestration)
- conversation_memory (persistent transcripts)
- streaming_handlers (real-time UI streaming)
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Callable, Tuple
from collections import defaultdict, deque
import statistics

try:
    from core.base_module import BaseModule
except ImportError:
    class BaseModule:
        def __init__(self, config=None):
            self.config = config or {}


class SpeakerPolicy(Enum):
    ROUND_ROBIN = "round_robin"
    SCORE_BASED = "score_based"      # choose highest priority speaker
    MANUAL = "manual"                # orchestrator decides
    RANDOM = "random"                # random speaker
    MUST_INCLUDE = "must_include"    # enforce mandatory participants


@dataclass
class GroupParticipant:
    name: str
    role: str
    agent_callable: Callable[["ConversationState"], str]
    priority: float = 1.0
    cooldown: int = 0  # minimum turns between speeches
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ConversationTurn:
    speaker: str
    role: str
    content: str
    timestamp: datetime = field(default_factory=datetime.utcnow)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ConversationState:
    topic: str
    turns: List[ConversationTurn] = field(default_factory=list)
    per_speaker_counts: Dict[str, int] = field(default_factory=lambda: defaultdict(int))
    forced_speakers: deque = field(default_factory=deque)
    last_spoken_turn: Dict[str, int] = field(default_factory=dict)
    turn_index: int = 0

    def append(self, turn: ConversationTurn):
        self.turns.append(turn)
        self.per_speaker_counts[turn.speaker] += 1
        self.last_spoken_turn[turn.speaker] = self.turn_index
        self.turn_index += 1

    def recent_transcript(self, limit: int = 10) -> List[ConversationTurn]:
        return self.turns[-limit:]

    def to_prompt(self, limit: int = 10) -> str:
        lines = [f"Topic: {self.topic}"]
        for turn in self.recent_transcript(limit):
            lines.append(f"{turn.speaker} ({turn.role}): {turn.content}")
        return "\n".join(lines)


class GroupChatOrchestrator(BaseModule):
    """Flexible multi-agent group chat controller."""

    def __init__(
        self,
        participants: List[GroupParticipant],
        policy: SpeakerPolicy = SpeakerPolicy.ROUND_ROBIN,
        max_rounds: int = 12,
        facilitator: Optional[Callable[[ConversationState], Optional[str]]] = None,
        human_callback: Optional[Callable[[ConversationState], Optional[str]]] = None,
        config: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(config)
        if not participants:
            raise ValueError("At least one participant is required")
        self.participants = participants
        self.policy = policy
        self.max_rounds = max_rounds
        self.facilitator = facilitator
        self.human_callback = human_callback
        self.state = ConversationState(topic="")

    async def run(
        self,
        topic: str,
        initial_prompt: str,
        termination_check: Optional[Callable[[ConversationState], bool]] = None,
    ) -> ConversationState:
        self.state = ConversationState(topic=topic)
        self.state.append(
            ConversationTurn(
                speaker="SYSTEM",
                role="system",
                content=initial_prompt,
                metadata={"type": "initial"},
            )
        )

        for round_index in range(self.max_rounds):
            if termination_check and termination_check(self.state):
                break

            speaker = await self._select_speaker(round_index)
            if not speaker:
                break

            content = await self._invoke_participant(speaker)
            turn = ConversationTurn(
                speaker=speaker.name,
                role=speaker.role,
                content=content,
                metadata={"round": round_index + 1},
            )
            self.state.append(turn)

            facilitator_note = await self._maybe_facilitate()
            if facilitator_note:
                self.state.append(
                    ConversationTurn(
                        speaker="Facilitator",
                        role="facilitator",
                        content=facilitator_note,
                    )
                )

        return self.state

    async def _select_speaker(self, round_index: int) -> Optional[GroupParticipant]:
        if self.state.forced_speakers:
            name = self.state.forced_speakers.popleft()
            return next((p for p in self.participants if p.name == name), None)

        if self.policy == SpeakerPolicy.ROUND_ROBIN:
            idx = round_index % len(self.participants)
            return self.participants[idx]

        if self.policy == SpeakerPolicy.RANDOM:
            import random
            return random.choice(self.participants)

        if self.policy == SpeakerPolicy.SCORE_BASED:
            ranked = sorted(
                self.participants,
                key=lambda p: self._score_participant(p),
                reverse=True,
            )
            for participant in ranked:
                if self._is_available(participant):
                    return participant
            return None

        if self.policy == SpeakerPolicy.MANUAL:
            if self.human_callback:
                name = self.human_callback(self.state)
                if name:
                    return next((p for p in self.participants if p.name == name), None)
            return None

        if self.policy == SpeakerPolicy.MUST_INCLUDE:
            least_active = min(
                self.participants,
                key=lambda p: self.state.per_speaker_counts.get(p.name, 0),
            )
            return least_active

        return None

    def _score_participant(self, participant: GroupParticipant) -> float:
        base = participant.priority
        last_turn = self.state.last_spoken_turn.get(participant.name, -999)
        inactivity = self.state.turn_index - last_turn
        score = base + 0.1 * inactivity
        return score

    def _is_available(self, participant: GroupParticipant) -> bool:
        last_turn = self.state.last_spoken_turn.get(participant.name, -999)
        inactivity = self.state.turn_index - last_turn
        return inactivity > participant.cooldown

    async def _invoke_participant(self, participant: GroupParticipant) -> str:
        result = participant.agent_callable(self.state)
        if hasattr(result, "__await__"):
            return await result
        return result

    async def _maybe_facilitate(self) -> Optional[str]:
        if self.facilitator:
            note = self.facilitator(self.state)
            return note
        return None


def summarize_conversation(state: ConversationState, limit: int = 6) -> Dict[str, Any]:
    recent = state.recent_transcript(limit)
    participation = {
        speaker: count for speaker, count in state.per_speaker_counts.items()
    }
    cadence = statistics.mean(participation.values()) if participation else 0
    summary = {
        "topic": state.topic,
        "turns": len(state.turns),
        "recent_transcript": [
            {
                "speaker": turn.speaker,
                "role": turn.role,
                "content": turn.content,
                "timestamp": turn.timestamp.isoformat(),
            }
            for turn in recent
        ],
        "participation": participation,
        "avg_turns_per_speaker": round(cadence, 2) if cadence else 0,
    }
    return summary


def enforce_mandatory_participation(
    state: ConversationState,
    participant_order: List[str],
):
    missing = [
        name for name in participant_order
        if state.per_speaker_counts.get(name, 0) == 0
    ]
    for name in missing:
        state.forced_speakers.append(name)


# Example usage without running async loop tests
if __name__ == "__main__":
    def make_agent(name: str, role: str) -> GroupParticipant:
        def agent_fn(state: ConversationState) -> str:
            transcript = state.to_prompt(limit=5)
            return f"[{name}] considering last turns:\n{transcript}\nProposed action by {name}."
        return GroupParticipant(name=name, role=role, agent_callable=agent_fn)

    participants = [
        make_agent("Planner", "planner"),
        make_agent("Coder", "engineer"),
        make_agent("Critic", "reviewer"),
    ]

    orchestrator = GroupChatOrchestrator(participants, policy=SpeakerPolicy.ROUND_ROBIN)
    print("Module loaded. Instantiate GroupChatOrchestrator in application code to run chats.")
