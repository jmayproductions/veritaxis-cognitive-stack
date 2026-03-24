"""MIDI Knowledge Base - Complete MIDI specification and best practices.

Sources:
- midi_basics_en_v10a.pdf - MIDI 1.0 specification
- VST SDK documentation
- JUCE MIDI handling patterns
"""

from dataclasses import dataclass
from enum import Enum
from typing import Dict, List, Optional


class MIDIMessageType(Enum):
    """Standard MIDI message types."""
    
    NOTE_OFF = 0x80
    NOTE_ON = 0x90
    POLY_AFTERTOUCH = 0xA0
    CONTROL_CHANGE = 0xB0
    PROGRAM_CHANGE = 0xC0
    CHANNEL_AFTERTOUCH = 0xD0
    PITCH_BEND = 0xE0
    SYSTEM_EXCLUSIVE = 0xF0


class MIDIControlChange(Enum):
    """Standard MIDI CC numbers."""
    
    BANK_SELECT = 0
    MODULATION_WHEEL = 1
    BREATH_CONTROLLER = 2
    FOOT_CONTROLLER = 4
    PORTAMENTO_TIME = 5
    DATA_ENTRY = 6
    CHANNEL_VOLUME = 7
    BALANCE = 8
    PAN = 10
    EXPRESSION = 11
    EFFECT_CONTROL_1 = 12
    EFFECT_CONTROL_2 = 13
    SUSTAIN_PEDAL = 64
    PORTAMENTO = 65
    SOSTENUTO = 66
    SOFT_PEDAL = 67
    LEGATO = 68
    HOLD_2 = 69
    SOUND_VARIATION = 70
    RESONANCE = 71
    RELEASE_TIME = 72
    ATTACK_TIME = 73
    BRIGHTNESS = 74
    DECAY_TIME = 75
    VIBRATO_RATE = 76
    VIBRATO_DEPTH = 77
    VIBRATO_DELAY = 78
    SOUND_CONTROLLER_10 = 79
    GENERAL_PURPOSE_5 = 80
    GENERAL_PURPOSE_6 = 81
    GENERAL_PURPOSE_7 = 82
    GENERAL_PURPOSE_8 = 83
    PORTAMENTO_CONTROL = 84
    EFFECTS_DEPTH_1 = 91  # Reverb
    EFFECTS_DEPTH_2 = 92  # Tremolo
    EFFECTS_DEPTH_3 = 93  # Chorus
    EFFECTS_DEPTH_4 = 94  # Detune
    EFFECTS_DEPTH_5 = 95  # Phaser
    ALL_SOUND_OFF = 120
    RESET_ALL_CONTROLLERS = 121
    ALL_NOTES_OFF = 123


@dataclass
class MIDINoteInfo:
    """Information about a MIDI note."""
    
    note_number: int  # 0-127
    velocity: int  # 0-127
    channel: int  # 1-16
    frequency: float  # Hz
    
    @staticmethod
    def note_to_frequency(note_number: int) -> float:
        """Convert MIDI note number to frequency (Hz)."""
        return 440.0 * (2.0 ** ((note_number - 69) / 12.0))
    
    @staticmethod
    def frequency_to_note(frequency: float) -> int:
        """Convert frequency (Hz) to nearest MIDI note number."""
        return int(69 + 12 * (frequency / 440.0).log2())


# MIDI knowledge base
MIDI_KNOWLEDGE = {
    "note_range": {
        "description": "MIDI note numbers and their meanings",
        "min_note": 0,  # C-1
        "max_note": 127,  # G9
        "middle_c": 60,  # C4
        "concert_a": 69,  # A4 = 440 Hz
        "piano_range": (21, 108),  # A0 to C8
    },
    
    "velocity": {
        "description": "MIDI velocity values",
        "min": 0,  # Note off or silent
        "max": 127,  # Maximum velocity
        "soft": (1, 64),  # pp to mf
        "loud": (65, 127),  # f to ff
        "standard": 64,  # Medium velocity
    },
    
    "channels": {
        "description": "MIDI channels",
        "count": 16,
        "standard_channels": list(range(1, 16)),
        "percussion_channel": 10,  # Channel 10 is drums
    },
    
    "timing": {
        "description": "MIDI timing specifications",
        "ppq": 960,  # Pulses per quarter note (high resolution)
        "standard_ppq": 480,
        "clock_rate": 24,  # MIDI clock messages per quarter note
    },
    
    "pitch_bend": {
        "description": "Pitch bend specifications",
        "center": 8192,  # 14-bit center value
        "min": 0,
        "max": 16383,
        "semitones": 2,  # Standard range ±2 semitones
    },
    
    "message_formats": {
        "note_on": {
            "status": "0x90 + channel",
            "data1": "note number (0-127)",
            "data2": "velocity (1-127, 0=note off)",
            "bytes": 3,
        },
        "note_off": {
            "status": "0x80 + channel",
            "data1": "note number (0-127)",
            "data2": "velocity (0-127)",
            "bytes": 3,
        },
        "control_change": {
            "status": "0xB0 + channel",
            "data1": "controller number (0-127)",
            "data2": "controller value (0-127)",
            "bytes": 3,
        },
        "program_change": {
            "status": "0xC0 + channel",
            "data1": "program number (0-127)",
            "bytes": 2,
        },
        "pitch_bend": {
            "status": "0xE0 + channel",
            "data1": "LSB (0-127)",
            "data2": "MSB (0-127)",
            "bytes": 3,
            "value": "LSB + (MSB * 128)",
        },
        "aftertouch": {
            "status": "0xD0 + channel",
            "data1": "pressure (0-127)",
            "bytes": 2,
        },
        "poly_aftertouch": {
            "status": "0xA0 + channel",
            "data1": "note number (0-127)",
            "data2": "pressure (0-127)",
            "bytes": 3,
        },
    },
    
    "best_practices": {
        "note_management": [
            "Always send note-off for every note-on",
            "Use note-on with velocity 0 as alternative note-off",
            "Track active notes to prevent stuck notes",
            "Implement all-notes-off (CC 123) handling",
            "Handle sustain pedal correctly (hold notes until release)",
        ],
        "timing": [
            "Process MIDI messages sample-accurately",
            "Use MidiBuffer's iterator for correct timing",
            "Never block in MIDI processing",
            "Sort messages by timestamp",
            "Handle multiple messages per sample",
        ],
        "voice_management": [
            "Implement voice stealing for polyphony limits",
            "Use oldest-note or lowest-velocity stealing",
            "Smooth voice transitions to prevent clicks",
            "Track per-note parameters (pitch bend, aftertouch)",
            "Handle overlapping notes on same pitch",
        ],
        "performance": [
            "Pre-allocate voice structures",
            "Use lock-free data structures for MIDI → audio thread",
            "Minimize allocations in processMidi()",
            "Batch parameter updates",
            "Use lookup tables for note-to-frequency conversion",
        ],
        "compatibility": [
            "Support MPE (MIDI Polyphonic Expression)",
            "Handle 14-bit CC (MSB/LSB pairs)",
            "Respect MIDI channel filtering",
            "Implement proper pitch bend range",
            "Support all-notes-off panic",
        ],
    },
    
    "synth_patterns": {
        "monophonic": {
            "description": "Single voice synthesizer",
            "features": ["portamento", "legato", "retrigger modes"],
            "voice_count": 1,
            "note_priority": ["last", "highest", "lowest"],
        },
        "polyphonic": {
            "description": "Multiple voice synthesizer",
            "features": ["voice stealing", "per-note parameters", "unison"],
            "typical_voices": [4, 8, 16, 32, 64],
            "stealing_strategies": ["oldest", "lowest_velocity", "farthest_pitch"],
        },
        "paraphonic": {
            "description": "Multiple oscillators, shared filter/envelope",
            "features": ["shared envelope", "separate pitch per note"],
            "voice_count": "variable",
        },
    },
    
    "mpe_support": {
        "description": "MIDI Polyphonic Expression",
        "channels": 15,  # One master, 14 voice channels
        "master_channel": 1,
        "voice_channels": list(range(2, 16)),
        "per_note_controls": [
            "pitch_bend",  # Per-note pitch
            "channel_pressure",  # Per-note pressure
            "timbre (CC 74)",  # Per-note brightness
        ],
        "resolution": "14-bit for smooth control",
    },
}


# MIDI processing code patterns
MIDI_CODE_PATTERNS = {
    "note_on_handling": """
void handleNoteOn(int midiNoteNumber, float velocity, int channel)
{
    // Find or allocate voice
    auto* voice = findFreeVoice();
    if (!voice)
        voice = stealVoice();  // Voice stealing
    
    // Start voice
    voice->startNote(midiNoteNumber, velocity, channel);
    voice->active = true;
}
""",
    
    "note_off_handling": """
void handleNoteOff(int midiNoteNumber, float velocity, int channel)
{
    // Find active voice with this note
    for (auto& voice : voices)
    {
        if (voice.active && voice.midiNote == midiNoteNumber && voice.channel == channel)
        {
            voice.stopNote(velocity, true);  // allowTailOff = true
        }
    }
}
""",
    
    "midi_buffer_processing": """
void processMidiBuffer(juce::MidiBuffer& midiMessages, int numSamples)
{
    for (const auto metadata : midiMessages)
    {
        const auto msg = metadata.getMessage();
        const int samplePosition = metadata.samplePosition;
        
        if (msg.isNoteOn())
            handleNoteOn(msg.getNoteNumber(), msg.getFloatVelocity(), msg.getChannel());
        else if (msg.isNoteOff())
            handleNoteOff(msg.getNoteNumber(), msg.getFloatVelocity(), msg.getChannel());
        else if (msg.isController())
            handleControlChange(msg.getControllerNumber(), msg.getControllerValue(), msg.getChannel());
        else if (msg.isPitchWheel())
            handlePitchBend(msg.getPitchWheelValue(), msg.getChannel());
    }
}
""",
    
    "sample_accurate_midi": """
void renderNextBlock(juce::AudioBuffer<float>& buffer, juce::MidiBuffer& midi, int startSample, int numSamples)
{
    int currentSample = 0;
    
    for (const auto metadata : midi)
    {
        const int samplePosition = metadata.samplePosition;
        
        // Render audio up to this MIDI event
        if (samplePosition > currentSample)
        {
            renderAudio(buffer, currentSample, samplePosition - currentSample);
            currentSample = samplePosition;
        }
        
        // Process MIDI event
        handleMidiMessage(metadata.getMessage());
    }
    
    // Render remaining audio
    if (currentSample < numSamples)
        renderAudio(buffer, currentSample, numSamples - currentSample);
}
""",
    
    "voice_stealing": """
Voice* stealVoice()
{
    Voice* oldest = nullptr;
    uint32_t oldestTime = UINT32_MAX;
    
    for (auto& voice : voices)
    {
        if (voice.active && voice.startTime < oldestTime)
        {
            oldest = &voice;
            oldestTime = voice.startTime;
        }
    }
    
    if (oldest)
        oldest->stopNote(0.0f, false);  // Hard stop, no tail
    
    return oldest;
}
""",
    
    "sustain_pedal": """
void handleSustainPedal(bool isDown)
{
    sustainPedalDown = isDown;
    
    if (!isDown)
    {
        // Release all sustained notes
        for (auto& voice : voices)
        {
            if (voice.active && voice.sustainedByPedal)
            {
                voice.stopNote(0.0f, true);  // Allow tail-off
                voice.sustainedByPedal = false;
            }
        }
    }
}

void stopNote(int midiNote)
{
    if (sustainPedalDown)
        voice.sustainedByPedal = true;  // Mark for later release
    else
        voice.stopNote(0.0f, true);  // Stop immediately with tail
}
""",
}


class MIDIKnowledgeBase:
    """Knowledge base for MIDI processing."""
    
    def __init__(self):
        """Initialize MIDI knowledge base."""
        self.knowledge = MIDI_KNOWLEDGE
        self.code_patterns = MIDI_CODE_PATTERNS
    
    def get_message_format(self, message_type: str) -> Dict:
        """Get format specification for a MIDI message type."""
        return self.knowledge["message_formats"].get(message_type, {})
    
    def get_code_pattern(self, pattern_name: str) -> str:
        """Get a MIDI processing code pattern."""
        return self.code_patterns.get(pattern_name, "")
    
    def get_best_practices(self, category: str) -> List[str]:
        """Get best practices for a category."""
        return self.knowledge["best_practices"].get(category, [])
    
    def get_cc_name(self, cc_number: int) -> Optional[str]:
        """Get the name of a CC number."""
        for cc in MIDIControlChange:
            if cc.value == cc_number:
                return cc.name
        return None
    
    def note_to_frequency(self, note: int) -> float:
        """Convert MIDI note to frequency."""
        return 440.0 * (2.0 ** ((note - 69) / 12.0))
    
    def get_synth_pattern_info(self, pattern: str) -> Dict:
        """Get information about a synth architecture pattern."""
        return self.knowledge["synth_patterns"].get(pattern, {})
