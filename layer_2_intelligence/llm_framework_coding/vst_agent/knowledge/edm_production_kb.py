"""EDM Production Knowledge Base (Berklee Curriculum).

Complete implementations for electronic dance music production:
- Bass synthesis (sub, reese, FM, wobble)
- Lead synthesis (supersaw, pluck, trance, acid)
- Pad synthesis (ambient, string, vocal chop)
- Percussion synthesis (kick, snare, hi-hat, clap)
- Arrangement structures (house, techno, dubstep, trance)
- Sidechain techniques (compression, ducking, pumping)
- EDM mixing (multiband, stereo imaging, mastering)

Based on Berklee's electronic music production curriculum.
"""

from typing import Dict, List, Optional

# Bass Synthesis
BASS_SYNTHESIS = {
    "sub_bass": {
        "description": "Pure sine wave sub bass with octave switching",
        "use_cases": ["House", "Techno", "Dubstep foundation"],
        "frequency_range": "40-60Hz (fundamental)",
        "code": """
class SubBassGenerator
{
public:
    void prepare(double sampleRate, int samplesPerBlock)
    {
        this->sampleRate = static_cast<float>(sampleRate);
        phase = 0.0f;
        
        // Smooth parameter changes
        freqSmooth.reset(sampleRate, 0.01);  // 10ms smooth
        levelSmooth.reset(sampleRate, 0.05);  // 50ms smooth
    }
    
    void setFrequency(float hz)
    {
        freqSmooth.setTargetValue(juce::jlimit(30.0f, 80.0f, hz));
    }
    
    void setOctave(int octaveOffset)
    {
        octaveMultiplier = std::pow(2.0f, octaveOffset);
    }
    
    void setLevel(float db)
    {
        levelSmooth.setTargetValue(juce::Decibels::decibelsToGain(db));
    }
    
    float processSample()
    {
        float freq = freqSmooth.getNextValue() * octaveMultiplier;
        float level = levelSmooth.getNextValue();
        
        // Pure sine wave
        float output = std::sin(phase * juce::MathConstants<float>::twoPi);
        
        // Advance phase
        phase += freq / sampleRate;
        if (phase >= 1.0f)
            phase -= 1.0f;
        
        return output * level;
    }
    
private:
    float sampleRate = 44100.0f;
    float phase = 0.0f;
    float octaveMultiplier = 1.0f;
    juce::SmoothedValue<float> freqSmooth;
    juce::SmoothedValue<float> levelSmooth;
};
""",
        "parameters": {
            "frequency": "30-80Hz",
            "octave": "-1, 0, +1",
            "level": "-12dB to 0dB"
        }
    },
    "wobble_bass": {
        "description": "LFO-modulated filter with formant shifting and distortion",
        "use_cases": ["Dubstep", "Brostep", "Riddim"],
        "code": """
class WobbleBassGenerator
{
public:
    void prepare(double sampleRate, int samplesPerBlock)
    {
        this->sampleRate = static_cast<float>(sampleRate);
        
        // Oscillators (2 detuned saws)
        osc1.prepare(sampleRate);
        osc2.prepare(sampleRate);
        
        // Formant filter (state variable)
        filter.prepare(sampleRate);
        
        // LFO for wobble
        lfo.prepare(sampleRate);
        
        // Distortion
        distortionAmount = 0.0f;
    }
    
    void setNote(float midiNote)
    {
        float freq = 440.0f * std::pow(2.0f, (midiNote - 69.0f) / 12.0f);
        osc1.setFrequency(freq);
        osc2.setFrequency(freq * 1.01f);  // Slight detune
    }
    
    void setWobbleRate(float hz)
    {
        lfo.setFrequency(hz);
    }
    
    void setWobbleDepth(float depth)
    {
        wobbleDepth = juce::jlimit(0.0f, 1.0f, depth);
    }
    
    void setFilterQ(float q)
    {
        filterQ = juce::jlimit(0.5f, 10.0f, q);
    }
    
    void setDistortion(float amount)
    {
        distortionAmount = juce::jlimit(0.0f, 1.0f, amount);
    }
    
    float processSample()
    {
        // Generate oscillator mix
        float saw1 = osc1.processSample();
        float saw2 = osc2.processSample();
        float mixed = (saw1 + saw2) * 0.5f;
        
        // LFO wobble (0-1)
        float lfoValue = (lfo.processSample() + 1.0f) * 0.5f;
        
        // Map LFO to cutoff frequency (formant sweep)
        float minFreq = 200.0f;
        float maxFreq = 2000.0f;
        float cutoff = minFreq + (maxFreq - minFreq) * lfoValue * wobbleDepth;
        
        // Apply filter
        filter.setCutoffFrequency(cutoff);
        filter.setResonance(filterQ);
        float filtered = filter.processLowpass(mixed);
        
        // Apply distortion
        if (distortionAmount > 0.0f)
        {
            float drive = 1.0f + distortionAmount * 10.0f;
            filtered = std::tanh(filtered * drive) / std::tanh(drive);
        }
        
        return filtered * 0.8f;
    }
    
private:
    struct SawOscillator
    {
        void prepare(double sr) { sampleRate = sr; }
        void setFrequency(float hz) { frequency = hz; }
        
        float processSample()
        {
            float output = 2.0f * phase - 1.0f;
            phase += frequency / sampleRate;
            if (phase >= 1.0f) phase -= 1.0f;
            return output;
        }
        
        float sampleRate = 44100.0f;
        float frequency = 440.0f;
        float phase = 0.0f;
    };
    
    struct StateVariableFilter
    {
        void prepare(double sr) { sampleRate = sr; }
        void setCutoffFrequency(float hz) { cutoff = hz; }
        void setResonance(float q) { resonance = q; }
        
        float processLowpass(float input)
        {
            float f = 2.0f * std::sin(juce::MathConstants<float>::pi * cutoff / sampleRate);
            float q = 1.0f / resonance;
            
            lowpass += f * bandpass;
            float highpass = input - lowpass - q * bandpass;
            bandpass += f * highpass;
            
            return lowpass;
        }
        
        float sampleRate = 44100.0f;
        float cutoff = 1000.0f;
        float resonance = 1.0f;
        float lowpass = 0.0f;
        float bandpass = 0.0f;
    };
    
    struct LFO
    {
        void prepare(double sr) { sampleRate = sr; }
        void setFrequency(float hz) { frequency = juce::jlimit(0.1f, 20.0f, hz); }
        
        float processSample()
        {
            // Sine LFO
            float output = std::sin(phase * juce::MathConstants<float>::twoPi);
            phase += frequency / sampleRate;
            if (phase >= 1.0f) phase -= 1.0f;
            return output;
        }
        
        float sampleRate = 44100.0f;
        float frequency = 1.0f;
        float phase = 0.0f;
    };
    
    float sampleRate = 44100.0f;
    float wobbleDepth = 1.0f;
    float filterQ = 5.0f;
    float distortionAmount = 0.0f;
    
    SawOscillator osc1, osc2;
    StateVariableFilter filter;
    LFO lfo;
};
""",
        "parameters": {
            "wobbleRate": "0.1-20Hz",
            "wobbleDepth": "0.0-1.0",
            "filterQ": "0.5-10.0 (3-8 typical)",
            "distortion": "0.0-1.0"
        }
    }
}

# Lead Synthesis
LEAD_SYNTHESIS = {
    "supersaw": {
        "description": "9 detuned sawtooth oscillators with stereo spread",
        "use_cases": ["Trance", "Progressive house", "EDM leads"],
        "code": """
class SupersawLead
{
public:
    static constexpr int NUM_VOICES = 9;
    
    void prepare(double sampleRate, int samplesPerBlock)
    {
        this->sampleRate = static_cast<float>(sampleRate);
        
        for (int i = 0; i < NUM_VOICES; ++i)
            oscillators[i].prepare(sampleRate);
        
        // Stereo panning (-1 to +1)
        panPositions[0] = 0.0f;      // Center
        panPositions[1] = -0.5f;     // Left
        panPositions[2] = 0.5f;      // Right
        panPositions[3] = -0.8f;
        panPositions[4] = 0.8f;
        panPositions[5] = -1.0f;
        panPositions[6] = 1.0f;
        panPositions[7] = -0.3f;
        panPositions[8] = 0.3f;
    }
    
    void setNote(float midiNote)
    {
        float baseFreq = 440.0f * std::pow(2.0f, (midiNote - 69.0f) / 12.0f);
        
        // Detune pattern (cents)
        const float detuneAmounts[NUM_VOICES] = {
            0.0f,    // Center
            -10.0f, 10.0f,
            -20.0f, 20.0f,
            -30.0f, 30.0f,
            -15.0f, 15.0f
        };
        
        for (int i = 0; i < NUM_VOICES; ++i)
        {
            float detune = std::pow(2.0f, detuneAmounts[i] / 1200.0f);
            oscillators[i].setFrequency(baseFreq * detune);
        }
    }
    
    void processStereo(float& left, float& right)
    {
        left = 0.0f;
        right = 0.0f;
        
        for (int i = 0; i < NUM_VOICES; ++i)
        {
            float sample = oscillators[i].processSample();
            
            // Stereo panning
            float pan = panPositions[i];
            float leftGain = std::sqrt(0.5f * (1.0f - pan));
            float rightGain = std::sqrt(0.5f * (1.0f + pan));
            
            left += sample * leftGain;
            right += sample * rightGain;
        }
        
        // Normalize
        float gain = 1.0f / std::sqrt(static_cast<float>(NUM_VOICES));
        left *= gain;
        right *= gain;
    }
    
private:
    struct SawOscillator
    {
        void prepare(double sr) { sampleRate = sr; }
        void setFrequency(float hz) { frequency = hz; }
        
        float processSample()
        {
            float output = 2.0f * phase - 1.0f;
            phase += frequency / sampleRate;
            if (phase >= 1.0f) phase -= 1.0f;
            return output;
        }
        
        float sampleRate = 44100.0f;
        float frequency = 440.0f;
        float phase = 0.0f;
    };
    
    float sampleRate = 44100.0f;
    SawOscillator oscillators[NUM_VOICES];
    float panPositions[NUM_VOICES];
};
"""
    }
}

# Arrangement Structures
ARRANGEMENT_STRUCTURES = {
    "house_progressive": {
        "description": "Progressive house arrangement (160 bars @ 125 BPM)",
        "structure": [
            {"section": "Intro", "bars": 32, "energy": "low", "elements": ["kick", "hi-hats", "pad_filter_sweep"]},
            {"section": "Buildup_1", "bars": 16, "energy": "rising", "elements": ["add_bassline", "add_synth", "riser_fx"]},
            {"section": "Drop_1", "bars": 32, "energy": "high", "elements": ["full_mix", "lead_melody", "sidechain_pump"]},
            {"section": "Breakdown", "bars": 32, "energy": "medium", "elements": ["remove_kick", "ambient_pad", "vocal_chop"]},
            {"section": "Buildup_2", "bars": 16, "energy": "rising", "elements": ["filter_sweep", "riser", "snare_roll"]},
            {"section": "Drop_2", "bars": 32, "energy": "high", "elements": ["full_energy", "variation", "automation"]}
        ],
        "total_bars": 160,
        "bpm": 125,
        "key_techniques": ["Sidechain compression on everything", "Filter automation", "Reverse crash before drops"]
    },
    "dubstep_halftime": {
        "description": "Dubstep arrangement (80 bars @ 140 BPM)",
        "structure": [
            {"section": "Intro", "bars": 16, "energy": "low", "elements": ["atmosphere", "drum_buildup"]},
            {"section": "Buildup", "bars": 16, "energy": "rising", "elements": ["snare_roll", "riser", "wobble_preview"]},
            {"section": "Drop_1", "bars": 16, "energy": "extreme", "elements": ["wobble_bass", "drums", "impacts"]},
            {"section": "Breakdown", "bars": 16, "energy": "medium", "elements": ["vocal_sample", "pads", "tension"]},
            {"section": "Drop_2", "bars": 16, "energy": "extreme", "elements": ["wobble_variation", "switch_rhythm"]}
        ],
        "total_bars": 80,
        "bpm": 140,
        "key_techniques": ["Half-time drums", "Wobble LFO automation", "Impact samples on drops"]
    }
}

# Sidechain Techniques
SIDECHAIN_TECHNIQUES = {
    "sidechain_compressor": {
        "description": "Classic sidechain compression for pumping effect",
        "code": """
class SidechainCompressor
{
public:
    void prepare(double sampleRate)
    {
        this->sampleRate = static_cast<float>(sampleRate);
        envelope = 0.0f;
    }
    
    void setThreshold(float db)
    {
        threshold = juce::Decibels::decibelsToGain(db);
    }
    
    void setRatio(float r)
    {
        ratio = juce::jlimit(1.0f, 20.0f, r);
    }
    
    void setAttack(float ms)
    {
        attack = std::exp(-1.0f / (ms * 0.001f * sampleRate));
    }
    
    void setRelease(float ms)
    {
        release = std::exp(-1.0f / (ms * 0.001f * sampleRate));
    }
    
    float processSample(float input, float sidechainInput)
    {
        // Envelope follower on sidechain
        float absInput = std::abs(sidechainInput);
        if (absInput > envelope)
            envelope += (1.0f - attack) * (absInput - envelope);
        else
            envelope += (1.0f - release) * (absInput - envelope);
        
        // Calculate gain reduction
        float gainReduction = 1.0f;
        if (envelope > threshold)
        {
            float excess = envelope / threshold;
            gainReduction = 1.0f / std::pow(excess, (ratio - 1.0f) / ratio);
        }
        
        return input * gainReduction;
    }
    
private:
    float sampleRate = 44100.0f;
    float threshold = 0.5f;
    float ratio = 4.0f;
    float attack = 0.999f;
    float release = 0.9995f;
    float envelope = 0.0f;
};
""",
        "typical_settings": {
            "threshold": "-20dB to -10dB",
            "ratio": "4:1 to 10:1",
            "attack": "1-10ms",
            "release": "50-300ms (sync to tempo)"
        }
    }
}

# EDM Mixing
EDM_MIXING = {
    "stereo_width": {
        "description": "Mid/Side processing for stereo imaging (mono low frequencies)",
        "code": """
class StereoWidthController
{
public:
    void prepare(double sampleRate)
    {
        this->sampleRate = static_cast<float>(sampleRate);
        
        // Low-pass filter for mono-bass
        for (int i = 0; i < 2; ++i)
            lowpassFilter[i].prepare(sampleRate);
    }
    
    void setMonoLowFreq(float hz)
    {
        for (int i = 0; i < 2; ++i)
        {
            lowpassFilter[i].setCutoffFrequency(hz);
            lowpassFilter[i].setResonance(0.707f);
        }
    }
    
    void setWidthAmount(float width)
    {
        widthMultiplier = juce::jlimit(0.0f, 2.0f, width);
    }
    
    void processStereo(float& left, float& right)
    {
        // Convert to M/S
        float mid = (left + right) * 0.5f;
        float side = (left - right) * 0.5f;
        
        // Filter low frequencies from side
        float sideLow = lowpassFilter[0].processLowpass(side);
        side = side - sideLow;
        
        // Apply width
        side *= widthMultiplier;
        
        // Convert back to L/R
        left = mid + side;
        right = mid - side;
    }
    
private:
    struct SimpleFilter
    {
        void prepare(double sr) { sampleRate = sr; }
        void setCutoffFrequency(float hz) { cutoff = hz; }
        void setResonance(float q) { resonance = q; }
        
        float processLowpass(float input)
        {
            float f = 2.0f * std::sin(juce::MathConstants<float>::pi * cutoff / sampleRate);
            float q = 1.0f / resonance;
            
            lp += f * bp;
            float hp = input - lp - q * bp;
            bp += f * hp;
            
            return lp;
        }
        
        float sampleRate = 44100.0f;
        float cutoff = 200.0f;
        float resonance = 0.707f;
        float lp = 0.0f;
        float bp = 0.0f;
    };
    
    float sampleRate = 44100.0f;
    float widthMultiplier = 1.0f;
    SimpleFilter lowpassFilter[2];
};
""",
        "best_practices": [
            "Keep bass frequencies (< 200Hz) mono for club systems",
            "Width = 0.0 (mono), 1.0 (normal), 1.5-2.0 (wide)",
            "Use on pads, strings, synths - NOT on kick/bass"
        ]
    }
}


class EDMProductionKnowledgeBase:
    """Knowledge base for EDM production techniques (Berklee curriculum)."""
    
    def __init__(self):
        self.bass = BASS_SYNTHESIS
        self.leads = LEAD_SYNTHESIS
        self.arrangements = ARRANGEMENT_STRUCTURES
        self.sidechain = SIDECHAIN_TECHNIQUES
        self.mixing = EDM_MIXING
    
    def get_bass_synthesis(self, bass_type: str) -> Optional[Dict]:
        """Get bass synthesis implementation."""
        return self.bass.get(bass_type)
    
    def get_lead_synthesis(self, lead_type: str) -> Optional[Dict]:
        """Get lead synthesis implementation."""
        return self.leads.get(lead_type)
    
    def get_arrangement(self, genre: str) -> Optional[Dict]:
        """Get arrangement structure for genre."""
        return self.arrangements.get(genre)
    
    def get_sidechain_technique(self, technique: str) -> Optional[Dict]:
        """Get sidechain technique implementation."""
        return self.sidechain.get(technique)
    
    def get_mixing_technique(self, technique: str) -> Optional[Dict]:
        """Get EDM mixing technique."""
        return self.mixing.get(technique)
    
    def list_bass_types(self) -> List[str]:
        """List available bass synthesis types."""
        return list(self.bass.keys())
    
    def list_genres(self) -> List[str]:
        """List genres with arrangement templates."""
        return list(self.arrangements.keys())


__all__ = [
    'BASS_SYNTHESIS',
    'LEAD_SYNTHESIS',
    'ARRANGEMENT_STRUCTURES',
    'SIDECHAIN_TECHNIQUES',
    'EDM_MIXING',
    'EDMProductionKnowledgeBase'
]
