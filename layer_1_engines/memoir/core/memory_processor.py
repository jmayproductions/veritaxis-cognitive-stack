"""
Memory Processor — processes raw memories into structured narrative elements.
Ported from Parmenion/Agents/MEMOIR/core/memory_processor.py
"""

import re
from typing import Dict, List
from dataclasses import dataclass


@dataclass
class MemoryFragment:
    text: str
    temporal_markers: List[str]
    sensory_details: List[str]
    emotional_markers: List[str]
    characters: List[str]
    locations: List[str]


class MemoryProcessor:
    """Processes raw memory dumps into structured narrative elements."""

    TEMPORAL_PATTERNS = [
        r'\b\d{4}\b',
        r'\b(summer|winter|spring|fall|autumn)\b',
        r'\b(monday|tuesday|wednesday|thursday|friday|saturday|sunday)\b',
        r'\b(morning|afternoon|evening|night|midnight|dawn|dusk)\b',
        r'\b(january|february|march|april|may|june|july|august|september|october|november|december)\b',
        r'\b\d{1,2}:\d{2}\s*(am|pm)?\b',
    ]

    SENSORY_PATTERNS = {
        "visual": r'\b(saw|looked|glanced|watched|gleamed|shimmered|dark|bright|color|light)\b',
        "auditory": r'\b(heard|sound|noise|quiet|loud|whispered|yelled|music|voice)\b',
        "olfactory": r'\b(smell|smelled|scent|aroma|stink|fragrance|odor)\b',
        "tactile": r'\b(felt|touch|touched|rough|smooth|cold|hot|warm|soft|hard)\b',
        "gustatory": r'\b(taste|tasted|flavor|bitter|sweet|sour|salty)\b',
    }

    EMOTIONAL_PATTERNS = [
        r'\b(happy|sad|angry|afraid|scared|nervous|anxious|excited|joy|grief|regret)\b',
        r'\b(laughed|cried|smiled|frowned|trembled|shook)\b',
    ]

    def __init__(self):
        self.processed_memories: List[MemoryFragment] = []

    def process_memory(self, raw_memory: str) -> MemoryFragment:
        fragment = MemoryFragment(
            text=raw_memory,
            temporal_markers=self._extract_temporal(raw_memory),
            sensory_details=self._extract_sensory(raw_memory),
            emotional_markers=self._extract_emotional(raw_memory),
            characters=self._extract_characters(raw_memory),
            locations=self._extract_locations(raw_memory),
        )
        self.processed_memories.append(fragment)
        return fragment

    def _extract_temporal(self, text: str) -> List[str]:
        markers = []
        for pattern in self.TEMPORAL_PATTERNS:
            matches = re.findall(pattern, text.lower())
            markers.extend(matches)
        return list(set(markers))

    def _extract_sensory(self, text: str) -> List[str]:
        details = []
        for sense_type, pattern in self.SENSORY_PATTERNS.items():
            matches = re.findall(pattern, text.lower())
            if matches:
                details.extend([f"{sense_type}: {m}" for m in matches])
        return details

    def _extract_emotional(self, text: str) -> List[str]:
        markers = []
        for pattern in self.EMOTIONAL_PATTERNS:
            matches = re.findall(pattern, text.lower())
            markers.extend(matches)
        return list(set(markers))

    def _extract_characters(self, text: str) -> List[str]:
        words = text.split()
        potential_names = [
            word.strip(".,!?;:")
            for word in words
            if word and word[0:1].isupper() and len(word) > 1 and not word.isupper()
        ]
        common_words = {"I", "The", "A", "An", "It", "We", "They", "He", "She"}
        names = [name for name in potential_names if name not in common_words]
        return list(set(names))

    def _extract_locations(self, text: str) -> List[str]:
        location_indicators = ["at", "in", "near", "by", "from", "to"]
        locations = []
        words = text.split()
        for i, word in enumerate(words):
            if word.lower() in location_indicators and i + 1 < len(words):
                next_word = words[i + 1].strip(".,!?;:")
                if next_word and next_word[0:1].isupper():
                    locations.append(next_word)
        return list(set(locations))

    def analyze_memory_cluster(self, memories: List[str]) -> Dict:
        fragments = [self.process_memory(m) for m in memories]
        all_temporal, all_sensory, all_emotional, all_characters, all_locations = [], [], [], [], []
        for frag in fragments:
            all_temporal.extend(frag.temporal_markers)
            all_sensory.extend(frag.sensory_details)
            all_emotional.extend(frag.emotional_markers)
            all_characters.extend(frag.characters)
            all_locations.extend(frag.locations)
        return {
            "memory_count": len(memories),
            "temporal_span": list(set(all_temporal)),
            "dominant_senses": self._count_frequency(all_sensory),
            "emotional_tone": self._count_frequency(all_emotional),
            "recurring_characters": self._count_frequency(all_characters),
            "locations": list(set(all_locations)),
            "fragments": [
                {
                    "text": f.text[:100] + "..." if len(f.text) > 100 else f.text,
                    "markers": {
                        "temporal": len(f.temporal_markers),
                        "sensory": len(f.sensory_details),
                        "emotional": len(f.emotional_markers),
                    },
                }
                for f in fragments
            ],
        }

    def _count_frequency(self, items: List[str]) -> Dict[str, int]:
        freq: Dict[str, int] = {}
        for item in items:
            freq[item] = freq.get(item, 0) + 1
        return dict(sorted(freq.items(), key=lambda x: x[1], reverse=True))

    def suggest_narrative_structure(self, memories: List[str]) -> Dict:
        analysis = self.analyze_memory_cluster(memories)
        suggestions: Dict = {
            "approach": None,
            "opening_strategy": None,
            "structure_type": None,
            "focus_elements": [],
        }
        if len(analysis["temporal_span"]) > 3:
            suggestions["structure_type"] = "chronological"
            suggestions["approach"] = "Time-based progression with clear temporal markers"
        else:
            suggestions["structure_type"] = "thematic"
            suggestions["approach"] = "Theme-based clustering around central moment"

        if analysis["dominant_senses"]:
            top_sense = list(analysis["dominant_senses"].keys())[0]
            suggestions["opening_strategy"] = f"Open with {top_sense} detail to anchor the scene"
            suggestions["focus_elements"].append(top_sense)

        if analysis["locations"]:
            suggestions["focus_elements"].append(f"location: {analysis['locations'][0]}")

        if analysis["recurring_characters"]:
            top_char = list(analysis["recurring_characters"].keys())[0]
            suggestions["focus_elements"].append(f"character: {top_char}")

        return suggestions

    def generate_narrative_prompt(self, memories: List[str], tone_profile: str) -> str:
        analysis = self.analyze_memory_cluster(memories)
        structure = self.suggest_narrative_structure(memories)
        prompt = f"""Transform these raw memories into a cohesive narrative using {tone_profile} style.

Memory Context:
- Count: {analysis['memory_count']} fragments
- Temporal span: {', '.join(analysis['temporal_span'][:5])}
- Key locations: {', '.join(analysis['locations'][:3])}
- Characters: {', '.join(list(analysis['recurring_characters'].keys())[:3])}

Suggested Structure: {structure['structure_type']}
Opening Strategy: {structure['opening_strategy']}
Focus Elements: {', '.join(structure['focus_elements'])}

Raw Memories:
"""
        for i, memory in enumerate(memories, 1):
            prompt += f"\n{i}. {memory}\n"
        prompt += """
Generate a tight, emotionally resonant short story (1-3 paragraphs) that:
1. Maintains emotional authenticity
2. Uses the specified tone's voice markers
3. Respects temporal order when clear, otherwise clusters by theme
4. Preserves the human voice - flawed and honest
5. Ends with impact (not necessarily resolution)
"""
        return prompt
