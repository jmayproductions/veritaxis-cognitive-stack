"""Sampler & Latin Percussion Knowledge Base.

Professional sampler architecture and Latin percussion patterns:
- Multi-sample playback engine with velocity layers
- Latin rhythms (clave, tumbao, montuno, son)
- MPC-style pad triggering system
- Voice stealing and choke groups
- Sample playback modes (loop, one-shot, reverse)
- Filter and envelope processing
- Percussion articulations

Based on AudioThing Latin Percussion, MPC workflow, and Cuban/Brazilian rhythms.
"""

from typing import Dict, List, Optional

# Sampler Engine
SAMPLER_ENGINE = {
    "multi_sample_playback": {
        "description": "Professional sampler engine with velocity layers and round-robin",
        "features": ["64-voice polyphony", "Velocity layers (16 max)", "Round-robin alternation", "Choke groups"],
        "code": """
class SamplerEngine
{
public:
    static constexpr int MAX_VOICES = 64;
    static constexpr int MAX_VELOCITY_LAYERS = 16;
    
    struct Sample
    {
        juce::AudioBuffer<float> audioData;
        int rootNote = 60;
        int lowVelocity = 0;
        int highVelocity = 127;
        int loopStart = -1;
        int loopEnd = -1;
        bool oneShot = false;
        int chokeGroup = 0;  // 0 = no choke
        int roundRobinIndex = 0;
    };
    
    struct Voice
    {
        bool isActive = false;
        int noteNumber = 0;
        int velocity = 0;
        float playbackPosition = 0.0f;
        float pitchRatio = 1.0f;
        int sampleIndex = -1;
        int priority = 0;
        float gain = 1.0f;
        
        // Envelopes
        juce::ADSR ampEnvelope;
        juce::ADSR filterEnvelope;
        
        // Filter
        StateVariableFilter filter;
    };
    
    void prepare(double sampleRate, int samplesPerBlock)
    {
        this->sampleRate = static_cast<float>(sampleRate);
        
        for (int i = 0; i < MAX_VOICES; ++i)
        {
            voices[i].ampEnvelope.setSampleRate(sampleRate);
            voices[i].filterEnvelope.setSampleRate(sampleRate);
            voices[i].filter.prepare(sampleRate);
        }
    }
    
    void addSample(const Sample& sample)
    {
        samples.push_back(sample);
    }
    
    void noteOn(int midiNote, int velocity)
    {
        // Find matching sample for this note/velocity
        int sampleIndex = findBestSample(midiNote, velocity);
        if (sampleIndex < 0)
            return;
        
        // Handle choke groups
        int chokeGroup = samples[sampleIndex].chokeGroup;
        if (chokeGroup > 0)
        {
            for (int i = 0; i < MAX_VOICES; ++i)
            {
                if (voices[i].isActive && 
                    samples[voices[i].sampleIndex].chokeGroup == chokeGroup)
                {
                    voices[i].isActive = false;
                }
            }
        }
        
        // Find free voice or steal
        int voiceIndex = findFreeVoice();
        if (voiceIndex < 0)
            voiceIndex = stealVoice();
        
        // Activate voice
        Voice& voice = voices[voiceIndex];
        voice.isActive = true;
        voice.noteNumber = midiNote;
        voice.velocity = velocity;
        voice.sampleIndex = sampleIndex;
        voice.playbackPosition = 0.0f;
        voice.priority = currentPriority++;
        
        // Calculate pitch ratio
        int rootNote = samples[sampleIndex].rootNote;
        float semitoneOffset = midiNote - rootNote;
        voice.pitchRatio = std::pow(2.0f, semitoneOffset / 12.0f);
        
        // Velocity scaling
        voice.gain = velocity / 127.0f;
        
        // Trigger envelopes
        voice.ampEnvelope.noteOn();
        voice.filterEnvelope.noteOn();
        
        // Round-robin advancement
        samples[sampleIndex].roundRobinIndex++;
    }
    
    void noteOff(int midiNote)
    {
        for (int i = 0; i < MAX_VOICES; ++i)
        {
            if (voices[i].isActive && voices[i].noteNumber == midiNote)
            {
                voices[i].ampEnvelope.noteOff();
                voices[i].filterEnvelope.noteOff();
            }
        }
    }
    
    float renderNextSample()
    {
        float mixOutput = 0.0f;
        
        for (int i = 0; i < MAX_VOICES; ++i)
        {
            Voice& voice = voices[i];
            if (!voice.isActive)
                continue;
            
            const Sample& sample = samples[voice.sampleIndex];
            
            // Read sample with interpolation
            float sampleValue = readSampleInterpolated(
                sample.audioData, 
                voice.playbackPosition
            );
            
            // Apply filter
            float filterEnv = voice.filterEnvelope.getNextSample();
            float cutoff = 200.0f + filterEnv * 8000.0f;
            voice.filter.setCutoffFrequency(cutoff);
            sampleValue = voice.filter.processLowpass(sampleValue);
            
            // Apply amp envelope and gain
            float ampEnv = voice.ampEnvelope.getNextSample();
            sampleValue *= ampEnv * voice.gain;
            
            mixOutput += sampleValue;
            
            // Advance playback position
            voice.playbackPosition += voice.pitchRatio;
            
            // Handle looping
            if (!sample.oneShot && sample.loopStart >= 0 && sample.loopEnd > sample.loopStart)
            {
                if (voice.playbackPosition >= sample.loopEnd)
                {
                    float loopLength = sample.loopEnd - sample.loopStart;
                    while (voice.playbackPosition >= sample.loopEnd)
                        voice.playbackPosition -= loopLength;
                }
            }
            
            // Stop voice if finished
            if (voice.playbackPosition >= sample.audioData.getNumSamples())
            {
                voice.isActive = false;
            }
            
            // Stop if envelope finished
            if (!voice.ampEnvelope.isActive())
            {
                voice.isActive = false;
            }
        }
        
        return mixOutput / MAX_VOICES;  // Simple mix normalization
    }
    
private:
    int findBestSample(int midiNote, int velocity)
    {
        for (size_t i = 0; i < samples.size(); ++i)
        {
            if (velocity >= samples[i].lowVelocity && 
                velocity <= samples[i].highVelocity)
            {
                return static_cast<int>(i);
            }
        }
        return -1;
    }
    
    int findFreeVoice()
    {
        for (int i = 0; i < MAX_VOICES; ++i)
        {
            if (!voices[i].isActive)
                return i;
        }
        return -1;
    }
    
    int stealVoice()
    {
        // Steal oldest released voice, or lowest priority
        int bestVoice = 0;
        int lowestPriority = voices[0].priority;
        
        for (int i = 1; i < MAX_VOICES; ++i)
        {
            if (voices[i].priority < lowestPriority)
            {
                lowestPriority = voices[i].priority;
                bestVoice = i;
            }
        }
        
        return bestVoice;
    }
    
    float readSampleInterpolated(const juce::AudioBuffer<float>& buffer, float position)
    {
        if (buffer.getNumSamples() == 0)
            return 0.0f;
        
        int index = static_cast<int>(position);
        float frac = position - index;
        
        if (index >= buffer.getNumSamples() - 1)
            return buffer.getSample(0, buffer.getNumSamples() - 1);
        
        // Linear interpolation
        float sample1 = buffer.getSample(0, index);
        float sample2 = buffer.getSample(0, index + 1);
        return sample1 + (sample2 - sample1) * frac;
    }
    
    struct StateVariableFilter
    {
        void prepare(double sr) { sampleRate = sr; }
        void setCutoffFrequency(float hz) { cutoff = hz; }
        
        float processLowpass(float input)
        {
            float f = 2.0f * std::sin(juce::MathConstants<float>::pi * cutoff / sampleRate);
            lowpass += f * bandpass;
            float highpass = input - lowpass - bandpass;
            bandpass += f * highpass;
            return lowpass;
        }
        
        float sampleRate = 44100.0f;
        float cutoff = 1000.0f;
        float lowpass = 0.0f;
        float bandpass = 0.0f;
    };
    
    float sampleRate = 44100.0f;
    std::vector<Sample> samples;
    Voice voices[MAX_VOICES];
    int currentPriority = 0;
};
"""
    }
}

# Latin Percussion Patterns
LATIN_PERCUSSION = {
    "clave_patterns": {
        "description": "Son clave and rumba clave - foundation of Afro-Cuban music",
        "patterns": {
            "son_clave_2_3": {
                "description": "2-3 son clave (most common)",
                "pattern": [1, 0, 0, 1, 0, 0, 1, 0, 0, 0, 1, 0, 1, 0, 0, 0],
                "bars": 2,
                "subdivision": "16th notes",
                "strikes": [0, 3, 6, 10, 12]
            },
            "son_clave_3_2": {
                "description": "3-2 son clave (reverse)",
                "pattern": [1, 0, 0, 0, 1, 0, 1, 0, 1, 0, 0, 1, 0, 0, 1, 0],
                "bars": 2,
                "strikes": [0, 4, 6, 8, 11, 14]
            },
            "rumba_clave_2_3": {
                "description": "Rumba clave - more syncopated",
                "pattern": [1, 0, 0, 1, 0, 0, 1, 0, 0, 0, 0, 1, 1, 0, 0, 0],
                "bars": 2,
                "strikes": [0, 3, 6, 11, 12]
            }
        },
        "code": """
class ClaveSequencer
{
public:
    enum ClaveType { Son_2_3, Son_3_2, Rumba_2_3, Rumba_3_2 };
    
    void prepare(double sampleRate, double bpm)
    {
        this->sampleRate = static_cast<float>(sampleRate);
        setBPM(bpm);
    }
    
    void setBPM(double bpm)
    {
        this->bpm = bpm;
        // 16th notes: 4 per beat
        samplesPerSixteenth = sampleRate * 60.0f / (bpm * 4.0f);
    }
    
    void setClaveType(ClaveType type)
    {
        claveType = type;
        
        // Pattern definitions (16 steps = 2 bars)
        switch (type)
        {
            case Son_2_3:
                pattern = {1,0,0,1,0,0,1,0, 0,0,1,0,1,0,0,0};
                break;
            case Son_3_2:
                pattern = {1,0,0,0,1,0,1,0, 1,0,0,1,0,0,1,0};
                break;
            case Rumba_2_3:
                pattern = {1,0,0,1,0,0,1,0, 0,0,0,1,1,0,0,0};
                break;
            case Rumba_3_2:
                pattern = {1,0,0,0,1,1,0,0, 1,0,0,1,0,0,1,0};
                break;
        }
    }
    
    bool shouldTrigger()
    {
        bool trigger = false;
        
        if (++sampleCounter >= samplesPerSixteenth)
        {
            sampleCounter = 0;
            
            if (pattern[currentStep] == 1)
                trigger = true;
            
            currentStep = (currentStep + 1) % 16;
        }
        
        return trigger;
    }
    
private:
    float sampleRate = 44100.0f;
    double bpm = 120.0;
    float samplesPerSixteenth = 0.0f;
    int sampleCounter = 0;
    int currentStep = 0;
    ClaveType claveType = Son_2_3;
    std::vector<int> pattern;
};
"""
    },
    "conga_patterns": {
        "description": "Conga tumbao - fundamental conga pattern",
        "articulations": ["open", "bass", "slap", "mute", "heel-tip"],
        "patterns": {
            "basic_tumbao": {
                "description": "Classic son/salsa conga pattern",
                "pattern": "B _ O B _ S O _ B _ O B _ H T _",
                "legend": "B=bass, O=open, S=slap, H=heel, T=tip, _=rest"
            },
            "guaguanco": {
                "description": "Rumba guaguancó pattern",
                "pattern": "B O B _ O S _ O B O B _ O S _ O"
            }
        }
    },
    "bongo_patterns": {
        "description": "Bongo martillo (hammer) pattern",
        "drums": ["macho (small)", "hembra (large)"],
        "patterns": {
            "martillo": {
                "description": "Traditional martillo pattern",
                "pattern": "H F H F H T H T F H F H F T H T",
                "legend": "H=heel (macho), F=finger (macho), T=tip (hembra)"
            }
        }
    },
    "timbale_patterns": {
        "description": "Timbale cascara and bell patterns",
        "patterns": {
            "cascara": {
                "description": "Shell pattern played on side of drum",
                "pattern": "X X _ X _ X X _ X X _ X X _ X _"
            },
            "cowbell_mambo": {
                "description": "Mambo cowbell pattern",
                "pattern": "C _ C C _ C _ C C _ C C _ C _ _"
            }
        }
    }
}

# MPC Workflow
MPC_WORKFLOW = {
    "pad_system": {
        "description": "16-pad grid with 4 banks (A-D) = 64 pads total",
        "features": ["16 velocity layers per pad", "Note repeat", "Full level", "Pad copy/erase"],
        "code": """
class MPCPadSystem
{
public:
    static constexpr int PADS_PER_BANK = 16;
    static constexpr int NUM_BANKS = 4;
    static constexpr int TOTAL_PADS = PADS_PER_BANK * NUM_BANKS;
    
    struct PadSettings
    {
        float tune = 0.0f;          // -24 to +24 semitones
        float level = 1.0f;         // 0 to 1
        float pan = 0.0f;           // -1 (L) to +1 (R)
        float attack = 0.001f;
        float decay = 0.1f;
        float sustain = 1.0f;
        float release = 0.05f;
        int chokeGroup = 0;
        bool mute = false;
        bool solo = false;
        int sampleIndex = -1;
    };
    
    void setPadSettings(int bank, int pad, const PadSettings& settings)
    {
        int globalPad = bank * PADS_PER_BANK + pad;
        if (globalPad >= 0 && globalPad < TOTAL_PADS)
            pads[globalPad] = settings;
    }
    
    const PadSettings& getPadSettings(int bank, int pad) const
    {
        int globalPad = bank * PADS_PER_BANK + pad;
        return pads[globalPad];
    }
    
    void setNoteRepeat(bool enabled, float division)
    {
        noteRepeatEnabled = enabled;
        noteRepeatDivision = division;  // 4=1/4, 8=1/8, 16=1/16, 32=1/32
    }
    
    void fullLevel()
    {
        // Normalize all pad levels to maximum
        for (int i = 0; i < TOTAL_PADS; ++i)
            pads[i].level = 1.0f;
    }
    
    void copyPad(int srcBank, int srcPad, int dstBank, int dstPad)
    {
        int srcIndex = srcBank * PADS_PER_BANK + srcPad;
        int dstIndex = dstBank * PADS_PER_BANK + dstPad;
        pads[dstIndex] = pads[srcIndex];
    }
    
    void erasePad(int bank, int pad)
    {
        int index = bank * PADS_PER_BANK + pad;
        pads[index] = PadSettings();  // Reset to defaults
    }
    
private:
    PadSettings pads[TOTAL_PADS];
    bool noteRepeatEnabled = false;
    float noteRepeatDivision = 16.0f;
};
"""
    }
}

# Sample Playback Modes
SAMPLE_PLAYBACK = {
    "loop_modes": {
        "description": "Sample loop and playback modes",
        "modes": {
            "one_shot": "Play sample once, ignore note-off",
            "loop_forward": "Loop between loop points continuously",
            "loop_ping_pong": "Loop forward then backward",
            "reverse": "Play sample backwards"
        },
        "code": """
enum LoopMode
{
    OneShot,
    LoopForward,
    LoopPingPong,
    Reverse
};

class SamplePlayback
{
public:
    void setLoopMode(LoopMode mode)
    {
        loopMode = mode;
    }
    
    void setLoopPoints(int start, int end)
    {
        loopStart = start;
        loopEnd = end;
    }
    
    float getNextSample(const juce::AudioBuffer<float>& buffer)
    {
        if (buffer.getNumSamples() == 0)
            return 0.0f;
        
        int currentPos = static_cast<int>(playbackPosition);
        
        // Bounds check
        if (currentPos < 0 || currentPos >= buffer.getNumSamples())
            return 0.0f;
        
        float sample = buffer.getSample(0, currentPos);
        
        // Advance position based on mode
        switch (loopMode)
        {
            case OneShot:
                playbackPosition += pitchRatio;
                if (playbackPosition >= buffer.getNumSamples())
                    isFinished = true;
                break;
            
            case LoopForward:
                playbackPosition += pitchRatio;
                if (playbackPosition >= loopEnd)
                {
                    float loopLength = loopEnd - loopStart;
                    while (playbackPosition >= loopEnd)
                        playbackPosition -= loopLength;
                }
                break;
            
            case LoopPingPong:
                playbackPosition += pitchRatio * direction;
                if (direction > 0 && playbackPosition >= loopEnd)
                    direction = -1.0f;
                else if (direction < 0 && playbackPosition <= loopStart)
                    direction = 1.0f;
                break;
            
            case Reverse:
                playbackPosition -= pitchRatio;
                if (playbackPosition < 0)
                    isFinished = true;
                break;
        }
        
        return sample;
    }
    
private:
    LoopMode loopMode = OneShot;
    float playbackPosition = 0.0f;
    float pitchRatio = 1.0f;
    int loopStart = 0;
    int loopEnd = 0;
    float direction = 1.0f;  // For ping-pong
    bool isFinished = false;
};
"""
    }
}


class SamplerKnowledgeBase:
    """Knowledge base for samplers and Latin percussion."""
    
    def __init__(self):
        self.sampler = SAMPLER_ENGINE
        self.latin = LATIN_PERCUSSION
        self.mpc = MPC_WORKFLOW
        self.playback = SAMPLE_PLAYBACK
    
    def get_sampler_engine(self) -> Optional[Dict]:
        """Get professional sampler engine implementation."""
        return self.sampler.get("multi_sample_playback")
    
    def get_clave_pattern(self, pattern_type: str) -> Optional[Dict]:
        """Get clave pattern (son_clave_2_3, son_clave_3_2, etc.)."""
        claves = self.latin.get("clave_patterns", {})
        return claves.get("patterns", {}).get(pattern_type)
    
    def get_percussion_pattern(self, instrument: str) -> Optional[Dict]:
        """Get percussion pattern (congas, bongos, timbales)."""
        return self.latin.get(f"{instrument}_patterns")
    
    def get_mpc_system(self) -> Optional[Dict]:
        """Get MPC pad system implementation."""
        return self.mpc.get("pad_system")
    
    def get_playback_modes(self) -> Optional[Dict]:
        """Get sample playback modes implementation."""
        return self.playback.get("loop_modes")
    
    def list_clave_patterns(self) -> List[str]:
        """List available clave patterns."""
        claves = self.latin.get("clave_patterns", {})
        return list(claves.get("patterns", {}).keys())
    
    def list_percussion_types(self) -> List[str]:
        """List percussion instrument types."""
        return ["clave", "conga", "bongo", "timbale"]


__all__ = [
    'SAMPLER_ENGINE',
    'LATIN_PERCUSSION',
    'MPC_WORKFLOW',
    'SAMPLE_PLAYBACK',
    'SamplerKnowledgeBase'
]
