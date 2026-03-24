"""Advanced synthesizer knowledge base.

Sources:
- Serum_Manual.pdf - Modern wavetable synthesis
- Sylenth1Manual.pdf - Professional subtractive synthesis
"""

from dataclasses import dataclass
from enum import Enum
from typing import Dict, List, Optional


class SynthType(Enum):
    """Synthesizer architecture types."""
    
    SUBTRACTIVE = "subtractive"  # Traditional analog-style
    WAVETABLE = "wavetable"  # Table-based waveform synthesis
    FM = "fm"  # Frequency modulation
    ADDITIVE = "additive"  # Harmonic addition
    GRANULAR = "granular"  # Grain-based synthesis
    PHYSICAL_MODELING = "physical_modeling"  # Physics simulation


class FilterType(Enum):
    """Filter types and slopes."""
    
    LOWPASS_12DB = "lp12"
    LOWPASS_24DB = "lp24"
    HIGHPASS_12DB = "hp12"
    HIGHPASS_24DB = "hp24"
    BANDPASS_12DB = "bp12"
    BANDPASS_24DB = "bp24"
    NOTCH = "notch"
    PEAK = "peak"
    COMB = "comb"
    FORMANT = "formant"


class ModulationSource(Enum):
    """Modulation sources."""
    
    LFO_1 = "lfo1"
    LFO_2 = "lfo2"
    LFO_3 = "lfo3"
    LFO_4 = "lfo4"
    ENV_1 = "env1"
    ENV_2 = "env2"
    ENV_3 = "env3"
    VELOCITY = "velocity"
    MOD_WHEEL = "mod_wheel"
    AFTERTOUCH = "aftertouch"
    PITCH_BEND = "pitch_bend"
    NOTE_NUMBER = "note_number"
    RANDOM = "random"
    MACRO_1 = "macro1"
    MACRO_2 = "macro2"
    MACRO_3 = "macro3"
    MACRO_4 = "macro4"


# Serum-style wavetable synthesis knowledge
WAVETABLE_SYNTHESIS = {
    "description": "Modern wavetable synthesis with morphing and modulation",
    
    "wavetable_structure": {
        "frames": 256,  # Number of waveforms in table
        "samples_per_frame": 2048,  # Samples per waveform
        "interpolation": "linear",  # Frame morphing method
        "total_size": 256 * 2048,  # Total samples
    },
    
    "oscillator_features": {
        "wavetable_position": {
            "range": "0.0 to 1.0",
            "modulation": "Full modulation matrix support",
            "description": "Morph between waveforms"
        },
        "level": {
            "range": "-inf to 0 dB",
            "description": "Oscillator output level"
        },
        "pan": {
            "range": "-1.0 to 1.0",
            "description": "Stereo positioning"
        },
        "phase": {
            "range": "0 to 360 degrees",
            "description": "Initial phase offset"
        },
        "phase_randomization": {
            "range": "0.0 to 1.0",
            "description": "Random phase per note"
        },
        "unison": {
            "voices": [1, 2, 4, 8, 16],
            "detune": "0 to 100 cents",
            "spread": "0.0 to 1.0",
            "description": "Multiple detuned voices"
        },
    },
    
    "sub_oscillator": {
        "type": "sine",
        "octave_offset": -1,  # One octave below
        "level": "0.0 to 1.0",
        "phase_link": "Locked to main oscillator",
    },
    
    "noise_generator": {
        "type": ["white", "pink", "brown"],
        "filter": "Built-in filter",
        "envelope": "Separate envelope",
        "level": "0.0 to 1.0",
    },
    
    "modulation_matrix": {
        "sources": 16,  # LFOs, envelopes, MIDI, macros
        "destinations": 100,  # Nearly every parameter
        "amount": "-1.0 to 1.0",
        "bipolar": True,
        "routing": "Multiple sources per destination",
    },
    
    "effects_chain": [
        "distortion",
        "filter",  # Additional filter
        "phaser",
        "flanger",
        "chorus",
        "delay",
        "reverb",
        "compressor",
        "eq",
        "hyper_dimension",  # Serum-specific
    ],
    
    "visual_feedback": {
        "oscilloscope": "Real-time waveform display",
        "spectrum_analyzer": "Frequency spectrum",
        "wavetable_editor": "Visual waveform editing",
        "modulation_display": "Show active modulations",
    },
}


# Sylenth1-style subtractive synthesis knowledge
SUBTRACTIVE_SYNTHESIS = {
    "description": "Professional subtractive synthesis with analog modeling",
    
    "oscillator_architecture": {
        "oscillators_per_part": 2,  # Part A and Part B
        "parts": 2,  # Can layer two synth patches
        "voices_per_part": 8,  # Up to 8 voice polyphony
        "waveforms": ["sine", "saw", "triangle", "pulse", "square", "noise"],
        
        "features": {
            "phase_mode": ["Free", "Random", "Retrigger"],
            "detune": "-1 to +1 octave",
            "phase_sync": "Hard sync between oscillators",
            "invert": "Phase inversion",
            "voices": [1, 2, 4, 8],  # Unison voices
            "detune_voices": "Spread unison voices",
        }
    },
    
    "filter_section": {
        "filters_per_part": 2,  # Dual filters
        "routing": ["Serial", "Parallel"],
        "types": [
            "Lowpass 12dB",
            "Lowpass 24dB",
            "Highpass 12dB",
            "Highpass 24dB",
            "Bandpass 12dB",
            "Bandpass 24dB",
        ],
        "parameters": {
            "cutoff": "20 Hz to 20 kHz",
            "resonance": "0 to 100%",
            "drive": "Filter overdrive",
            "key_tracking": "Follow note pitch",
            "input_gain": "Pre-filter gain",
            "envelope_amount": "Env → Cutoff",
            "velocity_amount": "Velocity → Cutoff",
        }
    },
    
    "modulation_section": {
        "lfos": 2,
        "lfo_shapes": ["Sine", "Triangle", "Saw Up", "Saw Down", "Square", "Random", "S&H"],
        "lfo_sync": "Host tempo sync",
        "lfo_destinations": [
            "Oscillator pitch",
            "Oscillator phase",
            "Filter cutoff",
            "Filter resonance",
            "Amplifier level",
            "Pan",
        ],
        
        "mod_envelopes": 2,  # Separate from amp envelope
        "envelope_destinations": [
            "Filter cutoff",
            "Oscillator pitch",
            "Pan",
            "Custom",
        ]
    },
    
    "effects_section": {
        "phaser": {
            "stages": "2, 4, 8, 12",
            "frequency": "LFO rate",
            "feedback": "Resonance",
            "spread": "Stereo width",
        },
        "chorus": {
            "delay": "Modulation depth",
            "rate": "LFO speed",
            "depth": "Modulation amount",
            "feedback": "Recycling",
        },
        "eq": {
            "bass": "-15 to +15 dB",
            "mid": "-15 to +15 dB",
            "treble": "-15 to +15 dB",
        },
        "delay": {
            "time": "Up to 1 second",
            "feedback": "Number of repeats",
            "filter": "High/Low cut",
            "pan": "Stereo spread",
        },
        "reverb": {
            "size": "Room size",
            "damping": "High frequency absorption",
            "pre_delay": "Early reflections",
            "mix": "Wet/dry",
        },
        "distortion": {
            "type": ["Overdrive", "Distortion", "Foldback", "Clip"],
            "amount": "Drive level",
        },
        "compressor": {
            "threshold": "dB",
            "ratio": "1:1 to inf:1",
            "attack": "ms",
            "release": "ms",
        }
    },
    
    "voice_architecture": {
        "polyphony": "Up to 16 voices",
        "unison": "Up to 8 voices per note",
        "portamento": "Glide between notes",
        "voice_modes": ["Poly", "Mono", "Legato"],
    },
    
    "ui_layout": {
        "sections": [
            "Main (oscillators, mix, global)",
            "Filters",
            "Modulation (LFOs, envelopes)",
            "Effects",
            "Master",
        ],
        "parameter_organization": "Grouped by function",
        "visual_style": "Analog hardware inspired",
    }
}


# Modulation matrix patterns
MODULATION_MATRIX = {
    "description": "Advanced modulation routing system",
    
    "structure": {
        "slots": 16,  # Number of modulation assignments
        "sources_per_slot": 1,
        "destinations_per_slot": 1,
        "amount": "-100% to +100%",
        "bipolar": True,
    },
    
    "sources": [
        # LFOs
        "LFO 1", "LFO 2", "LFO 3", "LFO 4",
        # Envelopes
        "Env 1", "Env 2", "Env 3",
        # MIDI
        "Velocity", "Mod Wheel", "Aftertouch", "Pitch Bend",
        "Note Number", "Note On Random",
        # Macros
        "Macro 1", "Macro 2", "Macro 3", "Macro 4",
        # Audio
        "Audio In Level", "Envelope Follower",
    ],
    
    "destinations": [
        # Oscillator
        "Osc 1 Level", "Osc 1 Pitch", "Osc 1 Phase", "Osc 1 Wavetable Pos",
        "Osc 2 Level", "Osc 2 Pitch", "Osc 2 Phase", "Osc 2 Wavetable Pos",
        "Sub Osc Level",
        # Filter
        "Filter 1 Cutoff", "Filter 1 Resonance", "Filter 1 Drive",
        "Filter 2 Cutoff", "Filter 2 Resonance", "Filter 2 Drive",
        # Amp
        "Amp Level", "Amp Pan",
        # LFOs
        "LFO 1 Rate", "LFO 2 Rate", "LFO 3 Rate", "LFO 4 Rate",
        # Effects
        "Delay Time", "Delay Feedback", "Reverb Size", "Distortion Amount",
        # Macros
        "Macro 1", "Macro 2", "Macro 3", "Macro 4",
    ],
    
    "code_pattern": """
class ModulationMatrix
{
public:
    struct ModSlot
    {
        int sourceIndex = -1;
        int destIndex = -1;
        float amount = 0.0f;
        bool bipolar = true;
        bool enabled = false;
    };
    
    void setSlot(int slot, int source, int dest, float amount)
    {
        if (slot >= 0 && slot < maxSlots)
        {
            slots[slot].sourceIndex = source;
            slots[slot].destIndex = dest;
            slots[slot].amount = amount;
            slots[slot].enabled = true;
        }
    }
    
    float getModulationAmount(int destination)
    {
        float total = 0.0f;
        
        for (const auto& slot : slots)
        {
            if (slot.enabled && slot.destIndex == destination)
            {
                float sourceValue = getSourceValue(slot.sourceIndex);
                
                if (slot.bipolar)
                    sourceValue = sourceValue * 2.0f - 1.0f;  // 0..1 -> -1..1
                
                total += sourceValue * slot.amount;
            }
        }
        
        return juce::jlimit(-1.0f, 1.0f, total);
    }
    
private:
    static constexpr int maxSlots = 16;
    std::array<ModSlot, maxSlots> slots;
    
    float getSourceValue(int sourceIndex)
    {
        // Return current value of modulation source (0.0 to 1.0)
        // Implementation depends on source type (LFO, envelope, MIDI, etc.)
        return modulationSources[sourceIndex].getValue();
    }
};
""",
}


# Macro control system
MACRO_CONTROLS = {
    "description": "Map multiple parameters to single control",
    
    "structure": {
        "macros": 4,  # Typical: 4 macro knobs
        "targets_per_macro": 8,  # Up to 8 parameters per macro
        "range": "0.0 to 1.0",
    },
    
    "use_cases": [
        "Movement: Morph multiple filter/osc parameters",
        "Intensity: Control distortion + filter + volume",
        "Character: Change multiple timbral parameters",
        "Dynamics: Affect envelope + velocity curves",
    ],
    
    "code_pattern": """
class MacroControl
{
public:
    struct Target
    {
        int parameterIndex = -1;
        float minValue = 0.0f;
        float maxValue = 1.0f;
        float curve = 1.0f;  // 1.0 = linear
        bool enabled = false;
    };
    
    void setMacroValue(float value)
    {
        macroValue = juce::jlimit(0.0f, 1.0f, value);
        updateTargets();
    }
    
    void addTarget(int paramIndex, float min, float max, float curve = 1.0f)
    {
        for (auto& target : targets)
        {
            if (!target.enabled)
            {
                target.parameterIndex = paramIndex;
                target.minValue = min;
                target.maxValue = max;
                target.curve = curve;
                target.enabled = true;
                break;
            }
        }
    }
    
private:
    float macroValue = 0.0f;
    std::array<Target, 8> targets;
    
    void updateTargets()
    {
        for (const auto& target : targets)
        {
            if (target.enabled)
            {
                // Apply curve
                float curved = std::pow(macroValue, target.curve);
                
                // Map to parameter range
                float value = target.minValue + curved * (target.maxValue - target.minValue);
                
                // Update parameter
                setParameter(target.parameterIndex, value);
            }
        }
    }
};
""",
}


class SynthesizerKnowledgeBase:
    """Advanced synthesizer knowledge."""
    
    def __init__(self):
        """Initialize synthesizer knowledge base."""
        self.wavetable = WAVETABLE_SYNTHESIS
        self.subtractive = SUBTRACTIVE_SYNTHESIS
        self.modulation_matrix = MODULATION_MATRIX
        self.macro_controls = MACRO_CONTROLS
    
    def get_synth_features(self, synth_type: SynthType) -> Dict:
        """Get features for a synthesis type."""
        if synth_type == SynthType.WAVETABLE:
            return self.wavetable
        elif synth_type == SynthType.SUBTRACTIVE:
            return self.subtractive
        return {}
    
    def get_filter_types(self) -> List[str]:
        """Get all available filter types."""
        return [f.value for f in FilterType]
    
    def get_modulation_sources(self) -> List[str]:
        """Get all modulation sources."""
        return [m.value for m in ModulationSource]
    
    def get_effects_chain(self, synth_type: SynthType) -> List[str]:
        """Get typical effects chain for synth type."""
        if synth_type == SynthType.WAVETABLE:
            return self.wavetable["effects_chain"]
        elif synth_type == SynthType.SUBTRACTIVE:
            return list(self.subtractive["effects_section"].keys())
        return []
